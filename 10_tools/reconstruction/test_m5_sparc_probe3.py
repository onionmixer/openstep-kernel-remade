#!/usr/bin/env python3
"""synthetic tests of the edits of m5_sparc_probe3.py (plan 835)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe3 as V
import m5_sparc_probe as P


class T(unittest.TestCase):
    def test_edits(self):
        L = ['x'] * 718 + [V.ERR_OLD] + ['y'] * 5 + [V.LK] + ['z'] * 51 + V.RET_OLD + ['}', '\treturn(LOAD_SUCCESS);']
        t = '\n'.join(L)
        n1 = P.apply_edits(t, V.VARIANTS['x01'][1], 'sparc').split('\n')
        self.assertEqual(n1[718], V.ERR_NEW)
        n2 = P.apply_edits(t, V.VARIANTS['x02'][1], 'sparc').split('\n')
        self.assertEqual(n2[724:726], ['\terror = LOAD_SUCCESS;', V.LK])
        n3 = P.apply_edits(t, V.VARIANTS['x03'][1], 'sparc').split('\n')
        self.assertEqual((n3[718], n3[776:778], n3[-1]), (V.ERR_NEW, V.RET_NEW, '\treturn(LOAD_SUCCESS);'))   # only the block's return

    def test_plan836(self):                                      # plan 836: tcp_output Net/2 opt
        L = ['x'] * 67 + [V.TI] + ['y'] * 164 + [V.OL, 'h', V.MS_OLD] + ['z'] * 57 + [V.BC_OLD, 'e']
        t = '\n'.join(L)
        n1 = P.apply_edits(t, V.VARIANTS836['y01'][1], 'sparc').split('\n')
        self.assertEqual(n1[67:69], [V.TI, '\tu_char *opt;'])
        self.assertEqual(n1[233:237], ['\t\topt = tcp_initopt;', V.OL, 'h', V.MS_NEW])
        self.assertEqual(n1[-2], V.BC_NEW)
        n2 = P.apply_edits(t, V.VARIANTS836['y02'][1], 'sparc').split('\n')
        self.assertEqual((n2[236], n2[-2]), (V.MS_OLD, V.BC_NEW))
        n3 = P.apply_edits(t, V.VARIANTS836['y03'][1], 'sparc').split('\n')
        self.assertEqual(n3[68], '\tregister u_char *opt;')
        V.set_plan(836)
        try:
            self.assertEqual((V.SRC, V.CTRL, V.rid('sparc', 'y01')), (V.TO, 'y00', 'm5p836-sparc-y01'))
        finally:
            V.set_plan(835)
        self.assertEqual(V.rid('sparc', 'x01'), 'm5p835-sparc-x01')

    def test_plan842(self):                                      # plan 842: waitpgrp
        V.set_plan(842)
        try:
            self.assertEqual((V.SRC, V.CTRL, V.rid('m68k', 'z03')), (V.KE, 'z00', 'm5p842-m68k-z03'))
            self.assertEqual(V.base_of('sparc'), '08_build/runs/tools/m3p841-stage')
            self.assertEqual(V.ref_of('sparc', ['-o', 'stage/V815__L2_154__kern_exit.o']), '08_build/runs/m3p832-cc/out/V832__L2_154__kern_exit.o')
            self.assertEqual(V.ref_of('m68k', ['-o', 'stage/M5_kern_exit.o']), os.path.join(V.REFRUN['m68k'], 'M5_kern_exit.o'))
            want = {'z01': ['\tint f, status;', '', '\tf = 0;', 'loop:'], 'z04': ['\tint status, f;'], 'z05': [V.KE_DECL[2], V.KE_DECL[0], V.KE_DECL[1]],
                    'z06': [V.KE_DECL[1], V.KE_DECL[0], V.KE_DECL[2]]}
            here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
            for arch, off in (('sparc', 0), ('m68k', 9), ('x86', 0)):
                src = open(os.path.join(here, V.base_of(arch), V.KE), encoding='latin1').read()
                L0 = src.split('\n')
                self.assertEqual(L0[613 + off:616 + off], V.KE_DECL)
                for vid, (name, edits) in V.VARIANTS842.items():
                    if vid == 'z00':
                        continue
                    n = P.apply_edits(src, edits, arch).split('\n')
                    self.assertEqual(len(n), len(L0), (arch, vid))                    # no line added or removed
                    diff = [k for k in range(len(n)) if n[k] != L0[k]]
                    self.assertTrue(diff and all(612 + off < k < 624 + off for k in diff), (arch, vid, diff))   # only 614-624
                    if vid in ('z01', 'z02'):
                        self.assertEqual(diff, [623 + off])
                        self.assertEqual(n[623 + off], '\t\t++f;' if vid == 'z01' else '\t\tf += 1;')
                    elif vid == 'z03':
                        self.assertEqual(n[615 + off:618 + off], ['\tint f = 0, status;', '', ''])
                    elif vid == 'z04':
                        self.assertEqual(n[615 + off], want['z04'][0])
                    else:
                        self.assertEqual(n[613 + off:616 + off], want[vid])
                    self.assertTrue(all('plan 822' not in L0[k] for k in diff))
        finally:
            V.set_plan(835)
        self.assertEqual((V.SRC, V.base_of('sparc'), V.ref_of('sparc', ['-o', 'stage/V815__L2_185__mach_loader.o'])),
                         (V.ML, V.BASE['sparc'], os.path.join(V.REFRUN['sparc'], 'V815__L2_185__mach_loader.o')))

    def test_plan843(self):                                      # plan 843: ipc_kmsg_copyin
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        V.set_plan(843)
        try:
            self.assertEqual((V.SRC, V.CTRL, V.rid('x86', 'w07')), (V.IK, 'w00', 'm5p843-x86-w07'))
            self.assertEqual(V.ref_of('sparc', ['-o', 'stage/V815__L2_192__ipc_kmsg.o']), '08_build/runs/m3p832-cc/out/V832__L2_192__ipc_kmsg.o')
            B, D = V.IK_BODY, V.IK_DECL
            want = {'w01': (1448, [B[1], B[0]] + B[2:]), 'w02': (1431, [D[1], D[0], D[2]]), 'w03': (1448, B[1:] + [B[0]]),
                    'w04': (1431, [D[2], D[0], D[1]]), 'w05': (1431, ['\tregister ipc_object_t dest;', D[1], D[2]]),
                    'w06': (1448, B[14:] + B[:14]), 'w07': (1448, B[:14] + [B[15], B[14]])}
            self.assertEqual(sorted(want), sorted(v for v in V.VARIANTS843 if v != 'w00'))
            for arch in V.ARCHS:
                src = open(os.path.join(here, V.base_of(arch), V.IK), encoding='latin1').read()
                L0 = src.split('\n')
                self.assertEqual((L0[1431:1434], L0[1448:1464]), (D, B))
                for vid, (k, new) in want.items():
                    n = P.apply_edits(src, V.VARIANTS843[vid][1], arch).split('\n')
                    self.assertEqual(len(n), len(L0))
                    self.assertEqual(n[k:k + len(new)], new, (arch, vid))
                    self.assertEqual(n[:k] + n[k + len(new):], L0[:k] + L0[k + len(new):], (arch, vid))   # nothing else changes
        finally:
            V.set_plan(835)
        for n, base, sref in ((842, '08_build/runs/tools/m3p841-stage', '08_build/runs/m3p832-cc/out/V832__L2_154__kern_exit.o'),
                              (836, V.BASE['sparc'], os.path.join(V.REFRUN['sparc'], 'X.o')), (835, V.BASE['sparc'], os.path.join(V.REFRUN['sparc'], 'X.o'))):
            V.set_plan(843)
            V.set_plan(n)
            try:
                self.assertEqual((V.base_of('sparc'), V.ref_of('sparc', ['-o', 'stage/X.o'])), (base, sref))
            finally:
                V.set_plan(835)

    def test_plan845(self):                                      # plan 845: miniMon
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        V.set_plan(845)
        try:
            self.assertEqual((V.SRC, V.CTRL, V.ref_of('sparc', ['-o', 'stage/X.o'])), (V.MM, 'u00', '08_build/runs/m3p832-cc/out/V832__L2_341__miniMon.o'))
            self.assertTrue(V.CONF[V.PLAN]['bss_only_ok'])
            nul, loop = ["\t*p++ = '\\0';", V.MM_NUL[1]], [['', '', V.MM_TYPE], ['\t\tdo {', '\t' + V.MM_TYPE, '\t\t} while (0);']]
            want = {'u01': {216: nul}, 'u02': {158: loop[0]}, 'u03': {216: nul, 158: loop[0]}, 'u04': {158: loop[1]}, 'u05': {216: nul, 158: loop[1]}}
            for arch in V.ARCHS:
                src = open(os.path.join(here, V.base_of(arch), V.MM), encoding='latin1').read()
                L0 = src.split('\n')
                for vid, w in want.items():
                    n = P.apply_edits(src, V.VARIANTS845[vid][1], arch).split('\n')
                    e = list(L0)
                    for k, new in w.items():
                        e[k:k + len(new)] = new
                    self.assertEqual(n, e, (arch, vid))
        finally:
            V.set_plan(835)
        self.assertTrue(V.bss_only({'reasons': ['__DATA,__bss: unverified'], 'not_match_functions': [[['_f'], 'MATCH_UNVERIFIED', 0, 0]]}))
        self.assertFalse(V.bss_only({'reasons': ['__DATA,__bss: unverified'], 'not_match_functions': [[['_f'], 'DIFF', 1, 0]]}))
        self.assertFalse(V.bss_only({'reasons': ['__DATA,__bss: unverified', '__TEXT,__text: fail'], 'not_match_functions': []}))
        for n in (843, 842, 836, 835):
            V.set_plan(845)
            V.set_plan(n)
            try:
                self.assertFalse(V.CONF[V.PLAN].get('bss_only_ok', False))
            finally:
                V.set_plan(835)

    def test_plan847(self):                                      # plan 847: spec_open VBLK
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        V.set_plan(847)
        try:
            self.assertEqual((V.SRC, V.CTRL, V.ref_of('sparc', ['-o', 'stage/X.o'])), (V.SV, 's00', '08_build/runs/m3p832-cc/out/V832__L2_307__spec_vnodeops.o'))
            self.assertFalse(V.CONF[V.PLAN].get('bss_only_ok', False))
            for arch in V.ARCHS:
                src = open(os.path.join(here, V.base_of(arch), V.SV), encoding='latin1').read()
                L0 = src.split('\n')
                self.assertEqual(L0[240:247], V.SV_VBLK)
                n = P.apply_edits(src, V.VARIANTS847['s01'][1], arch).split('\n')
                self.assertEqual(n, L0[:240] + V.SV_FLAT + L0[247:])
        finally:
            V.set_plan(835)
        for n in (845, 843, 842, 836, 835):
            V.set_plan(847)
            V.set_plan(n)
            try:
                self.assertEqual(V.CONF[V.PLAN].get('bss_only_ok', False), n == 845)
            finally:
                V.set_plan(835)

    def test_plan852(self):                                      # plan 852: rwvp line 486
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        V.set_plan(852)
        try:
            self.assertEqual((V.SRC, V.CTRL, V.CONF[V.PLAN]['sparc_fn']), (V.NV, 'r00', '_rwvp'))
            for arch in V.ARCHS:
                src = open(os.path.join(here, V.base_of(arch), V.NV), encoding='latin1').read()
                L0 = src.split('\n')
                n = P.apply_edits(src, V.VARIANTS852['r01'][1], arch).split('\n')
                self.assertEqual(n, L0[:485] + [V.NV_NEW] + L0[486:])
        finally:
            V.set_plan(835)
        for n in (847, 845, 843, 842, 836, 835):
            V.set_plan(852)
            V.set_plan(n)
            try:
                self.assertEqual((bool(V.CONF[V.PLAN].get('sparc_fn')), V.CONF[V.PLAN].get('bss_only_ok', False)), (False, n == 845))
            finally:
                V.set_plan(835)
        c = {'reasons': ['r'], 'not_match_functions': [[['_rwvp'], 'DIFF', 3, 0], [['_x'], 'DIFF', 9, 1]]}
        ok = {'reasons': ['r'], 'not_match_functions': [[['_rwvp'], 'DIFF', 0, 0], [['_x'], 'DIFF', 9, 1]]}   # inherited data failure
        self.assertTrue(V.fn_fixed('_rwvp', c, ok))
        self.assertTrue(V.fn_fixed('_rwvp', c, {'reasons': ['r'], 'not_match_functions': [[['_x'], 'DIFF', 9, 1]]}))
        self.assertFalse(V.fn_fixed('_rwvp', c, c))                                                             # still differs
        self.assertFalse(V.fn_fixed('_rwvp', c, {'reasons': ['r'], 'not_match_functions': [[['_rwvp'], 'DIFF', 0, 1], [['_x'], 'DIFF', 9, 1]]}))
        self.assertFalse(V.fn_fixed('_rwvp', c, {'reasons': ['r'], 'not_match_functions': [[['_rwvp'], 'DIFF', 0, 0], [['_x'], 'DIFF', 10, 1]]}))   # other worse
        self.assertFalse(V.fn_fixed('_rwvp', c, {'reasons': ['r', 's'], 'not_match_functions': ok['not_match_functions']}))   # reasons changed
        self.assertFalse(V.fn_fixed('_rwvp', {'reasons': [], 'not_match_functions': []}, ok))                  # nothing to fix in the control


if __name__ == '__main__':
    unittest.main()
