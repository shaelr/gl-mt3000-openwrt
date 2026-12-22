import unittest
from unittest.mock import patch
from upstream import resolve


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.api = patch('upstream.api').start()
        self.addCleanup(patch.stopall)
        self.release = dict(tag_name='v2.10', draft=False, prerelease=False)
        self.api.side_effect = [self.release, {'sha': 'a'*40}, 'v2.10', '2.10',
                                '  OPENWRT: "25.12.8"\n  DEVICE: berylax', {'sha': 'b'*40}]

    def test_upgrade(self):
        self.assertEqual(resolve('2.9'), dict(version='2.10', source='v2.10',
                                             openwrt='25.12.8', sha='b'*40))

    def test_same(self):
        self.assertIsNone(resolve('2.10'))

    def test_older(self):
        self.assertIsNone(resolve('2.11'))

    def test_prerelease(self):
        self.release['prerelease'] = True
        self.assertRaises(ValueError, resolve, '2.9')

    def test_mismatch(self):
        self.release['tag_name'] = 'v2.11'
        self.assertRaises(ValueError, resolve, '2.9')


if __name__ == '__main__':
    unittest.main()
