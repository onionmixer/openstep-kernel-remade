#!/usr/bin/env python3
"""synthetic test of the pure parts of m5_sparc_kfork.py (plan 894)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_kfork as U

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')


class T(unittest.TestCase):
    def setUp(self):
        self.m = open(os.path.join(HERE, U.MAIN), encoding='latin1').read()
        self.L = self.m.split('\n')

    def expected(self, vid):
        L = self.L
        head = L[:232] + (['#if\tsparc\t/* plan 894 (SPARC): no newpid label in the SPARC original */', '#else\t/* plan 894 (SPARC) */',
                           'newpid:', '#endif\t/* plan 894 (SPARC) */'] if vid == 'f02' else ['newpid:'])
        return '\n'.join(head + L[233:269]
                         + ['#if\tsparc\t/* plan 894 (SPARC): the SPARC original increments mpid here and branches to retry (no branch back to newpid) */',
                            '\tif (!insert_posix_proc(pp, mpid)) {', '\t\tmpid++;', '\t\tgoto retry;', '\t}', '#else\t/* plan 894 (SPARC) */',
                            '\tif (!insert_posix_proc(pp, mpid))', '\t\tgoto newpid;', '#endif\t/* plan 894 (SPARC) */'] + L[271:])

    def test_edit(self):
        for vid, n, marks in (('f01', 531, [270, 275, 278]), ('f02', 534, [233, 234, 236, 273, 278, 281])):
            t, lmap = U.edit(self.m, vid)
            N = t.split('\n')
            self.assertEqual(t, self.expected(vid))                                         # the whole expected text
            self.assertEqual(len(N) - 1, n)
            self.assertEqual([i + 1 for i, l in enumerate(N) if U.TAG in l], marks)
            self.assertEqual(U.unedit(t), self.m)
            self.assertEqual(sorted(lmap), list(range(1, U.MAIN_LINES + 2)))
            self.assertTrue(all(N[lmap[i] - 1] == self.L[i - 1] for i in lmap))
            sh = 3 if vid == 'f02' else 0
            self.assertEqual([lmap[x] for x in (160, 185, 232, 233, 269, 270, 271, 272, 524)],
                             [160, 185, 232, 233 + (2 if vid == 'f02' else 0), 269 + sh, 276 + sh, 277 + sh, 279 + sh, 531 + sh])
            self.assertEqual([i + 1 for i, l in enumerate(N) if 'newpid' in l][-1], 277 + sh)       # the #else side keeps goto newpid
            self.assertEqual([i + 1 for i, l in enumerate(N) if l == 'newpid:'], [233 + (2 if vid == 'f02' else 0)])

    def test_rejects(self):
        L, J = self.L, '\n'.join
        bads = [J(L[:270] + ['\t\tgoto  newpid;'] + L[271:]),                     # anchor (and SHA)
                J(L[:10] + ['/* sparc */'] + L[11:]),                                # an arch word
                self.m + '\n', self.m[:-1]]                                          # a line more, no final newline
        for bad in bads:
            with self.assertRaises(AssertionError):
                U.edit(bad, 'f01')
        with self.assertRaises(AssertionError):
            U.edit(self.m, 'f03')
        for vid in U.VIDS:
            t = U.edit(self.m, vid)[0]
            with self.assertRaises(AssertionError):                                  # an edited text again
                U.edit(t, 'f01')
            n = t.split('\n')
            with self.assertRaises(AssertionError):                                  # a stray #endif
                U.unedit(J(n + [U.ENDIF]))
            with self.assertRaises(AssertionError):                                  # a marker without its #if
                U.unedit(J([l for l in n if l != U.IF_GOTO]))
            with self.assertRaises(AssertionError):                                  # the marker text changed
                U.unedit(J([l.replace(U.TAG, 'plan 893 (SPARC)') if l == U.IF_GOTO else l for l in n]))
            changed = J([('\t\tmpid += 2;' if l == '\t\tmpid++;' and i > 260 else l) for i, l in enumerate(n)])
            self.assertEqual(U.unedit(changed), self.m)                              # an arm line changed: unedit gives 07,
            self.assertNotEqual(changed, t)                                          # so the stage check compares whole texts
        f02 = U.edit(self.m, 'f02')[0].split('\n')
        self.assertEqual(f02[232], U.IF_LABEL)
        with self.assertRaises(AssertionError):                                      # the empty label arm without its #if
            U.unedit(J(f02[:232] + f02[233:]))

    def test_symbol_gate(self):
        ctrl = ([('_fork', 'SECT', '__text', True, 0), ('_cloneproc', 'SECT', '__text', True, 528), ('_pidchecked.32', 'SECT', '__data', False, 8),
                 ('_active_u', 'COMMON', None, True, 8), ('_mpid', 'UNDF', None, True, 0)])
        good = [(n, k, s, e, (544 if n == '_cloneproc' else v)) for n, k, s, e, v in ctrl]
        self.assertTrue(U.symbol_gate(ctrl, good)['ok'])
        self.assertTrue(U.symbol_gate(ctrl, [('_pidchecked.33', 'SECT', '__data', False, 8) if g[0] == '_pidchecked.32' else g for g in good])['ok'])

        def rep(name, x):
            return [x if g[0] == name else g for g in good]
        bads = [rep('_fork', ('_fork', 'SECT', '__text', False, 0)),                    # text binding (then also a second local)
                good + [('_fork', 'SECT', '__text', True, 0)],                          # duplicate
                rep('_pidchecked.32', ('_pidcheck.32', 'SECT', '__data', False, 8)),    # local name form
                rep('_pidchecked.32', ('_pidchecked.32', 'SECT', '__data', False, 12)), # local offset
                rep('_pidchecked.32', ('_pidchecked.32', 'SECT', '__data', True, 8)),   # local made external (a data external)
                rep('_pidchecked.32', ('_pidchecked.32', 'SECT', '__bss', False, 8)),   # local section
                good + [('_d', 'SECT', '__data', True, 0)],                             # an external data symbol
                rep('_active_u', ('_active_u', 'COMMON', None, True, 4)), rep('_active_u', ('_active_u', 'COMMON', None, False, 8)),
                [g for g in good if g[0] != '_mpid'], rep('_mpid', ('_mpid', 'UNDF', None, False, 0)), good + [('_y', 'UNDF', None, True, 0)],
                good + [('_z', 'SECT', '__const', True, 0)],                            # another section
                good + [('_a', 'ABS', None, True, 4)]]                                  # another kind
        for b in bads:
            self.assertFalse(U.symbol_gate(ctrl, b)['ok'], b)

    def test_collect_fail_ok(self):
        ok = 'COLLECT FAILED\n   command 00 exit 1\n   EXPECT stage/P894f01__L2_145__kern_fork.o missing, empty or not Mach-O\n'
        self.assertTrue(U.collect_fail_ok(ok))
        for bad in ('', 'published x', ok + '   input.actual differs\n', 'COLLECT FAILED\n   command 00 exit 1\n',
                    'COLLECT FAILED\n   EXPECT stage/x.o missing, empty or not Mach-O\n', ok.replace('exit 1', 'exit 0'),
                    ok + '   hash/size mismatch stage/x\n', ok.replace('COLLECT FAILED', 'kr_run: no DONE')):
            self.assertFalse(U.collect_fail_ok(bad), bad)

    def test_judge(self):
        secs = [['__TEXT', '__text', 1900], ['__DATA', '__data', 49]]
        fz = [list(x) for x in U.ORIG_FUNCS]
        fn = [dict(verdict='MATCH', bytes=0, refs_differ=0, refs_unverified=0)] * 12
        pl = {'__TEXT,__text': hex(U.TEXT0), '__DATA,__data': '0xf010b078'}
        om = dict(verdict='OBJECT_MATCH', reasons=[])
        self.assertEqual(U.judge(True, True, True, True, secs, om, pl, fz, fn)['status'], 'supported')
        du = dict(verdict='NOT_MATCH', reasons=['__DATA,__data: unverified'])
        fnu = [dict(f, verdict='MATCH_UNVERIFIED', refs_unverified=2) for f in fn]
        r = U.judge(True, True, True, True, secs, du, dict(pl, **{'__DATA,__data': None}), fz, fnu)
        self.assertEqual((r['status'], r['supported'], r['text_supported_data_unverified']), ('text supported, data unverified', False, True))
        self.assertEqual(U.judge(False, True, True, True, secs, om, pl, fz, fn)['status'], 'invalid')                 # a run gate
        self.assertEqual(U.judge(True, True, False, True, secs, om, pl, fz, fn)['status'], 'invalid')                 # stderr
        self.assertEqual(U.judge(True, True, True, False, secs, om, pl, fz, fn)['status'], 'invalid')                 # symbols
        self.assertEqual(U.judge(True, False, False, False, None, None, None, None, None)['status'], 'compile failed')
        self.assertEqual(U.judge(False, False, False, False, None, None, None, None, None)['status'], 'invalid')
        for args in ((secs[:1] + [['__DATA', '__data', 48]], om, pl, fz, fn),                                         # data size
                     ([['__TEXT', '__text', 1884], secs[1]], om, pl, fz, fn),                                         # text size
                     (secs, dict(verdict='NOT_MATCH', reasons=['__TEXT,__text: unverified']), pl, fz, fn),          # another reason
                     (secs, om, dict(pl, **{'__TEXT,__text': '0xf000d6c4'}), fz, fn),                                 # text elsewhere
                     (secs, om, dict(pl, **{'__DATA,__data': None}), fz, fn),                                         # data not placed
                     (secs, om, pl, fz[:4] + [['_cloneproc', 1048]] + fz[5:], fn),                                     # a function size
                     (secs, om, pl, fz, fn[:4] + [dict(fn[0], bytes=1)] + fn[5:]),                                     # a byte difference
                     (secs, om, pl, fz, fn[:4] + [dict(fn[0], refs_differ=1)] + fn[5:]),                               # a reference difference
                     (secs, om, pl, fz, fn[:4] + [dict(fn[0], verdict='MATCH_UNVERIFIED', refs_unverified=1)] + fn[5:]),
                     (secs, om, pl, fz, fn[:11]),                                                                      # a function missing
                     (secs, du, pl, fz, fnu)):                                                                         # data reason but placed
            r = U.judge(True, True, True, True, *args)
            self.assertEqual((r['status'], r['supported'], r['text_supported_data_unverified']), ('not supported', False, False), args)

    def test_choose(self):
        self.assertEqual(U.choose(dict(f01='supported', f02='supported'), True), 'f01')
        self.assertEqual(U.choose(dict(f01='not supported', f02='supported'), True), 'f02')
        self.assertEqual(U.choose(dict(f01='compile failed', f02='supported'), True), 'f02')
        self.assertIsNone(U.choose(dict(f01='not supported', f02='text supported, data unverified'), True))
        self.assertIsNone(U.choose(dict(f01='supported', f02='supported'), False))                     # global gate false

    def test_manifest_entry(self):
        import tempfile, shutil
        d = tempfile.mkdtemp(dir=os.path.join(HERE, 'scratch'))
        try:
            p = os.path.join(d, 'output.manifest')
            with open(p, 'w') as f:
                f.write('ab 3 stage/x.o\n')
            self.assertEqual(U.manifest_entry(d, 'stage/x.o'), ('ab', 3))
            self.assertIsNone(U.manifest_entry(d, 'stage/y.o'))
            with open(p, 'a') as f:
                f.write('cd 4 stage/x.o\n')
            with self.assertRaises(AssertionError):
                U.manifest_entry(d, 'stage/x.o')
        finally:
            shutil.rmtree(d)


class T895(unittest.TestCase):                                           # plan 895
    def setUp(self):
        with open(os.path.join(HERE, U.MAIN), encoding='latin1') as f:
            self.m = f.read()
        self.L = self.m.split('\n')

    def expected(self, vid):
        L = self.L
        arm = (['\tstruct posix_proc *pp;', '', '\tpp = alloc_posix_proc();', '\treturn (cloneproc(u.u_procp, isvfork, pp));'] if vid == 'g01'
               else ['\tstruct posix_proc *pp = alloc_posix_proc();', '', '\treturn (cloneproc(u.u_procp, isvfork, pp));'])
        return '\n'.join(L[:195] + ['#if\tsparc\t/* plan 895 (SPARC): the SPARC original calls alloc_posix_proc before it reads u.u_procp */'] + arm
                         + ['#else\t/* plan 895 (SPARC) */', '\treturn (cloneproc(u.u_procp, isvfork, alloc_posix_proc()));\t/* plan 202 */',
                            '#endif\t/* plan 895 (SPARC) */'] + L[196:269]
                         + ['#if\tsparc\t/* plan 895 (SPARC): the SPARC original increments mpid here and branches to retry (no branch back to newpid) */',
                            '\tif (!insert_posix_proc(pp, mpid)) {', '\t\tmpid++;', '\t\tgoto retry;', '\t}', '#else\t/* plan 895 (SPARC) */',
                            '\tif (!insert_posix_proc(pp, mpid))', '\t\tgoto newpid;', '#endif\t/* plan 895 (SPARC) */'] + L[271:])

    def test_edit895(self):
        for vid, n, marks, k196, kpid in (('g01', 538, [196, 201, 203, 277, 282, 285], 202, 240), ('g02', 537, [196, 200, 202, 276, 281, 284], 201, 239)):
            t, lmap = U.edit895(self.m, vid)
            N = t.split('\n')
            self.assertEqual(t, self.expected(vid))
            self.assertEqual(len(N) - 1, n)
            self.assertEqual([i + 1 for i, l in enumerate(N) if U.TAG895 in l], marks)
            self.assertNotIn(U.TAG, t)
            self.assertEqual(U.unedit895(t), self.m)
            self.assertEqual(sorted(lmap), list(range(1, U.MAIN_LINES + 2)))
            self.assertTrue(all(N[lmap[i] - 1] == self.L[i - 1] for i in lmap))
            self.assertEqual([lmap[x] for x in (160, 185, 195, 196, 197, 233, 524, 525)], [160, 185, 195, k196, k196 + 2, kpid, n, n + 1])
            self.assertEqual([i + 1 for i, l in enumerate(N) if l == 'newpid:'], [kpid])

    def test_rejects895(self):
        L, J = self.L, '\n'.join
        for bad in (J(L[:195] + ['\treturn (cloneproc(u.u_procp, isvfork, alloc_posix_proc()));'] + L[196:]),   # anchor (and SHA)
                    J(L[:10] + ['/* sparc */'] + L[11:]), self.m + '\n', self.m[:-1], U.edit(self.m, 'f01')[0]):  # arch word, lines, a plan 894 text
            with self.assertRaises(AssertionError):
                U.edit895(bad, 'g01')
        with self.assertRaises(AssertionError):
            U.edit895(self.m, 'f01')
        for vid in U.VIDS895:
            t = U.edit895(self.m, vid)[0]
            with self.assertRaises(AssertionError):                                  # an edited text again
                U.edit895(t, 'g01')
            n = t.split('\n')
            with self.assertRaises(AssertionError):                                  # a stray #endif
                U.unedit895(J(n + [U.ENDIF895]))
            with self.assertRaises(AssertionError):                                  # a marker without its #if
                U.unedit895(J([l for l in n if l != U.IF_NEWPROC]))
            with self.assertRaises(AssertionError):                                  # the marker text changed
                U.unedit895(J([l.replace(U.TAG895, 'plan 894 (SPARC)') if l == U.IF_NEWPROC else l for l in n]))
            changed = J([('\treturn (cloneproc(u.u_procp, 0, pp));' if l == '\treturn (cloneproc(u.u_procp, isvfork, pp));' else l) for l in n])
            self.assertEqual(U.unedit895(changed), self.m)                           # an arm line changed: unedit gives 07,
            self.assertNotEqual(changed, t)                                          # so the stage check compares whole texts

    def test_judge_choose895(self):
        secs = [['__TEXT', '__text', 1900], ['__DATA', '__data', 49]]
        fz = [list(x) for x in U.ORIG_FUNCS]
        fn = [dict(verdict='MATCH', bytes=0, refs_differ=0, refs_unverified=0)] * 12
        pl = {'__TEXT,__text': hex(U.TEXT0), '__DATA,__data': '0xf010b078'}
        om = dict(verdict='OBJECT_MATCH', reasons=[])
        self.assertEqual(U.judge(True, True, True, True, secs, om, pl, fz, fn, True)['status'], 'supported')
        r = U.judge(True, True, True, True, secs, om, pl, fz, fn, False)                                    # the global gate false
        self.assertEqual((r['status'], r['supported'], r['gates_ok']), ('invalid', False, False))
        self.assertEqual(U.judge(True, False, False, False, None, None, None, None, None, False)['status'], 'invalid')
        self.assertEqual(U.choose(dict(g01='supported', g02='supported'), True, U.VIDS895), 'g01')
        self.assertEqual(U.choose(dict(g01='not supported', g02='supported'), True, U.VIDS895), 'g02')
        self.assertIsNone(U.choose(dict(g01='not supported', g02='invalid'), True, U.VIDS895))
        self.assertIsNone(U.choose(dict(g01='supported', g02='supported'), False, U.VIDS895))
        self.assertIsNone(U.choose(dict(g01='supported', g02='supported'), True))                          # the plan 894 order does not see g names


class T896(unittest.TestCase):                                           # plan 896 (D222)
    def test_changes_896(self):
        import m5_sparc_minimon as MM
        import m5_sparc_nfsvn as N
        import m5_sparc_vnpager as VN
        ch = U.changes_896()
        self.assertEqual(ch, VN.changes_893())
        self.assertEqual(len(ch), 16)
        v = MM.verdicts_now()
        full = N.apply_changes(v, ch)
        self.assertNotEqual(full, N.apply_changes(v, ch[:15]))                                       # one left out
        with self.assertRaises(AssertionError):                                                         # applied twice
            N.apply_changes(v, ch + ch[15:])
        self.assertEqual(full[U.KEY], 'NOT_MATCH')

    def test_provenance_ok(self):
        ms, os_ = 'a' * 64, 'b' * 64
        good = [U.OVL_FILE, 'nextmach+darwin01', 'url, through 07 (SHA-256 %s); %s; D013, D024, D061, D222' % (ms, U.DARWIN_TAR), U.PROV_CITE,
                "notices ... (D024) ... plan 400 (Darwin) ... Apple APSL 1.0 ...", 'plan 896 ... file SHA-256 ' + os_, 'records']
        self.assertTrue(U.provenance_ok([good], ms, os_))
        def rep(i, x):
            g = list(good); g[i] = x; return [g]
        bads = [[], [good, good], [good[:6]], rep(1, 'nextmach+derived'), rep(2, good[2].replace(ms, 'c' * 64)), rep(2, good[2].replace(U.DARWIN_TAR, '')),
                rep(2, good[2].replace('D061, ', '')), rep(2, good[2].replace('D222', 'D221')), rep(3, 'mk-108.1/bsd/kern_fork.c:172-173'),
                rep(4, good[4].replace('APSL 1.0', 'APSL')), rep(4, good[4].replace('plan 400 (Darwin)', 'plan 400')), rep(4, good[4].replace('D024', '')),
                rep(5, 'plan 896 ... file SHA-256 ' + 'd' * 64)]
        for b in bads:
            self.assertFalse(U.provenance_ok(b, ms, os_), b)


if __name__ == '__main__':
    unittest.main()
