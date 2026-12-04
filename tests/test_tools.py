"""Tests for tools/rtd_patcher.py (synthetic manifest) and the failure handling of tools/rtd_isp_write.py (fake flash).

Run: python3 -m unittest discover -s tests
"""
import contextlib, hashlib, io, json, os, sys, tempfile, unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
import rtd_patcher as P
import rtd_isp_write as W

SECTOR = 0x1000


def sha(b):
    return hashlib.sha256(bytes(b)).hexdigest()


def edit(img, offset, new):
    return {'offset': offset, 'length': len(new), 'sha256_old': sha(img[offset:offset + len(new)]), 'new': new.hex()}


def manifest(base):
    """Group a: 8 bytes at 0x10; group b (later, needs a) rewrites 2 of them (0x14..0x15) and 2 bytes at 0x2000;
    group c: 4 bytes at 0x3000."""
    img = bytearray(base)
    ea = edit(img, 0x10, b'\xa0\xa1\xa2\xa3\xa4\xa5\xa6\xa7'); img[0x10:0x18] = bytes.fromhex(ea['new'])
    eb1 = edit(img, 0x14, b'\xb4\xb5'); img[0x14:0x16] = b'\xb4\xb5'
    eb2 = edit(img, 0x2000, b'\xb0\xb1'); img[0x2000:0x2002] = b'\xb0\xb1'
    ec = edit(img, 0x3000, b'\xc0\xc1\xc2\xc3'); img[0x3000:0x3004] = b'\xc0\xc1\xc2\xc3'
    m = {'image_size': len(base), 'group_order': ['a', 'b', 'c'],
         'groups': {'a': [ea], 'b': [eb1, eb2], 'c': [ec]},
         'features': [{'id': 'fa', 'groups': ['a'], 'requires': [], 'default': True, 'description': ''},
                      {'id': 'fb', 'groups': ['b'], 'requires': ['fa'], 'default': True, 'description': ''},
                      {'id': 'fc', 'groups': ['c'], 'requires': [], 'default': True, 'description': ''}],
         'all_features_sha256': sha(img)}
    return m, bytes(img)


BASE = bytes((i * 7 + 3) & 0xFF for i in range(0x4000))


class Patcher(unittest.TestCase):
    def setUp(self):
        self.m, self.full = manifest(BASE)

    def run_apply(self, img, groups=None):
        img = bytearray(img)
        rep = P.apply(self.m, img, groups or self.m['group_order'])
        return bytes(img), rep

    def test_stock_gives_full(self):
        img, rep = self.run_apply(BASE)
        self.assertEqual(img, self.full)
        self.assertFalse(any(r[2] for r in rep.values()))

    def test_fully_patched_backup_is_done(self):
        img, rep = self.run_apply(self.full)
        self.assertEqual(img, self.full)
        self.assertEqual({g: (r[0], r[2]) for g, r in rep.items()}, {'a': (0, []), 'b': (0, []), 'c': (0, [])})

    def test_partly_patched_backup(self):
        part, _ = self.run_apply(BASE, ['a'])
        img, rep = self.run_apply(part)
        self.assertEqual(img, self.full)
        self.assertEqual(rep['a'][:2], (0, 1))
        self.assertEqual(rep['b'][0], 2)

    def test_overlap_checks_bytes_outside_the_later_edit(self):
        # the later group's bytes are there, but a byte of group a that no later group touches is wrong
        bad = bytearray(self.full); bad[0x11] ^= 0x55
        _, rep = self.run_apply(bad)
        self.assertEqual(rep['a'][2], [0x10])

    def test_exclusion_and_requirements(self):
        self.assertEqual(P.resolve(self.m, {'fb'}), {'fa', 'fb'})
        self.assertEqual(P.groups_of(self.m, {'fa', 'fc'}), ['a', 'c'])

    def build(self, backup, outdir, *args):
        with mock.patch.object(P, 'load_manifest', return_value=self.m), \
                mock.patch.object(sys, 'argv', ['rtd_patcher.py', 'build', backup, outdir, *args]), \
                contextlib.redirect_stdout(io.StringIO()) as out:
            P.main()
        return out.getvalue()

    def test_build_refuses_a_used_outdir(self):
        with tempfile.TemporaryDirectory() as d:
            bk = os.path.join(d, 'backup.bin'); open(bk, 'wb').write(BASE)
            out = os.path.join(d, 'out')
            self.assertIn('tested combination: yes', self.build(bk, out))
            self.assertEqual(sorted(os.listdir(os.path.join(out, 'sectors'))),
                             ['sector_00000_new.bin', 'sector_00000_orig.bin', 'sector_02000_new.bin',
                              'sector_02000_orig.bin', 'sector_03000_new.bin', 'sector_03000_orig.bin'])
            with self.assertRaises(SystemExit):
                self.build(bk, out, '--exclude', 'fc')
            self.assertIn('no (a subset)', self.build(bk, os.path.join(d, 'out2'), '--exclude', 'fc'))

    def test_build_warns_for_a_different_build(self):
        with tempfile.TemporaryDirectory() as d:
            other = bytearray(BASE); other[0x3800] ^= 1
            bk = os.path.join(d, 'backup.bin'); open(bk, 'wb').write(other)
            txt = self.build(bk, os.path.join(d, 'out'))
            self.assertIn('differs from the tested firmware', txt)
            self.assertIn('WARNING', txt)


