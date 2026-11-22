#!/usr/bin/env python3
"""tests of m5_sparc_nstimer.py (plan 922): edit texts against texts built here, arm stripping, the line maps, the expected stderr,
the SPARC command (221 m3p815 lines and the plan 811 line reproduced), the call-target names, the symbol gate (negative cases: an
added name too many or missing, not external or nonzero, an added COMMON, a wrong COMMON size, a local static in the wrong section or
with a nonzero value, a suffix collision), the section-number to name mapping, the judgment branches (wrong section size, wrong
placement, the __bss exception given to _microtime) and the choice; plan 923: the 29 earlier __bss candidates, the five-unit
residue ledger and the overlay PROVENANCE row."""
import os, sys, struct, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(os.path.join(HERE, '..', '..'))
import m5_sparc_nstimer as V

MAIN = open(V.MAIN, encoding='latin1').read()
T, D = 'plan 922 (SPARC)', 'plan 922 (Darwin)'


def build(vid):
    """the edited text built here line by line (independent of V.edit)."""
    L = MAIN.split('\n')
    body = {'a01': ['\tunsigned long long\tcopy = *ll;\t/* ' + D + ': Darwin 0.1 machdep/ppc/longlong.h:46 */', '',
                    '\t*ll = copy / divisor;\t/* ' + D + ': longlong.h:48 */',
                    '\t*remain = (unsigned int) (copy % divisor);\t/* ' + D + ': longlong.h:49 */'],
            'a02': ['\t*remain = *ll % divisor;', '\t*ll /= divisor;'],
            'a03': ['\tns_time_t\tquo = *ll / divisor;', '', '\t*remain = *ll % divisor;', '\t*ll = quo;']}[vid]
    ret = '\treturn (unsigned int) (ll / divisor);' + ('\t/* ' + D + ': Darwin 0.1 machdep/ppc/longlong.h:57 */' if vid == 'a01' else '')
    out = []
    for i, l in enumerate(L, 1):
        if i == 31:
            out += ['#if\tsparc\t/* ' + T + ': the SPARC original divides with __udivdi3 and __umoddi3 */',
                    'static inline void', 'ns_div(ll, divisor, remain)', '\tns_time_t\t*ll;', '\tunsigned int\tdivisor;', '\tunsigned int\t*remain;', '{']
            out += body + ['}', '#else\t/* ' + T + ' */']
        if i == 136:
            out += ['#if\tsparc\t/* ' + T + ': the SPARC original divides with __udivdi3 */',
                    'static inline unsigned int', 'ns_div_val(ll, divisor)', '\tns_time_t\tll;', '\tunsigned int\tdivisor;', '{', ret, '}',
                    '#else\t/* ' + T + ' */']
        if i == 93:
            out += ['#if\tsparc\t/* ' + T + ': CALLOUT_PRI_SOFTINT1 (the SPARC original passes 1) */',
                    '\tns_timeout((func)wakeup, &delay, delay, CALLOUT_PRI_SOFTINT1);\t/* ' + D + ': Darwin 0.1 kern/ns_timer.c:110 */',
                    '#else\t/* ' + T + ' */', l, '#endif\t/* ' + T + ' */']
            continue
        out.append(l)
        if i in (51, 154):
            out.append('#endif\t/* ' + T + ' */')
    return '\n'.join(out)


def fn(name, size, start, verdict='MATCH', bss=None):
    ds = {'__DATA,__data': 'ok'}
    if bss is not None:
        ds['__DATA,__bss'] = bss
    return dict(names=[name], section='__TEXT,__text', range=[start, start + size], verdict=verdict, bytes=0, refs_differ=0, refs_unverified=0, data_sections=ds)


def good_functions(unv=False, who='_sched_usec_elapsed'):
    fs, a = [], 0
    for n, s in V.ORIG_FUNCS:
        fs.append(fn(n, s, a, 'MATCH_UNVERIFIED', 'unverified') if (unv and n == who) else fn(n, s, a))
        a += s
    return fs


def J(**k):
    a = dict(run_ok=True, compiled=True, stderr_ok=True, symbols_ok=True, sections=list(V.SECTIONS), l1=dict(verdict='OBJECT_MATCH', reasons=[]),
             placements=dict(V.PLACES), text_places=V.TEXT_PLACES, functions=good_functions(), global_ok=True)
    a.update(k)
    return V.judge(**a)


