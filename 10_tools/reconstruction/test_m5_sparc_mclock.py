#!/usr/bin/env python3
"""synthetic test of the pure parts of m5_sparc_mclock.py (plan 881)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_mclock as U


class T(unittest.TestCase):
    def setUp(self):
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        self.m = open(os.path.join(here, U.MAIN), encoding='latin1').read()
        self.k = open(os.path.join(here, U.M68K), encoding='latin1').read()
        self.L = self.m.split('\n')

    def test_edit(self):
        t = U.edit(self.m, self.k)
        n = t.split('\n')
        km = self.k.split('\n')
        self.assertEqual(len(n) - 1, 388)
        self.assertEqual(U.unedit(t), self.m)
        self.assertEqual([i + 1 for i, l in enumerate(n) if 'plan 881' in l], [63, 65, 184, 186, 191, 193])
        self.assertEqual([n[k] for k in (63, 184, 191)], [U.ANCHOR[63], U.ANCHOR[182], U.ANCHOR[187]])
        self.assertEqual(len(km), len(n))
        self.assertEqual([i + 1 for i in range(len(n)) if n[i] != km[i]], [63, 65, 184, 186, 191, 193])   # only the marker lines differ from m68k
        self.assertIn('as in the m68k original', t)                                                          # the 07 line-201 comment stays
        self.assertNotIn('plan 473 (m68k)', t)
        self.assertEqual('\n'.join(l for l in n if 'plan 881' not in l), self.m)                    # only whole marker lines are added

    def test_rejects(self):
        L = self.L
        for bad in ('\n'.join(L[:62] + ['unsigned long long time_of_boot;'] + L[63:]),            # an anchor changed
                    '\n'.join(L[:181] + ['\t\t    time_of_boot -= tickdelta * 100;\t/* plan 235 */'] + L[182:]),
                    '\n'.join(L[:10] + ['/* sparc */'] + L[11:]),                                 # an arch word present
                    '\n'.join(L[:10] + ['/* plan 881 */'] + L[11:]),                              # a plan 881 text present
                    self.m + '\n'):                                                               # one more line
            with self.assertRaises(AssertionError):
                U.edit(bad, self.k)
        with self.assertRaises(AssertionError):                                                  # the m68k overlay changed
            U.edit(self.m, self.k.replace('#endif\t/* plan 473 (m68k) */', '#endif /* plan 473 (m68k) */', 1))
        t = U.edit(self.m, self.k).split('\n')
        J = '\n'.join
        with self.assertRaises(AssertionError):                                                  # a stray #endif
            U.unedit(J(t + [U.SPARC_MARK[1]]))
        with self.assertRaises(AssertionError):                                                  # a marker text changed
            U.unedit(J([l + ' x' if l == U.SPARC_MARK[0] else l for l in t]))
        with self.assertRaises(AssertionError):                                                  # a marker line missing
            U.unedit(J(t[:64] + t[65:]))
        with self.assertRaises(AssertionError):                                                  # a group line changed
            U.unedit(J(t[:63] + ['unsigned long long\ttime_of_boot;'] + t[64:]))
        with self.assertRaises(AssertionError):                                                  # a group twice
            U.unedit(J(t[:65] + t[62:65] + t[65:]))

    def test_symbol_gate(self):
        ctrl = [('_a', 'SECT', '__text', True, 0), ('_service_timer', 'SECT', '__text', False, 500), ('_timer_lock', 'SECT', '__bss', False, 0),
                ('_v', 'SECT', '__data', True, 0), ('_master_cpu', 'COMMON', None, True, 8), ('_time_of_boot', 'COMMON', None, True, 8),
                ('_x', 'UNDF', None, True, 0)]
        good = [('_a', 'SECT', '__text', True, 0), ('_service_timer', 'SECT', '__text', False, 400), ('_timer_lock', 'SECT', '__bss', False, 0),
                ('_v', 'SECT', '__data', True, 0), ('_master_cpu', 'COMMON', None, True, 8), ('_x', 'UNDF', None, True, 0)]
        self.assertTrue(U.symbol_gate(ctrl, good)['ok'])
        def rep(i, x):
            g = list(good); g[i] = x; return g
        bads = [rep(0, ('_a', 'SECT', '__text', False, 0)),                     # text binding changed
                good + [('_a', 'SECT', '__text', True, 0)],                      # duplicate
                rep(1, ('_service_timer', 'SECT', '__text', False, 500)),        # local at the control place
                rep(1, ('_service_timerx', 'SECT', '__text', False, 400)),       # local name changed
                rep(2, ('_timer_lock', 'SECT', '__bss', False, 4)),              # bss local moved
                rep(3, ('_v', 'SECT', '__data', True, 4)),                       # data offset
                good + [('_time_of_boot', 'COMMON', None, True, 8)],             # COMMON _time_of_boot kept
                rep(4, ('_master_cpu', 'COMMON', None, True, 4)),                # COMMON size
                good + [('_y', 'UNDF', None, True, 0)],                          # another undefined
                good[:5],                                                        # an undefined missing
                rep(5, ('_x', 'UNDF', None, False, 0)),                          # undefined binding
                good + [('_z', 'SECT', '__const', True, 0)]]                     # another section
        for b in bads:
            self.assertFalse(U.symbol_gate(ctrl, b)['ok'], b)
        self.assertFalse(U.symbol_gate([x for x in ctrl if x[0] != '_time_of_boot'], good)['ok'])   # the control must have _time_of_boot

    def test_changes_882(self):                                  # plan 882: plans 848 ... 880 once each, in order
        import m5_sparc_minimon as MM
        import m5_sparc_nfsvn as N
        ch = U.changes_882()
        self.assertEqual([sorted(c) for c in ch][-3:], [['V815__L2_130__vfs_dnlc.o'], ['V815__L2_067__vm_resident.o'], ['V815__L2_085__xdr_mbuf_117.o']])
        self.assertEqual(len(ch), 14)
        v = MM.verdicts_now()
        full = N.apply_changes(v, ch)
        self.assertNotEqual(full, N.apply_changes(v, ch[:13]))          # plan 880 left out
        with self.assertRaises(AssertionError):
            N.apply_changes(v, ch + ch[13:])
        self.assertEqual(full[U.KEY], 'NOT_MATCH')

    def test_cbi_882(self):
        before = {'a', 'b'}
        good = dict(classification='CODE+BSS_INFERRED', l1=dict(verdict='NOT_MATCH'))
        self.assertEqual(U.cbi_882(before, good, 'k'), {'a', 'b', 'k'})
        self.assertEqual(U.cbi_882(before, dict(classification=None, l1=dict(verdict='NOT_MATCH')), 'k'), {'a', 'b'})   # not classified: unchanged
        with self.assertRaises(AssertionError):                                                                   # already in the set
            U.cbi_882({'a', 'k'}, good, 'k')
        with self.assertRaises(AssertionError):                                                                   # an OBJECT_MATCH object is not CBI
            U.cbi_882(before, dict(classification='CODE+BSS_INFERRED', l1=dict(verdict='OBJECT_MATCH')), 'k')
        self.assertEqual(before, {'a', 'b'})                                                                      # the input is not changed

    def test_bss_candidates(self):
        zo = [dict(object='x', candidate=[16, 20]), dict(object='y')]
        m = dict(classification='CODE+BSS_INFERRED', bss=dict(candidate=['0x20', '0x24']))
        n = dict(classification='CODE+BSS_INFERRED', bss=dict(candidate=['0x30', '0x38']))
        self.assertEqual(U.bss_candidates(zo, m, 'm', n, 'n'), [(16, 20, 'x'), (32, 36, 'm'), (48, 56, 'n')])
        with self.assertRaises(AssertionError):
            U.bss_candidates(zo, dict(m, classification=None), 'm', n, 'n')
        with self.assertRaises(AssertionError):
            U.bss_candidates(zo, m, 'x', n, 'n')

    def test_manifest_entry(self):
        import tempfile, shutil
        d = tempfile.mkdtemp(dir=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'scratch'))
        try:
            with open(os.path.join(d, 'output.manifest'), 'w') as f:
                f.write('ab 3 stage/x.o\n')
            self.assertEqual(U.manifest_entry(d, 'stage/x.o'), ('ab', 3))
            self.assertIsNone(U.manifest_entry(d, 'stage/y.o'))
            self.assertNotEqual(U.manifest_entry(d, 'stage/x.o'), ('ac', 3))
        finally:
            shutil.rmtree(d)


if __name__ == '__main__':
    unittest.main()
