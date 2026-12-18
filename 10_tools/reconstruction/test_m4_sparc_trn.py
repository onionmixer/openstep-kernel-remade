#!/usr/bin/env python3
"""test_m4_sparc_trn.py -- plan 1018: tests of m4_sparc_trn.py (pure parts on the frozen p06 lines and the n01 text; negative cases; the
trm data and jump-table checks on a changed copy of the p06 object)."""
import sys, os, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_trn as N
import m4_sparc_trm as X

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


def frozen06():
    t = open(os.path.join(ROOT, '08_build/runs/tools', X.rid('06') + '.cmd')).read().split('\n')
    return [l for l in t if l.startswith('RUN ')], [l for l in t if l.startswith('EXPECT ')]


def good():
    return dict(status='supported', supported=True, code_equal_p06=True, logs_equal_p06=True, stderr_empty=True, cmd_status=['0', '0'],
                data=dict(ok=True), commons=[['_master_cpu', 8]], commons_external=True)


class T(unittest.TestCase):
    def setUp(self):
        os.chdir(ROOT)

    def test_code(self):
        a = '/* x\n y */\nint\tf(void)\n{\n\n  return (0); /* c */\n}\n'
        self.assertEqual(N.code(a), ['int f(void)', '{', 'return (0);', '}'])

    def test_source(self):
        self.assertTrue(N.sources_ok())
        s, p = open(N.SRC, encoding='ascii').read(), open(N.P06_SRC, encoding='utf-8').read()
        self.assertEqual(N.code(s), N.code(p))
        self.assertNotIn(X.MARK, s)
        self.assertNotIn('Plan 1011 probe', s)
        dw = open('01_resources/upstream/darwin01/kernel/machdep/i386/trap.c', encoding='ascii').read().split('\n')
        self.assertTrue(s.startswith('\n'.join(dw[:23]) + '\n'))                # the APSL notice, byte for byte
        self.assertEqual(s.count('\n'.join(dw[24:34]) + '\n'), 1)              # the NeXT 1992 notice
        self.assertEqual(s.count(' * Copyright (c) 1987, 1988 NeXT, Inc.\n'), 1)

    def test_lines(self):
        r6, e6 = frozen06()
        R, E = N.lines_from(r6, e6)
        self.assertEqual(E, ['EXPECT N1018n01__TR__trap.o'])
        self.assertEqual(R[0], r6[0])                                     # -M line unchanged
        self.assertEqual(R[1], r6[1].replace('stage/P1011p06__TR__trap.o', 'stage/N1018n01__TR__trap.o'))
        self.assertEqual(R[1].split()[-3:], ['src/src/machdep/sparc/trap.c', '-o', 'stage/N1018n01__TR__trap.o'])
        self.assertEqual(N.commands(), (R, E))

    def test_lines_negative(self):
        r6, e6 = frozen06()
        with self.assertRaises(AssertionError):
            N.lines_from(r6[:1], e6)
        with self.assertRaises(AssertionError):
            N.lines_from(r6[:2], e6[:1])                                  # the trap lines alone (the frozen file has six)
        with self.assertRaises(AssertionError):
            N.lines_from(r6, ['EXPECT x.o'] + e6[1:])
        bad = list(r6)
        bad[1] = bad[1].replace('-o stage/P1011p06__TR__trap.o', '-o stage/x.o')
        with self.assertRaises(AssertionError):
            N.lines_from(bad, e6)
        bad = list(r6)
        bad[0] = bad[0].replace('src/src/machdep/sparc/trap.c', 'src/src/machdep/sparc/trapx.c')
        with self.assertRaises(AssertionError):
            N.lines_from(bad, e6)
        bad = list(r6)
        bad[1] = bad[1].replace(' -c src/src/machdep/sparc/trap.c', ' -c src/src/machdep/sparc/other.c')
        with self.assertRaises(AssertionError):
            N.lines_from(bad, e6)

    def test_unit_ok(self):
        self.assertTrue(N.unit_ok(good()))
        for k, v in [('status', 'not supported'), ('supported', False), ('code_equal_p06', False), ('logs_equal_p06', False),
                     ('stderr_empty', False), ('cmd_status', ['0', '1']), ('data', dict(ok=False)), ('commons', []),
                     ('commons', [['_master_cpu', 4]]), ('commons', [['_master_cpu', 8], ['_x', 4]]), ('commons_external', False)]:
            u = good()
            u[k] = v
            self.assertFalse(N.unit_ok(u), k)

    def test_object_negative(self):
        """the trm checks fail on a changed data pointer relocation, a missing jump-table relocation and a nonzero byte change."""
        import copy, macho_obj
        p = os.path.join('08_build/runs', X.rid('06'), 'out', X.out('06', 'trap'))
        d = open(p, 'rb').read()
        ob = macho_obj.parse(d)
        self.assertEqual((X.jt_check(ob, 'trap')[0], len(X.spec('trap')['jt'])), (True, 46))
        o2 = copy.deepcopy(ob)
        tx = [x for x in o2['sections'] if x['sectname'] == '__text'][0]
        j0 = X.spec('trap')['jt'][0]
        tx['relocs'] = [r for r in tx['relocs'] if not (r['address'] == j0 and r['type'] == 0)]
        self.assertFalse(X.jt_check(o2, 'trap')[0])
        o3 = copy.deepcopy(ob)
        tx = [x for x in o3['sections'] if x['sectname'] == '__text'][0]
        tx['relocs'] = tx['relocs'] + [r for r in tx['relocs'] if r['address'] == j0 and r['type'] == 0]
        self.assertFalse(X.jt_check(o3, 'trap')[0])                       # a second relocation at a table word
        ds = [x for x in ob['sections'] if x['sectname'] == '__data'][0]
        db = d[ds['offset']:ds['offset'] + ds['size']]
        l1 = dict(byte_differences=0, refs_differ=0, refs_unverified=0, references=48)
        orig = bytearray(db + b'\0\0')
        self.assertTrue(X.data_check('trap', db, ds['relocs'], bytes(orig), l1)['ok'])
        self.assertFalse(X.data_check('trap', db, ds['relocs'][:-1], bytes(orig), dict(l1, references=47))['ok'])
        self.assertFalse(X.data_check('trap', db, ds['relocs'], bytes(orig), dict(l1, refs_differ=1))['ok'])
        self.assertFalse(X.data_check('trap', db[:4] + b'x' + db[5:], ds['relocs'], bytes(orig), l1)['ok'])
        self.assertFalse(X.data_check('trap', db, ds['relocs'], bytes(orig[:-1] + b'\1'), l1)['ok'])

    def test_verdict(self):
        S = dict(global_ok=True, run_ok=True, unit=good())
        self.assertTrue(N.verdict(S))
        for k in ('global_ok', 'run_ok'):
            S2 = dict(S)
            S2[k] = False
            self.assertFalse(N.verdict(S2), k)
        self.assertFalse(N.verdict(dict(global_ok=True, run_ok=True)))


if __name__ == '__main__':
    unittest.main()
