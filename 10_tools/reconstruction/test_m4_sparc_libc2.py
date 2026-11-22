#!/usr/bin/env python3
"""test_m4_sparc_libc2.py -- plan 933: synthetic tests of m4_sparc_libc2.py (expectations rebuilt here, negative cases)."""
import sys, os, unittest, re

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_libc2 as A
import m4_sparc_libc as L

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
M = '\t/* plan 933 (SPARC): the SPARC original narrows ch to char (sll/sra 24); authored from the bytes (D024) */'


def src(stem):
    os.chdir(ROOT)
    return open('07_kernel/src/machdep/i386/libc/%s.c' % stem, encoding='latin1').read()


def own(stem, vid):
    """the expected candidate, rebuilt by lines (not by the tool's replacements)."""
    L_ = src(stem).split('\n')
    if stem != 'memchr':
        i = [k for k, l in enumerate(L_) if l.startswith(('char *%s(' % stem, 'strrchr('))][0]
        assert L_[i + 1] == '{'
        if vid == 'v1':
            L_[i] = L_[i].replace('int ch)', 'char ch)') + M
        elif vid == 'v2':
            ins = ['    char c = ch;' + M] + ([''] if stem != 'strrchr' else [])
            L_ = L_[:i + 2] + ins + L_[i + 2:]
            L_ = [l.replace('if (str[0] == ch)', 'if (str[0] == c)') for l in L_]
        else:
            at = i + 2 + (1 if stem == 'strrchr' else 0)
            L_ = L_[:at] + ['    ch = (char) ch;' + M] + L_[at:]
        return '\n'.join(L_)
    i = [k for k, l in enumerate(L_) if l.startswith('void *memchr(')][0]
    head = 'void *memchr(const void *str, %s, unsigned long n)\t/* plan 933 (SPARC): the x86 asm body replaced; authored from the SPARC original bytes (D024) */' % (
        'char c' if vid == 'v1' else 'int sm')
    body = ['{', '    const char *p = str;'] + (['    char c = sm;'] if vid == 'v2' else []) + ['    int i = n;', ''] + (['    sm = (char) sm;'] if vid == 'v3' else []) + \
           ['    while (--i >= 0)', '\tif (*p++ == %s)' % ('sm' if vid == 'v3' else 'c'), '\t    return (void *) (p - 1);', '    return (void *) 0;', '}', '']
    return '\n'.join(L_[:i] + [head] + body)


class Tst(unittest.TestCase):
    def test_edit(self):
        for stem in A.STEMS:
            t0 = src(stem)
            for vid in A.VIDS:
                t = A.edit(stem, vid, t0)
                self.assertEqual(t, own(stem, vid), (stem, vid))
                self.assertEqual(t.count('plan 933 (SPARC)'), 1)
                self.assertEqual(t[:t.index('*/') + 2], t0[:t0.index('*/') + 2])                  # the notice block kept
                body = t[t.index('{', t.index('Bruce Martin')):]
                lines = [l.strip() for l in body.split('\n')]
                decl = [k for k, l in enumerate(lines) if re.match(r'(const )?(char|int)\b.*=.*;', l)]
                stmt = [k for k, l in enumerate(lines) if l.startswith(('ch = ', 'sm = ', 'do', 'while', 'if', 'return'))]
                self.assertTrue(not decl or not stmt or max(decl) < min(stmt), (stem, vid))        # C89: declarations first
            with self.assertRaises(AssertionError):
                A.edit(stem, 'v1', t0 + '\n')                                                    # 07 SHA
            with self.assertRaises(AssertionError):
                A.edit(stem, 'v4', t0)
        with self.assertRaises(AssertionError):
            A.edit('strcat', 'v1', src('strcat'))
        self.assertNotEqual(A.edit('strchr', 'v1', src('strchr')), A.edit('strchr', 'v3', src('strchr')))

    def test_text_words(self):
        ob = dict(sections=[dict(segname='__TEXT', sectname='__text', offset=4, size=8), dict(segname='__DATA', sectname='__data', offset=0, size=1)])
        self.assertEqual(A.text_words(ob, b'0123ABCDEFGH'), b'ABCDEFGH')
        self.assertIsNone(A.text_words(dict(sections=[]), b''))

    def test_commands(self):
        os.chdir(ROOT)
        kr, ke = L.commands('k')
        for vid in A.VIDS:
            runs, exps = A.commands(vid)
            self.assertEqual((len(runs), len(exps)), (8, 4))
            self.assertEqual([e.split()[1] for e in exps], ['P933%s__%s__%s.o' % (vid, u[1], u[0]) for u in A.UNITS])
            for i, u in enumerate(A.UNITS):
                k = [j for j, x in enumerate(L.UNITS) if x[0] == u[0]][0]
                self.assertEqual(runs[2 * i], kr[2 * k])                                          # the -M line unchanged
                self.assertEqual(runs[2 * i + 1].replace('P933%s__' % vid, 'P932k__'), kr[2 * k + 1])


if __name__ == '__main__':
    unittest.main(verbosity=2)
