#!/usr/bin/env python3
"""Tests of stage_current.py (plan 1102) on a small tree."""
import contextlib, io, json, os, shutil, sys, tempfile, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stage_current as S


class T(unittest.TestCase):
    def setUp(self):
        self.cwd = os.getcwd()
        self.t = tempfile.mkdtemp()
        os.chdir(self.t)
        self.put('07_kernel/src/a.c', 'a')
        self.put('07_kernel/src/b.c', 'b main')
        self.put('07_kernel/v183.34/common/src/b.c', 'b common')
        self.put('07_kernel/nextmach/mon/global.h', 'full')
        self.put('07_kernel/v183.34/m68k/src/mon/global.h', 'part')
        self.rows = []
        for p, o in (('src/a.c', '07_kernel/src/a.c'), ('src/b.c', '07_kernel/v183.34/common/src/b.c'),
                     ('src/mon/global.h', '07_kernel/nextmach/mon/global.h')):
            os.makedirs(os.path.dirname('st/' + p), exist_ok=True)
            shutil.copyfile(o, 'st/' + p)
            self.rows.append([p, o, S.sha(o)])
        self.put('st/sdk.h', 'sdk')
        self.rows.append(['sdk.h', 'real machine /x/sdk.h', S.sha('st/sdk.h')])
        self.man()

    def tearDown(self):
        os.chdir(self.cwd)
        shutil.rmtree(self.t)

    def put(self, p, text):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'w') as f:
            f.write(text)

    def man(self):
        with open('st.manifest.json', 'w') as f:
            json.dump(dict(files=self.rows), f)

    def run_(self, f, *a):
        o = io.StringIO()
        with contextlib.redirect_stdout(o):
            r = f(*a)
        return r, o.getvalue()

    def test_current(self):
        self.assertEqual(self.run_(S.check, 'm68k', 'st')[0], 0)

    def test_exception_is_only_for_m68k(self):
        self.put('07_kernel/v183.34/sparc/src/mon/global.h', 'part')
        r, o = self.run_(S.check, 'sparc', 'st')
        self.assertEqual(r, 1)
        self.assertIn('lookup order: src/mon/global.h', o)

    def test_older_text_and_refresh(self):
        self.put('07_kernel/src/a.c', 'a new')
        before = S.sha('st.manifest.json')
        r, o = self.run_(S.check, 'm68k', 'st')
        self.assertEqual((r, 'older than 07_kernel: src/a.c' in o), (1, True))
        self.assertEqual(self.run_(S.refresh, 'm68k', 'st', 'new')[0], 0)
        with open('new/src/a.c') as f:
            self.assertEqual(f.read(), 'a new')
        with open('st/src/a.c') as f:
            self.assertEqual(f.read(), 'a')
        self.assertEqual(S.sha('st.manifest.json'), before)
        with open('new.manifest.json') as f:
            self.assertEqual([x['path'] for x in json.load(f)['refreshed']['files']], ['src/a.c'])

    def test_wrong_overlay_is_not_refreshed(self):
        self.put('07_kernel/v183.34/m68k/src/a.c', 'a overlay')
        r, o = self.run_(S.check, 'm68k', 'st')
        self.assertEqual((r, 'wanted 07_kernel/v183.34/m68k/src/a.c' in o), (1, True))
        with self.assertRaises(SystemExit):
            self.run_(S.refresh, 'm68k', 'st', 'new')
        self.assertFalse(os.path.exists('new'))

    def test_disk_changed_extra_and_missing(self):
        self.put('st/sdk.h', 'other')
        self.put('st/extra.h', 'x')
        os.remove('st/src/b.c')
        r, o = self.run_(S.check, 'm68k', 'st')
        self.assertEqual((r, o.count('disk differs')), (1, 3))

    def test_origin_gone(self):
        os.remove('07_kernel/src/a.c')
        self.assertIn('origin is gone: src/a.c', self.run_(S.check, 'm68k', 'st')[1])

    def test_existing_target(self):
        os.mkdir('new')
        with self.assertRaises(SystemExit):
            self.run_(S.refresh, 'm68k', 'st', 'new')


if __name__ == '__main__':
    unittest.main()
