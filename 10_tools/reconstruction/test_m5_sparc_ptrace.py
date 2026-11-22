#!/usr/bin/env python3
"""test_m5_sparc_ptrace.py -- plan 929: synthetic tests of m5_sparc_ptrace.py (expectations rebuilt here, negative cases)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_ptrace as T
import m5_sparc_vmunix as V
import macho_obj
from m5_sparc_vmkern import strip_arms, obj_symbols

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


def main_text():
    os.chdir(ROOT)
    return open(T.MAIN, encoding='latin1').read()


def own(text, vid):
    """the candidate rebuilt by content (not by line number): the #else side holds the 07 lines, the arm is empty."""
    L = text.split('\n')
    i_loc = L.index('#if\tNeXT', L.index('\t\tthread = (thread_t) queue_first(&task->thread_list);'))
    i_pc = L.index('\t\tif ((int)uap->addr != 1)')
    i_ps = L.index('\t\tif (uap->req == PT_STEP) ')
    tag = 'plan 929 (SPARC)'
    end = ['#endif\t/* %s */' % tag]
    els = ['#else\t/* %s */' % tag]
    pc = '#if\tsparc\t/* %s: the SPARC original _ptrace never reads uap->addr (no PC write; 0xf0013acc-0xf0013d2c); authored from the bytes (D024) */' % tag
    loc = '#if\tsparc\t/* %s: the SPARC original _ptrace never reads uap->addr or uu_ar0 (no saved-register access; 0xf0013acc-0xf0013d2c); authored from the bytes (D024) */' % tag
    ps = '#if\tsparc\t/* %s: no PSL_T on SPARC (the SDK sparc psl.h has none); the original has no PT_STEP test here; authored from the bytes (D024) */' % tag
    first = i_pc if vid == 'q01' else i_loc
    return '\n'.join(L[:first] + [pc if vid == 'q01' else loc] + els + L[first:i_pc + 2] + end
                     + L[i_pc + 2:i_ps] + [ps] + els + L[i_ps:i_ps + 2] + end + L[i_ps + 2:])


def sym(n, k='UNDF', ss=None, e=True, v=0):
    return (n, k, ss, e, v)


GOOD = [sym('_ptrace', 'SECT', '__text', True, 0)] + [sym(n) for n in T.UNDF5] + [sym('_master_cpu', 'COMMON', None, True, 8)]


