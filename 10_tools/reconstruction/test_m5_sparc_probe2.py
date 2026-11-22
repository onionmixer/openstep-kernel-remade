#!/usr/bin/env python3
"""synthetic tests of the pure parts of m5_sparc_probe2.py (plan 829)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe2 as Q
import m5_sparc_probe as P


class T(unittest.TestCase):
    def test_x86_verdict(self):
        self.assertEqual(Q.x86_verdict(True, True, 'NOT_MATCH', ['x: fail']), 'preserved')
        self.assertEqual(Q.x86_verdict(False, True, 'OBJECT_MATCH', []), 'kept')
        self.assertEqual(Q.x86_verdict(False, True, 'NOT_MATCH', ['__TEXT,__text: fail', '__TEXT,__text: 2 refs differ, 0 unverified']), 'conflict')
        self.assertEqual(Q.x86_verdict(False, False, 'NOT_MATCH', ['__TEXT,__text: unverified']), 'inconclusive')
        self.assertEqual(Q.x86_verdict(False, False, 'OBJECT_MATCH', ['odd']), 'inconclusive')

    def test_conclude(self):
        self.assertEqual(Q.conclude(True, 'preserved', 'preserved'), 'shared candidate')
        self.assertEqual(Q.conclude(True, 'kept', 'preserved'), 'shared candidate')
        self.assertEqual(Q.conclude(True, 'conflict', 'preserved'), 'SPARC only (x86 conflict)')
        self.assertEqual(Q.conclude(True, 'preserved', 'changed'), 'SPARC only (m68k changed)')
        self.assertEqual(Q.conclude(False, 'preserved', 'preserved'), 'not supported')

    def test_edits(self):
        t = '\n'.join(['x'] * 91 + P.OLD_VP + ['y'])
        n = P.apply_edits(t, [e for e in Q.VARIANTS['w01'][1] if e[1] == Q.VP], 'sparc').split('\n')
        self.assertEqual(n[91:100], Q.NM_VP)
        t68 = '\n'.join(['x'] * 91 + P.OLD_VP68 + ['y'])
        n68 = P.apply_edits(t68, [e for e in Q.VARIANTS['w02'][1] if e[1] == Q.VP], 'm68k').split('\n')
        self.assertEqual(n68[91:101], Q.VR_VP)
        iv = '\n'.join(['x'] * 182 + [Q.IV_OLD, 'z'])
        self.assertEqual(P.apply_edits(iv, Q.VARIANTS['w03'][1], 'sparc').split('\n')[182], Q.IV_NEW)
        iv68 = '\n'.join(['x'] * 183 + [Q.IV_OLD, 'z'])
        self.assertEqual(P.apply_edits(iv68, Q.VARIANTS['w03'][1], 'm68k').split('\n')[183], Q.IV_NEW)


if __name__ == '__main__':
    unittest.main()
