#!/usr/bin/env python3
"""tests of m6_sparc_g3p.py (plan 1056)."""
import os, sys, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m6_sparc_g3p as T
import m6_sparc_g2p as G


class G3P(unittest.TestCase):
    def test_manifest(self):
        m = T.manifest('01')
        self.assertEqual((len(m['files']), len(m['added'])), (984, 16))
        q = {e[0]: e for e in m['files'] if e[0].endswith('kernserv/queue.h')}
        self.assertIn('nextdev_private', q['src/kernserv/queue.h'][1])
        self.assertNotIn('nextdev_private', q[T.QUEUE][1])

    def test_lines(self):
        r, e = T.lines('01')
        self.assertEqual((len(r), len(e)), (6, 3))
        self.assertTrue(all(' -arch sparc ' in x and ' -O3 ' in x and 'i386 ' not in x for x in r))
        self.assertEqual([i for i, x in enumerate(r) if 'public_sdk' in x], [2, 3])
        self.assertEqual(r[2].replace(' -I@R/src/public_sdk', ''), r[4])

    def test_judge_module(self):
        a, b = T.judge_module('01', 'pub'), T.judge_module('01', 'prv')
        self.assertEqual((a.out('01', 'X'), b.out('01', 'X')), ('P1056p01__X_pub.o', 'P1056p01__X_prv.o'))
        self.assertIsNot(a, G)
        self.assertEqual(list(G.UNITS)[0], 'generalFuncsPrivate')

    def flow(self, words, a):
        return T.flow(lambda p: words[p // 4], a)

    def test_flow(self):
        NOP, HI, LD, OR = 0x01000000, 0x11000004, 0xd2022338, 0x90122338            # nop; sethi 4,%o0; ld [%o0+0x338],%o1; or %o0,0x338,%o0
        CALL, BA, BNE, BEA = 0x40000000, 0x10800000, 0x12800000, 0x22800000
        self.assertEqual(self.flow([NOP, BA | 4, HI, NOP, NOP, LD, OR, NOP], 8), ([20, 24], None))
        self.assertEqual(self.flow([NOP, BNE | 4, HI, HI, NOP, OR], 8), ([20], None))                     # fall through: written again
        self.assertEqual(self.flow([NOP, BNE | 4, HI, OR, NOP, OR], 8), ([12, 20], None))                  # both paths read it
        self.assertEqual(self.flow([NOP, BEA | 4, HI, OR, NOP, OR], 8), ([20], None))                      # annulled: only the taken path
        self.assertEqual(self.flow([NOP, BA | 4, HI, NOP, NOP, BA | 2, OR, NOP], 8), ([24], None))         # the consumer in a delay slot
        self.assertEqual(self.flow([NOP, BA | 3, HI, NOP, CALL, NOP, OR], 8)[0], None)
        self.assertEqual(self.flow([NOP, BA | 3, HI, NOP, CALL, OR, NOP], 8), ([20], None))
        self.assertEqual(self.flow([NOP, NOP, HI, OR], 8)[0], None)
        self.assertEqual(self.flow([NOP, BA | 3, HI, NOP, 0x81c7e008, NOP], 8)[0], None)                   # ret: not decoded
        self.assertEqual(self.flow([NOP, BA | 3, HI, NOP, 0xd0222000, HI], 8), ([16], None))               # st %o0,[%o0]: read

    def test_rule_f(self):
        x = dict(a=8, lit=[2, 0x1338], scattered=False, field=0x3c03ed)
        lo = {20: dict(lit=(2, 0x1338), scattered=False), 24: dict(lit=(2, 0x133c), scattered=False), 28: dict(lit=(2, 0x1338), scattered=True)}
        eq = lambda u: 'equal' if u == (0x3c03ed << 10) + 0x238 else 'differs'
        f = lambda a: 0x238
        self.assertEqual(T.rule_f(x, [20], lo, f, eq), (True, 'consumers', 0xf00fb638))
        self.assertFalse(T.rule_f(dict(x, field=0x3c03ee), [20], lo, f, eq)[0])
        self.assertFalse(T.rule_f(x, [20, 24], lo, f, eq)[0])                                              # codex: the real consumer has another V
        self.assertFalse(T.rule_f(x, [28], lo, f, eq)[0])
        self.assertFalse(T.rule_f(x, [32], lo, f, eq)[0])
        self.assertFalse(T.rule_f(dict(x, scattered=True), [20], lo, f, eq)[0])
        self.assertFalse(T.rule_f(x, [], lo, f, eq)[0])

    def test_eligible(self):
        g = dict(names=['a'], verdict='MATCH_UNVERIFIED', byte_differences=0, refs_differ=0, refs_unverified=[T.LIT_REASON], data_sections={'d': 'ok'})
        l = ['__TEXT,__text: unverified', '__TEXT,__text: 0 refs differ, 1 unverified']
        x = dict(functions=[g], zero_fill=[], l1=dict(reasons=l), reasons=['l1: ' + t for t in l] + ['function: a MATCH_UNVERIFIED'])
        self.assertEqual(T.eligible(x), 1)
        for bad in (dict(zero_fill=['__DATA,__bss']), dict(reasons=x['reasons'] + ['kernserv/queue.h']), dict(l1=dict(reasons=l + ['methods: not placed'])),
                    dict(functions=[dict(g, data_sections={'d': 'placement-only'})]), dict(functions=[dict(g, refs_unverified=['unsupported'])]), dict(functions=[dict(g, refs_differ=1)])):
            self.assertIsNone(T.eligible(dict(x, **bad)))


if __name__ == '__main__':
    unittest.main()
