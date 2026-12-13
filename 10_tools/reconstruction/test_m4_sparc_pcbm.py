#!/usr/bin/env python3
"""test_m4_sparc_pcbm.py -- plan 1007: tests of m4_sparc_pcbm.py (pure parts and the original facts; expectations rebuilt here, negative
cases; the pcb unit has no external __data definition and no __data relocation, plan 1007.4)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_pcbm as X
import m3_sparc_wide as W

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
IMG = {'_pcb_zone', '_active_threads', '_active_stacks', '_active_pcb', '_zinit', '_panic', '_stab_only'}
ORIG = {'_pcb_zone', '_active_threads', '_active_stacks', '_active_pcb', '_zinit', '_panic'}
TEXT = {'pcb': 1744}
DLEN = {'pcb': 48}
NAMES = ['_pcb_module_init', '_pcb_init', '_thread_setstatus', '_set_thread_state', '_set_thread_fpstate', '_thread_getstatus', '_get_thread_state',
         '_get_thread_fpstate', '_get_thread_state_flavor_list', '_thread_userstack', '_thread_entrypoint', '_thread_dup', '_pcb_terminate',
         '_pcb_synch', '_stack_attach', '_stack_detach', '_stack_handoff', '_switch_context', '_thread_bootstrap_return',
         '_thread_exception_return', '_thread_syscall_return', '_thread_set_syscall_return', '_start_initial_context', '_task_map_io_ports']


def fake_syms(unit, local_data=True):
    s = X.spec(unit)
    a0 = s['funcs'][0][1]
    out = [(n, 'SECT', '__text', True, a - a0) for n, a, z in s['funcs']]
    if local_data:
        out += [('LC0', 'SECT', '__data', False, 0), ('LC1', 'SECT', '__data', False, 8)]
    return out + [('_zinit', 'UNDF', None, True, 0), ('_active_pcb', 'UNDF', None, True, 0), ('_pcb_zone', 'COMMON', None, True, 4)]


def drel(o):
    return dict(scattered=False, address=o, symbolnum=2, pcrel=0, length=2, extern=0, type=0)


def fake_ob(unit, text=None, talign=2, dalign=3, dsize=None, drelocs=None, extra=None, syms=None, dflags=0, nodata=False):
    secs = [dict(index=1, segname='__TEXT', sectname='__text', size=text if text is not None else TEXT[unit], flags=0,
                 align=talign, nreloc=1, relocs=[dict(scattered=False, address=8, symbolnum=0, pcrel=1, length=2, extern=1, type=6)])]
    if not nodata:
        dr = drelocs if drelocs is not None else []
        secs.append(dict(index=2, segname='__DATA', sectname='__data', size=dsize if dsize is not None else 46, flags=dflags,
                         align=dalign, nreloc=len(dr), relocs=dr))
    if extra:
        secs.append(extra)
    sy = [dict(name=x[0], stab=False, kind=x[1], ext=x[3]) for x in (syms or fake_syms(unit))]
    return dict(filetype=1, cputype=14, endian='big', sections=secs, symbols=sy)


def bad_align(a):
    k = 0
    while a % (1 << k) == 0:
        k += 1
    return k


def tg(ok=True):
    return [('__TEXT,__text', 4, 0, '__DATA,__data', 8, ok)]


class Tst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)

    def test_units(self):
        self.assertEqual({u: sum(z for n, a, z in X.spec(u)['funcs']) for u in X.UNITS}, TEXT)
        self.assertEqual(list(X.BODY), ['B'])
        allf = X.BODY['B']['funcs']
        self.assertEqual([n for n, a, z in allf], NAMES)
        self.assertTrue(all(allf[k][1] + allf[k][2] == allf[k + 1][1] for k in range(len(allf) - 1)))
        self.assertEqual((allf[0][1], allf[-1][1] + allf[-1][2]), (X.T0, X.T1))
        self.assertEqual(X.T1 - X.T0, 1744)
        self.assertEqual(X.spec('pcb')['data'], dict(addr=0xf0117ad8, orig=48, size=(46, 48), defs=[], relocs=[], strings=[0, 8]))
        self.assertEqual(X.spec('pcb')['local_text'], [])
        self.assertEqual(dict(X.FORMS), {'P1': ['pcb']})
        self.assertEqual(dict(X.UNITS), {'pcb': ('B', ['B'])})

    def test_compose(self):
        h = '/* h */\n' + X.MARK
        self.assertEqual(X.compose(h, ['a\n']), h + 'a\n')
        with self.assertRaises(AssertionError):
            X.compose('/* h */\n', ['a\n'])
        with self.assertRaises(AssertionError):
            X.compose(h + 'x\n', ['a\n'])
        with self.assertRaises(AssertionError):
            X.compose(h, ['a\n' + X.MARK])

    def test_lines(self):
        g = open(W.G1X_CMD).read()
        x = [l for l in g.split('\n') if l.startswith('RUN ') and ' -c src/src/machdep/i386/machdep.c ' in l and ' -M ' not in l][0].split()
        runs, exps = X.commands_from(g, '01')
        self.assertEqual((len(runs), len(exps)), (2, 1))
        c = runs[1].split()
        self.assertEqual([i for i in range(len(x)) if x[i] != c[i]], [3, 35, x.index('-c') + 1, len(x) - 1])
        self.assertEqual((c[3], c[35], c[c.index('-c') + 1], c[-1]), ('sparc', '-O2', 'src/src/machdep/sparc/pcb.c', 'stage/P1007p01__B__pcb.o'))
        self.assertEqual(runs[0], ' '.join(c[:c.index('-c')] + ['-M', 'src/src/machdep/sparc/pcb.c']))
        self.assertEqual(exps, ['EXPECT P1007p01__B__pcb.o'])
        self.assertEqual(X.commands_from(g, '15')[1][0], 'EXPECT P1007p15__B__pcb.o')
        for bad in ('00', '16', '1'):
            with self.assertRaises(AssertionError):
                X.commands_from(g, bad)

    def test_paths(self):
        self.assertEqual((X.stage('03'), X.rid('03'), X.rel('pcb'), X.cand('03', 'pcb'), X.part('03', 'B'), X.part('03', X.HEAD), X.collect_path('03')),
                         ('08_build/runs/tools/m4p1007-p03-stage', 'm4p1007-sparc-p03', 'src/machdep/sparc/pcb.c', 'scratch/p1007/iter/p03/pcb.c',
                          'scratch/p1007/iter/p03/parts/B.body', 'scratch/p1007/iter/p03/parts/head.c', 'scratch/p1007/collect-p03.out'))
        self.assertEqual(X.fp('03'), ('08_build/artifacts/m4p1007/p03-tools-pre.txt', '08_build/artifacts/m4p1007/p03-tools-post.txt'))
        self.assertEqual((X.BASE, X.FP_BASE, X.REC1005[0]), ('08_build/runs/tools/m3p1005-stage', '08_build/artifacts/m3p1005/tools-post.txt',
                                                             '09_validation/reconstruction/m4-sparc-fs-adopt-20261212.json'))
        self.assertEqual(X.base_sha(), X.BASE_SHA)

    def test_gates(self):
        unit = 'pcb'
        s = X.spec(unit)
        G = lambda ob=None, sy=None, orig=ORIG, img=IMG, t=None: X.gate_ok(X.gates(ob or fake_ob(unit, syms=sy), sy or fake_syms(unit), unit, orig, img,
                                                                                  t or tg()))
        g = X.gates(fake_ob(unit), fake_syms(unit), unit, ORIG, IMG, tg())
        self.assertTrue(X.gate_ok(g), g)
        self.assertEqual((g['commons'], g['undefined'], g['local_data']), ([('_pcb_zone', 4)], ['_active_pcb', '_zinit'], [(0, 'LC0'), (8, 'LC1')]))
        self.assertTrue(G(sy=fake_syms(unit, local_data=False)))
        for n in (46, 47, 48):
            self.assertTrue(G(ob=fake_ob(unit, dsize=n)), n)
        for n in (45, 49, 56):
            self.assertFalse(G(ob=fake_ob(unit, dsize=n)), n)
        self.assertFalse(G(t=tg(False)))                                                       # targets_inside
        self.assertFalse(G(ob=fake_ob(unit, text=TEXT[unit] - 4)))
        self.assertFalse(G(ob=fake_ob(unit, talign=bad_align(s['funcs'][0][1]))))
        self.assertFalse(G(ob=fake_ob(unit, dalign=bad_align(s['data']['addr']))))
        self.assertFalse(G(ob=fake_ob(unit, dflags=1)))                                        # zero-fill, not __data
        self.assertFalse(G(ob=fake_ob(unit, nodata=True)))
        self.assertFalse(G(ob=fake_ob(unit, extra=dict(index=3, segname='__DATA', sectname='__bss', size=4, flags=1, align=2, nreloc=0, relocs=[]))))
        self.assertFalse(G(ob=fake_ob(unit, extra=dict(index=3, segname='__TEXT', sectname='__const', size=4, flags=0, align=2, nreloc=0, relocs=[]))))
        self.assertFalse(G(ob=fake_ob(unit, drelocs=[drel(0)])))                                # no __data relocation
        self.assertFalse(G(sy=fake_syms(unit) + [('_pcb_zone2', 'SECT', '__data', True, 0)]))  # an external __data definition
        self.assertFalse(G(sy=[x for x in fake_syms(unit) if x[0] != '_pcb_zone'] + [('_pcb_zone', 'SECT', '__data', True, 40)]))
        self.assertFalse(G(sy=fake_syms(unit) + [('_l', 'SECT', '__data', False, 46)]))       # local outside (size 46)
        self.assertFalse(G(sy=fake_syms(unit) + [('_stab_only', 'SECT', '__data', False, 0)]))  # local with an image name
        st = [(n, k, sc, (False if n == '_stack_detach' else e), v) for n, k, sc, e, v in fake_syms(unit)]
        self.assertFalse(G(ob=fake_ob(unit, syms=st), sy=st))                                   # a function made static
        st = [x for x in fake_syms(unit) if x[0] != '_task_map_io_ports']
        self.assertFalse(G(ob=fake_ob(unit, syms=st), sy=st))                                   # a function missing
        self.assertFalse(G(sy=fake_syms(unit) + [('_x', 'COMMON', None, True, 4)]))           # COMMON, not an original name
        self.assertFalse(G(sy=fake_syms(unit) + [('_y', 'UNDF', None, True, 0)]))             # undefined, not an original name
        self.assertFalse(G(sy=fake_syms(unit) + [('_panic', 'UNDF', None, True, 4)]))         # undefined with a value
        self.assertFalse(G(sy=fake_syms(unit) + [('_panic', 'UNDF', None, False, 0)]))        # not external
        self.assertTrue(G(sy=fake_syms(unit) + [('_active_threads', 'COMMON', None, True, 4), ('_active_stacks', 'UNDF', None, True, 0)]))
        self.assertFalse(G(sy=fake_syms(unit) + [('_d', 'SECT', '__bss', False, 0)]))
        self.assertFalse(G(sy=fake_syms(unit) + [fake_syms(unit)[1]]))                         # duplicate name

    def test_no_extern_to_local(self):
        unit = 'pcb'
        ob = fake_ob(unit)
        lidx = [i for i, y in enumerate(ob['symbols']) if y['kind'] == 'SECT' and not y['ext']]
        ob['sections'][0]['relocs'].append(dict(scattered=False, address=12, symbolnum=lidx[0], pcrel=1, length=2, extern=1, type=6))
        self.assertFalse(X.gate_ok(X.gates(ob, fake_syms(unit), unit, ORIG, IMG, tg())))

    def test_data_check(self):
        import m5_sparc_probe as P
        l1 = lambda n: dict(byte_differences=0, references=n, refs_differ=0, refs_unverified=0)
        o = P.OrigImg('sparc').img.read(X.D0, X.D1 - X.D0)
        for n in (46, 47, 48):
            self.assertTrue(X.data_check('pcb', o[:n], [], o, l1(0))['ok'], n)
        self.assertFalse(X.data_check('pcb', o[:45], [], o, l1(0))['ok'])
        self.assertFalse(X.data_check('pcb', o + bytes(8), [], o, l1(0))['ok'])
        b = bytearray(o); b[9] ^= 1
        self.assertFalse(X.data_check('pcb', bytes(b), [], o, l1(0))['ok'])                   # a string byte
        b = bytearray(o); b[5] = 1
        self.assertFalse(X.data_check('pcb', bytes(b), [], o, l1(0))['ok'])                   # the zeros between the strings
        o2 = o[:46] + b'\1\0'
        self.assertFalse(X.data_check('pcb', o2[:46], [], o2, l1(0))['ok'])                   # a non-zero byte in the uncovered tail
        self.assertFalse(X.data_check('pcb', o, [drel(0)], o, l1(1))['ok'])
        self.assertFalse(X.data_check('pcb', o, [], o, None)['ok'])
        self.assertFalse(X.data_check('pcb', o, [], o, dict(l1(0), byte_differences=1))['ok'])
        self.assertFalse(X.data_check('pcb', o, [], o[:-8], l1(0))['ok'])                    # the original interval length
        self.assertFalse(X.data_check('pcb', None, [], o, None)['ok'])

    def _functions(self, unit):
        s = X.spec(unit)
        a0 = s['funcs'][0][1]
        return [dict(names=[n], section='__TEXT,__text', range=[a - a0, a - a0 + z], image_range=[a, a + z], verdict='MATCH', bytes=0,
                     refs_differ=0, refs_unverified=0, data_sections={}) for n, a, z in s['funcs']]

    def test_judge(self):
        unit = 'pcb'
        g = X.gates(fake_ob(unit), fake_syms(unit), unit, ORIG, IMG, tg())
        Pl = X.want_places(unit)
        ok = dict(verdict='OBJECT_MATCH', reasons=[])
        J = lambda **k: X.judge(unit, k.get('run', True), k.get('dep', True), k.get('comp', True), k.get('g', g), k.get('l1', ok), k.get('pl', Pl),
                                k.get('f', self._functions(unit)), k.get('glob', True), k.get('data', True), k.get('err', True))['status']
        self.assertEqual(J(), 'supported')
        self.assertEqual(J(run=False), 'invalid')
        self.assertEqual(J(glob=False), 'invalid')
        self.assertEqual(J(dep=False), 'preprocess failed')
        self.assertEqual(J(comp=False), 'compile failed')
        self.assertEqual(J(g=dict(g, sections_ok=False)), 'gate')
        self.assertEqual(J(data=False), 'not supported')
        self.assertEqual(J(err=False), 'not supported')
        self.assertEqual(J(l1=dict(verdict='NOT_MATCH', reasons=['x'])), 'not supported')
        self.assertEqual(J(pl=dict(Pl, **{'__DATA,__data': hex(X.D0 + 8)})), 'not supported')
        f = self._functions(unit); f[0] = dict(f[0], verdict='NOT_MATCH', bytes=4)
        self.assertEqual(J(f=f), 'not supported')
        f = self._functions(unit)[:-1]
        self.assertEqual(J(f=f), 'not supported')
        self.assertEqual(X.forms_of({'pcb': 'supported'}), {'P1': True})
        self.assertEqual(X.forms_of({'pcb': 'gate'}), {'P1': False})

    def test_original(self):
        import m5_sparc_probe as P
        O = P.OrigImg('sparc')
        self.assertTrue(X.original_ok(O))
        d = O.img.read(X.D0, X.D1 - X.D0)
        self.assertEqual(d, b'pcb\0' + bytes(4) + b'switch_context(), old == THREAD_NULL\n\0' + bytes(2))
        self.assertEqual(O.single('_level3_only'), X.D1)
        self.assertEqual(O.single('_blkclr'), O.single('_bzero'))                              # plan 1007.1: the bytes cannot tell the spelling

    def test_vid(self):
        self.assertEqual((X.vid('01'), X.vid('15')), ('p01', 'p15'))
        for bad in ('00', '16', '1', 'ab'):
            with self.assertRaises(AssertionError):
                X.vid(bad)


if __name__ == '__main__':
    unittest.main()
