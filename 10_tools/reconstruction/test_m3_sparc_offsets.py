#!/usr/bin/env python3
"""synthetic tests of the pure parts of m3_sparc_offsets.py (plan 817)."""
import os, sys, struct, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m3_sparc_offsets as O


class T(unittest.TestCase):
    def test_probe_text(self):
        t = O.probe_text()
        self.assertIn('unsigned long kr_m3_offsets[] = {', t)
        self.assertEqual(t.count('KR_OFF(') + t.count('sizeof('), len(O.EXPECT) + 1)   # +1 for the macro definition
        self.assertIn('#import <machdep/sparc/thread.h>', t)

    def test_read_table(self):
        vals = list(range(len(O.EXPECT)))
        data = b'\0' * 8 + struct.pack('>%dI' % (len(vals) + 2), O.START, *vals, O.END)
        self.assertEqual(O.read_table(data, 8), vals)
        with self.assertRaises(AssertionError):
            O.read_table(data, 4)
        with self.assertRaises(AssertionError):
            O.read_table(data[:-4], 8)


if __name__ == '__main__':
    unittest.main()
