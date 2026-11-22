#!/usr/bin/env python3
"""Synthetic tests of the plan 801 comparison rules (plan 801.2 step 5)."""
import os, sys, struct, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m2_sparc_libs as M

NOP = 0x01000000
RETL = 0x81c3e008


def call(pc, target):
    return 0x40000000 | (((target - pc) // 4) & 0x3fffffff)


def blob(ws):
    return b''.join(struct.pack('>I', w) for w in ws)


class Targets(unittest.TestCase):
    def test_call_target(self):
        self.assertEqual(M.call_target(call(0x1000, 0x2000), 0x1000), 0x2000)
        self.assertEqual(M.call_target(call(0x2000, 0x1000), 0x2000), 0x1000)          # negative displacement
        self.assertEqual(M.call_target(call(0xfffffffc, 0x8), 0xfffffffc), 0x8)        # 32-bit wrap
        self.assertTrue(M.is_call(call(0, 4)) and not M.is_call(NOP))

    def test_branch_target(self):
        ba_back = 0x10800000 | (-2 & 0x3fffff)
        self.assertEqual(M.branch_target(ba_back, 0x100), 0xf8)
        self.assertIsNone(M.branch_target(NOP, 0x100))                                 # sethi, op2 4
        self.assertIsNone(M.branch_target(RETL, 0x100))

    def test_outside_targets(self):
        b = blob([call(0x100, 0x200), 0x10800001, NOP])                                # call out, ba +4 inside
        self.assertEqual(M.outside_targets(b, 0x100), 1)


class Stubs(unittest.TestCase):
    STUB = dict(addr=0x5000, size=180, r1=2, r2=60)
    IND = [7, 7, 3, 4, M.INDIRECT_LOCAL | 4]
    NAMES = {3: '_a', 4: '_b'}

    def test_entries(self):
        self.assertEqual(M.stub_name(0x5000, self.STUB, self.IND, self.NAMES), '_a')
        self.assertEqual(M.stub_name(0x503c, self.STUB, self.IND, self.NAMES), '_b')

    def test_rejects(self):
        self.assertIsNone(M.stub_name(0x5004, self.STUB, self.IND, self.NAMES))        # not an entry boundary
        self.assertIsNone(M.stub_name(0x5078, self.STUB, self.IND, self.NAMES))        # LOCAL flag
        self.assertIsNone(M.stub_name(0x5078, self.STUB, self.IND[:4], self.NAMES))    # index out of the table
        self.assertIsNone(M.stub_name(0x50b4, self.STUB, self.IND, self.NAMES))        # outside the section
        abs_ind = [7, 7, M.INDIRECT_ABS | 3]
        self.assertIsNone(M.stub_name(0x5000, self.STUB, abs_ind, self.NAMES))
        self.assertIsNone(M.stub_name(0x5000, dict(self.STUB, r2=0), self.IND, self.NAMES))


class Classify(unittest.TestCase):
    PA, PB = 0x1000, 0x9000
    NA = {0x2000: {'_f'}, 0x3000: {'_g'}}
    NB = {0xa800: {'_f'}, 0xb000: {'_g'}, 0xb800: {'_g'}, 0xa000: {'_h'}}   # 0xa000: same displacement as _f, other name

    def cls(self, a, b):
        return M.classify(blob(a), blob(b), self.PA, self.PB, lambda t: self.NA.get(t, set()), lambda t: self.NB.get(t, set()))

    def test_equal(self):
        self.assertEqual(self.cls([NOP, RETL], [NOP, RETL]), ('EQUAL', '', True))

    def test_call_names(self):
        a = [call(self.PA, 0x2000), RETL]
        b = [call(self.PB, 0xa800), RETL]
        self.assertEqual(self.cls(a, b)[0], 'CALL_NAMES')

    def test_call_name_differs(self):
        a = [call(self.PA, 0x2000), RETL]
        b = [call(self.PB, 0xb000), RETL]
        self.assertEqual(self.cls(a, b)[:2], ('DIFFERS', 'call names at +0x0'))

    def test_unnamed_target(self):
        a = [call(self.PA, 0x2400), RETL]
        b = [call(self.PB, 0xa800), RETL]
        self.assertEqual(self.cls(a, b)[0], 'DIFFERS')

    def test_non_call_word(self):
        a = [call(self.PA, 0x2000), NOP]
        b = [call(self.PB, 0xa800), RETL]
        self.assertEqual(self.cls(a, b)[:2], ('DIFFERS', 'word at +0x4'))

    def test_length(self):
        self.assertEqual(self.cls([NOP], [NOP, NOP])[0], 'DIFFERS')

    def test_unchanged_call_other_target(self):
        # the same call word at different addresses reaches different code; EQUAL stays a byte fact, the flag says so
        w = call(self.PA, 0x2000)
        self.assertEqual(self.cls([w, RETL], [w, RETL]), ('EQUAL', '', False))
        a = [w, call(self.PA + 4, 0x3000)]
        b = [w, call(self.PB + 4, 0xb800)]
        self.assertEqual(self.cls(a, b)[:2], ('DIFFERS', 'unchanged call names'))

    def test_table_word_shaped_like_call(self):
        # a data word with op=1 whose "target" has no name on either side is not accepted as a call difference
        self.assertEqual(self.cls([0x40000001], [0x40000002])[0], 'DIFFERS')


class Misc(unittest.TestCase):
    def test_intervals(self):
        self.assertEqual(M.intervals([0x10, 0x10, 0x18, 0x20], 0x30), {0x10: 8, 0x18: 8, 0x20: 0x10})

    def test_find_all_overlaps(self):
        self.assertEqual(M.find_all(b'aaaa', b'aa'), [0, 1, 2])

    def test_ar_and_fat(self):
        body = b'abc'
        mem = b'#1/8            ' + b'0' * 32 + b'%-10d' % (8 + len(body)) + b'`\n' + b'x.o\0\0\0\0\0' + body + b'\n'
        self.assertEqual(M.ar_members(b'!<arch>\n' + mem), [('x.o', body)])
        fat = struct.pack('>II', 0xcafebabe, 1) + struct.pack('>iiIII', 14, 0, 28, 3, 0) + b'xyz'
        self.assertEqual(M.fat_slice(fat, 14), (b'xyz', 28, 3))


if __name__ == '__main__':
    unittest.main()