TEXT = [(n, 'SECT', '__text', True, sum(s for _, s in V.ORIG_FUNCS[:i])) for i, (n, _) in enumerate(V.ORIG_FUNCS)]
X86 = TEXT + [('_last.118', 'SECT', '__bss', False, 0), ('_last_time.125', 'SECT', '__data', False, 0), ('_ns_per_tick', 'COMMON', None, True, 8),
              ('_master_cpu', 'COMMON', None, True, 4), ('_clock_value', 'UNDF', None, True, 0), ('_splx', 'UNDF', None, True, 0)]
ADD = [(n, 'UNDF', None, True, 0) for n in V.ADDED]
CALLED = set(V.ADDED) | {'_clock_value', '_splx'}


def sparc(x86):
    return [(n.replace('.118', '.46').replace('.125', '.53'), k, ss, e, (v + 7) // 8 * 8 if k == 'COMMON' else v) for n, k, ss, e, v in x86] + ADD


class T922(unittest.TestCase):
    def test_edit_texts(self):
        for v in V.VIDS:
            t, r, a = V.edit(MAIN, v)
            self.assertEqual(t, build(v), v)
            self.assertEqual(t.count(T), 9)
            self.assertEqual(t.count(D), 5 if v == 'a01' else 1)
            self.assertEqual(V.strip_arms(t, 'sparc', T)[0], MAIN)

    def test_maps(self):
        for v in V.VIDS:
            t, r, a = V.edit(MAIN, v)
            N, M = t.split('\n'), MAIN.split('\n')
            self.assertEqual(len(r), MAIN_LINES_PLUS1)
            self.assertTrue(all(N[r[k] - 1] == M[k - 1] for k in r))
            self.assertTrue(all(k not in a for k in list(range(31, 52)) + list(range(136, 155)) + [93]))
            self.assertEqual(a[1], 1)
            self.assertEqual(a[30], 30)
            self.assertEqual(a[52], r[52])

    def test_anchor_and_pin(self):
        with self.assertRaises(AssertionError):
            V.edit(MAIN.replace('delay, 0);', 'delay, 1);', 1), 'a01')
        with self.assertRaises(AssertionError):
            V.edit(MAIN, 'a04')

    def test_expected_stderr(self):
        self.assertEqual(V.expected_stderr(open(V.X86_ERR, 'rb').read()), b'')
        with self.assertRaises(AssertionError):
            V.expected_stderr(b'src/src/kern/ns_timer.c:1: warning: x\n')

    def test_command(self):
        c = V.sparc_command('stage/P922a01__L2_338__ns_timer.o')
        self.assertTrue(c.startswith('RUN /bin/cc -arch sparc ') and c.endswith(' -c src/src/kern/ns_timer.c -o stage/P922a01__L2_338__ns_timer.o'))
        self.assertIn(' -g -O2 -fno-omit-frame-pointer ', c)
        self.assertEqual(c.count(' -o '), 1)

    def test_call_names(self):
        base = 0x1000
        w = struct.pack('>I', 0x40000000 | 2) + struct.pack('>I', 0x01000000) + struct.pack('>I', 0x40000000 | (0x40000000 - 2))
        names = {0x1008: {'_a'}, 0x1000: {'_b', '_c'}}
        self.assertEqual(V.call_names(w, base, names), {'_a', '_b', '_c'})
        self.assertEqual(V.call_names(struct.pack('>I', 0x01000000), base, names), set())

    def test_symbol_gate(self):
        g = V.symbol_gate(X86, sparc(X86), CALLED)
        self.assertTrue(g['ok'], g)
        self.assertEqual(g['locals_new'], {'_last': '_last.46', '_last_time': '_last_time.53'})
        sp = sparc(X86)
        bad = [
            sp + [('.udiv', 'UNDF', None, True, 0)],                                         # one added too many
            [y for y in sp if y[0] != '__muldi3'],                                           # one added missing
            [y if y[0] != '__udivdi3' else ('__udivdi3', 'UNDF', None, False, 0) for y in sp],   # not external
            [y if y[0] != '.div' else ('.div', 'UNDF', None, True, 4) for y in sp],           # nonzero
            sp + [('_pv_head_table', 'COMMON', None, True, 8)],                              # added COMMON
            [y if y[0] != '_master_cpu' else ('_master_cpu', 'COMMON', None, True, 4) for y in sp],   # COMMON not rounded up
            [y if y[0] != '_last.46' else ('_last.46', 'SECT', '__data', False, 0) for y in sp],      # local in the wrong section
            [y if y[0] != '_last_time.53' else ('_last_time.53', 'SECT', '__data', False, 4) for y in sp],   # local value
            sp + [('_last.47', 'SECT', '__bss', False, 4)],                                  # suffix collision
            sp + [('_last', 'SECT', '__bss', False, 0)],                                     # collision with a plain name
            [y for y in sp if y[0] != '_ns_sleep'],                                          # a text name missing
            sp + [('_x', 'SECT', '__text', False, 8)],                                       # a local text symbol
            [y for y in sp if y[0] != '_splx'],                                              # an x86 undefined missing
            [y for y in sp if y[0] != '_last_time.53'],                                      # a local missing
        ]
        for i, b in enumerate(bad):
            self.assertFalse(V.symbol_gate(X86, b, CALLED)['ok'], i)
        self.assertFalse(V.symbol_gate(X86, sp, CALLED - {'__muldi3'})['ok'])           # an added name not called by the original
        dup = sp + [sp[0]]
        self.assertFalse(V.symbol_gate(X86, dup, CALLED)['ok'])

    def test_section_names(self):
        sname = {1: '__TEXT,__text', 2: '__DATA,__bss', 3: '__DATA,__data'}
        self.assertEqual(V.section_names({3: 'ok', 2: 'unverified'}, sname), {'__DATA,__data': 'ok', '__DATA,__bss': 'unverified'})
        with self.assertRaises(AssertionError):
            V.section_names({4: 'ok'}, sname)
        f = good_functions(True)
        f[9]['data_sections'] = {'3': 'ok', '2': 'unverified'}            # numeric keys as L1 gives them: not accepted by the judge
        self.assertEqual(J(l1=dict(verdict='NOT_MATCH', reasons=V.BSS_ONLY), functions=f)['status'], 'not supported')

    def test_judge(self):
        self.assertEqual(J()['status'], 'supported')
        r = J(l1=dict(verdict='NOT_MATCH', reasons=V.BSS_ONLY), functions=good_functions(True))
        self.assertEqual(r['status'], 'text and data supported, bss unverified')
        self.assertTrue(r['text_data_supported'] and r['bss_only_unverified'] and not r['supported'])
        nm = dict(verdict='NOT_MATCH', reasons=V.BSS_ONLY)
        self.assertEqual(J(l1=nm, functions=good_functions(True, '_microtime'))['status'], 'not supported')     # exception given to _microtime
        for k in ('__TEXT,__text', '__DATA,__data', '__DATA,__bss'):
            p = dict(V.PLACES)
            p[k] = hex(int(p[k], 16) + 8)
            self.assertEqual(J(l1=nm, functions=good_functions(True), placements=p)['status'], 'not supported', k)
            p[k] = None
            self.assertEqual(J(l1=nm, functions=good_functions(True), placements=p)['status'], 'not supported', k)
        for i, n in ((1, 16), (2, 16), (0, 1588)):
            s = list(V.SECTIONS)
            s[i] = (s[i][0], s[i][1], n)
            self.assertEqual(J(l1=nm, functions=good_functions(True), sections=s)['status'], 'not supported', i)
        self.assertEqual(J(l1=dict(verdict='NOT_MATCH', reasons=V.BSS_ONLY + ['__DATA,__data: unverified']), functions=good_functions(True))['status'], 'not supported')
        f = good_functions()
        f[5]['bytes'] = 4
        self.assertEqual(J(functions=f)['status'], 'not supported')
        f = good_functions(True)
        f[9]['refs_unverified'] = 1
        self.assertEqual(J(l1=nm, functions=f)['status'], 'not supported')
        f = good_functions()
        f[5], f[6] = f[6], f[5]
        self.assertEqual(J(functions=f)['status'], 'not supported')
        self.assertEqual(J(text_places=V.TEXT_PLACES[1:])['status'], 'not supported')
        self.assertEqual(J(compiled=False)['status'], 'compile failed')
        self.assertEqual(J(stderr_ok=False)['status'], 'invalid')
        self.assertEqual(J(symbols_ok=False)['status'], 'invalid')
        self.assertEqual(J(run_ok=False)['status'], 'invalid')
        self.assertEqual(J(global_ok=False)['status'], 'invalid')
        # plan 922.6: the four tightenings
        f = good_functions(True)
        f[9]['data_sections'] = {'__DATA,__bss': 'fail'}
        self.assertEqual(J(l1=nm, functions=f)['status'], 'not supported')                  # __bss 'fail' is no exception
        f = good_functions(True)
        f[12]['data_sections'] = {'__DATA,__data': 'unverified'}
        self.assertEqual(J(l1=nm, functions=f)['status'], 'not supported')                  # a MATCH with an unverified dependency
        f = good_functions(True)
        f[3]['range'] = [f[3]['range'][0] + 4, f[3]['range'][1] + 4]
        self.assertEqual(J(l1=nm, functions=f)['status'], 'not supported')                  # right length, wrong end points
        self.assertEqual(J(l1=dict(verdict='NOT_MATCH', reasons=[]))['status'], 'not supported')     # verdict and reasons disagree
        self.assertEqual(J(l1=dict(verdict='OBJECT_MATCH', reasons=V.BSS_ONLY), functions=good_functions(True))['status'], 'not supported')

    def test_sections_order(self):
        import macho_obj                                                                    # plan 922.6: the x86 control object order
        x = [(s['segname'], s['sectname']) for s in macho_obj.parse(open(V.X86_OBJ, 'rb').read())['sections']]
        self.assertEqual([(a, b) for a, b, _ in V.SECTIONS], x)
        self.assertEqual(x, [('__TEXT', '__text'), ('__DATA', '__bss'), ('__DATA', '__data')])
        self.assertEqual(V.TEXT_RANGES[0], [0, 64])
        self.assertEqual(V.TEXT_RANGES[-1], [1560, 1584])

    def test_choose(self):
        y, n = dict(text_data_supported=True), dict(text_data_supported=False)
        self.assertEqual(V.choose(dict(a01=y, a02=y, a03=y), True), ['a01', 'a03', 'a02'])
        self.assertEqual(V.choose(dict(a01=n, a02=y, a03=y), True), ['a03', 'a02'])
        self.assertEqual(V.choose(dict(a01=y, a02=y, a03=y), False), [])
        self.assertEqual(V.choose(dict(a01=n, a02=n, a03=n), True), [])

    def test_bss_candidates923(self):                  # plan 923
        o28 = [(0x1000 + 16 * i, 0x1008 + 16 * i, 'k%02d' % i) for i in range(28)]
        rec = [[hex(lo), hex(hi), k] for lo, hi, k in o28]
        ka = dict(classification='CODE+BSS_INFERRED', bss=dict(candidate=['0x2000', '0x2100']))
        cbi = {k for _, _, k in o28}
        o = V.bss_candidates923(o28, ka, cbi, rec)
        self.assertEqual(len(o), 29)
        self.assertEqual(o[-1], (0x2000, 0x2100, 'L2_324__kalloc.o'))
        with self.assertRaises(AssertionError):
            V.bss_candidates923(o28, ka, cbi, rec[1:] + [[hex(1), hex(2), 'x']])                # recomputed != record
        with self.assertRaises(AssertionError):
            V.bss_candidates923(o28[1:], ka, cbi - {'k00'}, rec[1:])                            # 27
        with self.assertRaises(AssertionError):
            V.bss_candidates923(o28, ka, cbi - {'k00'}, rec)                                    # keys != CBI set + kalloc
        with self.assertRaises(AssertionError):
            V.bss_candidates923(o28, ka, cbi | {'k99'}, rec)
        with self.assertRaises(AssertionError):
            V.bss_candidates923(o28, dict(ka, classification=None), cbi, rec)
        d = o28[:27] + [(0x1500, 0x1508, 'L2_324__kalloc.o')]                                    # duplicate key
        with self.assertRaises(AssertionError):
            V.bss_candidates923(d, ka, {x[2] for x in d}, [[hex(a_), hex(b_), c_] for a_, b_, c_ in d])
        n = o28[:27] + [(0x1500, 0x1508, 'L2_338__ns_timer.o')]                                  # ns_timer among the earlier
        with self.assertRaises(AssertionError):
            V.bss_candidates923(n, ka, {x[2] for x in n}, [[hex(a_), hex(b_), c_] for a_, b_, c_ in n])

    def test_residue_923(self):
        C = 'CODE+BSS_INFERRED'
        r = V.residue_923(C, 'NOT_MATCH', C, 'NOT_MATCH')
        self.assertEqual(list(r['units']), ['kern_xxx', 'mach_process', 'kalloc', 'ns_timer', 'vm_unix'])
        self.assertEqual([r['units'][u] for u in ('kalloc', 'ns_timer')], [C, C])
        self.assertEqual(r['counts'], {'not compiled': 3, C: 2})
        self.assertEqual(r['total'], 5)
        self.assertEqual(V.residue_923(C, 'NOT_MATCH', None, 'NOT_MATCH')['counts'], {'not compiled': 3, C: 1, 'compiled, not classified': 1})
        self.assertEqual(V.residue_923(None, 'NOT_MATCH', C, 'NOT_MATCH')['units']['kalloc'], 'compiled, not classified')
        with self.assertRaises(AssertionError):
            V.residue_923(C, 'NOT_MATCH', C, 'OBJECT_MATCH')
        with self.assertRaises(AssertionError):
            V.residue_923(C, 'OBJECT_MATCH', C, 'NOT_MATCH')

    def test_provenance_ok923(self):
        m = [V.MAIN, 'authored', 'REV', 'PATH', 'NOTICE', 'CH', 'EV']
        ms, os_ = 'a' * 64, 'b' * 64
        good = ['07_kernel/v183.34/sparc/src/kern/ns_timer.c', 'authored+darwin01',
                'D024, through 07_kernel/src/kern/ns_timer.c (SHA-256 ' + ms + '); kernel-1.tar.gz sha256 '
                '0c19349be454d7162f497b55a7735b443f5506694215e2f3f5f026b597a54a01; D061, D233',
                '07 main file (authored, D024); darwin01/kernel/machdep/ppc/longlong.h:46,48,49,57 (llp_div_l, ll_div_l); '
                'darwin01/kernel/kern/ns_timer.c:110 (one line)',
                'authored lines (D024); lines marked plan 923 (Darwin): Apple APSL 1.0 and the NeXT notices of the two Darwin files '
                '(longlong.h:28, ns_timer.c:25,27-29) (notice block in the file, as the SPARC kern_clock.c overlay of plan 872; '
                "07_kernel/LICENSES/APSL-1.0.txt); license judgement is the user's",
                '2026-11-17 plan 923 (D233): llp_div_l, ll_div_l, CALLOUT_PRI_SOFTINT1, notice block, longlong.h:1-23, longlong.h:28, '
                'ns_timer.c:25,27-29; diff 06_reconstruction/evidence/sparc-ns_timer.diff; file SHA-256 ' + os_,
                '09_validation/reconstruction/m5-sparc-nstimer-922-20261117.json; 09_validation/reconstruction/m5-sparc-nstimer-adopt-20261117.json']
        self.assertTrue(V.provenance_ok923([good], m, ms, os_))
        self.assertFalse(V.provenance_ok923([good, good], m, ms, os_))
        self.assertFalse(V.provenance_ok923([good[:6]], m, ms, os_))
        self.assertFalse(V.provenance_ok923([good + ['x']], m, ms, os_))
        for i in range(7):
            bad = list(good); bad[i] = bad[i] + 'x'
            self.assertFalse(V.provenance_ok923([bad], m, ms, os_), i)
        bad = list(good); bad[1] = 'authored'
        self.assertFalse(V.provenance_ok923([bad], m, ms, os_))
        bad = list(good); bad[5] = bad[5].replace('plan 923 (D233)', 'plan 922 (D233)')
        self.assertFalse(V.provenance_ok923([bad], m, ms, os_))
        for w in ('llp_div_l, ', 'CALLOUT_PRI_SOFTINT1', 'notice block', 'longlong.h:28', 'ns_timer.c:25,27-29'):     # a group or notice not named
            bad = list(good); bad[5] = bad[5].replace(w, '', 1)
            self.assertFalse(V.provenance_ok923([bad], m, ms, os_), w)
        self.assertFalse(V.provenance_ok923([good], m, ms, 'c' * 64))
        self.assertFalse(V.provenance_ok923([good], m, 'c' * 64, os_))
        with self.assertRaises(AssertionError):
            V.provenance_ok923([good], [V.MAIN, 'darwin01'] + m[2:], ms, os_)                  # the 07 row is not authored


MAIN_LINES_PLUS1 = V.MAIN_LINES + 1

if __name__ == '__main__':
    unittest.main()
