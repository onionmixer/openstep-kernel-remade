#!/usr/bin/env python3
"""synthetic test of the pure parts of m5_sparc_vnpager.py (plan 892)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_vnpager as U


class T(unittest.TestCase):
    def setUp(self):
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        self.c = open(os.path.join(here, U.COMMON), encoding='latin1').read()
        self.err = open(os.path.join(here, U.CTRL_ERR), 'rb').read()
        self.L = self.c.split('\n')

    def test_edit(self):
        t, lmap = U.edit(self.c)
        n = t.split('\n')
        self.assertEqual(len(n) - 1, 1333)
        self.assertEqual(U.unedit(t), self.c)
        self.assertEqual(t, '\n'.join(self.L[:1122] + U.GROUP + self.L[1123:]))                    # the whole expected text
        self.assertEqual(sorted(lmap), list(range(1, U.COMMON_LINES + 2)))
        self.assertTrue(all(n[lmap[i] - 1] == self.L[i - 1] for i in lmap))
        self.assertEqual([lmap[x] for x in (1122, 1123, 1124, 1188, 1221)], [1122, 1126, 1128, 1192, 1225])
        self.assertEqual([l for l in n if 'sparc' in l][1:], [U.ARCH])                              # the plan 832 branch kept
        self.assertEqual(n[1123], '\tif (mapEntry.offset < pf->pf_hipage)')
        self.assertEqual([i + 1 for i, l in enumerate(n) if 'swapfs' in l], [163, 1123, 1126])     # the extern and the #else side keep swapfs

    def test_rejects(self):
        L = self.L
        J = '\n'.join
        for bad in (J(L[:1122] + ['\tif (mapEntry.offset < pf->pf_hipage ||swapfs_enabled)'] + L[1123:]),   # anchor (and SHA)
                    J(L[:10] + ['/* sparc */'] + L[11:]),                                                    # an arch word
                    self.c + '\n', self.c[:-1]):                                                             # a line more, no final newline
            with self.assertRaises(AssertionError):
                U.edit(bad)
        t = U.edit(self.c)[0]
        with self.assertRaises(AssertionError):                                                             # an edited text again
            U.edit(t)
        n = t.split('\n')
        with self.assertRaises(AssertionError):                                                             # a stray #endif
            U.unedit(J(n + [U.GROUP[4]]))
        with self.assertRaises(AssertionError):                                                             # a marker without its #if
            U.unedit(J([l for l in n if l != U.GROUP[0]]))
        changed = J([('\tif (mapEntry.offset <= pf->pf_hipage)' if l == U.GROUP[1] else l) for l in n])   # an arm line changed: unedit gives the common
        self.assertEqual(U.unedit(changed), self.c)                                                        # file, so the stage check compares whole texts
        self.assertNotEqual(changed, t)

    def test_expected_stderr(self):
        _, lmap = U.edit(self.c)
        e = U.expected_stderr(self.err, lmap)
        want = self.err
        for a, b in ((1231, 1235), (1224, 1228), (1221, 1225)):
            want = want.replace(b'vnode_pager.c:%d:' % a, b'vnode_pager.c:%d:' % b)
        self.assertEqual(e, want)                                                                           # byte for byte (context lines, paths, newlines)
        self.assertEqual(len(self.err), 1185)
        for bad in (self.err + self.err, self.err.replace(b'warning:', b'error:', 1), b'', self.err.replace(b':497:', b':498:')):
            with self.assertRaises((AssertionError, KeyError)):
                U.expected_stderr(bad, lmap)

    def test_symbol_gate(self):
        loc = [(n, k, s, False, v) for n, k, s, v in U.LOCAL]
        ctrl = [('_vnode_pager_vput', 'SECT', '__text', True, 0)] + [(n, k, s, e, (4864 if n == '_visit_file' else v)) for n, k, s, e, v in loc] + \
               [('_c', 'COMMON', None, True, 8), ('_x', 'UNDF', None, True, 0), ('_swapfs_enabled', 'UNDF', None, True, 0)]
        good = [('_vnode_pager_vput', 'SECT', '__text', True, 0)] + loc + [('_c', 'COMMON', None, True, 8), ('_x', 'UNDF', None, True, 0)]
        self.assertTrue(U.symbol_gate(ctrl, good)['ok'])
        self.assertFalse(U.symbol_gate(ctrl, ctrl)['ok'])                                                   # control places and _swapfs_enabled kept

        def rep(name, x):
            return [x if g[0] == name else g for g in good]
        swapped = [(('_pagerfile_bmap', 'SECT', '__text', False, 1152) if g[0] == '_pagerfile_lookup' else
                    ('_pagerfile_lookup', 'SECT', '__text', False, 1296) if g[0] == '_pagerfile_bmap' else g) for g in good]
        bads = [rep('_vnode_pager_vput', ('_vnode_pager_vput', 'SECT', '__text', False, 0)),              # text binding
                good + [('_vnode_pager_vput', 'SECT', '__text', True, 0)],                                 # duplicate
                swapped,                                                                                   # two local names swap places
                rep('_seen_files', ('_seen_files', 'SECT', '__bss', False, 80)),                           # a bss local offset
                rep('_seen_files_max', ('_seen_files_max', 'SECT', '__data', False, 4)),                   # the data local offset
                good + [('_d', 'SECT', '__data', True, 0)],                                                # an external data symbol
                rep('_c', ('_c', 'COMMON', None, True, 4)), rep('_c', ('_c', 'COMMON', None, False, 8)),   # COMMON size, binding
                good + [('_swapfs_enabled', 'UNDF', None, True, 0)],                                       # _swapfs_enabled kept
                [g for g in good if g[0] != '_x'], rep('_x', ('_x', 'UNDF', None, False, 0)),              # another undefined missing, binding
                good + [('_y', 'UNDF', None, True, 0)], good + [('_z', 'SECT', '__const', True, 0)]]       # another undefined, another section
        for b in bads:
            self.assertFalse(U.symbol_gate(ctrl, b)['ok'], b)

    def test_judge(self):
        secs = [['__TEXT', '__text', 5888], ['__DATA', '__data', 239], ['__DATA', '__bss', 140]]
        fz = [list(x) for x in U.ORIG_FUNCS]
        fn = [dict(bytes=0, refs_differ=0)] * 23
        pl = {'__TEXT,__text': hex(U.TEXT0), '__DATA,__data': '0xf0110000', '__DATA,__bss': None}
        ok_bss = U.judge(True, dict(verdict='NOT_MATCH', reasons=['__DATA,__bss: unverified']), pl, secs, fz, fn)
        self.assertEqual(ok_bss, dict(text_data_supported=True, bss_only_unverified=True, supported=False))
        self.assertEqual(U.judge(True, dict(verdict='OBJECT_MATCH', reasons=[]), pl, secs, fz, fn),
                         dict(text_data_supported=True, bss_only_unverified=False, supported=True))
        l1b = dict(verdict='NOT_MATCH', reasons=['__DATA,__bss: unverified'])
        for args in ((False, l1b, pl, secs, fz, fn),                                                            # gates false
                     (True, dict(verdict='NOT_MATCH', reasons=['__TEXT,__text: unverified']), pl, secs, fz, fn),  # another reason
                     (True, l1b, dict(pl, **{'__TEXT,__text': '0xf008ac2c'}), secs, fz, fn),                     # text elsewhere
                     (True, l1b, dict(pl, **{'__DATA,__data': None}), secs, fz, fn),                             # data not placed
                     (True, l1b, pl, secs[:2] + [['__DATA', '__bss', 144]], fz, fn),                            # bss size
                     (True, l1b, pl, secs, fz[:18] + [['_vnode_pager_truncate', 348]] + fz[19:], fn),           # a function size
                     (True, l1b, pl, secs, fz, fn[:5] + [dict(bytes=1, refs_differ=0)] + fn[6:]),               # a byte difference
                     (True, l1b, pl, secs, fz, fn[:5] + [dict(bytes=0, refs_differ=1)] + fn[6:])):              # a reference difference
            self.assertFalse(U.judge(*args)['text_data_supported'], args[0:2])

    def test_changes_and_cbi_893(self):                         # plan 893
        import m5_sparc_minimon as MM
        import m5_sparc_nfsvn as N
        ch = U.changes_893()
        self.assertEqual(len(ch), 16)
        self.assertEqual([sorted(c) for c in ch][-1], ['V815__L2_208__kern_exec.o'])
        v = MM.verdicts_now()
        full = N.apply_changes(v, ch)
        self.assertNotEqual(full, N.apply_changes(v, ch[:15]))
        with self.assertRaises(AssertionError):
            N.apply_changes(v, ch + ch[15:])
        self.assertEqual(full[U.KEY], 'NOT_MATCH')
        base = {'a', 'b'}
        keep = set(base)
        self.assertEqual(U.cbi_893(base, dict(classification='CODE+BSS_INFERRED', l1=dict(verdict='NOT_MATCH')), U.KEY), {'a', 'b', U.KEY})
        self.assertEqual(base, keep)                                                                    # the input set unchanged
        self.assertEqual(U.cbi_893(base, dict(classification=None, l1=dict(verdict='NOT_MATCH')), U.KEY), base)
        with self.assertRaises(AssertionError):                                                         # already in the set
            U.cbi_893(base | {U.KEY}, dict(classification='CODE+BSS_INFERRED', l1=dict(verdict='NOT_MATCH')), U.KEY)
        with self.assertRaises(AssertionError):                                                         # CBI but L1 OBJECT_MATCH
            U.cbi_893(base, dict(classification='CODE+BSS_INFERRED', l1=dict(verdict='OBJECT_MATCH')), U.KEY)

    def test_bss_classify(self):
        ch = dict(range_not_wrapping=True, aligned=True, inside_zero_fill_image_section=True, no_image_symbol_inside=True,
                  no_known_overlap=True, field_targets_in_range=True, equal_to_l1_placement=True)
        recs = [dict(type='HI22', scattered=False, pcrel=False), dict(type='LO10', scattered=False, pcrel=False), dict(type='LO10', scattered=True, pcrel=False)]
        ok = U.bss_classify(True, ch, [], [], True, recs)
        self.assertEqual((ok['conclusion'], ok['classification'], ok['split_single'], ok['checks']['no_candidate_overlap']), ('reference-inferred', 'CODE+BSS_INFERRED', False, True))
        self.assertIsNone(U.bss_classify(True, ch, [], [('x', 0, 4)], True, recs)['classification'])          # an overlap
        self.assertIsNone(U.bss_classify(True, ch, [], [], False, recs)['classification'])                    # negative check undetected (not the D188 pair)
        self.assertIsNone(U.bss_classify(True, dict(ch, aligned=False), [], [], True, recs)['classification'])   # one plan 825 check fails
        self.assertIsNone(U.bss_classify(True, ch, ['p'], [], True, recs)['classification'])                  # a problem
        self.assertIsNone(U.bss_classify(False, ch, [], [], True, recs)['classification'])                    # L1 not bss-only
        self.assertIsNone(U.bss_classify(True, ch, [], None, True, recs)['classification'])                   # no candidate (overlap None)
        two = recs[:2]
        self.assertEqual(U.bss_classify(True, ch, [], [], False, two)['conclusion'], 'reference-inferred-single')   # the D188 case stays as the tool says

    def test_manifest_entry(self):
        import tempfile, shutil
        d = tempfile.mkdtemp(dir=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'scratch'))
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


if __name__ == '__main__':
    unittest.main()
