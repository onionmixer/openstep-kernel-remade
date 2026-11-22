#!/usr/bin/env python3
"""synthetic tests of common_18334.py and of the plan 822 marker check (plan 822, D186)."""
import os, sys, unittest, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common_18334 as C


class Convention(unittest.TestCase):
    def test_wrap_strip_view(self):
        main = 'a\n\tif (x != y) {\nb\n'
        w = C.wrap(['\tif (x != y) {'], ['\tif (y != x) {'], 'V1')
        t = 'a\n' + '\n'.join(w) + '\nb\n'
        self.assertEqual(C.strip(t), main)
        self.assertEqual(C.view(t), 'a\n\tif (y != x) {\nb\n')
        self.assertEqual(sum(1 for l in t.split('\n') if C.MARK in l), 4)
        self.assertEqual(w[0], '#if\t!m68k && !sparc\t/* plan 822 (183.34) */')

    def test_insert_and_block(self):
        t = 'x\n\tshort p = 1;' + C.suffix('V8a') + '\n' + '\n'.join(C.wrap(['1', '2', '3'], ['3', '1', '2'], 'V9.4')) + '\n'
        self.assertEqual(C.view(t), 'x\n\tshort p = 1;\n3\n1\n2\n')
        self.assertEqual(C.strip(t), 'x\n1\n2\n3\n')

    def test_view_rejects_broken_blocks(self):
        with self.assertRaises(AssertionError):
            C.view(C.IF + '\nold\n')
        with self.assertRaises(AssertionError):
            C.view(C.ELSE + '\n')

    def test_tables(self):
        self.assertEqual(sorted(C.M68K), sorted(k for k in C.COMMON if k in C.M68K))
        self.assertEqual(sum(v[1] for v in C.COMMON.values() if v[2] == 822), 47)
        self.assertEqual(C.files_of(824), ['src/bsd/kern/tty.c'])
        self.assertEqual(set(C.COMMON_MARKERS), {C.mark(822), C.mark(824), C.mark(830), C.mark(832), C.mark(837), C.mark(848)})   # plans 830, 832, 837, 848
        self.assertEqual(C.COMMON_MARKERS[C.mark(848)], {'src/bsd/specfs/spec_vnodeops.c': 9})   # plan 848 (D201)
        self.assertEqual((C.PROBE[848], C.files_of(848)), (847, ['src/bsd/specfs/spec_vnodeops.c']))
        self.assertNotIn('src/bsd/specfs/spec_vnodeops.c', C.M68K)
        self.assertEqual(C.COMMON_MARKERS[C.mark(837)], {'src/bsd/netinet/tcp_output.c': 46})
        self.assertEqual(C.COMMON_MARKERS[C.mark(832)], {'src/vm/vm_pager.c': 12, 'src/vm/vm_pager.h': 4, 'src/vm/vnode_pager.h': 4, 'src/vm/vnode_pager.c': 4})
        self.assertIn('src/vm/vm_pager.c', C.M68K)
        self.assertEqual(C.COMMON_MARKERS[C.mark(830)], {'src/bsd/net/if_venip.c': 4})
        self.assertEqual(C.files_of(830), ['src/bsd/net/if_venip.c'])
        self.assertIn('src/bsd/net/if_venip.c', C.M68K)
        self.assertEqual(C.COMMON_MARKERS[C.mark(824)], {'src/bsd/kern/tty.c': 8})
        self.assertNotIn('src/bsd/kern/tty.c', C.COMMON_MARKERS[C.mark(822)])

    def test_plans(self):                                        # plan 824
        t = 'a\n' + '\n'.join(C.wrap(['x'], ['y'], 'V1')) + '\nb\n' + '\n'.join(C.wrap(['u'], ['w'], 'V2', 824)) + '\nc\n'
        self.assertEqual(C.strip(t), 'a\nx\nb\nu\nc\n')
        self.assertEqual(C.strip(t, 822), 'a\n' + '\n'.join(C.wrap(['x'], ['y'], 'V1')) + '\nb\nu\nc\n')   # plan 822 lines kept
        self.assertEqual(C.strip(t, 824), t)
        self.assertEqual(C.strip(t, 786), 'a\nx\nb\nu\nc\n')
        self.assertEqual(C.view(t), 'a\ny\nb\nw\nc\n')
        self.assertEqual(C.strip('m /* plan 465 (m68k) */\n', 786), 'm /* plan 465 (m68k) */\n')   # other markers untouched
        with self.assertRaises(AssertionError):                 # a block opened by plan 822 and closed by plan 824
            C.view('\n'.join([C.if_line(822), 'x', C.else_line(824), 'y', C.endif_line(824)]))

    def test_probe_suffix(self):                                 # plan 830: the probe plan named in the suffix
        self.assertEqual(C.suffix('V1'), '\t/* plan 822 (183.34): plan 821 V1 */')
        self.assertEqual(C.suffix('w03', 830), '\t/* plan 830 (183.34): plan 829 w03 */')
        t = 'a\n' + '\n'.join(C.wrap(['x'], ['y'], 'w03', 830)) + '\nb\n'
        self.assertEqual(C.view(t), 'a\ny\nb\n')
        self.assertEqual(C.strip(t, 824), 'a\nx\nb\n')
        self.assertEqual(C.strip(t, 830), t)
        bad = t.replace('plan 829 w03', 'plan 821 w03')                # a suffix naming another probe plan
        with self.assertRaises(ValueError):
            C.view(bad)

    def test_begin_end_blocks(self):                             # plan 837 (D196)
        B, E = '/* %s begin: notice */' % C.mark(837), '/* %s end */' % C.mark(837)
        t = '\n'.join(['a', B, '/*', ' * text', ' */', E, 'b'] + C.wrap(['x'], ['y'], 'y01', 837) + ['c'])
        self.assertEqual(C.strip(t), 'a\nb\nx\nc')
        self.assertEqual(C.strip(t, 836), 'a\nb\nx\nc')
        self.assertEqual(C.strip(t, 837), t)
        self.assertEqual(C.view(t), 'a\n/*\n * text\n */\nb\ny\nc')
        self.assertEqual(C.view_lines(t), [1, 3, 4, 5, 7, 11, 13])
        for bad in (['a', B, 'x'],                                         # unclosed
                    ['a', E],                                              # end without begin
                    [B, 'x' + C.suffix('y01', 837), E],                    # a marker inside
                    [C.if_line(837), B, 'x', E, C.else_line(837), 'y' + C.suffix('y01', 837), C.endif_line(837)]):   # inside a wrapper
            with self.assertRaises(AssertionError):
                C.view('\n'.join(bad))


