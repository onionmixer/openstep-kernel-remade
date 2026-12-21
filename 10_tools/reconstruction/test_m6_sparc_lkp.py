#!/usr/bin/env python3
"""test_m6_sparc_lkp.py -- plan 1051: tests of m6_sparc_lkp.py (the command lines against the x86 table, the stage manifest, the -M mapping,
names, the judgement on the m6p1051-sparc-p01 run, negative cases)."""
import os, shutil, sys, tempfile, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m6_sparc_lkp as K

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


class T(unittest.TestCase):
    def setUp(self):
        os.chdir(ROOT)

    def test_names(self):
        self.assertEqual(K.UNITS, ('NXSpinLock', 'NXConditionLock', 'NXLock'))
        self.assertEqual(K.out('01', 'NXLock', 'O2'), 'P1051p01__NXLock_O2.o')
        self.assertEqual(K.rid('01'), 'm6p1051-sparc-p01')
        self.assertEqual(K.stage_dir('01'), '08_build/runs/tools/m6p1051-p01-stage')
        for bad in ('1', '001', 'aa'):
            with self.assertRaises(AssertionError):
                K.it(bad)
        with self.assertRaises(AssertionError):
            K.out('01', 'NXLock', 'O1')
        self.assertTrue(K.texts_ok())

    def test_lines(self):
        X = K.x86_rows()
        r, e = K.lines('01')
        self.assertEqual((len(r), len(e)), (12, 6))
        for j, u in enumerate(K.UNITS):
            for k, lv in enumerate(K.OPTS):
                dep, comp = r[4 * j + 2 * k], r[4 * j + 2 * k + 1]
                w = X[u].split()
                c = comp.split()
                self.assertEqual(c[:2], ['RUNIN', 'src/src/driverkit/libDriver'])
                c = c[2:]
                self.assertEqual(len(c), len(w))
                diff = [(a, b) for a, b in zip(w, c) if a != b]
                self.assertEqual(diff, [('i386', 'sparc')] + ([('-O3', '-O2')] if lv == 'O2' else []) + [('@R/stage/F__%s.o' % u, '@R/stage/' + K.out('01', u, lv))])
                self.assertEqual(dep.split()[:2], ['RUNIN', 'src/src/driverkit/libDriver'])
                self.assertEqual(dep.split()[-2:], ['-M', 'Kernel/%s.m' % u])
                self.assertEqual(dep.split()[2:-2], comp.split()[2:-4])
                self.assertEqual(e[2 * j + k], 'EXPECT ' + K.out('01', u, lv))

    def test_stage(self):
        w = K.stage_check('01')
        self.assertEqual(len(w), 958)
        m = K.manifest('01')
        self.assertEqual(m['added'], sorted(K.REL.values()))
        for u in K.UNITS:
            self.assertEqual(w[K.REL[u]], K.SHA07[u])

    def test_deps(self):
        pre = '/ndrv/openstep-kernel-remade/08_build/runs/m6p1051-sparc-p01/src/'
        t, d = K.deps('01', 'NXLock.o: Kernel/NXLock.m \\\n  %snextdev/machkit/NXLock.h \\\n  /usr/include/x.h\n' % pre)
        self.assertEqual((t, d), ('NXLock.o:', ['src/driverkit/libDriver/Kernel/NXLock.m', 'nextdev/machkit/NXLock.h', '?/usr/include/x.h']))

    def test_compare(self):
        tmp = tempfile.mkdtemp(prefix='t1051', dir='scratch/p1051')
        try:
            ok = K.compare('01', os.path.join(tmp, 'c.json'))
        finally:
            shutil.rmtree(tmp)
        self.assertTrue(ok)

    def test_integrity_counts_runin(self):
        c, names = K.integrity('01')
        self.assertTrue(all(c.values()), c)
        self.assertEqual(len(K.run_lines(K.rid('01'))), 12)
        self.assertEqual(len(names), 6)


if __name__ == '__main__':
    unittest.main()
