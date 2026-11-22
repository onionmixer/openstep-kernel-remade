#!/usr/bin/env python3
"""test_m5_sparc_vuadopt.py -- plan 928: synthetic tests of m5_sparc_vuadopt.py (expectations rebuilt here, negative cases)."""
import sys, os, unittest, hashlib, tempfile, shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_vuadopt as A
import m5_sparc_procdup as Q

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


def base_and_p01():
    os.chdir(ROOT)
    return open(A.BASE_CMD).read(), A.p01_lines()


class T(unittest.TestCase):
    def test_adopt_lines(self):
        base, (r, e) = base_and_p01()
        runs, exps = A.adopt_lines(base, r, e)
        br = [l for l in base.split('\n') if l.startswith('RUN ')]
        be = [l for l in base.split('\n') if l.startswith('EXPECT ')]
        self.assertEqual((len(runs), len(exps)), (448, 225))
        self.assertEqual([l.replace('V928__', 'V925__') for l in runs[:446]], br)          # only the prefix differs
        self.assertEqual([l.replace('V928__', 'V925__') for l in exps[:224]], be)
        self.assertEqual(runs[446], r[0])                                                  # the -M line unchanged
        self.assertEqual(runs[447], r[1].replace('P927p01__', 'V928__'))
        self.assertEqual(exps[-1], 'EXPECT V928__L2_160__vm_unix.o')
        self.assertEqual(sum(1 for l in runs if ' -c ' in l), 225)
        self.assertEqual(sum(1 for l in runs if ' -M ' in l), 223)
        self.assertEqual(sum(l.count('V925__') for l in runs + exps), 0)
        self.assertEqual((r, e), Q.commands())                                             # p01_lines = the plan 927 lines = its frozen file
        with open(os.path.join('08_build/runs/tools', Q.RID + '.cmd')) as f:
            self.assertEqual([l for l in f.read().split('\n') if l.startswith(('RUN ', 'EXPECT '))], r + e)
        with self.assertRaises(AssertionError):                                            # the p01 output name wrong
            A.adopt_lines(base, [r[0], r[1].replace('P927p01__', 'P926a00__')], e)
        with self.assertRaises(AssertionError):                                            # the lines swapped
            A.adopt_lines(base, [r[1], r[0]], e)
        with self.assertRaises(AssertionError):                                            # one base EXPECT dropped
            L = base.split('\n'); k = [i for i, l in enumerate(L) if l.startswith('EXPECT ')][3]
            A.adopt_lines('\n'.join(L[:k] + L[k + 1:]), r, e)
        with self.assertRaises(AssertionError):                                            # a second comment line
            A.adopt_lines(base + '# extra\n', r, e)

    def test_rename(self):
        l = ['RUN /bin/cc -O2 -c a.c -o stage/V925__x.o', 'RUN /bin/cc -M a.c', 'EXPECT V925__x.o']
        self.assertEqual(A.rename(l[:2], 'V925__', 1, 0), ['RUN /bin/cc -O2 -c a.c -o stage/V928__x.o', 'RUN /bin/cc -M a.c'])
        self.assertEqual(A.rename(l[2:], 'V925__', 0, 1), ['EXPECT V928__x.o'])
        with self.assertRaises(AssertionError):
            A.rename(['RUN /bin/cc -c a.c -o stage/P924__x.o'], 'V925__', 1, 0)            # another prefix
        with self.assertRaises(AssertionError):
            A.rename(l[:2], 'V925__', 2, 0)                                                # count differs

    def test_status_gates_residue(self):
        self.assertTrue(A.status_ok([['%02d' % i, '0'] for i in range(448)], 448))
        self.assertFalse(A.status_ok([['%02d' % i, '0'] for i in range(447)], 448))
        bad = [['%02d' % i, '0'] for i in range(448)]; bad[447] = ['447', '1']
        self.assertFalse(A.status_ok(bad, 448))
        bad = [['%02d' % i, '0'] for i in range(448)]; bad[100], bad[101] = bad[101], bad[100]
        self.assertFalse(A.status_ok(bad, 448))
        g5 = {'x86': dict(ok=True), 'sparc923': dict(ok=True)}
        self.assertTrue(A.gates_ok(dict(g5, sparc925=dict(ok=True)), g5))
        self.assertFalse(A.gates_ok(dict(g5, sparc925=dict(ok=False)), g5))
        self.assertFalse(A.gates_ok(g5, g5))
        self.assertFalse(A.gates_ok(dict(g5, sparc925=dict(ok=True), sparc926=dict(ok=True)), g5))
        r = A.residue('OBJECT_MATCH')
        self.assertEqual(r['counts'], {'OBJECT_MATCH': 2, 'not compiled': 1, 'CODE+BSS_INFERRED': 2})
        self.assertEqual(A.residue('not accepted')['counts']['not accepted'], 1)

    def test_readme_and_accept(self):
        L = ['x'] * 61
        L[45] = 'old line 46' + A.README_SENT
        self.assertTrue(A.readme_ok(L))
        self.assertTrue(A.readme_ok(L[:45] + [L[45] + ' a later sentence.'] + L[46:]))          # later appends keep it
        self.assertFalse(A.readme_ok(L[:60]))
        self.assertFalse(A.readme_ok(L[:45] + ['old line 46'] + L[46:]))
        self.assertFalse(A.readme_ok(L[:44] + [L[45], 'x'] + L[46:]))                          # in another line
        self.assertFalse(A.readme_ok(L[:45] + [L[45] + A.README_SENT] + L[46:]))
        S = {k: True for k in A.ACCEPT_KEYS}
        R = dict(supported=True, p01_sha_ok=True, p01_file_equal=True)
        self.assertTrue(A.accept(S, R))
        self.assertFalse(A.accept(S, dict(R, p01_file_equal=False)))                           # equal judgement alone is not enough
        self.assertFalse(A.accept(S, dict(R, supported=False)))
        for k in A.ACCEPT_KEYS:
            self.assertFalse(A.accept(dict(S, **{k: False}), R), k)
        self.assertFalse(A.accept(dict(S, readme_ok=None), R))

    def test_documents(self):
        os.chdir(ROOT)
        self.assertEqual(len(A.PROV_ROW), 7)
        self.assertTrue(A.PROV_ROW[5].endswith('diff ' + A.DIFF + '; file SHA-256 ' + A.OVL_SHA))
        self.assertTrue(A.PROV_ROW[5].startswith('2026-11-20 plan 928 (D235): '))
        self.assertFalse(any('\t' in c or '\n' in c for c in A.PROV_ROW))
        self.assertIn('`' + A.DIFF + '`', A.MOD_ROW)
        self.assertTrue(A.README_SENT.endswith('`--plan 928` 부터 스테이징됩니다.'))
        with open(A.OVL_FILE, 'rb') as f:
            self.assertEqual(hashlib.sha256(f.read()).hexdigest(), A.OVL_SHA)

    def test_output_manifest(self):
        d = tempfile.mkdtemp(dir=os.path.join(ROOT, 'scratch'))
        try:
            os.makedirs(os.path.join(d, 'out', '_log'))
            for n, b in (('V928__a.o', b'a'), ('_log/status', b'00 0\n')):
                with open(os.path.join(d, 'out', n), 'wb') as f:
                    f.write(b)
            def man(lines):
                with open(os.path.join(d, 'output.manifest'), 'w') as f:
                    f.write('\n'.join(lines) + '\n')
            H = lambda b: hashlib.sha256(b).hexdigest()
            good = ['%s 1 stage/V928__a.o' % H(b'a'), '%s 5 stage/_log/status' % H(b'00 0\n')]
            man(good)
            self.assertTrue(A.output_manifest_ok(d, ['V928__a.o']))
            self.assertFalse(A.output_manifest_ok(d, ['V928__b.o']))                            # an EXPECT name missing
            man(good[:1])
            self.assertFalse(A.output_manifest_ok(d, ['V928__a.o']))                            # a published file not listed
            man(['%s 1 stage/V928__a.o' % H(b'b')] + good[1:])
            self.assertFalse(A.output_manifest_ok(d, ['V928__a.o']))                            # SHA differs
            man(good + good[:1])
            with self.assertRaises(AssertionError):
                A.output_manifest_ok(d, ['V928__a.o'])                                          # duplicate entry
        finally:
            shutil.rmtree(d)


if __name__ == '__main__':
    unittest.main(verbosity=2)
