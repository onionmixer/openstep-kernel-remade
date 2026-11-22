#!/usr/bin/env python3
"""tests of m5_sparc_kalloc.py (plan 920): edit texts against texts built here, arm stripping, the restore and active line maps,
the expected stderr, the section-number to name mapping of L1 data dependencies (plan 920.6), the SPARC command (221 m3p815 lines and the plan 811 line reproduced), the symbol gate (negative cases: wrong
COMMON size incl. a size not rounded up to 8, missing data symbol, extra non-COMMON, a dot name outside the five helpers), the judgment branches (wrong placement, an overbroad __bss exception) and the
choice."""
import os, sys, copy, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(os.path.join(HERE, '..', '..'))
import m5_sparc_kalloc as V

MAIN = open(V.MAIN, encoding='latin1').read()
T = 'plan 920 (SPARC)'


def build(vid):
    """the edited text built here line by line (independent of V.edit)."""
    out = []
    for i, l in enumerate(MAIN.split('\n'), 1):
        if i == 61 and vid == 'a01':
            out += ['#if\tsparc\t/* ' + T + ': the SPARC original has caddr_t from <sys/types.h> (NeXTMach mk-108.1 kern/kalloc.c:31) */',
                    '#import <sys/types.h>', '#endif\t/* ' + T + ' */']
        if i in (317, 331) and vid != 'a01':
            c = {'a02': '(vm_offset_t)', 'a03': '(char *)'}[vid]
            out += ['#if\tsparc\t/* ' + T + ': caddr_t is not declared on SPARC; cast form */', l.replace('(caddr_t)', c),
                    '#else\t/* ' + T + ' */', l, '#endif\t/* ' + T + ' */']
            continue
        out.append(l)
    return '\n'.join(out)


def fn(name, size, start, verdict='MATCH', bss=None):
    ds = {'__DATA,__data': 'ok'}
    if bss is not None:
        ds['__DATA,__bss'] = bss
    return dict(names=[name], section='__TEXT,__text', range=[start, start + size], verdict=verdict, bytes=0, refs_differ=0, refs_unverified=0, data_sections=ds)


def good_functions(unv=False):
    fs, a = [], 0
    for n, s in V.ORIG_FUNCS:
        if n == '_kalloc_init' and unv:
            fs.append(fn(n, s, a, 'MATCH_UNVERIFIED', 'unverified'))
        else:
            fs.append(fn(n, s, a))
        a += s
    return fs


def J(**k):
    a = dict(run_ok=True, compiled=True, stderr_ok=True, symbols_ok=True, sections_text=V.TEXT_LEN, l1=dict(verdict='OBJECT_MATCH', reasons=[]),
             placements={'__TEXT,__text': hex(V.TEXT0)}, text_places=V.TEXT_PLACES, functions=good_functions(), global_ok=True)
    a.update(k)
    return V.judge(**a)


X86 = [('_kalloc', 'SECT', '__text', True, 0), ('_k_zone_name', 'SECT', '__bss', False, 0), ('_k_zone_elemsize', 'SECT', '__data', True, 0),
       ('_k_zone', 'COMMON', None, True, 64), ('_kfree', 'SECT', '__text', True, 300), ('_panic', 'UNDF', None, True, 0)]


