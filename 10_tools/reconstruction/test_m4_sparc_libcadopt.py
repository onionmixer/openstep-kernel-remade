#!/usr/bin/env python3
"""test_m4_sparc_libcadopt.py -- plan 935: synthetic tests of m4_sparc_libcadopt.py (expectations rebuilt here, negative cases)."""
import sys, os, unittest, hashlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_libcadopt as AD
import m4_sparc_libc as L

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


def base_text():
    os.chdir(ROOT)
    return open(AD.BASE_CMD).read()


class Tst(unittest.TestCase):
    def test_adopt_lines(self):
        b = base_text()
        kr, ke = AD.probe_lines()
        runs, exps = AD.adopt_lines(b, kr, ke)
        br = [l for l in b.split('\n') if l.startswith('RUN ')]
        be = [l for l in b.split('\n') if l.startswith('EXPECT ')]
        self.assertEqual((len(runs), len(exps)), (462, 232))
        self.assertEqual(runs[:450], [l.replace(' -o stage/V930__', ' -o stage/V935__') for l in br])                    # own rename
        self.assertEqual(exps[:226], [l.replace('EXPECT V930__', 'EXPECT V935__') for l in be])
        self.assertEqual(runs[450:], [l.replace(' -o stage/P932k__', ' -o stage/V935__') for l in kr])
        self.assertEqual(exps[226:], ['EXPECT V935__%s__%s.o' % (u[1], u[0]) for u in L.UNITS])
        self.assertEqual([r.split()[-1] for r in runs[451::2]], ['stage/V935__%s__%s.o' % (u[1], u[0]) for u in L.UNITS])
        with self.assertRaises(AssertionError):                                                                         # base prefix wrong
            AD.adopt_lines(b.replace('EXPECT V930__', 'EXPECT V928__', 1), kr, ke)
        with self.assertRaises(AssertionError):                                                                         # a libc line missing
            AD.adopt_lines(b, kr[:-1], ke)
        with self.assertRaises(AssertionError):                                                                         # libc order swapped
            AD.adopt_lines(b, kr[2:4] + kr[0:2] + kr[4:], ke)
        with self.assertRaises(AssertionError):                                                                         # an EXPECT missing
            AD.adopt_lines(b, kr, ke[:-1])
        with self.assertRaises(AssertionError):                                                                         # a -M line as compile
            AD.adopt_lines(b, [kr[1]] + kr[1:], ke)
        with self.assertRaises(AssertionError):                                                                         # a second comment
            AD.adopt_lines('# x\n' + b, kr, ke)

    def test_rename(self):
        l = 'RUN /bin/cc -arch sparc -c a.c -o stage/P932k__L2_015__strcat.o'
        self.assertEqual(AD.rename([l], 'P932k__', 1, 0), ['RUN /bin/cc -arch sparc -c a.c -o stage/V935__L2_015__strcat.o'])
        with self.assertRaises(AssertionError):
            AD.rename([l], 'P932k__', 0, 0)

    def test_gates(self):
        g930 = {'a': dict(ok=True), 'sparc928': dict(ok=True)}
        g = dict(g930, sparc930=dict(ok=True))
        self.assertTrue(AD.gates_ok(g, g930))
        self.assertFalse(AD.gates_ok(dict(g, sparc930=dict(ok=False)), g930))
        self.assertFalse(AD.gates_ok(g930, g930))                                                                        # sparc930 missing
        self.assertFalse(AD.gates_ok(dict(g, extra=dict(ok=True)), g930))                                                 # a name more
        self.assertFalse(AD.gates_ok({k: v for k, v in g.items() if k != 'a'}, g930))                                      # a name less

    def test_readme(self):
        os.chdir(ROOT)
        before = ['x%d' % i for i in range(61)]
        sent = open(AD.README, encoding='utf-8').read().split('\n')[45]
        b45 = open('scratch/p935/README.md.before935', encoding='utf-8').read().split('\n')[45]
        tail = sent[len(b45):]
        self.assertEqual(hashlib.sha256(tail.encode('utf-8')).hexdigest(), AD.README_SENT_SHA)
        before[45] = 'old line'
        now = list(before); now[45] = 'old line' + tail
        self.assertTrue(AD.readme_ok(now, before))
        self.assertTrue(AD.readme_ok(now[:45] + [now[45] + ' later text'] + now[46:], before))                           # later sentences may follow
        self.assertFalse(AD.readme_ok(now[:45] + ['old line' + tail[:-1]] + now[46:], before))                               # the sentence cut short
        self.assertFalse(AD.readme_ok(now + ['extra'], before))                                                             # a line more
        self.assertFalse(AD.readme_ok(now[:45] + ['old line' + tail.replace('strcat', 'strcpy', 1)] + now[46:], before))     # the sentence changed
        self.assertFalse(AD.readme_ok(now[:45] + ['other' + tail] + now[46:], before))                                       # the old prefix changed

    def test_decisions(self):
        rows = ['| D239 | 사용자 확정 | x "v2 지역 char (Recommended)" y |', '| D240 | 사용자 확정 | "같은 경로 SPARC 덮어쓰기 (Recommended)" |',
                '| D242 | 사용자 확정 | "s01 로 SPARC 덮어쓰기 (Recommended)" |']
        self.assertTrue(AD.decision_ok(rows))
        self.assertFalse(AD.decision_ok(rows[:2]))
        self.assertFalse(AD.decision_ok(rows + rows[:1]))
        self.assertFalse(AD.decision_ok([rows[0].replace('사용자 확정', '제안')] + rows[1:]))
        self.assertFalse(AD.decision_ok([rows[0].replace('v2', 'v1')] + rows[1:]))
        os.chdir(ROOT)
        self.assertTrue(AD.decision_ok(open('02_plan/DECISIONS.md', encoding='utf-8').read().split('\n')))

    def test_accept(self):
        S = {k: True for k in AD.ACCEPT_KEYS}
        good = dict(supported=True, probe_file_equal=True, logs_equal_probe=True)
        U = {u[0]: dict(good) for u in L.UNITS}
        self.assertTrue(AD.accept(S, U))
        for k in AD.ACCEPT_KEYS:
            self.assertFalse(AD.accept(dict(S, **{k: False}), U), k)
        for f in good:
            self.assertFalse(AD.accept(S, dict(U, strcat=dict(good, **{f: False}))), f)                                     # equal judgement alone is not enough
        self.assertFalse(AD.accept(S, {k: v for k, v in U.items() if k != 'strncat'}))


if __name__ == '__main__':
    unittest.main(verbosity=2)
