#!/usr/bin/env python3
"""test_m5_sparc_kxxx.py -- plan 924: synthetic tests of m5_sparc_kxxx.py (texts rebuilt here independently, negative cases)."""
import sys, os, unittest, copy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_kxxx as K

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


def rd(rel):
    return open(os.path.join(ROOT, rel), encoding='latin1').read()


SYMS = ([(n, 'SECT', '__text', True, o) for n, o in K.TEXT_PLACES] + [(n, 'UNDF', None, True, 0) for n in K.X86_UNDF])


def funcs():
    out, a = [], 0
    for n, s in K.ORIG_FUNCS:
        out.append(dict(names=[n], section='__TEXT,__text', range=(a, a + s), verdict='MATCH', bytes=0, refs_differ=0, refs_unverified=0))
        a += s
    return out


GOOD = dict(sections=[['__TEXT', '__text', 584]], l1=dict(verdict='OBJECT_MATCH', reasons=[]), placements={'__TEXT,__text': '0xf0013884'})


def J(**kw):
    a = dict(run_ok=True, compiled=True, dep_ok=True, stderr_ok=True, symbols_ok=True, functions=funcs(), global_ok=True, **GOOD)
    a.update(kw)
    return K.judge(a['run_ok'], a['compiled'], a['dep_ok'], a['stderr_ok'], a['symbols_ok'], a['sections'], a['l1'], a['placements'], a['functions'], a['global_ok'])


