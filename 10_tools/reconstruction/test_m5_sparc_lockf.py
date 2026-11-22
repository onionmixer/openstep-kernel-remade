#!/usr/bin/env python3
"""synthetic test of the pure parts of m5_sparc_lockf.py (plan 897)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_lockf as U

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')


class T(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(HERE, U.MAIN), encoding='latin1') as f:
            self.m = f.read()
        self.L = self.m.split('\n')

    def expected(self, vid):                                     # typed here, not taken from the tool
        L = self.L
        tag = 'plan 897 (SPARC)'
        link = ['\t\t\tsvp->lf_next = *hp;', '\t\t\t*hp = svp;', '\t\t\tgoto out;']
        ret = ['\t\t\tif (svpp == hp)', '\t\t\t\treturn (*hp);', '\t\t\t*svpp = svp->lf_next;', '\t\t\tsvp->lf_next = *hp;', '\t\t\t*hp = svp;', '\t\t\treturn (*hp);']
        blk = ['\t\t\tif (svpp != hp) {', '\t\t\t\t*svpp = svp->lf_next;', '\t\t\t\tsvp->lf_next = *hp;', '\t\t\t\t*hp = svp;', '\t\t\t}', '\t\t\tgoto out;']
        swap = '\t\tif (vp == svp->lf_vnodep) {'
        what = ('compares vp first and links' if vid in ('l04', 'l05', 'l06') else 'links')
        head = '#if\tsparc\t/* %s: the SPARC original %s the moved shadow vnode in place (no branch to link) */' % (tag, what)
        a, b, arm = {'l01': (142, 142, link), 'l02': (139, 142, ret), 'l03': (139, 142, blk),
                     'l04': (138, 142, [swap, '\t\t\tif (svpp == hp)', '\t\t\t\tgoto out;', '\t\t\t*svpp = svp->lf_next;\t/* move it to the front */'] + link),
                     'l05': (138, 142, [swap] + ret), 'l06': (138, 142, [swap] + blk)}[vid]
        return '\n'.join(L[:a - 1] + [head] + arm + ['#else\t/* %s */' % tag] + L[a - 1:b] + ['#endif\t/* %s */' % tag] + L[b:])

    def test_edit(self):
        for vid, n, marks, end in (('l01', 665, [142, 146, 148], 666), ('l02', 668, [139, 146, 151], 669), ('l03', 668, [139, 146, 151], 669),
                                   ('l04', 669, [138, 146, 152], 670), ('l05', 669, [138, 146, 152], 670), ('l06', 669, [138, 146, 152], 670)):
            t, lmap = U.edit(self.m, vid)
            N = t.split('\n')
            self.assertEqual(t, self.expected(vid), vid)
            self.assertEqual(len(N) - 1, n)
            self.assertEqual([i + 1 for i, l in enumerate(N) if U.TAG in l], marks)
            self.assertEqual(U.unedit(t), self.m)
            self.assertEqual(sorted(lmap), list(range(1, U.MAIN_LINES + 2)))
            self.assertEqual(lmap[660], end)
            self.assertTrue(all(N[lmap[i] - 1] == self.L[i - 1] for i in lmap))
            self.assertEqual([lmap[x] for x in (1, 137)], [1, 137])

    def test_rejects(self):
        L, J = self.L, '\n'.join
        for bad in (J(L[:141] + ['\t\t\tgoto  link;'] + L[142:]), J(L[:10] + ['/* sparc */'] + L[11:]), self.m + '\n', self.m[:-1]):
            with self.assertRaises(AssertionError):
                U.edit(bad, 'l01')
        with self.assertRaises(AssertionError):
            U.edit(self.m, 'l07')
        for vid in U.VIDS:
            t = U.edit(self.m, vid)[0]
            with self.assertRaises(AssertionError):                                  # an edited text again
                U.edit(t, 'l01')
            n = t.split('\n')
            head = [l for l in n if l.startswith('#if\tsparc')][0]
            with self.assertRaises(AssertionError):                                  # a stray #endif
                U.unedit(J(n + [U.ENDIF]))
            with self.assertRaises(AssertionError):                                  # a marker without its #if
                U.unedit(J([l for l in n if l != head]))
            with self.assertRaises(AssertionError):                                  # the marker text changed
                U.unedit(J([l.replace(U.TAG, 'plan 896 (SPARC)') if l == head else l for l in n]))
            arm_line = n[n.index(head) + 1]
            self.assertEqual(n.index(arm_line), n.index(head) + 1)                   # the line to change is first met inside the arm
            changed = J(n[:n.index(head) + 1] + [arm_line + ' '] + n[n.index(head) + 2:])
            self.assertEqual(U.unedit(changed), self.m)                              # an arm line changed: unedit gives 07,
            self.assertNotEqual(changed, t)                                          # so the stage check compares whole texts

    def test_symbol_gate(self):
        loc = [(n, 'SECT', '__text', False, v) for n, v in U.LOCAL]
        ctrl = [('_lf_lockctl', 'SECT', '__text', True, 0)] + [(n, k, s, e, (v - 12 if v > 244 else v)) for n, k, s, e, v in loc] + \
               [('_lf_svnode_hash', 'COMMON', None, True, 256), ('_kalloc', 'UNDF', None, True, 0)]
        good = [('_lf_lockctl', 'SECT', '__text', True, 0)] + loc + [('_lf_svnode_hash', 'COMMON', None, True, 256), ('_kalloc', 'UNDF', None, True, 0)]
        self.assertTrue(U.symbol_gate(ctrl, good)['ok'])
        self.assertFalse(U.symbol_gate(ctrl, ctrl)['ok'])                             # the control places

        def rep(name, x):
            return [x if g[0] == name else g for g in good]
        swapped = [(('_lf_setlock', 'SECT', '__text', False, 412) if g[0] == '_lf_free_svnode' else
                    ('_lf_free_svnode', 'SECT', '__text', False, 544) if g[0] == '_lf_setlock' else g) for g in good]
        bads = [rep('_lf_lockctl', ('_lf_lockctl', 'SECT', '__text', False, 0)),     # text binding
                good + [('_lf_lockctl', 'SECT', '__text', True, 0)],                 # duplicate
                swapped,                                                             # two local places swapped
                rep('_lf_free', ('_lf_free', 'SECT', '__text', False, 2724)),         # a local place
                rep('_lf_free', ('_lf_frees', 'SECT', '__text', False, 2720)),        # a local name
                good + [('_d', 'SECT', '__data', True, 0)], good + [('_d', 'SECT', '__data', False, 0)],   # a data symbol
                rep('_lf_svnode_hash', ('_lf_svnode_hash', 'COMMON', None, True, 128)), rep('_lf_svnode_hash', ('_lf_svnode_hash', 'COMMON', None, False, 256)),
                [g for g in good if g[0] != '_kalloc'], rep('_kalloc', ('_kalloc', 'UNDF', None, False, 0)), good + [('_y', 'UNDF', None, True, 0)],
                good + [('_z', 'SECT', '__const', True, 0)], good + [('_a', 'ABS', None, True, 4)]]
        for b in bads:
            self.assertFalse(U.symbol_gate(ctrl, b)['ok'], b)

    def test_judge(self):
        secs = [['__TEXT', '__text', 2760], ['__DATA', '__data', 80]]
        fz = [list(x) for x in U.ORIG_FUNCS]
        fn = [dict(verdict='MATCH', bytes=0, refs_differ=0, refs_unverified=0)] * 13
        pl = {'__TEXT,__text': hex(U.TEXT0), '__DATA,__data': '0xf010e000'}
        om = dict(verdict='OBJECT_MATCH', reasons=[])
        self.assertEqual(U.judge(True, True, True, True, secs, om, pl, fz, fn, True)['status'], 'supported')
        du = dict(verdict='NOT_MATCH', reasons=['__DATA,__data: unverified'])
        fnu = [dict(f, verdict='MATCH_UNVERIFIED', refs_unverified=2) for f in fn]
        r = U.judge(True, True, True, True, secs, du, dict(pl, **{'__DATA,__data': None}), fz, fnu, True)
        self.assertEqual((r['status'], r['supported'], r['text_supported_data_unverified']), ('text supported, data unverified', False, True))
        for a in ((False, True, True, True), (True, True, False, True), (True, True, True, False)):
            self.assertEqual(U.judge(*a, secs, om, pl, fz, fn, True)['status'], 'invalid', a)
        self.assertEqual(U.judge(True, True, True, True, secs, om, pl, fz, fn, False)['status'], 'invalid')   # global false
        self.assertEqual(U.judge(True, False, False, False, None, None, None, None, None, True)['status'], 'compile failed')
        self.assertEqual(U.judge(True, False, False, False, None, None, None, None, None, False)['status'], 'invalid')
        for args in ((secs[:1] + [['__DATA', '__data', 72]], om, pl, fz, fn), ([['__TEXT', '__text', 2748], secs[1]], om, pl, fz, fn),
                     (secs, dict(verdict='NOT_MATCH', reasons=['__TEXT,__text: fail']), pl, fz, fn), (secs, om, dict(pl, **{'__TEXT,__text': '0xf004f244'}), fz, fn),
                     (secs, om, dict(pl, **{'__DATA,__data': None}), fz, fn), (secs, om, pl, fz[:1] + [['_lf_get_svnode', 156]] + fz[2:], fn),
                     (secs, om, pl, fz, fn[:1] + [dict(fn[0], bytes=1)] + fn[2:]), (secs, om, pl, fz, fn[:1] + [dict(fn[0], refs_differ=1)] + fn[2:]),
                     (secs, om, pl, fz, fn[:1] + [dict(fn[0], verdict='MATCH_UNVERIFIED', refs_unverified=1)] + fn[2:]), (secs, om, pl, fz, fn[:12]),
                     (secs, du, pl, fz, fnu)):
            r = U.judge(True, True, True, True, *args, True)
            self.assertEqual((r['status'], r['supported'], r['text_supported_data_unverified']), ('not supported', False, False), args[:3])

    def test_choose(self):
        S = lambda **k: dict({v: 'not supported' for v in U.VIDS}, **k)
        self.assertEqual(U.choose(S(l01='supported', l02='supported', l04='supported'), True), 'l01')
        self.assertEqual(U.choose(S(l03='supported', l06='supported'), True), 'l03')
        self.assertEqual(U.choose(S(l05='supported'), True), 'l05')
        self.assertIsNone(U.choose(S(l01='text supported, data unverified', l02='compile failed'), True))
        self.assertIsNone(U.choose(S(l01='supported'), False))


class T898(unittest.TestCase):                                           # plan 898
    def setUp(self):
        with open(os.path.join(HERE, U.MAIN), encoding='latin1') as f:
            self.m = f.read()
        self.L = self.m.split('\n')

    def expected(self, vid):                                     # typed here
        L = self.L
        tag = 'plan 898 (SPARC)'
        loop = ['', '\thp = &lf_svnode_hash[LF_SVNODE_HASH((int)vp)];', '\tfor (svpp = hp; *svpp; svpp = &svp->lf_next) {', '\t\tsvp = *svpp;',
                '\t\tif (vp == svp->lf_vnodep) {', '\t\t\tif (svpp == hp)', '\t\t\t\tgoto out;', '\t\t\t*svpp = svp->lf_next;\t/* move it to the front */',
                '\t\t\tsvp->lf_next = *hp;', '\t\t\t*hp = svp;', '\t\t\tgoto out;', '\t\t}', '\t}']
        nb = lambda i: [i + 'nsvp = (struct lf_svnode *)kalloc(sizeof (struct lf_svnode));', i + 'nsvp->lf_vnodep = vp;', i + 'nsvp->lf_lockfp = NOLOCKF;',
                        i + 'nsvp->lf_refcnt = 0;', i + 'vp->v_count++;', i + 'nsvp->lf_next = *hp;', i + '*hp = nsvp;']
        tail = ['out:', '\treturn (*hp);']
        decl = '\tregister struct lf_svnode **hp, **svpp, *svp;'
        arm = {'n01': ['\tregister struct lf_svnode **hp, **svpp, *svp, *nsvp;'] + loop + nb('\t') + tail,
               'n02': [decl] + loop + ['\t{', '\t\tregister struct lf_svnode *nsvp;', ''] + nb('\t\t') + ['\t}'] + tail,
               'n03': [decl, '\tstruct lf_svnode *nsvp;'] + loop + nb('\t') + tail}[vid]
        head = ('#if\tsparc\t/* %s: the SPARC original compares vp first, links the moved shadow vnode in place and takes the new one in its own variable */' % tag)
        return '\n'.join(L[:132] + [head] + arm + ['#else\t/* %s */' % tag] + L[132:154] + ['#endif\t/* %s */' % tag] + L[154:])

    def test_edit898(self):
        for vid, n, marks, end in (('n01', 685, [133, 157, 180], 686), ('n02', 689, [133, 161, 184], 690), ('n03', 686, [133, 158, 181], 687)):
            t, lmap = U.edit898(self.m, vid)
            N = t.split('\n')
            self.assertEqual(t, self.expected(vid), vid)
            self.assertEqual(len(N) - 1, n)
            self.assertEqual([i + 1 for i, l in enumerate(N) if U.TAG898 in l], marks)
            self.assertNotIn(U.TAG, t)
            self.assertEqual(U.unedit898(t), self.m)
            self.assertEqual(sorted(lmap), list(range(1, U.MAIN_LINES + 2)))
            self.assertEqual(lmap[660], end)
            self.assertTrue(all(N[lmap[i] - 1] == self.L[i - 1] for i in lmap))

    def test_rejects898(self):
        L, J = self.L, '\n'.join
        for bad in (J(L[:141] + ['\t\t\tgoto  link;'] + L[142:]), J(L[:10] + ['/* sparc */'] + L[11:]), self.m + '\n', self.m[:-1], U.edit(self.m, 'l04')[0]):
            with self.assertRaises(AssertionError):
                U.edit898(bad, 'n01')
        with self.assertRaises(AssertionError):
            U.edit898(self.m, 'l01')
        for vid in U.VIDS898:
            t = U.edit898(self.m, vid)[0]
            with self.assertRaises(AssertionError):
                U.edit898(t, 'n01')
            n = t.split('\n')
            with self.assertRaises(AssertionError):
                U.unedit898(J(n + [U.ENDIF898]))
            with self.assertRaises(AssertionError):
                U.unedit898(J([l for l in n if l != U.IF898]))
            with self.assertRaises(AssertionError):
                U.unedit898(J([l.replace(U.TAG898, 'plan 897 (SPARC)') if l == U.IF898 else l for l in n]))
            k = [i for i, l in enumerate(n) if 'nsvp->lf_next = *hp;' in l][0]
            self.assertEqual(k, [i for i, l in enumerate(n) if l == n[k]][0])           # first met inside the arm
            changed = J(n[:k] + [n[k].replace('*hp', 'hp[0]')] + n[k + 1:])
            self.assertEqual(U.unedit898(changed), self.m)
            self.assertNotEqual(changed, t)

    def test_symbol_gate898(self):
        loc = [(n, 'SECT', '__text', False, v) for n, v in U.LOCAL]
        ctrl = [('_lf_lockctl', 'SECT', '__text', True, 0)] + [(n, k, s, e, (v - 12 if v > 244 else v)) for n, k, s, e, v in loc] + \
               [('_lf_svnode_hash', 'COMMON', None, True, 256), ('_kalloc', 'UNDF', None, True, 0)]
        good = [('_lf_lockctl', 'SECT', '__text', True, 0)] + loc + [('_lf_svnode_hash', 'COMMON', None, True, 256), ('_kalloc', 'UNDF', None, True, 0)]
        self.assertTrue(U.symbol_gate898(ctrl, good)['ok'])
        self.assertTrue(U.symbol_gate898(ctrl, ctrl)['ok'])                          # places are not looked at

        def rep(name, x):
            return [x if g[0] == name else g for g in good]
        bads = [rep('_lf_lockctl', ('_lf_lockctl', 'SECT', '__text', False, 0)), good + [('_lf_lockctl', 'SECT', '__text', True, 0)],
                rep('_lf_free', ('_lf_frees', 'SECT', '__text', False, 2720)), rep('_lf_free', ('_lf_free', 'SECT', '__text', True, 2720)),
                rep('_lf_free', ('_lf_free', 'SECT', '__data', False, 0)),
                good + [('_d', 'SECT', '__data', True, 0)], good + [('_d', 'SECT', '__data', False, 0)],
                rep('_lf_svnode_hash', ('_lf_svnode_hash', 'COMMON', None, True, 128)), rep('_lf_svnode_hash', ('_lf_svnode_hash', 'COMMON', None, False, 256)),
                [g for g in good if g[0] != '_kalloc'], rep('_kalloc', ('_kalloc', 'UNDF', None, False, 0)), good + [('_y', 'UNDF', None, True, 0)],
                good + [('_z', 'SECT', '__const', True, 0)], good + [('_a', 'ABS', None, True, 4)]]
        for b in bads:
            self.assertFalse(U.symbol_gate898(ctrl, b)['ok'], b)

    def test_judge898(self):
        secs = [['__TEXT', '__text', 2760], ['__DATA', '__data', 80]]
        fz = [list(x) for x in U.ORIG_FUNCS]
        fn = [dict(verdict='MATCH', bytes=0, refs_differ=0, refs_unverified=0)] * 13
        pl = {'__TEXT,__text': hex(U.TEXT0), '__DATA,__data': '0xf010e000'}
        om = dict(verdict='OBJECT_MATCH', reasons=[])
        lp = sorted(U.LOCAL)
        bad_lp = sorted([(n, v + 4) if n == '_lf_free' else (n, v) for n, v in U.LOCAL])
        self.assertEqual(U.judge898(True, True, True, True, secs, om, pl, fz, fn, lp, True)['status'], 'supported')
        self.assertEqual(U.judge898(True, True, True, True, secs, om, pl, fz, fn, bad_lp, True)['status'], 'not supported')     # a place: not invalid
        du = dict(verdict='NOT_MATCH', reasons=['__DATA,__data: unverified'])
        fnu = [dict(f, verdict='MATCH_UNVERIFIED', refs_unverified=2) for f in fn]
        pnd = dict(pl, **{'__DATA,__data': None})
        r = U.judge898(True, True, True, True, secs, du, pnd, fz, fnu, lp, True)
        self.assertEqual((r['status'], r['text_supported_data_unverified']), ('text supported, data unverified', True))
        r = U.judge898(True, True, True, True, secs, du, pnd, fz, fnu, bad_lp, True)                                         # place + data unverified
        self.assertEqual((r['status'], r['supported'], r['text_supported_data_unverified']), ('not supported', False, False))
        for a in ((False, True, True, True), (True, True, False, True), (True, True, True, False)):
            self.assertEqual(U.judge898(*a, secs, om, pl, fz, fn, lp, True)['status'], 'invalid', a)
        self.assertEqual(U.judge898(True, True, True, True, secs, om, pl, fz, fn, lp, False)['status'], 'invalid')
        self.assertEqual(U.judge898(True, False, False, False, None, None, None, None, None, None, True)['status'], 'compile failed')
        self.assertEqual(U.judge898(True, False, False, False, None, None, None, None, None, None, False)['status'], 'invalid')
        for args in ((secs[:1] + [['__DATA', '__data', 72]], om, pl, fz, fn), ([['__TEXT', '__text', 2748], secs[1]], om, pl, fz, fn),
                     (secs, dict(verdict='NOT_MATCH', reasons=['__TEXT,__text: fail']), pl, fz, fn), (secs, om, dict(pl, **{'__TEXT,__text': '0xf004f244'}), fz, fn),
                     (secs, om, pnd, fz, fn), (secs, om, pl, fz[:1] + [['_lf_get_svnode', 156]] + fz[2:], fn),
                     (secs, om, pl, fz, fn[:1] + [dict(fn[0], bytes=1)] + fn[2:]), (secs, om, pl, fz, fn[:1] + [dict(fn[0], refs_differ=1)] + fn[2:]),
                     (secs, om, pl, fz, fn[:1] + [dict(fn[0], verdict='MATCH_UNVERIFIED', refs_unverified=1)] + fn[2:]), (secs, om, pl, fz, fn[:12]),
                     (secs, du, pl, fz, fnu)):
            r = U.judge898(True, True, True, True, *args, lp, True)
            self.assertEqual((r['status'], r['supported'], r['text_supported_data_unverified']), ('not supported', False, False), args[:3])

    def test_choose898(self):
        S = lambda **k: dict({v: 'not supported' for v in U.VIDS898}, **k)
        self.assertEqual(U.choose898(S(n01='supported', n02='supported'), True), 'n01')
        self.assertEqual(U.choose898(S(n03='supported'), True), 'n03')
        self.assertIsNone(U.choose898(S(n01='text supported, data unverified', n02='invalid', n03='compile failed'), True))
        self.assertIsNone(U.choose898(S(n01='supported'), False))


class T899(unittest.TestCase):                                           # plan 899 (D223)
    def test_changes_899(self):
        import m5_sparc_minimon as MM
        import m5_sparc_nfsvn as N
        import m5_sparc_kfork as KF
        ch = U.changes_899()
        self.assertEqual(len(ch), 17)
        self.assertEqual(ch[:16], KF.changes_896())
        self.assertEqual(ch[16], {'V815__L2_145__kern_fork.o': ['NOT_MATCH', 'OBJECT_MATCH']})                 # normalised (plan 899.5)
        v = MM.verdicts_now()
        full = N.apply_changes(v, ch)
        self.assertNotEqual(full, N.apply_changes(v, ch[:16]))
        with self.assertRaises(AssertionError):
            N.apply_changes(v, ch + ch[16:])
        self.assertEqual(full[U.KEY], 'NOT_MATCH')
        self.assertEqual(full['V815__L2_145__kern_fork.o'], 'OBJECT_MATCH')

    def test_provenance_ok899(self):
        ms, os_ = 'a' * 64, 'b' * 64
        good = [U.OVL_FILE, 'net2+authored', 'TUHS ...; %s, through 07 (SHA-256 %s); D052, D024, D223' % (U.NET2_SHA, ms), U.PROV_CITE, U.PROV_NOTICE,
                'plan 899 ... file SHA-256 ' + os_, 'records']
        self.assertTrue(U.provenance_ok899([good], ms, os_))
        def rep(i, x):
            g = list(good); g[i] = x; return [g]
        bads = [[], [good, good], [good[:6]], rep(1, 'net2'), rep(1, 'nextmach+derived'), rep(2, good[2].replace(U.NET2_SHA, 'ufs_lockf.c 7.7')),
                rep(2, good[2].replace(ms, 'c' * 64)), rep(2, good[2].replace('D052, ', '')), rep(2, good[2].replace('D024, ', '')), rep(2, good[2].replace('D223', 'D222')),
                rep(3, 'net2/sys/ufs/ufs_lockf.c; lf_get_svnode: none (written from the original bytes, D024)'),
                rep(4, U.PROV_NOTICE.split('; the SPARC arm')[0]), rep(5, 'plan 899 ... file SHA-256 ' + 'd' * 64)]
        for b in bads:
            self.assertFalse(U.provenance_ok899(b, ms, os_), b)


if __name__ == '__main__':
    unittest.main()
