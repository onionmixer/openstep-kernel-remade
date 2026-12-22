#!/usr/bin/env python3
"""tests of m7_sparc_inputs.py (plan 1099): python3 10_tools/reconstruction/test_m7_sparc_inputs.py"""
import contextlib, hashlib, io, json, os, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m7_sparc_inputs as T

H = lambda b: hashlib.sha256(b).hexdigest()


class Case(unittest.TestCase):
    def tree(self, d, lists, commands=None):
        """a stage of four files and a finished run of two commands"""
        files = {'src/a.c': ('07_kernel/src/a.c', b'a'), 'src/used.h': (T.SDK_FROM + 'bsd/sparc/types.h', b'u'),
                 'src/unused.h': ('darwin01/kernel/x.h', b'n'), 'src/own.h': ('07_kernel/src/own.h', b'o')}
        st = os.path.join(d, 'st')
        for k, (o, b) in files.items():
            os.makedirs(os.path.dirname(os.path.join(st, k)), exist_ok=True)
            with open(os.path.join(st, k), 'wb') as f:
                f.write(b)
        with open(st + '.manifest.json', 'w') as f:
            json.dump(dict(files=[[k, o, H(b)] for k, (o, b) in files.items()]), f)
        run = os.path.join(d, 'r1')
        os.makedirs(run + '/out/_log')
        with open(run + '/run.cmd', 'w') as f:
            f.write(commands or 'RUN /bin/cc -M src/src/a.c\nRUN /bin/cc -c src/src/a.c -o stage/a.o\nEXPECT a.o\n')
        with open(run + '/out/_log/00.out', 'w') as f:
            f.write(lists)
        return st, run

    def test_stage_name(self):
        f = lambda p, c='': T.stage_name(p, c, 'r1')
        self.assertEqual(f('src/src/a.c'), 'src/a.c')
        self.assertEqual(f('../b.h', 'src/src/kern'), 'src/b.h')
        self.assertEqual(f('/ndrv/openstep-kernel-remade/08_build/runs/r1/src/src/a.c'), 'src/a.c')
        self.assertEqual(f(T.OBJC_ROOT + 'driverkit/x.m'), 'src/driverkit/x.m')
        self.assertTrue(f('/usr/include/x.h').startswith('/usr'))

    def test_stage_drops_only_unlisted_files_from_outside(self):
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            st, run = self.tree(d, 'a.o: src/src/a.c \\\n src/src/used.h\n')
            T.cmd_stage(st, run, d + '/new')
            m = json.load(open(d + '/new.manifest.json'))
            self.assertEqual([f[0] for f in m['dropped']], ['src/unused.h'])
            self.assertEqual(sorted(f[0] for f in m['files']), ['src/a.c', 'src/own.h', 'src/used.h'])
            self.assertFalse(os.path.exists(d + '/new/src/unused.h'))

    def test_stage_refuses(self):
        for lists in ('a.o: src/src/a.c /usr/include/x.h\n', 'no list\n'):
            with tempfile.TemporaryDirectory() as d:
                st, run = self.tree(d, lists)
                with self.assertRaises(AssertionError):
                    T.cmd_stage(st, run, d + '/new')

    @unittest.skipUnless(os.path.isdir(os.path.join(T.REPO, '08_build/runs/m7p1099-min/out')), 'needs the local runs')
    def test_real_run(self):
        rec = os.path.join(T.REPO, '09_validation/reconstruction/m7-sparc-p1099-inputs-20261223.json')
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            run = os.path.join(T.REPO, '08_build/runs/m7p1099-min')
            self.assertEqual(T.cmd_compare(run, os.path.join(T.REPO, '08_build/runs/tools/m7p1099-stage'), d + '/o'), 0)
            self.assertEqual(open(d + '/o').read(), open(rec).read())
            # another stage list (one hash changed) must not be accepted
            m = T.manifest(os.path.join(T.REPO, '08_build/runs/tools/m7p1099-stage'))
            m['files'][0][2] = '0' * 64
            json.dump(m, open(d + '/x.manifest.json', 'w'))
            self.assertEqual(T.cmd_compare(run, d + '/x', d + '/p'), 1)


if __name__ == '__main__':
    unittest.main()
