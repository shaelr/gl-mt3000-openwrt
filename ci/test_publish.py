import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import publish


class PublishTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        image = b'firmware "glinet,gl-mt3000"'
        (self.folder / 'RELEASE').write_text('v2.24')
        (self.folder / 'OPENWRT').write_text('25.12.7')
        (self.folder / publish.IMAGE).write_bytes(image)
        (self.folder / 'SHA256SUMS').write_text(f'{hashlib.sha256(image).hexdigest()}  {publish.IMAGE}\n')
        self.commit = 'a' * 40
        self.main = self.commit
        self.release = None
        self.writes = []
        self.tags = []
        self.corrupt = False
        for name in ['api', 'gh']:
            mock = patch.object(publish, name, getattr(self, name))
            mock.start()
            self.addCleanup(mock.stop)

    def api(self, path, *args):
        if path.startswith('releases?'):
            return [[self.release]] if self.release else [[]]
        if path.startswith('git/'):
            return self.tags
        if path.startswith('commits/'):
            return {'sha': self.main}
        self.assertEqual(path, 'releases/1')
        if args:
            self.assertIn('draft=false', args)
            self.assertIn('make_latest=true', args)
            self.writes.append('publish')
            self.release['draft'] = False
        return self.release

    def gh(self, _, action, tag, *args):
        self.writes.append(action)
        if action == 'create':
            self.assertIn('--draft', args)
            self.release = dict(id=1, draft=True, prerelease=False, tag_name=tag,
                                target_commitish=args[args.index('--target') + 1],
                                body=args[args.index('--notes') + 1], assets=[], html_url='url')
        else:
            path = Path(args[0])
            digest = 'bad' if self.corrupt else hashlib.sha256(path.read_bytes()).hexdigest()
            self.release['assets'].append(dict(name=path.name, digest='sha256:' + digest))

    def run_release(self):
        return publish.publish(self.folder, 'v2.24', '25.12.7', self.commit, 'run')

    def test_publish_once(self):
        self.assertEqual(self.run_release(), 'url')
        self.assertEqual(self.run_release(), 'url')
        self.assertEqual(self.writes, ['create', 'upload', 'upload', 'publish'])

    @patch('publish.time.sleep')
    def test_delayed_draft(self, sleep):
        lookup = publish.release_for
        with patch.object(publish, 'release_for', side_effect=[None, None, None, unittest.mock.DEFAULT],
                          wraps=lookup):
            self.assertEqual(self.run_release(), 'url')
        self.assertEqual(sleep.call_count, 2)
        self.assertEqual(self.writes, ['create', 'upload', 'upload', 'publish'])

    @patch('publish.time.sleep')
    def test_invisible_draft(self, sleep):
        with patch.object(publish, 'release_for', return_value=None):
            self.assertRaisesRegex(ValueError, 'Could not verify draft', self.run_release)
        self.assertEqual(sleep.call_count, 4)
        self.assertEqual(self.writes, ['create'])

    def test_resume(self):
        self.run_release()
        self.release['draft'] = True
        self.release['assets'].pop()
        self.writes.clear()
        self.run_release()
        self.assertEqual(self.writes, ['upload', 'publish'])

    def test_conflict(self):
        self.run_release()
        self.release['body'] = 'another release'
        self.writes.clear()
        self.assertRaises(ValueError, self.run_release)
        self.assertFalse(self.writes)

    def test_existing_tag(self):
        self.tags = [{'ref': 'refs/tags/v2.24'}]
        self.assertRaises(ValueError, self.run_release)
        self.assertFalse(self.writes)

    def test_stale(self):
        self.main = 'b' * 40
        self.assertRaises(ValueError, self.run_release)
        self.assertFalse(self.writes)

    def test_bad_upload(self):
        self.corrupt = True
        self.assertRaises(ValueError, self.run_release)
        self.assertTrue(self.release['draft'])

    def test_bad_checksum(self):
        (self.folder / 'SHA256SUMS').write_text('wrong')
        self.assertRaises(ValueError, self.run_release)
        self.assertFalse(self.writes)
