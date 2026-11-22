#!/usr/bin/env python3
"""synthetic tests of the pure parts of m3_sparc_generated.py (plan 812)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m3_sparc_generated as G


class T(unittest.TestCase):
    def test_sparc_line(self):
        self.assertEqual(G.sparc_line('RUN /usr/bin/mig -typed -newipc -arch i386 -Isrc/x a.defs'),
                         'RUN /usr/bin/mig -typed -newipc -arch sparc -Isrc/x a.defs')
        self.assertEqual(G.sparc_line('RUNIN src/nextdev/kernserv /usr/bin/mig -arch i386 -I@R/src/generated k.defs'),
                         'RUNIN src/nextdev/kernserv /usr/bin/mig -arch sparc -I@R/src/generated k.defs')
        for bad in ('RUN /usr/bin/mig a.defs', 'RUN /usr/bin/mig -arch i386 -arch i386 a.defs', 'EXPECT a.c',
                    'RUN /usr/bin/mig -arch i386 src/i386/a.defs'):
            with self.assertRaises(AssertionError):
                G.sparc_line(bad)

    def test_cmd_text(self):
        L = ['# head with -arch i386 in a comment', 'RUN /usr/bin/mig -arch i386 a.defs', '', 'EXPECT a.c']
        out, n = G.cmd_text(L, 'r')
        self.assertEqual(n, 1)
        self.assertEqual(out[1:], ['RUN /usr/bin/mig -arch sparc a.defs', '', 'EXPECT a.c'])
        self.assertTrue(out[0].startswith('# m3p812'))
        with self.assertRaises(AssertionError):
            G.cmd_text(['FOO x'], 'r')

    def test_k07_table(self):
        self.assertEqual(len(G.K07), 29)
        self.assertEqual(len({k[0] for k in G.K07}), 29)
        self.assertEqual([k[0] for k in G.K07 if k[3]], ['07_kernel/src/driverkit/libDriver/audioReplyUser.c'])
        self.assertEqual(set(G.NEW), set(G.RUNS))


if __name__ == '__main__':
    unittest.main()
