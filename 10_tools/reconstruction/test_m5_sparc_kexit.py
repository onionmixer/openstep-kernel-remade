#!/usr/bin/env python3
"""synthetic test of m5_sparc_kexit.py (plan 907)."""
import os, sys, copy, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_kexit as U
import m5_sparc_probe3 as R
import m5_sparc_probe as P

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
BASES = {'sparc': '08_build/runs/tools/m3p906-stage', 'm68k': '08_build/runs/tools/m4p848-stage', 'x86': '08_build/runs/s6ln-g1a/src'}
LINE = {'sparc': 616, 'm68k': 625, 'x86': 616}
TEXT = {'f01': '\tregister int f; int status;', 'f02': '\tint status; register int f;', 'f03': '\tint f; int status;', 'f04': '\tint status; int f;'}


class T(unittest.TestCase):
    def src(self, a):
        with open(os.path.join(HERE, U.FILES[a][0]), encoding='latin1') as f:
            return f.read()

    def test_pinned_and_bases(self):
        cwd = os.getcwd()
        os.chdir(HERE)
        try:
            pin = U.pinned()
        finally:
            os.chdir(cwd)
        self.assertEqual(len(set(pin.values())), 3)                  # three different files
        for a in R.ARCHS:
            with open(os.path.join(HERE, BASES[a], U.KE), encoding='latin1') as f:
                self.assertEqual(f.read(), self.src(a), a)

    def test_variants(self):
        self.assertEqual(list(U.VARIANTS907), ['f00', 'f01', 'f02', 'f03', 'f04'])
        for a in R.ARCHS:
            s = self.src(a)
            L = s.split('\n')
            self.assertEqual(U.check_text(s, 'f00', a), s)
            for v, new in TEXT.items():
                exp = list(L)
                self.assertEqual(exp[LINE[a] - 1], '\tint f, status;')
                exp[LINE[a] - 1] = new                                # typed here
                self.assertEqual(U.check_text(s, v, a), '\n'.join(exp), (a, v))

    def test_rejects(self):
        s = self.src('m68k')
        L = s.split('\n')
        wrong = [P.L(U.KE, 616, U.OLD, TEXT['f01'], m68k=624)]       # a wrong m68k line
        with self.assertRaises(AssertionError):
            P.apply_edits(s, wrong, 'm68k')
        with self.assertRaises(AssertionError):                      # the m68k override missing: line 616 is not the line there
            P.apply_edits(s, [P.L(U.KE, 616, U.OLD, TEXT['f01'])], 'm68k')
        dup = '\n'.join(L[:300] + [U.OLD] + L[300:-2] + L[-1:])      # the line twice (same length)
        with self.assertRaises(AssertionError):
            U.check_text(dup, 'f01', 'm68k')
        for bad in (s + '\n', '\n'.join(L[:624] + ['\tint f,status;'] + L[625:])):
            with self.assertRaises(AssertionError):
                U.check_text(bad, 'f01', 'm68k')
        with self.assertRaises(AssertionError):                      # the SPARC file is not the m68k file
            U.check_text(self.src('sparc'), 'f01', 'm68k')

    def test_install_isolation(self):
        import m5_sparc_kmsg as K
        before = {k: copy.deepcopy(v) for k, v in R.CONF.items() if k not in (905, 907)}
        cm, rr, bs, prev = dict(R.CMDS), dict(R.REFRUN), dict(R.BASE), (R.PLAN, R.VARIANTS, R.SRC, R.CTRL)
        try:
            self.assertEqual(U.install(), prev[0])
            self.assertEqual((R.PLAN, R.SRC, R.CTRL), (907, U.KE, 'f00'))
            K.install()
            self.assertEqual((R.PLAN, R.SRC), (905, K.IK))
            self.assertEqual(U.install(), 905)
            self.assertIs(R.VARIANTS, U.VARIANTS907)
            self.assertEqual(R.rid('x86', 'f02'), 'm5p907-x86-f02')
            self.assertEqual(R.outname('f00', ['-o', 'stage/M5_kern_exit.o']), 'p907_f00__M5_kern_exit.o')
            self.assertEqual(R.manifest(), os.path.join(R.TOOLS, 'm5p907-stage.manifest.json'))
            self.assertEqual(R.base_of('sparc'), '08_build/runs/tools/m3p906-stage')
            self.assertEqual(R.ref_of('sparc', ['-o', 'x']), '08_build/runs/m3p832-cc/out/V832__L2_154__kern_exit.o')
            self.assertEqual(R.ref_of('x86', ['-o', 'stage/L2_154__kern_exit.o']), '08_build/runs/s6ln-g1a/out/L2_154__kern_exit.o')
            R.CONF[907] = dict(U.CONF907)
            with self.assertRaises(AssertionError):
                U.install()
            R.CONF[907] = U.CONF907
        finally:
            R.set_plan(prev[0])
        self.assertEqual((R.PLAN, R.VARIANTS, R.SRC, R.CTRL), prev)
        self.assertEqual({k: v for k, v in R.CONF.items() if k not in (905, 907)}, before)
        self.assertEqual((dict(R.CMDS), dict(R.REFRUN), dict(R.BASE)), (cm, rr, bs))

    def test_finalize_gates(self):
        from m5_sparc_probe2 import conclude

        def rec(sup=True, names=True, stderr=(True, True, True), x86='preserved', m68k='preserved'):
            res = {a: dict(stderr_equal_to_control=s) for a, s in zip(R.ARCHS, stderr)}
            res['sparc'].update(supported=sup, functions_same_names=names)
            res['x86']['verdict'], res['m68k']['verdict'] = x86, m68k
            c = conclude(sup, x86, m68k)
            return dict(variants={'f01': dict(results=res, conclusion=c)}, summary=dict(variants={'f01': dict(conclusion=c)}))
        self.assertEqual(U.finalize(rec(), True)['summary']['supported'], ['f01'])
        self.assertEqual(U.finalize(rec(x86='kept'), True)['summary']['variants']['f01']['conclusion'], 'shared candidate')
        for r, fp in ((rec(sup=False), True), (rec(names=False), True), (rec(stderr=(False, True, True)), True), (rec(), False)):
            f = U.finalize(r, fp)
            self.assertEqual((f['summary']['supported'], f['summary']['variants']['f01']['conclusion']), ([], 'not supported'))

    def test_guards(self):
        prev = R.PLAN
        try:
            U.install()
            fs = U.cmd_files()
            self.assertEqual((len(fs), len(set(fs))), (15, 15))
        finally:
            R.set_plan(prev)
        with self.assertRaises(AssertionError):
            U.cmd_compare(os.path.join(HERE, U.KE))
        R.set_plan(prev)

    def test_changes_908(self):                                 # plan 908
        import m5_sparc_mloader as ML, m5_sparc_kmsg as KM
        cwd = os.getcwd()
        os.chdir(HERE)
        try:
            mc, kc = {ML.KEY: ['NOT_MATCH', 'OBJECT_MATCH']}, {KM.KEY: ['NOT_MATCH', 'OBJECT_MATCH']}
            c = U.changes_908({}, mc, kc)
            self.assertEqual(c, KM.changes_906({}, mc) + [kc])
            self.assertEqual(len(c), 20)
            self.assertFalse(any(U.KEY in x for x in c))
            for bad in (({}, mc, {}), ({}, mc, mc), ({}, kc, kc), ({KM.KEY: ['NOT_MATCH', 'OBJECT_MATCH']}, mc, kc)):
                with self.assertRaises(AssertionError):
                    U.changes_908(*bad)
        finally:
            os.chdir(cwd)

    def test_expected_stderr(self):                             # plan 908
        with open(os.path.join(HERE, U.CTRL_ERR), 'rb') as f:
            e = f.read()
        self.assertEqual(len(e), 488)
        x = U.expected_stderr(e)
        self.assertEqual(x, e.replace(b'kern_exit.c:634:', b'kern_exit.c:639:'))
        self.assertIn(b'kern_exit.c:381:', x)
        self.assertIn(b'kern_exit.c:510:', x)
        for bad in (e + e, e.replace(b'warning:', b'error:', 1), b'', e.replace(b':634:', b':635:')):
            with self.assertRaises(AssertionError):
                U.expected_stderr(bad)

    def test_provenance_ok908(self):                            # plan 908
        cs, ms, os_ = 'a' * 64, 'b' * 64, 'c' * 64
        crow = [U.COMMON, 'nextmach+derived', U.NEXTMACH, 'mk-108.1/bsd/kern_exit.c', 'notice text', 'changes', 'evidence']
        good = [U.OVL_FILE, 'nextmach+derived', U.NEXTMACH + ', through common (SHA-256 %s) and main (SHA-256 %s); D013, D024, D186, D227' % (cs, ms), U.PROV_ORIG,
                'notice text' + U.PROV_ARM, '2026-11-16 plan 908 (D227): ...; file SHA-256 %s' % os_, 'records']
        self.assertTrue(U.provenance_ok908([good], cs, ms, os_, crow))
        bads = [[], [good, good], [good[:6]], [good[:1] + ['mach4'] + good[2:]], [good[:2] + [good[2].replace('D227', 'D226')] + good[3:]],
                [good[:2] + [good[2].replace(', D186', '')] + good[3:]], [good[:2] + ['x' + good[2]] + good[3:]], [good[:3] + ['mk-108.1/bsd/kern_exit.c'] + good[4:]],
                [good[:4] + ['notice text'] + good[5:]], [good[:5] + [good[5].replace('plan 908 (D227)', 'plan 907')] + good[6:]]]
        for b in bads:
            self.assertFalse(U.provenance_ok908(b, cs, ms, os_, crow), b)
        self.assertFalse(U.provenance_ok908([good], 'd' * 64, ms, os_, crow))
        self.assertFalse(U.provenance_ok908([good], cs, 'd' * 64, os_, crow))
        self.assertFalse(U.provenance_ok908([good], cs, ms, 'd' * 64, crow))
        self.assertFalse(U.provenance_ok908([good], cs, ms, os_, crow[:1] + ['authored'] + crow[2:]))
        self.assertFalse(U.provenance_ok908([good], cs, ms, os_, []))

    def test_adopt_guard(self):                                 # plan 908: the record path must be new
        with self.assertRaises(AssertionError):
            U.cmd_adopt_compare(os.path.join(HERE, U.MAIN))


if __name__ == '__main__':
    unittest.main()
