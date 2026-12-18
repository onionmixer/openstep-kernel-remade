#!/usr/bin/env python3
"""tests of plan 1020: notice1020.py, pre1020_tree.py, m4_sparc_dihs.py and stage_sparc.precheck_1020 (run in the real tree)."""
import sys, os, json, hashlib, unittest, tempfile, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
import notice1020 as N
import pre1020_tree as T
import m4_sparc_dihs as DS
import stage_sparc as S

H = lambda b: hashlib.sha256(b).hexdigest()


class Plan1020(unittest.TestCase):
    def setUp(self):
        self.cwd = os.getcwd()
        os.chdir(REPO)
        self.tab = json.load(open(T.TABLE))

    def tearDown(self):
        os.chdir(self.cwd)

    def test_texts(self):
        """every 07 file = the tool's text of the restored old text; same code tokens; the table turns it back."""
        self.assertEqual(set(self.tab['files']), set(N.PRE))
        for p, f in N.plan():
            new = open(p, 'rb').read()
            old = T.restore_text(new, self.tab['files'][p])
            self.assertTrue(H(old).startswith(N.PRE[p]))
            self.assertEqual(f(old.decode('latin1')).encode('latin1'), new, p)
            self.assertEqual(S.tokens(old.decode('latin1')), S.tokens(new.decode('latin1')), p)

    def test_notices_whole(self):
        for rel, roots, notices, new in N.HEAD:
            for q in roots:
                t = N.rd(q + rel)
                for x in notices:
                    self.assertEqual(t.count(N.lines(*x)), 1 if x[1:] != (1, 1) else t.count(N.lines(*x)), (q + rel, x))
                    self.assertIn(N.lines(*x), t)
                self.assertTrue(t.startswith(N.lines(*notices[0])))
        for rel, roots in N.ROOTS_MIXED.items():
            for q in roots:
                for a, b in N.MIXED[rel][2]:
                    self.assertIn(N.lines(N.MIXED[rel][1], a, b), N.rd(q + rel))

    def test_lines_refuses_code(self):
        self.assertRaises(AssertionError, N.lines, N.D + 'kern/mach_loader.c', 25, 40)
        self.assertRaises(AssertionError, N.lines, N.D + 'kern/mach_loader.c', 1, 22)

    def test_restore_refuses(self):
        p = N.K + 'src/kern/miniMon.c'
        b = open(p, 'rb').read()
        self.assertRaises(AssertionError, T.restore_text, b + b'\n', self.tab['files'][p])
        e = dict(self.tab['files'][p], start=self.tab['files'][p]['start'] + 1)
        self.assertRaises(AssertionError, T.restore_text, b, e)

    def test_provenance(self):
        t = open(T.PROV, encoding='utf-8').read()
        r = T.restore_provenance(t, self.tab['provenance'])
        self.assertNotIn(T.TAG, r)
        self.assertEqual(r.count('\n'), t.count('\n'))
        self.assertIn(T.DIHELP_C + '\t', r)
        rows = dict(self.tab['provenance'])
        del rows[T.DIHELP_C]
        self.assertRaises(AssertionError, T.restore_provenance, t, rows)
        m = open(T.MODS, encoding='utf-8').read()
        self.assertEqual(m.count('\n') - T.restore_modifications(m).count('\n'), 24)

    def test_dihelp(self):
        O = DS.P.OrigImg('sparc')
        self.assertTrue(DS.original_ok(O))
        w, tb = DS.original(O)
        t = DS.generate(w, tb)
        self.assertEqual(t, open(T.DIHELP_S).read())
        self.assertFalse(os.path.exists(T.DIHELP_C))
        self.assertNotIn('.word', t)
        bad = list(w)
        k = next(i for i, x in enumerate(w) if x >> 30 == 1)
        bad[k] = 0x40000000 | 0x2000                                   # a call to an unnamed place
        self.assertRaises(AssertionError, DS.generate, bad, tb)

    def test_precheck_1020(self):
        ent = {e[0]: tuple(e[:3]) for e in json.load(open('08_build/runs/tools/m3p1020-stage.manifest.json'))['files']}
        st = '08_build/runs/tools/m3p1020-stage'
        self.assertEqual(len(S.precheck_1020(st, ent)), 35)
        for k, v in ((DS.REL, None), ('src/kern/miniMon.c', ('src/kern/miniMon.c', '07_kernel/src/kern/miniMon.c', ent['src/kern/miniMon.c'][2])),
                     ('src/kern/miniMon.c', ('src/kern/miniMon.c', ent['src/kern/miniMon.c'][1], '0' * 64)), ('src/x.c', ('src/x.c', 'x', '0' * 64)),
                     ('src/machdep/sparc/trap.c', ('src/machdep/sparc/trap.c', 'x', '0' * 64))):
            e = dict(ent)
            if v is None:
                del e[k]
            else:
                e[k] = v
            self.assertRaises(AssertionError, S.precheck_1020, st, e)
        self.assertEqual(S.overlay_kind(DS.REL, False, 1018), 'skip')
        self.assertEqual(S.overlay_kind(DS.REL, False, 1020), 'sparc_c')

    def test_tree(self):
        d = tempfile.mkdtemp(dir=os.path.join(REPO, 'scratch'))
        try:
            o = T.make(os.path.join(d, 't'))
            for p, e in self.tab['files'].items():
                self.assertEqual(H(open(os.path.join(o, p), 'rb').read()), e['pre_sha256'])
            self.assertEqual(H(open(os.path.join(o, T.DIHELP_C), 'rb').read()), T.DIHELP_FROZEN[1])
            self.assertFalse(os.path.exists(os.path.join(o, T.DIHELP_S)) or os.path.islink(os.path.join(o, '10_tools/reconstruction')))
            self.assertRaises(AssertionError, T.make, o)
        finally:
            shutil.rmtree(d)


if __name__ == '__main__':
    unittest.main()