class FakeFlash:
    """Flash content plus failure injection for write_sector."""
    def __init__(self, img):
        self.img = bytearray(img)
        self.fail = {}                    # addr -> number of write attempts that raise after the erase

    def read(self, b, addr, length):
        return bytes(self.img[addr:addr + length])

    def write_sector(self, b, addr, data):
        self.img[addr:addr + SECTOR] = b'\xff' * SECTOR          # erased
        if self.fail.get(addr, 0):
            self.fail[addr] -= 1
            self.img[addr:addr + 0x100] = data[:0x100]           # one page programmed, then the bus dies
            raise OSError(121, 'Remote I/O error')
        self.img[addr:addr + SECTOR] = data
        return self.read(b, addr, SECTOR)


def sectors(n, fill):
    return [bytes([fill + i]) * SECTOR for i in range(n)]


class IspWrite(unittest.TestCase):
    def setUp(self):
        self.orig = sectors(3, 0x10)
        self.new = [bytes([0x20 + i]) * SECTOR for i in range(3)]
        self.flash = FakeFlash(b''.join(self.orig))
        self.p = [mock.patch.object(W, 'read', self.flash.read), mock.patch.object(W, 'write_sector', self.flash.write_sector)]
        for x in self.p: x.start()

    def tearDown(self):
        for x in self.p: x.stop()

    def todo(self):
        return [(i * SECTOR, self.new[i], self.orig[i]) for i in range(3)]

    def quiet(self, f, *a):
        with contextlib.redirect_stdout(io.StringIO()):
            return f(*a)

    def test_all_written(self):
        keep = []
        self.assertTrue(self.quiet(W.do_patch_set, None, self.todo(), keep))
        self.assertEqual(bytes(self.flash.img), b''.join(self.new))

    def test_error_mid_set_rolls_back(self):
        self.flash.fail[2 * SECTOR] = 1                     # third sector: error after the erase
        keep = []
        self.assertFalse(self.quiet(W.do_patch_set, None, self.todo(), keep))
        self.assertEqual(keep, [])
        self.assertEqual(bytes(self.flash.img), b''.join(self.orig))

    def test_restore_failure_keeps_isp(self):
        self.flash.fail[SECTOR] = 4                         # the write and all three restores fail
        keep = []
        self.assertFalse(self.quiet(W.do_patch_set, None, self.todo(), keep))
        self.assertEqual(keep, [SECTOR])
        self.assertEqual(bytes(self.flash.img[:SECTOR]), self.orig[0])     # sector 0 was rolled back

    def test_interrupted_sector_is_recognised(self):
        new, orig = self.new[0], self.orig[0]
        part = bytes(new[:0x100]) + b'\xff' * (SECTOR - 0x100)
        self.assertEqual(W.sector_state(part, new, orig), 'interrupted')
        self.assertEqual(W.sector_state(b'\xff' * SECTOR, new, orig), 'interrupted')
        self.assertEqual(W.sector_state(b'\x00' * SECTOR, new, orig), 'other')
        self.assertEqual(W.sector_state(new, new, orig), 'new')

    def test_fill_only_sectors_first(self):
        self.assertTrue(W.fills_only(b'\x01\x02\xff', b'\xff\xff\xff'))
        self.assertFalse(W.fills_only(b'\x01\x02\xff', b'\xff\x00\xff'))

    def run_main(self, args, jid='5e6014', ops=None):
        calls = []
        ops = [] if ops is None else ops
        with tempfile.TemporaryDirectory() as d:
            for i in range(3):
                open(os.path.join(d, 'sector_%05x_new.bin' % (i * SECTOR)), 'wb').write(self.new[i])
                open(os.path.join(d, 'sector_%05x_orig.bin' % (i * SECTOR)), 'wb').write(self.orig[i])
            stubs = dict(Bus=lambda n: mock.Mock(**{'r.return_value': b'\x00'}), enter_isp=lambda b: calls.append('enter'),
                         resume=lambda b: calls.append('resume'), jedec=lambda b: bytes.fromhex(jid),
                         rdsr=lambda b, op=5: ops.append(op) or 0, wp_get=lambda b: 0, wp_set=lambda b, v: None,
                         wrsr=lambda b, a, c: None)
            with contextlib.ExitStack() as st:
                for k, v in stubs.items():
                    st.enter_context(mock.patch.object(W, k, v))
                st.enter_context(mock.patch.object(sys, 'argv', ['rtd_isp_write.py', 'patch-set', d] + args))
                st.enter_context(contextlib.redirect_stdout(io.StringIO()))
                code = 0
                try:
                    W.main()
                except SystemExit as e:
                    code = e.code
        return code, calls

    def test_main_resumes_after_rollback(self):
        self.flash.fail[2 * SECTOR] = 1
        code, calls = self.run_main([])
        self.assertEqual((code, calls), (1, ['enter', 'resume']))

    def test_main_stays_in_isp_when_a_sector_is_lost(self):
        self.flash.fail[2 * SECTOR] = 4
        code, calls = self.run_main([])
        self.assertEqual((code, calls), (1, ['enter']))
        # the same command again rewrites the interrupted sector and finishes
        code, calls = self.run_main([])
        self.assertEqual((code, calls), (0, ['enter', 'resume']))
        self.assertEqual(bytes(self.flash.img), b''.join(self.new))

    def test_unknown_flash_gets_no_35h_and_is_refused(self):
        ops = []
        code, calls = self.run_main([], jid='c22014', ops=ops)
        self.assertNotIn(0x35, ops)
        self.assertNotEqual(code, 0)
        self.assertEqual(calls, ['enter', 'resume'])
        self.assertEqual(bytes(self.flash.img), b''.join(self.orig))

    def test_main_needs_a_folder(self):
        with mock.patch.object(sys, 'argv', ['rtd_isp_write.py', 'patch-set']), \
                contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            W.main()


if __name__ == '__main__':
    unittest.main()
