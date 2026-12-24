#!/usr/bin/env python3
"""synthetic tests of the pure parts of stage_sparc.py (plan 811)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stage_sparc as S


class T(unittest.TestCase):
    def test_tokens_guard_and_comments(self):
        a = '/* x */\n#ifndef\t_A_H_\n#define\t_A_H_ 1\n\ntypedef int\tspl_t;\t/* (Darwin) */\n\n#endif\t/* _A_H_ */\n'
        b = '#ifndef _B_H_\n#define _B_H_\ntypedef int spl_t;\n#endif\n'
        self.assertEqual(S.tokens(a), S.tokens(b))
        self.assertEqual(S.tokens(a), ['typedef', 'int', 'spl_t', ';'])
        self.assertNotEqual(S.tokens(b), S.tokens(b.replace('int', 'long')))

    def test_tokens_keep_nonguard(self):
        a = '#ifdef\tKERNEL_PRIVATE\n#ifndef\t_R_\n#define\t_R_\n#import <architecture/sparc/reg.h>\n#endif\n#endif\n'
        self.assertIn('KERNEL_PRIVATE', S.tokens(a))
        self.assertIn('<architecture/sparc/reg.h>', S.tokens(a))
        x = '#ifndef DDM_DEBUG\n#define DDM_DEBUG XPR_DEBUG\n#endif\n'
        self.assertEqual(S.tokens(x)[:2], ['#', 'ifndef'])          # not an include guard

    def test_line_comment(self):
        self.assertEqual(S.tokens('#define X 1 // c\n'), S.tokens('#define X 1\n'))

    def test_darwin_block(self):
        t = 'a\n/* (Darwin) begin: f:1-2 */\nx\ny\n/* (Darwin) end */\nb'
        self.assertEqual(S.darwin_block(t), ['x', 'y'])
        with self.assertRaises(AssertionError):
            S.darwin_block('a\nb')

    def test_include_and_rename(self):
        self.assertEqual(S.sparc_include('#ifndef G\n#include "machdep/sparc/pmap.h"\n#endif\n'), 'pmap')
        self.assertEqual(S.rename_line('RUN /bin/cc -c x -o stage/W810__a.o'), 'RUN /bin/cc -c x -o stage/S811__a.o')
        self.assertEqual(S.rename_line('RUN /bin/cc -M x'), 'RUN /bin/cc -M x')

    def test_overlay_kind(self):                                   # plan 828 (D190)
        nb = 'src/bsd/net/netbuf.c'
        for plan in (811, 815, 822, 824):
            self.assertEqual(S.overlay_kind(nb, False, plan), 'skip')
        self.assertEqual(S.overlay_kind(nb, False, 828), 'sparc_c')
        with self.assertRaises(AssertionError):                    # an unregistered SPARC overlay .c
            S.overlay_kind('src/bsd/net/if_x.c', False, 828)
        with self.assertRaises(AssertionError):                    # registered for SPARC, not for common
            S.overlay_kind(nb, True, 828)
        self.assertEqual(S.overlay_kind('src/kern/thread_call_private.h', False, 811), 'skip')
        self.assertEqual(S.overlay_kind('src/kern/thread_call_private.h', False, 815), 'header')
        self.assertEqual(S.overlay_kind('src/bsd/kern/tty.c', True, 822), 'skip')
        self.assertEqual(S.overlay_kind('src/bsd/kern/tty.c', True, 824), 'common')
        self.assertEqual(S.overlay_kind('src/bsd/kern/tty.c', True, 828), 'common')
        for plan in (811, 815, 822, 824, 828):                          # plan 830 (D191)
            self.assertEqual(S.overlay_kind('src/bsd/net/if_venip.c', True, plan), 'skip')
        self.assertEqual(S.overlay_kind('src/bsd/net/if_venip.c', True, 830), 'common')
        self.assertEqual(S.overlay_kind('src/bsd/net/netbuf.c', False, 830), 'sparc_c')
        for plan in (822, 824, 828, 830):                               # plan 832 (D193): common headers
            self.assertEqual(S.overlay_kind('src/vm/vm_pager.h', True, plan), 'skip')
        self.assertEqual(S.overlay_kind('src/vm/vm_pager.h', True, 832), 'common')
        self.assertEqual(S.overlay_kind('src/vm/vnode_pager.c', True, 832), 'common')
        for plan in (828, 830, 832, 834):                               # plan 837 (D195)
            self.assertEqual(S.overlay_kind('src/bsd/netinet/tcp_output.c', True, plan), 'skip')
        self.assertEqual(S.overlay_kind('src/bsd/netinet/tcp_output.c', True, 837), 'common')
        for plan in (828, 830, 832):                                    # plan 834 (D194)
            self.assertEqual(S.overlay_kind('src/vm/vm_mem_region.c', False, plan), 'skip')
        self.assertEqual(S.overlay_kind('src/vm/vm_mem_region.c', False, 834), 'sparc_c')
        with self.assertRaises(AssertionError):                         # an unregistered common header
            S.overlay_kind('src/vm/vm_map.h', True, 832)

    def test_netbuf_marker(self):
        self.assertEqual(S.NB_NEW.split('\t/*')[0], '\tm_freem(m);')
        self.assertTrue(S.NB_NEW.startswith('\tm_freem(m);\t/* plan 828 (SPARC)') and S.NB_NEW.endswith('*/'))

    def test_uname_restore(self):                                # plan 839 (D197)
        main = b'\n'.join([b'l%d' % i for i in range(1, 78)])
        m = main.split(b'\n')
        ovl = b'\n'.join(m[:50] + [S.UN_LINE] + m[76:])
        self.assertEqual(S.uname_restore(ovl, main), main)
        self.assertIsNone(S.uname_restore(b'\n'.join(m[:50] + m[76:]), main))                       # marked line missing
        self.assertIsNone(S.uname_restore(b'\n'.join(m[:50] + [S.UN_LINE, S.UN_LINE] + m[76:]), main))   # duplicated
        self.assertIsNone(S.uname_restore(b'\n'.join(m[:49] + [b'x', S.UN_LINE] + m[76:]), main))    # a neighbour changed
        for plan in (828, 834, 837):
            self.assertEqual(S.overlay_kind('src/bsd/kern/kern_uname.c', False, plan), 'skip')
        self.assertEqual(S.overlay_kind('src/bsd/kern/kern_uname.c', False, 839), 'sparc_c')

    def test_dsort_restore(self):                                # plan 841 (D198)
        main = b'\n'.join([b'l%d' % i for i in range(1, 737)])
        m = main.split(b'\n')
        ovl = m[:54] + [S.DS_OPEN] + m[54:134] + [S.DS_CLOSE] + m[134:]
        J = b'\n'.join
        self.assertEqual(S.dsort_restore(J(ovl), main), main)
        self.assertIsNone(S.dsort_restore(J(m[:54] + m[54:134] + [S.DS_CLOSE] + m[134:]), main))             # open line missing
        self.assertIsNone(S.dsort_restore(J(ovl[:54] + [S.DS_OPEN] + ovl[54:]), main))                       # duplicated
        self.assertIsNone(S.dsort_restore(J(m[:55] + [S.DS_OPEN] + m[55:134] + [S.DS_CLOSE] + m[134:]), main))   # misplaced
        bad = list(ovl); bad[54] = bad[54].replace(b'#ifndef', b'#ifdef')                                   # directive changed
        self.assertIsNone(S.dsort_restore(J(bad), main))
        bad = list(ovl); bad[135] = b'#else\t/* plan 841 (SPARC) */'
        self.assertIsNone(S.dsort_restore(J(bad), main))
        bad = list(ovl); bad[53] = b'x'                                                                        # a neighbour changed
        self.assertIsNone(S.dsort_restore(J(bad), main))
        bad = list(ovl); bad[200] = bad[200] + b' /* plan 841 (SPARC) */'                                     # a third marker
        self.assertIsNone(S.dsort_restore(J(bad), main))
        for plan in (828, 834, 837, 839):
            self.assertEqual(S.overlay_kind('src/bsd/ufs/ufs_dsort.c', False, plan), 'skip')
        self.assertEqual(S.overlay_kind('src/bsd/ufs/ufs_dsort.c', False, 841), 'sparc_c')

    def test_minimon_restore(self):                              # plan 846 (D200)
        main = b'\n'.join([b'l%d' % i for i in range(1, 246)])
        m = main.split(b'\n')
        ovl = [S.MM_LINES.get(k, m[k]) for k in range(len(m))]
        J = b'\n'.join
        self.assertEqual(S.minimon_restore(J(ovl), main), main)
        self.assertIsNone(S.minimon_restore(J(ovl[:216] + ovl[217:]), main))                                 # a line missing
        self.assertIsNone(S.minimon_restore(J(ovl[:158] + [ovl[158]] + ovl[158:-1]), main))                  # duplicated / shifted
        for k in S.MM_LINES:                                                                                  # each replaced line altered
            bad = list(ovl); bad[k] = bad[k] + b' '
            self.assertIsNone(S.minimon_restore(J(bad), main), k)
        bad = list(ovl); bad[157] = b'x'                                                                      # a neighbour changed
        self.assertIsNone(S.minimon_restore(J(bad), main))
        bad = list(ovl); bad[100] = bad[100] + b' /* plan 846 (SPARC) */'                                     # a third marker
        self.assertIsNone(S.minimon_restore(J(bad), main))
        bad = list(ovl); bad[159] = m[159]                                                                    # line 160 left as in main
        self.assertIsNone(S.minimon_restore(J(bad), main))
        for plan in (828, 834, 837, 839, 841):
            self.assertEqual(S.overlay_kind('src/kern/miniMon.c', False, plan), 'skip')
        self.assertEqual(S.overlay_kind('src/kern/miniMon.c', False, 846), 'sparc_c')
        for plan in (837, 839, 841, 846):                                # plan 848 (D201): the common spec_vnodeops.c
            self.assertEqual(S.overlay_kind('src/bsd/specfs/spec_vnodeops.c', True, plan), 'skip')
        self.assertEqual(S.overlay_kind('src/bsd/specfs/spec_vnodeops.c', True, 848), 'common')

    def test_xdrmem_restore(self):                               # plan 850 (D202)
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        main = open(os.path.join(here, '07_kernel', S.XM), 'rb').read()
        ovl = S.xdrmem_build(main.decode('latin1')).encode('latin1')
        self.assertEqual(S.xdrmem_restore(ovl, main), main)
        o = ovl.split(b'\n')
        J = b'\n'.join
        marked = [k for k, l in enumerate(o) if b'plan 850 (SPARC)' in l]
        self.assertEqual(len(marked), 10)
        self.assertIsNone(S.xdrmem_restore(J(o[:marked[0]] + o[marked[0] + 1:]), main))            # a line missing
        self.assertIsNone(S.xdrmem_restore(J(o[:marked[0]] + [o[marked[0]]] + o[marked[0]:]), main))   # duplicated
        for k in marked:                                                                            # each marked line altered
            bad = list(o); bad[k] = bad[k].replace(b'\t/*', b' /*')
            self.assertIsNone(S.xdrmem_restore(J(bad), main), k)
        bad = list(o); bad[3] = bad[3] + b' '                                                        # an unmarked line changed
        self.assertIsNone(S.xdrmem_restore(J(bad), main))
        bad = list(o); bad[marked[3]] = bad[marked[3]].replace(S.XM_M.encode(), b'')                   # the re-indented line unmarked
        self.assertIsNone(S.xdrmem_restore(J(bad), main))
        bad = list(o); bad[20] = bad[20] + S.XM_M.encode()                                           # an extra marker
        self.assertIsNone(S.xdrmem_restore(J(bad), main))
        with self.assertRaises(AssertionError):                                                     # a build anchor changed
            S.xdrmem_build(main.decode('latin1').replace(S.XM_INL, S.XM_INL + ' '))
        self.assertIsNone(S.xdrmem_restore(ovl, main.replace(S.XM_GETL.encode(), b'x')))            # restore with a changed main
        self.assertEqual(S.tail_off('a' + S.XM_M + '\nb', S.XM_M), 'a\nb')
        for plan in (828, 834, 839, 841, 846, 848):
            self.assertEqual(S.overlay_kind(S.XM, False, plan), 'skip')
        self.assertEqual(S.overlay_kind(S.XM, False, 850), 'sparc_c')

    def test_nfsvn_restore(self):                                # plan 853 (D203)
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        main = open(os.path.join(here, '07_kernel', S.NV), 'rb').read()
        ovl = S.nfsvn_build(main.decode('latin1')).encode('latin1')
        self.assertEqual(S.nfsvn_restore(ovl, main), main)
        o = ovl.split(b'\n')
        m = main.split(b'\n')
        J = b'\n'.join
        marked = [k for k, l in enumerate(o) if b'plan 853 (SPARC)' in l]
        self.assertEqual(len(marked), 20)
        self.assertEqual(len(o), len(m) - 58 + 22)
        self.assertEqual(o[:485] + o[486:2226], m[:485] + m[486:2226])                            # nothing else before the note
        self.assertEqual(o[2226 + 22:], m[2284:])                                                    # nothing after line 2284
        self.assertIsNone(S.nfsvn_restore(J(o[:marked[5]] + o[marked[5] + 1:]), main))             # a line missing
        self.assertIsNone(S.nfsvn_restore(J(o[:marked[5]] + [o[marked[5]]] + o[marked[5]:]), main))   # duplicated
        for k in marked:                                                                            # each marked line altered
            bad = list(o); bad[k] = bad[k].replace(b'\t/*', b' /*')
            self.assertIsNone(S.nfsvn_restore(J(bad), main), k)
        for k in marked[2:]:                                                                        # a suffix dropped
            bad = list(o); bad[k] = bad[k].replace(S.NV_M.encode(), b'')
            self.assertIsNone(S.nfsvn_restore(J(bad), main), k)
        bad = list(o); bad[marked[3]], bad[marked[4]] = bad[marked[4]], bad[marked[3]]              # marked lines moved
        self.assertIsNone(S.nfsvn_restore(J(bad), main))
        bad = list(o); bad[3] = bad[3] + b' '                                                        # an unmarked line changed
        self.assertIsNone(S.nfsvn_restore(J(bad), main))
        blank = [k for k in range(2227, 2248) if not o[k].strip()]
        self.assertEqual(len(blank), 3)
        bad = list(o); bad[blank[0]] = bad[blank[0]] + S.NV_M.encode()                              # a blank line marked
        self.assertIsNone(S.nfsvn_restore(J(bad), main))
        bad = list(o); bad[20] = bad[20] + S.NV_M.encode()                                           # an extra marker
        self.assertIsNone(S.nfsvn_restore(J(bad), main))
        with self.assertRaises(AssertionError):                                                     # a build anchor changed
            S.nfsvn_build(main.decode('latin1').replace(S.NV_INCORE, S.NV_INCORE + ' '))
        with self.assertRaises(AssertionError):
            S.nfsvn_build(main.decode('latin1').replace(S.NV_RW_OLD, S.NV_RW_OLD + ' '))
        self.assertIsNone(S.nfsvn_restore(ovl, main.replace(S.NV_LASTR.encode(), b'x')))          # restore with a changed main
        self.assertIsNone(S.nfsvn_restore(ovl, main + b'\n'))
        for plan in (828, 834, 839, 841, 846, 848, 850):
            self.assertEqual(S.overlay_kind(S.NV, False, plan), 'skip')
        self.assertEqual(S.overlay_kind(S.NV, False, 853), 'sparc_c')

    def test_vfsbio_restore(self):                               # plan 855 (D204)
        main = b'\n'.join([b'l%d' % i for i in range(1, 400)])
        m = main.split(b'\n')
        ovl = m[:159] + [S.VB_OPEN] + m[159:320] + [S.VB_CLOSE] + m[320:]
        J = b'\n'.join
        self.assertEqual(S.vfsbio_restore(J(ovl), main), main)
        self.assertIsNone(S.vfsbio_restore(J(ovl[:200] + ovl[201:]), main))                                 # a line missing
        self.assertIsNone(S.vfsbio_restore(J(ovl[:200] + [ovl[200]] + ovl[200:]), main))                     # duplicated
        for k in (159, 321):                                                                                  # each marker line altered
            bad = list(ovl); bad[k] = bad[k] + b' '
            self.assertIsNone(S.vfsbio_restore(J(bad), main), k)
        bad = ovl[:158] + [S.VB_OPEN] + m[158:320] + [S.VB_CLOSE] + m[320:]                                   # the guard moved one line
        self.assertIsNone(S.vfsbio_restore(J(bad), main))
        bad = list(ovl); bad[250] = b'x'                                                                      # an unmarked line changed
        self.assertIsNone(S.vfsbio_restore(J(bad), main))
        bad = list(ovl); bad[10] = bad[10] + b' /* plan 855 (SPARC) */'                                       # a third marker
        self.assertIsNone(S.vfsbio_restore(J(bad), main))
        bad = list(ovl); bad[159], bad[321] = S.VB_OPEN854, S.VB_CLOSE854                                     # the probe markers
        self.assertIsNone(S.vfsbio_restore(J(bad), main))
        self.assertIsNone(S.vfsbio_restore(J(ovl), main.replace(b'l5\n', b'x\n')))                          # restore with a changed main
        for plan in (828, 834, 839, 841, 846, 848, 850, 853):
            self.assertEqual(S.overlay_kind(S.VB, False, plan), 'skip')
        self.assertEqual(S.overlay_kind(S.VB, False, 855), 'sparc_c')

    def test_ufsvn_restore(self):                                # plan 857 (D205)
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        main = open(os.path.join(here, '07_kernel', S.UV), 'rb').read()
        ovl = S.ufsvn_build(main.decode('latin1')).encode('latin1')
        self.assertEqual(S.ufsvn_restore(ovl, main), main)
        o = ovl.split(b'\n')
        J = b'\n'.join
        marked = [k for k, l in enumerate(o) if b'plan 857 (SPARC)' in l]
        self.assertEqual(len(marked), 26)
        self.assertEqual(len(o), len(main.split(b'\n')) + 4 - 51 + 26)
        self.assertIsNone(S.ufsvn_restore(J(o[:marked[8]] + o[marked[8] + 1:]), main))            # a line missing
        self.assertIsNone(S.ufsvn_restore(J(o[:marked[8]] + [o[marked[8]]] + o[marked[8]:]), main))   # duplicated
        for k in marked:                                                                            # each marked line altered
            bad = list(o); bad[k] = bad[k].replace(b'\t/*', b' /*', 1) if b'\t/*' in bad[k] else bad[k] + b' '
            self.assertIsNone(S.ufsvn_restore(J(bad), main), k)
        for k in marked[5:]:                                                                        # a body suffix dropped
            bad = list(o); bad[k] = bad[k].replace(S.UV_M.encode(), b'')
            self.assertIsNone(S.ufsvn_restore(J(bad), main), k)
        bad = list(o); bad[marked[6]], bad[marked[7]] = bad[marked[7]], bad[marked[6]]              # marked lines moved
        self.assertIsNone(S.ufsvn_restore(J(bad), main))
        bad = list(o); bad[3] = bad[3] + b' '                                                        # an unmarked line changed
        self.assertIsNone(S.ufsvn_restore(J(bad), main))
        blank = [k for k in range(marked[4], marked[-1]) if not o[k].strip()]
        self.assertEqual(len(blank), 4)
        bad = list(o); bad[blank[0]] = bad[blank[0]] + S.UV_M.encode()                              # a blank line marked
        self.assertIsNone(S.ufsvn_restore(J(bad), main))
        bad = list(o); bad[20] = bad[20] + S.UV_M.encode()                                           # an extra marker
        self.assertIsNone(S.ufsvn_restore(J(bad), main))
        with self.assertRaises(AssertionError):                                                     # build anchors changed
            S.ufsvn_build(main.decode('latin1').replace(S.UV_SW_OUT, S.UV_SW_OUT + ' '))
        with self.assertRaises(AssertionError):
            S.ufsvn_build(main.decode('latin1').replace(S.UV_HEAD, S.UV_HEAD + ' '))
        self.assertIsNone(S.ufsvn_restore(ovl, main.replace(S.UV_LASTR.encode(), b'x')))           # restore with a changed main
        probe = S.ufsvn_probe_form(ovl.decode('latin1'))                                           # normalisation order matters
        wrong = '\n'.join({S.UV_GUARD: S.UV_GUARD856, S.UV_ENDG: S.UV_ENDG856, S.UV_NOTE: S.UV_NOTE856}.get(l, l)
                          for l in S.tail_off(ovl.decode('latin1'), S.UV_M).split('\n'))
        self.assertNotEqual(probe, wrong)
        self.assertEqual(sum(l == S.UV_ENDG856 for l in probe.split('\n')), 2)
        for plan in (828, 834, 839, 841, 846, 848, 850, 853, 855):
            self.assertEqual(S.overlay_kind(S.UV, False, plan), 'skip')
        self.assertEqual(S.overlay_kind(S.UV, False, 857), 'sparc_c')

    def test_ufsdir_restore(self):                               # plan 859 (D206)
        main = b'\n'.join([b'l%d' % i for i in range(1, 300)])
        m = main.split(b'\n')
        ovl = m[:77] + S.UD_A + m[77:91] + S.UD_B + m[91:]
        J = b'\n'.join
        self.assertEqual(S.ufsdir_restore(J(ovl), main), main)
        self.assertEqual(S.ufsdir_probe_form(J(ovl)), J(m[:77] + S.UD_A858 + m[77:91] + S.UD_B858 + m[91:]))
        self.assertIsNone(S.ufsdir_restore(J(ovl[:200] + ovl[201:]), main))                                 # a line missing
        self.assertIsNone(S.ufsdir_restore(J(ovl[:200] + [ovl[200]] + ovl[200:]), main))                     # duplicated
        for k in [77] + list(range(92, 98)):                                                                  # each marked line altered
            bad = list(ovl); bad[k] = bad[k] + b' '
            self.assertIsNone(S.ufsdir_restore(J(bad), main), k)
        bad = m[:76] + S.UD_A + m[76:91] + S.UD_B + m[91:]                                                    # the guard moved one line
        self.assertIsNone(S.ufsdir_restore(J(bad), main))
        bad = list(ovl); bad[150] = b'x'                                                                      # an unmarked line changed
        self.assertIsNone(S.ufsdir_restore(J(bad), main))
        bad = list(ovl); bad[10] = bad[10] + b' /* plan 859 (SPARC) */'                                       # an extra marker
        self.assertIsNone(S.ufsdir_restore(J(bad), main))
        bad = m[:77] + S.UD_A858 + m[77:91] + S.UD_B858 + m[91:]                                              # the probe lines
        self.assertIsNone(S.ufsdir_restore(J(bad), main))
        naive = [l.replace(b'plan 859', b'plan 858') for l in ovl]                                            # number-only swap is not the probe form
        self.assertNotEqual(J(naive), S.ufsdir_probe_form(J(ovl)))
        self.assertIsNone(S.ufsdir_restore(J(ovl), main.replace(b'l5\n', b'x\n')))                         # restore with a changed main
        for plan in (828, 834, 839, 841, 846, 848, 850, 853, 855, 857):
            self.assertEqual(S.overlay_kind(S.UD, False, plan), 'skip')
        self.assertEqual(S.overlay_kind(S.UD, False, 859), 'sparc_c')

    def test_ufsinode_restore(self):                             # plan 861 (D207)
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        main = open(os.path.join(here, '07_kernel', S.UI), 'rb').read()
        ovl = S.ufsinode_build(main.decode('latin1')).encode('latin1')
        self.assertEqual(S.ufsinode_restore(ovl, main), main)
        o = ovl.split(b'\n')
        J = b'\n'.join
        self.assertEqual([k + 1 for k, l in enumerate(o) if b'plan 861 (SPARC)' in l], S.UI_POS)
        self.assertIsNone(S.ufsinode_restore(J(o[:500] + o[501:]), main))                                   # a line missing
        self.assertIsNone(S.ufsinode_restore(J(o[:500] + [o[500]] + o[500:]), main))                        # duplicated
        for k in S.UI_POS:                                                                                   # each marked line altered
            bad = list(o); bad[k - 1] = bad[k - 1] + b' '
            self.assertIsNone(S.ufsinode_restore(J(bad), main), k)
        bad = list(o); bad[469], bad[470] = bad[470], bad[469]                                               # a marked line moved
        self.assertIsNone(S.ufsinode_restore(J(bad), main))
        bad = list(o); bad[100] = bad[100] + b' '                                                            # an unmarked line changed
        self.assertIsNone(S.ufsinode_restore(J(bad), main))
        bad = list(o); bad[10] = bad[10] + b'\t/* plan 861 (SPARC) */'                                       # an extra marker
        self.assertIsNone(S.ufsinode_restore(J(bad), main))
        probe = S.ufsinode_probe_form(ovl.decode('latin1')).encode('latin1')
        self.assertIsNone(S.ufsinode_restore(probe, main))                                                   # the probe lines
        self.assertEqual(probe.count(b'plan 860 (SPARC)'), 13)
        self.assertEqual(probe.count(b'plan 861'), 0)
        with self.assertRaises(AssertionError):
            S.ufsinode_probe_form(J(bad).decode('latin1').replace('plan 861 (SPARC): NeXTMach ufs_inode.c uid', 'plan 861 (SPARC): x uid'))
        with self.assertRaises(AssertionError):                                                             # build anchors changed
            S.ufsinode_build(main.decode('latin1').replace(S.UI_ANCH[654], S.UI_ANCH[654] + ' '))
        self.assertIsNone(S.ufsinode_restore(ovl, main.replace(S.UI_ANCH[471].encode(), b'x')))            # restore with a changed main
        for plan in (828, 834, 839, 841, 846, 848, 850, 853, 855, 857, 859):
            self.assertEqual(S.overlay_kind(S.UI, False, plan), 'skip')
        self.assertEqual(S.overlay_kind(S.UI, False, 861), 'sparc_c')

    def test_ufsalloc_restore(self):                             # plan 863 (D208)
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        main = open(os.path.join(here, '07_kernel', S.UA), 'rb').read()
        m68k = open(os.path.join(here, S.UA_M68K), 'rb').read()
        ovl = S.ufsalloc_build(main.decode('latin1'), m68k.decode('latin1'), 863).encode('latin1')
        self.assertEqual(S.ufsalloc_restore(ovl, main, m68k), main)
        o = ovl.split(b'\n')
        J = b'\n'.join
        marked = [k for k, l in enumerate(o) if b'plan 863 (SPARC)' in l]
        self.assertEqual((len(marked), len(o) - 1), (64, 1478))
        self.assertIsNone(S.ufsalloc_restore(J(o[:300] + o[301:]), main, m68k))                             # a line missing
        self.assertIsNone(S.ufsalloc_restore(J(o[:300] + [o[300]] + o[300:]), main, m68k))                  # duplicated
        for k in marked[::7]:                                                                                # marked lines altered
            bad = list(o); bad[k] = bad[k] + b' '
            self.assertIsNone(S.ufsalloc_restore(J(bad), main, m68k), k)
        bad = list(o); bad[marked[5]], bad[marked[5] - 1] = bad[marked[5] - 1], bad[marked[5]]               # a marked line moved
        self.assertIsNone(S.ufsalloc_restore(J(bad), main, m68k))
        bad = list(o); bad[20] = bad[20] + b' '                                                              # an unmarked line changed
        self.assertIsNone(S.ufsalloc_restore(J(bad), main, m68k))
        bad = list(o); bad[20] = bad[20] + b'\t/* plan 863 (SPARC) */'                                       # an extra marker
        self.assertIsNone(S.ufsalloc_restore(J(bad), main, m68k))
        self.assertIsNone(S.ufsalloc_restore(ovl.replace(b'plan 863 (SPARC)', b'plan 862 (SPARC)'), main, m68k))   # the probe form
        self.assertIsNone(S.ufsalloc_restore(ovl, main.replace(b'\n', b'\n ', 1), m68k))                    # 07 changed
        m2 = m68k.replace(b'fs_maxbpg == 0 || bap[indx - 1] == 0) {\t/* plan 452', b'fs_maxbpg == 1 || bap[indx - 1] == 0) {\t/* plan 452', 1)
        self.assertNotEqual(m2, m68k)
        self.assertIsNone(S.ufsalloc_restore(ovl, main, m2))                                                 # m68k text inside a marked line changed
        self.assertNotEqual(S.ufsalloc_build(main.decode('latin1'), m2.decode('latin1'), 862).encode('latin1'),
                            open(os.path.join(here, S.UA_PROBE, S.UA), 'rb').read())                          # ... and the frozen probe catches it
        for plan in (828, 834, 839, 841, 846, 848, 850, 853, 855, 857, 859, 861):
            self.assertEqual(S.overlay_kind(S.UA, False, plan), 'skip')
        self.assertEqual(S.overlay_kind(S.UA, False, 863), 'sparc_c')

    def test_ufsvfsops_restore(self):                            # plan 865 (D209)
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        main = open(os.path.join(here, '07_kernel', S.UF), 'rb').read()
        ovl = S.ufsvfsops_build(main.decode('latin1'), 865).encode('latin1')
        self.assertEqual(S.ufsvfsops_restore(ovl, main), main)
        o = ovl.split(b'\n')
        J = b'\n'.join
        self.assertEqual([k + 1 for k, l in enumerate(o) if b'plan 865 (SPARC)' in l], S.UF_POS)
        self.assertEqual(len(o) - 1, 805)
        self.assertIsNone(S.ufsvfsops_restore(J(o[:300] + o[301:]), main))                                  # a line missing
        self.assertIsNone(S.ufsvfsops_restore(J(o[:300] + [o[300]] + o[300:]), main))                       # duplicated
        for k in S.UF_POS:                                                                                   # each marked line altered
            bad = list(o); bad[k - 1] = bad[k - 1] + b' '
            self.assertIsNone(S.ufsvfsops_restore(J(bad), main), k)
        bad = list(o); bad[256], bad[257] = bad[257], bad[256]                                               # a guard moved
        self.assertIsNone(S.ufsvfsops_restore(J(bad), main))
        bad = list(o); bad[100] = bad[100] + b' '                                                            # an unmarked line changed
        self.assertIsNone(S.ufsvfsops_restore(J(bad), main))
        bad = list(o); bad[10] = bad[10] + b'\t/* plan 865 (SPARC) */'                                       # an extra marker
        self.assertIsNone(S.ufsvfsops_restore(J(bad), main))
        probe = open(os.path.join(here, S.UF_PROBE, S.UF), 'rb').read()
        self.assertEqual(ovl.replace(b'plan 865 (SPARC)', b'plan 864 (SPARC)'), probe)
        self.assertIsNone(S.ufsvfsops_restore(probe, main))                                                 # the probe form
        other = ovl.replace(b'not in the SPARC original */', b'not in the SPARC original (plan 864) */')     # guard text changed
        self.assertIsNone(S.ufsvfsops_restore(other, main))
        self.assertNotEqual(other.replace(b'plan 865 (SPARC)', b'plan 864 (SPARC)'), probe)
        with self.assertRaises(AssertionError):                                                             # build anchors changed
            S.ufsvfsops_build(main.decode('latin1').replace(S.UF_ANCH[691], S.UF_ANCH[691] + ' '), 865)
        self.assertIsNone(S.ufsvfsops_restore(ovl, main.replace(b'\n', b'\n ', 1)))                         # 07 changed
        for plan in (828, 834, 839, 841, 846, 848, 850, 853, 855, 857, 859, 861, 863):
            self.assertEqual(S.overlay_kind(S.UF, False, plan), 'skip')
        self.assertEqual(S.overlay_kind(S.UF, False, 865), 'sparc_c')

    def test_tcpin_restore(self):                                # plan 867 (D210)
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        main = open(os.path.join(here, '07_kernel', S.TI), 'rb').read()
        ovl = S.tcpin_build(main.decode('latin1'), 867).encode('latin1')
        self.assertEqual(S.tcpin_restore(ovl, main), main)
        o = ovl.split(b'\n')
        J = b'\n'.join
        self.assertEqual([k + 1 for k, l in enumerate(o) if b'plan 867 (SPARC)' in l], S.TI_POS)
        self.assertEqual(len(o) - 1, 1516)
        self.assertEqual(o[302:306], [x.encode() for x in S.TI_ARM])
        self.assertIsNone(S.tcpin_restore(J(o[:300] + o[301:]), main))                                      # a line missing
        self.assertIsNone(S.tcpin_restore(J(o[:300] + [o[300]] + o[300:]), main))                           # duplicated
        for k in S.TI_POS:                                                                                   # each marked line altered
            bad = list(o); bad[k - 1] = bad[k - 1] + b' '
            self.assertIsNone(S.tcpin_restore(J(bad), main), k)
        for k in range(302, 306):                                                                            # the SPARC arm altered
            bad = list(o); bad[k] = bad[k].replace(b'ntoh', b'hton')
            self.assertIsNone(S.tcpin_restore(J(bad), main), k)
        bad = list(o); bad[305], bad[306] = bad[306], bad[305]                                               # #else moved
        self.assertIsNone(S.tcpin_restore(J(bad), main))
        bad = list(o); bad[100] = bad[100] + b' '                                                            # an unmarked line changed
        self.assertIsNone(S.tcpin_restore(J(bad), main))
        bad = list(o); bad[10] = bad[10] + b'\t/* plan 867 (SPARC) */'                                       # an extra marker
        self.assertIsNone(S.tcpin_restore(J(bad), main))
        probe = open(os.path.join(here, S.TI_PROBE, S.TI), 'rb').read()
        self.assertEqual(ovl.replace(b'plan 867 (SPARC)', b'plan 866 (SPARC)'), probe)
        self.assertIsNone(S.tcpin_restore(probe, main))                                                     # the probe form
        other = ovl.replace(b'as assignments (as NeXTMach', b'as assignments (plan 866; as NeXTMach')       # marker text changed
        self.assertIsNone(S.tcpin_restore(other, main))
        self.assertNotEqual(other.replace(b'plan 867 (SPARC)', b'plan 866 (SPARC)'), probe)
        with self.assertRaises(AssertionError):                                                             # build anchors changed
            S.tcpin_build(main.decode('latin1').replace('\tNTOHS(ti->ti_urp);', '\tNTOHS(ti->ti_urp); '), 867)
        self.assertIsNone(S.tcpin_restore(ovl, main.replace(b'\n', b'\n ', 1)))                            # 07 changed
        for plan in (828, 834, 839, 841, 846, 848, 850, 853, 855, 857, 859, 861, 863, 865):
            self.assertEqual(S.overlay_kind(S.TI, False, plan), 'skip')
        self.assertEqual(S.overlay_kind(S.TI, False, 867), 'sparc_c')

    def test_precheck_867(self):                                 # plan 867: the precheck boundaries (plan 867.4)
        import json, hashlib, tempfile, shutil
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        try:
            main = open(os.path.join('07_kernel', S.TI), 'rb').read()
            ovl = S.tcpin_build(main.decode('latin1'), 867).encode('latin1')
            base = {e[0]: (e[0], e[1], e[2]) for e in json.load(open(S.STAGE_865 + '.manifest.json'))['files']}
            def put(data):
                os.makedirs(os.path.dirname(os.path.join(d, S.TI)), exist_ok=True)
                with open(os.path.join(d, S.TI), 'wb') as f:
                    f.write(data)
                return hashlib.sha256(data).hexdigest()
            def ent(data, origin=os.path.join('07_kernel/v183.34/sparc', S.TI)):
                e = dict(base)
                e[S.TI] = (S.TI, origin, put(data))
                return e
            self.assertEqual(len(S.precheck_867(d, ent(ovl))), 3)                                            # the good stage
            bads = []
            bads.append(ent(ovl, origin=os.path.join('07_kernel', S.TI)))                                    # origin not the SPARC overlay
            e = ent(ovl); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); bads.append(e)                  # path set differs
            e = ent(ovl); k = sorted(x for x in e if x != S.TI)[0]; e[k] = (e[k][0], e[k][1], '0' * 64); bads.append(e)   # another file differs
            bads.append(ent(ovl.replace(b'\tNTOHL(ti->ti_ack);', b'\tNTOHL(ti->ti_ack); ')))                 # stage file != build
            bads.append(ent(ovl.replace(b'as assignments (as NeXTMach', b'as assignments (plan 866; as NeXTMach')))   # != frozen probe
            bads.append(ent(ovl.replace(b'plan 867 (SPARC)', b'plan 866 (SPARC)')))                          # the probe form
            for b_ in bads:
                with self.assertRaises(AssertionError):
                    S.precheck_867(d, b_)
        finally:
            shutil.rmtree(d)
            os.chdir(cwd)

    def test_initmain_restore(self):                             # plan 870 (D212)
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        main = open(os.path.join(here, '07_kernel', S.IM), 'rb').read()
        ovl = S.initmain_build(main.decode('latin1'), 870, 870).encode('latin1')
        self.assertEqual(S.initmain_restore(ovl, main), main)
        o = ovl.split(b'\n')
        J = b'\n'.join
        pos = sorted(S.IM_POS68 + S.IM_POS69)
        self.assertEqual([k + 1 for k, l in enumerate(o) if b'plan 870 (SPARC)' in l], pos)
        self.assertEqual(len(o) - 1, 563)
        self.assertEqual(o[300], S.IM_LOOP.encode())
        self.assertEqual(o[227:232], [b'static int', b'classHandler()', b'{', b'\treturn (0);', b'}'])
        self.assertEqual(o[419], b'\tkmDisableAnimation();')
        self.assertIsNone(S.initmain_restore(J(o[:100] + o[101:]), main))                                  # a line missing
        self.assertIsNone(S.initmain_restore(J(o[:100] + [o[100]] + o[100:]), main))                       # duplicated
        for k in pos:                                                                                        # each marked line altered
            bad = list(o); bad[k - 1] = bad[k - 1] + b' '
            self.assertIsNone(S.initmain_restore(J(bad), main), k)
        for k in (227, 228, 229, 230, 231, 300, 419):                                                      # each SPARC arm line altered
            bad = list(o); bad[k] = bad[k] + b' '
            self.assertIsNone(S.initmain_restore(J(bad), main), k)
        bad = list(o); bad[300], bad[301] = bad[301], bad[300]                                               # #else moved
        self.assertIsNone(S.initmain_restore(J(bad), main))
        bad = list(o); bad[50] = bad[50] + b' '                                                              # an unmarked line changed
        self.assertIsNone(S.initmain_restore(J(bad), main))
        bad = list(o); bad[10] = bad[10] + b'\t/* plan 870 (SPARC) */'                                       # an extra marker
        self.assertIsNone(S.initmain_restore(J(bad), main))
        self.assertIsNone(S.initmain_number_back(J(bad)))
        probe = open(os.path.join(here, S.IM_PROBE, S.IM), 'rb').read()
        self.assertEqual(S.initmain_number_back(ovl), probe)
        self.assertEqual(S.initmain_build(main.decode('latin1'), 868, 869).encode('latin1'), probe)
        self.assertIsNone(S.initmain_restore(probe, main))                                                  # the probe form
        swapped = S.initmain_build(main.decode('latin1'), 869, 868).encode('latin1')                         # numbers on the wrong places
        self.assertNotEqual(swapped, probe)
        other = ovl.replace(b'as in the SPARC original */', b'as in the SPARC original (plan 869) */')        # marker text changed
        self.assertIsNone(S.initmain_restore(other, main))
        self.assertNotEqual(S.initmain_number_back(other), probe)
        with self.assertRaises(AssertionError):                                                             # build anchors changed
            S.initmain_build(main.decode('latin1').replace('\tinit_proc = pfind(1);', '\tinit_proc = pfind(2);'), 870, 870)
        self.assertIsNone(S.initmain_restore(ovl, main.replace(b'\n', b'\n ', 1)))                        # 07 changed
        for plan in (828, 834, 839, 841, 846, 848, 850, 853, 855, 857, 859, 861, 863, 865, 867):
            self.assertEqual(S.overlay_kind(S.IM, False, plan), 'skip')
        self.assertEqual(S.overlay_kind(S.IM, False, 870), 'sparc_c')

    def test_kclock_restore(self):                               # plan 872 (D213)
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        com = open(os.path.join(here, S.KC_COMMON), 'rb').read()
        m68 = open(os.path.join(here, S.KC_M68K), 'rb').read()
        ovl = S.kclock_build(com.decode('latin1'), m68.decode('latin1'), 872).encode('latin1')
        self.assertEqual(S.kclock_restore(ovl, com, m68), com)
        o = ovl.split(b'\n')
        J = b'\n'.join
        self.assertEqual([k + 1 for k, l in enumerate(o) if b'plan 872 (' in l], S.KC_POS)
        self.assertEqual(ovl.count(b'plan 872 ('), 13)
        self.assertEqual(len(o) - 1, 400)
        self.assertIn(b'\tmyticks = delta_hardclock / 1000;', o)
        self.assertNotIn(b'ns_div_val', ovl)
        self.assertIsNone(S.kclock_restore(J(o[:100] + o[101:]), com, m68))                               # a line missing
        self.assertIsNone(S.kclock_restore(J(o[:100] + [o[100]] + o[100:]), com, m68))                    # duplicated
        for k in S.KC_POS:                                                                                   # each marked line altered
            bad = list(o); bad[k - 1] = bad[k - 1] + b' '
            self.assertIsNone(S.kclock_restore(J(bad), com, m68), k)
        k = o.index(b'\tmyticks = delta_hardclock / 1000;')                                                 # the division line altered
        bad = list(o); bad[k] = b'\tmyticks = delta_hardclock / 100;'
        self.assertIsNone(S.kclock_restore(J(bad), com, m68))
        k = o.index(b'extern ns_time_t\tclock_value();')                                                   # a declaration line altered
        bad = list(o); bad[k] = b'extern ns_time_t\tclock_value(int);'
        self.assertIsNone(S.kclock_restore(J(bad), com, m68))
        bad = list(o); bad[128], bad[127] = bad[127], bad[128]                                               # a block moved by one line
        self.assertIsNone(S.kclock_restore(J(bad), com, m68))
        bad = list(o); bad[300] = bad[300] + b' '                                                            # an unmarked line changed
        self.assertIsNone(S.kclock_restore(J(bad), com, m68))
        bad = list(o); bad[300] = bad[300] + b'\t/* plan 872 (SPARC) */'                                     # an extra marker
        self.assertIsNone(S.kclock_restore(J(bad), com, m68))
        self.assertIsNone(S.kclock_number_back(J(bad)))
        probe = open(os.path.join(here, S.KC_PROBE, S.KC), 'rb').read()
        self.assertEqual(S.kclock_number_back(ovl), probe)
        self.assertEqual(S.kclock_build(com.decode('latin1'), m68.decode('latin1'), 871).encode('latin1'), probe)
        self.assertIsNone(S.kclock_restore(probe, com, m68))                                                # the probe form
        other = ovl.replace(b'the plan 455 m68k form, D024', b'the plan 455 m68k form (plan 871), D024')     # marker text changed
        self.assertIsNone(S.kclock_restore(other, com, m68))
        self.assertIsNone(S.kclock_number_back(other))                                                      # plan 871 text present
        self.assertIsNone(S.kclock_restore(ovl, com.replace(b'\n', b'\n ', 1), m68))                      # common overlay changed
        self.assertIsNone(S.kclock_restore(ovl, com, m68.replace(b'divull', b'divulL', 1)))                 # m68k overlay changed
        for plan in (828, 834, 839, 841, 846, 848, 850, 853, 855, 857, 859, 861, 863, 865, 867, 870):
            self.assertEqual(S.overlay_kind(S.KC, False, plan), 'skip')
        self.assertEqual(S.overlay_kind(S.KC, False, 872), 'sparc_c')
        self.assertEqual(S.overlay_kind(S.KC, True, 872), 'common')                                       # the common copy is still staged first

    def test_precheck_872(self):                                 # plan 872: the precheck boundaries
        import json, hashlib, tempfile, shutil
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        try:
            com, m68 = open(S.KC_COMMON, 'rb').read(), open(S.KC_M68K, 'rb').read()
            ovl = S.kclock_build(com.decode('latin1'), m68.decode('latin1'), 872).encode('latin1')
            base = {e[0]: (e[0], e[1], e[2]) for e in json.load(open(S.STAGE_870 + '.manifest.json'))['files']}
            def put(data):
                os.makedirs(os.path.dirname(os.path.join(d, S.KC)), exist_ok=True)
                with open(os.path.join(d, S.KC), 'wb') as f:
                    f.write(data)
                return hashlib.sha256(data).hexdigest()
            def ent(data, origin=os.path.join('07_kernel/v183.34/sparc', S.KC)):
                e = dict(base)
                e[S.KC] = (S.KC, origin, put(data))
                return e
            self.assertEqual(len(S.precheck_872(d, ent(ovl))), 3)                                            # the good stage
            bads = [ent(ovl, origin=S.KC_COMMON)]                                                            # origin the common overlay
            e = ent(ovl); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); bads.append(e)                  # path set differs
            e = ent(ovl); k = sorted(x for x in e if x != S.KC)[0]; e[k] = (e[k][0], e[k][1], '0' * 64); bads.append(e)   # another file differs
            bads.append(ent(ovl.replace(b'\tmyticks = delta_hardclock / 1000;', b'\tmyticks = delta_hardclock / 1000; ')))   # != build
            bads.append(ent(ovl.replace(b'microseconds (original', b'microseconds (x; original')))           # != frozen probe
            bads.append(ent(open(os.path.join(S.KC_PROBE, S.KC), 'rb').read()))                              # the probe form
            for b_ in bads:
                with self.assertRaises(AssertionError):
                    S.precheck_872(d, b_)
        finally:
            shutil.rmtree(d)
            os.chdir(cwd)

    def test_vfsdnlc_restore(self):                              # plan 874 (D214)
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        main = open(os.path.join(here, '07_kernel', S.VD), 'rb').read()
        ovl = S.vfsdnlc_build(main.decode('latin1'), 874).encode('latin1')
        self.assertEqual(S.vfsdnlc_restore(ovl, main), main)
        o = ovl.split(b'\n')
        J = b'\n'.join
        self.assertEqual([k + 1 for k, l in enumerate(o) if b'plan 874 (' in l], S.VD_POS)
        self.assertEqual(len(o) - 1, 522)
        self.assertEqual([o[k] for k in (55, 75, 90, 104)], [b'static inline'] * 4)
        self.assertIsNone(S.vfsdnlc_restore(J(o[:100] + o[101:]), main))                                  # a line missing
        self.assertIsNone(S.vfsdnlc_restore(J(o[:100] + [o[100]] + o[100:]), main))                       # duplicated
        for k in S.VD_POS:                                                                                   # each marked line altered
            bad = list(o); bad[k - 1] = bad[k - 1] + b' '
            self.assertIsNone(S.vfsdnlc_restore(J(bad), main), k)
        for k in (55, 75, 90, 104):                                                                          # each static inline altered
            bad = list(o); bad[k] = b'static __inline__'
            self.assertIsNone(S.vfsdnlc_restore(J(bad), main), k)
        bad = list(o); bad[54], bad[53] = bad[53], bad[54]                                                   # a group moved by one line
        self.assertIsNone(S.vfsdnlc_restore(J(bad), main))
        bad = list(o); bad[300] = bad[300] + b' '                                                            # an unmarked line changed
        self.assertIsNone(S.vfsdnlc_restore(J(bad), main))
        bad = list(o); bad[300] = bad[300] + b'\t/* plan 874 (SPARC) */'                                     # an extra marker
        self.assertIsNone(S.vfsdnlc_restore(J(bad), main))
        self.assertIsNone(S.vfsdnlc_number_back(J(bad)))
        probe = open(os.path.join(here, S.VD_PROBE, S.VD), 'rb').read()
        self.assertEqual(S.vfsdnlc_number_back(ovl), probe)
        self.assertEqual(S.vfsdnlc_build(main.decode('latin1'), 873).encode('latin1'), probe)
        self.assertIsNone(S.vfsdnlc_restore(probe, main))                                                   # the probe form
        other = ovl.replace(b'inlined in the SPARC original', b'inlined in the SPARC original (plan 873)', 1)   # marker text changed
        self.assertIsNone(S.vfsdnlc_restore(other, main))
        self.assertIsNone(S.vfsdnlc_number_back(other))
        with self.assertRaises(AssertionError):                                                             # build anchors changed
            S.vfsdnlc_build(main.decode('latin1').replace('nc_remque(e)', 'nc_remque(x)'), 874)
        self.assertIsNone(S.vfsdnlc_restore(ovl, main.replace(b'\n', b'\n ', 1)))                         # 07 changed
        for plan in (828, 834, 839, 841, 846, 848, 850, 853, 855, 857, 859, 861, 863, 865, 867, 870, 872):
            self.assertEqual(S.overlay_kind(S.VD, False, plan), 'skip')
        self.assertEqual(S.overlay_kind(S.VD, False, 874), 'sparc_c')

    def test_precheck_874(self):                                 # plan 874: the precheck boundaries
        import json, hashlib, tempfile, shutil
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        try:
            main = open(os.path.join('07_kernel', S.VD), 'rb').read()
            ovl = S.vfsdnlc_build(main.decode('latin1'), 874).encode('latin1')
            base = {e[0]: (e[0], e[1], e[2]) for e in json.load(open(S.STAGE_872 + '.manifest.json'))['files']}
            def put(data):
                os.makedirs(os.path.dirname(os.path.join(d, S.VD)), exist_ok=True)
                with open(os.path.join(d, S.VD), 'wb') as f:
                    f.write(data)
                return hashlib.sha256(data).hexdigest()
            def ent(data, origin=os.path.join('07_kernel/v183.34/sparc', S.VD)):
                e = dict(base)
                e[S.VD] = (S.VD, origin, put(data))
                return e
            self.assertEqual(len(S.precheck_874(d, ent(ovl))), 3)                                            # the good stage
            bads = [ent(ovl, origin=os.path.join('07_kernel', S.VD))]                                        # origin not the SPARC overlay
            e = ent(ovl); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); bads.append(e)                  # path set differs
            e = ent(ovl); k = sorted(x for x in e if x != S.VD)[0]; e[k] = (e[k][0], e[k][1], '0' * 64); bads.append(e)   # another file differs
            bads.append(ent(ovl.replace(b'static inline', b'static  inline', 1)))                             # != build
            bads.append(ent(ovl.replace(b'SPARC original (-O2)', b'SPARC original (x, -O2)', 1)))             # != frozen probe
            bads.append(ent(open(os.path.join(S.VD_PROBE, S.VD), 'rb').read()))                              # the probe form
            for b_ in bads:
                with self.assertRaises(AssertionError):
                    S.precheck_874(d, b_)
        finally:
            shutil.rmtree(d)
            os.chdir(cwd)

    def test_vmres_restore(self):                                # plan 876 (D215)
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        main = open(os.path.join(here, '07_kernel', S.VR), 'rb').read()
        ovl = S.vmres_build(main.decode('latin1'), 876).encode('latin1')
        self.assertEqual(S.vmres_restore(ovl, main), main)
        o = ovl.split(b'\n')
        J = b'\n'.join
        self.assertEqual([k + 1 for k, l in enumerate(o) if b'plan 876 (' in l], S.VR_POS)
        self.assertEqual(len(o) - 1, 969)
        self.assertEqual(o[425], b'\treturn(round_page(virtual_avail));')
        self.assertEqual(o[427], b'\treturn(vavail);')
        self.assertEqual(o[:424], main.split(b'\n')[:424])                                                 # the notices and all lines before
        self.assertIsNone(S.vmres_restore(J(o[:100] + o[101:]), main))                                     # a line missing
        self.assertIsNone(S.vmres_restore(J(o[:100] + [o[100]] + o[100:]), main))                          # duplicated
        for k in S.VR_POS:                                                                                  # each marked line altered
            bad = list(o); bad[k - 1] = bad[k - 1] + b' '
            self.assertIsNone(S.vmres_restore(J(bad), main), k)
        bad = list(o); bad[425] = b'\treturn(virtual_avail);'                                               # the new return line altered
        self.assertIsNone(S.vmres_restore(J(bad), main))
        bad = o[:423] + o[424:429] + [o[423]] + o[429:]                                                    # the group moved by one line
        self.assertIsNone(S.vmres_restore(J(bad), main))
        bad = list(o); bad[300] = bad[300] + b' '                                                           # an unmarked line changed
        self.assertIsNone(S.vmres_restore(J(bad), main))
        bad = list(o); bad[300] = bad[300] + b'\t/* plan 876 (SPARC) */'                                    # an extra marker
        self.assertIsNone(S.vmres_restore(J(bad), main))
        self.assertIsNone(S.vmres_number_back(J(bad)))
        probe = open(os.path.join(here, S.VR_PROBE, S.VR), 'rb').read()
        self.assertEqual(S.vmres_number_back(ovl), probe)
        self.assertEqual(S.vmres_build(main.decode('latin1'), 875).encode('latin1'), probe)
        self.assertIsNone(S.vmres_restore(probe, main))                                                   # the probe form
        self.assertIsNone(S.vmres_number_back(probe))
        other = ovl.replace(b'returns round_page(virtual_avail) (D024)', b'returns round_page(virtual_avail) (D024, x)', 1)   # marker text changed
        self.assertIsNone(S.vmres_restore(other, main))
        with self.assertRaises(AssertionError):                                                             # build anchors changed
            S.vmres_build(main.decode('latin1').replace('\treturn(vavail);', '\treturn (vavail);'), 876)
        with self.assertRaises(AssertionError):
            S.vmres_build(main.decode('latin1').replace('\tsimple_lock_init(&vm_pages_needed_lock);', '\tsimple_lock_init(&x);'), 876)
        self.assertIsNone(S.vmres_restore(ovl, main.replace(b'\n', b'\n ', 1)))                          # 07 changed
        for plan in (828, 834, 839, 841, 846, 848, 850, 853, 855, 857, 859, 861, 863, 865, 867, 870, 872, 874):
            self.assertEqual(S.overlay_kind(S.VR, False, plan), 'skip')
        self.assertEqual(S.overlay_kind(S.VR, False, 876), 'sparc_c')

    def test_precheck_876(self):                                 # plan 876: the precheck boundaries
        import json, hashlib, tempfile, shutil
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        try:
            main = open(os.path.join('07_kernel', S.VR), 'rb').read()
            ovl = S.vmres_build(main.decode('latin1'), 876).encode('latin1')
            base = {e[0]: (e[0], e[1], e[2]) for e in json.load(open(S.STAGE_874 + '.manifest.json'))['files']}
            def put(data):
                os.makedirs(os.path.dirname(os.path.join(d, S.VR)), exist_ok=True)
                with open(os.path.join(d, S.VR), 'wb') as f:
                    f.write(data)
                return hashlib.sha256(data).hexdigest()
            def ent(data, origin=os.path.join('07_kernel/v183.34/sparc', S.VR)):
                e = dict(base)
                e[S.VR] = (S.VR, origin, put(data))
                return e
            self.assertEqual(len(S.precheck_876(d, ent(ovl))), 3)                                            # the good stage
            bads = [ent(ovl, origin=os.path.join('07_kernel', S.VR))]                                        # origin not the SPARC overlay
            e = ent(ovl); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); bads.append(e)                  # path set differs
            e = ent(ovl); k = sorted(x for x in e if x != S.VR)[0]; e[k] = (e[k][0], e[k][1], '0' * 64); bads.append(e)   # another file differs
            bads.append(ent(ovl.replace(b'round_page(virtual_avail));', b'round_page(virtual_avail)) ;', 1)))   # != build
            bads.append(ent(ovl.replace(b'the SPARC original returns', b'the SPARC original (x) returns', 1)))  # != frozen probe
            bads.append(ent(open(os.path.join(S.VR_PROBE, S.VR), 'rb').read()))                              # the probe form
            for b_ in bads:
                with self.assertRaises(AssertionError):
                    S.precheck_876(d, b_)
        finally:
            shutil.rmtree(d)
            os.chdir(cwd)

    def test_xdrmbuf_restore(self):                              # plan 880 (D216)
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        main = open(os.path.join(here, '07_kernel', S.XB), 'rb').read()
        ovl = S.xdrmbuf_build(main.decode('latin1'), 880).encode('latin1')
        self.assertEqual(S.xdrmbuf_restore(ovl, main), main)
        o = ovl.split(b'\n')
        J = b'\n'.join
        self.assertEqual([k + 1 for k, l in enumerate(o) if b'plan 880 (' in l], S.XB_POS)
        self.assertEqual(len(o) - 1, 309)
        self.assertEqual(o[:94], main.split(b'\n')[:94])                                                  # the notice and all lines before
        self.assertIsNone(S.xdrmbuf_restore(J(o[:100] + o[101:]), main))                                   # a line missing
        self.assertIsNone(S.xdrmbuf_restore(J(o[:100] + [o[100]] + o[100:]), main))                        # duplicated
        for k in S.XB_POS:                                                                                   # each marked line altered
            bad = list(o); bad[k - 1] = bad[k - 1] + b' '
            self.assertIsNone(S.xdrmbuf_restore(J(bad), main), k)
        bad = o[:93] + o[94:98] + [o[93]] + o[98:]                                                          # a group moved by one line
        self.assertIsNone(S.xdrmbuf_restore(J(bad), main))
        bad = list(o); bad[200] = bad[200] + b' '                                                           # an unmarked line changed
        self.assertIsNone(S.xdrmbuf_restore(J(bad), main))
        bad = list(o); bad[200] = bad[200] + b'\t/* plan 880 (SPARC) */'                                    # an extra marker
        self.assertIsNone(S.xdrmbuf_restore(J(bad), main))
        self.assertIsNone(S.xdrmbuf_number_back(J(bad)))
        probe = open(os.path.join(here, S.XB_PROBE, S.XB), 'rb').read()
        self.assertEqual(S.xdrmbuf_number_back(ovl), probe)
        self.assertEqual(S.xdrmbuf_build(main.decode('latin1'), 879).encode('latin1'), probe)
        self.assertIsNone(S.xdrmbuf_restore(probe, main))                                                  # the probe form
        self.assertIsNone(S.xdrmbuf_number_back(probe))
        other = ovl.replace(b'\t\t\treturn (0);', b'\t\t\treturn (FALSE);', 1)                           # a new line changed
        self.assertIsNone(S.xdrmbuf_restore(other, main))
        other = ovl.replace(b'/* plan 880 (SPARC) */', b'/* plan 880 (SPARC, x) */', 1)                     # marker text changed
        self.assertIsNone(S.xdrmbuf_restore(other, main))
        self.assertNotEqual(S.xdrmbuf_number_back(other), probe)                                           # positions kept, so only != the probe
        with self.assertRaises(AssertionError):                                                             # build anchors changed
            S.xdrmbuf_build(main.decode('latin1').replace('\tif (xdrs->x_handy >= len) {', '\tif (xdrs->x_handy > len) {'), 880)
        self.assertIsNone(S.xdrmbuf_restore(ovl, main.replace(b'\n', b'\n ', 1)))                         # 07 changed
        for plan in (828, 834, 839, 841, 846, 848, 850, 853, 855, 857, 859, 861, 863, 865, 867, 870, 872, 874, 876):
            self.assertEqual(S.overlay_kind(S.XB, False, plan), 'skip')
        self.assertEqual(S.overlay_kind(S.XB, False, 880), 'sparc_c')

    def test_precheck_880(self):                                 # plan 880: the precheck boundaries
        import json, hashlib, tempfile, shutil
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        try:
            main = open(os.path.join('07_kernel', S.XB), 'rb').read()
            ovl = S.xdrmbuf_build(main.decode('latin1'), 880).encode('latin1')
            base = {e[0]: (e[0], e[1], e[2]) for e in json.load(open(S.STAGE_876 + '.manifest.json'))['files']}
            def put(data):
                os.makedirs(os.path.dirname(os.path.join(d, S.XB)), exist_ok=True)
                with open(os.path.join(d, S.XB), 'wb') as f:
                    f.write(data)
                return hashlib.sha256(data).hexdigest()
            def ent(data, origin=os.path.join('07_kernel/v183.34/sparc', S.XB)):
                e = dict(base)
                e[S.XB] = (S.XB, origin, put(data))
                return e
            self.assertEqual(len(S.precheck_880(d, ent(ovl))), 3)                                            # the good stage
            bads = [ent(ovl, origin=os.path.join('07_kernel', S.XB))]                                        # origin not the SPARC overlay
            e = ent(ovl); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); bads.append(e)                  # path set differs
            e = ent(ovl); k = sorted(x for x in e if x != S.XB)[0]; e[k] = (e[k][0], e[k][1], '0' * 64); bads.append(e)   # another file differs
            bads.append(ent(ovl.replace(b'sizeof(long));', b'sizeof (long));', 1)))                           # != build
            bads.append(ent(ovl.replace(b'\t\t\treturn (0);\t/* plan 880 (SPARC) */', b'\t\t\treturn  (0);\t/* plan 880 (SPARC) */', 1)))   # != frozen probe
            bads.append(ent(open(os.path.join(S.XB_PROBE, S.XB), 'rb').read()))                              # the probe form
            for b_ in bads:
                with self.assertRaises(AssertionError):
                    S.precheck_880(d, b_)
        finally:
            shutil.rmtree(d)
            os.chdir(cwd)

    def test_mclock_restore(self):                               # plan 882 (D217)
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        main = open(os.path.join(here, '07_kernel', S.MC), 'rb').read()
        ovl = S.mclock_build(main.decode('latin1'), 882).encode('latin1')
        self.assertEqual(S.mclock_restore(ovl, main), main)
        o = ovl.split(b'\n')
        J = b'\n'.join
        self.assertEqual([k + 1 for k, l in enumerate(o) if b'plan 882 (' in l], S.MC_POS)
        self.assertEqual(len(o) - 1, 388)
        self.assertEqual(o[:62], main.split(b'\n')[:62])                                                  # the notices and all lines before
        self.assertEqual(J([l for l in o if b'plan 882 (' not in l]), main)                                 # only whole marker lines added
        self.assertIsNone(S.mclock_restore(J(o[:100] + o[101:]), main))                                    # a line missing
        self.assertIsNone(S.mclock_restore(J(o[:100] + [o[100]] + o[100:]), main))                         # duplicated
        for k in S.MC_POS:                                                                                   # each marked line altered
            bad = list(o); bad[k - 1] = bad[k - 1] + b' '
            self.assertIsNone(S.mclock_restore(J(bad), main), k)
        bad = o[:61] + o[62:65] + [o[61]] + o[65:]                                                          # a group moved by one line
        self.assertIsNone(S.mclock_restore(J(bad), main))
        bad = list(o); bad[300] = bad[300] + b' '                                                           # an unmarked line changed
        self.assertIsNone(S.mclock_restore(J(bad), main))
        bad = list(o); bad[300] = bad[300] + b'\t/* plan 882 (SPARC) */'                                    # an extra marker
        self.assertIsNone(S.mclock_restore(J(bad), main))
        self.assertIsNone(S.mclock_number_back(J(bad)))
        probe = open(os.path.join(here, S.MC_PROBE, S.MC), 'rb').read()
        self.assertEqual(S.mclock_number_back(ovl), probe)
        self.assertEqual(S.mclock_build(main.decode('latin1'), 881).encode('latin1'), probe)
        self.assertIsNone(S.mclock_restore(probe, main))                                                   # the probe form
        self.assertIsNone(S.mclock_number_back(probe))
        other = ovl.replace(b'no _time_of_boot in the SPARC original', b'no _time_of_boot in the SPARC original (x)', 1)   # marker text changed
        self.assertIsNone(S.mclock_restore(other, main))
        self.assertNotEqual(S.mclock_number_back(other), probe)                                            # positions kept, so only != the probe
        with self.assertRaises(AssertionError):                                                             # build anchors changed
            S.mclock_build(main.decode('latin1').replace('tickdelta * 1000;\t/* plan 235 */', 'tickdelta * 100;\t/* plan 235 */', 1), 882)
        self.assertIsNone(S.mclock_restore(ovl, main.replace(b'\n', b'\n ', 1)))                         # 07 changed
        for plan in (828, 834, 839, 841, 846, 848, 850, 853, 855, 857, 859, 861, 863, 865, 867, 870, 872, 874, 876, 880):
            self.assertEqual(S.overlay_kind(S.MC, False, plan), 'skip')
        self.assertEqual(S.overlay_kind(S.MC, False, 882), 'sparc_c')

    def test_precheck_882(self):                                 # plan 882: the precheck boundaries
        import json, hashlib, tempfile, shutil
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        try:
            main = open(os.path.join('07_kernel', S.MC), 'rb').read()
            ovl = S.mclock_build(main.decode('latin1'), 882).encode('latin1')
            base = {e[0]: (e[0], e[1], e[2]) for e in json.load(open(S.STAGE_880 + '.manifest.json'))['files']}
            def put(data):
                os.makedirs(os.path.dirname(os.path.join(d, S.MC)), exist_ok=True)
                with open(os.path.join(d, S.MC), 'wb') as f:
                    f.write(data)
                return hashlib.sha256(data).hexdigest()
            def ent(data, origin=os.path.join('07_kernel/v183.34/sparc', S.MC)):
                e = dict(base)
                e[S.MC] = (S.MC, origin, put(data))
                return e
            self.assertEqual(len(S.precheck_882(d, ent(ovl))), 3)                                            # the good stage
            bads = [ent(ovl, origin=os.path.join('07_kernel', S.MC))]                                        # origin not the SPARC overlay
            e = ent(ovl); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); bads.append(e)                  # path set differs
            e = ent(ovl); k = sorted(x for x in e if x != S.MC)[0]; e[k] = (e[k][0], e[k][1], '0' * 64); bads.append(e)   # another file differs
            bads.append(ent(ovl.replace(b'#endif\t/* plan 882 (SPARC) */', b'#endif /* plan 882 (SPARC) */', 1)))   # != build
            bads.append(ent(ovl.replace(b'SPARC original */', b'SPARC original  */', 1)))                     # != frozen probe
            bads.append(ent(open(os.path.join(S.MC_PROBE, S.MC), 'rb').read()))                              # the probe form
            for b_ in bads:
                with self.assertRaises(AssertionError):
                    S.precheck_882(d, b_)
        finally:
            shutil.rmtree(d)
            os.chdir(cwd)

    def test_kproc_restore(self):                                # plan 884 (D218)
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        main = open(os.path.join(here, '07_kernel', S.KP), 'rb').read()
        ovl = S.kproc_build(main.decode('latin1'), 884).encode('latin1')
        self.assertEqual(S.kproc_restore(ovl, main), main)
        o = ovl.split(b'\n')
        J = b'\n'.join
        self.assertEqual([k + 1 for k, l in enumerate(o) if b'plan 884 (' in l], S.KP_POS)
        self.assertEqual(len(o) - 1, 521)
        self.assertEqual(o[421:423], [x.encode('latin1') for x in S.KP_ARM])
        self.assertEqual(o[:410], main.split(b'\n')[:410])                                                 # the notices and all lines before
        self.assertIsNone(S.kproc_restore(J(o[:100] + o[101:]), main))                                     # a line missing
        self.assertIsNone(S.kproc_restore(J(o[:100] + [o[100]] + o[100:]), main))                         # duplicated
        for k in S.KP_POS:                                                                                  # each marked line altered
            bad = list(o); bad[k - 1] = bad[k - 1] + b' '
            self.assertIsNone(S.kproc_restore(J(bad), main), k)
        for k in (421, 422):                                                                                # each arm line altered
            bad = list(o); bad[k] = bad[k] + b' '
            self.assertIsNone(S.kproc_restore(J(bad), main), k)
        bad = o[:409] + o[410:413] + [o[409]] + o[413:]                                                     # a group moved by one line
        self.assertIsNone(S.kproc_restore(J(bad), main))
        bad = list(o); bad[300] = bad[300] + b' '                                                           # an unmarked line changed
        self.assertIsNone(S.kproc_restore(J(bad), main))
        bad = list(o); bad[300] = bad[300] + b'\t/* plan 884 (SPARC) */'                                    # an extra marker
        self.assertIsNone(S.kproc_restore(J(bad), main))
        self.assertIsNone(S.kproc_number_back(J(bad)))
        probe = open(os.path.join(here, S.KP_PROBE, S.KP), 'rb').read()
        self.assertEqual(S.kproc_number_back(ovl), probe)
        self.assertEqual(S.kproc_build(main.decode('latin1'), 883).encode('latin1'), probe)
        self.assertIsNone(S.kproc_restore(probe, main))                                                   # the probe form
        self.assertIsNone(S.kproc_number_back(probe))
        other = ovl.replace(b'has no constant template', b'has no constant template (x)', 1)               # marker text changed
        self.assertIsNone(S.kproc_restore(other, main))
        self.assertNotEqual(S.kproc_number_back(other), probe)                                             # positions kept, so only != the probe
        with self.assertRaises(AssertionError):                                                             # build anchors changed
            S.kproc_build(main.decode('latin1').replace('\t*px = posix_proc_zero;', '\t*px =posix_proc_zero;'), 884)
        self.assertIsNone(S.kproc_restore(ovl, main.replace(b'\n', b'\n ', 1)))                          # 07 changed
        for plan in (828, 834, 839, 841, 846, 848, 850, 853, 855, 857, 859, 861, 863, 865, 867, 870, 872, 874, 876, 880, 882):
            self.assertEqual(S.overlay_kind(S.KP, False, plan), 'skip')
        self.assertEqual(S.overlay_kind(S.KP, False, 884), 'sparc_c')

    def test_precheck_884(self):                                 # plan 884: the precheck boundaries
        import json, hashlib, tempfile, shutil
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        try:
            main = open(os.path.join('07_kernel', S.KP), 'rb').read()
            ovl = S.kproc_build(main.decode('latin1'), 884).encode('latin1')
            base = {e[0]: (e[0], e[1], e[2]) for e in json.load(open(S.STAGE_882 + '.manifest.json'))['files']}
            def put(data):
                os.makedirs(os.path.dirname(os.path.join(d, S.KP)), exist_ok=True)
                with open(os.path.join(d, S.KP), 'wb') as f:
                    f.write(data)
                return hashlib.sha256(data).hexdigest()
            def ent(data, origin=os.path.join('07_kernel/v183.34/sparc', S.KP)):
                e = dict(base)
                e[S.KP] = (S.KP, origin, put(data))
                return e
            self.assertEqual(len(S.precheck_884(d, ent(ovl))), 3)                                            # the good stage
            bads = [ent(ovl, origin=os.path.join('07_kernel', S.KP))]                                        # origin not the SPARC overlay
            e = ent(ovl); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); bads.append(e)                  # path set differs
            e = ent(ovl); k = sorted(x for x in e if x != S.KP)[0]; e[k] = (e[k][0], e[k][1], '0' * 64); bads.append(e)   # another file differs
            bads.append(ent(ovl.replace(b'\tpx->p_pid = 0;', b'\tpx->p_pid =0;', 1)))                        # != build
            bads.append(ent(ovl.replace(b'memset, then p_pid', b'memset,  then p_pid', 1)))                   # != frozen probe
            bads.append(ent(open(os.path.join(S.KP_PROBE, S.KP), 'rb').read()))                              # the probe form
            for b_ in bads:
                with self.assertRaises(AssertionError):
                    S.precheck_884(d, b_)
        finally:
            shutil.rmtree(d)
            os.chdir(cwd)

    def test_vmkern_restore(self):                               # plan 886 (D219)
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        main = open(os.path.join(here, '07_kernel', S.VK), 'rb').read()
        m68k = open(os.path.join(here, S.VK_M68K), 'rb').read()
        ovl = S.vmkern_build(main.decode('latin1'), m68k.decode('latin1'), 886).encode('latin1')
        self.assertEqual(S.vmkern_restore(ovl, main, m68k), main)
        o = ovl.split(b'\n')
        J = b'\n'.join
        pos = [k for k, l in enumerate(o) if b'plan 886 (' in l]
        self.assertEqual(len(pos), S.VK_NLINES)
        self.assertEqual(len(o) - 1, 742)
        self.assertEqual(o[:pos[0]], main.split(b'\n')[:pos[0]])                                          # the notices and all lines before
        self.assertIsNone(S.vmkern_restore(J(o[:100] + o[101:]), main, m68k))                             # a line missing
        self.assertIsNone(S.vmkern_restore(J(o[:100] + [o[100]] + o[100:]), main, m68k))                  # duplicated
        for k in pos:                                                                                       # each marked line altered
            bad = list(o); bad[k] = bad[k] + b' '
            self.assertIsNone(S.vmkern_restore(J(bad), main, m68k), k)
        i = o.index(b'\tif (map != mb_map)')
        bad = list(o); bad[i] = b'\tif (map != mb_map )'                                                    # the mb arm line altered
        self.assertIsNone(S.vmkern_restore(J(bad), main, m68k))
        bad = o[:i - 2] + o[i - 1:i + 3] + [o[i - 2]] + o[i + 3:]                                           # the mb group moved by one line
        self.assertIsNone(S.vmkern_restore(J(bad), main, m68k))
        bad = list(o); bad[300] = bad[300] + b' '                                                           # an unmarked line changed
        self.assertIsNone(S.vmkern_restore(J(bad), main, m68k))
        bad = list(o); bad[300] = bad[300] + b'\t/* plan 886 (SPARC) */'                                    # an extra marker
        self.assertIsNone(S.vmkern_restore(J(bad), main, m68k))
        self.assertIsNone(S.vmkern_number_back(J(bad)))
        probe = open(os.path.join(here, S.VK_PROBE, S.VK), 'rb').read()
        self.assertEqual(S.vmkern_number_back(ovl), probe)
        self.assertEqual(S.vmkern_build(main.decode('latin1'), m68k.decode('latin1'), 885).encode('latin1'), probe)
        self.assertIsNone(S.vmkern_restore(probe, main, m68k))                                             # the probe form
        self.assertIsNone(S.vmkern_number_back(probe))
        other = ovl.replace(b'checks mb_map only', b'checks mb_map only (x)', 1)                            # marker text changed
        self.assertIsNone(S.vmkern_restore(other, main, m68k))
        self.assertNotEqual(S.vmkern_number_back(other), probe)                                            # count kept, so only != the probe
        self.assertIsNone(S.vmkern_restore(ovl, main, m68k.replace(b'find_space', b'findspace', 1)))       # m68k base not the pinned one
        self.assertIsNone(S.vmkern_restore(ovl, main.replace(b'\n', b'\n ', 1), m68k))                  # 07 changed
        for plan in (828, 834, 839, 841, 846, 848, 850, 853, 855, 857, 859, 861, 863, 865, 867, 870, 872, 874, 876, 880, 882, 884):
            self.assertEqual(S.overlay_kind(S.VK, False, plan), 'skip')
        self.assertEqual(S.overlay_kind(S.VK, False, 886), 'sparc_c')

    def test_precheck_886(self):                                 # plan 886: the precheck boundaries
        import json, hashlib, tempfile, shutil
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        try:
            main = open(os.path.join('07_kernel', S.VK), 'rb').read()
            m68k = open(S.VK_M68K, 'rb').read()
            ovl = S.vmkern_build(main.decode('latin1'), m68k.decode('latin1'), 886).encode('latin1')
            base = {e[0]: (e[0], e[1], e[2]) for e in json.load(open(S.STAGE_884 + '.manifest.json'))['files']}
            def put(data):
                os.makedirs(os.path.dirname(os.path.join(d, S.VK)), exist_ok=True)
                with open(os.path.join(d, S.VK), 'wb') as f:
                    f.write(data)
                return hashlib.sha256(data).hexdigest()
            def ent(data, origin=os.path.join('07_kernel/v183.34/sparc', S.VK)):
                e = dict(base)
                e[S.VK] = (S.VK, origin, put(data))
                return e
            self.assertEqual(len(S.precheck_886(d, ent(ovl))), 3)                                            # the good stage
            bads = [ent(ovl, origin=os.path.join('07_kernel', S.VK))]                                        # origin not the SPARC overlay
            e = ent(ovl); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); bads.append(e)                  # path set differs
            e = ent(ovl); k = sorted(x for x in e if x != S.VK)[0]; e[k] = (e[k][0], e[k][1], '0' * 64); bads.append(e)   # another file differs
            bads.append(ent(ovl.replace(b'\tif (map != mb_map)\n', b'\tif (map!= mb_map)\n', 1)))             # != build
            bads.append(ent(ovl.replace(b'(no swapfs) */', b'(no swapfs)  */', 1)))                           # != frozen probe
            bads.append(ent(open(os.path.join(S.VK_PROBE, S.VK), 'rb').read()))                              # the probe form
            for b_ in bads:
                with self.assertRaises(AssertionError):
                    S.precheck_886(d, b_)
        finally:
            shutil.rmtree(d)
            os.chdir(cwd)

    def test_vnpager_restore(self):                              # plan 893 (D221)
        import re
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        common = open(os.path.join(here, S.VP_COMMON), 'rb').read()
        ovl = S.vnpager_build(common.decode('latin1'), 893).encode('latin1')
        self.assertEqual(S.vnpager_restore(ovl, common), common)
        o = ovl.split(b'\n')
        J = b'\n'.join
        c = common.split(b'\n')
        self.assertEqual([k + 1 for k, l in enumerate(o) if b'plan 893 (' in l], S.VP_POS)
        self.assertEqual(len(o) - 1, 1333)
        self.assertEqual(o[:1122], c[:1122])
        self.assertEqual(o[1127:], c[1123:])
        self.assertIsNone(S.vnpager_restore(J(o[:100] + o[101:]), common))                                # a line missing
        self.assertIsNone(S.vnpager_restore(J(o[:100] + [o[100]] + o[100:]), common))                     # duplicated
        for k in S.VP_POS:                                                                                  # each marked line altered
            bad = list(o); bad[k - 1] = bad[k - 1] + b' '
            self.assertIsNone(S.vnpager_restore(J(bad), common), k)
        bad = o[:1121] + o[1122:1127] + [o[1121]] + o[1127:]                                               # the group moved by one line
        self.assertIsNone(S.vnpager_restore(J(bad), common))
        bad = list(o); bad[1123] = b'\tif (mapEntry.offset <= pf->pf_hipage)'                              # the arm line only
        self.assertIsNone(S.vnpager_restore(J(bad), common))
        self.assertEqual(S.vk_strip(J(bad).decode('latin1').split('\n'), 'sparc', 'plan 893 (SPARC)'), common.decode('latin1').split('\n'))   # dropping arms hides it
        bad = list(o); bad[300] = bad[300] + b' '                                                           # an unmarked line changed
        self.assertIsNone(S.vnpager_restore(J(bad), common))
        bad = list(o); bad[300] = bad[300] + b'\t/* plan 893 (SPARC) */'                                    # an extra marker
        self.assertIsNone(S.vnpager_restore(J(bad), common))
        self.assertIsNone(S.vnpager_number_back(J(bad)))
        probe = open(os.path.join(here, S.VP_PROBE, S.VP), 'rb').read()
        self.assertEqual(S.vnpager_number_back(ovl), probe)
        self.assertEqual(S.vnpager_build(common.decode('latin1'), 892).encode('latin1'), probe)
        self.assertIsNone(S.vnpager_restore(probe, common))                                                # the probe form
        self.assertIsNone(S.vnpager_number_back(probe))
        other = ovl.replace(b'no swapfs symbol', b'no swapfs symbols', 1)                                   # marker text changed
        self.assertIsNone(S.vnpager_restore(other, common))
        self.assertNotEqual(S.vnpager_number_back(other), probe)
        with self.assertRaises(AssertionError):                                                             # build anchors (and the pinned SHA)
            S.vnpager_build(common.decode('latin1').replace('swapfs_enabled)', 'swapfs_enabled )', 1), 893)
        self.assertIsNone(S.vnpager_restore(ovl, common.replace(b'\n', b'\n ', 1)))                       # common changed
        src = open(S.__file__).read()
        allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
        earlier = [x for x in allowed if x < 893]
        self.assertEqual(len(earlier), 31)
        for plan in earlier:
            self.assertEqual(S.overlay_kind(S.VP, False, plan), 'skip', plan)
        self.assertEqual(S.overlay_kind(S.VP, False, 893), 'sparc_c')
        for plan in [x for x in allowed if x >= 832]:                                                       # the common registration kept
            self.assertEqual(S.overlay_kind(S.VP, True, plan), 'common', plan)

    def test_precheck_893(self):                                 # plan 893: each case written just before it is checked
        import json, hashlib, tempfile, shutil
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        probe_dir = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.VP_PROBE
        try:
            common = open(S.VP_COMMON, 'rb').read()
            ovl = S.vnpager_build(common.decode('latin1'), 893).encode('latin1')
            base = {e[0]: (e[0], e[1], e[2]) for e in json.load(open(S.STAGE_888 + '.manifest.json'))['files']}
            def ent(data, origin=os.path.join('07_kernel/v183.34/sparc', S.VP)):
                os.makedirs(os.path.dirname(os.path.join(d, S.VP)), exist_ok=True)
                with open(os.path.join(d, S.VP), 'wb') as f:
                    f.write(data)
                e = dict(base)
                e[S.VP] = (S.VP, origin, hashlib.sha256(data).hexdigest())
                return e
            def fails(make, text):
                e = make()
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_893(d, e)
                self.assertIn(text, str(cm.exception), text)
                return [c for c in ('vnpager_build', 'frozen plan 892', 'origin') if c in str(cm.exception)]
            self.assertEqual(len(S.precheck_893(d, ent(ovl))), 3)
            self.assertEqual(fails(lambda: ent(ovl, origin=S.VP_COMMON), 'origin is the SPARC overlay'), ['origin'])     # the common file as origin
            def extra():
                e = ent(ovl); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def other_file():
                e = ent(ovl); k = sorted(x for x in e if x != S.VP)[0]; e[k] = (e[k][0], e[k][1], '0' * 64); return e
            fails(other_file, 'src/')
            self.assertEqual(fails(lambda: ent(ovl.replace(b'\tif (mapEntry.offset < pf->pf_hipage)\n', b'\tif (mapEntry.offset<pf->pf_hipage)\n', 1)), 'vnpager_build'),
                             ['vnpager_build', 'frozen plan 892'])                                          # an arm line changed: the probe differs too
            r = fails(lambda: ent(open(os.path.join(S.VP_PROBE, S.VP), 'rb').read()), 'vnpager_build')
            self.assertIn('frozen plan 892', r)
            r = fails(lambda: ent(ovl.replace(b'no swapfs symbol', b'no swapfs symbols', 1)), 'vnpager_build')
            self.assertIn('frozen plan 892', r)
            os.makedirs(os.path.dirname(os.path.join(probe_dir, S.VP)))                                       # only the frozen probe side changed
            with open(os.path.join(probe_dir, S.VP), 'wb') as f:
                f.write(open(os.path.join(keep, S.VP), 'rb').read().replace(b'\t\treturn;', b'\t\treturn ;', 1))
            S.VP_PROBE = probe_dir
            self.assertEqual(fails(lambda: ent(ovl), 'frozen plan 892'), ['frozen plan 892'])
        finally:
            S.VP_PROBE = keep
            shutil.rmtree(d)
            shutil.rmtree(probe_dir)
            os.chdir(cwd)

    def test_kexec_restore(self):                                # plan 888 (D220)
        import re
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        main = open(os.path.join(here, '07_kernel', S.KX), 'rb').read()
        ovl = S.kexec_build(main.decode('latin1'), 888).encode('latin1')
        self.assertEqual(S.kexec_restore(ovl, main), main)
        o = ovl.split(b'\n')
        J = b'\n'.join
        self.assertEqual([k + 1 for k, l in enumerate(o) if b'plan 888 (' in l], S.KX_POS)
        self.assertEqual(len(o) - 1, 746)
        self.assertEqual(o[:34], main.split(b'\n')[:34])                                                  # the notices and all lines before
        self.assertIsNone(S.kexec_restore(J(o[:100] + o[101:]), main))                                     # a line missing
        self.assertIsNone(S.kexec_restore(J(o[:100] + [o[100]] + o[100:]), main))                          # duplicated
        for k in S.KX_POS:                                                                                   # each marked line altered
            bad = list(o); bad[k - 1] = bad[k - 1] + b' '
            self.assertIsNone(S.kexec_restore(J(bad), main), k)
        p = S.KX_POS[2]                                                                                      # the stack #if line (1-based 446)
        bad = o[:p - 2] + o[p - 1:p] + [o[p - 2]] + o[p:]                                                    # the stack group moved by one line
        self.assertIsNone(S.kexec_restore(J(bad), main))
        bad = list(o); bad[200] = bad[200] + b' '                                                           # an unmarked line changed
        self.assertIsNone(S.kexec_restore(J(bad), main))
        bad = list(o); bad[200] = bad[200] + b'\t/* plan 888 (SPARC) */'                                    # an extra marker
        self.assertIsNone(S.kexec_restore(J(bad), main))
        self.assertIsNone(S.kexec_number_back(J(bad)))
        for a_, b_ in ((b'\t\t\tu.u_ar0[SP] = ap - WINDOWSIZE;\n\t\t\tap += NBPW;', b'\t\t\tu.u_ar0[SP] = ap - 64;\n\t\t\tap += NBPW;'),   # arm code only
                       (b'\tu.u_ar0[nPC] = load_result.entry_point + 4;', b'\tu.u_ar0[nPC] = load_result.entry_point + 8;'),
                       (b'#import <architecture/sparc/asm_linkage.h>', b'#import <architecture/sparc/asm_help.h>')):
            other = ovl.replace(a_, b_, 1)
            self.assertNotEqual(other, ovl)
            self.assertIsNone(S.kexec_restore(other, main))
            self.assertEqual(S.vk_strip(other.decode('latin1').split('\n'), 'sparc', 'plan 888 (SPARC)'), main.decode('latin1').split('\n'))   # dropping the arms still gives 07
        probe = open(os.path.join(here, S.KX_PROBE, S.KX), 'rb').read()
        self.assertEqual(S.kexec_number_back(ovl), probe)
        self.assertEqual(S.kexec_build(main.decode('latin1'), 887).encode('latin1'), probe)
        self.assertIsNone(S.kexec_restore(probe, main))                                                    # the probe form
        self.assertIsNone(S.kexec_number_back(probe))
        other = ovl.replace(b'sets PC and nPC;', b'sets PC and nPC (x);', 1)                                # marker text changed
        self.assertIsNone(S.kexec_restore(other, main))
        self.assertNotEqual(S.kexec_number_back(other), probe)                                             # positions kept, so only != the probe
        with self.assertRaises(AssertionError):                                                             # build anchors changed (and the 07 SHA)
            S.kexec_build(main.decode('latin1').replace('\t\tap = ucp - na*NBPW - 3*NBPW;', '\t\tap = ucp - na*NBPW - 2*NBPW;'), 888)
        self.assertIsNone(S.kexec_restore(ovl, main.replace(b'\n', b'\n ', 1)))                           # 07 changed
        src = open(S.__file__).read()
        allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
        earlier = [x for x in allowed if x < 888]
        self.assertEqual(len(earlier), 30)
        for plan in earlier:                                                                                # every allowed earlier plan
            self.assertEqual(S.overlay_kind(S.KX, False, plan), 'skip', plan)
        self.assertEqual(S.overlay_kind(S.KX, False, 888), 'sparc_c')

    def test_precheck_888(self):                                 # plan 888: the precheck boundaries, each case written just before it is checked
        import json, hashlib, tempfile, shutil
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        probe_dir = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.KX_PROBE
        try:
            main = open(os.path.join('07_kernel', S.KX), 'rb').read()
            ovl = S.kexec_build(main.decode('latin1'), 888).encode('latin1')
            base = {e[0]: (e[0], e[1], e[2]) for e in json.load(open(S.STAGE_886 + '.manifest.json'))['files']}
            def ent(data, origin=os.path.join('07_kernel/v183.34/sparc', S.KX)):
                os.makedirs(os.path.dirname(os.path.join(d, S.KX)), exist_ok=True)
                with open(os.path.join(d, S.KX), 'wb') as f:
                    f.write(data)
                e = dict(base)
                e[S.KX] = (S.KX, origin, hashlib.sha256(data).hexdigest())
                return e
            def fails(make, text):
                e = make()                                                                                  # written now, checked now
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_888(d, e)
                self.assertIn(text, str(cm.exception), text)
                return [c for c in ('kexec_build', 'frozen plan 887', 'origin') if c in str(cm.exception)]
            self.assertEqual(len(S.precheck_888(d, ent(ovl))), 3)                                            # the good stage
            self.assertEqual(fails(lambda: ent(ovl, origin=os.path.join('07_kernel', S.KX)), 'origin is the SPARC overlay'), ['origin'])   # only the origin item
            def extra():
                e = ent(ovl); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')                                                                      # path set differs
            def other_file():
                e = ent(ovl); k = sorted(x for x in e if x != S.KX)[0]; e[k] = (e[k][0], e[k][1], '0' * 64); return e
            fails(other_file, 'src/')                                                                        # another file differs
            self.assertEqual(fails(lambda: ent(ovl.replace(b'\t\t\tap += NBPW;', b'\t\t\tap+= NBPW;', 1)), 'kexec_build'), ['kexec_build', 'frozen plan 887'])   # != build (an arm line changed: the probe differs too)
            r = fails(lambda: ent(open(os.path.join(S.KX_PROBE, S.KX), 'rb').read()), 'kexec_build')        # the probe form
            self.assertIn('frozen plan 887', r)
            r = fails(lambda: ent(ovl.replace(b'sets PC and nPC;', b'sets PC and nPC (x);', 1)), 'kexec_build')   # overlay marker text changed
            self.assertIn('frozen plan 887', r)
            os.makedirs(os.path.dirname(os.path.join(probe_dir, S.KX)))                                       # only the frozen probe side changed
            with open(os.path.join(probe_dir, S.KX), 'wb') as f:
                f.write(open(os.path.join(keep, S.KX), 'rb').read().replace(b'\t\t\tap += NBPW;', b'\t\t\tap += 4;', 1))
            S.KX_PROBE = probe_dir
            self.assertEqual(fails(lambda: ent(ovl), 'frozen plan 887'), ['frozen plan 887'])
        finally:
            S.KX_PROBE = keep
            shutil.rmtree(d)
            shutil.rmtree(probe_dir)
            os.chdir(cwd)

    def test_kfork_restore(self):                                # plan 896 (D222)
        import re
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        main = open(os.path.join(here, '07_kernel', S.KF), 'rb').read()
        ovl = S.kfork_build(main.decode('latin1'), 896).encode('latin1')
        self.assertEqual(S.kfork_restore(ovl, main), main)
        o = ovl.split(b'\n')
        J = b'\n'.join
        self.assertEqual([k + 1 for k, l in enumerate(o) if b'plan 896 (' in l], S.KF_POS)
        self.assertEqual(len(o) - 1, 538)
        self.assertEqual(o[:195], main.split(b'\n')[:195])                                                # the notices and all lines before
        self.assertIsNone(S.kfork_restore(J(o[:100] + o[101:]), main))                                     # a line missing
        self.assertIsNone(S.kfork_restore(J(o[:100] + [o[100]] + o[100:]), main))                          # duplicated
        for k in S.KF_POS:                                                                                   # each marked line altered
            bad = list(o); bad[k - 1] = bad[k - 1] + b' '
            self.assertIsNone(S.kfork_restore(J(bad), main), k)
        p = S.KF_POS[3]                                                                                      # the goto #if line (1-based 277)
        bad = o[:p - 2] + o[p - 1:p] + [o[p - 2]] + o[p:]                                                    # the goto group moved by one line
        self.assertIsNone(S.kfork_restore(J(bad), main))
        bad = list(o); bad[300] = bad[300] + b' '                                                           # an unmarked line changed
        self.assertIsNone(S.kfork_restore(J(bad), main))
        bad = list(o); bad[300] = bad[300] + b'\t/* plan 896 (SPARC) */'                                    # an extra marker
        self.assertIsNone(S.kfork_restore(J(bad), main))
        self.assertIsNone(S.kfork_number_back(J(bad)))
        for a_, b_ in ((b'\t\tgoto retry;\n\t}', b'\t\tgoto newpid;\n\t}'),                                 # arm code only
                       (b'\tpp = alloc_posix_proc();\n\treturn (cloneproc(u.u_procp, isvfork, pp));', b'\tpp = (struct posix_proc *)alloc_posix_proc();\n\treturn (cloneproc(u.u_procp, isvfork, pp));')):
            other = ovl.replace(a_, b_, 1)
            self.assertNotEqual(other, ovl)
            self.assertIsNone(S.kfork_restore(other, main))
            self.assertEqual(S.vk_strip(other.decode('latin1').split('\n'), 'sparc', 'plan 896 (SPARC)'), main.decode('latin1').split('\n'))   # dropping the arms still gives 07
        probe = open(os.path.join(here, S.KF_PROBE, S.KF), 'rb').read()
        self.assertEqual(S.kfork_number_back(ovl), probe)
        self.assertEqual(S.kfork_build(main.decode('latin1'), 895).encode('latin1'), probe)
        self.assertIsNone(S.kfork_restore(probe, main))                                                    # the probe form
        self.assertIsNone(S.kfork_number_back(probe))
        other = ovl.replace(b'branches to retry (no', b'branches to retry (none', 1)                         # marker text changed
        self.assertIsNone(S.kfork_restore(other, main))
        self.assertNotEqual(S.kfork_number_back(other), probe)                                             # positions kept, so only != the probe
        with self.assertRaises(AssertionError):                                                             # build anchors changed (and the 07 SHA)
            S.kfork_build(main.decode('latin1').replace('\t\tgoto newpid;', '\t\tgoto  newpid;'), 896)
        self.assertIsNone(S.kfork_restore(ovl, main.replace(b'\n', b'\n ', 1)))                           # 07 changed
        src = open(S.__file__).read()
        allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
        earlier = [x for x in allowed if x < 896]
        self.assertEqual(len(earlier), 32)
        for plan in earlier:                                                                                # every allowed earlier plan
            self.assertEqual(S.overlay_kind(S.KF, False, plan), 'skip', plan)
        self.assertEqual(S.overlay_kind(S.KF, False, 896), 'sparc_c')
        self.assertEqual(len([k for k, v in S.SPARC_C.items() if v <= 896]), 25)                            # plan 899.5: entries up to plan 896, not the whole table

    def test_precheck_896(self):                                 # plan 896: the precheck boundaries, each case written just before it is checked
        import json, hashlib, tempfile, shutil
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        probe_dir = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.KF_PROBE
        try:
            main = open(os.path.join('07_kernel', S.KF), 'rb').read()
            ovl = S.kfork_build(main.decode('latin1'), 896).encode('latin1')
            base = {e[0]: (e[0], e[1], e[2]) for e in json.load(open(S.STAGE_893 + '.manifest.json'))['files']}
            def ent(data, origin=os.path.join('07_kernel/v183.34/sparc', S.KF)):
                os.makedirs(os.path.dirname(os.path.join(d, S.KF)), exist_ok=True)
                with open(os.path.join(d, S.KF), 'wb') as f:
                    f.write(data)
                e = dict(base)
                e[S.KF] = (S.KF, origin, hashlib.sha256(data).hexdigest())
                return e
            def fails(make, text):
                e = make()                                                                                  # written now, checked now
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_896(d, e)
                self.assertIn(text, str(cm.exception), text)
                return [c for c in ('kfork_build', 'frozen plan 895', 'origin') if c in str(cm.exception)]
            self.assertEqual(len(S.precheck_896(d, ent(ovl))), 3)                                            # the good stage
            self.assertEqual(fails(lambda: ent(ovl, origin=os.path.join('07_kernel', S.KF)), 'origin is the SPARC overlay'), ['origin'])   # only the origin item
            def extra():
                e = ent(ovl); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')                                                                      # path set differs
            def other_file():
                e = ent(ovl); k = sorted(x for x in e if x != S.KF)[0]; e[k] = (e[k][0], e[k][1], '0' * 64); return e
            fails(other_file, 'src/')                                                                        # another file differs
            self.assertEqual(fails(lambda: ent(ovl.replace(b'\t\tmpid++;\n\t\tgoto retry;', b'\t\t++mpid;\n\t\tgoto retry;', 1)), 'kfork_build'),
                             ['kfork_build', 'frozen plan 895'])                                            # != build (an arm line changed: the probe differs too)
            r = fails(lambda: ent(open(os.path.join(S.KF_PROBE, S.KF), 'rb').read()), 'kfork_build')        # the probe form
            self.assertIn('frozen plan 895', r)
            r = fails(lambda: ent(ovl.replace(b'branches to retry (no', b'branches to retry (none', 1)), 'kfork_build')   # overlay marker text changed
            self.assertIn('frozen plan 895', r)
            os.makedirs(os.path.dirname(os.path.join(probe_dir, S.KF)))                                       # only the frozen probe side changed
            with open(os.path.join(probe_dir, S.KF), 'wb') as f:
                f.write(open(os.path.join(keep, S.KF), 'rb').read().replace(b'\t\tgoto retry;\n\t}', b'\t\tgoto newpid;\n\t}', 1))
            S.KF_PROBE = probe_dir
            self.assertEqual(fails(lambda: ent(ovl), 'frozen plan 895'), ['frozen plan 895'])
        finally:
            S.KF_PROBE = keep
            shutil.rmtree(d)
            shutil.rmtree(probe_dir)
            os.chdir(cwd)

    def test_lockf_restore(self):                                # plan 899 (D223)
        import re
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        with open(os.path.join(here, '07_kernel', S.LK), 'rb') as f:
            main = f.read()
        ovl = S.lockf_build(main.decode('latin1'), 899).encode('latin1')
        self.assertEqual(S.lockf_restore(ovl, main), main)
        o = ovl.split(b'\n')
        J = b'\n'.join
        self.assertEqual([k + 1 for k, l in enumerate(o) if b'plan 899 (' in l], S.LK_POS)
        self.assertEqual(len(o) - 1, 685)
        self.assertEqual(o[:132], main.split(b'\n')[:132])                                                # the notice and all lines before
        self.assertIsNone(S.lockf_restore(J(o[:100] + o[101:]), main))                                     # a line missing
        self.assertIsNone(S.lockf_restore(J(o[:100] + [o[100]] + o[100:]), main))                          # duplicated
        for k in S.LK_POS:                                                                                   # each marked line altered
            bad = list(o); bad[k - 1] = bad[k - 1] + b' '
            self.assertIsNone(S.lockf_restore(J(bad), main), k)
        p = S.LK_POS[0]
        bad = o[:p - 2] + o[p - 1:p] + [o[p - 2]] + o[p:]                                                    # the group moved by one line
        self.assertIsNone(S.lockf_restore(J(bad), main))
        bad = list(o); bad[300] = bad[300] + b' '                                                           # an unmarked line changed
        self.assertIsNone(S.lockf_restore(J(bad), main))
        bad = list(o); bad[300] = bad[300] + b'\t/* plan 899 (SPARC) */'                                    # an extra marker
        self.assertIsNone(S.lockf_restore(J(bad), main))
        self.assertIsNone(S.lockf_number_back(J(bad)))
        for a_, b_ in ((b'\tnsvp->lf_next = *hp;', b'\tnsvp->lf_next = hp[0];'), (b'\t\tif (vp == svp->lf_vnodep) {', b'\t\tif (svp->lf_vnodep == vp) {')):
            self.assertLess(ovl.index(a_), ovl.index(b'#else\t/* plan 899 (SPARC) */'))                     # first met inside the arm
            other = ovl.replace(a_, b_, 1)
            self.assertNotEqual(other, ovl)
            self.assertIsNone(S.lockf_restore(other, main))
            self.assertEqual(S.vk_strip(other.decode('latin1').split('\n'), 'sparc', 'plan 899 (SPARC)'), main.decode('latin1').split('\n'))
        with open(os.path.join(here, S.LK_PROBE, S.LK), 'rb') as f:
            probe = f.read()
        self.assertEqual(S.lockf_number_back(ovl), probe)
        self.assertEqual(S.lockf_build(main.decode('latin1'), 898).encode('latin1'), probe)
        self.assertIsNone(S.lockf_restore(probe, main))                                                    # the probe form
        self.assertIsNone(S.lockf_number_back(probe))
        other = ovl.replace(b'in its own variable */', b'in its own variable (x) */', 1)                     # marker text changed
        self.assertIsNone(S.lockf_restore(other, main))
        self.assertNotEqual(S.lockf_number_back(other), probe)
        with self.assertRaises(AssertionError):                                                             # build anchors changed (and the 07 SHA)
            S.lockf_build(main.decode('latin1').replace('\t\t\tgoto link;', '\t\t\tgoto  link;'), 899)
        self.assertIsNone(S.lockf_restore(ovl, main.replace(b'\n', b'\n ', 1)))                           # 07 changed
        with open(S.__file__) as f:
            src = f.read()
        allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
        earlier = [x for x in allowed if x < 899]
        self.assertEqual(len(earlier), 33)
        for plan in earlier:
            self.assertEqual(S.overlay_kind(S.LK, False, plan), 'skip', plan)
        self.assertEqual(S.overlay_kind(S.LK, False, 899), 'sparc_c')
        self.assertEqual(len([k for k, v in S.SPARC_C.items() if v <= 899]), 26)

    def test_precheck_899(self):                                 # plan 899: each case written just before it is checked
        import json, hashlib, tempfile, shutil
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        probe_dir = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.LK_PROBE
        try:
            with open(os.path.join('07_kernel', S.LK), 'rb') as f:
                main = f.read()
            ovl = S.lockf_build(main.decode('latin1'), 899).encode('latin1')
            with open(S.STAGE_896 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            def ent(data, origin=os.path.join('07_kernel/v183.34/sparc', S.LK)):
                os.makedirs(os.path.dirname(os.path.join(d, S.LK)), exist_ok=True)
                with open(os.path.join(d, S.LK), 'wb') as f:
                    f.write(data)
                e = dict(base)
                e[S.LK] = (S.LK, origin, hashlib.sha256(data).hexdigest())
                return e
            def fails(make, text):
                e = make()
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_899(d, e)
                self.assertIn(text, str(cm.exception), text)
                return [c for c in ('lockf_build', 'frozen plan 898', 'origin') if c in str(cm.exception)]
            self.assertEqual(len(S.precheck_899(d, ent(ovl))), 3)
            self.assertEqual(fails(lambda: ent(ovl, origin=os.path.join('07_kernel', S.LK)), 'origin is the SPARC overlay'), ['origin'])
            def extra():
                e = ent(ovl); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def other_file():
                e = ent(ovl); k = sorted(x for x in e if x != S.LK)[0]; e[k] = (e[k][0], e[k][1], '0' * 64); return e
            fails(other_file, 'src/')
            self.assertEqual(fails(lambda: ent(ovl.replace(b'\tnsvp->lf_refcnt = 0;', b'\tnsvp->lf_refcnt = 0L;', 1)), 'lockf_build'), ['lockf_build', 'frozen plan 898'])
            with open(os.path.join(S.LK_PROBE, S.LK), 'rb') as f:
                pr = f.read()
            r = fails(lambda: ent(pr), 'lockf_build')
            self.assertIn('frozen plan 898', r)
            r = fails(lambda: ent(ovl.replace(b'in its own variable */', b'in its own variable (x) */', 1)), 'lockf_build')
            self.assertIn('frozen plan 898', r)
            os.makedirs(os.path.dirname(os.path.join(probe_dir, S.LK)))
            with open(os.path.join(probe_dir, S.LK), 'wb') as f:
                f.write(pr.replace(b'\tnsvp->lf_refcnt = 0;', b'\tnsvp->lf_refcnt = 1;', 1))
            S.LK_PROBE = probe_dir
            self.assertEqual(fails(lambda: ent(ovl), 'frozen plan 898'), ['frozen plan 898'])
        finally:
            S.LK_PROBE = keep
            shutil.rmtree(d)
            shutil.rmtree(probe_dir)
            os.chdir(cwd)

    def test_vfs_restore(self):                                  # plan 901 (D224)
        import re
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        with open(os.path.join(here, '07_kernel', S.VF), 'rb') as f:
            main = f.read()
        with open(os.path.join(here, S.VF_NEXTMACH), 'rb') as f:
            nm = f.read()
        ovl = S.vfs_build(main.decode('latin1'), nm.decode('latin1'), 901).encode('latin1')
        self.assertEqual(S.vfs_restore(ovl, main, nm), main)
        o = ovl.split(b'\n')
        J = b'\n'.join
        self.assertEqual([k + 1 for k, l in enumerate(o) if b'plan 901 (' in l], S.VF_POS)
        self.assertEqual(len(o) - 1, 1090)
        self.assertEqual(o[:144], main.split(b'\n')[:144])
        self.assertIsNone(S.vfs_restore(J(o[:100] + o[101:]), main, nm))
        self.assertIsNone(S.vfs_restore(J(o[:100] + [o[100]] + o[100:]), main, nm))
        for k in S.VF_POS:
            bad = list(o); bad[k - 1] = bad[k - 1] + b' '
            self.assertIsNone(S.vfs_restore(J(bad), main, nm), k)
        p = S.VF_POS[0]
        bad = o[:p - 2] + o[p - 1:p] + [o[p - 2]] + o[p:]
        self.assertIsNone(S.vfs_restore(J(bad), main, nm))
        bad = list(o); bad[300] = bad[300] + b' '
        self.assertIsNone(S.vfs_restore(J(bad), main, nm))
        bad = list(o); bad[300] = bad[300] + b'\t/* plan 901 (SPARC) */'
        self.assertIsNone(S.vfs_restore(J(bad), main, nm))
        self.assertIsNone(S.vfs_number_back(J(bad)))
        for a_, b_ in ((b'\t\tif (!(vp->v_flag & VROOT) || !(uap->flags & M_REMOUNT)) {', b'\t\tif (!(vp->v_flag & VROOT) && !(uap->flags & M_REMOUNT)) {'),
                       (b'\t\tif ((vp->v_flag & VROOT) && !(uap->flags & M_REMOUNT)) {', b'\t\tif ((vp->v_flag & VROOT) && (uap->flags & M_REMOUNT)) {')):
            self.assertLess(ovl.index(a_), ovl.index(b'#else\t/* plan 901 (SPARC) */'))                     # first met inside the arm
            other = ovl.replace(a_, b_, 1)
            self.assertNotEqual(other, ovl)
            self.assertIsNone(S.vfs_restore(other, main, nm))
            self.assertEqual(S.vk_strip(other.decode('latin1').split('\n'), 'sparc', 'plan 901 (SPARC)'), main.decode('latin1').split('\n'))
        with open(os.path.join(here, S.VF_PROBE, S.VF), 'rb') as f:
            probe = f.read()
        self.assertEqual(S.vfs_number_back(ovl), probe)
        self.assertEqual(S.vfs_build(main.decode('latin1'), nm.decode('latin1'), 900).encode('latin1'), probe)
        self.assertIsNone(S.vfs_restore(probe, main, nm))
        self.assertIsNone(S.vfs_number_back(probe))
        other = ovl.replace(b'whether the access check is needed */', b'whether the access check is needed (x) */', 1)
        self.assertIsNone(S.vfs_restore(other, main, nm))
        self.assertNotEqual(S.vfs_number_back(other), probe)
        with self.assertRaises(AssertionError):                                                             # build anchors changed (and the 07 SHA)
            S.vfs_build(main.decode('latin1').replace('\t\t} else {\n\t\t\terror = VOP_ACCESS', '\t\t}  else {\n\t\t\terror = VOP_ACCESS'), nm.decode('latin1'), 901)
        with self.assertRaises(AssertionError):                                                             # NeXTMach changed
            S.vfs_build(main.decode('latin1'), nm.decode('latin1').replace('\t\t\tu.u_error = EBUSY;\n\t\t\treturn;\n\t\t}\n\t} else {', '\t\t\tu.u_error = EBUSY;\n\t\t\treturn ;\n\t\t}\n\t} else {', 1), 901)
        self.assertIsNone(S.vfs_restore(ovl, main.replace(b'\n', b'\n ', 1), nm))
        with open(S.__file__) as f:
            src = f.read()
        allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
        earlier = [x for x in allowed if x < 901]
        self.assertEqual(len(earlier), 34)
        for plan in earlier:
            self.assertEqual(S.overlay_kind(S.VF, False, plan), 'skip', plan)
        self.assertEqual(S.overlay_kind(S.VF, False, 901), 'sparc_c')
        self.assertEqual(len([k for k, v in S.SPARC_C.items() if v <= 901]), 27)

    def test_precheck_901(self):                                 # plan 901: each case written just before it is checked
        import json, hashlib, tempfile, shutil
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        probe_dir = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.VF_PROBE
        try:
            with open(os.path.join('07_kernel', S.VF), 'rb') as f:
                main = f.read()
            with open(S.VF_NEXTMACH, 'rb') as f:
                nm = f.read()
            ovl = S.vfs_build(main.decode('latin1'), nm.decode('latin1'), 901).encode('latin1')
            with open(S.STAGE_899 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            def ent(data, origin=os.path.join('07_kernel/v183.34/sparc', S.VF)):
                os.makedirs(os.path.dirname(os.path.join(d, S.VF)), exist_ok=True)
                with open(os.path.join(d, S.VF), 'wb') as f:
                    f.write(data)
                e = dict(base)
                e[S.VF] = (S.VF, origin, hashlib.sha256(data).hexdigest())
                return e
            def fails(make, text):
                e = make()
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_901(d, e)
                self.assertIn(text, str(cm.exception), text)
                return [c for c in ('vfs_build', 'frozen plan 900', 'origin') if c in str(cm.exception)]
            self.assertEqual(len(S.precheck_901(d, ent(ovl))), 3)
            self.assertEqual(fails(lambda: ent(ovl, origin=os.path.join('07_kernel', S.VF)), 'origin is the SPARC overlay'), ['origin'])
            def extra():
                e = ent(ovl); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def other_file():
                e = ent(ovl); k = sorted(x for x in e if x != S.VF)[0]; e[k] = (e[k][0], e[k][1], '0' * 64); return e
            fails(other_file, 'src/')
            arm = b'\t\tif (!(vp->v_flag & VROOT) || !(uap->flags & M_REMOUNT)) {'
            self.assertEqual(fails(lambda: ent(ovl.replace(arm, arm.replace(b' || ', b'||'), 1)), 'vfs_build'), ['vfs_build', 'frozen plan 900'])
            with open(os.path.join(S.VF_PROBE, S.VF), 'rb') as f:
                pr = f.read()
            r = fails(lambda: ent(pr), 'vfs_build')
            self.assertIn('frozen plan 900', r)
            r = fails(lambda: ent(ovl.replace(b'whether the access check is needed */', b'whether the access check is needed (x) */', 1)), 'vfs_build')
            self.assertIn('frozen plan 900', r)
            os.makedirs(os.path.dirname(os.path.join(probe_dir, S.VF)))
            with open(os.path.join(probe_dir, S.VF), 'wb') as f:
                f.write(pr.replace(arm, arm.replace(b' || ', b' && '), 1))
            S.VF_PROBE = probe_dir
            self.assertEqual(fails(lambda: ent(ovl), 'frozen plan 900'), ['frozen plan 900'])
        finally:
            S.VF_PROBE = keep
            shutil.rmtree(d)
            shutil.rmtree(probe_dir)
            os.chdir(cwd)

    def test_mloader_restore(self):                              # plan 904 (D225)
        import re
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        with open(os.path.join(here, '07_kernel', S.ML), 'rb') as f:
            main = f.read()
        ovl = S.ml_build(main.decode('latin1'), 904).encode('latin1')
        self.assertEqual(S.ml_restore(ovl, main), main)
        o = ovl.split(b'\n')
        J = b'\n'.join
        M = main.split(b'\n')
        self.assertEqual([k + 1 for k, l in enumerate(o) if b'plan 904 (' in l], S.ML_POS)
        self.assertEqual(len(o) - 1, 801)
        self.assertEqual(o[:724], M[:724])
        self.assertEqual(o[724:727], [b'#if\tsparc\t/* plan 904 (SPARC): the SPARC original initializes error (clr %l1) */', b'\terror = LOAD_SUCCESS;',
                                      b'#endif\t/* plan 904 (SPARC) */'])
        self.assertEqual(o[796:], M[778:])
        self.assertEqual(o[783], b'#else\t/* plan 904 (SPARC) */')
        self.assertEqual(o[784:795], M[767:778])                                                           # the 07 lines under #else
        self.assertIsNone(S.ml_restore(J(o[:100] + o[101:]), main))
        self.assertIsNone(S.ml_restore(J(o[:100] + [o[100]] + o[100:]), main))
        for k in S.ML_POS:
            bad = list(o); bad[k - 1] = bad[k - 1] + b' '
            self.assertIsNone(S.ml_restore(J(bad), main), k)
            self.assertIsNone(S.ml_sparc_view(J(bad)), k)
        bad = list(o); bad[300] = bad[300] + b' '
        self.assertIsNone(S.ml_restore(J(bad), main))
        bad = list(o); bad[300] = bad[300] + b'\t/* plan 904 (SPARC) */'                                    # an extra marker
        self.assertIsNone(S.ml_restore(J(bad), main))
        self.assertIsNone(S.ml_sparc_view(J(bad)))
        for drop in (726, 783):                                                                             # a directive line lost (1-based 727 / 784)
            self.assertIsNone(S.ml_restore(J(o[:drop] + o[drop + 1:]), main))
            self.assertIsNone(S.ml_sparc_view(J(o[:drop] + o[drop + 1:])))
        bad = o[:770] + [b'#if\tsparc'] + o[770:]                                                             # an unmarked directive added
        self.assertIsNone(S.ml_restore(J(bad), main))
        self.assertIsNone(S.ml_sparc_view(J(bad)))
        arm = b'\t\treturn(error);\n\t} else {'
        self.assertLess(ovl.index(arm), ovl.index(b'#else\t/* plan 904 (SPARC) */'))                         # first met inside the arm
        other = ovl.replace(arm, b'\t\treturn(LOAD_SUCCESS);\n\t} else {', 1)
        self.assertNotEqual(other, ovl)
        self.assertIsNone(S.ml_restore(other, main))
        self.assertEqual(S.vk_strip(other.decode('latin1').split('\n'), 'sparc', 'plan 904 (SPARC)'), main.decode('latin1').split('\n'))
        els = b'\t*vpp = vp;\n\treturn(LOAD_SUCCESS);'
        self.assertGreater(ovl.index(els), ovl.index(b'#else\t/* plan 904 (SPARC) */'))                      # the #else side
        other = ovl.replace(els, b'\t*vpp = vp;\n\treturn(error);', 1)
        self.assertIsNone(S.ml_restore(other, main))
        self.assertEqual(S.ml_sparc_view(other), S.ml_sparc_view(ovl))                                      # the view does not see the #else side
        with open(os.path.join(here, S.ML_PROBE, S.ML), 'rb') as f:
            probe = f.read()
        self.assertEqual(S.ml_sparc_view(ovl), probe)
        self.assertNotEqual(S.ml_sparc_view(ovl), probe.replace(b'\t\treturn(error);', b'\t\treturn (error);', 1))
        self.assertIsNone(S.ml_restore(probe, main))
        self.assertIsNone(S.ml_sparc_view(probe))
        self.assertIsNone(S.ml_sparc_view(S.ml_build(main.decode('latin1'), 903).encode('latin1')))
        other = ovl.replace(b'initializes error (clr %l1) */', b'initializes error (clr %l2) */', 1)
        self.assertIsNone(S.ml_restore(other, main))
        self.assertIsNone(S.ml_sparc_view(other))
        with self.assertRaises(AssertionError):                                                             # build anchors changed (and the 07 SHA)
            S.ml_build(main.decode('latin1').replace('\treturn(LOAD_SUCCESS);\n\nbad:', '\treturn (LOAD_SUCCESS);\n\nbad:'), 904)
        self.assertIsNone(S.ml_restore(ovl, main.replace(b'\n', b'\n ', 1)))
        with open(S.__file__) as f:
            src = f.read()
        allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
        earlier = [x for x in allowed if x < 904]
        self.assertEqual(len(earlier), 35)
        for plan in earlier:
            self.assertEqual(S.overlay_kind(S.ML, False, plan), 'skip', plan)
        self.assertEqual(S.overlay_kind(S.ML, False, 904), 'sparc_c')
        self.assertEqual(len([k for k, v in S.SPARC_C.items() if v <= 904]), 28)

    def test_precheck_904(self):                                 # plan 904: each case written just before it is checked
        import json, hashlib, tempfile, shutil
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        probe_dir = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.ML_PROBE
        try:
            with open(os.path.join('07_kernel', S.ML), 'rb') as f:
                main = f.read()
            ovl = S.ml_build(main.decode('latin1'), 904).encode('latin1')
            with open(S.STAGE_901 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            def ent(data, origin=os.path.join('07_kernel/v183.34/sparc', S.ML)):
                os.makedirs(os.path.dirname(os.path.join(d, S.ML)), exist_ok=True)
                with open(os.path.join(d, S.ML), 'wb') as f:
                    f.write(data)
                e = dict(base)
                e[S.ML] = (S.ML, origin, hashlib.sha256(data).hexdigest())
                return e
            def fails(make, text):
                e = make()
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_904(d, e)
                self.assertIn(text, str(cm.exception), text)
                return [c for c in ('ml_build', 'frozen plan 903', 'origin') if c in str(cm.exception)]
            self.assertEqual(len(S.precheck_904(d, ent(ovl))), 3)
            self.assertEqual(fails(lambda: ent(ovl, origin=os.path.join('07_kernel', S.ML)), 'origin is the SPARC overlay'), ['origin'])
            def extra():
                e = ent(ovl); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def other_file():
                e = ent(ovl); k = sorted(x for x in e if x != S.ML)[0]; e[k] = (e[k][0], e[k][1], '0' * 64); return e
            fails(other_file, 'src/')
            self.assertEqual(fails(lambda: ent(ovl.replace(b'\t\treturn(error);', b'\t\treturn (error);', 1)), 'ml_build'), ['ml_build', 'frozen plan 903'])
            els = b'\t*vpp = vp;\n\treturn(LOAD_SUCCESS);'
            self.assertEqual(fails(lambda: ent(ovl.replace(els, b'\t*vpp = vp;\n\treturn(error);', 1)), 'ml_build'), ['ml_build'])   # #else side: the view still holds
            with open(os.path.join(S.ML_PROBE, S.ML), 'rb') as f:
                pr = f.read()
            r = fails(lambda: ent(pr), 'ml_build')
            self.assertIn('frozen plan 903', r)
            os.makedirs(os.path.dirname(os.path.join(probe_dir, S.ML)))
            with open(os.path.join(probe_dir, S.ML), 'wb') as f:
                f.write(pr.replace(b'\t\treturn(error);', b'\t\treturn (error);', 1))
            S.ML_PROBE = probe_dir
            self.assertEqual(fails(lambda: ent(ovl), 'frozen plan 903'), ['frozen plan 903'])
        finally:
            S.ML_PROBE = keep
            shutil.rmtree(d)
            shutil.rmtree(probe_dir)
            os.chdir(cwd)

    def test_kmsg_restore(self):                                 # plan 906 (D226)
        import re
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        with open(os.path.join(here, '07_kernel', S.KM), 'rb') as f:
            main = f.read()
        ovl = S.km_build(main.decode('latin1'), 906).encode('latin1')
        self.assertEqual(S.km_restore(ovl, main), main)
        o = ovl.split(b'\n')
        J = b'\n'.join
        M = main.split(b'\n')
        self.assertEqual([k + 1 for k, l in enumerate(o) if b'plan 906 (' in l], S.KM_POS)
        self.assertEqual(len(o) - 1, 3668)
        self.assertEqual(o[:1434], M[:1434])
        self.assertEqual(o[1434:1441], [b'#if\tsparc\t/* plan 906 (SPARC): D226 candidate (plan 905 e01): the Mach4 use_page_lists / steal_pages lines kept (dead with MACH_OLD_VM_COPY 1) */',
                                        b'\tboolean_t use_page_lists, steal_pages;', b'#else\t/* plan 906 (SPARC) */'] + M[1434:1437] + [b'#endif\t/* plan 906 (SPARC) */'])
        self.assertEqual(o[1457:1463], [b'#else\t/* plan 906 (SPARC) */'] + M[1450:1454] + [b'#endif\t/* plan 906 (SPARC) */'])
        self.assertEqual(o[1463:], M[1454:])
        self.assertIsNone(S.km_restore(J(o[:100] + o[101:]), main))
        self.assertIsNone(S.km_restore(J(o[:100] + [o[100]] + o[100:]), main))
        for k in S.KM_POS:
            bad = list(o); bad[k - 1] = bad[k - 1] + b' '
            self.assertIsNone(S.km_restore(J(bad), main), k)
            self.assertIsNone(S.km_sparc_view(J(bad)), k)
        bad = list(o); bad[300] = bad[300] + b' '
        self.assertIsNone(S.km_restore(J(bad), main))
        bad = list(o); bad[300] = bad[300] + b'\t/* plan 906 (SPARC) */'                                    # an extra marker
        self.assertIsNone(S.km_restore(J(bad), main))
        self.assertIsNone(S.km_sparc_view(J(bad)))
        for drop in (1436, 1440, 1457):                                                                     # a directive line lost (1-based 1437 / 1441 / 1458)
            self.assertIsNone(S.km_restore(J(o[:drop] + o[drop + 1:]), main))
            self.assertIsNone(S.km_sparc_view(J(o[:drop] + o[drop + 1:])))
        bad = o[:1450] + [b'#if\tsparc'] + o[1450:]                                                           # an unmarked directive added
        self.assertIsNone(S.km_restore(J(bad), main))
        self.assertIsNone(S.km_sparc_view(J(bad)))
        arm = b'\tboolean_t use_page_lists, steal_pages;\n#else'
        self.assertEqual(ovl.count(arm), 1)                                                                  # the arm line (before its #else)
        other = ovl.replace(arm, b'\tboolean_t use_page_lists,steal_pages;\n#else', 1)
        self.assertIsNone(S.km_restore(other, main))
        self.assertNotEqual(S.km_sparc_view(other), S.km_sparc_view(ovl))
        self.assertEqual(S.vk_strip(other.decode('latin1').split('\n'), 'sparc', 'plan 906 (SPARC)'), main.decode('latin1').split('\n'))
        els = b'\tsteal_pages = ipc_kobject_vm_page_steal(ip_kotype((ipc_port_t)dest));\n#endif\n#endif'
        self.assertEqual(ovl.count(els), 1)                                                                  # the #else side (07 lines)
        other = ovl.replace(els, b'\tsteal_pages = ipc_kobject_vm_page_steal(ip_kotype((ipc_port_t) dest));\n#endif\n#endif', 1)
        self.assertIsNone(S.km_restore(other, main))
        self.assertEqual(S.km_sparc_view(other), S.km_sparc_view(ovl))                                      # the view does not see the #else side
        with open(os.path.join(here, S.KM_PROBE, S.KM), 'rb') as f:
            probe = f.read()
        self.assertEqual(S.km_sparc_view(ovl), probe)
        self.assertNotEqual(S.km_sparc_view(ovl), probe.replace(S.KM_UL.encode('latin1'), S.KM_UL.encode('latin1') + b' ', 1))
        self.assertIsNone(S.km_restore(probe, main))
        self.assertIsNone(S.km_sparc_view(probe))
        self.assertIsNone(S.km_sparc_view(S.km_build(main.decode('latin1'), 905).encode('latin1')))
        other = ovl.replace(b'(dead with MACH_OLD_VM_COPY 1) */', b'(dead with MACH_OLD_VM_COPY) */', 1)
        self.assertIsNone(S.km_restore(other, main))
        self.assertIsNone(S.km_sparc_view(other))
        with self.assertRaises(AssertionError):                                                             # build anchors changed (and the 07 SHA)
            S.km_build(main.decode('latin1').replace('\tboolean_t complex;\n#if', '\tboolean_t  complex;\n#if', 1), 906)
        self.assertIsNone(S.km_restore(ovl, main.replace(b'\n', b'\n ', 1)))
        with open(S.__file__) as f:
            src = f.read()
        allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
        earlier = [x for x in allowed if x < 906]
        self.assertEqual(len(earlier), 36)
        for plan in earlier:
            self.assertEqual(S.overlay_kind(S.KM, False, plan), 'skip', plan)
        self.assertEqual(S.overlay_kind(S.KM, False, 906), 'sparc_c')
        self.assertEqual(len([k for k, v in S.SPARC_C.items() if v <= 906]), 29)

    def test_precheck_906(self):                                 # plan 906: each case written just before it is checked
        import json, hashlib, tempfile, shutil
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        probe_dir = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.KM_PROBE
        try:
            with open(os.path.join('07_kernel', S.KM), 'rb') as f:
                main = f.read()
            ovl = S.km_build(main.decode('latin1'), 906).encode('latin1')
            with open(S.STAGE_904 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            def ent(data, origin=os.path.join('07_kernel/v183.34/sparc', S.KM)):
                os.makedirs(os.path.dirname(os.path.join(d, S.KM)), exist_ok=True)
                with open(os.path.join(d, S.KM), 'wb') as f:
                    f.write(data)
                e = dict(base)
                e[S.KM] = (S.KM, origin, hashlib.sha256(data).hexdigest())
                return e
            def fails(make, text):
                e = make()
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_906(d, e)
                self.assertIn(text, str(cm.exception), text)
                return [c for c in ('km_build', 'frozen plan 905', 'origin') if c in str(cm.exception)]
            self.assertEqual(len(S.precheck_906(d, ent(ovl))), 3)
            self.assertEqual(fails(lambda: ent(ovl, origin=os.path.join('07_kernel', S.KM)), 'origin is the SPARC overlay'), ['origin'])
            def extra():
                e = ent(ovl); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def other_file():
                e = ent(ovl); k = sorted(x for x in e if x != S.KM)[0]; e[k] = (e[k][0], e[k][1], '0' * 64); return e
            fails(other_file, 'src/')
            arm = b'\tboolean_t use_page_lists, steal_pages;\n#else'
            self.assertEqual(fails(lambda: ent(ovl.replace(arm, b'\tboolean_t use_page_lists,steal_pages;\n#else', 1)), 'km_build'), ['km_build', 'frozen plan 905'])
            els = b'\tsteal_pages = ipc_kobject_vm_page_steal(ip_kotype((ipc_port_t)dest));\n#endif\n#endif'
            self.assertEqual(fails(lambda: ent(ovl.replace(els, b'\tsteal_pages = ipc_kobject_vm_page_steal(ip_kotype((ipc_port_t) dest));\n#endif\n#endif', 1)), 'km_build'), ['km_build'])
            with open(os.path.join(S.KM_PROBE, S.KM), 'rb') as f:
                pr = f.read()
            r = fails(lambda: ent(pr), 'km_build')
            self.assertIn('frozen plan 905', r)
            os.makedirs(os.path.dirname(os.path.join(probe_dir, S.KM)))
            with open(os.path.join(probe_dir, S.KM), 'wb') as f:
                f.write(pr.replace(S.KM_UL.encode('latin1'), S.KM_UL.encode('latin1') + b' ', 1))
            S.KM_PROBE = probe_dir
            self.assertEqual(fails(lambda: ent(ovl), 'frozen plan 905'), ['frozen plan 905'])
        finally:
            S.KM_PROBE = keep
            shutil.rmtree(d)
            shutil.rmtree(probe_dir)
            os.chdir(cwd)

    def test_kexit_restore(self):                                # plan 908 (D227)
        import re
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        with open(os.path.join(here, S.KE_COMMON), 'rb') as f:
            common = f.read()
        ovl = S.ke_build(common.decode('latin1'), 908).encode('latin1')
        self.assertEqual(S.ke_restore(ovl, common), common)
        o = ovl.split(b'\n')
        J = b'\n'.join
        C = common.split(b'\n')
        self.assertEqual([k + 1 for k, l in enumerate(o) if b'plan 908 (' in l], S.KE_POS)
        self.assertEqual(len(o) - 1, 760)
        self.assertEqual(o[:615], C[:615])
        self.assertEqual(o[615:621], [b'#if\tsparc\t/* plan 908 (SPARC): D227 candidate (plan 907 f01): f declared register */', b'\tregister int f;', b'\tint status;',
                                      b'#else\t/* plan 908 (SPARC) */', b'\tint f, status;', b'#endif\t/* plan 908 (SPARC) */'])
        self.assertEqual(o[621:], C[616:])
        self.assertIsNone(S.ke_restore(J(o[:100] + o[101:]), common))
        self.assertIsNone(S.ke_restore(J(o[:100] + [o[100]] + o[100:]), common))
        for k in S.KE_POS:
            bad = list(o); bad[k - 1] = bad[k - 1] + b' '
            self.assertIsNone(S.ke_restore(J(bad), common), k)
            self.assertIsNone(S.ke_sparc_view(J(bad)), k)
        bad = list(o); bad[300] = bad[300] + b'\t/* plan 908 (SPARC) */'
        self.assertIsNone(S.ke_restore(J(bad), common))
        self.assertIsNone(S.ke_sparc_view(J(bad)))
        for drop in (618, 620):                                                                             # a directive line lost (1-based 619 / 621)
            self.assertIsNone(S.ke_restore(J(o[:drop] + o[drop + 1:]), common))
            self.assertIsNone(S.ke_sparc_view(J(o[:drop] + o[drop + 1:])))
        bad = o[:600] + [b'#if\tsparc'] + o[600:]
        self.assertIsNone(S.ke_restore(J(bad), common))
        self.assertIsNone(S.ke_sparc_view(J(bad)))
        other = ovl.replace(b'\tregister int f;\n', b'\tregister int  f;\n', 1)                                # the arm
        self.assertIsNone(S.ke_restore(other, common))
        self.assertNotEqual(S.ke_sparc_view(other), S.ke_sparc_view(ovl))
        self.assertEqual(S.vk_strip(other.decode('latin1').split('\n'), 'sparc', 'plan 908 (SPARC)'), common.decode('latin1').split('\n'))
        els = b'#else\t/* plan 908 (SPARC) */\n\tint f, status;'
        self.assertEqual(ovl.count(els), 1)
        other = ovl.replace(els, b'#else\t/* plan 908 (SPARC) */\n\tint f,status;', 1)                             # the #else side
        self.assertIsNone(S.ke_restore(other, common))
        self.assertEqual(S.ke_sparc_view(other), S.ke_sparc_view(ovl))
        with open(os.path.join(here, S.KE_PROBE, S.KE), 'rb') as f:
            probe = f.read()
        self.assertEqual(S.ke_sparc_view(ovl), S.ke_probe_split(probe))
        self.assertIsNone(S.ke_probe_split(probe.replace(b'\tregister int f; int status;', b'\tregister int f;  int status;', 1)))
        self.assertIsNone(S.ke_probe_split(common))
        self.assertIn(b'#if\t!m68k && !sparc', S.ke_sparc_view(ovl))                                         # the plan 822 line stays
        self.assertIsNone(S.ke_restore(probe, common))
        self.assertIsNone(S.ke_sparc_view(probe))
        self.assertIsNone(S.ke_sparc_view(S.ke_build(common.decode('latin1'), 907).encode('latin1')))
        with self.assertRaises(AssertionError):                                                             # the common file changed (and its SHA)
            S.ke_build(common.decode('latin1').replace('\tint f, status;', '\tint  f, status;', 1), 908)
        with self.assertRaises(AssertionError):                                                             # the 07 main file is not the base
            with open(os.path.join(here, '07_kernel', S.KE), 'rb') as f:
                S.ke_build(f.read().decode('latin1'), 908)
        with open(S.__file__) as f:
            src = f.read()
        allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
        earlier = [x for x in allowed if x < 908]
        self.assertEqual(len(earlier), 37)
        for plan in earlier:
            self.assertEqual(S.overlay_kind(S.KE, False, plan), 'skip', plan)
        self.assertEqual(S.overlay_kind(S.KE, False, 908), 'sparc_c')
        self.assertEqual(len([k for k, v in S.SPARC_C.items() if v <= 908]), 30)

    def test_precheck_908(self):                                 # plan 908: each case written just before it is checked
        import json, hashlib, tempfile, shutil
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        probe_dir = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.KE_PROBE
        try:
            with open(S.KE_COMMON, 'rb') as f:
                common = f.read()
            ovl = S.ke_build(common.decode('latin1'), 908).encode('latin1')
            with open(S.STAGE_906 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            def ent(data, origin=os.path.join('07_kernel/v183.34/sparc', S.KE)):
                os.makedirs(os.path.dirname(os.path.join(d, S.KE)), exist_ok=True)
                with open(os.path.join(d, S.KE), 'wb') as f:
                    f.write(data)
                e = dict(base)
                e[S.KE] = (S.KE, origin, hashlib.sha256(data).hexdigest())
                return e
            def fails(make, text):
                e = make()
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_908(d, e)
                self.assertIn(text, str(cm.exception), text)
                return [c for c in ('ke_build', 'frozen plan 907', 'origin') if c in str(cm.exception)]
            self.assertEqual(len(S.precheck_908(d, ent(ovl))), 3)
            self.assertEqual(fails(lambda: ent(ovl, origin=S.KE_COMMON), 'origin is the SPARC overlay'), ['origin'])
            def extra():
                e = ent(ovl); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def other_file():
                e = ent(ovl); k = sorted(x for x in e if x != S.KE)[0]; e[k] = (e[k][0], e[k][1], '0' * 64); return e
            fails(other_file, 'src/')
            self.assertEqual(fails(lambda: ent(ovl.replace(b'\tregister int f;\n', b'\tregister int  f;\n', 1)), 'ke_build'), ['ke_build', 'frozen plan 907'])
            els = b'#else\t/* plan 908 (SPARC) */\n\tint f, status;'
            self.assertEqual(fails(lambda: ent(ovl.replace(els, b'#else\t/* plan 908 (SPARC) */\n\tint f,status;', 1)), 'ke_build'), ['ke_build'])
            with open(os.path.join(S.KE_PROBE, S.KE), 'rb') as f:
                pr = f.read()
            r = fails(lambda: ent(pr), 'ke_build')
            self.assertIn('frozen plan 907', r)
            os.makedirs(os.path.dirname(os.path.join(probe_dir, S.KE)))
            with open(os.path.join(probe_dir, S.KE), 'wb') as f:
                f.write(pr.replace(b'\tif (f == 0) {', b'\tif (f == 0)  {', 1))
            S.KE_PROBE = probe_dir
            self.assertEqual(fails(lambda: ent(ovl), 'frozen plan 907'), ['frozen plan 907'])
        finally:
            S.KE_PROBE = keep
            shutil.rmtree(d)
            shutil.rmtree(probe_dir)
            os.chdir(cwd)

    def test_dlabel_restore(self):                               # plan 910 (D228)
        import re
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        with open(os.path.join(here, '07_kernel', S.DL), 'rb') as f:
            main = f.read()
        ovl = S.dl_build(main.decode('latin1'), 910).encode('latin1')
        self.assertEqual(S.dl_restore(ovl, main), main)
        o = ovl.split(b'\n')
        J = b'\n'.join
        M = main.split(b'\n')
        self.assertEqual([k + 1 for k, l in enumerate(o) if b'plan 910 (' in l], S.DL_POS)
        self.assertEqual(len(o) - 1, 272)
        self.assertEqual(o[:10], M[:10])
        self.assertEqual(o[10:17], [x.encode('latin1') for x in S.dl_head(910)])
        self.assertIn(b'driverkit-1/libDriver/ppc/disk_label.c', J(o[10:17]))
        self.assertEqual(o[17:29], M[10:22])
        self.assertEqual(o[62:91], [b'#else\t/* plan 910 (SPARC) */'] + M[22:50])
        self.assertEqual(o[92:], M[50:])
        self.assertIsNone(S.dl_restore(J(o[:100] + o[101:]), main))
        self.assertIsNone(S.dl_restore(J(o[:100] + [o[100]] + o[100:]), main))
        for k in S.DL_POS:
            bad = list(o); bad[k - 1] = bad[k - 1] + b' '
            self.assertIsNone(S.dl_restore(J(bad), main), k)
            self.assertIsNone(S.dl_number_back(J(bad)), k)
        bad = list(o); bad[150] = bad[150] + b'\t/* plan 910 (SPARC) */'                                     # an extra marker
        self.assertIsNone(S.dl_restore(J(bad), main))
        self.assertIsNone(S.dl_number_back(J(bad)))
        bad = list(o); bad[13] = bad[13].replace(b'ppc', b'i386')                                             # the head note changed
        self.assertIsNone(S.dl_restore(J(bad), main))
        self.assertIsNone(S.dl_number_back(J(bad)))
        bad = list(o); bad[150] = bad[150] + b' /* plan 909 */'                                               # plan 909 text outside the head
        self.assertIsNone(S.dl_number_back(J(bad)))
        self.assertIn(b'plan 909', J(o[10:17]))                                                               # the valid head mentions plan 909
        with open(os.path.join(here, S.DL_PROBE, S.DL), 'rb') as f:
            probe = f.read()
        self.assertEqual(S.dl_number_back(ovl), probe)
        arm = b'\tdest[3] = src[3];\n}\n\nstatic __inline__ void put_char'
        self.assertEqual(ovl.count(arm), 1)
        other = ovl.replace(arm, b'\tdest[3] = src[2];\n}\n\nstatic __inline__ void put_char', 1)          # a helper change the strip does not see
        self.assertIsNone(S.dl_restore(other, main))
        self.assertEqual(S.vk_strip(other.decode('latin1').split('\n'), 'sparc', 'plan 910 (SPARC)'), main.decode('latin1').split('\n'))
        self.assertNotEqual(S.dl_number_back(other), probe)
        self.assertIsNone(S.dl_restore(probe, main))
        self.assertIsNone(S.dl_number_back(probe))
        with self.assertRaises(AssertionError):                                                             # build anchors changed (and the 07 SHA)
            S.dl_build(main.decode('latin1').replace('\t*dest = *src;', '\t*dest = * src;', 1), 910)
        with open(S.__file__) as f:
            src = f.read()
        allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
        earlier = [x for x in allowed if x < 910]
        self.assertEqual(len(earlier), 38)
        for plan in earlier:
            self.assertEqual(S.overlay_kind(S.DL, False, plan), 'skip', plan)
        self.assertEqual(S.overlay_kind(S.DL, False, 910), 'sparc_c')
        self.assertEqual(len([k for k, v in S.SPARC_C.items() if v <= 910]), 31)

    def test_precheck_910(self):                                 # plan 910: each case written just before it is checked
        import json, hashlib, tempfile, shutil
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        probe_dir = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.DL_PROBE
        try:
            with open(os.path.join('07_kernel', S.DL), 'rb') as f:
                main = f.read()
            ovl = S.dl_build(main.decode('latin1'), 910).encode('latin1')
            with open(S.STAGE_908 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            def ent(data, origin=os.path.join('07_kernel/v183.34/sparc', S.DL)):
                os.makedirs(os.path.dirname(os.path.join(d, S.DL)), exist_ok=True)
                with open(os.path.join(d, S.DL), 'wb') as f:
                    f.write(data)
                e = dict(base)
                e[S.DL] = (S.DL, origin, hashlib.sha256(data).hexdigest())
                return e
            def fails(make, text):
                e = make()
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_910(d, e)
                self.assertIn(text, str(cm.exception), text)
                return [c for c in ('dl_build', 'frozen plan 909', 'origin') if c in str(cm.exception)]
            self.assertEqual(len(S.precheck_910(d, ent(ovl))), 3)
            self.assertEqual(fails(lambda: ent(ovl, origin=os.path.join('07_kernel', S.DL)), 'origin is the SPARC overlay'), ['origin'])
            def extra():
                e = ent(ovl); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def other_file():
                e = ent(ovl); k = sorted(x for x in e if x != S.DL)[0]; e[k] = (e[k][0], e[k][1], '0' * 64); return e
            fails(other_file, 'src/')
            arm = b'\tdest[3] = src[3];\n}\n\nstatic __inline__ void put_char'
            self.assertEqual(fails(lambda: ent(ovl.replace(arm, b'\tdest[3] = src[2];\n}\n\nstatic __inline__ void put_char', 1)), 'dl_build'), ['dl_build', 'frozen plan 909'])
            with open(os.path.join(S.DL_PROBE, S.DL), 'rb') as f:
                pr = f.read()
            r = fails(lambda: ent(pr), 'dl_build')
            self.assertIn('frozen plan 909', r)
            os.makedirs(os.path.dirname(os.path.join(probe_dir, S.DL)))
            with open(os.path.join(probe_dir, S.DL), 'wb') as f:
                f.write(pr.replace(b'\t*dest = *src;', b'\t*dest = * src;', 1))
            S.DL_PROBE = probe_dir
            self.assertEqual(fails(lambda: ent(ovl), 'frozen plan 909'), ['frozen plan 909'])
        finally:
            S.DL_PROBE = keep
            shutil.rmtree(d)
            shutil.rmtree(probe_dir)
            os.chdir(cwd)

    def test_vtrip_restore(self):                                # plan 912 (D229)
        import re
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        with open(os.path.join(here, '07_kernel', S.VT), 'rb') as f:
            main = f.read()
        ovl = S.vt_build(main.decode('latin1'), 912).encode('latin1')
        self.assertEqual(S.vt_restore(ovl, main), main)
        o = ovl.split(b'\n')
        J = b'\n'.join
        M = main.split(b'\n')
        self.assertEqual([k + 1 for k, l in enumerate(o) if b'plan 912 (' in l], S.VT_POS)
        self.assertEqual(len(o) - 1, 488)
        self.assertEqual(o[:161], M[:161])
        self.assertEqual(o[162:214], M[287:339])                                                              # the moved definitions
        self.assertEqual(o[299], b'\tif (unit != vp->vunit) {')
        self.assertEqual(o[308:312], [b'\tif (vp->vmtu)', b'\t\tvmtu = vp->vmtu;', b'\telse', b'\t\tvmtu = vtrip_mtu;'])
        self.assertEqual(o[354:407], M[286:339])                                                              # the old place under #else
        self.assertEqual(o[408:], M[339:])
        self.assertEqual(S.vk_strip(ovl.decode('latin1').split('\n'), 'sparc', 'plan 912 (SPARC)'), main.decode('latin1').split('\n'))
        self.assertIsNone(S.vt_restore(J(o[:100] + o[101:]), main))
        self.assertIsNone(S.vt_restore(J(o[:100] + [o[100]] + o[100:]), main))
        for k in S.VT_POS:
            bad = list(o); bad[k - 1] = bad[k - 1] + b' '                                                    # marker whitespace
            self.assertIsNone(S.vt_restore(J(bad), main), k)
            self.assertIsNone(S.vt_number_back(J(bad)), k)
        bad = list(o); bad[300] = bad[300].replace(b'#else', b'#elif 0')                                       # a directive changed
        self.assertIsNone(S.vt_number_back(J(bad)))
        bad = list(o); bad[150] = bad[150] + b'\t/* plan 912 (SPARC) */'                                     # an extra marker
        self.assertIsNone(S.vt_restore(J(bad), main))
        self.assertIsNone(S.vt_number_back(J(bad)))
        self.assertIsNone(S.vt_number_back(J(o[:352] + o[353:])))                                            # a marker missing
        bad = list(o); bad[150] = bad[150] + b' /* plan 911 */'                                               # plan 911 text
        self.assertIsNone(S.vt_number_back(J(bad)))
        with open(os.path.join(here, S.VT_PROBE, S.VT), 'rb') as f:
            probe = f.read()
        self.assertEqual(S.vt_number_back(ovl), probe)
        arm = b'\t\tvmtu = vtrip_mtu;\n#else'
        self.assertEqual(ovl.count(arm), 1)
        other = ovl.replace(arm, b'\t\tvmtu = 8100;\n#else', 1)                                               # an arm change the strip does not see
        self.assertIsNone(S.vt_restore(other, main))
        self.assertEqual(S.vk_strip(other.decode('latin1').split('\n'), 'sparc', 'plan 912 (SPARC)'), main.decode('latin1').split('\n'))
        self.assertNotEqual(S.vt_number_back(other), probe)
        self.assertIsNone(S.vt_restore(probe, main))
        self.assertIsNone(S.vt_number_back(probe))
        with self.assertRaises(AssertionError):                                                             # build anchors changed (and the 07 SHA)
            S.vt_build(main.decode('latin1').replace('vtrip_getbuf(\n', 'vtrip_getbuf (\n', 1), 912)
        with open(S.__file__) as f:
            src = f.read()
        allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
        earlier = [x for x in allowed if x < 912]
        self.assertEqual(len(earlier), 39)
        for plan in earlier:
            self.assertEqual(S.overlay_kind(S.VT, False, plan), 'skip', plan)
        self.assertEqual(S.overlay_kind(S.VT, False, 912), 'sparc_c')
        self.assertEqual(len([k for k, v in S.SPARC_C.items() if v <= 912]), 32)

    def test_precheck_912(self):                                 # plan 912: each case written just before it is checked
        import json, hashlib, tempfile, shutil
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        probe_dir = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.VT_PROBE
        try:
            with open(os.path.join('07_kernel', S.VT), 'rb') as f:
                main = f.read()
            ovl = S.vt_build(main.decode('latin1'), 912).encode('latin1')
            with open(S.STAGE_910 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            def ent(data, origin=os.path.join('07_kernel/v183.34/sparc', S.VT)):
                os.makedirs(os.path.dirname(os.path.join(d, S.VT)), exist_ok=True)
                with open(os.path.join(d, S.VT), 'wb') as f:
                    f.write(data)
                e = dict(base)
                e[S.VT] = (S.VT, origin, hashlib.sha256(data).hexdigest())
                return e
            def fails(make, text):
                e = make()
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_912(d, e)
                self.assertIn(text, str(cm.exception), text)
                return [c for c in ('vt_build', 'frozen plan 911', 'origin') if c in str(cm.exception)]
            self.assertEqual(len(S.precheck_912(d, ent(ovl))), 3)
            self.assertEqual(fails(lambda: ent(ovl, origin=os.path.join('07_kernel', S.VT)), 'origin is the SPARC overlay'), ['origin'])
            def extra():
                e = ent(ovl); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def other_file():
                e = ent(ovl); k = sorted(x for x in e if x != S.VT)[0]; e[k] = (e[k][0], e[k][1], '0' * 64); return e
            fails(other_file, 'src/')
            arm = b'\t\tvmtu = vtrip_mtu;\n#else'
            self.assertEqual(fails(lambda: ent(ovl.replace(arm, b'\t\tvmtu = 8100;\n#else', 1)), 'vt_build'), ['vt_build', 'frozen plan 911'])
            with open(os.path.join(S.VT_PROBE, S.VT), 'rb') as f:
                pr = f.read()
            r = fails(lambda: ent(pr), 'vt_build')
            self.assertIn('frozen plan 911', r)
            os.makedirs(os.path.dirname(os.path.join(probe_dir, S.VT)))
            with open(os.path.join(probe_dir, S.VT), 'wb') as f:
                f.write(pr.replace(b'\t\tvmtu = vtrip_mtu;\n#else', b'\t\tvmtu = 8100;\n#else', 1))
            S.VT_PROBE = probe_dir
            self.assertEqual(fails(lambda: ent(ovl), 'frozen plan 911'), ['frozen plan 911'])
        finally:
            S.VT_PROBE = keep
            shutil.rmtree(d)
            shutil.rmtree(probe_dir)
            os.chdir(cwd)

    def test_tty_restore(self):                                  # plan 915 (D230)
        import re
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        with open(os.path.join(here, S.TT_COMMON), 'rb') as f:
            common = f.read()
        ovl = S.tt_build(common.decode('latin1'), 915).encode('latin1')
        self.assertEqual(S.tt_restore(ovl, common), common)
        o = ovl.split(b'\n')
        J = b'\n'.join
        M = common.split(b'\n')
        self.assertEqual([k + 1 for k, l in enumerate(o) if b'plan 915 (' in l], S.TT_POS)
        self.assertEqual(len(o) - 1, 2843)
        self.assertEqual(o[:974], M[:974])
        self.assertEqual(o[1305:1711], M[1282:1688])
        self.assertEqual(o[2043:], M[1962:])
        self.assertEqual(o[2039], b'\t\t\t\twhile ((c = ttyoutput(c, tp)) >= 0) {')
        self.assertEqual(sum(1 for l in o[1712:1763] if b'slp' in l), 9)
        self.assertEqual(S.vk_strip(ovl.decode('latin1').split('\n'), 'sparc', 'plan 915 (SPARC)'), common.decode('latin1').split('\n'))
        self.assertIsNone(S.tt_restore(J(o[:100] + o[101:]), common))
        for k in S.TT_POS:
            bad = list(o); bad[k - 1] = bad[k - 1] + b' '
            self.assertIsNone(S.tt_restore(J(bad), common), k)
            self.assertIsNone(S.tt_number_back(J(bad)), k)
        bad = list(o); bad[976] = bad[976].replace(b'#else', b'#elif 0')
        self.assertIsNone(S.tt_number_back(J(bad)))
        bad = list(o); bad[150] = bad[150] + b'\t/* plan 915 (SPARC) */'
        self.assertIsNone(S.tt_restore(J(bad), common))
        self.assertIsNone(S.tt_number_back(J(bad)))
        self.assertIsNone(S.tt_number_back(J(o[:1302] + o[1303:])))
        bad = list(o); bad[150] = bad[150] + b' /* plan 914 */'
        self.assertIsNone(S.tt_number_back(J(bad)))
        with open(os.path.join(here, S.TT_PROBE, S.TT), 'rb') as f:
            probe = f.read()
        self.assertEqual(S.tt_number_back(ovl), probe)
        arm = b'\t\tslp = (slp * hz + 999999) / 1000000;'
        self.assertEqual(ovl.count(arm), 1)
        other = ovl.replace(arm, b'\t\tslp = (slp * hz + 99999) / 1000000;', 1)          # an arm change the strip does not see
        self.assertIsNone(S.tt_restore(other, common))
        self.assertEqual(S.vk_strip(other.decode('latin1').split('\n'), 'sparc', 'plan 915 (SPARC)'), common.decode('latin1').split('\n'))
        self.assertNotEqual(S.tt_number_back(other), probe)
        self.assertIsNone(S.tt_restore(probe, common))
        self.assertIsNone(S.tt_number_back(probe))
        with self.assertRaises(AssertionError):
            S.tt_build(common.decode('latin1').replace('notspecial:', 'notspecial :', 1), 915)
        with open(S.__file__) as f:
            src = f.read()
        allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
        earlier = [x for x in allowed if x < 915]
        self.assertEqual(len(earlier), 40)
        for plan in earlier:
            self.assertEqual(S.overlay_kind(S.TT, False, plan), 'skip', plan)
        self.assertEqual(S.overlay_kind(S.TT, False, 915), 'sparc_c')
        self.assertEqual(S.overlay_kind(S.TT, True, 915), 'common')
        self.assertEqual(len([k for k, v in S.SPARC_C.items() if v <= 915]), 33)

    def test_precheck_915(self):                                 # plan 915: each case written just before it is checked
        import json, hashlib, tempfile, shutil
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        probe_dir = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.TT_PROBE
        try:
            with open(S.TT_COMMON, 'rb') as f:
                common = f.read()
            ovl = S.tt_build(common.decode('latin1'), 915).encode('latin1')
            with open(S.STAGE_912 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            def ent(data, origin=os.path.join('07_kernel/v183.34/sparc', S.TT)):
                os.makedirs(os.path.dirname(os.path.join(d, S.TT)), exist_ok=True)
                with open(os.path.join(d, S.TT), 'wb') as f:
                    f.write(data)
                e = dict(base)
                e[S.TT] = (S.TT, origin, hashlib.sha256(data).hexdigest())
                return e
            def fails(make, text):
                e = make()
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_915(d, e)
                self.assertIn(text, str(cm.exception), text)
                return [c for c in ('tt_build', 'frozen plan 914', 'origin') if c in str(cm.exception)]
            self.assertEqual(len(S.precheck_915(d, ent(ovl))), 3)
            self.assertEqual(fails(lambda: ent(ovl, origin=S.TT_COMMON), 'origin is the SPARC overlay'), ['origin'])
            def extra():
                e = ent(ovl); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def other_file():
                e = ent(ovl); k = sorted(x for x in e if x != S.TT)[0]; e[k] = (e[k][0], e[k][1], '0' * 64); return e
            fails(other_file, 'src/')
            arm = b'\t\tslp = (slp * hz + 999999) / 1000000;'
            self.assertEqual(fails(lambda: ent(ovl.replace(arm, b'\t\tslp = (slp * hz + 99999) / 1000000;', 1)), 'tt_build'), ['tt_build', 'frozen plan 914'])
            with open(os.path.join(S.TT_PROBE, S.TT), 'rb') as f:
                pr = f.read()
            r = fails(lambda: ent(pr), 'tt_build')
            self.assertIn('frozen plan 914', r)
            os.makedirs(os.path.dirname(os.path.join(probe_dir, S.TT)))
            with open(os.path.join(probe_dir, S.TT), 'wb') as f:
                f.write(pr.replace(arm, b'\t\tslp = (slp * hz + 99999) / 1000000;', 1))
            S.TT_PROBE = probe_dir
            self.assertEqual(fails(lambda: ent(ovl), 'frozen plan 914'), ['frozen plan 914'])
        finally:
            S.TT_PROBE = keep
            shutil.rmtree(d)
            shutil.rmtree(probe_dir)
            os.chdir(cwd)

    def test_kalloc_restore(self):                               # plan 921 (D232)
        import re
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        with open(os.path.join(here, '07_kernel', S.KA), 'rb') as f:
            main = f.read()
        ovl = S.ka_build(main.decode('latin1'), 921).encode('latin1')
        self.assertEqual(S.ka_restore(ovl, main), main)
        o = ovl.split(b'\n')
        J = b'\n'.join
        M = main.split(b'\n')
        self.assertEqual([k + 1 for k, l in enumerate(o) if b'plan 921 (' in l], S.KA_POS)
        self.assertEqual(len(o) - 1, 337)
        self.assertEqual(o[:60], M[:60])
        self.assertEqual(o[61], b'#import <sys/types.h>')
        self.assertEqual(o[63:], M[60:])
        self.assertEqual(S.vk_strip(ovl.decode('latin1').split('\n'), 'sparc', 'plan 921 (SPARC)'), main.decode('latin1').split('\n'))
        self.assertIsNone(S.ka_restore(J(o[:10] + o[11:]), main))
        self.assertIsNone(S.ka_restore(J(o[:10] + [o[10]] + o[10:]), main))
        for k in S.KA_POS:
            bad = list(o); bad[k - 1] = bad[k - 1] + b' '                                                    # marker whitespace
            self.assertIsNone(S.ka_restore(J(bad), main), k)
            self.assertIsNone(S.ka_number_back(J(bad)), k)
        bad = list(o); bad[62] = bad[62].replace(b'#endif', b'#else')                                          # a directive changed
        self.assertIsNone(S.ka_number_back(J(bad)))
        bad = list(o); bad[30] = bad[30] + b'\t/* plan 921 (SPARC) */'                                       # an extra marker
        self.assertIsNone(S.ka_restore(J(bad), main))
        self.assertIsNone(S.ka_number_back(J(bad)))
        self.assertIsNone(S.ka_number_back(J(o[:62] + o[63:])))                                              # a marker missing
        bad = list(o); bad[30] = bad[30] + b' /* plan 920 */'                                                 # plan 920 text
        self.assertIsNone(S.ka_number_back(J(bad)))
        with open(os.path.join(here, S.KA_PROBE, S.KA), 'rb') as f:
            probe = f.read()
        self.assertEqual(S.ka_number_back(ovl), probe)
        other = ovl.replace(b'#import <sys/types.h>', b'#include <sys/types.h>', 1)                          # an arm change the strip does not see
        self.assertNotEqual(other, ovl)
        self.assertIsNone(S.ka_restore(other, main))
        self.assertEqual(S.vk_strip(other.decode('latin1').split('\n'), 'sparc', 'plan 921 (SPARC)'), main.decode('latin1').split('\n'))
        self.assertNotEqual(S.ka_number_back(other), probe)
        self.assertIsNone(S.ka_restore(probe, main))
        self.assertIsNone(S.ka_number_back(probe))
        with self.assertRaises(AssertionError):                                                             # build anchors changed (and the 07 SHA)
            S.ka_build(main.decode('latin1').replace('#include <mach/machine/vm_types.h>', '#include <mach/vm_types.h>', 1), 921)
        with open(S.__file__) as f:
            src = f.read()
        allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
        earlier = [x for x in allowed if x < 921]
        self.assertEqual(len(earlier), 41)
        for plan in earlier:
            self.assertEqual(S.overlay_kind(S.KA, False, plan), 'skip', plan)
        self.assertEqual(S.overlay_kind(S.KA, False, 921), 'sparc_c')
        self.assertEqual(len([k for k, v in S.SPARC_C.items() if v <= 921]), 34)

    def test_precheck_921(self):                                 # plan 921: each case written just before it is checked
        import json, hashlib, tempfile, shutil
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        probe_dir = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.KA_PROBE
        try:
            with open(os.path.join('07_kernel', S.KA), 'rb') as f:
                main = f.read()
            ovl = S.ka_build(main.decode('latin1'), 921).encode('latin1')
            with open(S.STAGE_915 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            def ent(data, origin=os.path.join('07_kernel/v183.34/sparc', S.KA)):
                os.makedirs(os.path.dirname(os.path.join(d, S.KA)), exist_ok=True)
                with open(os.path.join(d, S.KA), 'wb') as f:
                    f.write(data)
                e = dict(base)
                e[S.KA] = (S.KA, origin, hashlib.sha256(data).hexdigest())
                return e
            def fails(make, text):
                e = make()
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_921(d, e)
                self.assertIn(text, str(cm.exception), text)
                return [c for c in ('ka_build', 'frozen plan 920', 'origin') if c in str(cm.exception)]
            self.assertEqual(len(S.precheck_921(d, ent(ovl))), 3)
            self.assertEqual(fails(lambda: ent(ovl, origin=os.path.join('07_kernel', S.KA)), 'origin is the SPARC overlay'), ['origin'])
            def extra():
                e = ent(ovl); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def other_file():
                e = ent(ovl); k = sorted(x for x in e if x != S.KA)[0]; e[k] = (e[k][0], e[k][1], '0' * 64); return e
            fails(other_file, 'src/')
            imp = b'#import <sys/types.h>'
            self.assertEqual(fails(lambda: ent(ovl.replace(imp, b'#include <sys/types.h>', 1)), 'ka_build'), ['ka_build', 'frozen plan 920'])
            with open(os.path.join(S.KA_PROBE, S.KA), 'rb') as f:
                pr = f.read()
            r = fails(lambda: ent(pr), 'ka_build')
            self.assertIn('frozen plan 920', r)
            os.makedirs(os.path.dirname(os.path.join(probe_dir, S.KA)))
            with open(os.path.join(probe_dir, S.KA), 'wb') as f:
                f.write(pr.replace(imp, b'#include <sys/types.h>', 1))
            S.KA_PROBE = probe_dir
            self.assertEqual(fails(lambda: ent(ovl), 'frozen plan 920'), ['frozen plan 920'])
        finally:
            S.KA_PROBE = keep
            shutil.rmtree(d)
            shutil.rmtree(probe_dir)
            os.chdir(cwd)

    def test_nstimer_restore(self):                              # plan 923 (D233)
        import re, tempfile, shutil
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)                                           # nt_notice reads the Darwin files by repository path
        tmp = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.NT_LL
        try:
            with open(os.path.join('07_kernel', S.NT), 'rb') as f:
                main = f.read()
            with open(S.NT_LL, 'rb') as f:
                ll = f.read().split(b'\n')
            with open(S.NT_DN, 'rb') as f:
                dn = f.read().split(b'\n')
            ovl = S.nt_build(main.decode('latin1'), 923).encode('latin1')
            self.assertEqual(S.nt_restore(ovl, main), main)
            o = ovl.split(b'\n')
            J = b'\n'.join
            M = main.split(b'\n')
            self.assertEqual([k + 1 for k, l in enumerate(o) if b'plan 923 (' in l], S.NT_POS)
            self.assertEqual(ovl.count(b'plan 923 ('), 18)
            self.assertEqual(len(o) - 1, 312)
            self.assertEqual(o[:7], M[:7])
            self.assertEqual(o[13:36], ll[:23])                                                             # the APSL notice
            self.assertEqual([o[38], o[41], o[42], o[43], o[44]], [ll[27], dn[24], dn[26], dn[27], dn[28]])  # the NeXT notices
            self.assertEqual(S.vk_strip([l.decode('latin1') for l in o[:7] + o[46:]], 'sparc', 'plan 923 (SPARC)'), main.decode('latin1').split('\n'))
            with open(os.path.join(S.NT_PROBE, S.NT), 'rb') as f:
                probe = f.read()
            self.assertEqual(S.nt_number_back(ovl), probe)
            self.assertIsNone(S.nt_restore(J(o[:100] + o[101:]), main))
            self.assertIsNone(S.nt_restore(J(o[:100] + [o[100]] + o[100:]), main))
            for k in S.NT_POS:
                bad = list(o); bad[k - 1] = bad[k - 1] + b' '                                                # marker whitespace
                self.assertIsNone(S.nt_restore(J(bad), main), k)
                self.assertIsNone(S.nt_number_back(J(bad)), k)
            bad = list(o); bad[81] = bad[81].replace(b'#else', b'#endif')                                    # a directive changed
            self.assertIsNone(S.nt_number_back(J(bad)))
            bad = list(o); bad[120] = bad[120] + b'\t/* plan 923 (SPARC) */'                                 # an extra marker
            self.assertIsNone(S.nt_restore(J(bad), main))
            self.assertIsNone(S.nt_number_back(J(bad)))
            self.assertIsNone(S.nt_number_back(J(o[:103] + o[104:])))                                      # a marker missing
            bad = list(o); bad[120] = bad[120] + b' /* plan 922 */'                                           # plan 922 text
            self.assertIsNone(S.nt_number_back(J(bad)))
            other = ovl.replace(b'copy = *ll;', b'copy = *ll + 0;', 1)                                       # the copy line changed
            self.assertIsNone(S.nt_restore(other, main))
            self.assertIsNone(S.nt_number_back(other))
            bad = list(o); bad[70] = b'static void'                                                          # an arm change the strip does not see
            other = J(bad)
            self.assertIsNone(S.nt_restore(other, main))
            self.assertEqual(S.vk_strip([l.decode('latin1') for l in bad[:7] + bad[46:]], 'sparc', 'plan 923 (SPARC)'), main.decode('latin1').split('\n'))
            self.assertNotEqual(S.nt_number_back(other), probe)
            other = ovl.replace(b'1999', b'1998', 1)                                                         # a notice line changed
            self.assertNotEqual(other, ovl)
            self.assertIsNone(S.nt_number_back(other))
            self.assertIsNone(S.nt_restore(other, main))
            self.assertIsNone(S.nt_number_back(J(o[:7] + o[46:])))                                          # the notice block missing
            self.assertIsNone(S.nt_restore(J(o[:7] + o[46:]), main))
            for k in (38, 43):                                                                               # a NeXT notice line missing
                self.assertIsNone(S.nt_number_back(J(o[:k] + o[k + 1:])), k)
            bad = list(o); bad[44] = bad[44].rstrip()                                                        # the kept trailing space removed
            self.assertIsNone(S.nt_number_back(J(bad)))
            self.assertIsNone(S.nt_restore(probe, main))
            self.assertIsNone(S.nt_number_back(probe))
            with self.assertRaises(AssertionError):                                                         # build anchors changed (and the 07 SHA)
                S.nt_build(main.decode('latin1').replace('ns_div_val(ll, divisor)', 'ns_div_val(ll,divisor)', 1), 923)
            with open(os.path.join(tmp, 'longlong.h'), 'wb') as f:                                          # a Darwin file changed
                f.write(J(ll).replace(b'1999', b'1998', 1))
            S.NT_LL = os.path.join(tmp, 'longlong.h')
            with self.assertRaises(AssertionError):
                S.nt_notice(923)
            S.NT_LL = keep
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            earlier = [x for x in allowed if x < 923]
            self.assertEqual(len(earlier), 42)
            for plan in earlier:
                self.assertEqual(S.overlay_kind(S.NT, False, plan), 'skip', plan)
            self.assertEqual(S.overlay_kind(S.NT, False, 923), 'sparc_c')
            self.assertEqual(len([k for k, v in S.SPARC_C.items() if v <= 923]), 35)
        finally:
            S.NT_LL = keep
            shutil.rmtree(tmp)
            os.chdir(cwd)

    def test_precheck_923(self):                                 # plan 923: each case written just before it is checked
        import json, hashlib, tempfile, shutil
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        probe_dir = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.NT_PROBE
        try:
            with open(os.path.join('07_kernel', S.NT), 'rb') as f:
                main = f.read()
            ovl = S.nt_build(main.decode('latin1'), 923).encode('latin1')
            with open(S.STAGE_921 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            def ent(data, origin=os.path.join('07_kernel/v183.34/sparc', S.NT)):
                os.makedirs(os.path.dirname(os.path.join(d, S.NT)), exist_ok=True)
                with open(os.path.join(d, S.NT), 'wb') as f:
                    f.write(data)
                e = dict(base)
                e[S.NT] = (S.NT, origin, hashlib.sha256(data).hexdigest())
                return e
            def fails(make, text):
                e = make()
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_923(d, e)
                self.assertIn(text, str(cm.exception), text)
                return [c for c in ('nt_build', 'frozen plan 922', 'origin') if c in str(cm.exception)]
            self.assertEqual(len(S.precheck_923(d, ent(ovl))), 3)
            self.assertEqual(fails(lambda: ent(ovl, origin=os.path.join('07_kernel', S.NT)), 'origin is the SPARC overlay'), ['origin'])
            def extra():
                e = ent(ovl); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def other_file():
                e = ent(ovl); k = sorted(x for x in e if x != S.NT)[0]; e[k] = (e[k][0], e[k][1], '0' * 64); return e
            fails(other_file, 'src/')
            cp = b'copy = *ll;'
            self.assertEqual(fails(lambda: ent(ovl.replace(cp, b'copy = *ll + 0;', 1)), 'nt_build'), ['nt_build', 'frozen plan 922'])
            self.assertEqual(fails(lambda: ent(ovl.replace(b'1999', b'1998', 1)), 'nt_build'), ['nt_build', 'frozen plan 922'])
            with open(os.path.join(S.NT_PROBE, S.NT), 'rb') as f:
                pr = f.read()
            r = fails(lambda: ent(pr), 'nt_build')
            self.assertIn('frozen plan 922', r)
            os.makedirs(os.path.dirname(os.path.join(probe_dir, S.NT)))
            with open(os.path.join(probe_dir, S.NT), 'wb') as f:
                f.write(pr.replace(cp, b'copy = *ll + 0;', 1))
            S.NT_PROBE = probe_dir
            self.assertEqual(fails(lambda: ent(ovl), 'frozen plan 922'), ['frozen plan 922'])
        finally:
            S.NT_PROBE = keep
            shutil.rmtree(d)
            shutil.rmtree(probe_dir)
            os.chdir(cwd)

    def test_precheck_870(self):                                 # plan 870: the precheck boundaries
        import json, hashlib, tempfile, shutil
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        try:
            main = open(os.path.join('07_kernel', S.IM), 'rb').read()
            ovl = S.initmain_build(main.decode('latin1'), 870, 870).encode('latin1')
            base = {e[0]: (e[0], e[1], e[2]) for e in json.load(open(S.STAGE_867 + '.manifest.json'))['files']}
            def put(data):
                os.makedirs(os.path.dirname(os.path.join(d, S.IM)), exist_ok=True)
                with open(os.path.join(d, S.IM), 'wb') as f:
                    f.write(data)
                return hashlib.sha256(data).hexdigest()
            def ent(data, origin=os.path.join('07_kernel/v183.34/sparc', S.IM)):
                e = dict(base)
                e[S.IM] = (S.IM, origin, put(data))
                return e
            self.assertEqual(len(S.precheck_870(d, ent(ovl))), 3)                                            # the good stage
            bads = [ent(ovl, origin=os.path.join('07_kernel', S.IM))]                                        # origin not the SPARC overlay
            e = ent(ovl); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); bads.append(e)                  # path set differs
            e = ent(ovl); k = sorted(x for x in e if x != S.IM)[0]; e[k] = (e[k][0], e[k][1], '0' * 64); bads.append(e)   # another file differs
            bads.append(ent(ovl.replace(b'\tkmDisableAnimation();', b'\tkmDisableAnimation(); ')))            # stage file != build
            bads.append(ent(ovl.replace(b'as in the SPARC original */', b'as in the SPARC original (x) */')))   # != frozen probe
            bads.append(ent(open(os.path.join(S.IM_PROBE, S.IM), 'rb').read()))                              # the probe form
            for b_ in bads:
                with self.assertRaises(AssertionError):
                    S.precheck_870(d, b_)
        finally:
            shutil.rmtree(d)
            os.chdir(cwd)

    def test_reboot_restore(self):                               # plan 925 (D234)
        import hashlib, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        try:
            with open(os.path.join(S.STAGE_923, S.RB), 'rb') as f:
                sdk = f.read()
            self.assertEqual(hashlib.sha256(sdk).hexdigest(), S.RB_SDK_SHA)
            with open(os.path.join(S.RB_PROBE, S.RB), 'rb') as f:
                probe = f.read()
            S_ = sdk.decode('latin1').split('\n')
            blk = ['#ifdef\tKERNEL_PRIVATE', '', '/*',
                   ' * Authored for the reconstruction (plan 925 (SPARC); the plan 132 form of bsd/i386/reboot.h): the OPENSTEP 4.2',
                   ' * SDK copy above is the public form of this header.  Only flags whose value is proven by the original kernel',
                   ' * bytes are restored here.', ' */',
                   '#define RB_COMMAND\t0x00100000\t/* new boot command specified (name: SDK m68k reboot.h:23; SPARC original 0xf0013a78) */',
                   '', '#endif\t/* KERNEL_PRIVATE */']
            mine = '\n'.join(S_[:21] + blk + S_[21:]).encode('latin1')
            o = S.rb_build(sdk.decode('latin1'), 925).encode('latin1')
            self.assertEqual(o, mine)
            self.assertEqual(hashlib.sha256(o).hexdigest(), '167a527dfb9d5f7ccba1693a80f8371309a05334502f10a2e658acff5d97407e')
            self.assertEqual(S.rb_restore(o, sdk), sdk)
            self.assertEqual(S.rb_number_back(o, sdk), probe)
            self.assertEqual(hashlib.sha256(probe).hexdigest(), S.RB_PROBE_SHA)
            for bad in (o.replace(b'0x00100000', b'0x00100001'), o.replace(b'plan 925 (SPARC); ', b''),
                        o.replace(b'#endif\t/* KERNEL_PRIVATE */', b'#define RB_NOFP\t\t0x00200000\n#endif\t/* KERNEL_PRIVATE */'),
                        o.replace(b'plan 925 (', b'plan 924 ('), o + b'\n', o.replace(b' */\n#define RB_COMMAND', b' */\n\n#define RB_COMMAND'),
                        probe, sdk):
                self.assertIsNone(S.rb_restore(bad, sdk))
                self.assertIsNone(S.rb_number_back(bad, sdk))
            self.assertIsNone(S.rb_restore(o, sdk.replace(b'Empty file', b'Empty  file')))
            with self.assertRaises(AssertionError):
                S.rb_build(sdk.decode('latin1').replace('Empty file', 'Empty  file'), 925)
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            earlier = [x for x in allowed if x < 925]
            self.assertEqual(len(earlier), 43)
            for plan in earlier:
                self.assertEqual(S.overlay_kind(S.RB, False, plan), 'skip', plan)
            self.assertEqual(S.overlay_kind(S.RB, False, 925), 'header')
            self.assertEqual({k: v for k, v in S.OVLFROM.items() if v <= 925}, {'generated/simple_clock.h': 815, 'src/kern/thread_call_private.h': 815, 'src/bsd/sparc/reboot.h': 925})
            self.assertNotIn(S.RB, S.SPARC_C)
        finally:
            os.chdir(cwd)

    def test_precheck_925(self):                                 # plan 925: each case written just before it is checked
        import json, hashlib, tempfile, shutil
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = (S.RB_PROBE, S.STAGE_923)
        try:
            with open(os.path.join(S.STAGE_923, S.RB), 'rb') as f:
                sdk = f.read()
            ovl = S.rb_build(sdk.decode('latin1'), 925).encode('latin1')
            with open(S.STAGE_923 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            def ent(data, origin=os.path.join('07_kernel/v183.34/sparc', S.RB)):
                os.makedirs(os.path.dirname(os.path.join(d, S.RB)), exist_ok=True)
                with open(os.path.join(d, S.RB), 'wb') as f:
                    f.write(data)
                e = dict(base)
                e[S.RB] = (S.RB, origin, hashlib.sha256(data).hexdigest())
                return e
            def fails(make, text):
                e = make()
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_925(d, e)
                self.assertIn(text, str(cm.exception), text)
                return [c for c in ('rb_build', 'frozen plan 924', 'origin') if c in str(cm.exception)]
            pre = S.precheck_925(d, ent(ovl))
            self.assertEqual(len(pre), 3)
            self.assertTrue(all(x['ok'] for x in pre))
            self.assertEqual(fails(lambda: ent(ovl, origin=os.path.join('07_kernel', S.RB)), 'origin is the SPARC overlay'), ['origin'])
            def extra():
                e = ent(ovl); e['src/extra.h'] = ('src/extra.h', 'x', '0' * 64); return e
            fails(extra, 'src/extra.h')
            def other_file():
                e = ent(ovl); k = sorted(x for x in e if x != S.RB)[0]; e[k] = (e[k][0], e[k][1], '0' * 64); return e
            fails(other_file, 'src/')
            self.assertEqual(fails(lambda: ent(ovl.replace(b'0x00100000', b'0x00100001')), 'rb_build'), ['rb_build', 'frozen plan 924'])
            with open(os.path.join(S.RB_PROBE, S.RB), 'rb') as f:
                pr = f.read()
            self.assertIn('frozen plan 924', fails(lambda: ent(pr), 'rb_build'))
            os.makedirs(os.path.dirname(os.path.join(alt, S.RB)))
            with open(os.path.join(alt, S.RB), 'wb') as f:
                f.write(pr.replace(b'bytes are restored', b'bytes are  restored'))
            S.RB_PROBE = alt
            self.assertEqual(fails(lambda: ent(ovl), 'frozen plan 924'), ['frozen plan 924'])
            S.RB_PROBE = keep[0]
            m2 = os.path.join(alt, 'm3p923-stage')
            with open(S.STAGE_923 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_923 = m2
            with self.assertRaises(AssertionError) as cm:
                S.precheck_925(d, ent(ovl))
            self.assertIn('pinned m3p923 manifest', str(cm.exception))
        finally:
            S.RB_PROBE, S.STAGE_923 = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)

    def test_vmunix_restore(self):                               # plan 928 (D235)
        import re, hashlib
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        with open(os.path.join(here, '07_kernel', S.VU), 'rb') as f:
            main = f.read()
        ovl = S.vu_build(main.decode('latin1'), 928).encode('latin1')
        self.assertEqual(hashlib.sha256(ovl).hexdigest()[:8], '405daeae')
        self.assertEqual(S.vu_restore(ovl, main), main)
        o = ovl.split(b'\n')
        J = b'\n'.join
        M = main.split(b'\n')
        self.assertEqual([k + 1 for k, l in enumerate(o) if b'plan 928 (' in l], S.VU_POS)
        self.assertEqual(len(o) - 1, 727)
        self.assertEqual(o[:318], M[:318])
        self.assertEqual(o[317], b'\tboolean_t\tinherit = TRUE;\t/* plan 221.1: variant l1 (s5p199-v2) */')
        self.assertEqual(o[319], b'\tflush_user_windows_to_stack();')
        self.assertEqual(o[321:], M[318:])
        self.assertEqual(S.vk_strip(ovl.decode('latin1').split('\n'), 'sparc', 'plan 928 (SPARC)'), main.decode('latin1').split('\n'))
        self.assertIsNone(S.vu_restore(J(o[:10] + o[11:]), main))                                           # a line missing
        self.assertIsNone(S.vu_restore(J(o[:10] + [o[10]] + o[10:]), main))                                 # a line doubled
        for k in S.VU_POS:
            bad = list(o); bad[k - 1] = bad[k - 1] + b' '                                                    # marker whitespace
            self.assertIsNone(S.vu_restore(J(bad), main), k)
            self.assertIsNone(S.vu_number_back(J(bad)), k)
        bad = list(o); bad[320] = bad[320].replace(b'#endif', b'#else')                                         # a directive changed
        self.assertIsNone(S.vu_number_back(J(bad)))
        bad = list(o); bad[30] = bad[30] + b'\t/* plan 928 (SPARC) */'                                       # an extra marker
        self.assertIsNone(S.vu_restore(J(bad), main))
        self.assertIsNone(S.vu_number_back(J(bad)))
        self.assertIsNone(S.vu_number_back(J(o[:320] + o[321:])))                                            # a marker missing
        bad = list(o); bad[30] = bad[30] + b' /* plan 927 */'                                                 # plan 927 text
        self.assertIsNone(S.vu_number_back(J(bad)))
        with open(os.path.join(here, S.VU_PROBE, S.VU), 'rb') as f:
            probe = f.read()
        self.assertEqual(hashlib.sha256(probe).hexdigest(), S.VU_PROBE_SHA)
        self.assertEqual(S.vu_number_back(ovl), probe)
        other = ovl.replace(b'\tflush_user_windows_to_stack();', b'\tflush_user_windows();', 1)              # an arm change the strip does not see
        self.assertNotEqual(other, ovl)
        self.assertIsNone(S.vu_restore(other, main))
        self.assertEqual(S.vk_strip(other.decode('latin1').split('\n'), 'sparc', 'plan 928 (SPARC)'), main.decode('latin1').split('\n'))
        self.assertNotEqual(S.vu_number_back(other), probe)
        self.assertIsNone(S.vu_restore(probe, main))
        self.assertIsNone(S.vu_number_back(probe))
        with self.assertRaises(AssertionError):                                                             # build anchors changed (and the 07 SHA)
            S.vu_build(main.decode('latin1').replace('inherit = TRUE', 'inherit = 1', 1), 928)
        with open(S.__file__) as f:
            src = f.read()
        allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
        earlier = [x for x in allowed if x < 928]
        self.assertEqual(len(earlier), 44)
        for plan in earlier:
            self.assertEqual(S.overlay_kind(S.VU, False, plan), 'skip', plan)
        self.assertEqual(S.overlay_kind(S.VU, False, 928), 'sparc_c')
        self.assertEqual(len([k for k, v in S.SPARC_C.items() if v <= 928]), 36)
        self.assertNotIn(S.VU, S.OVLFROM)

    def test_precheck_928(self):                                 # plan 928: each case written just before it is checked
        import json, hashlib, tempfile, shutil
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = (S.VU_PROBE, S.STAGE_925)
        try:
            with open(os.path.join('07_kernel', S.VU), 'rb') as f:
                main = f.read()
            ovl = S.vu_build(main.decode('latin1'), 928).encode('latin1')
            with open(S.STAGE_925 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            def ent(data, origin=os.path.join('07_kernel/v183.34/sparc', S.VU)):
                os.makedirs(os.path.dirname(os.path.join(d, S.VU)), exist_ok=True)
                with open(os.path.join(d, S.VU), 'wb') as f:
                    f.write(data)
                e = dict(base)
                e[S.VU] = (S.VU, origin, hashlib.sha256(data).hexdigest())
                return e
            def fails(make, text):
                e = make()
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_928(d, e)
                self.assertIn(text, str(cm.exception), text)
                return [c for c in ('vu_build', 'frozen plan 927', 'origin') if c in str(cm.exception)]
            pre = S.precheck_928(d, ent(ovl))
            self.assertEqual(len(pre), 3)
            self.assertTrue(all(x['ok'] for x in pre))
            self.assertEqual(fails(lambda: ent(ovl, origin=os.path.join('07_kernel', S.VU)), 'origin is the SPARC overlay'), ['origin'])
            def extra():
                e = ent(ovl); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def other_file():
                e = ent(ovl); k = sorted(x for x in e if x != S.VU)[0]; e[k] = (e[k][0], e[k][1], '0' * 64); return e
            fails(other_file, 'src/')
            fl = b'\tflush_user_windows_to_stack();'
            self.assertEqual(fails(lambda: ent(ovl.replace(fl, b'\tflush_user_windows();', 1)), 'vu_build'), ['vu_build', 'frozen plan 927'])
            with open(os.path.join(S.VU_PROBE, S.VU), 'rb') as f:
                pr = f.read()
            self.assertIn('frozen plan 927', fails(lambda: ent(pr), 'vu_build'))
            os.makedirs(os.path.dirname(os.path.join(alt, S.VU)))
            with open(os.path.join(alt, S.VU), 'wb') as f:
                f.write(pr.replace(b'authored from the bytes', b'authored from the  bytes'))
            S.VU_PROBE = alt
            self.assertEqual(fails(lambda: ent(ovl), 'frozen plan 927'), ['frozen plan 927'])
            with open(os.path.join(alt, S.VU), 'wb') as f:                                                 # the probe file with one more byte
                f.write(pr + b'\n')
            self.assertEqual(fails(lambda: ent(ovl), 'frozen plan 927'), ['frozen plan 927'])
            S.VU_PROBE = keep[0]
            m2 = os.path.join(alt, 'm3p925-stage')
            with open(S.STAGE_925 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_925 = m2
            with self.assertRaises(AssertionError) as cm:
                S.precheck_928(d, ent(ovl))
            self.assertIn('pinned m3p925 manifest', str(cm.exception))
        finally:
            S.VU_PROBE, S.STAGE_925 = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)

    def test_mach_process_restore(self):                         # plan 930 (D236)
        import re, hashlib
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        with open(os.path.join(here, '07_kernel', S.MP), 'rb') as f:
            main = f.read()
        ovl = S.mp_build(main.decode('latin1'), 930).encode('latin1')
        self.assertEqual(hashlib.sha256(ovl).hexdigest()[:8], '124683f2')
        self.assertEqual(S.mp_restore(ovl, main), main)
        o = ovl.split(b'\n')
        J = b'\n'.join
        M = main.split(b'\n')
        self.assertEqual([k + 1 for k, l in enumerate(o) if b'plan 930 (' in l], S.MP_POS)
        self.assertEqual(len(o) - 1, 208)
        self.assertEqual(o[:168], M[:168])                                                                  # up to the locr0 #endif NeXT
        self.assertEqual(o[170:172], M[168:170])                                                            # the PC write on the #else side
        self.assertEqual(o[172 + 1:172 + 1 + 17], M[170:187])
        self.assertEqual(o[192:194], M[187:189])                                                            # the PSL_T write on the #else side
        self.assertEqual(o[195:], M[189:])
        self.assertEqual(o[169], b'#else\t/* plan 930 (SPARC) */')
        self.assertEqual(S.vk_strip(ovl.decode('latin1').split('\n'), 'sparc', 'plan 930 (SPARC)'), main.decode('latin1').split('\n'))
        self.assertIsNone(S.mp_restore(J(o[:10] + o[11:]), main))                                           # a line missing
        self.assertIsNone(S.mp_restore(J(o[:10] + [o[10]] + o[10:]), main))                                 # a line doubled
        for k in S.MP_POS:
            bad = list(o); bad[k - 1] = bad[k - 1] + b' '                                                    # marker whitespace
            self.assertIsNone(S.mp_restore(J(bad), main), k)
            self.assertIsNone(S.mp_number_back(J(bad)), k)
        bad = list(o); bad[172] = bad[172].replace(b'#endif', b'#else')                                         # a directive changed
        self.assertIsNone(S.mp_number_back(J(bad)))
        bad = list(o); bad[30] = bad[30] + b'\t/* plan 930 (SPARC) */'                                       # an extra marker
        self.assertIsNone(S.mp_restore(J(bad), main))
        self.assertIsNone(S.mp_number_back(J(bad)))
        self.assertIsNone(S.mp_number_back(J(o[:194] + o[195:])))                                            # a marker missing
        bad = list(o); bad[30] = bad[30] + b' /* plan 929 */'                                                 # plan 929 text
        self.assertIsNone(S.mp_number_back(J(bad)))
        with open(os.path.join(here, S.MP_PROBE, S.MP), 'rb') as f:
            probe = f.read()
        self.assertEqual(hashlib.sha256(probe).hexdigest(), S.MP_PROBE_SHA)
        self.assertEqual(S.mp_number_back(ovl), probe)
        other = ovl.replace(b'\t\t\tlocr0[PS] |= PSL_T;', b'\t\t\tlocr0[PS] |= 0;', 1)                     # an #else-side change the strip does not mark
        self.assertNotEqual(other, ovl)
        self.assertIsNone(S.mp_restore(other, main))
        self.assertNotEqual(S.mp_number_back(other), probe)
        self.assertIsNone(S.mp_restore(probe, main))
        self.assertIsNone(S.mp_number_back(probe))
        with self.assertRaises(AssertionError):                                                             # build anchors changed (and the 07 SHA)
            S.mp_build(main.decode('latin1').replace('PSL_T', 'PSL_X', 1), 930)
        with open(S.__file__) as f:
            src = f.read()
        allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
        earlier = [x for x in allowed if x < 930]
        self.assertEqual(len(earlier), 45)
        for plan in earlier:
            self.assertEqual(S.overlay_kind(S.MP, False, plan), 'skip', plan)
        self.assertEqual(S.overlay_kind(S.MP, False, 930), 'sparc_c')
        self.assertEqual(len([k for k, v in S.SPARC_C.items() if v <= 930]), 37)
        self.assertNotIn(S.MP, S.OVLFROM)

    def test_precheck_930(self):                                 # plan 930: each case written just before it is checked
        import json, hashlib, tempfile, shutil
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = (S.MP_PROBE, S.STAGE_928)
        try:
            with open(os.path.join('07_kernel', S.MP), 'rb') as f:
                main = f.read()
            ovl = S.mp_build(main.decode('latin1'), 930).encode('latin1')
            with open(S.STAGE_928 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            def ent(data, origin=os.path.join('07_kernel/v183.34/sparc', S.MP)):
                os.makedirs(os.path.dirname(os.path.join(d, S.MP)), exist_ok=True)
                with open(os.path.join(d, S.MP), 'wb') as f:
                    f.write(data)
                e = dict(base)
                e[S.MP] = (S.MP, origin, hashlib.sha256(data).hexdigest())
                return e
            def fails(make, text):
                e = make()
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_930(d, e)
                self.assertIn(text, str(cm.exception), text)
                return [c for c in ('mp_build', 'frozen plan 929', 'origin') if c in str(cm.exception)]
            pre = S.precheck_930(d, ent(ovl))
            self.assertEqual(len(pre), 3)
            self.assertTrue(all(x['ok'] for x in pre))
            self.assertEqual(fails(lambda: ent(ovl, origin=os.path.join('07_kernel', S.MP)), 'origin is the SPARC overlay'), ['origin'])
            def extra():
                e = ent(ovl); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def other_file():
                e = ent(ovl); k = sorted(x for x in e if x != S.MP)[0]; e[k] = (e[k][0], e[k][1], '0' * 64); return e
            fails(other_file, 'src/')
            ps = b'\t\t\tlocr0[PS] |= PSL_T;'
            self.assertEqual(fails(lambda: ent(ovl.replace(ps, b'\t\t\tlocr0[PS] |= 0;', 1)), 'mp_build'), ['mp_build', 'frozen plan 929'])
            with open(os.path.join(S.MP_PROBE, S.MP), 'rb') as f:
                pr = f.read()
            self.assertIn('frozen plan 929', fails(lambda: ent(pr), 'mp_build'))
            os.makedirs(os.path.dirname(os.path.join(alt, S.MP)))
            with open(os.path.join(alt, S.MP), 'wb') as f:
                f.write(pr.replace(b'authored from the bytes', b'authored from the  bytes', 1))
            S.MP_PROBE = alt
            self.assertEqual(fails(lambda: ent(ovl), 'frozen plan 929'), ['frozen plan 929'])
            with open(os.path.join(alt, S.MP), 'wb') as f:                                                 # the probe file with one more byte
                f.write(pr + b'\n')
            self.assertEqual(fails(lambda: ent(ovl), 'frozen plan 929'), ['frozen plan 929'])
            S.MP_PROBE = keep[0]
            m2 = os.path.join(alt, 'm3p928-stage')
            with open(S.STAGE_928 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_928 = m2
            with self.assertRaises(AssertionError) as cm:
                S.precheck_930(d, ent(ovl))
            self.assertIn('pinned m3p928 manifest', str(cm.exception))
        finally:
            S.MP_PROBE, S.STAGE_928 = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)


    def test_libc_restore(self):                                 # plan 935 (D239, D240, D242)
        import re, hashlib
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        want = {'index': 'd3e6f2c3', 'strchr': 'e3f8d154', 'strrchr': '462fbcba', 'memchr': '4d8a89bb', 'strncat': 'b775a000'}
        J = b'\n'.join
        for stem, (msha, lines, pstage, psha, old, pos) in sorted(S.LIBC.items()):
            rel = S.LIBC_DIR + stem + '.c'
            with open(os.path.join(here, '07_kernel', rel), 'rb') as f:
                main = f.read()
            ovl = S.libc_build(stem, main.decode('latin1'), 935).encode('latin1')
            self.assertEqual(hashlib.sha256(ovl).hexdigest()[:8], want[stem], stem)
            self.assertEqual(S.libc_restore(stem, ovl, main), main)
            o = ovl.split(b'\n')
            self.assertEqual([k + 1 for k, l in enumerate(o) if b'plan 935 (' in l], [pos])
            self.assertEqual(o[:5], main.split(b'\n')[:5])                                                   # the notice head kept
            self.assertIn(b'@APPLE_LICENSE_HEADER_END@', ovl)
            with open(os.path.join(here, pstage, rel), 'rb') as f:
                probe = f.read()
            self.assertEqual(hashlib.sha256(probe).hexdigest(), psha)
            self.assertEqual(S.libc_number_back(stem, ovl), probe)
            self.assertIsNone(S.libc_restore(stem, probe, main))
            self.assertIsNone(S.libc_number_back(stem, probe))
            bad = list(o); bad[pos - 1] = bad[pos - 1] + b' '                                                 # marker whitespace
            self.assertIsNone(S.libc_restore(stem, J(bad), main))
            bad = list(o); bad[3] = bad[3] + b' /* plan 935 (SPARC) */'                                        # an extra marker
            self.assertIsNone(S.libc_restore(stem, J(bad), main))
            self.assertIsNone(S.libc_number_back(stem, J(bad)))
            bad = list(o); bad[3] = bad[3] + b' /* plan %d */' % old                                           # probe plan text
            self.assertIsNone(S.libc_number_back(stem, J(bad)))
            self.assertIsNone(S.libc_number_back(stem, J(o[:pos - 1] + [b''] + o[pos - 1:])))                    # the marker moved
            self.assertIsNone(S.libc_restore(stem, J(o[:10] + o[11:]), main))                                   # a line missing
            with self.assertRaises(AssertionError):                                                             # the 07 SHA
                S.libc_build(stem, main.decode('latin1') + '\n', 935)
        with open(os.path.join(here, '07_kernel', S.LIBC_DIR + 'memchr.c'), 'rb') as f:
            main = f.read()
        ovl = S.libc_build('memchr', main.decode('latin1'), 935).encode('latin1')
        other = ovl.replace(b'while (--i >= 0)', b'while (--i > 0)', 1)                                       # a body change
        self.assertNotEqual(other, ovl)
        self.assertIsNone(S.libc_restore('memchr', other, main))
        self.assertIsNone(S.libc_restore('strcat', ovl, main))
        with open(S.__file__) as f:
            src = f.read()
        allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
        earlier = [x for x in allowed if x < 935]
        self.assertEqual(len(earlier), 46)
        for stem in S.LIBC:
            rel = S.LIBC_DIR + stem + '.c'
            for plan in earlier:
                self.assertEqual(S.overlay_kind(rel, False, plan), 'skip', (rel, plan))
            self.assertEqual(S.overlay_kind(rel, False, 935), 'sparc_c')
            self.assertNotIn(rel, S.OVLFROM)
        self.assertNotIn(S.LIBC_DIR + 'strcat.c', S.SPARC_C)
        self.assertEqual(len([k for k, v in S.SPARC_C.items() if v <= 935]), 42)

    def test_precheck_935(self):                                 # plan 935: each case written just before it is checked
        import json, hashlib, tempfile, shutil
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep_libc, keep_st = dict(S.LIBC), S.STAGE_930
        try:
            ovl = {}
            for stem in S.LIBC:
                with open(os.path.join('07_kernel', S.LIBC_DIR + stem + '.c'), 'rb') as f:
                    ovl[stem] = S.libc_build(stem, f.read().decode('latin1'), 935).encode('latin1')
            with open(S.STAGE_930 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            def ent(change=None, origin=None):
                e = dict(base)
                for stem in S.LIBC:
                    rel = S.LIBC_DIR + stem + '.c'
                    data = change[1] if change and change[0] == stem else ovl[stem]
                    os.makedirs(os.path.dirname(os.path.join(d, rel)), exist_ok=True)
                    with open(os.path.join(d, rel), 'wb') as f:
                        f.write(data)
                    e[rel] = (rel, origin if origin and stem == 'strchr' else os.path.join('07_kernel/v183.34/sparc', rel), hashlib.sha256(data).hexdigest())
                return e
            def fails(make, text):
                e = make()
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_935(d, e)
                self.assertIn(text, str(cm.exception), text)
                return [c for c in ('libc_build', 'frozen probe', 'origin') if c in str(cm.exception)]
            pre = S.precheck_935(d, ent())
            self.assertEqual(len(pre), 3)
            self.assertTrue(all(x['ok'] for x in pre))
            self.assertEqual(fails(lambda: ent(origin='07_kernel/src/machdep/i386/libc/strchr.c'), 'origin is the SPARC overlay'), ['origin'])
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def other_file():
                e = ent(); k = sorted(x for x in e if not x.startswith(S.LIBC_DIR))[0]; e[k] = (e[k][0], e[k][1], '0' * 64); return e
            fails(other_file, 'src/')
            def strcat_too():
                e = ent(); k = S.LIBC_DIR + 'strcat.c'; e[k] = (e[k][0], e[k][1], '0' * 64); return e
            fails(strcat_too, 'strcat.c')
            self.assertEqual(fails(lambda: ent(('memchr', ovl['memchr'].replace(b'while (--i >= 0)', b'while (--i > 0)', 1))), 'libc_build'),
                             ['libc_build', 'frozen probe'])
            with open(os.path.join(S.LIBC['index'][2], S.LIBC_DIR + 'index.c'), 'rb') as f:
                pr = f.read()
            self.assertIn('frozen probe', fails(lambda: ent(('index', pr)), 'libc_build'))
            os.makedirs(os.path.join(alt, S.LIBC_DIR))
            with open(os.path.join(alt, S.LIBC_DIR + 'index.c'), 'wb') as f:
                f.write(pr.replace(b'authored from the bytes', b'authored from the  bytes', 1))
            S.LIBC['index'] = (S.LIBC['index'][0], S.LIBC['index'][1], alt) + S.LIBC['index'][3:]
            self.assertEqual(fails(lambda: ent(), 'frozen probe'), ['frozen probe'])
            with open(os.path.join(alt, S.LIBC_DIR + 'index.c'), 'wb') as f:                               # the probe file with one more byte
                f.write(pr + b'\n')
            self.assertEqual(fails(lambda: ent(), 'frozen probe'), ['frozen probe'])
            S.LIBC.clear(); S.LIBC.update(keep_libc)
            m2 = os.path.join(alt, 'm3p930-stage')
            with open(S.STAGE_930 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_930 = m2
            with self.assertRaises(AssertionError) as cm:
                S.precheck_935(d, ent())
            self.assertIn('pinned m3p930 manifest', str(cm.exception))
        finally:
            S.LIBC.clear(); S.LIBC.update(keep_libc)
            S.STAGE_930 = keep_st
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)

    def test_precheck_939(self):                                 # plan 939 (D247, D249-D251): the new SPARC-only file dihelp.c
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = (S.STAGE_935, S.DIHELP_PROBE)
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            self.assertEqual(S.SPARC_C[S.DIHELP], 939)
            self.assertEqual(len([k for k, v in S.SPARC_C.items() if v <= 939]), 43)
            for plan in [x for x in allowed if x < 939]:                                                     # every allowed earlier plan
                self.assertEqual(S.overlay_kind(S.DIHELP, False, plan), 'skip', plan)
            self.assertEqual(S.overlay_kind(S.DIHELP, False, 939), 'sparc_c')
            with open(os.path.join(S.DIHELP_PROBE, S.DIHELP), 'rb') as f:
                good = f.read()
            with open(S.STAGE_935 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            def ent(data=good, origin=None):
                e = dict(base)
                os.makedirs(os.path.dirname(os.path.join(d, S.DIHELP)), exist_ok=True)
                with open(os.path.join(d, S.DIHELP), 'wb') as f:
                    f.write(data)
                e[S.DIHELP] = (S.DIHELP, origin or os.path.join('07_kernel/v183.34/sparc', S.DIHELP), hashlib.sha256(data).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_939(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_939(d, ent())
            self.assertEqual(len(pre), 3)
            self.assertTrue(all(x['ok'] for x in pre))
            fails(lambda: ent(good.replace(b'0xf0005598', b'0xf0005599', 1)), 'frozen plan 938 p06')     # one byte changed
            fails(lambda: ent(origin='scratch/p938/iter/p06/dihelp.c'), 'origin is the SPARC overlay')
            k0 = sorted(base)[0]                                                                             # the first other path
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[S.DIHELP]; return e
            fails(missing, S.DIHELP)
            def missing_other():
                e = ent(); del e[k0]; return e
            fails(missing_other, k0)
            m2 = os.path.join(alt, 'm3p935-stage')
            with open(S.STAGE_935 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_935 = m2
            fails(lambda: ent(), 'pinned m3p935 manifest')
        finally:
            S.STAGE_935, S.DIHELP_PROBE = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)


    def test_precheck_941(self):                                 # plan 941 (D252-D254): the new SPARC-only assembly file sparclib.s
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = (S.STAGE_939, S.SPARCLIB_PROBE)
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            self.assertEqual(S.SPARC_C[S.SPARCLIB], 941)
            self.assertEqual(len([k for k, v in S.SPARC_C.items() if v <= 941]), 44)
            for plan in [x for x in allowed if x < 941]:                                                     # every allowed earlier plan
                self.assertEqual(S.overlay_kind(S.SPARCLIB, False, plan), 'skip', plan)
            self.assertEqual(S.overlay_kind(S.SPARCLIB, False, 941), 'sparc_c')
            for plan in (811, 939, 941):                                                                    # an unregistered .s is refused
                with self.assertRaises(AssertionError):
                    S.overlay_kind('src/machdep/i386/libc/other.s', False, plan)
            with open(os.path.join(S.SPARCLIB_PROBE, S.SPARCLIB), 'rb') as f:
                good = f.read()
            with open(S.STAGE_939 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            def ent(data=good, origin=None):
                e = dict(base)
                os.makedirs(os.path.dirname(os.path.join(d, S.SPARCLIB)), exist_ok=True)
                with open(os.path.join(d, S.SPARCLIB), 'wb') as f:
                    f.write(data)
                e[S.SPARCLIB] = (S.SPARCLIB, origin or os.path.join('07_kernel/v183.34/sparc', S.SPARCLIB), hashlib.sha256(data).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_941(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_941(d, ent())
            self.assertEqual(len(pre), 3)
            self.assertTrue(all(x['ok'] for x in pre))
            fails(lambda: ent(good.replace(b'f0005f48', b'f0005f49', 1)), 'frozen plan 940 p01')         # one byte changed
            fails(lambda: ent(origin='scratch/p940/iter/p01/sparclib.s'), 'origin is the SPARC overlay')
            k0 = sorted(base)[0]                                                                             # the first other path
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[S.SPARCLIB]; return e
            fails(missing, S.SPARCLIB)
            def missing_other():
                e = ent(); del e[k0]; return e
            fails(missing_other, k0)
            m2 = os.path.join(alt, 'm3p939-stage')
            with open(S.STAGE_939 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_939 = m2
            fails(lambda: ent(), 'pinned m3p939 manifest')
        finally:
            S.STAGE_939, S.SPARCLIB_PROBE = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)


    def test_precheck_943(self):                                 # plan 943 (D255, D256): the new SPARC-only assembly file locore.s
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = (S.STAGE_941, S.LOCORE_PROBE)
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            self.assertEqual(S.SPARC_C[S.LOCORE], 943)
            self.assertEqual(S.SPARC_C[S.SPARCLIB], 941)                                                   # the plan 941 file unchanged
            self.assertEqual(len([k for k, v in S.SPARC_C.items() if v <= 943]), 45)
            for plan in [x for x in allowed if x < 943]:                                                     # every allowed earlier plan
                self.assertEqual(S.overlay_kind(S.LOCORE, False, plan), 'skip', plan)
            self.assertEqual(S.overlay_kind(S.LOCORE, False, 943), 'sparc_c')
            self.assertEqual(S.overlay_kind(S.SPARCLIB, False, 943), 'sparc_c')
            for plan in (811, 941, 943):                                                                    # an unregistered .s is refused
                with self.assertRaises(AssertionError):
                    S.overlay_kind('src/machdep/sparc/other.s', False, plan)
            with open(os.path.join(S.LOCORE_PROBE, S.LOCORE), 'rb') as f:
                good = f.read()
            with open(S.STAGE_941 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            def ent(data=good, origin=None):
                e = dict(base)
                os.makedirs(os.path.dirname(os.path.join(d, S.LOCORE)), exist_ok=True)
                with open(os.path.join(d, S.LOCORE), 'wb') as f:
                    f.write(data)
                e[S.LOCORE] = (S.LOCORE, origin or os.path.join('07_kernel/v183.34/sparc', S.LOCORE), hashlib.sha256(data).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_943(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_943(d, ent())
            self.assertEqual(len(pre), 3)
            self.assertTrue(all(x['ok'] for x in pre))
            fails(lambda: ent(good.replace(b'.globl _scb', b'.globl _scc', 1)), 'frozen plan 942 p02')    # one byte changed
            fails(lambda: ent(origin='scratch/p942/iter/p02/locore.s'), 'origin is the SPARC overlay')
            k0 = sorted(base)[0]                                                                             # the first other path
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[S.LOCORE]; return e
            fails(missing, S.LOCORE)
            def missing_other():
                e = ent(); del e[k0]; return e
            fails(missing_other, k0)
            m2 = os.path.join(alt, 'm3p941-stage')
            with open(S.STAGE_941 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_941 = m2
            fails(lambda: ent(), 'pinned m3p941 manifest')
        finally:
            S.STAGE_941, S.LOCORE_PROBE = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)


    def test_precheck_946(self):                                 # plan 946 (D258, D259): the new SPARC-only assembly file midasm.s
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = (S.STAGE_943, S.MIDASM_PROBE)
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            self.assertEqual(S.SPARC_C[S.MIDASM], 946)
            self.assertEqual(S.SPARC_C[S.LOCORE], 943)                                                     # the plan 943 file unchanged
            self.assertEqual(S.SPARC_C[S.SPARCLIB], 941)                                                   # the plan 941 file unchanged
            self.assertEqual(len([k for k, v in S.SPARC_C.items() if v <= 946]), 46)
            for plan in [x for x in allowed if x < 946]:                                                     # every allowed earlier plan
                self.assertEqual(S.overlay_kind(S.MIDASM, False, plan), 'skip', plan)
            self.assertEqual(S.overlay_kind(S.MIDASM, False, 946), 'sparc_c')
            self.assertEqual(S.overlay_kind(S.LOCORE, False, 946), 'sparc_c')
            self.assertEqual(S.overlay_kind(S.SPARCLIB, False, 946), 'sparc_c')
            for plan in (811, 943, 946):                                                                    # an unregistered .s is refused
                with self.assertRaises(AssertionError):
                    S.overlay_kind('src/machdep/sparc/other.s', False, plan)
            with open(os.path.join(S.MIDASM_PROBE, S.MIDASM), 'rb') as f:
                good = f.read()
            with open(S.STAGE_943 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            def ent(data=good, origin=None):
                e = dict(base)
                os.makedirs(os.path.dirname(os.path.join(d, S.MIDASM)), exist_ok=True)
                with open(os.path.join(d, S.MIDASM), 'wb') as f:
                    f.write(data)
                e[S.MIDASM] = (S.MIDASM, origin or os.path.join('07_kernel/v183.34/sparc', S.MIDASM), hashlib.sha256(data).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_946(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_946(d, ent())
            self.assertEqual(len(pre), 3)
            self.assertTrue(all(x['ok'] for x in pre))
            fails(lambda: ent(good.replace(b'.globl _save_context', b'.globl _save_contexx', 1)), 'frozen plan 945 p01')    # one byte changed
            fails(lambda: ent(origin='scratch/p945/iter/p01/midasm.s'), 'origin is the SPARC overlay')
            k0 = sorted(base)[0]                                                                             # the first other path
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[S.MIDASM]; return e
            fails(missing, S.MIDASM)
            def missing_other():
                e = ent(); del e[k0]; return e
            fails(missing_other, k0)
            m2 = os.path.join(alt, 'm3p943-stage')
            with open(S.STAGE_943 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_943 = m2
            fails(lambda: ent(), 'pinned m3p943 manifest')
        finally:
            S.STAGE_943, S.MIDASM_PROBE = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)


    def test_precheck_948(self):                                 # plan 948 (D261, D262): the same-path overlay checksum_16.c (m68k NeXTMach text)
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.STAGE_946
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            self.assertEqual(S.SPARC_C[S.CKSUM], 948)
            self.assertEqual((S.SPARC_C[S.MIDASM], S.SPARC_C[S.LOCORE], S.SPARC_C[S.SPARCLIB]), (946, 943, 941))       # earlier files unchanged
            self.assertEqual(len([k for k, v in S.SPARC_C.items() if v <= 948]), 47)
            self.assertNotIn(S.UFS, S.SPARC_C)                                                              # the main ufs_machdep.c needs no overlay
            for plan in [x for x in allowed if x < 948]:
                self.assertEqual(S.overlay_kind(S.CKSUM, False, plan), 'skip', plan)
            self.assertEqual(S.overlay_kind(S.CKSUM, False, 948), 'sparc_c')
            for plan in (811, 946, 948):                                                                    # an unregistered .s is refused
                with self.assertRaises(AssertionError):
                    S.overlay_kind('src/machdep/sparc/other.s', False, plan)
            with open('07_kernel/src/machdep/m68k/checksum_16.c', 'rb') as f:
                good = f.read()
            with open(S.STAGE_946 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            def ent(data=good, origin=None):
                e = dict(base)
                os.makedirs(os.path.dirname(os.path.join(d, S.CKSUM)), exist_ok=True)
                with open(os.path.join(d, S.CKSUM), 'wb') as f:
                    f.write(data)
                e[S.CKSUM] = (S.CKSUM, origin or os.path.join('07_kernel/v183.34/sparc', S.CKSUM), hashlib.sha256(data).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_948(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_948(d, ent())
            self.assertEqual(len(pre), 4)
            self.assertTrue(all(x['ok'] for x in pre))
            fails(lambda: ent(good.replace(b'checksum_16', b'checksum_17', 1)), 'm68k 07 file byte for byte')   # one byte changed
            fails(lambda: ent(origin='07_kernel/src/machdep/m68k/checksum_16.c'), 'origin is the SPARC overlay')
            k0 = sorted(k for k in base if k not in (S.CKSUM, S.UFS))[0]
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[k0]; return e
            fails(missing, k0)
            def ufs_origin():
                e = ent(); e[S.UFS] = (S.UFS, '07_kernel/v183.34/sparc/' + S.UFS, e[S.UFS][2]); return e
            fails(ufs_origin, 'the 07 main file')
            def unchanged():
                e = ent(); e[S.CKSUM] = base[S.CKSUM]; return e
            fails(unchanged, '[]')
            m2 = os.path.join(alt, 'm3p946-stage')
            with open(S.STAGE_946 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_946 = m2
            fails(lambda: ent(), 'pinned m3p946 manifest')
        finally:
            S.STAGE_946 = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)

    def test_precheck_950(self):                                 # plan 950 (D263, D264): four same-path overlays (the plan 949 candidates)
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.STAGE_948
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            self.assertEqual(sorted(k for k, v in S.SPARC_C.items() if v == 950), sorted(S.MD4))
            self.assertEqual(len([k for k, v in S.SPARC_C.items() if v <= 950]), 51)
            self.assertEqual((S.SPARC_C[S.CKSUM], S.SPARC_C[S.MIDASM]), (948, 946))                         # earlier files unchanged
            for k in S.MD4:
                for plan in [x for x in allowed if x < 950]:
                    self.assertEqual(S.overlay_kind(k, False, plan), 'skip', (k, plan))
                self.assertEqual(S.overlay_kind(k, False, 950), 'sparc_c')
            for plan in (811, 948, 950):                                                                    # an unregistered .s is refused
                with self.assertRaises(AssertionError):
                    S.overlay_kind('src/machdep/sparc/other.s', False, plan)
            with open(S.STAGE_948 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            good = {k: open(os.path.join(S.MD4_PROBE, k), 'rb').read() for k in S.MD4}
            def ent(over=None, origin=None):
                e = dict(base)
                for k in S.MD4:
                    data = (over or {}).get(k, good[k])
                    os.makedirs(os.path.dirname(os.path.join(d, k)), exist_ok=True)
                    with open(os.path.join(d, k), 'wb') as f:
                        f.write(data)
                    e[k] = (k, (origin or {}).get(k, os.path.join('07_kernel/v183.34/sparc', k)), hashlib.sha256(data).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_950(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_950(d, ent())
            self.assertEqual(len(pre), 8)
            self.assertTrue(all(x['ok'] for x in pre))
            km = 'src/machdep/i386/kern_machdep.c'
            fails(lambda: ent(over={km: good[km].replace(b'cpu_subtype', b'cpu_subtypx', 1)}), 'pinned plan 949 candidate')    # one byte changed
            fails(lambda: ent(origin={km: '07_kernel/' + km}), 'origin is the SPARC overlay')
            k0 = sorted(k for k in base if k not in S.MD4)[0]
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[k0]; return e
            fails(missing, k0)
            def one_unchanged():
                e = ent(); e[km] = base[km]; return e
            fails(one_unchanged, 'src/machdep/i386/')
            m2 = os.path.join(alt, 'm3p948-stage')
            with open(S.STAGE_948 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_948 = m2
            fails(lambda: ent(), 'pinned m3p948 manifest')
        finally:
            S.STAGE_948 = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)

    def test_precheck_953(self):                                 # plan 953 (D265-D267): the same-path in_cksum overlay
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.STAGE_950
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            k = 'src/machdep/i386/in_cksum.c'
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 953), [k])
            self.assertEqual(sorted(S.CK953), [k])
            self.assertEqual(len([x for x, v in S.SPARC_C.items() if v <= 953]), 52)
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 950), sorted(S.MD4))                # earlier files unchanged
            for plan in [x for x in allowed if x < 953]:
                self.assertEqual(S.overlay_kind(k, False, plan), 'skip', plan)
            self.assertEqual(S.overlay_kind(k, False, 953), 'sparc_c')
            with open(S.STAGE_950 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            good = open(os.path.join('07_kernel/v183.34/sparc', k), 'rb').read()
            self.assertEqual(hashlib.sha256(good).hexdigest(), S.CK953[k])
            def ent(data=None, origin=None):
                e = dict(base)
                b = good if data is None else data
                os.makedirs(os.path.dirname(os.path.join(d, k)), exist_ok=True)
                with open(os.path.join(d, k), 'wb') as f:
                    f.write(b)
                e[k] = (k, origin or os.path.join('07_kernel/v183.34/sparc', k), hashlib.sha256(b).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_953(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_953(d, ent())
            self.assertEqual(len(pre), 2)
            self.assertTrue(all(x['ok'] for x in pre))
            fails(lambda: ent(data=good.replace(b'mlen >> 1', b'mlen >> 2', 1)), 'pinned plan 953 text')        # one byte changed
            fails(lambda: ent(origin='07_kernel/' + k), 'origin is the SPARC overlay')
            k0 = sorted(x for x in base if x != k)[0]
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[k0]; return e
            fails(missing, k0)
            def unchanged():
                e = ent(); e[k] = base[k]; return e
            fails(unchanged, '[]')
            m2 = os.path.join(alt, 'm3p950-stage')
            with open(S.STAGE_950 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_950 = m2
            fails(lambda: ent(), 'pinned m3p950 manifest')
        finally:
            S.STAGE_950 = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)

    def test_precheck_957(self):                                 # plan 957 (D270, D271): four added SPARC overlay files under src/machdep/sparc
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.STAGE_953
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            ks = sorted(S.SM957)
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 957), ks)
            self.assertEqual(ks, ['src/machdep/sparc/%s.c' % u for u in ('APM', 'miniMonMachdep', 'next_exception', 'next_table')])
            self.assertEqual(len([x for x, v in S.SPARC_C.items() if v <= 957]), 56)
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 953), sorted(S.CK953))                # earlier files unchanged
            for k in ks:
                for plan in [x for x in allowed if x < 957]:
                    self.assertEqual(S.overlay_kind(k, False, plan), 'skip', (k, plan))
                self.assertEqual(S.overlay_kind(k, False, 957), 'sparc_c')
            with open(S.STAGE_953 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            good = {k: open(os.path.join('07_kernel/v183.34/sparc', k), 'rb').read() for k in ks}
            self.assertEqual({k: hashlib.sha256(v).hexdigest() for k, v in good.items()}, S.SM957)
            def ent(over=None, origin=None, drop=()):
                e = dict(base)
                for k in ks:
                    if k in drop:
                        continue
                    b = (over or {}).get(k, good[k])
                    os.makedirs(os.path.dirname(os.path.join(d, k)), exist_ok=True)
                    with open(os.path.join(d, k), 'wb') as f:
                        f.write(b)
                    e[k] = (k, (origin or {}).get(k, os.path.join('07_kernel/v183.34/sparc', k)), hashlib.sha256(b).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_957(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_957(d, ent())
            self.assertEqual(len(pre), 12)
            self.assertTrue(all(x['ok'] for x in pre))
            ka = 'src/machdep/sparc/APM.c'
            fails(lambda: ent(over={ka: good[ka].replace(b'PM_R_UNSUPPORTED', b'PM_R_UNSUPPORTEX', 1)}), 'pinned plan 957 text')   # one byte changed
            fails(lambda: ent(origin={ka: '07_kernel/' + ka}), 'origin is the SPARC overlay')
            fails(lambda: ent(drop=(ka,)), ka)                                                                 # an added file missing
            k0 = sorted(base)[0]
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[k0]; return e
            fails(missing, k0)
            m2 = os.path.join(alt, 'm3p953-stage')
            with open(S.STAGE_953 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_953 = m2
            fails(lambda: ent(), 'pinned m3p953 manifest')
        finally:
            S.STAGE_953 = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)

    def test_precheck_959(self):                                 # plan 959 (D272, D273): one added SPARC overlay file src/machdep/sparc/unix_startup.c
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.STAGE_957
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 959][-2:], [957, 959])        # plan 961: the plan 959 end-position form
            ks = sorted(S.US959)
            self.assertEqual(ks, ['src/machdep/sparc/unix_startup.c'])
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 959), ks)
            self.assertEqual(len([v for v in S.SPARC_C.values() if v <= 959]), 57)     # plan 961: the plan 959 end-position form
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 957), sorted(S.SM957))                # earlier files unchanged
            for k in ks:
                for plan in [x for x in allowed if x < 959]:
                    self.assertEqual(S.overlay_kind(k, False, plan), 'skip', (k, plan))
                self.assertEqual(S.overlay_kind(k, False, 959), 'sparc_c')
            with open(S.STAGE_957 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            self.assertFalse(set(ks) & set(base))
            good = {k: open(os.path.join('07_kernel/v183.34/sparc', k), 'rb').read() for k in ks}
            self.assertEqual({k: hashlib.sha256(v).hexdigest() for k, v in good.items()}, S.US959)
            def ent(over=None, origin=None, drop=()):
                e = dict(base)
                for k in ks:
                    if k in drop:
                        continue
                    b = (over or {}).get(k, good[k])
                    os.makedirs(os.path.dirname(os.path.join(d, k)), exist_ok=True)
                    with open(os.path.join(d, k), 'wb') as f:
                        f.write(b)
                    e[k] = (k, (origin or {}).get(k, os.path.join('07_kernel/v183.34/sparc', k)), hashlib.sha256(b).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_959(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_959(d, ent())
            self.assertEqual(len(pre), 3)
            self.assertTrue(all(x['ok'] for x in pre))
            ka = ks[0]
            fails(lambda: ent(over={ka: good[ka].replace(b'startup_early: no memory', b'startup_early: no memorx', 1)}), 'pinned plan 959 text')   # one byte changed
            fails(lambda: ent(origin={ka: '07_kernel/' + ka}), 'origin is the SPARC overlay')
            fails(lambda: ent(drop=(ka,)), ka)                                                                 # the added file missing
            k0 = sorted(base)[0]
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[k0]; return e
            fails(missing, k0)
            m2 = os.path.join(alt, 'm3p957-stage')
            with open(S.STAGE_957 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_957 = m2
            fails(lambda: ent(), 'pinned m3p957 manifest')
        finally:
            S.STAGE_957 = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)

    def test_precheck_961(self):                                 # plan 961 (D274, D275): two added SPARC overlay assembly files
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.STAGE_959
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 961][-2:], [959, 961])
            ks = sorted(S.C3961)
            self.assertEqual(ks, ['src/bsd/dev/sparc/EventShmemLock.s', 'src/machdep/sparc/zsasm.s'])
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 961), ks)
            self.assertEqual(len([v for v in S.SPARC_C.values() if v <= 961]), 59)
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 959), sorted(S.US959))                # earlier files unchanged
            for k in ks:
                for plan in [x for x in allowed if x < 961]:
                    self.assertEqual(S.overlay_kind(k, False, plan), 'skip', (k, plan))
                self.assertEqual(S.overlay_kind(k, False, 961), 'sparc_c')
            with open(S.STAGE_959 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            self.assertFalse(set(ks) & set(base))
            good = {k: open(os.path.join('07_kernel/v183.34/sparc', k), 'rb').read() for k in ks}
            self.assertEqual({k: hashlib.sha256(v).hexdigest() for k, v in good.items()}, S.C3961)
            def ent(over=None, origin=None, drop=()):
                e = dict(base)
                for k in ks:
                    if k in drop:
                        continue
                    b = (over or {}).get(k, good[k])
                    os.makedirs(os.path.dirname(os.path.join(d, k)), exist_ok=True)
                    with open(os.path.join(d, k), 'wb') as f:
                        f.write(b)
                    e[k] = (k, (origin or {}).get(k, os.path.join('07_kernel/v183.34/sparc', k)), hashlib.sha256(b).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_961(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_961(d, ent())
            self.assertEqual(len(pre), 6)
            self.assertTrue(all(x['ok'] for x in pre))
            for ka, name in zip(ks, (b'_ev_try_lock:', b'_zszwrite:')):
                self.assertEqual(good[ka].count(name), 1)
                fails(lambda: ent(over={ka: good[ka].replace(name, name[:-2] + b'x:', 1)}), 'pinned plan 961 text')   # one byte changed
                fails(lambda: ent(origin={ka: '07_kernel/' + ka}), 'origin is the SPARC overlay')
                fails(lambda: ent(drop=(ka,)), ka)                                                             # an added file missing
            k0 = sorted(base)[0]
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[k0]; return e
            fails(missing, k0)
            m2 = os.path.join(alt, 'm3p959-stage')
            with open(S.STAGE_959 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_959 = m2
            fails(lambda: ent(), 'pinned m3p959 manifest')
        finally:
            S.STAGE_959 = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)

    def test_precheck_964(self):                                 # plan 964 (D277-D279): two added SPARC overlay C files
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.STAGE_961
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 964][-2:], [961, 964])
            ks = sorted(S.KS964)
            self.assertEqual(ks, ['src/machdep/sparc/kern_softint.c', 'src/machdep/sparc/machdep.c'])
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 964), ks)
            self.assertEqual(len([v for v in S.SPARC_C.values() if v <= 964]), 61)
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 961), sorted(S.C3961))                # earlier files unchanged
            for k in ks:
                for plan in [x for x in allowed if x < 964]:
                    self.assertEqual(S.overlay_kind(k, False, plan), 'skip', (k, plan))
                self.assertEqual(S.overlay_kind(k, False, 964), 'sparc_c')
            with open(S.STAGE_961 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            self.assertFalse(set(ks) & set(base))
            good = {k: open(os.path.join('07_kernel/v183.34/sparc', k), 'rb').read() for k in ks}
            self.assertEqual({k: hashlib.sha256(v).hexdigest() for k, v in good.items()}, S.KS964)
            def ent(over=None, origin=None, drop=()):
                e = dict(base)
                for k in ks:
                    if k in drop:
                        continue
                    b = (over or {}).get(k, good[k])
                    os.makedirs(os.path.dirname(os.path.join(d, k)), exist_ok=True)
                    with open(os.path.join(d, k), 'wb') as f:
                        f.write(b)
                    e[k] = (k, (origin or {}).get(k, os.path.join('07_kernel/v183.34/sparc', k)), hashlib.sha256(b).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_964(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_964(d, ent())
            self.assertEqual(len(pre), 6)
            self.assertTrue(all(x['ok'] for x in pre))
            for ka, name in zip(ks, (b'softint()\n', b'system_power_down()\n')):
                self.assertEqual(good[ka].count(name), 1)
                fails(lambda: ent(over={ka: good[ka].replace(name, name[:-2] + b'x\n', 1)}), 'pinned plan 964 text')   # one byte changed
                fails(lambda: ent(origin={ka: '07_kernel/' + ka}), 'origin is the SPARC overlay')
                fails(lambda: ent(drop=(ka,)), ka)                                                             # an added file missing
            k0 = sorted(base)[0]
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[k0]; return e
            fails(missing, k0)
            m2 = os.path.join(alt, 'm3p961-stage')
            with open(S.STAGE_961 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_961 = m2
            fails(lambda: ent(), 'pinned m3p961 manifest')
        finally:
            S.STAGE_961 = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)

    def test_precheck_966(self):                                 # plan 966 (D282, D283): one added SPARC overlay C file
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.STAGE_964
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 966][-2:], [964, 966])
            ks = sorted(S.IC966)
            self.assertEqual(ks, ['src/machdep/sparc/intr_iom.c'])
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 966), ks)
            self.assertEqual(len([v for v in S.SPARC_C.values() if v <= 966]), 62)
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 964), sorted(S.KS964))                # earlier files unchanged
            for k in ks:
                for plan in [x for x in allowed if x < 966]:
                    self.assertEqual(S.overlay_kind(k, False, plan), 'skip', (k, plan))
                self.assertEqual(S.overlay_kind(k, False, 966), 'sparc_c')
            with open(S.STAGE_964 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            self.assertFalse(set(ks) & set(base))
            good = {k: open(os.path.join('07_kernel/v183.34/sparc', k), 'rb').read() for k in ks}
            self.assertEqual({k: hashlib.sha256(v).hexdigest() for k, v in good.items()}, S.IC966)
            def ent(over=None, origin=None, drop=()):
                e = dict(base)
                for k in ks:
                    if k in drop:
                        continue
                    b = (over or {}).get(k, good[k])
                    os.makedirs(os.path.dirname(os.path.join(d, k)), exist_ok=True)
                    with open(os.path.join(d, k), 'wb') as f:
                        f.write(b)
                    e[k] = (k, (origin or {}).get(k, os.path.join('07_kernel/v183.34/sparc', k)), hashlib.sha256(b).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_966(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_966(d, ent())
            self.assertEqual(len(pre), 3)
            self.assertTrue(all(x['ok'] for x in pre))
            ka, name = ks[0], b'iom_init()\n'
            self.assertEqual(good[ka].count(name), 1)
            fails(lambda: ent(over={ka: good[ka].replace(name, name[:-2] + b'x\n', 1)}), 'pinned plan 966 text')       # one byte changed
            fails(lambda: ent(origin={ka: '07_kernel/' + ka}), 'origin is the SPARC overlay')
            fails(lambda: ent(drop=(ka,)), ka)                                                                 # the added file missing
            k0 = sorted(base)[0]
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[k0]; return e
            fails(missing, k0)
            m2 = os.path.join(alt, 'm3p964-stage')
            with open(S.STAGE_964 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_964 = m2
            fails(lambda: ent(), 'pinned m3p964 manifest')
        finally:
            S.STAGE_964 = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)

    def test_precheck_968(self):                                 # plan 968 (D286): one added SPARC overlay C file
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.STAGE_966
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 968][-2:], [966, 968])
            ks = sorted(S.ED968)
            self.assertEqual(ks, ['src/bsd/dev/sparc/espdma.c'])
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 968), ks)
            self.assertEqual(len([v for v in S.SPARC_C.values() if v <= 968]), 63)
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 966), sorted(S.IC966))                # earlier files unchanged
            for k in ks:
                for plan in [x for x in allowed if x < 968]:
                    self.assertEqual(S.overlay_kind(k, False, plan), 'skip', (k, plan))
                self.assertEqual(S.overlay_kind(k, False, 968), 'sparc_c')
            with open(S.STAGE_966 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            self.assertFalse(set(ks) & set(base))
            good = {k: open(os.path.join('07_kernel/v183.34/sparc', k), 'rb').read() for k in ks}
            self.assertEqual({k: hashlib.sha256(v).hexdigest() for k, v in good.items()}, S.ED968)
            def ent(over=None, origin=None, drop=()):
                e = dict(base)
                for k in ks:
                    if k in drop:
                        continue
                    b = (over or {}).get(k, good[k])
                    os.makedirs(os.path.dirname(os.path.join(d, k)), exist_ok=True)
                    with open(os.path.join(d, k), 'wb') as f:
                        f.write(b)
                    e[k] = (k, (origin or {}).get(k, os.path.join('07_kernel/v183.34/sparc', k)), hashlib.sha256(b).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_968(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_968(d, ent())
            self.assertEqual(len(pre), 3)
            self.assertTrue(all(x['ok'] for x in pre))
            ka, name = ks[0], b'espdmaintr()\n'
            self.assertEqual(good[ka].count(name), 1)
            fails(lambda: ent(over={ka: good[ka].replace(name, name[:-2] + b'x\n', 1)}), 'pinned plan 968 text')       # one byte changed
            fails(lambda: ent(origin={ka: '07_kernel/' + ka}), 'origin is the SPARC overlay')
            fails(lambda: ent(drop=(ka,)), ka)                                                                 # the added file missing
            k0 = sorted(base)[0]
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[k0]; return e
            fails(missing, k0)
            m2 = os.path.join(alt, 'm3p966-stage')
            with open(S.STAGE_966 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_966 = m2
            fails(lambda: ent(), 'pinned m3p966 manifest')
        finally:
            S.STAGE_966 = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)

    def test_precheck_972(self):                                 # plan 972 (D290): one added SPARC overlay C file
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.STAGE_968
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 972][-2:], [968, 972])
            ks = sorted(S.ZC972)
            self.assertEqual(ks, ['src/bsd/dev/sparc/zs_common.c'])
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 972), ks)
            self.assertEqual(len([v for v in S.SPARC_C.values() if v <= 972]), 64)
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 968), sorted(S.ED968))                # earlier files unchanged
            for k in ks:
                for plan in [x for x in allowed if x < 972]:
                    self.assertEqual(S.overlay_kind(k, False, plan), 'skip', (k, plan))
                self.assertEqual(S.overlay_kind(k, False, 972), 'sparc_c')
            with open(S.STAGE_968 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            self.assertFalse(set(ks) & set(base))
            good = {k: open(os.path.join('07_kernel/v183.34/sparc', k), 'rb').read() for k in ks}
            self.assertEqual({k: hashlib.sha256(v).hexdigest() for k, v in good.items()}, S.ZC972)
            def ent(over=None, origin=None, drop=()):
                e = dict(base)
                for k in ks:
                    if k in drop:
                        continue
                    b = (over or {}).get(k, good[k])
                    os.makedirs(os.path.dirname(os.path.join(d, k)), exist_ok=True)
                    with open(os.path.join(d, k), 'wb') as f:
                        f.write(b)
                    e[k] = (k, (origin or {}).get(k, os.path.join('07_kernel/v183.34/sparc', k)), hashlib.sha256(b).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_972(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_972(d, ent())
            self.assertEqual(len(pre), 3)
            self.assertTrue(all(x['ok'] for x in pre))
            ka, name = ks[0], b'zsstealkey()\n'
            self.assertEqual(good[ka].count(name), 1)
            fails(lambda: ent(over={ka: good[ka].replace(name, name[:-2] + b'x\n', 1)}), 'pinned plan 972 text')       # one byte changed
            fails(lambda: ent(origin={ka: '07_kernel/' + ka}), 'origin is the SPARC overlay')
            fails(lambda: ent(drop=(ka,)), ka)                                                                 # the added file missing
            k0 = sorted(base)[0]
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[k0]; return e
            fails(missing, k0)
            m2 = os.path.join(alt, 'm3p968-stage')
            with open(S.STAGE_968 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_968 = m2
            fails(lambda: ent(), 'pinned m3p968 manifest')
        finally:
            S.STAGE_968 = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)

    def test_precheck_974(self):                                 # plan 974 (D294): one added SPARC overlay C file
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.STAGE_972
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 974][-2:], [972, 974])
            ks = sorted(S.ZA974)
            self.assertEqual(ks, ['src/bsd/dev/sparc/zs_async.c'])
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 974), ks)
            self.assertEqual(len([v for v in S.SPARC_C.values() if v <= 974]), 65)
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 972), sorted(S.ZC972))                # earlier files unchanged
            for k in ks:
                for plan in [x for x in allowed if x < 974]:
                    self.assertEqual(S.overlay_kind(k, False, plan), 'skip', (k, plan))
                self.assertEqual(S.overlay_kind(k, False, 974), 'sparc_c')
            with open(S.STAGE_972 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            self.assertFalse(set(ks) & set(base))
            good = {k: open(os.path.join('07_kernel/v183.34/sparc', k), 'rb').read() for k in ks}
            self.assertEqual({k: hashlib.sha256(v).hexdigest() for k, v in good.items()}, S.ZA974)
            def ent(over=None, origin=None, drop=()):
                e = dict(base)
                for k in ks:
                    if k in drop:
                        continue
                    b = (over or {}).get(k, good[k])
                    os.makedirs(os.path.dirname(os.path.join(d, k)), exist_ok=True)
                    with open(os.path.join(d, k), 'wb') as f:
                        f.write(b)
                    e[k] = (k, (origin or {}).get(k, os.path.join('07_kernel/v183.34/sparc', k)), hashlib.sha256(b).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_974(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_974(d, ent())
            self.assertEqual(len(pre), 3)
            self.assertTrue(all(x['ok'] for x in pre))
            ka, name = ks[0], b'zsa_process(za)\n'
            self.assertEqual(good[ka].count(name), 1)
            fails(lambda: ent(over={ka: good[ka].replace(name, name[:-2] + b'x\n', 1)}), 'pinned plan 974 text')       # one byte changed
            fails(lambda: ent(origin={ka: '07_kernel/' + ka}), 'origin is the SPARC overlay')
            fails(lambda: ent(drop=(ka,)), ka)                                                                 # the added file missing
            k0 = sorted(base)[0]
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[k0]; return e
            fails(missing, k0)
            m2 = os.path.join(alt, 'm3p972-stage')
            with open(S.STAGE_972 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_972 = m2
            fails(lambda: ent(), 'pinned m3p972 manifest')
        finally:
            S.STAGE_972 = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)

    def test_precheck_977(self):                                 # plan 977 (D298): two added SPARC overlay C files
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.STAGE_974
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 977][-2:], [974, 977])
            ks = sorted(S.SC977)
            self.assertEqual(ks, ['src/bsd/dev/sparc/scsi_control.c', 'src/bsd/dev/sparc/scsi_transport.c'])
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 977), ks)
            self.assertEqual(len([v for v in S.SPARC_C.values() if v <= 977]), 67)
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 974), sorted(S.ZA974))                # earlier files unchanged
            for k in ks:
                for plan in [x for x in allowed if x < 977]:
                    self.assertEqual(S.overlay_kind(k, False, plan), 'skip', (k, plan))
                self.assertEqual(S.overlay_kind(k, False, 977), 'sparc_c')
            with open(S.STAGE_974 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            self.assertFalse(set(ks) & set(base))
            good = {k: open(os.path.join('07_kernel/v183.34/sparc', k), 'rb').read() for k in ks}
            self.assertEqual({k: hashlib.sha256(v).hexdigest() for k, v in good.items()}, S.SC977)
            def ent(over=None, origin=None, drop=()):
                e = dict(base)
                for k in ks:
                    if k in drop:
                        continue
                    b = (over or {}).get(k, good[k])
                    os.makedirs(os.path.dirname(os.path.join(d, k)), exist_ok=True)
                    with open(os.path.join(d, k), 'wb') as f:
                        f.write(b)
                    e[k] = (k, (origin or {}).get(k, os.path.join('07_kernel/v183.34/sparc', k)), hashlib.sha256(b).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_977(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_977(d, ent())
            self.assertEqual(len(pre), 6)
            self.assertTrue(all(x['ok'] for x in pre))
            ka, name = ks[0], b'return (*ap->a_ops->getcap)(ap, cap, whom);\n'
            self.assertEqual(good[ka].count(name), 1)
            fails(lambda: ent(over={ka: good[ka].replace(name, name[:-2] + b'x\n', 1)}), 'pinned plan 977 text')       # one byte changed
            kb, name_b = ks[1], b'return (*pkt->p_tran->transport)(pkt);\n'
            self.assertEqual(good[kb].count(name_b), 1)
            fails(lambda: ent(over={kb: good[kb].replace(name_b, name_b[:-2] + b'x\n', 1)}), 'pinned plan 977 text')  # the second file
            fails(lambda: ent(drop=(kb,)), kb)
            fails(lambda: ent(origin={ka: '07_kernel/' + ka}), 'origin is the SPARC overlay')
            fails(lambda: ent(drop=(ka,)), ka)                                                                 # the added file missing
            k0 = sorted(base)[0]
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[k0]; return e
            fails(missing, k0)
            m2 = os.path.join(alt, 'm3p974-stage')
            with open(S.STAGE_974 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_974 = m2
            fails(lambda: ent(), 'pinned m3p974 manifest')
        finally:
            S.STAGE_974 = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)

    def test_precheck_979(self):                                 # plan 979 (D302, D303): one added SPARC overlay C file
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.STAGE_977
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 979][-2:], [977, 979])
            ks = sorted(S.SCC979)
            self.assertEqual(ks, ['src/bsd/dev/sparc/scsi_config.c'])
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 979), ks)
            self.assertEqual(len([v for v in S.SPARC_C.values() if v <= 979]), 68)
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 977), sorted(S.SC977))                # earlier files unchanged
            for k in ks:
                for plan in [x for x in allowed if x < 979]:
                    self.assertEqual(S.overlay_kind(k, False, plan), 'skip', (k, plan))
                self.assertEqual(S.overlay_kind(k, False, 979), 'sparc_c')
            with open(S.STAGE_977 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            self.assertFalse(set(ks) & set(base))
            good = {k: open(os.path.join('07_kernel/v183.34/sparc', k), 'rb').read() for k in ks}
            self.assertEqual({k: hashlib.sha256(v).hexdigest() for k, v in good.items()}, S.SCC979)
            def ent(over=None, origin=None, drop=()):
                e = dict(base)
                for k in ks:
                    if k in drop:
                        continue
                    b = (over or {}).get(k, good[k])
                    os.makedirs(os.path.dirname(os.path.join(d, k)), exist_ok=True)
                    with open(os.path.join(d, k), 'wb') as f:
                        f.write(b)
                    e[k] = (k, (origin or {}).get(k, os.path.join('07_kernel/v183.34/sparc', k)), hashlib.sha256(b).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_979(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_979(d, ent())
            self.assertEqual(len(pre), 3)
            self.assertTrue(all(x['ok'] for x in pre))
            ka, name = ks[0], b'scsa_Transport = tran;\n'
            self.assertEqual(good[ka].count(name), 1)
            fails(lambda: ent(over={ka: good[ka].replace(name, name[:-2] + b'x\n', 1)}), 'pinned plan 979 text')       # one byte changed
            fails(lambda: ent(origin={ka: '07_kernel/' + ka}), 'origin is the SPARC overlay')
            fails(lambda: ent(drop=(ka,)), ka)                                                                 # the added file missing
            k0 = sorted(base)[0]
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[k0]; return e
            fails(missing, k0)
            m2 = os.path.join(alt, 'm3p977-stage')
            with open(S.STAGE_977 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_977 = m2
            fails(lambda: ent(), 'pinned m3p977 manifest')
        finally:
            S.STAGE_977 = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)

    def test_precheck_981(self):                                 # plan 981 (D304, D305): one added SPARC overlay C file
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.STAGE_979
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 981][-2:], [979, 981])
            ks = sorted(S.SRS981)
            self.assertEqual(ks, ['src/bsd/dev/sparc/scsi_resource.c'])
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 981), ks)
            self.assertEqual(len([v for v in S.SPARC_C.values() if v <= 981]), 69)
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 979), sorted(S.SCC979))                # earlier files unchanged
            for k in ks:
                for plan in [x for x in allowed if x < 981]:
                    self.assertEqual(S.overlay_kind(k, False, plan), 'skip', (k, plan))
                self.assertEqual(S.overlay_kind(k, False, 981), 'sparc_c')
            with open(S.STAGE_979 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            self.assertFalse(set(ks) & set(base))
            good = {k: open(os.path.join('07_kernel/v183.34/sparc', k), 'rb').read() for k in ks}
            self.assertEqual({k: hashlib.sha256(v).hexdigest() for k, v in good.items()}, S.SRS981)
            def ent(over=None, origin=None, drop=()):
                e = dict(base)
                for k in ks:
                    if k in drop:
                        continue
                    b = (over or {}).get(k, good[k])
                    os.makedirs(os.path.dirname(os.path.join(d, k)), exist_ok=True)
                    with open(os.path.join(d, k), 'wb') as f:
                        f.write(b)
                    e[k] = (k, (origin or {}).get(k, os.path.join('07_kernel/v183.34/sparc', k)), hashlib.sha256(b).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_981(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_981(d, ent())
            self.assertEqual(len(pre), 3)
            self.assertTrue(all(x['ok'] for x in pre))
            ka, name = ks[0], b'static struct sc_cbq\tscsi_dma_cbq;\n'
            self.assertEqual(good[ka].count(name), 1)
            fails(lambda: ent(over={ka: good[ka].replace(name, name[:-2] + b'x\n', 1)}), 'pinned plan 981 text')       # one byte changed
            fails(lambda: ent(origin={ka: '07_kernel/' + ka}), 'origin is the SPARC overlay')
            fails(lambda: ent(drop=(ka,)), ka)                                                                 # the added file missing
            k0 = sorted(base)[0]
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[k0]; return e
            fails(missing, k0)
            m2 = os.path.join(alt, 'm3p979-stage')
            with open(S.STAGE_979 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_979 = m2
            fails(lambda: ent(), 'pinned m3p979 manifest')
        finally:
            S.STAGE_979 = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)

    def test_precheck_987(self):                                 # plan 987 (D321, D322): four added SPARC overlay C files
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.STAGE_981
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 987][-2:], [981, 987])
            ks = sorted(S.FB987)
            self.assertEqual(ks, ['src/bsd/dev/sparc/cg14.c', 'src/bsd/dev/sparc/fbutil.c', 'src/bsd/dev/sparc/s24.c', 'src/bsd/dev/sparc/sx.c'])
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 987), ks)
            self.assertEqual(len([v for v in S.SPARC_C.values() if v <= 987]), 73)
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 981), sorted(S.SRS981))                # earlier files unchanged
            for k in ks:
                for plan in [x for x in allowed if x < 987]:
                    self.assertEqual(S.overlay_kind(k, False, plan), 'skip', (k, plan))
                self.assertEqual(S.overlay_kind(k, False, 987), 'sparc_c')
            with open(S.STAGE_981 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            self.assertFalse(set(ks) & set(base))
            good = {k: open(os.path.join('07_kernel/v183.34/sparc', k), 'rb').read() for k in ks}
            self.assertEqual({k: hashlib.sha256(v).hexdigest() for k, v in good.items()}, S.FB987)
            def ent(over=None, origin=None, drop=()):
                e = dict(base)
                for k in ks:
                    if k in drop:
                        continue
                    b = (over or {}).get(k, good[k])
                    os.makedirs(os.path.dirname(os.path.join(d, k)), exist_ok=True)
                    with open(os.path.join(d, k), 'wb') as f:
                        f.write(b)
                    e[k] = (k, (origin or {}).get(k, os.path.join('07_kernel/v183.34/sparc', k)), hashlib.sha256(b).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_987(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_987(d, ent())
            self.assertEqual(len(pre), 12)
            self.assertTrue(all(x['ok'] for x in pre))
            ka, name = 'src/bsd/dev/sparc/cg14.c', b'int\tncg14;\n'
            self.assertEqual(good[ka].count(name), 1)
            fails(lambda: ent(over={ka: good[ka].replace(name, name[:-2] + b'x\n', 1)}), 'pinned plan 987 text')       # one byte changed
            fails(lambda: ent(origin={ka: '07_kernel/' + ka}), 'origin is the SPARC overlay')
            fails(lambda: ent(drop=(ka,)), ka)                                                                 # the added file missing
            k0 = sorted(base)[0]
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[k0]; return e
            fails(missing, k0)
            m2 = os.path.join(alt, 'm3p981-stage')
            with open(S.STAGE_981 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_981 = m2
            fails(lambda: ent(), 'pinned m3p981 manifest')
        finally:
            S.STAGE_981 = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)

    def test_precheck_989(self):                                 # plan 989 (D323, D324): one added SPARC overlay C file
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.STAGE_987
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 989][-2:], [987, 989])
            ks = sorted(S.SG989)
            self.assertEqual(ks, ['src/machdep/sparc/unix_signal.c'])
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 989), ks)
            self.assertEqual(len([v for v in S.SPARC_C.values() if v <= 989]), 74)
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 987), sorted(S.FB987))                # earlier files unchanged
            for k in ks:
                for plan in [x for x in allowed if x < 989]:
                    self.assertEqual(S.overlay_kind(k, False, plan), 'skip', (k, plan))
                self.assertEqual(S.overlay_kind(k, False, 989), 'sparc_c')
            with open(S.STAGE_987 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            self.assertFalse(set(ks) & set(base))
            good = {k: open(os.path.join('07_kernel/v183.34/sparc', k), 'rb').read() for k in ks}
            self.assertEqual({k: hashlib.sha256(v).hexdigest() for k, v in good.items()}, S.SG989)
            def ent(over=None, origin=None, drop=()):
                e = dict(base)
                for k in ks:
                    if k in drop:
                        continue
                    b = (over or {}).get(k, good[k])
                    os.makedirs(os.path.dirname(os.path.join(d, k)), exist_ok=True)
                    with open(os.path.join(d, k), 'wb') as f:
                        f.write(b)
                    e[k] = (k, (origin or {}).get(k, os.path.join('07_kernel/v183.34/sparc', k)), hashlib.sha256(b).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_989(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_989(d, ent())
            self.assertEqual(len(pre), 3)
            self.assertTrue(all(x['ok'] for x in pre))
            ka, name = 'src/machdep/sparc/unix_signal.c', b'\tint\t\t\t\toonstack;\n'
            self.assertEqual(good[ka].count(name), 1)
            fails(lambda: ent(over={ka: good[ka].replace(name, name[:-2] + b'x\n', 1)}), 'pinned plan 989 text')       # one byte changed
            fails(lambda: ent(origin={ka: '07_kernel/' + ka}), 'origin is the SPARC overlay')
            fails(lambda: ent(drop=(ka,)), ka)                                                                 # the added file missing
            k0 = sorted(base)[0]
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[k0]; return e
            fails(missing, k0)
            m2 = os.path.join(alt, 'm3p987-stage')
            with open(S.STAGE_987 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_987 = m2
            fails(lambda: ent(), 'pinned m3p987 manifest')
        finally:
            S.STAGE_987 = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)

    def test_precheck_992(self):                                 # plan 992 (D326, D327): two added SPARC overlay C files
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.STAGE_989
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 992][-2:], [989, 992])
            ks = sorted(S.LE992)
            self.assertEqual(ks, ['src/bsd/dev/sparc/lebuffer.c', 'src/bsd/dev/sparc/ledma.c'])
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 992), ks)
            self.assertEqual(len([v for v in S.SPARC_C.values() if v <= 992]), 76)
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 989), sorted(S.SG989))                # earlier files unchanged
            for k in ks:
                for plan in [x for x in allowed if x < 992]:
                    self.assertEqual(S.overlay_kind(k, False, plan), 'skip', (k, plan))
                self.assertEqual(S.overlay_kind(k, False, 992), 'sparc_c')
            with open(S.STAGE_989 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            self.assertFalse(set(ks) & set(base))
            good = {k: open(os.path.join('07_kernel/v183.34/sparc', k), 'rb').read() for k in ks}
            self.assertEqual({k: hashlib.sha256(v).hexdigest() for k, v in good.items()}, S.LE992)
            def ent(over=None, origin=None, drop=()):
                e = dict(base)
                for k in ks:
                    if k in drop:
                        continue
                    b = (over or {}).get(k, good[k])
                    os.makedirs(os.path.dirname(os.path.join(d, k)), exist_ok=True)
                    with open(os.path.join(d, k), 'wb') as f:
                        f.write(b)
                    e[k] = (k, (origin or {}).get(k, os.path.join('07_kernel/v183.34/sparc', k)), hashlib.sha256(b).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_992(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_992(d, ent())
            self.assertEqual(len(pre), 6)
            self.assertTrue(all(x['ok'] for x in pre))
            ka, name = 'src/bsd/dev/sparc/lebuffer.c', b'\treport_dev(devi);\n'
            self.assertEqual(good[ka].count(name), 1)
            fails(lambda: ent(over={ka: good[ka].replace(name, name[:-2] + b'x\n', 1)}), 'pinned plan 992 text')       # one byte changed
            fails(lambda: ent(origin={ka: '07_kernel/' + ka}), 'origin is the SPARC overlay')
            fails(lambda: ent(drop=(ka,)), ka)                                                                 # the added file missing
            k0 = sorted(base)[0]
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[k0]; return e
            fails(missing, k0)
            m2 = os.path.join(alt, 'm3p989-stage')
            with open(S.STAGE_989 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_989 = m2
            fails(lambda: ent(), 'pinned m3p989 manifest')
        finally:
            S.STAGE_989 = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)

    def test_precheck_994(self):                                 # plan 994 (D329, D330): one added SPARC overlay C file
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.STAGE_992
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 994][-2:], [992, 994])
            ks = sorted(S.KDP994)
            self.assertEqual(ks, ['src/machdep/sparc/kdp_machdep.c'])
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 994), ks)
            self.assertEqual(len([v for v in S.SPARC_C.values() if v <= 994]), 77)
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 992), sorted(S.LE992))                # earlier files unchanged
            for k in ks:
                for plan in [x for x in allowed if x < 994]:
                    self.assertEqual(S.overlay_kind(k, False, plan), 'skip', (k, plan))
                self.assertEqual(S.overlay_kind(k, False, 994), 'sparc_c')
            with open(S.STAGE_992 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            self.assertFalse(set(ks) & set(base))
            good = {k: open(os.path.join('07_kernel/v183.34/sparc', k), 'rb').read() for k in ks}
            self.assertEqual({k: hashlib.sha256(v).hexdigest() for k, v in good.items()}, S.KDP994)
            def ent(over=None, origin=None, drop=()):
                e = dict(base)
                for k in ks:
                    if k in drop:
                        continue
                    b = (over or {}).get(k, good[k])
                    os.makedirs(os.path.dirname(os.path.join(d, k)), exist_ok=True)
                    with open(os.path.join(d, k), 'wb') as f:
                        f.write(b)
                    e[k] = (k, (origin or {}).get(k, os.path.join('07_kernel/v183.34/sparc', k)), hashlib.sha256(b).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_994(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_994(d, ent())
            self.assertEqual(len(pre), 3)
            self.assertTrue(all(x['ok'] for x in pre))
            ka, name = 'src/machdep/sparc/kdp_machdep.c', b'    us_spin(usec);\n'
            self.assertEqual(good[ka].count(name), 1)
            fails(lambda: ent(over={ka: good[ka].replace(name, name[:-2] + b'x\n', 1)}), 'pinned plan 994 text')       # one byte changed
            fails(lambda: ent(origin={ka: '07_kernel/' + ka}), 'origin is the SPARC overlay')
            fails(lambda: ent(drop=(ka,)), ka)                                                                 # the added file missing
            k0 = sorted(base)[0]
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[k0]; return e
            fails(missing, k0)
            m2 = os.path.join(alt, 'm3p992-stage')
            with open(S.STAGE_992 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_992 = m2
            fails(lambda: ent(), 'pinned m3p992 manifest')
        finally:
            S.STAGE_992 = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)

    def test_precheck_996(self):                                 # plan 996 (D332, D333): two added SPARC overlay C files
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.STAGE_994
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 996][-2:], [994, 996])
            ks = sorted(S.CD996)
            self.assertEqual(ks, ['src/bsd/dev/sparc/consconf.c', 'src/bsd/dev/sparc/dma.c'])
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 996), ks)
            self.assertEqual(len([v for v in S.SPARC_C.values() if v <= 996]), 79)
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 994), sorted(S.KDP994))                # earlier files unchanged
            for k in ks:
                for plan in [x for x in allowed if x < 996]:
                    self.assertEqual(S.overlay_kind(k, False, plan), 'skip', (k, plan))
                self.assertEqual(S.overlay_kind(k, False, 996), 'sparc_c')
            with open(S.STAGE_994 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            self.assertFalse(set(ks) & set(base))
            good = {k: open(os.path.join('07_kernel/v183.34/sparc', k), 'rb').read() for k in ks}
            self.assertEqual({k: hashlib.sha256(v).hexdigest() for k, v in good.items()}, S.CD996)
            def ent(over=None, origin=None, drop=()):
                e = dict(base)
                for k in ks:
                    if k in drop:
                        continue
                    b = (over or {}).get(k, good[k])
                    os.makedirs(os.path.dirname(os.path.join(d, k)), exist_ok=True)
                    with open(os.path.join(d, k), 'wb') as f:
                        f.write(b)
                    e[k] = (k, (origin or {}).get(k, os.path.join('07_kernel/v183.34/sparc', k)), hashlib.sha256(b).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_996(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_996(d, ent())
            self.assertEqual(len(pre), 6)
            self.assertTrue(all(x['ok'] for x in pre))
            ka, name = 'src/bsd/dev/sparc/consconf.c', b'\tconsconfig();\n'
            self.assertEqual(good[ka].count(name), 1)
            fails(lambda: ent(over={ka: good[ka].replace(name, name[:-2] + b'x\n', 1)}), 'pinned plan 996 text')       # one byte changed
            fails(lambda: ent(origin={ka: '07_kernel/' + ka}), 'origin is the SPARC overlay')
            fails(lambda: ent(drop=(ka,)), ka)                                                                 # the added file missing
            k0 = sorted(base)[0]
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[k0]; return e
            fails(missing, k0)
            m2 = os.path.join(alt, 'm3p994-stage')
            with open(S.STAGE_994 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_994 = m2
            fails(lambda: ent(), 'pinned m3p994 manifest')
        finally:
            S.STAGE_994 = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)

    def test_precheck_1000(self):                                # plan 1000 (D337, D338): four added SPARC overlay C files
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.STAGE_996
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 1000][-2:], [996, 1000])
            ks = sorted(S.PP1000)
            self.assertEqual(ks, ['src/bsd/dev/sparc/devpath.c', 'src/bsd/dev/sparc/memlist.c', 'src/bsd/dev/sparc/obio.c', 'src/bsd/dev/sparc/peekpoke.c'])
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 1000), ks)
            self.assertEqual(len([v for v in S.SPARC_C.values() if v <= 1000]), 83)
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 996), sorted(S.CD996))                # earlier files unchanged
            for k in ks:
                for plan in [x for x in allowed if x < 1000]:
                    self.assertEqual(S.overlay_kind(k, False, plan), 'skip', (k, plan))
                self.assertEqual(S.overlay_kind(k, False, 1000), 'sparc_c')
            with open(S.STAGE_996 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            self.assertFalse(set(ks) & set(base))
            good = {k: open(os.path.join('07_kernel/v183.34/sparc', k), 'rb').read() for k in ks}
            self.assertEqual({k: hashlib.sha256(v).hexdigest() for k, v in good.items()}, S.PP1000)
            def ent(over=None, origin=None, drop=()):
                e = dict(base)
                for k in ks:
                    if k in drop:
                        continue
                    b = (over or {}).get(k, good[k])
                    os.makedirs(os.path.dirname(os.path.join(d, k)), exist_ok=True)
                    with open(os.path.join(d, k), 'wb') as f:
                        f.write(b)
                    e[k] = (k, (origin or {}).get(k, os.path.join('07_kernel/v183.34/sparc', k)), hashlib.sha256(b).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_1000(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_1000(d, ent())
            self.assertEqual(len(pre), 12)
            self.assertTrue(all(x['ok'] for x in pre))
            ka, name = 'src/bsd/dev/sparc/peekpoke.c', b'pokel(a, v)\n'
            self.assertEqual(good[ka].count(name), 1)
            fails(lambda: ent(over={ka: good[ka].replace(name, name[:-2] + b'x\n', 1)}), 'pinned plan 1000 text')       # one byte changed
            fails(lambda: ent(origin={ka: '07_kernel/' + ka}), 'origin is the SPARC overlay')
            fails(lambda: ent(drop=(ka,)), ka)                                                                 # the added file missing
            k0 = sorted(base)[0]
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[k0]; return e
            fails(missing, k0)
            m2 = os.path.join(alt, 'm3p996-stage')
            with open(S.STAGE_996 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_996 = m2
            fails(lambda: ent(), 'pinned m3p996 manifest')
        finally:
            S.STAGE_996 = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)

    def test_precheck_1003(self):                                # plan 1003 (D340, D341): two added SPARC overlay C files
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.STAGE_1000
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 1003][-2:], [1000, 1003])
            ks = sorted(S.CC1003)
            self.assertEqual(ks, ['src/machdep/sparc/fault_copy.c', 'src/machdep/sparc/machine_clock.c'])
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 1003), ks)
            self.assertEqual(len([v for v in S.SPARC_C.values() if v <= 1003]), 85)
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 1000), sorted(S.PP1000))                # earlier files unchanged
            for k in ks:
                for plan in [x for x in allowed if x < 1003]:
                    self.assertEqual(S.overlay_kind(k, False, plan), 'skip', (k, plan))
                self.assertEqual(S.overlay_kind(k, False, 1003), 'sparc_c')
            with open(S.STAGE_1000 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            self.assertFalse(set(ks) & set(base))
            good = {k: open(os.path.join('07_kernel/v183.34/sparc', k), 'rb').read() for k in ks}
            self.assertEqual({k: hashlib.sha256(v).hexdigest() for k, v in good.items()}, S.CC1003)
            def ent(over=None, origin=None, drop=()):
                e = dict(base)
                for k in ks:
                    if k in drop:
                        continue
                    b = (over or {}).get(k, good[k])
                    os.makedirs(os.path.dirname(os.path.join(d, k)), exist_ok=True)
                    with open(os.path.join(d, k), 'wb') as f:
                        f.write(b)
                    e[k] = (k, (origin or {}).get(k, os.path.join('07_kernel/v183.34/sparc', k)), hashlib.sha256(b).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_1003(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_1003(d, ent())
            self.assertEqual(len(pre), 6)
            self.assertTrue(all(x['ok'] for x in pre))
            ka, name = 'src/machdep/sparc/fault_copy.c', b'copyoutmsg(caddr_t from, caddr_t to, unsigned len)\n'
            self.assertEqual(good[ka].count(name), 1)
            fails(lambda: ent(over={ka: good[ka].replace(name, name[:-2] + b'x\n', 1)}), 'pinned plan 1003 text')       # one byte changed
            fails(lambda: ent(origin={ka: '07_kernel/' + ka}), 'origin is the SPARC overlay')
            fails(lambda: ent(drop=(ka,)), ka)                                                                 # the added file missing
            k0 = sorted(base)[0]
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[k0]; return e
            fails(missing, k0)
            m2 = os.path.join(alt, 'm3p1000-stage')
            with open(S.STAGE_1000 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_1000 = m2
            fails(lambda: ent(), 'pinned m3p1000 manifest')
        finally:
            S.STAGE_1000 = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)

    def test_precheck_1005(self):                                # plan 1005 (D342, D343): two added SPARC overlay C files
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.STAGE_1003
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 1005][-2:], [1003, 1005])
            ks = sorted(S.FS1005)
            self.assertEqual(ks, ['src/machdep/sparc/fillsysinfo.c', 'src/machdep/sparc/fpu.c'])
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 1005), ks)
            self.assertEqual(len([v for v in S.SPARC_C.values() if v <= 1005]), 87)
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 1003), sorted(S.CC1003))                # earlier files unchanged
            for k in ks:
                for plan in [x for x in allowed if x < 1005]:
                    self.assertEqual(S.overlay_kind(k, False, plan), 'skip', (k, plan))
                self.assertEqual(S.overlay_kind(k, False, 1005), 'sparc_c')
            with open(S.STAGE_1003 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            self.assertFalse(set(ks) & set(base))
            good = {k: open(os.path.join('07_kernel/v183.34/sparc', k), 'rb').read() for k in ks}
            self.assertEqual({k: hashlib.sha256(v).hexdigest() for k, v in good.items()}, S.FS1005)
            def ent(over=None, origin=None, drop=()):
                e = dict(base)
                for k in ks:
                    if k in drop:
                        continue
                    b = (over or {}).get(k, good[k])
                    os.makedirs(os.path.dirname(os.path.join(d, k)), exist_ok=True)
                    with open(os.path.join(d, k), 'wb') as f:
                        f.write(b)
                    e[k] = (k, (origin or {}).get(k, os.path.join('07_kernel/v183.34/sparc', k)), hashlib.sha256(b).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_1005(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_1005(d, ent())
            self.assertEqual(len(pre), 6)
            self.assertTrue(all(x['ok'] for x in pre))
            ka, name = 'src/machdep/sparc/fpu.c', b'fp_runq(struct fsi_regs *rp)\n'
            self.assertEqual(good[ka].count(name), 1)
            fails(lambda: ent(over={ka: good[ka].replace(name, name[:-2] + b'x\n', 1)}), 'pinned plan 1005 text')       # one byte changed
            fails(lambda: ent(origin={ka: '07_kernel/' + ka}), 'origin is the SPARC overlay')
            fails(lambda: ent(drop=(ka,)), ka)                                                                 # the added file missing
            k0 = sorted(base)[0]
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[k0]; return e
            fails(missing, k0)
            m2 = os.path.join(alt, 'm3p1003-stage')
            with open(S.STAGE_1003 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_1003 = m2
            fails(lambda: ent(), 'pinned m3p1003 manifest')
        finally:
            S.STAGE_1003 = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)

    def test_precheck_1009(self):                                # plan 1009 (D345, D346, D347): one added SPARC overlay C file
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.STAGE_1005
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 1009][-3:], [1003, 1005, 1009])
            ks = sorted(S.PCB1009)
            self.assertEqual(ks, ['src/machdep/sparc/pcb.c'])
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 1009), ks)
            self.assertEqual(len([v for v in S.SPARC_C.values() if v <= 1009]), 88)
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 1005), sorted(S.FS1005))                # earlier files unchanged
            for k in ks:
                for plan in [x for x in allowed if x < 1009]:
                    self.assertEqual(S.overlay_kind(k, False, plan), 'skip', (k, plan))
                self.assertEqual(S.overlay_kind(k, False, 1009), 'sparc_c')
            with open(S.STAGE_1005 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            self.assertFalse(set(ks) & set(base))
            good = {k: open(os.path.join('07_kernel/v183.34/sparc', k), 'rb').read() for k in ks}
            self.assertEqual({k: hashlib.sha256(v).hexdigest() for k, v in good.items()}, S.PCB1009)
            def ent(over=None, origin=None, drop=()):
                e = dict(base)
                for k in ks:
                    if k in drop:
                        continue
                    b = (over or {}).get(k, good[k])
                    os.makedirs(os.path.dirname(os.path.join(d, k)), exist_ok=True)
                    with open(os.path.join(d, k), 'wb') as f:
                        f.write(b)
                    e[k] = (k, (origin or {}).get(k, os.path.join('07_kernel/v183.34/sparc', k)), hashlib.sha256(b).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_1009(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_1009(d, ent())
            self.assertEqual(len(pre), 3)
            self.assertTrue(all(x['ok'] for x in pre))
            ka, name = 'src/machdep/sparc/pcb.c', b'pcb_module_init(void)\n'
            self.assertEqual(good[ka].count(name), 1)
            fails(lambda: ent(over={ka: good[ka].replace(name, name[:-2] + b'x\n', 1)}), 'pinned plan 1009 text')       # one byte changed
            fails(lambda: ent(origin={ka: '07_kernel/' + ka}), 'origin is the SPARC overlay')
            fails(lambda: ent(drop=(ka,)), ka)                                                                 # the added file missing
            k0 = sorted(base)[0]
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[k0]; return e
            fails(missing, k0)
            m2 = os.path.join(alt, 'm3p1005-stage')
            with open(S.STAGE_1005 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_1005 = m2
            fails(lambda: ent(), 'pinned m3p1005 manifest')
        finally:
            S.STAGE_1005 = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)

    def test_precheck_1018(self):                                # plan 1018 (D349, D355, D356): one added SPARC overlay C file
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.STAGE_1009
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 1018][-3:], [1005, 1009, 1018])
            ks = sorted(S.TRAP1018)
            self.assertEqual(ks, ['src/machdep/sparc/trap.c'])
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 1018), ks)
            self.assertEqual(len([v for v in S.SPARC_C.values() if v <= 1018]), 89)
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 1009), sorted(S.PCB1009))                # earlier files unchanged
            for k in ks:
                for plan in [x for x in allowed if x < 1018]:
                    self.assertEqual(S.overlay_kind(k, False, plan), 'skip', (k, plan))
                self.assertEqual(S.overlay_kind(k, False, 1018), 'sparc_c')
            with open(S.STAGE_1009 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            self.assertFalse(set(ks) & set(base))
            good = {k: open(os.path.join('07_kernel/v183.34/sparc', k), 'rb').read() for k in ks}
            self.assertEqual({k: hashlib.sha256(v).hexdigest() for k, v in good.items()}, S.TRAP1018)
            def ent(over=None, origin=None, drop=()):
                e = dict(base)
                for k in ks:
                    if k in drop:
                        continue
                    b = (over or {}).get(k, good[k])
                    os.makedirs(os.path.dirname(os.path.join(d, k)), exist_ok=True)
                    with open(os.path.join(d, k), 'wb') as f:
                        f.write(b)
                    e[k] = (k, (origin or {}).get(k, os.path.join('07_kernel/v183.34/sparc', k)), hashlib.sha256(b).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_1018(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_1018(d, ent())
            self.assertEqual(len(pre), 3)
            self.assertTrue(all(x['ok'] for x in pre))
            ka, name = 'src/machdep/sparc/trap.c', b'\nbadtrap(type, rp, addr, mmu_fsr, rw)\n'
            self.assertEqual(good[ka].count(name), 1)
            fails(lambda: ent(over={ka: good[ka].replace(name, name[:-2] + b'x\n', 1)}), 'pinned plan 1018 text')       # one byte changed
            fails(lambda: ent(origin={ka: '07_kernel/' + ka}), 'origin is the SPARC overlay')
            fails(lambda: ent(drop=(ka,)), ka)                                                                 # the added file missing
            k0 = sorted(base)[0]
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[k0]; return e
            fails(missing, k0)
            m2 = os.path.join(alt, 'm3p1009-stage')
            with open(S.STAGE_1009 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_1009 = m2
            fails(lambda: ent(), 'pinned m3p1009 manifest')
        finally:
            S.STAGE_1009 = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)

    def test_precheck_1023(self):                                # plan 1023 (D361): five added SPARC overlay C files
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.STAGE_1020
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 1023][-3:], [1018, 1020, 1023])
            ks = sorted(S.FA1023)
            self.assertEqual(ks, ['src/machdep/sparc/%s.c' % u for u in ('ipltospl', 'mb_machdep', 'module', 'swift', 'vik')])
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 1023), ks)
            self.assertEqual(len([v for v in S.SPARC_C.values() if v <= 1023]), 95)
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 1020), sorted(S.DIHELPS1020))                # earlier files unchanged
            for k in ks:
                for plan in [x for x in allowed if x < 1023]:
                    self.assertEqual(S.overlay_kind(k, False, plan), 'skip', (k, plan))
                self.assertEqual(S.overlay_kind(k, False, 1023), 'sparc_c')
            with open(S.STAGE_1020 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            self.assertFalse(set(ks) & set(base))
            good = {k: open(os.path.join('07_kernel/v183.34/sparc', k), 'rb').read() for k in ks}
            self.assertEqual({k: hashlib.sha256(v).hexdigest() for k, v in good.items()}, S.FA1023)
            def ent(over=None, origin=None, drop=()):
                e = dict(base)
                for k in ks:
                    if k in drop:
                        continue
                    b = (over or {}).get(k, good[k])
                    os.makedirs(os.path.dirname(os.path.join(d, k)), exist_ok=True)
                    with open(os.path.join(d, k), 'wb') as f:
                        f.write(b)
                    e[k] = (k, (origin or {}).get(k, os.path.join('07_kernel/v183.34/sparc', k)), hashlib.sha256(b).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_1023(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_1023(d, ent())
            self.assertEqual(len(pre), 15)
            self.assertTrue(all(x['ok'] for x in pre))
            ka, name = 'src/machdep/sparc/vik.c', b'\nvik_module_wkaround(addrp, rp, type, sfsr)\n'
            self.assertEqual(good[ka].count(name), 1)
            fails(lambda: ent(over={ka: good[ka].replace(name, name[:-2] + b'x\n', 1)}), 'pinned plan 1023 text')       # one byte changed
            fails(lambda: ent(origin={ka: '07_kernel/' + ka}), 'origin is the SPARC overlay')
            fails(lambda: ent(drop=(ka,)), ka)                                                                 # the added file missing
            k0 = sorted(base)[0]
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[k0]; return e
            fails(missing, k0)
            m2 = os.path.join(alt, 'm3p1020-stage')
            with open(S.STAGE_1020 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_1020 = m2
            fails(lambda: ent(), 'pinned m3p1020 manifest')
        finally:
            S.STAGE_1020 = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)

    def test_precheck_1026(self):                                # plan 1026 (D364): three added SPARC overlay C files
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.STAGE_1023
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 1026][-3:], [1020, 1023, 1026])
            ks = sorted(S.CL1026)
            self.assertEqual(ks, ['src/machdep/sparc/%s.c' % u for u in ('async_fault', 'clock', 'p4m35_memerr')])
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 1026), ks)
            self.assertEqual(len([v for v in S.SPARC_C.values() if v <= 1026]), 98)
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 1023), sorted(S.FA1023))                # earlier files unchanged
            for k in ks:
                for plan in [x for x in allowed if x < 1026]:
                    self.assertEqual(S.overlay_kind(k, False, plan), 'skip', (k, plan))
                self.assertEqual(S.overlay_kind(k, False, 1026), 'sparc_c')
            with open(S.STAGE_1023 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            self.assertFalse(set(ks) & set(base))
            good = {k: open(os.path.join('07_kernel/v183.34/sparc', k), 'rb').read() for k in ks}
            self.assertEqual({k: hashlib.sha256(v).hexdigest() for k, v in good.items()}, S.CL1026)
            def ent(over=None, origin=None, drop=()):
                e = dict(base)
                for k in ks:
                    if k in drop:
                        continue
                    b = (over or {}).get(k, good[k])
                    os.makedirs(os.path.dirname(os.path.join(d, k)), exist_ok=True)
                    with open(os.path.join(d, k), 'wb') as f:
                        f.write(b)
                    e[k] = (k, (origin or {}).get(k, os.path.join('07_kernel/v183.34/sparc', k)), hashlib.sha256(b).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_1026(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_1026(d, ent())
            self.assertEqual(len(pre), 9)
            self.assertTrue(all(x['ok'] for x in pre))
            ka, name = 'src/machdep/sparc/async_fault.c', b'\nhandle_aflt(cpuid, type, stat, addr0, addr1)\n'
            self.assertEqual(good[ka].count(name), 1)
            fails(lambda: ent(over={ka: good[ka].replace(name, name[:-2] + b'x\n', 1)}), 'pinned plan 1026 text')       # one byte changed
            fails(lambda: ent(origin={ka: '07_kernel/' + ka}), 'origin is the SPARC overlay')
            fails(lambda: ent(drop=(ka,)), ka)                                                                 # the added file missing
            k0 = sorted(base)[0]
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[k0]; return e
            fails(missing, k0)
            m2 = os.path.join(alt, 'm3p1023-stage')
            with open(S.STAGE_1023 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_1023 = m2
            fails(lambda: ent(), 'pinned m3p1023 manifest')
        finally:
            S.STAGE_1023 = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)

    def test_precheck_1028(self):                                # plan 1028 (D366): three added SPARC overlay C files
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.STAGE_1026
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 1028][-3:], [1023, 1026, 1028])
            ks = sorted(S.SR1028)
            self.assertEqual(ks, ['src/machdep/sparc/%s.c' % u for u in ('rmap', 'sparc_init', 'srmmu_init')])
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 1028), ks)
            self.assertEqual(len([v for v in S.SPARC_C.values() if v <= 1028]), 101)
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 1026), sorted(S.CL1026))                # earlier files unchanged
            for k in ks:
                for plan in [x for x in allowed if x < 1028]:
                    self.assertEqual(S.overlay_kind(k, False, plan), 'skip', (k, plan))
                self.assertEqual(S.overlay_kind(k, False, 1028), 'sparc_c')
            with open(S.STAGE_1026 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            self.assertFalse(set(ks) & set(base))
            good = {k: open(os.path.join('07_kernel/v183.34/sparc', k), 'rb').read() for k in ks}
            self.assertEqual({k: hashlib.sha256(v).hexdigest() for k, v in good.items()}, S.SR1028)
            def ent(over=None, origin=None, drop=()):
                e = dict(base)
                for k in ks:
                    if k in drop:
                        continue
                    b = (over or {}).get(k, good[k])
                    os.makedirs(os.path.dirname(os.path.join(d, k)), exist_ok=True)
                    with open(os.path.join(d, k), 'wb') as f:
                        f.write(b)
                    e[k] = (k, (origin or {}).get(k, os.path.join('07_kernel/v183.34/sparc', k)), hashlib.sha256(b).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_1028(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_1028(d, ent())
            self.assertEqual(len(pre), 9)
            self.assertTrue(all(x['ok'] for x in pre))
            ka, name = 'src/machdep/sparc/rmap.c', b'\nrmfree(mp, size, addr)\n'
            self.assertEqual(good[ka].count(name), 1)
            fails(lambda: ent(over={ka: good[ka].replace(name, name[:-2] + b'x\n', 1)}), 'pinned plan 1028 text')       # one byte changed
            fails(lambda: ent(origin={ka: '07_kernel/' + ka}), 'origin is the SPARC overlay')
            fails(lambda: ent(drop=(ka,)), ka)                                                                 # the added file missing
            k0 = sorted(base)[0]
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[k0]; return e
            fails(missing, k0)
            m2 = os.path.join(alt, 'm3p1026-stage')
            with open(S.STAGE_1026 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_1026 = m2
            fails(lambda: ent(), 'pinned m3p1026 manifest')
        finally:
            S.STAGE_1026 = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)

    def test_precheck_1030(self):                                # plan 1030 (D368): two added SPARC overlay C files and the changed pmap.h
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.STAGE_1028
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 1030][-3:], [1026, 1028, 1030])
            ks = sorted(S.PS1030)
            kp = list(S.PMAP1030)
            self.assertEqual(kp, ['src/machdep/sparc/pmap.h'])
            self.assertEqual(S.overlay_kind(kp[0], False, 1028), 'header')
            self.assertEqual(ks, ['src/machdep/sparc/%s.c' % u for u in ('pmap_srmmu', 'simple_lock')])
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 1030), ks)
            self.assertEqual(len([v for v in S.SPARC_C.values() if v <= 1030]), 103)
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 1028), sorted(S.SR1028))                # earlier files unchanged
            for k in ks:
                for plan in [x for x in allowed if x < 1030]:
                    self.assertEqual(S.overlay_kind(k, False, plan), 'skip', (k, plan))
                self.assertEqual(S.overlay_kind(k, False, 1030), 'sparc_c')
            with open(S.STAGE_1028 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            self.assertFalse(set(ks) & set(base))
            good = {k: open(os.path.join('07_kernel/v183.34/sparc', k), 'rb').read() for k in ks + kp}
            self.assertEqual({k: hashlib.sha256(v).hexdigest() for k, v in good.items()}, dict(S.PS1030, **S.PMAP1030))
            self.assertNotEqual(S.PMAP1030[kp[0]], base[kp[0]][2])
            def ent(over=None, origin=None, drop=()):
                e = dict(base)
                for k in ks + kp:
                    if k in drop:
                        continue
                    b = (over or {}).get(k, good[k])
                    os.makedirs(os.path.dirname(os.path.join(d, k)), exist_ok=True)
                    with open(os.path.join(d, k), 'wb') as f:
                        f.write(b)
                    e[k] = (k, (origin or {}).get(k, os.path.join('07_kernel/v183.34/sparc', k)), hashlib.sha256(b).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_1030(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_1030(d, ent())
            self.assertEqual(len(pre), 9)
            self.assertTrue(all(x['ok'] for x in pre))
            ka, name = 'src/machdep/sparc/pmap_srmmu.c', b'\npmap_dealloc_reg_entry(pmap)\n'
            self.assertEqual(good[ka].count(name), 1)
            fails(lambda: ent(over={ka: good[ka].replace(name, name[:-2] + b'x\n', 1)}), 'pinned plan 1030 text')       # one byte changed
            fails(lambda: ent(origin={ka: '07_kernel/' + ka}), 'origin is the SPARC overlay')
            fails(lambda: ent(drop=(ka,)), ka)                                                                 # the added file missing
            fails(lambda: ent(over={kp[0]: good[kp[0]].replace(b'pm_ref_count', b'pm_ref_countx', 1)}), 'pinned plan 1030 text')
            fails(lambda: ent(drop=tuple(kp)), kp[0])                                                           # the old pmap.h left in place
            fails(lambda: ent(origin={kp[0]: '07_kernel/' + kp[0]}), 'origin is the SPARC overlay')
            k0 = sorted(base)[0]
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[k0]; return e
            fails(missing, k0)
            m2 = os.path.join(alt, 'm3p1028-stage')
            with open(S.STAGE_1028 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_1028 = m2
            fails(lambda: ent(), 'pinned m3p1028 manifest')
        finally:
            S.STAGE_1028 = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)

    def test_precheck_1032(self):                                # plan 1032 (D370): the added SPARC overlay file pmap.c and the changed pmap_srmmu.c
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.STAGE_1030
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 1032][-3:], [1028, 1030, 1032])
            new, old = 'src/machdep/sparc/pmap.c', 'src/machdep/sparc/pmap_srmmu.c'
            ks = [new, old]
            self.assertEqual(sorted(S.PS1032), ks)
            self.assertEqual([x for x, v in S.SPARC_C.items() if v == 1032], [new])
            self.assertEqual(len([v for v in S.SPARC_C.values() if v <= 1032]), 104)
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 1030), sorted(S.PS1030))                # earlier files unchanged
            self.assertEqual((S.overlay_kind(old, False, 1030), S.overlay_kind(old, False, 1032)), ('sparc_c', 'sparc_c'))
            for plan in [x for x in allowed if x < 1032]:
                self.assertEqual(S.overlay_kind(new, False, plan), 'skip', plan)
            self.assertEqual(S.overlay_kind(new, False, 1032), 'sparc_c')
            with open(S.STAGE_1030 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            self.assertEqual((new in base, base[old][2]), (False, S.PS1030[old]))
            good = {k: open(os.path.join('07_kernel/v183.34/sparc', k), 'rb').read() for k in ks}
            self.assertEqual({k: hashlib.sha256(v).hexdigest() for k, v in good.items()}, S.PS1032)
            self.assertNotEqual(S.PS1032[old], base[old][2])
            def ent(over=None, origin=None, drop=()):
                e = dict(base)
                for k in ks:
                    if k in drop:
                        continue
                    b = (over or {}).get(k, good[k])
                    os.makedirs(os.path.dirname(os.path.join(d, k)), exist_ok=True)
                    with open(os.path.join(d, k), 'wb') as f:
                        f.write(b)
                    e[k] = (k, (origin or {}).get(k, os.path.join('07_kernel/v183.34/sparc', k)), hashlib.sha256(b).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_1032(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_1032(d, ent())
            self.assertEqual(len(pre), 6)
            self.assertTrue(all(x['ok'] for x in pre))
            for k, name in ((new, b'\npmap_extract(pmap, va)\n'), (old, b'\nset_invalidpte(entry, va)\n')):
                self.assertEqual(good[k].count(name), 1)
                fails(lambda: ent(over={k: good[k].replace(name, name[:-2] + b'x\n', 1)}), 'pinned plan 1032 text')       # one byte changed
                fails(lambda: ent(origin={k: '07_kernel/' + k}), 'origin is the SPARC overlay')
                fails(lambda: ent(drop=(k,)), k)                                                                # the added file missing, the old text left in place
            k0 = sorted(base)[0]
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[k0]; return e
            fails(missing, k0)
            m2 = os.path.join(alt, 'm3p1030-stage')
            with open(S.STAGE_1030 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_1030 = m2
            fails(lambda: ent(), 'pinned m3p1030 manifest')
        finally:
            S.STAGE_1030 = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)

    def test_precheck_1035(self):                                # plan 1035 (D373): the added SPARC overlay files prom.c and atou.c
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.STAGE_1032
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 1035][-3:], [1030, 1032, 1035])
            ks = ['src/machdep/sparc/atou.c', 'src/machdep/sparc/prom.c']
            self.assertEqual(sorted(S.PS1035), ks)
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 1035), ks)
            self.assertEqual(len([v for v in S.SPARC_C.values() if v <= 1035]), 106)
            self.assertEqual([x for x, v in S.SPARC_C.items() if v == 1032], ['src/machdep/sparc/pmap.c'])           # earlier files unchanged
            for k in ks:
                for plan in [x for x in allowed if x < 1035]:
                    self.assertEqual(S.overlay_kind(k, False, plan), 'skip', plan)
                self.assertEqual(S.overlay_kind(k, False, 1035), 'sparc_c')
            with open(S.STAGE_1032 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            self.assertFalse(set(ks) & set(base))
            good = {k: open(os.path.join('07_kernel/v183.34/sparc', k), 'rb').read() for k in ks}
            self.assertEqual({k: hashlib.sha256(v).hexdigest() for k, v in good.items()}, S.PS1035)
            def ent(over=None, origin=None, drop=()):
                e = dict(base)
                for k in ks:
                    if k in drop:
                        continue
                    b = (over or {}).get(k, good[k])
                    os.makedirs(os.path.dirname(os.path.join(d, k)), exist_ok=True)
                    with open(os.path.join(d, k), 'wb') as f:
                        f.write(b)
                    e[k] = (k, (origin or {}).get(k, os.path.join('07_kernel/v183.34/sparc', k)), hashlib.sha256(b).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_1035(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_1035(d, ent())
            self.assertEqual(len(pre), 6)
            self.assertTrue(all(x['ok'] for x in pre))
            for k, name in ((ks[0], b'\natou(s)\n'), (ks[1], b'\nprom_alloc(virt, size)\n')):
                self.assertEqual(good[k].count(name), 1)
                fails(lambda: ent(over={k: good[k].replace(name, name[:-2] + b'x\n', 1)}), 'pinned plan 1035 text')       # one byte changed
                fails(lambda: ent(origin={k: '07_kernel/' + k}), 'origin is the SPARC overlay')
                fails(lambda: ent(drop=(k,)), k)
            k0 = sorted(base)[0]
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[k0]; return e
            fails(missing, k0)
            m2 = os.path.join(alt, 'm3p1032-stage')
            with open(S.STAGE_1032 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_1032 = m2
            fails(lambda: ent(), 'pinned m3p1032 manifest')
        finally:
            S.STAGE_1032 = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)

    def test_precheck_1037(self):                                # plan 1037 (D375): the added SPARC overlay file autoconf.c
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.STAGE_1035
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 1037][-3:], [1032, 1035, 1037])
            ks = ['src/machdep/sparc/autoconf.c']
            self.assertEqual(sorted(S.PS1037), ks)
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 1037), ks)
            self.assertEqual(len([v for v in S.SPARC_C.values() if v <= 1037]), 107)
            self.assertEqual([x for x, v in S.SPARC_C.items() if v == 1035], ['src/machdep/sparc/atou.c', 'src/machdep/sparc/prom.c'])           # earlier files unchanged
            for k in ks:
                for plan in [x for x in allowed if x < 1037]:
                    self.assertEqual(S.overlay_kind(k, False, plan), 'skip', plan)
                self.assertEqual(S.overlay_kind(k, False, 1037), 'sparc_c')
            with open(S.STAGE_1035 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            self.assertFalse(set(ks) & set(base))
            good = {k: open(os.path.join('07_kernel/v183.34/sparc', k), 'rb').read() for k in ks}
            self.assertEqual({k: hashlib.sha256(v).hexdigest() for k, v in good.items()}, S.PS1037)
            def ent(over=None, origin=None, drop=()):
                e = dict(base)
                for k in ks:
                    if k in drop:
                        continue
                    b = (over or {}).get(k, good[k])
                    os.makedirs(os.path.dirname(os.path.join(d, k)), exist_ok=True)
                    with open(os.path.join(d, k), 'wb') as f:
                        f.write(b)
                    e[k] = (k, (origin or {}).get(k, os.path.join('07_kernel/v183.34/sparc', k)), hashlib.sha256(b).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_1037(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_1037(d, ent())
            self.assertEqual(len(pre), 3)
            self.assertTrue(all(x['ok'] for x in pre))
            for k, name in ((ks[0], b'\nslaveslot(addr)\n'),):
                self.assertEqual(good[k].count(name), 1)
                fails(lambda: ent(over={k: good[k].replace(name, name[:-2] + b'x\n', 1)}), 'pinned plan 1037 text')       # one byte changed
                fails(lambda: ent(origin={k: '07_kernel/' + k}), 'origin is the SPARC overlay')
                fails(lambda: ent(drop=(k,)), k)
            k0 = sorted(base)[0]
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[k0]; return e
            fails(missing, k0)
            m2 = os.path.join(alt, 'm3p1035-stage')
            with open(S.STAGE_1035 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_1035 = m2
            fails(lambda: ent(), 'pinned m3p1035 manifest')
        finally:
            S.STAGE_1035 = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)

    def test_precheck_1041(self):                                # plan 1041 (D379): the added SPARC overlay files map_alloc.c and fpu_sim.c
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.STAGE_1037
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 1041][-3:], [1035, 1037, 1041])
            ks = ['src/machdep/sparc/fpu_sim.c', 'src/machdep/sparc/map_alloc.c']
            self.assertEqual(sorted(S.PS1041), ks)
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 1041), ks)
            self.assertEqual(len([v for v in S.SPARC_C.values() if v <= 1041]), 109)
            self.assertEqual([x for x, v in S.SPARC_C.items() if v == 1037], ['src/machdep/sparc/autoconf.c'])           # earlier files unchanged
            for k in ks:
                for plan in [x for x in allowed if x < 1041]:
                    self.assertEqual(S.overlay_kind(k, False, plan), 'skip', plan)
                self.assertEqual(S.overlay_kind(k, False, 1041), 'sparc_c')
            with open(S.STAGE_1037 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            self.assertFalse(set(ks) & set(base))
            good = {k: open(os.path.join('07_kernel/v183.34/sparc', k), 'rb').read() for k in ks}
            self.assertEqual({k: hashlib.sha256(v).hexdigest() for k, v in good.items()}, S.PS1041)
            def ent(over=None, origin=None, drop=()):
                e = dict(base)
                for k in ks:
                    if k in drop:
                        continue
                    b = (over or {}).get(k, good[k])
                    os.makedirs(os.path.dirname(os.path.join(d, k)), exist_ok=True)
                    with open(os.path.join(d, k), 'wb') as f:
                        f.write(b)
                    e[k] = (k, (origin or {}).get(k, os.path.join('07_kernel/v183.34/sparc', k)), hashlib.sha256(b).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_1041(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_1041(d, ent())
            self.assertEqual(len(pre), 6)
            self.assertTrue(all(x['ok'] for x in pre))
            for k, name in ((ks[0], b'\nfpu_simulator(ps, pc, pfsr, inst)\n'), (ks[1], b'\nmap_alloc(size, align)\n')):
                self.assertEqual(good[k].count(name), 1)
                fails(lambda: ent(over={k: good[k].replace(name, name[:-2] + b'x\n', 1)}), 'pinned plan 1041 text')       # one byte changed
                fails(lambda: ent(origin={k: '07_kernel/' + k}), 'origin is the SPARC overlay')
                fails(lambda: ent(drop=(k,)), k)
            k0 = sorted(base)[0]
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[k0]; return e
            fails(missing, k0)
            m2 = os.path.join(alt, 'm3p1037-stage')
            with open(S.STAGE_1037 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_1037 = m2
            fails(lambda: ent(), 'pinned m3p1037 manifest')
        finally:
            S.STAGE_1037 = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)

    def test_precheck_1044(self):                                # plan 1044 (D382): the added SPARC overlay files BasicConsole.c, FBConsole.c and ev.c
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.STAGE_1041
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 1044][-3:], [1037, 1041, 1044])
            ks = ['src/bsd/dev/sparc/BasicConsole.c', 'src/bsd/dev/sparc/FBConsole.c', 'src/machdep/sparc/ev.c']
            self.assertEqual(sorted(S.PS1044), ks)
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 1044), ks)
            self.assertEqual(len([v for v in S.SPARC_C.values() if v <= 1044]), 112)
            self.assertEqual([x for x, v in S.SPARC_C.items() if v == 1041], ['src/machdep/sparc/map_alloc.c', 'src/machdep/sparc/fpu_sim.c'])           # earlier files unchanged
            for k in ks:
                for plan in [x for x in allowed if x < 1044]:
                    self.assertEqual(S.overlay_kind(k, False, plan), 'skip', plan)
                self.assertEqual(S.overlay_kind(k, False, 1044), 'sparc_c')
            with open(S.STAGE_1041 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            self.assertFalse(set(ks) & set(base))
            good = {k: open(os.path.join('07_kernel/v183.34/sparc', k), 'rb').read() for k in ks}
            self.assertEqual({k: hashlib.sha256(v).hexdigest() for k, v in good.items()}, S.PS1044)
            def ent(over=None, origin=None, drop=()):
                e = dict(base)
                for k in ks:
                    if k in drop:
                        continue
                    b = (over or {}).get(k, good[k])
                    os.makedirs(os.path.dirname(os.path.join(d, k)), exist_ok=True)
                    with open(os.path.join(d, k), 'wb') as f:
                        f.write(b)
                    e[k] = (k, (origin or {}).get(k, os.path.join('07_kernel/v183.34/sparc', k)), hashlib.sha256(b).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_1044(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_1044(d, ent())
            self.assertEqual(len(pre), 9)
            self.assertTrue(all(x['ok'] for x in pre))
            for k, name in ((ks[0], b'\nBasicAllocateConsole()\n'), (ks[1], b'\nIOConsoleInfo *FBAllocateConsole(void)\n'), (ks[2], b'\ndefaultEventSources()\n')):
                self.assertEqual(good[k].count(name), 1)
                fails(lambda: ent(over={k: good[k].replace(name, name[:-2] + b'x\n', 1)}), 'pinned plan 1044 text')       # one byte changed
                fails(lambda: ent(origin={k: '07_kernel/' + k}), 'origin is the SPARC overlay')
                fails(lambda: ent(drop=(k,)), k)
            k0 = sorted(base)[0]
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[k0]; return e
            fails(missing, k0)
            m2 = os.path.join(alt, 'm3p1041-stage')
            with open(S.STAGE_1041 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_1041 = m2
            fails(lambda: ent(), 'pinned m3p1041 manifest')
        finally:
            S.STAGE_1041 = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)

    def test_precheck_1049(self):                                # plan 1049 (D387): the SPARC overlay files vers.c, init_sysent.c, vfs_conf.c (replaced) and conf.c (added)
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep = S.STAGE_1044
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 1049][-3:], [1041, 1044, 1049])
            ks = ['src/bsd/dev/sparc/conf.c', 'src/bsd/kern/init_sysent.c', 'src/bsd/vfs/vfs_conf.c', 'src/conf/vers.c']
            self.assertEqual(sorted(S.PS1049), ks)
            self.assertEqual(sorted(x for x, v in S.SPARC_C.items() if v == 1049), ks)
            self.assertEqual(len([v for v in S.SPARC_C.values() if v <= 1049]), 116)
            self.assertEqual([x for x, v in S.SPARC_C.items() if v == 1044], ['src/bsd/dev/sparc/BasicConsole.c', 'src/bsd/dev/sparc/FBConsole.c', 'src/machdep/sparc/ev.c'])           # earlier files unchanged
            for k in ks:
                for plan in [x for x in allowed if x < 1049]:
                    self.assertEqual(S.overlay_kind(k, False, plan), 'skip', plan)
                self.assertEqual(S.overlay_kind(k, False, 1049), 'sparc_c')
            with open(S.STAGE_1044 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            self.assertEqual(sorted(set(ks) & set(base)), [x for x in ks if x != 'src/bsd/dev/sparc/conf.c'])
            good = {k: open(os.path.join('07_kernel/v183.34/sparc', k), 'rb').read() for k in ks}
            self.assertEqual({k: hashlib.sha256(v).hexdigest() for k, v in good.items()}, S.PS1049)
            def ent(over=None, origin=None, drop=()):
                e = dict(base)
                for k in ks:
                    if k in drop:
                        continue
                    b = (over or {}).get(k, good[k])
                    os.makedirs(os.path.dirname(os.path.join(d, k)), exist_ok=True)
                    with open(os.path.join(d, k), 'wb') as f:
                        f.write(b)
                    e[k] = (k, (origin or {}).get(k, os.path.join('07_kernel/v183.34/sparc', k)), hashlib.sha256(b).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_1049(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_1049(d, ent())
            self.assertEqual(len(pre), 16)
            self.assertTrue(all(x['ok'] for x in pre))
            for k, name in ((ks[0], b'\nstruct cdevsw\tcdevsw[] =\n'), (ks[1], b'\n#define syss(fn,no) {no, 0, fn}\n'), (ks[2], b'\nstruct vfssw vfssw[] = {\n'), (ks[3], b'\nint  version_minor      = 2;\n')):
                self.assertEqual(good[k].count(name), 1)
                fails(lambda: ent(over={k: good[k].replace(name, name[:-2] + b'x\n', 1)}), 'pinned plan 1049 text')       # one byte changed
                fails(lambda: ent(origin={k: '07_kernel/' + k}), 'origin is the SPARC overlay')
                fails(lambda: ent(drop=(k,)), k if k == 'src/bsd/dev/sparc/conf.c' else '')
            k0 = sorted(base)[0]
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[k0]; return e
            fails(missing, k0)
            m2 = os.path.join(alt, 'm3p1044-stage')
            with open(S.STAGE_1044 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_1044 = m2
            fails(lambda: ent(), 'pinned m3p1044 manifest')
        finally:
            S.STAGE_1044 = keep
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)

    def test_precheck_1052(self):                                # plan 1052 (D390): the 07 main-tree files NXSpinLock.m, NXConditionLock.m, NXLock.m (added)
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep, keep_ovl = S.STAGE_1049, S.OVL
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 1052][-3:], [1044, 1049, 1052])
            ks = ['src/driverkit/libDriver/Kernel/NXConditionLock.m', 'src/driverkit/libDriver/Kernel/NXLock.m', 'src/driverkit/libDriver/Kernel/NXSpinLock.m']
            self.assertEqual(sorted(S.PS1052), ks)
            self.assertEqual(sorted(S.MAIN_07), ks)
            self.assertEqual(set(S.MAIN_07.values()), {1052})
            self.assertFalse(set(ks) & set(S.SPARC_C))
            self.assertEqual(len([v for v in S.SPARC_C.values() if v <= 1049]), 116)                          # SPARC overlay files unchanged
            with open(S.STAGE_1049 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            self.assertEqual(len(base), 955)
            self.assertFalse(set(ks) & set(base))
            good = {k: open(os.path.join('07_kernel', k), 'rb').read() for k in ks}
            self.assertEqual({k: hashlib.sha256(v).hexdigest() for k, v in good.items()}, S.PS1052)
            def ent(over=None, origin=None, drop=()):
                e = dict(base)
                for k in ks:
                    if k in drop:
                        continue
                    b = (over or {}).get(k, good[k])
                    os.makedirs(os.path.dirname(os.path.join(d, k)), exist_ok=True)
                    with open(os.path.join(d, k), 'wb') as f:
                        f.write(b)
                    e[k] = (k, (origin or {}).get(k, os.path.join('07_kernel', k)), hashlib.sha256(b).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_1052(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_1052(d, ent())
            self.assertEqual(len(pre), 12)
            self.assertTrue(all(x['ok'] for x in pre))
            for k in ks:
                self.assertEqual(good[k].count(b'@implementation'), 1)
                fails(lambda: ent(over={k: good[k].replace(b'@implementation', b'@implementatioN', 1)}), 'pinned plan 1052 text')       # one byte changed
                fails(lambda: ent(origin={k: os.path.join('07_kernel/v183.34/sparc', k)}), 'origin is the 07 main file')
                fails(lambda: ent(drop=(k,)), k)
            k0 = sorted(base)[0]
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def other_origin():
                e = ent(); e[k0] = (e[k0][0], 'x', e[k0][2]); return e
            fails(other_origin, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[k0]; return e
            fails(missing, k0)
            ov = os.path.join(alt, 'ovl')
            os.makedirs(os.path.dirname(os.path.join(ov, ks[0])))
            with open(os.path.join(ov, ks[0]), 'wb') as f:
                f.write(good[ks[0]])
            S.OVL = keep_ovl + [ov]
            fails(lambda: ent(), 'no common or SPARC overlay of it')
            S.OVL = keep_ovl
            m2 = os.path.join(alt, 'm3p1049-stage')
            with open(S.STAGE_1049 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_1049 = m2
            fails(lambda: ent(), 'pinned m3p1049 manifest')
        finally:
            S.STAGE_1049, S.OVL = keep, keep_ovl
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)

    def test_precheck_1055(self):                                # plan 1055 (D393): the ten ADD_07 files (added)
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep, keep_ovl = S.STAGE_1052, S.OVL
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 1055][-3:], [1049, 1052, 1055])
            ks = sorted(S.ADD_07)
            self.assertEqual(len(ks), 10)
            self.assertEqual(sorted(S.PS1055), ks)
            self.assertEqual({v[1] for v in S.ADD_07.values()}, {1055})
            self.assertFalse(set(ks) & set(S.MAIN_07))
            self.assertFalse(set(ks) & set(S.SPARC_C))
            self.assertEqual(len([v for v in S.SPARC_C.values() if v <= 1049]), 116)                          # SPARC overlay files unchanged
            with open(S.STAGE_1052 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            self.assertEqual(len(base), 958)
            self.assertFalse(set(ks) & set(base))
            good = {k: open(S.ADD_07[k][0], 'rb').read() for k in ks}
            self.assertEqual({k: hashlib.sha256(v).hexdigest() for k, v in good.items()}, S.PS1055)
            def ent(over=None, origin=None, drop=()):
                e = dict(base)
                for k in ks:
                    if k in drop:
                        continue
                    b = (over or {}).get(k, good[k])
                    os.makedirs(os.path.dirname(os.path.join(d, k)), exist_ok=True)
                    with open(os.path.join(d, k), 'wb') as f:
                        f.write(b)
                    e[k] = (k, (origin or {}).get(k, S.ADD_07[k][0]), hashlib.sha256(b).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_1055(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_1055(d, ent())
            self.assertEqual(len(pre), 40)
            self.assertTrue(all(x['ok'] for x in pre))
            for k in ks:
                fails(lambda: ent(over={k: good[k][:-1] + b' '}), 'pinned plan 1055 text')       # one byte changed
                fails(lambda: ent(origin={k: os.path.join('07_kernel/v183.34/sparc', k)}), 'origin is its 07 file')
                fails(lambda: ent(drop=(k,)), k)
            k0 = sorted(base)[0]
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def other_origin():
                e = ent(); e[k0] = (e[k0][0], 'x', e[k0][2]); return e
            fails(other_origin, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[k0]; return e
            fails(missing, k0)
            ov = os.path.join(alt, 'ovl')
            os.makedirs(os.path.dirname(os.path.join(ov, ks[0])))
            with open(os.path.join(ov, ks[0]), 'wb') as f:
                f.write(good[ks[0]])
            S.OVL = keep_ovl + [ov]
            fails(lambda: ent(), 'no common or SPARC overlay of it')
            S.OVL = keep_ovl
            m2 = os.path.join(alt, 'm3p1052-stage')
            with open(S.STAGE_1052 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_1052 = m2
            fails(lambda: ent(), 'pinned m3p1052 manifest')
        finally:
            S.STAGE_1052, S.OVL = keep, keep_ovl
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)

    def test_precheck_1132(self):                                # plan 1132 (D431): notices in SUNMouse.h, nothing added
        import json, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        try:
            with open(S.__file__) as f:
                allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', f.read()).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 1132][-2:], [1131, 1132])
            some = sorted(S.want_1132())
            self.assertEqual(len(some), 1)
            st = '08_build/runs/tools/m3p1132-base-stage'
            with open(st + '.manifest.json') as f:
                good = {e[0]: tuple(e[:3]) for e in json.load(f)['files']}
            pre = S.precheck_1132(st, dict(good))
            self.assertEqual((len(pre), all(x['ok'] for x in pre)), (1, True))
            with open(S.STAGE_1131 + '.manifest.json') as f:
                before = {e[0]: tuple(e[:3]) for e in json.load(f)['files']}
            old = [x for x in sorted(good) if x not in some][0]
            for change in [{x: (x, good[x][1], '0' * 64)} for x in some] + [{x: (x, '07_kernel/other', good[x][2])} for x in some] + [{x: before[x]} for x in some] + [
                    {old: (old, good[old][1], '0' * 64)}, {old: (old, '07_kernel/other', good[old][2])}, {'src/x.h': ('src/x.h', '07_kernel/x.h', '0' * 64)}]:
                with self.assertRaises(AssertionError):
                    S.precheck_1132(st, dict(good, **change))
            for x in [old] + some:
                with self.assertRaises(AssertionError):
                    S.precheck_1132(st, {a: v for a, v in good.items() if a != x})
        finally:
            os.chdir(cwd)

    def test_precheck_1131(self):                                # plan 1131 (D430): notices in 44 nextdev_private files of the stage, nothing added
        import json, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        try:
            with open(S.__file__) as f:
                allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', f.read()).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 1131][-2:], [1128, 1131])
            some = sorted(S.want_1131())
            self.assertEqual(len(some), 44)
            st = '08_build/runs/tools/m3p1131-base-stage'
            with open(st + '.manifest.json') as f:
                good = {e[0]: tuple(e[:3]) for e in json.load(f)['files']}
            pre = S.precheck_1131(st, dict(good))
            self.assertEqual((len(pre), all(x['ok'] for x in pre)), (44, True))
            with open(S.STAGE_1128 + '.manifest.json') as f:
                before = {e[0]: tuple(e[:3]) for e in json.load(f)['files']}
            old = [x for x in sorted(good) if x not in some][0]
            for change in [{x: (x, good[x][1], '0' * 64)} for x in some] + [{x: (x, '07_kernel/other', good[x][2])} for x in some] + [{x: before[x]} for x in some] + [
                    {old: (old, good[old][1], '0' * 64)}, {old: (old, '07_kernel/other', good[old][2])}, {'src/x.h': ('src/x.h', '07_kernel/x.h', '0' * 64)}]:
                with self.assertRaises(AssertionError):
                    S.precheck_1131(st, dict(good, **change))
            for x in [old] + some:
                with self.assertRaises(AssertionError):
                    S.precheck_1131(st, {a: v for a, v in good.items() if a != x})
        finally:
            os.chdir(cwd)

    def test_precheck_1128(self):                                # plan 1128 (D427): no change of the SPARC stage
        import json, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        try:
            with open(S.__file__) as f:
                allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', f.read()).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 1128][-2:], [1127, 1128])
            st = '08_build/runs/tools/m3p1128-base-stage'
            with open(st + '.manifest.json') as f:
                good = {e[0]: tuple(e[:3]) for e in json.load(f)['files']}
            self.assertEqual([x['ok'] for x in S.precheck_1128(st, dict(good))], [True])
            old = sorted(good)[0]
            for change in [{old: (old, good[old][1], '0' * 64)}, {old: (old, '07_kernel/other', good[old][2])}, {'src/x.h': ('src/x.h', '07_kernel/x.h', '0' * 64)}]:
                with self.assertRaises(AssertionError):
                    S.precheck_1128(st, dict(good, **change))
            with self.assertRaises(AssertionError):
                S.precheck_1128(st, {a: v for a, v in good.items() if a != old})
        finally:
            os.chdir(cwd)

    def test_precheck_1127(self):                                # plan 1127 (D426): notices in four SPARC overlay files, nothing added
        import json, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        try:
            with open(S.__file__) as f:
                allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', f.read()).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 1127][-2:], [1126, 1127])
            some = sorted(S.want_1127())
            self.assertEqual(len(some), 4)
            st = '08_build/runs/tools/m3p1127-base-stage'
            with open(st + '.manifest.json') as f:
                good = {e[0]: tuple(e[:3]) for e in json.load(f)['files']}
            pre = S.precheck_1127(st, dict(good))
            self.assertEqual((len(pre), all(x['ok'] for x in pre)), (4, True))
            with open(S.STAGE_1126 + '.manifest.json') as f:
                before = {e[0]: tuple(e[:3]) for e in json.load(f)['files']}
            old = [x for x in sorted(good) if x not in some][0]
            for change in [{x: (x, good[x][1], '0' * 64)} for x in some] + [{x: (x, '07_kernel/other', good[x][2])} for x in some] + [{x: before[x]} for x in some] + [
                    {old: (old, good[old][1], '0' * 64)}, {old: (old, '07_kernel/other', good[old][2])}, {'src/x.h': ('src/x.h', '07_kernel/x.h', '0' * 64)}]:
                with self.assertRaises(AssertionError):
                    S.precheck_1127(st, dict(good, **change))
            for x in [old] + some:
                with self.assertRaises(AssertionError):
                    S.precheck_1127(st, {a: v for a, v in good.items() if a != x})
        finally:
            os.chdir(cwd)

    def test_precheck_1126(self):                                # plan 1126 (D425): notices in 38 main files of the stage, nothing added
        import json, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        try:
            with open(S.__file__) as f:
                allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', f.read()).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 1126][-2:], [1123, 1126])
            some = sorted(S.want_1126())
            self.assertEqual(len(some), 38)
            st = '08_build/runs/tools/m3p1126-base-stage'
            with open(st + '.manifest.json') as f:
                good = {e[0]: tuple(e[:3]) for e in json.load(f)['files']}
            pre = S.precheck_1126(st, dict(good))
            self.assertEqual((len(pre), all(x['ok'] for x in pre)), (38, True))
            with open(S.STAGE_1123 + '.manifest.json') as f:
                before = {e[0]: tuple(e[:3]) for e in json.load(f)['files']}
            old = [x for x in sorted(good) if x not in some][0]
            for change in [{x: (x, good[x][1], '0' * 64)} for x in some] + [{x: (x, '07_kernel/other', good[x][2])} for x in some] + [{x: before[x]} for x in some] + [
                    {old: (old, good[old][1], '0' * 64)}, {old: (old, '07_kernel/other', good[old][2])}, {'src/x.h': ('src/x.h', '07_kernel/x.h', '0' * 64)}]:
                with self.assertRaises(AssertionError):
                    S.precheck_1126(st, dict(good, **change))
            for x in [old] + some:
                with self.assertRaises(AssertionError):
                    S.precheck_1126(st, {a: v for a, v in good.items() if a != x})
        finally:
            os.chdir(cwd)

    def test_precheck_1123(self):                                # plan 1123 (D424): notices in one overlay file, one overlay file gone, nothing added
        import json, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        try:
            with open(S.__file__) as f:
                allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', f.read()).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 1123][-2:], [1120, 1123])
            some = sorted(S.want_1123())
            self.assertEqual(len(some), 2)
            st = '08_build/runs/tools/m3p1123-base-stage'
            with open(st + '.manifest.json') as f:
                good = {e[0]: tuple(e[:3]) for e in json.load(f)['files']}
            pre = S.precheck_1123(st, dict(good))
            self.assertEqual((len(pre), all(x['ok'] for x in pre)), (3, True))
            with open(S.STAGE_1120 + '.manifest.json') as f:
                before = {e[0]: tuple(e[:3]) for e in json.load(f)['files']}
            old = [x for x in sorted(good) if x not in some][0]
            for change in [{x: (x, good[x][1], '0' * 64)} for x in some] + [{x: (x, '07_kernel/other', good[x][2])} for x in some] + [{x: before[x]} for x in some] + [
                    {old: (old, good[old][1], '0' * 64)}, {old: (old, '07_kernel/other', good[old][2])}, {'src/x.h': ('src/x.h', '07_kernel/x.h', '0' * 64)}]:
                with self.assertRaises(AssertionError):
                    S.precheck_1123(st, dict(good, **change))
            for x in [old] + some:
                with self.assertRaises(AssertionError):
                    S.precheck_1123(st, {a: v for a, v in good.items() if a != x})
        finally:
            os.chdir(cwd)

    def test_precheck_1120(self):
        """plan 1120: the stage equals the pinned plan 1118 stage; one changed, one missing and one added entry are rejected"""
        d = '08_build/runs/tools/m3p1120-base-stage'
        ent = {e[0]: list(e[:3]) for e in S.json.load(open(d + '.manifest.json'))['files']}
        self.assertEqual([x['ok'] for x in S.precheck_1120(d, ent)], [True])
        k = sorted(ent)[0]
        for bad in (dict(ent, **{k: ent[k][:2] + ['0' * 64]}), {x: ent[x] for x in ent if x != k}, dict(ent, **{'src/x.c': ['src/x.c', 'x', '0' * 64]})):
            with self.assertRaises(AssertionError):
                S.precheck_1120(d, bad)

    def test_precheck_1118(self):                                # plan 1118 (D419): a statement in one overlay file, nothing added
        import json, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        try:
            with open(S.__file__) as f:
                allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', f.read()).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 1118][-2:], [1113, 1118])
            some = sorted(S.want_1118())
            self.assertEqual(len(some), 1)
            st = '08_build/runs/tools/m3p1118-base-stage'
            with open(st + '.manifest.json') as f:
                good = {e[0]: tuple(e[:3]) for e in json.load(f)['files']}
            pre = S.precheck_1118(st, dict(good))
            self.assertEqual((len(pre), all(x['ok'] for x in pre)), (3, True))
            with open(S.STAGE_1113 + '.manifest.json') as f:
                before = {e[0]: tuple(e[:3]) for e in json.load(f)['files']}
            old = [x for x in sorted(good) if x not in some][0]
            for change in [{x: (x, good[x][1], '0' * 64)} for x in some] + [{x: (x, '07_kernel/other', good[x][2])} for x in some] + [{x: before[x]} for x in some] + [
                    {old: (old, good[old][1], '0' * 64)}, {old: (old, '07_kernel/other', good[old][2])}, {'src/x.h': ('src/x.h', '07_kernel/x.h', '0' * 64)}]:
                with self.assertRaises(AssertionError):
                    S.precheck_1118(st, dict(good, **change))
            for x in [old] + some:
                with self.assertRaises(AssertionError):
                    S.precheck_1118(st, {a: v for a, v in good.items() if a != x})
        finally:
            os.chdir(cwd)

    def test_precheck_1113(self):
        """plan 1113: the stage equals the pinned plan 1111 stage; one changed, one missing and one added entry are rejected"""
        d = '08_build/runs/tools/m3p1113-base-stage'
        ent = {e[0]: list(e[:3]) for e in S.json.load(open(d + '.manifest.json'))['files']}
        self.assertEqual([x['ok'] for x in S.precheck_1113(d, ent)], [True])
        k = sorted(ent)[0]
        for bad in (dict(ent, **{k: ent[k][:2] + ['0' * 64]}), {x: ent[x] for x in ent if x != k}, dict(ent, **{'src/x.c': ['src/x.c', 'x', '0' * 64]})):
            with self.assertRaises(AssertionError):
                S.precheck_1113(d, bad)

    def test_precheck_1111(self):                                # plan 1111 (D419): notices in eight overlay files, nothing added
        import json, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        try:
            with open(S.__file__) as f:
                allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', f.read()).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 1111][-2:], [1109, 1111])
            some = sorted(S.want_1111())
            self.assertEqual(len(some), 8)
            st = '08_build/runs/tools/m3p1111-base-stage'
            with open(st + '.manifest.json') as f:
                good = {e[0]: tuple(e[:3]) for e in json.load(f)['files']}
            pre = S.precheck_1111(st, dict(good))
            self.assertEqual((len(pre), all(x['ok'] for x in pre)), (24, True))
            with open(S.STAGE_1109 + '.manifest.json') as f:
                before = {e[0]: tuple(e[:3]) for e in json.load(f)['files']}
            old = [x for x in sorted(good) if x not in some][0]
            for change in [{x: (x, good[x][1], '0' * 64)} for x in some] + [{x: (x, '07_kernel/other', good[x][2])} for x in some] + [{x: before[x]} for x in some] + [
                    {old: (old, good[old][1], '0' * 64)}, {old: (old, '07_kernel/other', good[old][2])}, {'src/x.h': ('src/x.h', '07_kernel/x.h', '0' * 64)}]:
                with self.assertRaises(AssertionError):
                    S.precheck_1111(st, dict(good, **change))
            for x in [old] + some:
                with self.assertRaises(AssertionError):
                    S.precheck_1111(st, {a: v for a, v in good.items() if a != x})
        finally:
            os.chdir(cwd)

    def test_precheck_1109(self):                                # plan 1109 (D419): notices in six overlay files, nothing added
        import json, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        try:
            with open(S.__file__) as f:
                allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', f.read()).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 1109][-2:], [1106, 1109])
            some = sorted(S.want_1109())
            self.assertEqual(len(some), 6)
            st = '08_build/runs/tools/m3p1109-base-stage'
            with open(st + '.manifest.json') as f:
                good = {e[0]: tuple(e[:3]) for e in json.load(f)['files']}
            pre = S.precheck_1109(st, dict(good))
            self.assertEqual((len(pre), all(x['ok'] for x in pre)), (18, True))
            with open(S.STAGE_1106 + '.manifest.json') as f:
                before = {e[0]: tuple(e[:3]) for e in json.load(f)['files']}
            old = [x for x in sorted(good) if x not in some][0]
            for change in [{x: (x, good[x][1], '0' * 64)} for x in some] + [{x: (x, '07_kernel/other', good[x][2])} for x in some] + [{x: before[x]} for x in some] + [
                    {old: (old, good[old][1], '0' * 64)}, {old: (old, '07_kernel/other', good[old][2])}, {'src/x.h': ('src/x.h', '07_kernel/x.h', '0' * 64)}]:
                with self.assertRaises(AssertionError):
                    S.precheck_1109(st, dict(good, **change))
            for x in [old] + some:
                with self.assertRaises(AssertionError):
                    S.precheck_1109(st, {a: v for a, v in good.items() if a != x})
        finally:
            os.chdir(cwd)

    def test_precheck_1106(self):                                # plan 1106 (D419): notices in three overlay files, nothing added
        import json, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        try:
            with open(S.__file__) as f:
                allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', f.read()).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 1106][-2:], [1097, 1106])
            some = sorted(S.want_1106())
            self.assertEqual(len(some), 3)
            st = '08_build/runs/tools/m3p1106-base-stage'
            with open(st + '.manifest.json') as f:
                good = {e[0]: tuple(e[:3]) for e in json.load(f)['files']}
            pre = S.precheck_1106(st, dict(good))
            self.assertEqual((len(pre), all(x['ok'] for x in pre)), (9, True))
            with open(S.STAGE_1097 + '.manifest.json') as f:
                before = {e[0]: tuple(e[:3]) for e in json.load(f)['files']}
            old = [x for x in sorted(good) if x not in some][0]
            for change in [{x: (x, good[x][1], '0' * 64)} for x in some] + [{x: (x, '07_kernel/other', good[x][2])} for x in some] + [{x: before[x]} for x in some] + [
                    {old: (old, good[old][1], '0' * 64)}, {old: (old, '07_kernel/other', good[old][2])}, {'src/x.h': ('src/x.h', '07_kernel/x.h', '0' * 64)}]:
                with self.assertRaises(AssertionError):
                    S.precheck_1106(st, dict(good, **change))
            for x in [old] + some:
                with self.assertRaises(AssertionError):
                    S.precheck_1106(st, {a: v for a, v in good.items() if a != x})
        finally:
            os.chdir(cwd)

    def test_precheck_1097(self):                                # plan 1097 (D418): 13 changed overlay files and the header vmmeter.h, nothing added
        import json, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        try:
            with open(S.__file__) as f:
                allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', f.read()).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 1097][-2:], [1093, 1097])
            vm = 'src/bsd/sys/vmmeter.h'
            self.assertEqual([S.overlay_kind(vm, False, p) for p in (811, 1093, 1097)], ['skip', 'skip', 'header'])
            some = sorted(S.want_1097())
            self.assertEqual((len(some), [S.overlay_kind(x, False, 1097) for x in some if x != vm]), (14, ['sparc_c'] * 13))
            st = '08_build/runs/tools/m3p1097-stage'
            with open(st + '.manifest.json') as f:
                good = {e[0]: tuple(e[:3]) for e in json.load(f)['files']}
            pre = S.precheck_1097(st, dict(good))
            self.assertEqual((len(pre), all(x['ok'] for x in pre)), (56, True))
            with open(S.STAGE_1093 + '.manifest.json') as f:
                before = {e[0]: tuple(e[:3]) for e in json.load(f)['files']}
            old = [x for x in sorted(good) if x not in some][0]
            for change in [{x: (x, good[x][1], '0' * 64)} for x in some] + [{x: (x, '07_kernel/other', good[x][2])} for x in some] + [{x: before[x]} for x in some] + [
                    {old: (old, good[old][1], '0' * 64)}, {old: (old, '07_kernel/other', good[old][2])}, {'src/x.h': ('src/x.h', '07_kernel/x.h', '0' * 64)}]:
                with self.assertRaises(AssertionError):
                    S.precheck_1097(st, dict(good, **change))
            for x in [old] + some:
                with self.assertRaises(AssertionError):
                    S.precheck_1097(st, {a: v for a, v in good.items() if a != x})
        finally:
            os.chdir(cwd)

    def test_precheck_1093(self):                                # plan 1093 (D414): two new overlay files, nothing else changed
        import json, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        try:
            with open(S.__file__) as f:
                allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', f.read()).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 1093][-2:], [1090, 1093])
            some = ['src/bsd/dev/sparc/esp.c', 'src/bsd/dev/sparc/scsi_subr.c']
            for x in some:
                self.assertEqual([S.overlay_kind(x, False, p) for p in (1090, 1093)], ['skip', 'sparc_c'])
            st = '08_build/runs/tools/m3p1093-stage'
            with open(st + '.manifest.json') as f:
                good = {e[0]: tuple(e[:3]) for e in json.load(f)['files']}
            pre = S.precheck_1093(st, dict(good))
            self.assertEqual((len(pre), all(x['ok'] for x in pre)), (8, True))
            old = [x for x in sorted(good) if x not in some][0]
            for change in [{x: (x, good[x][1], '0' * 64)} for x in some] + [{x: (x, '07_kernel/other', good[x][2])} for x in some] + [
                    {old: (old, good[old][1], '0' * 64)}, {old: (old, '07_kernel/other', good[old][2])}, {'src/x.h': ('src/x.h', '07_kernel/x.h', '0' * 64)}]:
                with self.assertRaises(AssertionError):
                    S.precheck_1093(st, dict(good, **change))
            for x in [old] + some:
                with self.assertRaises(AssertionError):
                    S.precheck_1093(st, {a: v for a, v in good.items() if a != x})
        finally:
            os.chdir(cwd)

    def test_precheck_1090(self):                                # plan 1090 (D413): two files changed, now the overlay files
        import json, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        try:
            with open(S.__file__) as f:
                allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', f.read()).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 1090][-2:], [1086, 1090])
            some = ['src/bsd/kern/kern_prot.c', 'src/bsd/netinet/ip_output.c']
            for x in some:
                self.assertEqual([S.overlay_kind(x, False, p) for p in (1086, 1090)], ['skip', 'sparc_c'])
            st = '08_build/runs/tools/m3p1090-stage'
            with open(st + '.manifest.json') as f:
                good = {e[0]: tuple(e[:3]) for e in json.load(f)['files']}
            pre = S.precheck_1090(st, dict(good))
            self.assertEqual((len(pre), all(x['ok'] for x in pre)), (8, True))
            with open(S.STAGE_1086 + '.manifest.json') as f:
                before = {e[0]: tuple(e[:3]) for e in json.load(f)['files']}
            old = [x for x in sorted(good) if x not in some][0]
            for change in [{x: (x, good[x][1], '0' * 64)} for x in some] + [{x: (x, '07_kernel/other', good[x][2])} for x in some] + [
                    {x: before[x]} for x in some] + [{old: (old, good[old][1], '0' * 64)}, {'src/x.h': ('src/x.h', '07_kernel/x.h', '0' * 64)}]:
                with self.assertRaises(AssertionError):
                    S.precheck_1090(st, dict(good, **change))
            for x in [old] + some:
                with self.assertRaises(AssertionError):
                    S.precheck_1090(st, {a: v for a, v in good.items() if a != x})
        finally:
            os.chdir(cwd)

    def test_precheck_1086(self):                                # plan 1086 (D413): two overlay files added, three files changed
        import json, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        try:
            with open(S.__file__) as f:
                allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', f.read()).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 1086][-2:], [1077, 1086])
            want, ov = S.want_1086()
            self.assertEqual((len(want), len(ov), len(S.ADD_1086), {v[1] for v in S.ADD_1086.values()}), (5, 4, 1, {1086}))
            m, k = 'src/machdep/sparc/ioconf.c', 'src/machdep/sparc/locore.s'
            for x in (m, 'src/bsd/dev/sparc/keytables.c'):
                self.assertEqual([S.overlay_kind(x, False, p) for p in (1077, 1086)], ['skip', 'sparc_c'])
            st = '08_build/runs/tools/m3p1086-stage'
            with open(st + '.manifest.json') as f:
                good = {e[0]: tuple(e[:3]) for e in json.load(f)['files']}
            pre = S.precheck_1086(st, dict(good))
            self.assertEqual((len(pre), all(x['ok'] for x in pre)), (20, True))
            with open(S.STAGE_1077 + '.manifest.json') as f:
                before = {e[0]: tuple(e[:3]) for e in json.load(f)['files']}
            some = sorted(want)
            old = [x for x in sorted(good) if x not in want][0]
            for change in [{x: (x, good[x][1], '0' * 64)} for x in some] + [{x: (x, '07_kernel/other', good[x][2])} for x in some] + [
                    {x: before[x]} for x in some if x in before] + [{old: (old, good[old][1], '0' * 64)}, {'src/x.h': ('src/x.h', '07_kernel/x.h', '0' * 64)}]:
                with self.assertRaises(AssertionError):
                    S.precheck_1086(st, dict(good, **change))
            for x in (old, m, k):
                with self.assertRaises(AssertionError):
                    S.precheck_1086(st, {a: v for a, v in good.items() if a != x})
        finally:
            os.chdir(cwd)

    def test_precheck_1077(self):                                # plan 1077 (D407): seven files added, two changed
        import json, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        try:
            with open(S.__file__) as f:
                allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', f.read()).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 1077][-2:], [1073, 1077])
            want, ov = S.want_1077()
            self.assertEqual((len(want), len(ov), len(S.ADD_1077), {v[1] for v in S.ADD_1077.values()}), (9, 4, 5, {1077}))
            m, k = 'src/driverkit/memcpy.c', 'src/driverkit/KernDeviceDescription.m'
            for x in (m, 'src/objc-runtime/objc-msg-sparc.s'):
                self.assertEqual([S.overlay_kind(x, False, p) for p in (1073, 1077)], ['skip', 'sparc_c'])
            for bad in ('src/objc-runtime/other.s', 'src/driverkit/other.c'):
                with self.assertRaises(AssertionError):
                    S.overlay_kind(bad, False, 1077)
            st = '08_build/runs/tools/m3p1077-stage'
            with open(st + '.manifest.json') as f:
                good = {e[0]: tuple(e[:3]) for e in json.load(f)['files']}
            pre = S.precheck_1077(st, dict(good))
            self.assertEqual((len(pre), all(x['ok'] for x in pre)), (36, True))
            with open(S.STAGE_1073 + '.manifest.json') as f:
                before = {e[0]: tuple(e[:3]) for e in json.load(f)['files']}
            some = [m, k, 'src/objc-runtime/objc-msg.s', 'src/objc-runtime/objc_vers.c']
            old = [x for x in sorted(good) if x not in want][0]
            for change in [{x: (x, good[x][1], '0' * 64)} for x in some] + [{x: (x, '07_kernel/other', good[x][2])} for x in some] + [
                    {m: before[m]}, {k: before[k]}, {old: (old, good[old][1], '0' * 64)}, {'src/x.h': ('src/x.h', '07_kernel/x.h', '0' * 64)}]:
                with self.assertRaises(AssertionError):
                    S.precheck_1077(st, dict(good, **change))
            for x in (old, m):
                with self.assertRaises(AssertionError):
                    S.precheck_1077(st, {a: v for a, v in good.items() if a != x})
        finally:
            os.chdir(cwd)

    def test_precheck_1073(self):                                # plan 1073 (D402): 51 files added, one changed
        import json, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        try:
            with open(S.__file__) as f:
                allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', f.read()).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 1073][-2:], [1071, 1073])
            want, ov = S.want_1073()
            self.assertEqual((len(want), len(ov), len(S.ADD_1073), {v[1] for v in S.ADD_1073.values()}), (52, 16, 36, {1073}))
            m = 'src/driverkit/sparc/autoconf_sparc.m'
            self.assertEqual(sorted(k for k, v in S.OVLFROM.items() if 925 < v <= 1073), ['src/driverkit/sparc/SPARCKernBus.h', 'src/driverkit/sparc/SPARCKernDeviceDescription.h', 'src/machdep/sparc/kernBootStruct.h'])
            self.assertEqual([S.overlay_kind(m, False, p) for p in (1071, 1073)], ['skip', 'sparc_c'])
            self.assertEqual([S.overlay_kind('src/machdep/sparc/kernBootStruct.h', False, p) for p in (1071, 1073)], ['skip', 'header'])
            for bad in ('src/driverkit/sparc/other.m', 'src/driverkit/sparc/other.c'):
                with self.assertRaises(AssertionError):
                    S.overlay_kind(bad, False, 1073)
            st = '08_build/runs/tools/m3p1073-stage'
            with open(st + '.manifest.json') as f:
                good = {e[0]: tuple(e[:3]) for e in json.load(f)['files']}
            pre = S.precheck_1073(st, dict(good))
            self.assertEqual((len(pre), all(x['ok'] for x in pre)), (208, True))
            with open(S.STAGE_1071 + '.manifest.json') as f:
                before = {e[0]: tuple(e[:3]) for e in json.load(f)['files']}
            some = [m, 'src/machdep/sparc/pmap.h', 'src/bsd/dev/SCSIDiskKern.m']
            old = [x for x in sorted(good) if x not in want][0]
            for change in [{k: (k, good[k][1], '0' * 64)} for k in some] + [{k: (k, '07_kernel/other', good[k][2])} for k in some] + [
                    {some[1]: before[some[1]]}, {old: (old, good[old][1], '0' * 64)}, {'src/x.h': ('src/x.h', '07_kernel/x.h', '0' * 64)}]:
                with self.assertRaises(AssertionError):
                    S.precheck_1073(st, dict(good, **change))
            for x in (old, m):
                with self.assertRaises(AssertionError):
                    S.precheck_1073(st, {k: v for k, v in good.items() if k != x})
        finally:
            os.chdir(cwd)

    def test_precheck_1071(self):                                # plan 1071 (D400): one file added, two changed
        import json, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        try:
            with open(S.__file__) as f:
                allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', f.read()).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 1071][-2:], [1069, 1071])
            self.assertEqual((len(S.ADD_1071), {v[1] for v in S.ADD_1071.values()}), (2, {1071}))
            self.assertEqual([S.overlay_kind(S.DSS_1071[0], False, p) for p in (1069, 1071)], ['skip', 'sparc_c'])
            hd = [k for k in S.ADD_1071 if k in S.ADD_1062]
            self.assertEqual(len(hd), 1)
            st = '08_build/runs/tools/m3p1071-stage'
            with open(st + '.manifest.json') as f:
                good = {e[0]: tuple(e[:3]) for e in json.load(f)['files']}
            pre = S.precheck_1071(st, dict(good))
            self.assertEqual((len(pre), all(x['ok'] for x in pre)), (12, True))
            with open(S.STAGE_1069 + '.manifest.json') as f:
                before = {e[0]: tuple(e[:3]) for e in json.load(f)['files']}
            want = sorted(set(S.ADD_1071) | {S.DSS_1071[0]})
            old = [x for x in sorted(good) if x not in want][0]
            for change in [{k: (k, good[k][1], '0' * 64)} for k in want] + [{k: (k, '07_kernel/other', good[k][2])} for k in want] + [
                    {k: before[k]} for k in want if k in before] + [{old: (old, good[old][1], '0' * 64)}, {'src/x.h': ('src/x.h', '07_kernel/x.h', '0' * 64)}]:
                with self.assertRaises(AssertionError):
                    S.precheck_1071(st, dict(good, **change))
            with self.assertRaises(AssertionError):
                S.precheck_1071(st, {x: v for x, v in good.items() if x != old})
        finally:
            os.chdir(cwd)

    def test_precheck_1069(self):                                # plan 1069 (D398): the five files of stage_sparc_add/1069.json (added)
        import json, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        try:
            with open(S.__file__) as f:
                allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', f.read()).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 1069][-2:], [1062, 1069])
            ks = set(S.ADD_1069)
            self.assertEqual((len(ks), {v[1] for v in S.ADD_1069.values()}), (5, {1069}))
            self.assertFalse(ks & (set(S.ADD_07) | set(S.ADD_1057) | set(S.ADD_1062) | set(S.MAIN_07) | set(S.SPARC_C)))
            st = '08_build/runs/tools/m3p1069-stage'
            with open(st + '.manifest.json') as f:
                good = {e[0]: tuple(e[:3]) for e in json.load(f)['files']}
            pre = S.precheck_1069(st, dict(good))
            self.assertEqual((len(pre), all(x['ok'] for x in pre)), (20, True))
            k, old = sorted(ks)[0], [x for x in sorted(good) if x not in ks][0]
            for change in ({k: (k, good[k][1], '0' * 64)}, {k: (k, '07_kernel/other', good[k][2])}, {old: (old, good[old][1], '0' * 64)}, {'src/x.h': ('src/x.h', '07_kernel/x.h', '0' * 64)}):
                with self.assertRaises(AssertionError):
                    S.precheck_1069(st, dict(good, **change))
            with self.assertRaises(AssertionError):
                S.precheck_1069(st, {x: v for x, v in good.items() if x != k})
        finally:
            os.chdir(cwd)

    def test_precheck_1062(self):                                # plan 1062 (D396): the files of stage_sparc_add/1062.json (added)
        import json, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        try:
            with open(S.__file__) as f:
                allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', f.read()).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 1062][-2:], [1057, 1062])
            ks = set(S.ADD_1062)
            self.assertEqual((len(ks), {v[1] for v in S.ADD_1062.values()}), (123, {1062}))
            self.assertFalse(ks & (set(S.ADD_07) | set(S.ADD_1057) | set(S.MAIN_07) | set(S.SPARC_C)))
            st = '08_build/runs/tools/m3p1062-stage'
            with open(st + '.manifest.json') as f:
                good = {e[0]: tuple(e[:3]) for e in json.load(f)['files']}
            pre = S.precheck_1062(st, dict(good))
            self.assertEqual((len(pre), all(x['ok'] for x in pre)), (492, True))
            k, old = sorted(ks)[0], [x for x in sorted(good) if x not in ks][0]
            for change in ({k: (k, good[k][1], '0' * 64)}, {k: (k, '07_kernel/other', good[k][2])}, {old: (old, good[old][1], '0' * 64)}, {'src/x.h': ('src/x.h', '07_kernel/x.h', '0' * 64)}):
                with self.assertRaises(AssertionError):
                    S.precheck_1062(st, dict(good, **change))
            with self.assertRaises(AssertionError):
                S.precheck_1062(st, {x: v for x, v in good.items() if x != k})
        finally:
            os.chdir(cwd)

    def test_precheck_1057(self):                                # plan 1057 (D395): the sixteen ADD_1057 files (added)
        import json, hashlib, tempfile, shutil, re
        here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        cwd = os.getcwd()
        os.chdir(here)
        d = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        alt = tempfile.mkdtemp(dir=os.path.join(here, 'scratch'))
        keep, keep_ovl = S.STAGE_1055, S.OVL
        try:
            with open(S.__file__) as f:
                src = f.read()
            allowed = [int(x) for x in re.search(r'assert PLAN in \(([^)]*)\), PLAN', src).group(1).split(',')]
            self.assertEqual([x for x in allowed if x <= 1057][-3:], [1052, 1055, 1057])
            ks = sorted(S.ADD_1057)
            self.assertEqual(len(ks), 16)
            self.assertEqual(sorted(S.PS1057), ks)
            self.assertEqual({v[1] for v in S.ADD_1057.values()}, {1057})
            self.assertFalse(set(ks) & set(S.ADD_07))
            self.assertFalse(set(ks) & set(S.MAIN_07))
            self.assertFalse(set(ks) & set(S.SPARC_C))
            self.assertEqual(len([v for v in S.SPARC_C.values() if v <= 1049]), 116)                          # SPARC overlay files unchanged
            with open(S.STAGE_1055 + '.manifest.json') as f:
                base = {e[0]: (e[0], e[1], e[2]) for e in json.load(f)['files']}
            self.assertEqual(len(base), 968)
            self.assertFalse(set(ks) & set(base))
            good = {k: open(S.ADD_1057[k][0], 'rb').read() for k in ks}
            self.assertEqual({k: hashlib.sha256(v).hexdigest() for k, v in good.items()}, S.PS1057)
            def ent(over=None, origin=None, drop=()):
                e = dict(base)
                for k in ks:
                    if k in drop:
                        continue
                    b = (over or {}).get(k, good[k])
                    os.makedirs(os.path.dirname(os.path.join(d, k)), exist_ok=True)
                    with open(os.path.join(d, k), 'wb') as f:
                        f.write(b)
                    e[k] = (k, (origin or {}).get(k, S.ADD_1057[k][0]), hashlib.sha256(b).hexdigest())
                return e
            def fails(make, text):
                with self.assertRaises(AssertionError) as cm:
                    S.precheck_1057(d, make())
                self.assertIn(text, str(cm.exception), text)
            pre = S.precheck_1057(d, ent())
            self.assertEqual(len(pre), 64)
            self.assertTrue(all(x['ok'] for x in pre))
            for k in ks:
                fails(lambda: ent(over={k: good[k][:-1] + b' '}), 'pinned plan 1057 text')       # one byte changed
                fails(lambda: ent(origin={k: os.path.join('07_kernel/v183.34/sparc', k)}), 'origin is its 07 file')
                fails(lambda: ent(drop=(k,)), k)
            k0 = sorted(base)[0]
            def other_file():
                e = ent(); e[k0] = (e[k0][0], e[k0][1], '0' * 64); return e
            fails(other_file, k0)
            def other_origin():
                e = ent(); e[k0] = (e[k0][0], 'x', e[k0][2]); return e
            fails(other_origin, k0)
            def extra():
                e = ent(); e['src/extra.c'] = ('src/extra.c', 'x', '0' * 64); return e
            fails(extra, 'src/extra.c')
            def missing():
                e = ent(); del e[k0]; return e
            fails(missing, k0)
            ov = os.path.join(alt, 'ovl')
            os.makedirs(os.path.dirname(os.path.join(ov, ks[0])))
            with open(os.path.join(ov, ks[0]), 'wb') as f:
                f.write(good[ks[0]])
            S.OVL = keep_ovl + [ov]
            fails(lambda: ent(), 'no common or SPARC overlay of it')
            S.OVL = keep_ovl
            m2 = os.path.join(alt, 'm3p1055-stage')
            with open(S.STAGE_1055 + '.manifest.json', 'rb') as f:
                mb = f.read()
            with open(m2 + '.manifest.json', 'wb') as f:
                f.write(mb + b'\n')
            S.STAGE_1055 = m2
            fails(lambda: ent(), 'pinned m3p1055 manifest')
        finally:
            S.STAGE_1055, S.OVL = keep, keep_ovl
            shutil.rmtree(d)
            shutil.rmtree(alt)
            os.chdir(cwd)


if __name__ == '__main__':
    unittest.main()
