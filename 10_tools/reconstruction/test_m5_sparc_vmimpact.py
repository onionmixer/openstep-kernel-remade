#!/usr/bin/env python3
"""synthetic tests of the pure parts of m5_sparc_vmimpact.py (plan 831)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_vmimpact as V
import m5_sparc_probe as P


class T(unittest.TestCase):
    def test_rename(self):
        L = ['# c', 'RUN /bin/cc -c src/src/a.c -o stage/V815__a.o', 'RUN /bin/cc -M src/src/a.c', 'EXPECT V815__a.o']
        n, o, e = V.rename_cmd(L)
        self.assertEqual(n, ['# c', 'RUN /bin/cc -c src/src/a.c -o stage/P831_V815__a.o', 'RUN /bin/cc -M src/src/a.c', 'EXPECT P831_V815__a.o'])
        self.assertEqual((o, e), (1, 1))
        with self.assertRaises(AssertionError):
            V.rename_cmd(['RUN /bin/cc -c x.c -o stage/sub/a.o'])

    def test_source_of(self):
        self.assertEqual(V.source_of(['/bin/cc', '-Isrc/src', '-c', 'src/src/vm/vm_pager.c', '-o', 'stage/x.o']), 'src/vm/vm_pager.c')
        self.assertEqual(V.source_of(['/bin/cc', '-c', 'src/src/machdep/m68k/locore.s']), 'src/machdep/m68k/locore.s')

    def test_vnode_edit(self):
        t = '\n'.join(['x'] * 1187 + ['void', 'vnode_dealloc(pager)', 'void', 'y'])
        es = [e for e in V.EDITS if e[1] == V.VNC]
        n = P.apply_edits(t, es, 'sparc').split('\n')
        self.assertEqual(n[1187:1191], ['boolean_t', 'vnode_dealloc(pager)', 'void', 'y'])
        self.assertEqual(V.CHANGED, ['src/vm/vm_pager.c', 'src/vm/vm_pager.h', 'src/vm/vnode_pager.c', 'src/vm/vnode_pager.h'])

    def test_rename_old(self):                                     # plan 832
        n, o, e = V.rename_cmd(['RUN /bin/cc -c src/src/a.c -o stage/V815__a.o', 'EXPECT V815__a.o'], 'V832__', 'V815__')
        self.assertEqual(n, ['RUN /bin/cc -c src/src/a.c -o stage/V832__a.o', 'EXPECT V832__a.o'])
        with self.assertRaises(AssertionError):
            V.rename_cmd(['EXPECT M5_a.o'], 'V832__', 'V815__')

    def test_map_diag(self):
        vl = [1, 2, 6, 7]                                          # stage lines 3-5 are a removed 07 side
        e = 'src/src/vm/x.c: In function `f\':\nsrc/src/vm/x.c:7: warning: w\nsrc/src/vm/x.c:4: warning: v\nsrc/src/vm/y.c:7: warning: u'
        self.assertEqual(V.map_diag(e, {'src/vm/x.c': vl}),
                         'src/src/vm/x.c: In function `f\':\nsrc/src/vm/x.c:4: warning: w\nsrc/src/vm/x.c:4: warning: v\nsrc/src/vm/y.c:7: warning: u')


if __name__ == '__main__':
    unittest.main()