class Tst(unittest.TestCase):
    def test_edit(self):
        t = main_text()
        for vid in T.IDS:
            s = T.edit(t, vid)
            self.assertEqual(s, own(t, vid), vid)
            self.assertEqual(strip_arms(s, 'sparc', T.TAG)[0], t)
            self.assertEqual(s.count('\n'), 208)
            self.assertTrue(all(T.TAG in l for l in s.split('\n') if 'sparc' in l))          # every sparc line is a marker line
            self.assertEqual(sum(1 for l in s.split('\n') if l.startswith('#if\tsparc')), 2)
        q1, q2 = T.edit(t, 'q01').split('\n'), T.edit(t, 'q02').split('\n')
        self.assertEqual(q1[168], '#if\tsparc\t/* plan 929 (SPARC): the SPARC original _ptrace never reads uap->addr (no PC write; 0xf0013acc-0xf0013d2c); authored from the bytes (D024) */')
        self.assertTrue(q2[163].startswith('#if\tsparc\t/* plan 929 (SPARC): the SPARC original _ptrace never reads uap->addr or uu_ar0'))
        self.assertEqual(q2[165], '#if\tNeXT')                                          # nested NeXT arm kept in #else
        with self.assertRaises(AssertionError):
            T.edit(t, 'q03')
        with self.assertRaises(AssertionError):
            T.edit(t.replace('PSL_T', 'PSL_X'), 'q01')                                   # 07 SHA
        with self.assertRaises(AssertionError):
            T.edit(t + '\n', 'q01')
        with self.assertRaises(AssertionError):                                          # a marker line outside an arm
            strip_arms(T.edit(t, 'q01').replace('\tresume:', '\tresume:\t/* plan 929 (SPARC) */'), 'sparc', T.TAG)

    def test_commands(self):
        main_text()
        r1, e1 = T.commands('q01')
        r2, e2 = T.commands('q02')
        self.assertEqual((len(r1), len(e1)), (2, 1))
        self.assertEqual(r1[0], r2[0])                                                   # the -M line has no output
        self.assertEqual(r1[1].replace('P929q01__', 'P929q02__'), r2[1])
        self.assertEqual(e1, ['EXPECT P929q01__L2_140__mach_process.o'])
        d1 = [l for l in open(T.D1_CMD[0]).read().split('\n') if l.startswith('RUN ') and 'mach_process.c' in l]
        self.assertEqual(d1, [r1[1].replace('P929q01__', 'S811__')])
        self.assertEqual(r1[0], r1[1].replace(' -c ', ' -M ').replace(' -o stage/P929q01__L2_140__mach_process.o', ''))
        self.assertIn(' -g -O2 -fno-omit-frame-pointer ', r1[1])

    def test_symbols(self):
        main_text()
        X = obj_symbols(macho_obj.parse(open(T.X86_OBJ[0], 'rb').read()))
        M = obj_symbols(macho_obj.parse(open(T.M68K_OBJ[0], 'rb').read()))
        self.assertEqual(T.expected_symbols(X, M), (T.UNDF5, {'_master_cpu': 8}))
        g = lambda new: T.symbol_gate(X, M, new)['ok']
        self.assertTrue(g(GOOD))
        self.assertTrue(g(GOOD + [sym('.umul')]))                                        # millicode allowed
        self.assertFalse(g([x for x in GOOD if x[0] != '_pfind']))                       # one of the five missing
        self.assertFalse(g(GOOD + [sym('_memcpy')]))                                     # other undefined
        self.assertFalse(g(GOOD + [sym('____xxx_state', 'COMMON', None, True, 8)]))       # x86-only COMMON
        self.assertFalse(g(GOOD + [sym('_pv_head_table', 'COMMON', None, True, 8)]))      # m68k-only COMMON
        self.assertFalse(g([x if x[0] != '_master_cpu' else sym('_master_cpu', 'COMMON', None, True, 4) for x in GOOD]))
        self.assertFalse(g([x for x in GOOD if x[0] != '_master_cpu']))
        self.assertFalse(g(GOOD + [sym('_helper', 'SECT', '__text', False, 64)]))         # local text
        self.assertFalse(g(GOOD + [sym('_x', 'SECT', '__data', True, 0)]))                # data
        self.assertFalse(g(GOOD + [sym('_pfind')]))                                      # duplicate
        self.assertFalse(g([sym('_ptrace', 'SECT', '__text', True, 4)] + GOOD[1:]))      # text offset
        with self.assertRaises(AssertionError):
            T.expected_symbols(X, X)                                                     # reference sets pinned

    def test_sections_judge(self):
        k = T.section_kind
        self.assertEqual(k([['__TEXT', '__text', 608]]), 'plain')
        self.assertEqual(k([['__TEXT', '__text', 608], ['__DATA', '__data', 4]]), 'other')
        self.assertEqual(k([['__TEXT', '__text', 608], ['__DATA', '__data', 0]]), 'other')
        self.assertEqual(k([['__TEXT', '__text', 604]]), 'text size')
        self.assertEqual(k([['__TEXT', '__text', 612]]), 'text size')
        self.assertEqual(k([['__TEXT', '__text', 0]]), 'other')
        self.assertEqual(k([['__TEXT', '__cstring', 608]]), 'other')
        self.assertEqual(k([]), 'other')
        f = [dict(names=['_ptrace'], section='__TEXT,__text', range=[0, 608], verdict='MATCH', bytes=0, refs_differ=0, refs_unverified=0)]
        l1 = dict(verdict='OBJECT_MATCH', reasons=[])
        pl = {'__TEXT,__text': hex(0xf0013acc)}
        j = lambda **kw: T.judge(**dict(dict(run_ok=True, compiled=True, symbols_ok=True, kind='plain', l1=l1, placements=pl, functions=f, global_ok=True), **kw))
        self.assertEqual(j()['status'], 'supported')
        self.assertEqual(j(run_ok=False)['status'], 'invalid')
        self.assertEqual(j(global_ok=False)['status'], 'invalid')
        self.assertEqual(j(compiled=False)['status'], 'compile failed')
        self.assertEqual(j(symbols_ok=False)['status'], 'invalid')
        self.assertEqual(j(kind='other')['status'], 'invalid')
        self.assertEqual(j(kind='text size'), dict(status='not supported', gates_ok=True, supported=False))     # valid object, differs
        self.assertEqual(j(kind='text size', symbols_ok=False)['status'], 'invalid')
        self.assertEqual(j(placements={'__TEXT,__text': hex(0xf0013ad0)})['status'], 'not supported')
        self.assertEqual(j(placements=dict(pl, **{'__DATA,__data': '0x1'}))['status'], 'not supported')
        self.assertEqual(j(l1=dict(verdict='OBJECT_MATCH', reasons=['x']))['status'], 'not supported')
        self.assertEqual(j(l1=dict(verdict='NOT_MATCH', reasons=[]))['status'], 'not supported')
        for key, bad in (('names', ['_ptrace2']), ('range', [0, 604]), ('verdict', 'NOT_MATCH'), ('bytes', 4), ('refs_differ', 1), ('refs_unverified', 1)):
            self.assertEqual(j(functions=[dict(f[0], **{key: bad})])['status'], 'not supported', key)
        self.assertEqual(j(functions=f + f)['status'], 'not supported')

    def test_ledger_collect(self):
        r = {'q01': dict(supported=True, status='supported'), 'q02': dict(supported=False, status='not supported')}
        L = T.ledger(r)
        self.assertEqual(L['units']['mach_process'], 'probe supported (q01), not accepted')
        self.assertEqual(L['counts'], {'OBJECT_MATCH': 2, 'probe supported (q01), not accepted': 1, 'CODE+BSS_INFERRED': 2})
        self.assertEqual(T.ledger({'q01': dict(supported=False, status='compile failed'), 'q02': dict(supported=False, status='not supported')})['units']['mach_process'],
                         'probe compile failed/not supported')
        ok = 'COLLECT FAILED\ncommand 01 exit 1\nEXPECT P929q01__L2_140__mach_process.o missing, empty or not Mach-O\n'
        self.assertTrue(V.collect_fail_ok(ok, 1, T.OUT % 'q01'))
        self.assertFalse(V.collect_fail_ok(ok, 1, T.OUT % 'q02'))
        self.assertFalse(V.collect_fail_ok(ok.replace('command 01', 'command 00'), 1, T.OUT % 'q01'))


if __name__ == '__main__':
    unittest.main(verbosity=2)
