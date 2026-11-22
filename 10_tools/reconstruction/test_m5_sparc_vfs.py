#!/usr/bin/env python3
"""synthetic test of the pure parts of m5_sparc_vfs.py (plan 900)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_vfs as U

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')


class T(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(HERE, U.MAIN), encoding='latin1') as f:
            self.m = f.read()
        with open(os.path.join(HERE, U.NEXTMACH), encoding='latin1') as f:
            self.nm = f.read()
        self.L = self.m.split('\n')

    def expected(self, vid):                                     # typed here; the first five arm lines read from NeXTMach
        L = self.L
        tag = 'plan 900 (SPARC)'
        cond = {'v01': '\t\tif (!(vp->v_flag & VROOT) || !(uap->flags & M_REMOUNT)) {',
                'v02': '\t\tif (!((vp->v_flag & VROOT) && (uap->flags & M_REMOUNT))) {',
                'v03': '\t\tif ((vp->v_flag & VROOT) == 0 || (uap->flags & M_REMOUNT) == 0) {'}[vid]
        head = '#if\tsparc\t/* %s: the SPARC original does the NeXTMach VROOT test, then tests again whether the access check is needed */' % tag
        return '\n'.join(L[:144] + [head] + self.nm.split('\n')[143:148] + [cond] + L[151:158] + ['#else\t/* %s */' % tag] + L[144:158]
                         + ['#endif\t/* %s */' % tag] + L[158:])

    def test_edit(self):
        self.assertEqual(self.nm.split('\n')[143], '\t\tif ((vp->v_flag & VROOT) && !(uap->flags & M_REMOUNT)) {')
        for vid in U.VIDS:
            t, lmap = U.edit(self.m, self.nm, vid)
            N = t.split('\n')
            self.assertEqual(t, self.expected(vid), vid)
            self.assertEqual(len(N) - 1, 1090)
            self.assertEqual([i + 1 for i, l in enumerate(N) if U.TAG in l], [145, 159, 174])
            self.assertEqual(U.unedit(t), self.m)
            self.assertEqual(sorted(lmap), list(range(1, U.MAIN_LINES + 2)))
            self.assertEqual(lmap[1075], 1091)
            self.assertEqual([lmap[x] for x in (144, 145, 158, 159)], [144, 160, 173, 175])
            self.assertTrue(all(N[lmap[i] - 1] == self.L[i - 1] for i in lmap))

    def test_rejects(self):
        L, J = self.L, '\n'.join
        for bad in (J(L[:151] + ['\t\t\terror = VOP_ACCESS(vp, VWRITE,u.u_cred);'] + L[152:]), J(L[:10] + ['/* sparc */'] + L[11:]), self.m + '\n', self.m[:-1]):
            with self.assertRaises(AssertionError):
                U.edit(bad, self.nm, 'v01')
        with self.assertRaises(AssertionError):                                      # NeXTMach text changed
            U.edit(self.m, self.nm.replace('\t\tif ((vp->v_flag & VROOT) && !(uap->flags & M_REMOUNT)) {', '\t\tif ((vp->v_flag & VROOT) && !(uap->flags & M_REMOUNT) ) {', 1), 'v01')
        self.assertEqual(self.nm.count('\t\tif ((vp->v_flag & VROOT) && !(uap->flags & M_REMOUNT)) {'), 1)          # the replaced text occurs once (line 144)
        with self.assertRaises(AssertionError):
            U.edit(self.m, self.nm, 'v04')
        for vid in U.VIDS:
            t = U.edit(self.m, self.nm, vid)[0]
            with self.assertRaises(AssertionError):
                U.edit(t, self.nm, 'v01')
            n = t.split('\n')
            with self.assertRaises(AssertionError):
                U.unedit(J(n + [U.ENDIF]))
            with self.assertRaises(AssertionError):
                U.unedit(J([l for l in n if l != U.IF]))
            with self.assertRaises(AssertionError):
                U.unedit(J([l.replace(U.TAG, 'plan 899 (SPARC)') if l == U.IF else l for l in n]))
            k = n.index(U.COND[vid])
            self.assertEqual(k, 150)                                                 # the changed line is inside the arm (and only there)
            self.assertEqual(n.count(U.COND[vid]), 1)
            changed = J(n[:k] + [n[k].replace('M_REMOUNT', 'M_RDONLY')] + n[k + 1:])
            self.assertEqual(U.unedit(changed), self.m)
            self.assertNotEqual(changed, t)

    def test_symbol_gate(self):
        texts = [(n, 'SECT', '__text', True, o) for n, o in U.TEXT_PLACES]
        rest = [('_mftovt_tab', 'SECT', '__data', True, 0), ('_fixtype', 'SECT', '__data', False, 32), ('_devmap', 'SECT', '__bss', False, 0),
                ('_rootname', 'COMMON', None, True, 32), ('_vrele', 'UNDF', None, True, 0)]
        ctrl = [(n, k, s, e, (o - 36 if o else 0)) for n, k, s, e, o in texts] + rest
        good = texts + rest
        self.assertTrue(U.symbol_gate(ctrl, good)['ok'])
        self.assertTrue(U.symbol_gate(ctrl, ctrl)['ok'])                             # text places are not looked at

        def rep(name, x):
            return [x if g[0] == name else g for g in good]
        bads = [rep('_sync', ('_sync', 'SECT', '__text', False, 1844)), good + [('_sync', 'SECT', '__text', True, 1844)],
                rep('_sync', ('_syncs', 'SECT', '__text', True, 1844)),
                rep('_mftovt_tab', ('_mftovt_tab', 'SECT', '__data', True, 4)), rep('_mftovt_tab', ('_mftovt_tab', 'SECT', '__data', False, 0)),
                good + [('_d', 'SECT', '__data', True, 8)], rep('_fixtype', ('_fixtype', 'SECT', '__data', False, 36)),
                rep('_devmap', ('_devmap', 'SECT', '__bss', False, 4)), rep('_devmap', ('_devmaps', 'SECT', '__bss', False, 0)),
                rep('_rootname', ('_rootname', 'COMMON', None, True, 16)), rep('_rootname', ('_rootname', 'COMMON', None, False, 32)),
                [g for g in good if g[0] != '_vrele'], rep('_vrele', ('_vrele', 'UNDF', None, False, 0)), good + [('_y', 'UNDF', None, True, 0)],
                good + [('_z', 'SECT', '__const', True, 0)], good + [('_a', 'ABS', None, True, 4)]]
        for b in bads:
            self.assertFalse(U.symbol_gate(ctrl, b)['ok'], b)

    def test_judge(self):
        secs = [['__TEXT', '__text', 4632], ['__DATA', '__data', 331], ['__DATA', '__bss', 16]]
        fz = [list(x) for x in U.ORIG_FUNCS]
        fn = [dict(names=[n], verdict='MATCH', bytes=0, refs_differ=0, refs_unverified=0) for n, _ in U.ORIG_FUNCS]
        tp = sorted(U.TEXT_PLACES)
        pl = {'__TEXT,__text': hex(U.TEXT0), '__DATA,__data': '0xf010bd88', '__DATA,__bss': '0xf012f404'}
        om = dict(verdict='OBJECT_MATCH', reasons=[])
        bo = dict(verdict='NOT_MATCH', reasons=['__DATA,__bss: unverified'])
        plb = dict(pl, **{'__DATA,__bss': None})
        r = U.judge(True, True, True, True, secs, om, pl, fz, fn, tp, True)
        self.assertEqual((r['status'], r['supported'], r['text_data_supported']), ('supported', True, True))
        r = U.judge(True, True, True, True, secs, bo, plb, fz, fn, tp, True)
        self.assertEqual((r['status'], r['bss_only_unverified'], r['text_data_supported'], r['supported']), ('text and data supported, bss unverified', True, True, False))
        badtp = sorted([(n, o + 4) if n == '_vfs_putnum' else (n, o) for n, o in U.TEXT_PLACES])
        for args in ((secs, om, pl, fz, fn, badtp), (secs, bo, plb, fz, fn, badtp),                                    # a text place (also with bss only)
                     (secs, om, pl, fz[:1] + [['_sync', 100]] + fz[2:], fn, tp), (secs[:2] + [['__DATA', '__bss', 20]], om, pl, fz, fn, tp),
                     (secs, dict(verdict='NOT_MATCH', reasons=['__TEXT,__text: unverified', '__DATA,__bss: unverified']), plb, fz, fn, tp),
                     (secs, bo, dict(plb, **{'__DATA,__data': None}), fz, fn, tp), (secs, om, dict(pl, **{'__TEXT,__text': '0xf002330c'}), fz, fn, tp),
                     (secs, om, pl, fz, fn[:3] + [dict(fn[3], bytes=4)] + fn[4:], tp), (secs, om, pl, fz, fn[:3] + [dict(fn[3], refs_differ=1)] + fn[4:], tp),
                     (secs, om, pl, fz, fn[:19], tp), (secs, om, pl, fz, [], tp), (secs, om, pl, fz, fn[1:2] + fn[0:1] + fn[2:], tp)):
            r = U.judge(True, True, True, True, *args, True)
            self.assertEqual((r['status'], r['text_data_supported'], r['supported']), ('not supported', False, False), args[1:2])
        for a in ((False, True, True, True), (True, True, False, True), (True, True, True, False)):
            self.assertEqual(U.judge(*a, secs, om, pl, fz, fn, tp, True)['status'], 'invalid', a)
        self.assertEqual(U.judge(True, True, True, True, secs, om, pl, fz, fn, tp, False)['status'], 'invalid')
        self.assertEqual(U.judge(True, False, False, False, None, None, None, None, None, None, True)['status'], 'compile failed')
        self.assertEqual(U.judge(True, False, False, False, None, None, None, None, None, None, False)['status'], 'invalid')

    def test_choose(self):
        R = lambda **k: {v: dict(text_data_supported=k.get(v, False)) for v in U.VIDS}
        self.assertEqual(U.choose(R(v01=True, v02=True), True), 'v01')
        self.assertEqual(U.choose(R(v03=True), True), 'v03')
        self.assertIsNone(U.choose(R(), True))
        self.assertIsNone(U.choose(R(v01=True), False))

    def test_places(self):
        self.assertEqual(U.TEXT_PLACES[0], ('_smount', 0))
        self.assertEqual(U.TEXT_PLACES[1], ('_sync', 1808))
        self.assertEqual(U.TEXT_PLACES[-1], ('_vfs_putnum', 4632 - 56))


class T901(unittest.TestCase):                                           # plan 901 (D224)
    def test_changes_901(self):
        import m5_sparc_minimon as MM
        import m5_sparc_nfsvn as N
        import m5_sparc_lockf as LK
        ch = U.changes_901()
        self.assertEqual(len(ch), 18)
        self.assertEqual(ch[:17], LK.changes_899())
        self.assertEqual(ch[17], {'V815__L2_309__ufs_lockf.o': ['NOT_MATCH', 'OBJECT_MATCH']})
        v = MM.verdicts_now()
        full = N.apply_changes(v, ch)
        self.assertNotEqual(full, N.apply_changes(v, ch[:17]))
        with self.assertRaises(AssertionError):
            N.apply_changes(v, ch + ch[17:])
        self.assertEqual(full[U.KEY], 'NOT_MATCH')

    def test_cbi_901(self):
        base = {'a', 'b'}
        keep = set(base)
        self.assertEqual(U.cbi_901(base, dict(classification='CODE+BSS_INFERRED', l1=dict(verdict='NOT_MATCH')), U.KEY), {'a', 'b', U.KEY})
        self.assertEqual(base, keep)
        self.assertEqual(U.cbi_901(base, dict(classification=None, l1=dict(verdict='NOT_MATCH')), U.KEY), base)
        with self.assertRaises(AssertionError):
            U.cbi_901(base | {U.KEY}, dict(classification='CODE+BSS_INFERRED', l1=dict(verdict='NOT_MATCH')), U.KEY)
        with self.assertRaises(AssertionError):
            U.cbi_901(base, dict(classification='CODE+BSS_INFERRED', l1=dict(verdict='OBJECT_MATCH')), U.KEY)

    def test_bss_classify901(self):
        ch = dict(range_not_wrapping=True, aligned=True, inside_zero_fill_image_section=True, no_image_symbol_inside=True,
                  no_known_overlap=True, field_targets_in_range=True, equal_to_l1_placement=True)
        recs = [dict(type='HI22', scattered=False, pcrel=False), dict(type='LO10', scattered=False, pcrel=False), dict(type='LO10', scattered=False, pcrel=False)]
        ok = U.bss_classify901(True, ch, [], [], True, recs)
        self.assertEqual((ok['conclusion'], ok['classification'], ok['split_single'], ok['checks']['no_candidate_overlap']), ('reference-inferred', 'CODE+BSS_INFERRED', False, True))
        self.assertIsNone(U.bss_classify901(True, ch, [], [('x', 0, 4)], True, recs)['classification'])
        self.assertIsNone(U.bss_classify901(True, ch, [], [], False, recs)['classification'])
        self.assertIsNone(U.bss_classify901(True, dict(ch, aligned=False), [], [], True, recs)['classification'])
        self.assertIsNone(U.bss_classify901(True, ch, ['p'], [], True, recs)['classification'])
        self.assertIsNone(U.bss_classify901(False, ch, [], [], True, recs)['classification'])
        self.assertIsNone(U.bss_classify901(True, ch, [], None, True, recs)['classification'])
        self.assertEqual(U.bss_classify901(True, ch, [], [], False, recs[:2])['conclusion'], 'reference-inferred-single')

    def test_bss_candidates901(self):
        import json
        import m5_sparc_minimon as MM, m5_sparc_vfsbio as VB, m5_sparc_vnpager as VN, m5_sparc_mclock as MC, m5_sparc_kproc as KP, m5_sparc_nfsvn as N
        cwd = os.getcwd(); os.chdir(HERE)
        try:
            zf = json.load(open(MM.ZEROFILL)); mrec = json.load(open(MC.MINIMON_ADOPT))['summary']; nrec = json.load(open(VB.NFSVN_REC))['summary']
            crec = json.load(open(VN.MCLOCK_ADOPT))['summary']; krec = json.load(open(VN.KPROC_ADOPT))['summary']; vrec = json.load(open(U.VNPAGER_ADOPT))['summary']
            cbi = VN.cbi_893(KP.cbi_884(MC.cbi_882(VB.cbi_now(zf['summary']['code_bss_inferred'], MM.KEY, nrec, N.KEY), crec, MC.KEY), krec, KP.KEY), vrec, VN.KEY)
            o = U.bss_candidates901(zf['objects'], mrec, MM.KEY, nrec, N.KEY, crec, MC.KEY, krec, KP.KEY, vrec, VN.KEY, cbi, U.KEY)
            self.assertEqual(len(o), 26)
            self.assertIn((0xf0130f64, 0xf0130ff0, VN.KEY), o)
            with self.assertRaises(AssertionError):                                                      # the CBI set does not match (one key short)
                U.bss_candidates901(zf['objects'], mrec, MM.KEY, nrec, N.KEY, crec, MC.KEY, krec, KP.KEY, vrec, VN.KEY, cbi - {VN.KEY}, U.KEY)
            with self.assertRaises(AssertionError):                                                      # this key among them
                U.bss_candidates901(zf['objects'], mrec, MM.KEY, nrec, N.KEY, crec, MC.KEY, krec, KP.KEY, vrec, VN.KEY, cbi, VN.KEY)
        finally:
            os.chdir(cwd)

    def test_provenance_ok901(self):
        ms, os_ = 'a' * 64, 'b' * 64
        good = [U.OVL_FILE, 'nextmach+derived', 'https://github.com/johnsonjh/NeXTMach.git f6bdb9c3268f0eadc545d41bcc0564453b17001e, through 07 (SHA-256 %s); D013, D024, D224' % ms,
                U.PROV_CITE, U.PROV_NOTICE, 'plan 901 ... file SHA-256 ' + os_, 'records']
        self.assertTrue(U.provenance_ok901([good], ms, os_))
        def rep(i, x):
            g = list(good); g[i] = x; return [g]
        bads = [[], [good, good], [good[:6]], rep(1, 'nextmach'), rep(2, good[2].replace('f6bdb9c3', 'x')), rep(2, good[2].replace(ms, 'c' * 64)),
                rep(2, good[2].replace('D013, ', '')), rep(2, good[2].replace('D024, ', '')), rep(2, good[2].replace('D224', 'D223')), rep(3, 'mk-108.1/bsd/vfs.c'),
                rep(4, U.PROV_NOTICE.split('; the access')[0]), rep(5, 'plan 901 ... file SHA-256 ' + 'd' * 64)]
        for b in bads:
            self.assertFalse(U.provenance_ok901(b, ms, os_), b)


if __name__ == '__main__':
    unittest.main()
