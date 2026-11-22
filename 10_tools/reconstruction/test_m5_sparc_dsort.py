#!/usr/bin/env python3
"""synthetic tests of m5_sparc_dsort.py (plan 840)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_dsort as D


def lines():
    L = ['x%d' % i for i in range(1, 200)]
    L[54], L[55], L[133], L[135] = D.L55, D.L56, D.L134, D.L136
    return L


def rel(a, t, ext=True, sym=3):
    return dict(scattered=False, address=a, symbolnum=sym, pcrel=(t == 5), length=2, extern=ext, type=t)


def obj(text_syms, relocs, size, common=(('_c', 8),), undef=('_u',), stabs=('disksort:F1',)):
    sy = [dict(name=n, type=15, ext=True, sect=1, desc=0, value=v, kind='SECT', stab=False) for n, v in text_syms]
    sy += [dict(name=n, type=1, ext=True, sect=0, desc=0, value=v, kind='COMMON', stab=False) for n, v in common]
    sy += [dict(name=n, type=1, ext=True, sect=0, desc=0, value=0, kind='UNDF', stab=False) for n in undef]
    sy += [dict(name=n, type=36, ext=False, sect=1, desc=1, value=0, kind='STAB', stab=True) for n in stabs]
    return dict(sections=[dict(segname='__TEXT', sectname='__text', size=size, offset=0, relocs=relocs)], symbols=sy)


class T(unittest.TestCase):
    def test_edit(self):
        L = lines()
        n = D.edit('\n'.join(L)).split('\n')
        self.assertEqual(n[54], D.OPEN)
        self.assertEqual(n[55:135], L[54:134])
        self.assertEqual(n[135], D.CLOSE)
        self.assertEqual(n[137], D.L136)
        self.assertEqual(len(n), len(L) + 2)
        with self.assertRaises(AssertionError):
            D.edit('\n'.join(['y'] * 200))

    def test_stderr_map(self):
        self.assertEqual([D.old_line(n) for n in (1, 54, 55, 56, 135, 136, 137, 200)], [1, 54, None, 55, 134, None, 135, 198])
        s = 'a/ufs_dsort.c:200: warning: x\nb/ufs_dsort.c:10: y\n'
        self.assertEqual(D.map_stderr(s), 'a/ufs_dsort.c:198: warning: x\nb/ufs_dsort.c:10: y\n')
        with self.assertRaises(AssertionError):
            D.map_stderr('ufs_dsort.c:136: z')

    def test_shifted(self):
        cut = D.CUT
        cb = bytes(range(256)) * 2
        c = obj([('_disksort', 0), ('_a', cut), ('_b', cut + 8)],
                [rel(cut + 4, 2, sym=4), dict(rel(0x123, 1, ext=False, sym=0xffffff)), rel(cut + 8, 5, ext=False, sym=1)], 2 * cut)
        # external HI22 to _u: index 4 in the control (_disksort _a _b _c _u), 3 in the new object
        n = obj([('_a', 0), ('_b', 8)], [rel(4, 2, sym=3), dict(rel(0x123, 1, ext=False, sym=0xffffff)), rel(8, 5, ext=False, sym=1)], cut,
                stabs=())
        R = D.shifted_checks(c, n, cb, cb[cut:])
        self.assertTrue(R['text_bytes_equal'] and R['relocs_equal'] and R['text_symbols_ok'] and R['common_equal'])
        self.assertTrue(R['text_equal_modulo_ext_calls'])
        self.assertEqual(R['control_relocs_dropped'], 0)
        self.assertEqual(R['stabs']['disksort_F'], [])
        # a PAIR payload moved by the shift must fail
        n2 = obj([('_a', 0), ('_b', 8)], [rel(4, 2, sym=3), dict(rel(0x123 - cut, 1, ext=False, sym=0xffffff)), rel(8, 5, ext=False, sym=1)], cut)
        self.assertFalse(D.shifted_checks(c, n2, cb, cb[cut:])['relocs_equal'])
        # a symbol value not shifted must fail; a changed common size must fail
        n3 = obj([('_a', cut), ('_b', 8)], n['sections'][0]['relocs'], cut, common=(('_c', 4),))
        R3 = D.shifted_checks(c, n3, cb, cb[cut:])
        self.assertFalse(R3['text_symbols_ok'])
        self.assertFalse(R3['common_equal'])
        # a byte change must fail
        nb = bytearray(cb[cut:]); nb[5] ^= 1
        self.assertFalse(D.shifted_checks(c, n, cb, bytes(nb))['text_equal_modulo_ext_calls'])

    def test_ext_call(self):
        import struct
        cut = D.CUT
        w = lambda d: struct.pack('>I', 0x40000000 | (d & 0x3fffffff))
        # control: _disksort [0, cut), _a with an external call at +cut (field -cut/4); symbols _disksort 0, _a 1,
        # _c 2 (COMMON), disksort:F1 3 (STAB), _x 4 (UNDF)
        c = obj([('_disksort', 0), ('_a', cut)], [], cut + 8, undef=())
        c['symbols'].append(dict(name='_x', type=1, ext=True, sect=0, desc=0, value=0, kind='UNDF', stab=False))
        c['sections'][0]['relocs'] = [rel(cut, 5, sym=4)]
        cb = b'\0' * cut + w(-cut // 4) + b'\1\2\3\4'
        # new: _a 0, _c 1, _x 2; the call at +0 has field 0
        n = obj([('_a', 0)], [rel(0, 5, sym=2)], 8, undef=('_x',), stabs=())
        R = D.shifted_checks(c, n, cb, w(0) + b'\1\2\3\4')
        self.assertTrue(R['relocs_equal'] and R['ext_calls_moved_by_cut'] and R['text_equal_modulo_ext_calls'])
        self.assertFalse(R['text_bytes_equal'])
        # a call field moved by any other amount must fail
        self.assertFalse(D.shifted_checks(c, n, cb, w(1) + b'\1\2\3\4')['text_equal_modulo_ext_calls'])
        # the wrong symbol name must fail
        n3 = obj([('_a', 0)], [rel(0, 5, sym=2)], 8, undef=('_y',), stabs=())
        self.assertFalse(D.shifted_checks(c, n3, cb, w(0) + b'\1\2\3\4')['relocs_equal'])

if __name__ == '__main__':
    unittest.main()
