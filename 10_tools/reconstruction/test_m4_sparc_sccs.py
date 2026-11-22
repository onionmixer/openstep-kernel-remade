#!/usr/bin/env python3
"""test_m4_sparc_sccs.py -- plan 934: synthetic tests of m4_sparc_sccs.py (expectations rebuilt here, negative cases)."""
import sys, os, unittest, copy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_sccs as S
import m4_sparc_libc as L

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
OWN_LINE = 'static char sccsid[] = "@(#)strncat.c 1.5 88/02/08 SMI";\t/* plan 934 (SPARC): the SPARC original\'s __data string at 0xf010a7a0 (bytes, D024/D241) */'


def src():
    os.chdir(ROOT)
    return open('07_kernel/src/machdep/i386/libc/strncat.c', encoding='latin1').read()


def own(text):
    L_ = text.split('\n')
    i = [k for k, l in enumerate(L_) if l == 'char *' and L_[k + 1].startswith('strncat(')]
    assert len(i) == 1
    i = i[0]
    assert L_[i - 3:i] == [' */', '', '']
    return '\n'.join(L_[:i - 1] + [OWN_LINE] + L_[i - 1:])


def good_ob(dsize=31, extra=False, order=('t', 'd')):
    secs = {'t': dict(segname='__TEXT', sectname='__text', size=96), 'd': dict(segname='__DATA', sectname='__data', size=dsize)}
    s = [secs[k] for k in order]
    if extra:
        s.append(dict(segname='__TEXT', sectname='__cstring', size=0))
    return dict(filetype=1, sections=s)


GOOD_SYMS = [('_strncat', 'SECT', '__text', True, 0), ('_sccsid', 'SECT', '__data', False, 0)]


def good_l1():
    return dict(verdict='OBJECT_MATCH', reasons=[],
                placements={'__TEXT,__text': hex(0xf0005ee8), '__DATA,__data': hex(0xf010a7a0)},
                functions=[dict(names=['_strncat'], section='__TEXT,__text', range=[0, 96], image_range=[0xf0005ee8, 0xf0005f48], verdict='MATCH',
                                bytes=0, refs_differ=0, refs_unverified=0)],
                sections={'__TEXT,__text': dict(placement='given by symbol', byte_differences=0, references=0, refs_differ=0, refs_unverified=0),
                          '__DATA,__data': dict(placement='given by user', byte_differences=0, references=0, refs_differ=0, refs_unverified=0)})


NAME_PL = {'__TEXT,__text': hex(0xf0005ee8)}


class Tst(unittest.TestCase):
    def test_edit(self):
        t0 = src()
        t = S.edit(t0)
        self.assertEqual(t, own(t0))
        self.assertEqual(t.count('plan 934 (SPARC)'), 1)
        self.assertEqual(t.count('\n'), t0.count('\n') + 1)
        self.assertEqual(t[:t.index('*/') + 2], t0[:t0.index('*/') + 2])          # the notice block kept
        with self.assertRaises(AssertionError):
            S.edit(t0 + '\n')                                                    # 07 SHA
        with self.assertRaises(AssertionError):
            S.edit(t)

    def test_commands(self):
        os.chdir(ROOT)
        kr, ke = L.commands('k')
        k = [j for j, x in enumerate(L.UNITS) if x[0] == 'strncat'][0]
        runs, exps = S.commands()
        self.assertEqual((len(runs), exps), (2, ['EXPECT P934s01__L2_016__strncat.o']))
        self.assertEqual(runs[0], kr[2 * k])
        self.assertEqual(runs[1].replace('P934s01__', 'P932k__'), kr[2 * k + 1])

    def test_gates(self):
        for ds in (31, 32):
            g = S.gates(good_ob(ds), GOOD_SYMS)
            self.assertTrue(g['mh_object'] and g['sections_ok'] and g['symbols_ok'] and g['data_size'] == ds)
        self.assertTrue(S.gates(good_ob(order=('d', 't')), GOOD_SYMS)['sections_ok'])     # order not gated
        for ob in (good_ob(30), good_ob(33), good_ob(extra=True), dict(filetype=1, sections=good_ob()['sections'][:1])):
            self.assertFalse(S.gates(ob, GOOD_SYMS)['sections_ok'])
        bad = [GOOD_SYMS[0], ('_sccsid', 'SECT', '__data', True, 0)]
        self.assertFalse(S.gates(good_ob(), bad)['symbols_ok'])
        self.assertFalse(S.gates(good_ob(), GOOD_SYMS[:1])['symbols_ok'])
        self.assertFalse(S.gates(dict(good_ob(), filetype=2), GOOD_SYMS)['mh_object'])

    def test_judge(self):
        g = S.gates(good_ob(), GOOD_SYMS)
        self.assertEqual(S.judge('ok', True, g, good_l1(), True, NAME_PL)['status'], 'supported (text and __data)')
        self.assertEqual(S.judge('ok', True, S.gates(good_ob(32), GOOD_SYMS), good_l1(), True, NAME_PL)['status'], 'supported (text and __data)')
        self.assertEqual(S.judge('ok', False, g, good_l1(), True, NAME_PL)['status'], 'invalid')
        self.assertEqual(S.judge('bad', True, g, good_l1(), True, NAME_PL)['status'], 'invalid')
        self.assertEqual(S.judge('compile failed', True, None, None, None, None)['status'], 'compile failed')
        self.assertEqual(S.judge('ok', True, S.gates(good_ob(33), GOOD_SYMS), good_l1(), True, NAME_PL)['status'], 'invalid')
        self.assertEqual(S.judge('ok', True, g, good_l1(), False, NAME_PL)['status'], 'not supported')
        self.assertEqual(S.judge('ok', True, g, good_l1(), True, dict(NAME_PL, **{'__DATA,__data': '0xf010a7a0'}))['status'], 'not supported')
        for path, val in ((('verdict',), 'NOT_MATCH'), (('sections', '__DATA,__data', 'byte_differences'), 1),
                          (('sections', '__DATA,__data', 'placement'), 'inferred'), (('placements', '__DATA,__data'), '0xf010a7a8'),
                          (('functions', 0, 'verdict'), 'MATCH_UNVERIFIED'), (('functions', 0, 'refs_unverified'), 1), (('reasons',), ['x'])):
            l1 = copy.deepcopy(good_l1())
            o = l1
            for p in path[:-1]:
                o = o[p]
            o[path[-1]] = val
            self.assertEqual(S.judge('ok', True, g, l1, True, NAME_PL)['status'], 'not supported', path)
        with self.assertRaises(AssertionError):
            S.judge('published', True, g, good_l1(), True, NAME_PL)

    def test_src_entries(self):
        t = 'aa 3 src/x/y.c\nbb 4 run.cmd\ncc 5 src/z.h\n'
        self.assertEqual(S.src_entries(t), {'x/y.c': ('aa', 3), 'z.h': ('cc', 5)})
        with self.assertRaises(AssertionError):
            S.src_entries('aa 3 src/x\naa 3 src/x\n')


if __name__ == '__main__':
    unittest.main(verbosity=2)
