#!/usr/bin/env python3
"""synthetic tests of the pure parts of m3_sparc_config_review.py (plan 816)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m3_sparc_config_review as R


class T(unittest.TestCase):
    def test_evidence(self):
        self.assertEqual(R.evidence_symbols('has _PCcreate/_PCresume; _clntkudp* and x._no; MASTER.i386'), (['_PCcreate', '_PCresume'], ['_clntkudp']))

    def test_strip_join(self):
        self.assertEqual(R.strip_join('/* a\nb */#if X \\\n && Y\nz'), [(1, ''), (2, '#if X   && Y'), (4, 'z')])

    def test_classify(self):
        self.assertEqual(R.classify_use('#if NEN > 0', 'NEN'), 'value_compare')
        self.assertEqual(R.classify_use('#if MACH_HOST', 'MACH_HOST'), 'value_use')
        self.assertEqual(R.classify_use('#if defined(QUOTA)', 'QUOTA'), 'defined_test')
        self.assertEqual(R.classify_use('#if defined(INET) && NETHER > 0', 'NETHER'), 'value_compare')
        self.assertEqual(R.classify_use('#ifdef GDB', 'GDB'), 'defined_test')
        self.assertEqual(R.classify_use('#define NEN 0', 'NEN'), 'define')
        self.assertEqual(R.classify_use('x = NPTY;', 'NPTY'), 'other')
        self.assertEqual(R.classify_use('#endif\tMACH_HOST', 'MACH_HOST'), 'label')

    def test_category(self):
        base = dict(override=None, x86_status='hypothesis', evidence_differs=[], evidence_exact=[1], evidence_prefix=[], direct_objects=[])
        self.assertEqual(R.category(dict(base)), 'same symbol presence: no direct test object')
        self.assertEqual(R.category(dict(base, direct_objects=[['a', 'OBJECT_MATCH']])), 'same symbol presence: direct test objects all OBJECT_MATCH')
        self.assertEqual(R.category(dict(base, direct_objects=[['a', 'NOT_MATCH']], evidence_exact=[])), 'no symbol evidence: direct test objects partly or all NOT_MATCH')
        self.assertEqual(R.category(dict(base, override='1')), 'override')
        self.assertEqual(R.category(dict(base, evidence_differs=['_x'])), 'evidence differs, not overridden')


if __name__ == '__main__':
    unittest.main()
