#!/usr/bin/env python3
"""test_m5_sparc_mpadopt.py -- plan 930: synthetic tests of m5_sparc_mpadopt.py (expectations rebuilt here, negative cases)."""
import sys, os, unittest, hashlib, tempfile, shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_mpadopt as A
import m5_sparc_ptrace as T

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


def base_and_q01():
    os.chdir(ROOT)
    return open(A.BASE_CMD).read(), A.q01_lines()


class Tst(unittest.TestCase):
    def test_adopt_lines(self):
        base, (r, e) = base_and_q01()
        runs, exps = A.adopt_lines(base, r, e)
        br = [l for l in base.split('\n') if l.startswith('RUN ')]
        be = [l for l in base.split('\n') if l.startswith('EXPECT ')]
        self.assertEqual((len(runs), len(exps)), (450, 226))
        self.assertEqual([l.replace('V930__', 'V928__') for l in runs[:448]], br)          # only the prefix differs
        self.assertEqual([l.replace('V930__', 'V928__') for l in exps[:225]], be)
        self.assertEqual(runs[448], r[0])                                                  # the -M line unchanged
        self.assertEqual(runs[449], r[1].replace('P929q01__', 'V930__'))
        self.assertEqual(exps[-1], 'EXPECT V930__L2_140__mach_process.o')
        self.assertEqual(sum(1 for l in runs if ' -c ' in l), 226)
        self.assertEqual(sum(1 for l in runs if ' -M ' in l), 224)
        self.assertEqual(sum(l.count('V928__') + l.count('P929q01__') for l in runs + exps), 0)
        self.assertEqual((r, e), T.commands('q01'))                                        # q01_lines = the plan 929 lines = its frozen file
        with open(A.Q01_CMD) as f:
            self.assertEqual([l for l in f.read().split('\n') if l.startswith(('RUN ', 'EXPECT '))], r + e)
        with self.assertRaises(AssertionError):                                            # the q01 output name wrong
            A.adopt_lines(base, [r[0], r[1].replace('P929q01__', 'P929q02__')], e)
        with self.assertRaises(AssertionError):                                            # the lines swapped
            A.adopt_lines(base, [r[1], r[0]], e)
        with self.assertRaises(AssertionError):                                            # the q02 EXPECT
            A.adopt_lines(base, r, [e[0].replace('q01', 'q02')])
        with self.assertRaises(AssertionError):                                            # one base EXPECT dropped
            L = base.split('\n'); k = [i for i, l in enumerate(L) if l.startswith('EXPECT ')][3]
            A.adopt_lines('\n'.join(L[:k] + L[k + 1:]), r, e)
        with self.assertRaises(AssertionError):                                            # a second comment line
            A.adopt_lines(base + '# extra\n', r, e)

    def test_rename(self):
        l = ['RUN /bin/cc -O2 -c a.c -o stage/V928__x.o', 'RUN /bin/cc -M a.c', 'EXPECT V928__x.o']
        self.assertEqual(A.rename(l[:2], 'V928__', 1, 0), ['RUN /bin/cc -O2 -c a.c -o stage/V930__x.o', 'RUN /bin/cc -M a.c'])
        self.assertEqual(A.rename(l[2:], 'V928__', 0, 1), ['EXPECT V930__x.o'])
        with self.assertRaises(AssertionError):
            A.rename(['RUN /bin/cc -c a.c -o stage/P924__x.o'], 'V928__', 1, 0)            # another prefix
        with self.assertRaises(AssertionError):
            A.rename(l[:2], 'V928__', 2, 0)                                                # count differs

    def test_status_gates_residue(self):
        self.assertTrue(A.status_ok([['%02d' % i, '0'] for i in range(450)], 450))
        self.assertFalse(A.status_ok([['%02d' % i, '0'] for i in range(449)], 450))
        bad = [['%02d' % i, '0'] for i in range(450)]; bad[449] = ['449', '1']
        self.assertFalse(A.status_ok(bad, 450))
        bad = [['%02d' % i, '0'] for i in range(450)]; bad[100], bad[101] = bad[101], bad[100]
        self.assertFalse(A.status_ok(bad, 450))
        g8 = {'x86': dict(ok=True), 'sparc925': dict(ok=True)}
        self.assertTrue(A.gates_ok(dict(g8, sparc928=dict(ok=True)), g8))
        self.assertFalse(A.gates_ok(dict(g8, sparc928=dict(ok=False)), g8))
        self.assertFalse(A.gates_ok(g8, g8))
        self.assertFalse(A.gates_ok(dict(g8, sparc928=dict(ok=True), sparc929=dict(ok=True)), g8))
        self.assertFalse(A.gates_ok({'sparc928': dict(ok=True)}, g8))                       # a plan 928 name missing
        r = A.residue('OBJECT_MATCH')
        self.assertEqual(r['counts'], {'OBJECT_MATCH': 3, 'CODE+BSS_INFERRED': 2})
        self.assertEqual(A.residue('not accepted')['counts']['not accepted'], 1)

    def test_readme_decision_accept(self):
        L = ['x'] * 61
        L[45] = 'old line 46' + A.README_SENT
        self.assertTrue(A.readme_ok(L))
        self.assertTrue(A.readme_ok(L[:45] + [L[45] + ' a later sentence.'] + L[46:]))          # later appends keep it
        self.assertFalse(A.readme_ok(L[:60]))
        self.assertFalse(A.readme_ok(L[:45] + ['old line 46'] + L[46:]))
        self.assertFalse(A.readme_ok(L[:44] + [L[45], 'x'] + L[46:]))                          # in another line
        self.assertFalse(A.readme_ok(L[:45] + [L[45] + A.README_SENT] + L[46:]))
        self.assertFalse(A.readme_ok(L[:45] + [L[45]] + ['see sparc/src/bsd/kern/mach_process.c'] + L[47:]))   # the path twice
        row = '| D236 | 사용자 확정 | x ' + A.OVL_FILE + ' ' + A.DEC_CHOICE + ' |'
        self.assertTrue(A.decision_ok(['a', row, 'b']))
        self.assertFalse(A.decision_ok(['a', row, row]))
        self.assertFalse(A.decision_ok([row.replace('사용자 확정', '제안')]))
        self.assertFalse(A.decision_ok([row.replace(A.DEC_CHOICE, '보류')]))
        self.assertFalse(A.decision_ok([row.replace(A.OVL_FILE, 'x')]))
        S = {k: True for k in A.ACCEPT_KEYS}
        R = dict(supported=True, q01_sha_ok=True, q01_file_equal=True)
        self.assertTrue(A.accept(S, R))
        self.assertFalse(A.accept(S, dict(R, q01_file_equal=False)))                           # equal judgement alone is not enough
        self.assertFalse(A.accept(S, dict(R, supported=False)))
        for k in A.ACCEPT_KEYS:
            self.assertFalse(A.accept(dict(S, **{k: False}), R), k)
        self.assertFalse(A.accept(dict(S, readme_ok=None), R))

    def test_documents(self):
        os.chdir(ROOT)
        self.assertEqual(len(A.PROV_ROW), 7)
        self.assertTrue(A.PROV_ROW[5].endswith('diff ' + A.DIFF + '; file SHA-256 ' + A.OVL_SHA))
        self.assertTrue(A.PROV_ROW[5].startswith('2026-11-21 plan 930 (D236): '))
        self.assertFalse(any('\t' in c or '\n' in c for c in A.PROV_ROW))
        self.assertIn('`' + A.DIFF + '`', A.MOD_ROW)
        self.assertEqual(A.MOD_ROW.count('`v183.34/sparc/src/bsd/kern/mach_process.c`'), 1)
        self.assertTrue(A.README_SENT.endswith('`--plan 930` 부터 스테이징됩니다.'))
        self.assertNotIn('sparc/src/vm/vm_unix.c', A.README_SENT + A.MOD_ROW)               # the plan 928 tool counts that path (m5_sparc_vuadopt.py:121, :293)
        with open(A.OVL_FILE, 'rb') as f:
            self.assertEqual(hashlib.sha256(f.read()).hexdigest(), A.OVL_SHA)
        self.assertEqual(A.q01_sha(), A.q01_sha())
        with open(A.Q01_OBJ[0], 'rb') as f:
            self.assertEqual(hashlib.sha256(f.read()).hexdigest(), A.q01_sha())

    def test_output_manifest(self):
        d = tempfile.mkdtemp(dir=os.path.join(ROOT, 'scratch'))
        try:
            os.makedirs(os.path.join(d, 'out', '_log'))
            for n, b in (('V930__a.o', b'a'), ('_log/status', b'00 0\n')):
                with open(os.path.join(d, 'out', n), 'wb') as f:
                    f.write(b)
            def man(lines):
                with open(os.path.join(d, 'output.manifest'), 'w') as f:
                    f.write('\n'.join(lines) + '\n')
            H = lambda b: hashlib.sha256(b).hexdigest()
            good = ['%s 1 stage/V930__a.o' % H(b'a'), '%s 5 stage/_log/status' % H(b'00 0\n')]
            man(good)
            from m5_sparc_vuadopt import output_manifest_ok
            self.assertTrue(output_manifest_ok(d, ['V930__a.o']))
            self.assertFalse(output_manifest_ok(d, ['V930__b.o']))                             # an EXPECT name missing
            man(good[:1])
            self.assertFalse(output_manifest_ok(d, ['V930__a.o']))                             # a published file not listed
            man(['%s 1 stage/V930__a.o' % H(b'b')] + good[1:])
            self.assertFalse(output_manifest_ok(d, ['V930__a.o']))                             # SHA differs
        finally:
            shutil.rmtree(d)


if __name__ == '__main__':
    unittest.main(verbosity=2)
