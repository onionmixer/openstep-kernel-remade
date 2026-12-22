#!/usr/bin/env python3
"""tests of x86_keymap_split.py (plan 1080); the two runs must be there."""
import copy, os, struct, sys, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
import x86_keymap_split as T


class Split(unittest.TestCase):
    def setUp(self):
        os.chdir(T.ROOT)
        self.o = T.B + T.RC + '/out/'

    def test_compile_lines(self):
        with open(T.T + T.G1 + '.cmd') as f:
            c = f.read()
        r = T.compile_lines(c)
        self.assertEqual(len(r), 4)
        self.assertIn(r[0], c.split('\n'))
        self.assertEqual(r[1].replace(T.OUT['PCinit'], 'L2_053__PCinit.o') in c.split('\n'), True)
        self.assertEqual([x.replace(T.KEYMAP, T.LIKE).split(' -o ')[0] for x in r[2:]], [x.split(' -o ')[0] for x in c.split('\n') if x.endswith(T.LIKE) or ' -c src/' + T.LIKE in x])
        with self.assertRaises(AssertionError):
            T.compile_lines(c.replace('FBConsole.c', 'x.c'))

    def test_link_lines(self):
        with open(T.T + T.OLD + '.cmd') as f:
            c = f.read()
        r, e = T.link_lines(c)
        L = [x for x in c.split('\n') if x.startswith('RUN ')]
        self.assertEqual((len(r), len(e), len(set(e)), r[:2]), (8, 8, 8, L[:2]))
        s, b, n = (r[k].split() for k in (2, 4, 6))
        self.assertEqual(' '.join(b).replace('stage/base.sys', 'stage/mach_kernel.sys'), L[2])
        new = 'src/new/' + T.OUT['PCKeymap']
        i = s.index(new)
        self.assertEqual((s[i - 1], s[i + 1]), ('src/objs/293__EventSrcPCPointer.o', 'src/objs/294__PCPointer.o'))
        self.assertEqual([x.replace('split', 'none') for x in s[:i] + s[i + 1:]], n)                                # split and none: one object apart
        self.assertEqual([(x, y) for x, y in zip(b, n) if x != y], [('stage/base.sys', 'stage/none.sys'), ('src/objs/297__PCinit.o', 'src/new/' + T.OUT['PCinit'])])
        for x in ('src/objs/297__PCinit.o', 'src/objs/293__EventSrcPCPointer.o'):
            with self.assertRaises(AssertionError):
                T.link_lines(c.replace(x, 'src/objs/y.o'))

    def test_objects(self):
        new, key, old, orig = self.o + T.OUT['PCinit'], self.o + T.OUT['PCKeymap'], '08_build/runs/s6ln-g1a/out/L2_053__PCinit.o', T.rb(T.ORIG)
        x = T.object_checks(new, old, key, orig)
        self.assertEqual((x['places'], x['keymap_size'], x['keymap_align'], x['pcinit_sections_equal'], x['pcinit_relocations_equal']), (['0x1d554a', '0x1d58e4'], 882, 1, True, True))
        x = T.object_checks(old, old, key, orig)                                 # the object with the table is not the new one
        self.assertFalse(x['pcinit_sections_equal'])
        x = T.object_checks('08_build/runs/s6ln-g1a/out/L2_312__FBConsole.o', old, key, orig)
        self.assertFalse(x['pcinit_sections_equal'] or x['pcinit_relocations_equal'] or x['pcinit_external_names_equal'])

    def test_supported(self):
        o = T.B + T.RL + '/out/'
        orig = T.rb(T.ORIG)
        ob = T.object_checks(self.o + T.OUT['PCinit'], '08_build/runs/s6ln-g1a/out/L2_053__PCinit.o', self.o + T.OUT['PCKeymap'], orig)
        with open(self.o + T.OUT['PCKeymap'], 'rb') as f:
            b = f.read()
        q = [s for s in macho_obj.parse(b)['sections'] if s['size']][0]
        t = b[q['offset']:q['offset'] + q['size']]
        K = {n: (T.rb(o + n), T.rb(o + n + '.sys')) for n in T.KINDS}
        old = [T.rb(T.B + T.OLD + '/out/mach_kernel' + x) for x in ('', '.sys')]
        go = lambda **k: T.kernel_checks(*[k.get(n, K[n]) for n in T.KINDS], orig, *old, t)
        k = go()
        self.assertTrue(T.supported(ob, k))
        self.assertFalse(T.supported(ob, go(split=K['none'])))                    # without the table
        self.assertFalse(T.supported(ob, go(none=K['split'])))                    # a control that shows no difference
        c = bytearray(K['split'][0])
        c[-1] ^= 1
        self.assertFalse(T.supported(ob, go(split=(bytes(c), K['split'][1]))))
        self.assertFalse(T.supported(ob, go(base=(K['base'][0], K['split'][1]))))  # not the earlier link
        for x, v in (('pcinit_sections_equal', False), ('keymap_size', 881), ('places', ['0x1d58e4']), ('keymap_external_names', 1)):
            self.assertFalse(T.supported(dict(ob, **{x: v}), k), x)


if __name__ == '__main__':
    unittest.main()
