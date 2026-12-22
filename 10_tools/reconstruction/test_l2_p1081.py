#!/usr/bin/env python3
"""tests of l2_forms_p1081.py and of the plan 1081 part of l2_link.py."""
import copy, json, os, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import l2_forms_p1081 as F
import l2_link as L


def rd(p):
    with open(p, encoding='utf-8', newline='') as f:
        return f.read()


class P1081(unittest.TestCase):
    def setUp(self):
        os.chdir(os.path.dirname(os.path.dirname(HERE)))
        self.a, self.b = rd(F.FORMS), json.loads(rd(F.EXPECT))

    def test_forms(self):
        name = '06_reconstruction/l2_build_forms-p1081.tsv'
        t, e = F.build(self.a, self.b, name)
        self.assertEqual((t, e), (rd(name), json.loads(rd('06_reconstruction/l2_expect-p1081.json'))))
        self.assertTrue(t.startswith(self.a) and t.count('\n') == 404)
        r = t[len(self.a):-1].split('\t')
        m = [l for l in self.a.split('\n') if l.startswith('x86-FBConsole\t')][0].split('\t')
        self.assertEqual(r[11].replace('PCKeymap', 'FBConsole'), m[11])          # the command: only the names
        self.assertEqual((r[0], r[1], r[3], r[9]), ('x86-PCKeymap', 'objects_data', F.SRC, ''))
        self.assertTrue(os.path.basename(r[3]) == 'PCKeymap.c' and ' -c src/src/' + F.LOGICAL + ' ' in r[11])
        x, y = self.b['expect'], e['expect']
        self.assertEqual((set(x) - set(y), set(y) - set(x), {k for k in x if k in y and x[k] != y[k]}), ({'53'}, {'403'}, set()))

    def test_forms_refuses(self):
        for a in (rd('06_reconstruction/l2_build_forms-p1081.tsv'), self.a.replace('x86-FBConsole\t', 'x86-X\t'), self.a[:-1]):
            with self.assertRaises(AssertionError):
                F.build(a, self.b, 'x')
        b = copy.deepcopy(self.b)
        b['expect']['53']['object'] = 'x86-X'
        with self.assertRaises(AssertionError):
            F.build(self.a, b, 'x')

    def rows(self, prefix, change=None):
        r = L.load(prefix)
        if change:
            change(r)
        return r

    def test_old_list(self):                                     # the rebuild without the object: the list of plan 559
        r = self.rows('s6ln')
        o, src = L.link_order(r)
        j = json.loads(rd('08_build/runs/tools/s6p559-ln1.link.json'))
        self.assertEqual(([src[n] for n in o], L.after_of(src)), ([x['source'] for x in j['rows']], j['after']))
        self.assertNotIn(F.LOGICAL, src.values())

    def test_new_list(self):
        r = self.rows('s6ln')
        k = dict(r[312], n=403, source=F.SRC, l1='09_validation/reconstruction/s6ln-g1a-l1-386.json')     # an L1 record without text
        r[403] = k
        o, src = L.link_order(r)
        i = o.index(403)
        self.assertEqual((len(o), [src[n] for n in o[i - 1:i + 2]]), (403, ['bsd/dev/i386/EventSrcPCPointer.m', F.LOGICAL, 'bsd/dev/i386/PCPointer.m']))
        old = L.link_order(self.rows('s6ln'))[0]
        self.assertEqual([n for n in o if n != 403], old)
        for s in ('bsd/dev/i386/PCKeymap.c', '01_resources/bsd/dev/i386/PCKeymap.c'):
            with self.assertRaises(AssertionError):
                L.logical(s)


if __name__ == '__main__':
    unittest.main()
