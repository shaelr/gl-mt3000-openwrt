import unittest
from unittest.mock import patch
from upstream import resolve


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.api = patch('upstream.api').start()
        self.addCleanup(patch.stopall)
        self.release = dict(tag_name='v2.10', draft=False, prerelease=False)
        self.api.side_effect = [self.release, {'sha': 'b'*40},
                                'VER=${OPENWRT:-25.12.8}\nberylax|flint2)\n PROFILE=glinet_gl-mt3000']

    def test_upgrade(self):
        self.assertEqual(resolve('2.9'), dict(version='2.10', source='v2.10',
                                             openwrt='25.12.8', sha='b'*40))

        self.assertEqual(self.api.call_args_list[0].args[0], 'misal1337/gl-mt3600be-openwrt/releases/latest')
        self.assertTrue(self.api.call_args_list[1].args[0].endswith('/commits/refs/tags/v2.10'))

    def test_same(self):
        self.assertIsNone(resolve('2.10'))

    def test_older(self):
        self.assertIsNone(resolve('2.11'))

    def test_prerelease(self):
        self.release['prerelease'] = True
        self.assertRaises(ValueError, resolve, '2.9')

    def test_no_ax_profile(self):
        self.api.side_effect = [self.release, {'sha': 'b'*40}, 'VER=${OPENWRT:-25.12.8}']
        self.assertRaises(ValueError, resolve, '2.9')


if __name__ == '__main__':
    unittest.main()
