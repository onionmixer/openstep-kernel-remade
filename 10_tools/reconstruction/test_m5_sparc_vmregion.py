#!/usr/bin/env python3
"""synthetic tests of the edits of m5_sparc_vmregion.py (plan 833)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_vmregion as V
import m5_sparc_probe as P


class T(unittest.TestCase):
    def test_edits(self):
        L = ['x'] * 115 + V.EXT + ['y', 'z'] + V.ASRT + ['w'] * 18 + V.RET + ['}']
        n = P.apply_edits('\n'.join(L), V.EDITS, 'sparc').split('\n')
        self.assertEqual(n[115:119], V.EXT + ['\textern boolean_t\tpmap_initialized;' + V.M, '\textern vm_offset_t\tecontig;' + V.M])
        self.assertEqual(n[121:124], V.ASRT + ['\tif (pmap_initialized)' + V.M, '\t\tpanic("vm_mem_alloc_from_regions: pmap_initialized");' + V.M])
        self.assertEqual(n[-2], V.RET[0])
        self.assertEqual(sum(1 for l in n if V.M in l), 10)
        self.assertEqual(len(n), len(L) + 10)


if __name__ == '__main__':
    unittest.main()
