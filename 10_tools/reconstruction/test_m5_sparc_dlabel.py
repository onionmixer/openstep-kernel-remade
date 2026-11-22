#!/usr/bin/env python3
"""synthetic test of the pure parts of m5_sparc_dlabel.py (plan 909)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_dlabel as U

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')


class T(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(HERE, U.MAIN), encoding='latin1') as f:
            self.m = f.read()
        self.L = self.m.split('\n')
        with open(os.path.join(HERE, U.PPC), encoding='latin1') as f:
            self.ppc = f.read()

    def test_edit(self):
        t, lmap = U.edit(self.m)
        N = t.split('\n')
        P_ = self.ppc.split('\n')
        arm = [l.replace('static inline void', 'static __inline__ void') for l in P_[43:75]]   # typed here: ppc 44-75
        exp = self.L[:22] + ['#if\tsparc\t/* plan 909 (SPARC): the SPARC original copies the packed fields byte by byte (no swap; Darwin 0.1 ppc form) */'] + arm \
            + ['#else\t/* plan 909 (SPARC) */'] + self.L[22:50] + ['#endif\t/* plan 909 (SPARC) */'] + self.L[50:]
        self.assertEqual(N, exp)
        self.assertEqual(len(N) - 1, 265)
        self.assertEqual([i + 1 for i, l in enumerate(N) if 'plan 909 (SPARC)' in l], [23, 56, 85])
        self.assertEqual(U.sparc_side(t), arm)
        self.assertEqual(U.ppc_block(self.ppc), arm)
        self.assertEqual(sum(1 for l in arm if 'NXSwap' in l), 0)
        self.assertEqual(sum(1 for l in self.L[22:50] if 'NXSwap' in l), 4)
        self.assertEqual(sorted(lmap), list(range(1, U.MAIN_LINES + 2)))
        self.assertTrue(all(N[lmap[i] - 1] == self.L[i - 1] for i in lmap))
        self.assertEqual(lmap[51], 86)

    def test_rejects(self):
        J, L = '\n'.join, self.L
        for bad in (self.m + '\n', J(L[:22] + ['static __inline__ void get_short(const char *src,char *dest)'] + L[23:]), J(L[:10] + ['/* sparc */'] + L[11:])):
            with self.assertRaises(AssertionError):
                U.edit(bad)
        t = U.edit(self.m)[0]
        with self.assertRaises(AssertionError):
            U.edit(t)
        with self.assertRaises(AssertionError):
            U.ppc_block(self.m)
        n = t.split('\n')
        k = n.index('\tdest[3] = src[3];')
        changed = J(n[:k] + ['\tdest[3] = src[2];'] + n[k + 1:])
        import m5_sparc_vmkern as VK
        self.assertEqual(VK.strip_arms(changed, 'sparc', U.TAG)[0], self.m)          # the arm is not seen by the strip
        self.assertNotEqual(U.sparc_side(changed), U.ppc_block(self.ppc))

    def test_symbol_gate(self):
        texts = [(n, 'SECT', '__text', True, o) for n, o in U.TEXT_PLACES]
        good = texts + [('_bcopy', 'UNDF', None, True, 0)]
        ctrl = [(n, k, s, e, o // 2) for n, k, s, e, o in texts] + [('_bcopy', 'UNDF', None, True, 0)]
        self.assertTrue(U.symbol_gate(ctrl, good)['ok'])
        self.assertTrue(U.symbol_gate(ctrl, ctrl)['ok'])                             # text places are not looked at

        def rep(name, x):
            return [x if g[0] == name else g for g in good]
        bads = [rep('_get_dl_un', ('_get_dl_un', 'SECT', '__text', False, 508)), good + [('_get_dl_un', 'SECT', '__text', True, 4)],
                rep('_get_dl_un', ('_get_dl_unx', 'SECT', '__text', True, 508)), [g for g in good if g[0] != '_bcopy'],
                rep('_bcopy', ('_bcopy', 'UNDF', None, False, 0)), good + [('_memcpy', 'UNDF', None, True, 0)], good + [('_x', 'SECT', '__text', False, 8)],
                good + [('_c', 'COMMON', None, True, 4)], good + [('_d', 'SECT', '__data', True, 0)], good + [('_a', 'ABS', None, True, 4)]]
        for b in bads:
            self.assertFalse(U.symbol_gate(ctrl, b)['ok'], b)

    def test_judge(self):
        secs = [['__TEXT', '__text', 3872]]
        fz = [list(x) for x in U.ORIG_FUNCS]
        fn = [dict(names=[n], verdict='MATCH', bytes=0, refs_differ=0, refs_unverified=0) for n, _ in U.ORIG_FUNCS]
        tp = sorted(U.TEXT_PLACES)
        pl = {'__TEXT,__text': hex(U.TEXT0)}
        om = dict(verdict='OBJECT_MATCH', reasons=[])
        self.assertEqual(U.judge(True, True, True, True, secs, om, pl, fz, fn, tp, True)['status'], 'supported')
        for args in ((secs, om, pl, fz, fn, sorted([(n, o + 4) if n == '_put_dl_un' else (n, o) for n, o in U.TEXT_PLACES])),
                     (secs, om, pl, fz[:2] + [['_get_dl_un', 48]] + fz[3:], fn, tp), ([['__TEXT', '__text', 2160]], om, pl, fz, fn, tp),
                     ([['__TEXT', '__text', 3872], ['__DATA', '__data', 4]], om, pl, fz, fn, tp),
                     (secs, dict(verdict='NOT_MATCH', reasons=['__TEXT,__text: unverified']), pl, fz, fn, tp), (secs, om, {'__TEXT,__text': None}, fz, fn, tp),
                     (secs, om, dict(pl, **{'__DATA,__data': '0x0'}), fz, fn, tp), (secs, om, pl, fz, fn[:3] + [dict(fn[3], bytes=4)] + fn[4:], tp),
                     (secs, om, pl, fz, fn[:3] + [dict(fn[3], refs_differ=1)] + fn[4:], tp), (secs, om, pl, fz, fn[:3] + [dict(fn[3], refs_unverified=1)] + fn[4:], tp),
                     (secs, om, pl, fz, fn[:3] + [dict(fn[3], verdict='DIFF')] + fn[4:], tp), (secs, om, pl, fz, fn[:7], tp), (secs, om, pl, fz, fn[1:2] + fn[0:1] + fn[2:], tp)):
            r = U.judge(True, True, True, True, *args, True)
            self.assertEqual((r['status'], r['supported']), ('not supported', False))
        for a in ((False, True, True, True), (True, True, False, True), (True, True, True, False)):
            self.assertEqual(U.judge(*a, secs, om, pl, fz, fn, tp, True)['status'], 'invalid', a)
        self.assertEqual(U.judge(True, True, True, True, secs, om, pl, fz, fn, tp, False)['status'], 'invalid')
        self.assertEqual(U.judge(True, False, False, False, None, None, None, None, None, None, True)['status'], 'compile failed')
        self.assertEqual(U.judge(True, False, False, False, None, None, None, None, None, None, False)['status'], 'invalid')

    def test_places_and_guard(self):
        self.assertEqual(dict(U.TEXT_PLACES)['_get_dl_un'], 0xf00e075c - U.TEXT0)
        self.assertEqual(dict(U.TEXT_PLACES)['_put_disk_label'], 0xf00e0f38 - U.TEXT0)
        with self.assertRaises(AssertionError):
            U.cmd_compare(os.path.join(HERE, U.MAIN))

    def test_changes_910(self):                                 # plan 910
        import m5_sparc_mloader as ML, m5_sparc_kmsg as KM, m5_sparc_kexit as KX
        cwd = os.getcwd()
        os.chdir(HERE)
        try:
            mc, kc, xc = {ML.KEY: ['NOT_MATCH', 'OBJECT_MATCH']}, {KM.KEY: ['NOT_MATCH', 'OBJECT_MATCH']}, {KX.KEY: ['NOT_MATCH', 'OBJECT_MATCH']}
            c = U.changes_910({}, mc, kc, xc)
            self.assertEqual(c, KX.changes_908({}, mc, kc) + [xc])
            self.assertEqual(len(c), 21)
            self.assertFalse(any(U.KEY in x for x in c))
            for bad in (({}, mc, kc, {}), ({}, mc, kc, kc), ({}, mc, kc, {KX.KEY: 'OBJECT_MATCH'})):
                with self.assertRaises(AssertionError):
                    U.changes_910(*bad)
        finally:
            os.chdir(cwd)

    def test_provenance_ok910(self):                            # plan 910
        ms, os_ = 'a' * 64, 'b' * 64
        mrow = [U.MAIN, 'authored', 'D024 (written from the original bytes; no reference text)', '(none; written from the original bytes)', 'notice text', 'c', 'e']
        good = [U.OVL_FILE, 'authored', mrow[2] + ', through 07 (SHA-256 %s); D024, D027, D030, D228' % ms, mrow[3], 'notice text' + U.PROV_ARM,
                '2026-11-16 plan 910 (D228): ... driverkit-1/libDriver/ppc/disk_label.c ...; file SHA-256 %s' % os_, 'records']
        self.assertTrue(U.provenance_ok910([good], ms, os_, mrow))
        bads = [[], [good, good], [good[:6]], [good[:1] + ['nextmach'] + good[2:]], [good[:2] + [good[2].replace('D228', 'D227')] + good[3:]],
                [good[:2] + [good[2].replace(', D030', '')] + good[3:]], [good[:2] + ['x' + good[2]] + good[3:]], [good[:3] + ['x'] + good[4:]],
                [good[:4] + ['notice text'] + good[5:]], [good[:4] + [good[4].replace('ppc', 'i386')] + good[5:]],
                [good[:5] + [good[5].replace('plan 910 (D228)', 'plan 909')] + good[6:]], [good[:5] + [good[5].replace('ppc/disk_label.c', 'ppc')] + good[6:]]]
        for b in bads:
            self.assertFalse(U.provenance_ok910(b, ms, os_, mrow), b)
        self.assertFalse(U.provenance_ok910([good], 'c' * 64, os_, mrow))
        self.assertFalse(U.provenance_ok910([good], ms, 'c' * 64, mrow))
        self.assertFalse(U.provenance_ok910([good], ms, os_, mrow[:1] + ['nextmach'] + mrow[2:]))
        self.assertFalse(U.provenance_ok910([good], ms, os_, []))

    def test_adopt_guard(self):                                 # plan 910: the record path must be new
        with self.assertRaises(AssertionError):
            U.cmd_adopt_compare(os.path.join(HERE, U.MAIN))


if __name__ == '__main__':
    unittest.main()
