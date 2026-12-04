#!/usr/bin/env python3
"""test_m4_sparc_ksm.py -- plan 963: tests of m4_sparc_ksm.py (pure parts; expectations rebuilt here, negative cases)."""
import sys, os, unittest, copy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_ksm as X
import m3_sparc_wide as W

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


def fake_ob(unit, text=None, data=None, bss='default'):
    u = X.U[unit]
    secs = [dict(index=1, segname='__TEXT', sectname='__text', size=text if text is not None else sum(s for n, a, s in u['funcs']), flags=0),
            dict(index=2, segname='__DATA', sectname='__data', size=data if data is not None else u['data'][1][0], flags=0)]
    if u['bss'] and bss == 'default':
        secs.append(dict(index=3, segname='__DATA', sectname='__bss', size=u['bss'][1], flags=1))
    return dict(filetype=1, cputype=14, endian='big', sections=secs)


def fake_syms(unit):
    u = X.U[unit]
    a0 = u['funcs'][0][1]
    s = [(n, 'SECT', '__text', n not in u['local_text'], a - a0) for n, a, sz in u['funcs']]
    return s + list(u['data_defs']) + list(u['bss_defs']) + [('_panic', 'UNDF', None, True, 0), ('_softhead', 'COMMON', None, True, 4)]


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_units(self):
        self.assertEqual([sum(s for n, a, s in X.U[u]['funcs']) for u in X.U], [448, 1164])
        allf = X.U['kern_softint']['funcs'] + X.U['machdep']['funcs']
        self.assertTrue(all(allf[k][1] + allf[k][2] == allf[k + 1][1] for k in range(len(allf) - 1)))
        self.assertEqual((allf[0][1], allf[-1][1] + allf[-1][2]), (0xf0099a4c, 0xf009a098))
        self.assertEqual(X.U['kern_softint']['data'][0] + X.U['kern_softint']['orig_data_len'], X.U['machdep']['data'][0])
        self.assertEqual(X.U['machdep']['data'][0] + X.U['machdep']['orig_data_len'], 0xf01171d8)
        last = X.U['machdep']['content'][-1]
        self.assertEqual(last[0] + len(last[1]), 303)
        last = X.U['kern_softint']['content'][-1]
        self.assertEqual(last[0] + len(last[1]), 83)

    def test_lines(self):
        g = open(W.G1X_CMD).read()
        x = [l for l in g.split('\n') if l.startswith('RUN ') and ' -c src/src/machdep/i386/machdep.c ' in l and ' -M ' not in l][0].split()
        runs, exps = X.commands_from(g, '01')
        self.assertEqual(len(runs), 4)
        for j, (unit, key) in enumerate((('kern_softint', 'K1'), ('machdep', 'K2'))):
            c = runs[2 * j + 1].split()
            self.assertEqual(len(c), len(x))
            self.assertEqual([i for i in range(len(x)) if x[i] != c[i]], [3, 35, x.index('-c') + 1, len(x) - 1])
            self.assertEqual((c[3], c[35], c[c.index('-c') + 1], c[-1]),
                             ('sparc', '-O2', 'src/src/machdep/sparc/%s.c' % unit, 'stage/P963p01__%s__%s.o' % (key, unit)))
            self.assertEqual(runs[2 * j], ' '.join(c[:c.index('-c')] + ['-M', 'src/src/machdep/sparc/%s.c' % unit]))
        self.assertEqual(exps, ['EXPECT P963p01__K1__kern_softint.o', 'EXPECT P963p01__K2__machdep.o'])
        for bad in ('00', '09'):
            with self.assertRaises(AssertionError):
                X.commands_from(g, bad)
        with self.assertRaises(AssertionError):
            X.commands_from(g.replace(' -c src/src/machdep/i386/machdep.c ', ' -c src/src/machdep/i386/machdepX.c '), '01')

    def test_gates(self):
        names = {'_softhead', '_panic'}
        for unit in X.U:
            self.assertTrue(X.gate_ok(X.gates(fake_ob(unit), fake_syms(unit), unit, names)), unit)
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, text=8), fake_syms(unit), unit, names)))
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit, data=1), fake_syms(unit), unit, names)))
            s = fake_syms(unit)
            s[0] = (s[0][0], 'SECT', '__text', not s[0][3], 0)                  # binding flipped
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit), s, unit, names)))
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit), fake_syms(unit) + [('_x', 'COMMON', None, True, 4)], unit, names)))
            self.assertFalse(X.gate_ok(X.gates(fake_ob(unit), fake_syms(unit) + [('_panic', 'UNDF', None, True, 0)], unit, names)))
        self.assertFalse(X.gate_ok(X.gates(fake_ob('machdep', bss=None), fake_syms('machdep'), 'machdep', names)))   # no __bss
        s = [x for x in fake_syms('machdep') if x[0] != '_prettyPrint'] + [('_prettyPrint', 'SECT', '__text', True, 0xf0099fc8 - 0xf0099c0c)]
        self.assertFalse(X.gate_ok(X.gates(fake_ob('machdep'), s, 'machdep', names)))   # the static helper made external

    def test_data_check(self):
        for unit in X.U:
            n = X.U[unit]['orig_data_len']
            orig = bytearray(n)
            for k, s in X.U[unit]['content']:
                orig[k:k + len(s)] = s
            orig = bytes(orig)
            short = X.U[unit]['data'][1][0]
            r = X.data_check(unit, orig[:short], orig)
            self.assertTrue(r['ok'] and r['uncovered'] == n - short and r['uncovered_zero'], unit)
            self.assertTrue(X.data_check(unit, orig, orig)['ok'])
            self.assertFalse(X.data_check(unit, orig[:short - 2], orig)['ok'])
            bad = bytearray(orig[:short]); bad[short - 3] ^= 1
            self.assertFalse(X.data_check(unit, bytes(bad), orig)['ok'])
            self.assertFalse(X.data_check(unit, None, orig)['ok'])

    def _functions(self, unit, bss_state):
        u = X.U[unit]
        a0 = u['funcs'][0][1]
        out = []
        for n, a, s in u['funcs']:
            ds = {'__DATA,__data': 'ok'}
            v = 'MATCH'
            if n in X.BSS_USERS:
                ds['__DATA,__bss'] = bss_state
                v = 'MATCH' if bss_state == 'ok' else 'MATCH_UNVERIFIED'
            out.append(dict(names=[n], section='__TEXT,__text', range=[a - a0, a - a0 + s], image_range=[a, a + s], verdict=v, bytes=0,
                            refs_differ=0, refs_unverified=0, data_sections=ds))
        return out

    def test_judge(self):
        g = X.gates(fake_ob('kern_softint'), fake_syms('kern_softint'), 'kern_softint', {'_softhead', '_panic'})
        f = self._functions('kern_softint', 'ok')
        ok = dict(verdict='OBJECT_MATCH', reasons=[])
        pl = X.want_places('kern_softint')
        self.assertTrue(X.judge(True, True, True, g, ok, pl, f, 'kern_softint', True, True, 0)['supported'])
        self.assertFalse(X.judge(True, True, True, g, ok, pl, f, 'kern_softint', True, False, 0)['supported'])      # data content
        self.assertFalse(X.judge(True, True, True, g, ok, pl, f, 'kern_softint', False, True, 0)['supported'])     # global
        f2 = copy.deepcopy(f); f2[1]['bytes'] = 4
        self.assertFalse(X.judge(True, True, True, g, ok, pl, f2, 'kern_softint', True, True, 0)['text_data_supported'])
        g2 = X.gates(fake_ob('machdep'), fake_syms('machdep'), 'machdep', {'_softhead', '_panic'})
        f = self._functions('machdep', 'unverified')
        nm = dict(verdict='NOT_MATCH', reasons=list(X.BSS_ONLY))
        pl = X.want_places('machdep')
        r = X.judge(True, True, True, g2, nm, pl, f, 'machdep', True, True, 6)
        self.assertTrue(r['bss_only_unverified'] and r['text_data_supported'] and not r['supported'])
        self.assertFalse(X.judge(True, True, True, g2, nm, pl, f, 'machdep', True, True, 0)['text_data_supported'])   # no bss relocations
        self.assertFalse(X.judge(True, True, True, g2, dict(verdict='NOT_MATCH', reasons=X.BSS_ONLY + ['x']), pl, f, 'machdep', True, True, 6)['text_data_supported'])
        f3 = copy.deepcopy(f); f3[0]['refs_unverified'] = 1
        self.assertFalse(X.judge(True, True, True, g2, nm, pl, f3, 'machdep', True, True, 6)['text_data_supported'])
        f4 = copy.deepcopy(f); f4[0]['verdict'] = 'MATCH_UNVERIFIED'; f4[0]['data_sections']['__DATA,__data'] = 'unverified'
        self.assertFalse(X.judge(True, True, True, g2, nm, pl, f4, 'machdep', True, True, 6)['text_data_supported'])
        f5 = copy.deepcopy(f); f5[2]['data_sections']['__DATA,__bss'] = 'unverified'; f5[2]['verdict'] = 'MATCH_UNVERIFIED'
        self.assertFalse(X.judge(True, True, True, g2, nm, pl, f5, 'machdep', True, True, 6)['text_data_supported'])   # a fourth bss user
        pl2 = dict(pl); pl2['__DATA,__bss'] = hex(0xf013149c)
        self.assertFalse(X.judge(True, True, True, g2, nm, pl2, f, 'machdep', True, True, 6)['text_data_supported'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