class T920(unittest.TestCase):
    def test_edit_texts(self):
        for v in V.VIDS:
            t, r, a = V.edit(MAIN, v)
            self.assertEqual(t, build(v), v)
            self.assertEqual(t.count('plan 920 (SPARC)'), 2 if v == 'a01' else 6)

    def test_maps(self):
        t, r, a = V.edit(MAIN, 'a01')
        self.assertEqual([r[k] for k in V.WARN], [320, 334])
        self.assertEqual(r, a)
        for v in ('a02', 'a03'):
            t, r, a = V.edit(MAIN, v)
            N = t.split('\n')
            self.assertEqual([r[k] for k in V.WARN], [320, 338])
            self.assertEqual([a[k] for k in V.WARN], [318, 336])
            self.assertTrue(all(N[r[k] - 1] == MAIN.split('\n')[k - 1] for k in r))
            self.assertTrue(all('(caddr_t)' not in N[a[k] - 1] for k in V.WARN))

    def test_anchor_and_pin(self):
        with self.assertRaises(AssertionError):
            V.edit(MAIN.replace('kfree ((caddr_t)', 'kfree((caddr_t)', 1), 'a02')
        with self.assertRaises(AssertionError):
            V.edit(MAIN, 'a04')

    def test_expected_stderr(self):
        x = open(V.X86_ERR, 'rb').read()
        self.assertEqual(V.expected_stderr(x, V.edit(MAIN, 'a02')[2], 'a02'), b'')
        s = V.expected_stderr(x, V.edit(MAIN, 'a03')[2], 'a03').decode()
        self.assertIn('kalloc.c:318: warning', s)
        self.assertIn('kalloc.c:336: warning', s)
        self.assertNotIn(':317:', s)
        s = V.expected_stderr(x, V.edit(MAIN, 'a01')[2], 'a01').decode()
        self.assertEqual(s, x.decode().replace(':317:', ':320:').replace(':331:', ':334:'))
        with self.assertRaises(AssertionError):
            V.expected_stderr(x + b'src/src/kern/kalloc.c:1: error: x\n', V.edit(MAIN, 'a01')[2], 'a01')

    def test_command(self):
        c = V.sparc_command('stage/P920a01__L2_324__kalloc.o')
        self.assertTrue(c.startswith('RUN /bin/cc -arch sparc ') and c.endswith(' -c src/src/kern/kalloc.c -o stage/P920a01__L2_324__kalloc.o'))
        self.assertIn(' -g -O2 -fno-omit-frame-pointer ', c)
        self.assertEqual(c.count(' -o '), 1)

    def test_symbol_gate(self):
        ten = [(n, 'SECT', '__text', True, 0) for n, _ in V.ORIG_FUNCS]
        x86 = ten + X86[1:4] + X86[5:]
        sp = [(n, k, ss, e, (v + 7) // 8 * 8 if k == 'COMMON' else v) for n, k, ss, e, v in x86]
        self.assertTrue(V.symbol_gate(x86, sp)['ok'])
        x4 = x86 + [('_k_zone_maxsize', 'COMMON', None, True, 4)]
        s8 = sp + [('_k_zone_maxsize', 'COMMON', None, True, 8)]
        self.assertTrue(V.symbol_gate(x4, s8)['ok'])
        self.assertFalse(V.symbol_gate(x4, sp + [('_k_zone_maxsize', 'COMMON', None, True, 4)])['ok'])
        self.assertFalse(V.symbol_gate(x4, sp + [('_k_zone_maxsize', 'COMMON', None, True, 12)])['ok'])
        self.assertTrue(V.symbol_gate(x86, sp + [('.umul', 'UNDF', None, True, 0)])['ok'])
        self.assertFalse(V.symbol_gate(x86, sp + [('.mul', 'UNDF', None, True, 0)])['ok'])
        self.assertFalse(V.symbol_gate(x86, sp + [('_bcopy2', 'UNDF', None, True, 0)])['ok'])
        extra = x86 + [('_pv_head_table', 'COMMON', None, True, 4)]
        g = V.symbol_gate(x86, extra)
        self.assertTrue(g['ok'])
        self.assertEqual(g['extra'], [('_pv_head_table', 'COMMON', None, True, 4)])
        bad = [y if y[0] != '_k_zone' else ('_k_zone', 'COMMON', None, True, 32) for y in x86]
        self.assertFalse(V.symbol_gate(x86, bad)['ok'])
        self.assertFalse(V.symbol_gate(x86, [y for y in x86 if y[0] != '_k_zone_elemsize'])['ok'])
        self.assertFalse(V.symbol_gate(x86, x86 + [('_x', 'SECT', '__data', True, 0)])['ok'])
        self.assertFalse(V.symbol_gate(x86, x86 + [('_kalloc', 'SECT', '__text', True, 0)])['ok'])
        self.assertFalse(V.symbol_gate(x86, x86 + [('_y', 'SECT', '__text', False, 8)])['ok'])
        self.assertFalse(V.symbol_gate(x86, [y for y in x86 if y[0] != '_kget'])['ok'])

    def test_section_names(self):
        sname = {1: '__TEXT,__text', 2: '__DATA,__data', 3: '__DATA,__bss'}
        self.assertEqual(V.section_names({2: 'ok', 3: 'unverified'}, sname), {'__DATA,__data': 'ok', '__DATA,__bss': 'unverified'})
        self.assertEqual(V.section_names({}, sname), {})
        with self.assertRaises(AssertionError):
            V.section_names({4: 'ok'}, sname)
        f = good_functions(True)
        f[0]['data_sections'] = {'2': 'ok', '3': 'unverified'}            # numeric keys as L1 gives them: not accepted by the judge
        self.assertEqual(J(l1=dict(verdict='NOT_MATCH', reasons=V.BSS_ONLY), functions=f)['status'], 'not supported')

    def test_judge(self):
        self.assertEqual(J()['status'], 'supported')
        r = J(l1=dict(verdict='NOT_MATCH', reasons=V.BSS_ONLY), functions=good_functions(True))
        self.assertEqual(r['status'], 'text and data supported, bss unverified')
        self.assertTrue(r['text_data_supported'] and r['bss_only_unverified'] and not r['supported'])
        self.assertEqual(J(placements={'__TEXT,__text': hex(V.TEXT0 + 4)})['status'], 'not supported')
        self.assertEqual(J(placements={'__TEXT,__text': None})['status'], 'not supported')
        self.assertEqual(J(l1=dict(verdict='NOT_MATCH', reasons=V.BSS_ONLY + ['__DATA,__data: unverified']), functions=good_functions(True))['status'], 'not supported')
        f = good_functions(True)
        f[1] = fn('_kalloc_noblock', 164, 156, 'MATCH_UNVERIFIED', None)
        self.assertEqual(J(l1=dict(verdict='NOT_MATCH', reasons=V.BSS_ONLY), functions=f)['status'], 'not supported')
        f = good_functions()
        f[2]['bytes'] = 4
        self.assertEqual(J(functions=f)['status'], 'not supported')
        f = good_functions(True)
        f[0]['refs_unverified'] = 1
        self.assertEqual(J(l1=dict(verdict='NOT_MATCH', reasons=V.BSS_ONLY), functions=f)['status'], 'not supported')
        f = good_functions()
        f[5], f[6] = f[6], f[5]
        self.assertEqual(J(functions=f)['status'], 'not supported')
        self.assertEqual(J(sections_text=1028)['status'], 'not supported')
        self.assertEqual(J(text_places=V.TEXT_PLACES[1:])['status'], 'not supported')
        self.assertEqual(J(compiled=False)['status'], 'compile failed')
        self.assertEqual(J(stderr_ok=False)['status'], 'invalid')
        self.assertEqual(J(symbols_ok=False)['status'], 'invalid')
        self.assertEqual(J(run_ok=False)['status'], 'invalid')
        self.assertEqual(J(global_ok=False)['status'], 'invalid')

    def test_choose(self):
        y, n = dict(text_data_supported=True), dict(text_data_supported=False)
        self.assertEqual(V.choose(dict(a01=y, a02=y, a03=y), True), ['a01', 'a03', 'a02'])
        self.assertEqual(V.choose(dict(a01=n, a02=y, a03=y), True), ['a03', 'a02'])
        self.assertEqual(V.choose(dict(a01=y, a02=y, a03=y), False), [])
        self.assertEqual(V.choose(dict(a01=n, a02=n, a03=n), True), [])

    def test_bss_candidates921(self):                  # plan 921
        o27 = [(0x1000 + 16 * i, 0x1008 + 16 * i, 'k%02d' % i) for i in range(27)]
        rec = [[hex(lo), hex(hi), k] for lo, hi, k in o27]
        tty = dict(classification='CODE+BSS_INFERRED', bss=dict(candidate=['0x2000', '0x2004']))
        cbi = {k for _, _, k in o27} | {'tty'}
        o = V.bss_candidates921(o27, tty, 'tty', cbi, rec)
        self.assertEqual(len(o), 28)
        self.assertEqual(o[-1], (0x2000, 0x2004, 'tty'))
        with self.assertRaises(AssertionError):
            V.bss_candidates921(o27, tty, 'tty', cbi, rec[1:] + [[hex(1), hex(2), 'x']])      # recomputed != record
        with self.assertRaises(AssertionError):
            V.bss_candidates921(o27[1:], tty, 'tty', cbi, rec[1:])                              # 26
        with self.assertRaises(AssertionError):
            V.bss_candidates921(o27, tty, 'tty', cbi - {'k00'}, rec)                            # keys != CBI set
        with self.assertRaises(AssertionError):
            V.bss_candidates921(o27, dict(tty, classification=None), 'tty', cbi, rec)
        with self.assertRaises(AssertionError):
            V.bss_candidates921(o27, tty, 'k00', cbi, rec)                                      # duplicate key
        k = o27[:26] + [(0x1500, 0x1508, 'L2_324__kalloc.o')]
        with self.assertRaises(AssertionError):
            V.bss_candidates921(k, tty, 'tty', {x[2] for x in k} | {'tty'}, [[hex(a_), hex(b_), c_] for a_, b_, c_ in k])   # kalloc among the earlier

    def test_residue_921(self):
        r = V.residue_921('CODE+BSS_INFERRED', 'NOT_MATCH')
        self.assertEqual(list(r['units']), ['kern_xxx', 'mach_process', 'kalloc', 'ns_timer', 'vm_unix'])
        self.assertEqual(r['units']['kalloc'], 'CODE+BSS_INFERRED')
        self.assertEqual(r['counts'], {'not compiled': 4, 'CODE+BSS_INFERRED': 1})
        self.assertEqual(r['total'], 5)
        self.assertEqual(V.residue_921(None, 'NOT_MATCH')['counts'], {'not compiled': 4, 'compiled, not classified': 1})
        with self.assertRaises(AssertionError):
            V.residue_921('CODE+BSS_INFERRED', 'OBJECT_MATCH')

    def test_provenance_ok921(self):
        m = [V.MAIN, 'darwin01', 'REV', 'darwin01/kernel/kern/kalloc.c', 'NOTICE', 'CH', 'EV']
        ms, os_ = 'a' * 64, 'b' * 64
        nm = 'https://github.com/johnsonjh/NeXTMach.git f6bdb9c3268f0eadc545d41bcc0564453b17001e'
        good = ['07_kernel/v183.34/sparc/src/kern/kalloc.c', 'darwin01',
                'REV, through 07_kernel/src/kern/kalloc.c (SHA-256 ' + ms + '); inherited malloc family from NeXTMach ' + nm
                + ' mk-108.1/kern/kalloc.c:332-376 (D013); the SPARC arm line #import <sys/types.h> from mk-108.1/kern/kalloc.c:31 (D013); D016, D089, D232',
                'darwin01/kernel/kern/kalloc.c; mk-108.1/kern/kalloc.c:31 (#import <sys/types.h>)',
                'NOTICE; the SPARC arm (plan 921) adds only that NeXTMach line',
                '2026-11-17 plan 921 (D232): text; diff 06_reconstruction/evidence/sparc-kalloc.diff; file SHA-256 ' + os_,
                '09_validation/reconstruction/m5-sparc-kalloc-920-20261117.json; 09_validation/reconstruction/m5-sparc-kalloc-adopt-20261117.json']
        self.assertTrue(V.provenance_ok921([good], m, ms, os_))
        self.assertFalse(V.provenance_ok921([good, good], m, ms, os_))
        self.assertFalse(V.provenance_ok921([good[:6]], m, ms, os_))
        for i in range(7):
            bad = list(good); bad[i] = bad[i] + 'x'
            self.assertFalse(V.provenance_ok921([bad], m, ms, os_), i)
        bad = list(good); bad[1] = 'darwin01+nextmach'
        self.assertFalse(V.provenance_ok921([bad], m, ms, os_))
        bad = list(good); bad[5] = bad[5].replace('plan 921 (D232)', 'plan 920 (D232)')
        self.assertFalse(V.provenance_ok921([bad], m, ms, os_))
        self.assertFalse(V.provenance_ok921([good], m, ms, 'c' * 64))
        self.assertFalse(V.provenance_ok921([good], m, 'c' * 64, os_))


if __name__ == '__main__':
    unittest.main()
