#!/usr/bin/env python3
"""test_m5_sparc_dfsp.py -- plan 1048: tests of m5_sparc_dfsp.py (the forms made from the 07 texts, the marked lines, the lines, negative cases)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_dfsp as X

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
rd = lambda p: open(os.path.join(ROOT, p), encoding='latin1').read()


class T(unittest.TestCase):
    def test_vers(self):
        v = X.make('vers', '')
        self.assertIn('RELEASE_SPARC\\n";', v)
        s = v.split('char version[] = "')[1].split('";')[0].replace('\\n', '\n').encode()
        self.assertEqual(len(s) + 1, 100)
        self.assertIn(s + b'\0', open(os.path.join(ROOT, '03_original/sparc/binaries/mach_kernel'), 'rb').read())

    def test_marked(self):
        for u in ('init_sysent', 'vfs_conf'):
            a, b = rd(X.FROM07[u]), X.make(u, rd(X.FROM07[u]))
            new = [l for l in b.splitlines() if l not in a.splitlines()]
            self.assertTrue(new and all(X.MK in l for l in new), u)
            self.assertTrue(all(l in b.splitlines() for l in a.splitlines()), u)      # every 07 line kept (under #if !sparc where changed)
        self.assertIn('\tsyss(indir,1),', X.make('init_sysent', rd(X.FROM07['init_sysent'])))

    def test_conf(self):
        c = X.make('conf', rd(X.FROM07['conf']))
        self.assertIn('bsd/dev/sparc/conf.c (plan 1048, SPARC)', c)
        self.assertEqual(c.count('NO_BDEVICE'), rd(X.FROM07['conf']).count('NO_BDEVICE') - 1)
        self.assertEqual(c.count('NO_CDEVICE'), rd(X.FROM07['conf']).count('NO_CDEVICE') - 1)
        self.assertIn('\tsdioctl,\tnulldev,\tseltrue\n', c)
        self.assertIn('zsopen(), zsclose(), zsread(), zswrite(), zsioctl(), zsselect();', c)

    def test_edit_refuses(self):
        self.assertRaises(AssertionError, X.edit, 'a a', [('a', 'b')])
        self.assertRaises(AssertionError, X.make, 'vfs_conf', 'no such text')

    def test_lines(self):
        os.chdir(ROOT)
        R, E = X.lines('01')
        self.assertEqual((len(R), len(E)), (8, 4))
        self.assertEqual(R[7].split()[-4:], ['-c', 'src/src/bsd/dev/sparc/conf.c', '-o', 'stage/P1048p01__conf.o'])
        self.assertEqual(R[6].split()[-2:], ['-M', 'src/src/bsd/dev/sparc/conf.c'])
        self.assertTrue(all(r.startswith('RUN /bin/cc -arch sparc ') for r in R))


if __name__ == '__main__':
    unittest.main()