class T(unittest.TestCase):
    def test_header(self):
        os.chdir(ROOT)
        s = rd(K.SDK_HDR)
        S = s.split('\n')
        blk = ['#ifdef\tKERNEL_PRIVATE', '', '/*',
               ' * Authored for the reconstruction (plan 924 (SPARC); the plan 132 form of bsd/i386/reboot.h): the OPENSTEP 4.2',
               ' * SDK copy above is the public form of this header.  Only flags whose value is proven by the original kernel',
               ' * bytes are restored here.', ' */',
               '#define RB_COMMAND\t0x00100000\t/* new boot command specified (name: SDK m68k reboot.h:23; SPARC original 0xf0013a78) */',
               '', '#endif\t/* KERNEL_PRIVATE */']
        mine = '\n'.join(S[:21] + blk + S[21:])
        self.assertEqual(K.header_text(s), mine)
        self.assertEqual(mine.count('\n'), 33)
        # the x86 private header has the same frame (lines 1-21 and the last two) with the i386 guard
        x = rd('07_kernel/nextdev_private/bsd/i386/reboot.h').split('\n')
        self.assertEqual(x[:21], [l.replace('SPARC', 'I386') for l in S[:21]])
        self.assertEqual(x[-3:], [l.replace('SPARC', 'I386') for l in S[-3:]])
        with self.assertRaises(AssertionError):
            K.header_text(s.replace('Empty file', 'Empty  file'))
        with self.assertRaises(AssertionError):
            K.header_back(mine.replace('0x00100000', '0x00200000'))
        with self.assertRaises(AssertionError):
            K.header_back(mine.replace(' * bytes are restored here.\n', ''))
        self.assertEqual(K.header_back(mine), s)

    def test_k02(self):
        os.chdir(ROOT)
        m = rd(K.MAIN)
        L = m.split('\n')
        arm = ['#if\tsparc\t/* plan 924 (SPARC): RB_COMMAND is not in the SPARC SDK header; value from the SPARC original 0xf0013a78 */',
               '#define RB_COMMAND\t0x00100000\t/* name: SDK m68k reboot.h:23 */', '#endif\t/* plan 924 (SPARC) */']
        self.assertEqual(K.edit_k02(m), '\n'.join(L[:83] + arm + L[83:]))
        self.assertEqual(L[82], '#import <sys/reboot.h>')
        with self.assertRaises(AssertionError):
            K.edit_k02(m.replace('#import <sys/reboot.h>', '#import  <sys/reboot.h>'))

    def test_commands(self):
        os.chdir(ROOT)
        g = K.checked_groups()
        self.assertEqual([len(x[3]) for x in g], [221, 1, 1])
        c, e = K.command_lines(g, K.g1x_line(), 'c00')
        k, f = K.command_lines(g, K.g1x_line(), 'k01')
        self.assertEqual((len(c), len(e), len(k), len(f)), (444, 223, 446, 224))
        self.assertEqual([l.replace('P924c00__', 'X') for l in c], [l.replace('P924k01__', 'X') for l in k[:444]])
        orig = sum((x[2] for x in g), [])
        self.assertEqual([l.replace('P924c00__', 'V815__') for l in c[:442]], orig[:442])
        self.assertEqual(c[442].replace('P924c00__', 'V921__'), orig[442])
        self.assertEqual(c[443].replace('P924c00__', 'V923__'), orig[443])
        self.assertTrue(k[444].endswith('-M src/src/bsd/kern/kern_xxx.c') and k[445].endswith('-o stage/P924k01__L2_138__kern_xxx.o'))
        self.assertEqual(k[444], k[445][:k[445].index(' -c ')] + ' -M src/src/bsd/kern/kern_xxx.c')
        self.assertEqual(K.kxxx_index('k01'), 445)
        self.assertEqual(K.kxxx_index('k02'), 1)
        with self.assertRaises(AssertionError):
            K.renamed([(g[0][0], 'V816__', g[0][2], g[0][3])], 'P924c00__')

    def test_status_and_impact(self):
        st = [['%02d' % i, '0'] for i in range(5)]
        self.assertTrue(K.status_ok(st, 5))
        self.assertFalse(K.status_ok(st[:4], 5))
        self.assertFalse(K.status_ok(st[:2] + [st[1]] + st[3:], 5))
        logs = {i: (b'', b'x%d' % i) for i in range(4)}
        pairs = [('a.o', True, True, True), ('b.o', True, True, True)]
        R = K.impact(st[:4], st, 4, logs, dict(logs), pairs)
        self.assertTrue(R['no_executable_impact'] and R['file_identical_all'])
        R = K.impact(st[:4], st, 4, logs, dict(logs), [('a.o', False, True, True), pairs[1]])     # debug-only difference
        self.assertTrue(R['no_executable_impact'])
        self.assertFalse(R['file_identical_all'])
        self.assertEqual(R['not_file_identical'], ['a.o'])
        R = K.impact(st[:4], st, 4, logs, dict(logs), [('a.o', False, True, False), pairs[1]])
        self.assertFalse(R['no_executable_impact'])
        self.assertEqual(R['executable_differs'], ['a.o'])
        L2 = dict(logs)
        L2[2] = (b'warning', b'x2')
        R = K.impact(st[:4], st, 4, logs, L2, pairs)
        self.assertFalse(R['no_executable_impact'])
        self.assertEqual(R['logs_differ'], [2])
        bad = copy.deepcopy(st)
        bad[1][1] = '1'
        self.assertFalse(K.impact(bad[:4], bad, 4, logs, dict(logs), pairs)['valid'])
        self.assertFalse(K.impact(st[:4], st, 4, logs, dict(logs), pairs + [pairs[0]])['valid'])

    def test_symbols(self):
        self.assertTrue(K.symbol_gate(SYMS, SYMS)['ok'])
        self.assertTrue(K.symbol_gate(SYMS, SYMS + [('.umul', 'UNDF', None, True, 0)])['ok'])
        for extra in [('.mul', 'UNDF', None, True, 0), ('_x', 'COMMON', None, True, 8), ('_l', 'SECT', '__text', False, 4),
                      ('_d', 'SECT', '__data', True, 0), ('_a', 'ABS', None, True, 1), ('_u', 'UNDF', None, False, 0)]:
            self.assertFalse(K.symbol_gate(SYMS, SYMS + [extra])['ok'], extra)
        self.assertFalse(K.symbol_gate(SYMS, SYMS + [SYMS[0]])['ok'])
        self.assertFalse(K.symbol_gate(SYMS, [s for s in SYMS if s[0] != '_boot'])['ok'])
        moved = [(n, k, ss, e, v + 4 if n == '_reboot' else v) for n, k, ss, e, v in SYMS]
        self.assertFalse(K.symbol_gate(SYMS, moved)['ok'])

    def test_judge(self):
        self.assertEqual(J()['status'], 'supported')
        self.assertEqual(J(sections=[['__TEXT', '__text', 584], ['__DATA', '__data', 0]])['status'], 'invalid')
        self.assertEqual(J(placements={'__TEXT,__text': '0xf0013888'})['status'], 'not supported')
        f = funcs()
        self.assertEqual(J(functions=f[:-1])['status'], 'not supported')
        self.assertEqual(J(functions=[f[1], f[0]] + f[2:])['status'], 'not supported')
        g = funcs()
        g[3]['refs_unverified'] = 1
        self.assertEqual(J(functions=g)['status'], 'not supported')
        g = funcs()
        g[6]['verdict'] = 'MATCH_UNVERIFIED'
        self.assertEqual(J(functions=g)['status'], 'not supported')
        self.assertEqual(J(l1=dict(verdict='NOT_MATCH', reasons=['__DATA,__bss: unverified']))['status'], 'not supported')
        self.assertEqual(J(compiled=False)['status'], 'compile failed')
        self.assertEqual(J(run_ok=False)['status'], 'invalid')
        self.assertEqual(J(dep_ok=False)['status'], 'invalid')
        self.assertEqual(J(global_ok=False)['status'], 'invalid')

    def test_choose_and_collect(self):
        both = {'k01': dict(supported=True), 'k02': dict(supported=True)}
        self.assertEqual(K.choose(both, True, True), ['k01', 'k02'])
        self.assertEqual(K.choose(both, False, True), ['k02'])
        self.assertEqual(K.choose(both, True, False), [])
        self.assertEqual(K.choose({'k01': dict(supported=False), 'k02': dict(supported=True)}, True, True), ['k02'])
        ok = 'COLLECT FAILED\n   command 445 exit 1\n   EXPECT stage/P924k01__L2_138__kern_xxx.o missing, empty or not Mach-O\n'
        self.assertTrue(K.collect_fail_ok(ok, 445, K.OUT % 'k01'))
        self.assertFalse(K.collect_fail_ok(ok, 444, K.OUT % 'k01'))
        self.assertFalse(K.collect_fail_ok(ok + '   hash/size mismatch x\n', 445, K.OUT % 'k01'))
        self.assertFalse(K.collect_fail_ok(ok.replace('k01', 'k02'), 445, K.OUT % 'k01'))

    # ---- plan 925 (D234) ----
    def test_latest(self):
        runs = ['r1', 'r2', 'r3']
        pub = {'r1': (True, ['V1__a.o', 'V1__b.o', 'V1__c.o']), 'r2': (True, ['V2__b.o']), 'r3': (True, ['V3__c.o'])}
        L = K.latest_objects(runs, pub)
        self.assertEqual(L, {'a.o': ('r1', 'V1__a.o'), 'b.o': ('r2', 'V2__b.o'), 'c.o': ('r3', 'V3__c.o')})
        with self.assertRaises(AssertionError):
            K.latest_objects(runs, {'r1': pub['r1'], 'r2': pub['r2']})                       # a run missing
        with self.assertRaises(AssertionError):
            K.latest_objects(runs, dict(pub, r4=(True, ['V4__a.o'])))                       # a run outside the list
        with self.assertRaises(AssertionError):
            K.latest_objects(runs, dict(pub, r2=(True, ['V2__b.o', 'X__b.o'])))             # duplicate key in one run
        with self.assertRaises(AssertionError):
            K.latest_objects(runs, dict(pub, r3=(False, [])))                               # unusable run
        self.assertEqual(len(K.LATEST_RUNS), 42)
        self.assertEqual(K.LATEST_RUNS[0], 'm3p815-cc')
        self.assertEqual(K.LATEST_RUNS[-1], 'm3p923-cc')
        self.assertNotIn(K.ADOPT_RUN, K.LATEST_RUNS)

    def test_adopt_lines(self):
        os.chdir(ROOT)
        g = K.checked_groups()
        pr, pe = K.command_lines(g, K.g1x_line(), 'k01')
        r, e = K.adopt_lines(pr, pe)
        self.assertEqual((len(r), len(e)), (446, 224))
        self.assertEqual([l.replace('V925__', 'P924k01__') for l in r], pr)
        self.assertEqual(sum(1 for l in r if ' -c ' in l), 224)
        self.assertEqual(sum(1 for l in r if ' -M ' in l), 222)
        self.assertTrue(e[-1] == 'EXPECT V925__L2_138__kern_xxx.o')
        with self.assertRaises(AssertionError):
            K.adopt_lines([l.replace('P924k01__', 'P924k02__') for l in pr], pe)

    def test_gates_residue_provenance(self):
        g923 = {'x86': dict(ok=True), 'sparc921': dict(ok=True)}
        g = dict(g923, sparc923=dict(ok=True))
        self.assertTrue(K.gates_ok925(g, g923))
        self.assertFalse(K.gates_ok925(g923, g923))
        self.assertFalse(K.gates_ok925(dict(g, sparc923=dict(ok=False)), g923))
        self.assertFalse(K.gates_ok925(dict(g, extra=dict(ok=True)), g923))
        r = K.residue_925('OBJECT_MATCH')
        self.assertEqual(r['counts'], {'OBJECT_MATCH': 1, 'not compiled': 2, 'CODE+BSS_INFERRED': 2})
        self.assertEqual(list(r['units']), ['kern_xxx', 'mach_process', 'kalloc', 'ns_timer', 'vm_unix'])
        row = K.provenance_row925(K.OVL_SHA)
        self.assertEqual(len(row), 7)
        self.assertTrue(K.provenance_ok925([row], K.OVL_SHA))
        self.assertIn('file SHA-256 ' + K.OVL_SHA, row[5])                                  # what verify811 looks for
        self.assertFalse(K.provenance_ok925([row, row], K.OVL_SHA))
        for i in range(7):
            bad = list(row)
            bad[i] = bad[i] + ' x'
            self.assertFalse(K.provenance_ok925([bad], K.OVL_SHA), i)
        self.assertFalse(K.provenance_ok925([row[:6]], K.OVL_SHA))

    def test_accept925(self):
        S = {k: True for k in K.ACCEPT_KEYS}
        KK = dict(supported=True, k01=dict(sha_ok=True, file_equal=True, canon_equal=True, sig_equal=True))
        self.assertTrue(K.accept925(S, KK))
        self.assertFalse(K.accept925(S, dict(KK, k01=dict(sha_ok=True, file_equal=False, canon_equal=True, sig_equal=True))))   # STABS-only difference
        self.assertFalse(K.accept925(S, dict(KK, supported=False)))
        for k in K.ACCEPT_KEYS:
            self.assertFalse(K.accept925(dict(S, **{k: False}), KK), k)
        self.assertFalse(K.accept925({k: v for k, v in S.items() if k != 'readme_ok'}, KK))


if __name__ == '__main__':
    unittest.main(verbosity=2)
