#!/usr/bin/env python3
"""tests of m6_sparc_set.py (plan 1058): the units of plans 1054 and 1056 judged again give the recorded status."""
import os, sys, json, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m6_sparc_set as T

SPEC = '10_tools/reconstruction/m6_sparc_specs/1058-p01.json'
REC = '09_validation/reconstruction/'


class Set(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(T.ROOT)
        cls.ctx = T.context()

    def again(self, rec, run, stage, units, obj, var=None):
        img, o, g, recs, rows = self.ctx
        r = json.load(open(REC + rec))
        man = {e[0]: e[2] for e in json.load(open(stage + '.manifest.json'))['files']}
        for n, (k, name, row, kind) in enumerate(units):
            u = dict(name=name, row=row, kind=kind, module=None if kind == 'plain' else 'Kernel/%s.m' % name)
            x = T.judge(img, o, g, recs, rows, man, run, u, obj % k, 2 * n, ('src/src/driverkit/libDriver', '', '', '', 'Kernel/%s.m' % name))
            w = r['units'][k]
            self.assertEqual(x['status'], w['status'], k)
            for f in ('object_sha256', 'deps', 'placements', 'sizes', 'l1', 'module', 'undefined', 'commons', 'zero_fill', 'row'):
                self.assertEqual(x[f], w[f], (k, f))

    def test_plan_1054(self):
        self.again('m6-sparc-g2-1054-20261222.json', 'm6p1054-sparc-p05', '08_build/runs/tools/m6p1054-p05-stage',
                   [('generalFuncsPrivate', 'generalFuncsPrivate', 'sparc-417', 'objc0'), ('IOBufDevice', 'IOBufDevice', 'sparc-418', 'objc'), ('IONetwork', 'IONetwork', 'sparc-419', 'objc'),
                    ('IONetbufQueue', 'IONetbufQueue', 'sparc-420', 'objc'), ('devswAndVfssw', 'devswAndVfssw', 'sparc-421', 'plain')], 'P1054p05__%s.o')

    def test_plan_1056(self):
        self.again('m6-sparc-g3-1056-20261222.json', 'm6p1056-sparc-p01', '08_build/runs/tools/m6p1056-p01-stage',
                   [('IOTokenRing', 'IOTokenRing', 'sparc-426', 'objc'), ('SCSIDiskThread_pub', 'SCSIDiskThread', 'sparc-431', 'objccat'), ('SCSIDiskThread_prv', 'SCSIDiskThread', 'sparc-431', 'objccat')], 'P1056p01__%s.o')

    def test_warnings(self):
        img, o, g, recs, rows = self.ctx
        s = T.load(SPEC)
        man = {e[0]: e[2] for e in T.manifest(s)['files']}
        u = [u for u in s['units'] if u['name'] == 'EventDriver'][0]
        j = lambda u: T.judge(img, o, g, recs, rows, man, T.rid(s), u, T.out(s, u), 2, T.lines(s)[1])
        self.assertEqual(j(u)['checks'], [])
        for w in ([], u['warnings'][:-1], u['warnings'] + ['x']):
            self.assertEqual(j(dict(u, warnings=w))['checks'], ['stderr'])

    def test_spec(self):
        s = T.load(SPEC)
        r, e = T.flat(s)
        self.assertEqual((len(r), len(e)), (10, 5))
        self.assertTrue(all(' -arch sparc ' in x and 'i386' not in x and x.startswith('RUNIN src/src/driverkit/libDriver ') for x in r))
        self.assertEqual(len(T.manifest(s)['files']), 984 + 15)
        t = dict(s, units=[dict(s['units'][0], first_I=['a', 'b'])])
        self.assertIn(' -I@R/src/a -I@R/src/b -I@R/src/generated ', T.lines(t)[0][1])

    def test_deps(self):
        a = T.deps('m6x', 'src/src/driverkit/libDriver', 'A.o: Kernel/A.m \\\n /ndrv/openstep-kernel-remade/08_build/runs/m6x/src/src/b.h /usr/include/c.h')
        self.assertEqual(a, (['A.o:'], ['src/driverkit/libDriver/Kernel/A.m', 'src/b.h', '?/usr/include/c.h']))

    def test_flow(self):
        SETHI, NOP, B, BA_A = 0x1100000c, 0x01000000, 0x02800000, 0x30800000         # sethi 0xc, %o0; nop; be +d; ba,a +d
        LD, LDL = 0xd2022154, 0xd2042154                                             # ld [%o0+0x154], %o1; ld [%l0+0x154], %o1
        CALL, RET, RESTORE, RETL = 0x40000010, 0x81c7e008, 0x81e80000, 0x81c3e008
        W0 = 0x90102000                                                              # mov 0, %o0

        def f(ws, a=8):
            return T.flow(lambda x: ws[x // 4], a)
        # be to the reader at 0x18, ret; restore on the other path
        base = [NOP, B | 5, SETHI, RET, RESTORE, NOP, LD, W0]
        self.assertEqual(f(base), ([0x18], []))
        self.assertEqual(f([NOP, B | 5, SETHI, RETL, NOP, NOP, LD, W0])[0], None)                       # leaf return
        self.assertEqual(f([NOP, B | 5, SETHI, RET, 0x91ea0000, NOP, LD, W0]), ([0x10, 0x18], []))      # restore %o0, %g0, %o0 reads it
        self.assertEqual(f([NOP, B | 5, SETHI, RET, NOP, NOP, LD, W0])[0], None)
        c = [NOP, B | 6, SETHI, CALL, NOP, W0, NOP, LD, W0]
        self.assertEqual(f(c), ([0x1c], []))                                                            # call without a reader before it
        self.assertEqual(f(c[:5] + [LD] + c[5:6] + [LD, W0]), ([0x1c], [0x14]))                         # read after the call: open_items refuses a LO10 there
        self.assertIn('structure', f(c[:5] + [8] + c[6:])[1])
        l = [x if x != SETHI else 0x2100000c for x in c[:5]] + [LDL, 0xa0102000, LDL, 0xa0102000]        # %l0 is followed over the call
        self.assertEqual(f(l), ([0x14, 0x1c], []))
        o2 = [NOP, B | 6, 0x1500000c, CALL, NOP, 0xd2028000, 0x94102000, 0xd2028000, 0x94102000]        # %o2 read after a call
        self.assertIn('after a call', f(o2)[1])
        for w in (CALL, B | 3, 0x81c04000, 0x03800004):
            self.assertIn('itself in a delay slot', f([w] + base[1:])[1])
        self.assertIn('not a sethi', f([NOP, NOP] + base[2:])[1])
        self.assertIn('never executed', f([NOP, BA_A | 5] + base[2:])[1])
        self.assertIn('not followed', f([NOP, B | 5, 0x1f00000c] + base[3:])[1])
        self.assertTrue(T.address_reader(LD, 8) and not T.address_reader(LD, 9))
        self.assertFalse(T.address_reader(0xd0232154, 8))                                               # st %o0, [%o4+..]
        self.assertFalse(T.address_reader(0xd0222154, 8))                                               # st %o0, [%o0+..]

    def test_flow_agrees_with_rule_f(self):
        img = self.ctx[0]
        n = 0
        for run, rec, units in (('m6p1056-sparc-p01', 'm6-sparc-g3-1056-20261222.json', ('IOTokenRing', 'SCSIDiskThread_pub', 'SCSIDiskThread_prv')),):
            r = json.load(open(REC + rec))
            for u in units:
                pl = {k: int(x, 16) for k, x in r['units'][u]['placements'].items() if x}
                a, b = [M.open_items(img, T.R + run + '/out/P1056p01__%s.o' % u, pl) for M in (T.G3, T)]
                self.assertEqual(a, b)
                n += len(a[0])
        self.assertGreater(n, 10)
        import l1_sparc as L
        p = T.R + 'm3p815-cc/out/V815__L2_206__audio_mix.o'                                              # plan 826, rule B: five
        pl = L.compare(img, p, L.placements_from_image(img, p), by_symbol=set(L.placements_from_image(img, p)))['placements']
        x = T.open_items(img, p, {k: v for k, v in pl.items() if v is not None})
        self.assertEqual([t['ok'] for t in x[0]], [True] * 5)
        self.assertFalse(x[1])

    def test_grade(self):
        G = T.G3.LIT_REASON
        f = dict(names=['f'], verdict='MATCH_UNVERIFIED', byte_differences=0, refs_differ=0, refs_unverified=[G], data_sections={})
        two = ['__TEXT,__text: unverified', '__TEXT,__text: 0 refs differ, 1 unverified']
        x = dict(kind='objc', checks=[], functions=[f], l1=dict(reasons=two), zero_fill=[], commons={})
        self.assertEqual(T.grade(x, (1, 1))[2], 1)
        np = 'methods: not placed (0 methods)'
        self.assertEqual(T.grade(dict(x, kind='objc0', l1=dict(reasons=[np] + two)), (0, 0))[2], 1)
        self.assertIsNone(T.grade(dict(x, l1=dict(reasons=[np] + two)), (1, 1))[2])
        self.assertIsNone(T.grade(dict(x, checks=['deps']), (1, 1))[2])
        self.assertIsNone(T.grade(dict(x, functions=[dict(f, refs_unverified=[G, 'x'])], l1=dict(reasons=[two[0], two[1].replace('1', '2')])), (1, 1))[2])
        self.assertIsNone(T.grade(dict(x, functions=[dict(f, data_sections={'__DATA,__data': 'unverified'})]), (1, 1))[2])
        b = dict(x, zero_fill=['__DATA,__bss'], l1=dict(reasons=two + ['__DATA,__bss: unverified']))
        self.assertEqual(T.grade(b, (1, 1))[2], 1)
        self.assertEqual(T.grade(dict(b, functions=[dict(f, data_sections={'__DATA,__bss': 'unverified'})]), (1, 1))[2], 1)


if __name__ == '__main__':
    unittest.main()
