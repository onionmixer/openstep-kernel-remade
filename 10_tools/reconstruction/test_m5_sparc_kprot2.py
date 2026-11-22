#!/usr/bin/env python3
"""synthetic test of the pure parts of m5_sparc_kprot2.py (plan 902)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_kprot2 as U

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')


class T(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(HERE, U.MAIN), encoding='latin1') as f:
            self.m = f.read()
        self.L = self.m.split('\n')

    def expected(self, vid):                                     # typed here
        L = self.L
        tag = 'plan 902 (SPARC)'
        IF = '#if\tsparc\t/* %s: the SPARC original tests suser() true first; register allocation probe (D024) */' % tag
        E, D = '#else\t/* %s */' % tag, '#endif\t/* %s */' % tag
        su = ['\tif (suser())', '\t\truid = svuid = uid;', '\telse if (uid != ruid && uid != svuid) {', '\t\tu.u_error = EPERM;', '\t\treturn;', '\t}']
        sg = ['\tif (suser())', '\t\trgid = svgid = gid;', '\telse if (gid != rgid && gid != svgid) {', '\t\tu.u_error = EPERM;', '\t\treturn;', '\t}']
        if vid == 'k03':
            su[1], sg[1] = '\t\tsvuid = ruid = uid;', '\t\tsvgid = rgid = gid;'
        du = {'k01': ['\tregister uid_t ruid, svuid, uid;'], 'k02': ['\tuid_t uid;', '\tregister uid_t svuid, ruid;']}.get(vid)
        dg = {'k01': ['\tregister gid_t rgid, svgid, gid;'], 'k02': ['\tgid_t gid;', '\tregister gid_t rgid, svgid;']}.get(vid)
        wrap = lambda arm, old: [IF] + arm + [E] + old + [D]
        out = L[:266] + (wrap(du, L[266:267]) if du else L[266:267]) + L[267:277] + wrap(su, L[277:284]) + L[284:299] \
            + (wrap(dg, L[299:300]) if dg else L[299:300]) + L[300:310] + wrap(sg, L[310:317]) + L[317:]
        return '\n'.join(out)

    def test_edit(self):
        for vid, n, end in (('k01', 639, 640), ('k02', 641, 642), ('k03', 631, 632)):
            t, lmap = U.edit(self.m, vid)
            N = t.split('\n')
            self.assertEqual(t, self.expected(vid), vid)
            self.assertEqual(len(N) - 1, n)
            self.assertEqual([i + 1 for i, l in enumerate(N) if U.TAG in l], U.MARKS[vid])
            self.assertEqual(U.unedit(t), self.m)
            self.assertEqual(sorted(lmap), list(range(1, U.MAIN_LINES + 2)))
            self.assertEqual(lmap[614], end)
            self.assertEqual(lmap[511], U.WARN_NEW[vid])
            self.assertTrue(all(N[lmap[i] - 1] == self.L[i - 1] for i in lmap))

    def test_rejects(self):
        L, J = self.L, '\n'.join
        for bad in (J(L[:266] + ['\tregister uid_t uid,svuid, ruid;'] + L[267:]), J(L[:10] + ['/* sparc */'] + L[11:]), self.m + '\n', self.m[:-1]):
            with self.assertRaises(AssertionError):
                U.edit(bad, 'k01')
        with self.assertRaises(AssertionError):
            U.edit(self.m, 'k04')
        import m5_sparc_kprot as K877
        with self.assertRaises(AssertionError):                                      # a plan 877 text
            U.edit(K877.edit(self.m), 'k01')
        for vid in U.VIDS:
            t = U.edit(self.m, vid)[0]
            with self.assertRaises(AssertionError):
                U.edit(t, 'k01')
            n = t.split('\n')
            with self.assertRaises(AssertionError):
                U.unedit(J(n + [U.ENDIF]))
            with self.assertRaises(AssertionError):
                U.unedit(J(n[:n.index(U.IF)] + n[n.index(U.IF) + 1:]))               # the first #if marker removed (its #else has no #if)
            with self.assertRaises(AssertionError):
                U.unedit(J([l.replace(U.TAG, 'plan 901 (SPARC)') if l == U.IF else l for l in n]))
            k = n.index('\telse if (uid != ruid && uid != svuid) {')
            self.assertEqual(n.count(n[k]), 1)                                       # the changed line is only in the arm
            changed = J(n[:k] + ['\telse if (uid != svuid && uid != ruid) {'] + n[k + 1:])
            self.assertEqual(U.unedit(changed), self.m)
            self.assertNotEqual(changed, t)

    def test_expected_stderr(self):
        with open(os.path.join(HERE, U.CTRL_ERR), 'rb') as f:
            e = f.read()
        self.assertEqual(len(e), 162)
        for vid in U.VIDS:
            self.assertEqual(U.expected_stderr(e, vid), e.replace(b'kern_prot.c:511:', b'kern_prot.c:%d:' % U.WARN_NEW[vid]))
        for bad in (e + e, e.replace(b'warning:', b'error:'), b'', e.replace(b':511:', b':512:')):
            with self.assertRaises(AssertionError):
                U.expected_stderr(bad, 'k01')

    def test_symbol_gate(self):
        texts = [(n, 'SECT', '__text', True, o) for n, o in U.TEXT_PLACES]
        rest = [('_cractive', 'SECT', '__data', True, 0), ('_file_list', 'COMMON', None, True, 8), ('_kfree', 'UNDF', None, True, 0)]
        ctrl = [(n, k, s, e, (o - 12 if o > 2000 else o)) for n, k, s, e, o in texts] + rest
        good = texts + rest
        self.assertTrue(U.symbol_gate(ctrl, good)['ok'])
        self.assertTrue(U.symbol_gate(ctrl, ctrl)['ok'])                             # text places are not looked at

        def rep(name, x):
            return [x if g[0] == name else g for g in good]
        bads = [rep('__setuid', ('__setuid', 'SECT', '__text', False, 2072)), good + [('__setuid', 'SECT', '__text', True, 2072)],
                rep('__setuid', ('__setuidx', 'SECT', '__text', True, 2072)),
                rep('_cractive', ('_cractive', 'SECT', '__data', True, 4)), rep('_cractive', ('_cractive', 'SECT', '__data', False, 0)),
                rep('_cractive', ('_cractivx', 'SECT', '__data', True, 0)), good + [('_x', 'SECT', '__text', False, 8)],
                rep('_file_list', ('_file_list', 'COMMON', None, True, 4)), rep('_file_list', ('_file_list', 'COMMON', None, False, 8)),
                [g for g in good if g[0] != '_kfree'], rep('_kfree', ('_kfree', 'UNDF', None, False, 0)), good + [('_y', 'UNDF', None, True, 0)],
                good + [('_z', 'SECT', '__const', True, 0)], good + [('_a', 'ABS', None, True, 4)]]
        for b in bads:
            self.assertFalse(U.symbol_gate(ctrl, b)['ok'], b)

    def test_judge(self):
        secs = [['__TEXT', '__text', 3944], ['__DATA', '__data', 4]]
        fz = [list(x) for x in U.ORIG_FUNCS]
        fn = [dict(names=[n], verdict='MATCH', bytes=0, refs_differ=0, refs_unverified=0) for n, _ in U.ORIG_FUNCS]
        tp = sorted(U.TEXT_PLACES)
        pl = {'__TEXT,__text': hex(U.TEXT0), '__DATA,__data': '0xf010b1c8'}
        om = dict(verdict='OBJECT_MATCH', reasons=[])
        self.assertEqual(U.judge(True, True, True, True, secs, om, pl, fz, fn, tp, True)['status'], 'supported')
        badtp = sorted([(n, o + 4) if n == '_setpgid' else (n, o) for n, o in U.TEXT_PLACES])
        for args in ((secs, om, pl, fz, fn, badtp), (secs, om, pl, fz[:13] + [['__setuid', 276]] + fz[14:], fn, tp), ([['__TEXT', '__text', 3928], secs[1]], om, pl, fz, fn, tp),
                     (secs, dict(verdict='NOT_MATCH', reasons=['__TEXT,__text: unverified']), pl, fz, fn, tp), (secs, om, dict(pl, **{'__DATA,__data': None}), fz, fn, tp),
                     (secs, om, dict(pl, **{'__TEXT,__text': '0xf000ed50'}), fz, fn, tp), (secs, om, pl, fz, fn[:3] + [dict(fn[3], bytes=4)] + fn[4:], tp),
                     (secs, om, pl, fz, fn[:3] + [dict(fn[3], refs_differ=1)] + fn[4:], tp), (secs, om, pl, fz, fn[:3] + [dict(fn[3], refs_unverified=1)] + fn[4:], tp),
                     (secs, om, pl, fz, fn[:3] + [dict(fn[3], verdict='MATCH_UNVERIFIED')] + fn[4:], tp), (secs, om, pl, fz, fn[:26], tp), (secs, om, pl, fz, [], tp),
                     (secs, om, pl, fz, fn[1:2] + fn[0:1] + fn[2:], tp)):
            r = U.judge(True, True, True, True, *args, True)
            self.assertEqual((r['status'], r['supported']), ('not supported', False), args[1:2])
        for a in ((False, True, True, True), (True, True, False, True), (True, True, True, False)):
            self.assertEqual(U.judge(*a, secs, om, pl, fz, fn, tp, True)['status'], 'invalid', a)
        self.assertEqual(U.judge(True, True, True, True, secs, om, pl, fz, fn, tp, False)['status'], 'invalid')
        self.assertEqual(U.judge(True, False, False, False, None, None, None, None, None, None, True)['status'], 'compile failed')
        self.assertEqual(U.judge(True, False, False, False, None, None, None, None, None, None, False)['status'], 'invalid')

    def test_choose(self):
        S = lambda **k: dict({v: 'not supported' for v in U.VIDS}, **k)
        self.assertEqual(U.choose(S(k01='supported', k03='supported'), True), 'k01')
        self.assertEqual(U.choose(S(k03='supported'), True), 'k03')
        self.assertIsNone(U.choose(S(k01='invalid', k02='compile failed'), True))
        self.assertIsNone(U.choose(S(k01='supported'), False))

    def test_places(self):
        self.assertEqual(dict(U.TEXT_PLACES)['__setuid'], 0xf000f330 - U.TEXT0)
        self.assertEqual(dict(U.TEXT_PLACES)['__setgid'], 0xf000f44c - U.TEXT0)


if __name__ == '__main__':
    unittest.main()
