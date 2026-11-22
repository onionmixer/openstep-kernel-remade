#!/usr/bin/env python3
"""synthetic test of the edit of m5_sparc_xdrmem.py (plan 849), on the 07 file."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_xdrmem as X


class T(unittest.TestCase):
    def test_edit(self):
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        src = open(os.path.join(here, '07_kernel', X.SRC), encoding='latin1').read()
        L = src.split('\n')
        for vid, inl in (('t01', X.INL_T01), ('t02', X.INL_T02)):
            n = X.edit(src, vid).split('\n')
            self.assertEqual(n, L[:79] + X.GETL_NEW + L[80:92] + X.PUTL_NEW + L[93:155] + inl + L[156:])
            self.assertEqual(n.count(X.CHK), 2)
            stripped = [l for l in n if X.M not in l]                 # marked lines removed
            self.assertEqual([l.lstrip('\t') for l in stripped], [l.lstrip('\t') for l in L if l != X.INL or vid == 't01'])
        with self.assertRaises(AssertionError):
            X.edit('\n'.join(L[:79] + L[80:]), 't01')

    def test_verdicts_850(self):                                 # plan 850: the plan 848 change is applied once, from its earlier verdict
        v = {'a': 'NOT_MATCH', 'b': 'NOT_MATCH'}
        self.assertEqual(X.verdicts_850(v, {'a': ['NOT_MATCH', 'OBJECT_MATCH']}), {'a': 'OBJECT_MATCH', 'b': 'NOT_MATCH'})
        self.assertEqual(v['a'], 'NOT_MATCH')                    # input untouched
        with self.assertRaises(AssertionError):                  # an already applied change is refused
            X.verdicts_850({'a': 'OBJECT_MATCH'}, {'a': ['NOT_MATCH', 'OBJECT_MATCH']})
        import m5_sparc_minimon as MM, json
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        cwd = os.getcwd()
        os.chdir(here)
        try:
            base = MM.verdicts_now()
            full = X.verdicts_850(base, json.load(open(X.SPECVN))['summary']['object_match']['changed'])
        finally:
            os.chdir(cwd)
        self.assertEqual(sum(1 for x in full.values() if x == 'OBJECT_MATCH') - sum(1 for x in base.values() if x == 'OBJECT_MATCH'), 1)   # leaving out plan 848 shows


if __name__ == '__main__':
    unittest.main()