class Derived(unittest.TestCase):
    def test_check_derived_common_markers(self):
        import stage_m68k as S
        rel = 'src/kern/callout.c'                      # a 07 main file with no m68k marker
        main = open(os.path.join('07_kernel', rel)).read()
        lines = main.split('\n')
        i = lines.index('\treturn (clock_value(SYSTEM_CLOCK) + interval);')
        lines[i:i + 1] = C.wrap([lines[i]], ['\treturn (interval + clock_value(SYSTEM_CLOCK));'], 'V4')
        with tempfile.NamedTemporaryFile('w', suffix='.c', delete=False) as f:
            f.write('\n'.join(lines))
        try:
            S.check_derived(rel, f.name, C.COMMON_MARKERS)
            with self.assertRaises(AssertionError):     # the m68k table does not register this file for plan 822
                S.check_derived(rel, f.name)
        finally:
            os.remove(f.name)


    def test_check_derived_tty(self):                          # plan 824: tty.c needs no plan 822 marker
        import stage_m68k as S
        rel = 'src/bsd/kern/tty.c'
        lines = open(os.path.join('07_kernel', rel)).read().split('\n')
        i = lines.index('\tif (cons_tp == tp) {')
        lines[i:i + 1] = C.wrap([lines[i]], ['\tif (tp == cons_tp) {'], 'V2', 824)
        j = lines.index('\t\t} else if (pp->p_pgrp != tp->t_pgrp)')
        lines[j:j + 1] = C.wrap([lines[j]], ['\t\t} else if (tp->t_pgrp != pp->p_pgrp)'], 'V2', 824)
        with tempfile.NamedTemporaryFile('w', suffix='.c', delete=False) as f:
            f.write('\n'.join(lines))
        try:
            S.check_derived(rel, f.name, C.COMMON_MARKERS)
        finally:
            os.remove(f.name)

    def test_check_derived_if_venip(self):                     # plan 830: the 07 files themselves
        import stage_m68k as S
        rel = 'src/bsd/net/if_venip.c'
        S.check_derived(rel, os.path.join('07_kernel/v183.34/common', rel), C.COMMON_MARKERS)
        S.check_derived(rel, os.path.join('07_kernel/v183.34/m68k', rel))          # D070 line + plan 830 block, m68k table
        with self.assertRaises(AssertionError):                                      # the common copy has no D070 line
            S.check_derived(rel, os.path.join('07_kernel/v183.34/m68k', rel), C.COMMON_MARKERS)

    def test_vm_files(self):                                   # plan 832: the 07 files themselves
        import stage_m68k as S
        for rel in C.files_of(832):
            p = os.path.join('07_kernel/v183.34/common', rel)
            S.check_derived(rel, p, C.COMMON_MARKERS)
            t = open(p, encoding='latin1').read()
            ls, vl = t.split('\n'), C.view_lines(t)
            kept = [ls[i - 1] for i in vl]
            kept = [l[:l.index('\t/* ' + C.mark(832))] if C.mark(832) in l else l for l in kept]
            self.assertEqual('\n'.join(kept), C.view(t))                         # view_lines agrees with view
        rel = 'src/vm/vm_pager.c'
        S.check_derived(rel, os.path.join('07_kernel/v183.34/m68k', rel))         # D081 block + plan 832 block, m68k table
        t = open(os.path.join('07_kernel/v183.34/m68k', rel), encoding='latin1').read()
        self.assertEqual(C.view(t).count('plan 465 (m68k)'), 0)                   # D081 lines are on the 07 side only
        self.assertEqual(C.strip(t, 830).count('plan 465 (m68k)'), 3)              # and come back for earlier plans

    def test_check_derived_tcp_output(self):                   # plan 837: the 07 file itself
        import stage_m68k as S
        rel = 'src/bsd/netinet/tcp_output.c'
        S.check_derived(rel, os.path.join('07_kernel/v183.34/common', rel), C.COMMON_MARKERS)
        t = open(os.path.join('07_kernel/v183.34/common', rel), encoding='latin1').read()
        self.assertEqual(C.strip(t), open(os.path.join('07_kernel', rel), encoding='latin1').read())

    def test_specvn(self):                                     # plan 848 (D201): the 07 file itself
        import stage_m68k as S
        rel = 'src/bsd/specfs/spec_vnodeops.c'
        own = os.path.join('07_kernel/v183.34/common', rel)
        S.check_derived(rel, own, C.COMMON_MARKERS)
        t = open(own, encoding='latin1').read()
        main = open(os.path.join('07_kernel', rel), encoding='latin1').read()
        self.assertEqual(C.strip(t), main)
        self.assertEqual(C.strip(t, 837), main)                  # plans after 837 removed
        self.assertEqual(C.strip(t, 848), t)                     # nothing after 848
        s01 = open(os.path.join('08_build/runs/tools/m5p847-sparc/s01/src', rel), encoding='latin1').read().split('\n')
        self.assertEqual(C.view(t), '\n'.join(s01[:246] + s01[247:]))
        vl = C.view_lines(t)                                     # view line k (1-based) -> staged line
        self.assertEqual(len(vl), len(C.view(t).split('\n')))   # 819 entries: 818 newlines + the empty piece after the last
        L = t.split('\n')
        V = C.view(t).split('\n')
        for k, n in enumerate(vl, 1):                            # each view line is the staged line without its suffix
            self.assertTrue(L[n - 1].startswith(V[k - 1]), (k, n))
        self.assertEqual((len(vl), vl[239], vl[240], vl[245], vl[246], vl[-1]), (819, 240, 250, 255, 257, 829))   # around the wrapper and the end


if __name__ == '__main__':
    unittest.main()
