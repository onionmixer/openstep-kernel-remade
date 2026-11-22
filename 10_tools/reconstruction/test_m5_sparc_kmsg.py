#!/usr/bin/env python3
"""synthetic test of m5_sparc_kmsg.py (plan 905)."""
import os, sys, copy, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_kmsg as U
import m5_sparc_probe3 as R
import m5_sparc_probe as P

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
BASES = ('08_build/runs/tools/m3p904-stage', '08_build/runs/tools/m4p848-stage', '08_build/runs/s6ln-g1a/src')


class T(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(HERE, U.MAIN), encoding='latin1') as f:
            self.m = f.read()
        self.L = self.m.split('\n')

    def expected(self, vid):                                         # typed here from 1-based line numbers
        L = list(self.L)
        drop = {'e01': {1435, 1437, 1451, 1454}, 'e02': {1435, 1437, 1451, 1454, 2817, 2819, 2854, 2857}, 'e03': {1435, 1437, 1451, 1453, 1454},
                'e04': {1435, 1437, 1451, 1452, 1454}, 'e05': {1435, 1437}, 'e06': {1435, 1437, 1451, 1454}}[vid]
        for k in drop:
            self.assertIn(L[k - 1], ('#if\t!MACH_OLD_VM_COPY\t/* plan 269 */', '#endif') if k not in (1452, 1453) else (L[k - 1],))
        out = [l for i, l in enumerate(L, 1) if i not in drop]
        if vid == 'e06':                                             # complex, mr, the pair, then the blank line
            i = out.index('\tboolean_t use_page_lists, steal_pages;')
            self.assertEqual(out[i - 1:i + 3], ['\tboolean_t complex;', '\tboolean_t use_page_lists, steal_pages;', '', '\tmach_msg_return_t mr;'])
            out[i:i + 3] = ['\tmach_msg_return_t mr;', '\tboolean_t use_page_lists, steal_pages;', '']
        return '\n'.join(out)

    def test_variants(self):
        self.assertEqual(list(U.VARIANTS905), ['e00', 'e01', 'e02', 'e03', 'e04', 'e05', 'e06'])
        for b in BASES:
            with open(os.path.join(HERE, b, U.IK), encoding='latin1') as f:
                self.assertEqual(f.read(), self.m, b)
        self.assertEqual(U.check_text(self.m, 'e00'), self.m)
        for vid in list(U.VARIANTS905)[1:]:
            for arch in R.ARCHS:
                t = U.check_text(self.m, vid, arch)
                self.assertEqual(t, self.expected(vid), (vid, arch))
                self.assertEqual(len(t.split('\n')) - 1, U.NEW_LINES[vid])
        t1 = U.check_text(self.m, 'e01')
        self.assertEqual(t1.count('#if\t!MACH_OLD_VM_COPY\t/* plan 269 */'), self.m.count('#if\t!MACH_OLD_VM_COPY\t/* plan 269 */') - 2)
        self.assertEqual(U.check_text(self.m, 'e02').count('#if\t!MACH_OLD_VM_COPY\t/* plan 269 */'), self.m.count('#if\t!MACH_OLD_VM_COPY\t/* plan 269 */') - 4)

    def test_rejects(self):
        J, L = '\n'.join, self.L
        for bad in (J(L[:1450] + [''] + L[1450:-1] + L[-1:]), self.m + '\n', J(L[:1435] + ['\tboolean_t  use_page_lists, steal_pages;'] + L[1436:])):
            with self.assertRaises(AssertionError):
                U.check_text(bad, 'e01')
        moved = J(L[:1400] + [''] + L[1400:-2] + L[-1:])              # same text one line lower: the block line check fails
        with self.assertRaises(AssertionError):
            P.apply_edits(moved, U.VARIANTS905['e01'][1], 'sparc')
        dup = J(L[:2000] + L[1448:1454] + L[2000:])                   # the 1449-1454 block twice: not unique
        with self.assertRaises(AssertionError):
            P.apply_edits(dup, U.VARIANTS905['e01'][1], 'sparc')
        with self.assertRaises(AssertionError):                                      # the 1434 line missing: no B1 block at 1434
            P.apply_edits(J(L[:1433] + L[1434:]), U.VARIANTS905['e05'][1], 'sparc')

    def test_install_isolation(self):
        import m5_sparc_mloader as ML
        before = {k: copy.deepcopy(v) for k, v in R.CONF.items() if k not in (903, 905)}
        cm, rr, bs, prev = dict(R.CMDS), dict(R.REFRUN), dict(R.BASE), (R.PLAN, R.VARIANTS, R.SRC, R.CTRL)
        try:
            self.assertEqual(U.install(), prev[0])
            self.assertEqual((R.PLAN, R.SRC, R.CTRL), (905, U.IK, 'e00'))
            ML.install()
            self.assertEqual((R.PLAN, R.SRC, R.CTRL), (903, ML.ML, 'd00'))
            self.assertEqual(U.install(), 903)
            self.assertIs(R.VARIANTS, U.VARIANTS905)
            self.assertEqual(R.rid('m68k', 'e03'), 'm5p905-m68k-e03')
            self.assertEqual(R.outname('e00', ['-o', 'stage/L2_192__ipc_kmsg.o']), 'p905_e00__L2_192__ipc_kmsg.o')
            self.assertEqual(R.manifest(), os.path.join(R.TOOLS, 'm5p905-stage.manifest.json'))
            self.assertEqual(R.base_of('sparc'), '08_build/runs/tools/m3p904-stage')
            self.assertEqual(R.ref_of('sparc', ['-o', 'x']), '08_build/runs/m3p832-cc/out/V832__L2_192__ipc_kmsg.o')
            self.assertEqual(R.ref_of('m68k', ['-o', 'stage/M5_ipc_kmsg.o']), '08_build/runs/m7p787-cc1/out/M5_ipc_kmsg.o')
            R.CONF[905] = dict(U.CONF905)
            with self.assertRaises(AssertionError):
                U.install()
            R.CONF[905] = U.CONF905
        finally:
            R.set_plan(prev[0])
        self.assertEqual((R.PLAN, R.VARIANTS, R.SRC, R.CTRL), prev)
        self.assertEqual({k: v for k, v in R.CONF.items() if k not in (903, 905)}, before)
        self.assertEqual((dict(R.CMDS), dict(R.REFRUN), dict(R.BASE)), (cm, rr, bs))

    def test_finalize_gates(self):
        from m5_sparc_probe2 import conclude

        def rec(sup=True, names=True, stderr=(True, True, True), x86='preserved', m68k='preserved'):
            res = {a: dict(stderr_equal_to_control=s) for a, s in zip(R.ARCHS, stderr)}
            res['sparc'].update(supported=sup, functions_same_names=names)
            res['x86']['verdict'], res['m68k']['verdict'] = x86, m68k
            c = conclude(sup, x86, m68k)
            return dict(variants={'e01': dict(results=res, conclusion=c)}, summary=dict(variants={'e01': dict(conclusion=c)}))
        self.assertEqual(U.finalize(rec(), True)['summary']['supported'], ['e01'])
        for r, fp in ((rec(sup=False), True), (rec(names=False), True), (rec(stderr=(True, True, False)), True), (rec(), False)):
            f = U.finalize(r, fp)
            self.assertEqual((f['summary']['supported'], f['variants']['e01']['conclusion'], f['summary']['variants']['e01']['conclusion']),
                             ([], 'not supported', 'not supported'))
        self.assertEqual(U.finalize(rec(x86='conflict'), True)['summary']['variants']['e01']['conclusion'], 'SPARC only (x86 conflict)')

    def test_guards(self):
        prev = R.PLAN
        try:
            U.install()
            fs = U.cmd_files()
            self.assertEqual((len(fs), len(set(fs))), (21, 21))
        finally:
            R.set_plan(prev)
        with self.assertRaises(AssertionError):
            U.cmd_compare(os.path.join(HERE, U.MAIN))
        R.set_plan(prev)

    def test_changes_906(self):                                 # plan 906
        import m5_sparc_mloader as ML
        cwd = os.getcwd()
        os.chdir(HERE)
        try:
            mc = {ML.KEY: ['NOT_MATCH', 'OBJECT_MATCH']}
            c = U.changes_906({}, mc)
            self.assertEqual(c, ML.changes_904({}) + [mc])
            self.assertEqual(len(c), 19)
            self.assertFalse(any(U.KEY in x for x in c))
            for bad in (({}, {}), ({}, {ML.KEY: 'OBJECT_MATCH'}), ({ML.KEY: ['NOT_MATCH', 'OBJECT_MATCH']}, mc)):
                with self.assertRaises(AssertionError):
                    U.changes_906(*bad)
        finally:
            os.chdir(cwd)

    def test_provenance_ok906(self):                            # plan 906
        ms, os_ = 'a' * 64, 'b' * 64
        main_row = [U.MAIN, 'mach4', U.MACH4, 'mach4/kernel/ipc/ipc_kmsg.c', 'notice text', 'changes', 'evidence']
        good = [U.OVL_FILE, 'mach4', U.MACH4 + ', through 07 (SHA-256 %s); D024, D027, D226' % ms, U.PROV_ORIG, 'notice text' + U.PROV_ARMS,
                '2026-11-16 plan 906 (D226): ...; file SHA-256 %s' % os_, 'records']
        self.assertTrue(U.provenance_ok906([good], ms, os_, main_row))
        bads = [[], [good, good], [good[:6]], [good[:1] + ['authored'] + good[2:]], [good[:2] + [good[2].replace('D226', 'D225')] + good[3:]],
                [good[:2] + ['x' + good[2]] + good[3:]], [good[:3] + ['mach4/kernel/ipc/ipc_kmsg.c'] + good[4:]], [good[:4] + ['notice text'] + good[5:]],
                [good[:5] + [good[5].replace('plan 906 (D226)', 'plan 905')] + good[6:]]]
        for b in bads:
            self.assertFalse(U.provenance_ok906(b, ms, os_, main_row), b)
        self.assertFalse(U.provenance_ok906([good], 'c' * 64, os_, main_row))
        self.assertFalse(U.provenance_ok906([good], ms, 'c' * 64, main_row))
        self.assertFalse(U.provenance_ok906([good], ms, os_, main_row[:1] + ['authored'] + main_row[2:]))
        self.assertFalse(U.provenance_ok906([good], ms, os_, []))

    def test_adopt_guard(self):                                 # plan 906: the record path must be new
        with self.assertRaises(AssertionError):
            U.cmd_adopt_compare(os.path.join(HERE, U.MAIN))


if __name__ == '__main__':
    unittest.main()
