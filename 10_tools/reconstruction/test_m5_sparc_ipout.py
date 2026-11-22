#!/usr/bin/env python3
"""synthetic test of the pure parts of m5_sparc_ipout.py (plan 889)."""
import os, sys, unittest, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_ipout as U


class T(unittest.TestCase):
    def setUp(self):
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
        self.m = open(os.path.join(here, U.MAIN), encoding='latin1').read()
        self.k = open(os.path.join(here, U.M68K), encoding='latin1').read()
        self.L = self.m.split('\n')
        self.K = self.k.split('\n')

    def test_edit(self):
        t, lmap = U.edit(self.m, self.k)
        n = t.split('\n')
        self.assertEqual(len(n) - 1, 1040)
        self.assertEqual(U.unedit(t), self.m)
        self.assertEqual(sorted(lmap), list(range(1, U.MAIN_LINES + 2)))
        self.assertTrue(all(n[lmap[i] - 1] == self.L[i - 1] for i in lmap))
        self.assertEqual(n[322:330], [U.MARKS[0]] + U.ARM + [U.MARKS[1]] + U.OLD + [U.MARKS[2]])
        self.assertEqual([lmap[x] for x in (322, 323, 324, 325, 384, 385)], [322, 328, 329, 331, 390, 391])   # around, the moved lines, the #else NeXT copy
        self.assertEqual(n[389:391], U.OLD)
        self.assertEqual([l for l in n if 'm68k' in l], [U.MARKS[0]])
        self.assertEqual([i + 1 for i, l in enumerate(n) if 'sparc' in l], [323])
        self.assertEqual(self.K[323:326], U.ARM)                                                      # the arm constant = the m68k overlay text

    def test_rejects(self):
        L, K = self.L, self.K
        J = '\n'.join
        for bad in (J(L[:322] + ['\tmhlen = sizeof(struct ip);'] + L[323:]),                         # 07 anchor changed (also the 07 SHA)
                    J(L[:322] + L[324:]),                                                           # the front pair missing
                    J(L[:10] + ['/* sparc */'] + L[11:]),                                           # an arch word
                    self.m + '\n',                                                                  # one more line
                    self.m[:-1]):                                                                   # no final newline
            with self.assertRaises(AssertionError):
                U.edit(bad, self.k)
        with self.assertRaises(AssertionError):                                                      # an edited text again
            U.edit(U.edit(self.m, self.k)[0], self.k)
        for i, new in ((324, '\toff = hlen; '), (322, '#if\tm68k\t/* plan 459 (m68k) begin: x */'), (100, L[99] + ' ')):   # arm, marker, outside an arm
            k = list(K); k[i] = new
            with self.assertRaises(AssertionError):
                U.edit(self.m, J(k))
        # the arm and marker checks do not rest on the SHA alone
        import m5_sparc_vmkern as VK
        k = list(K); k[324] = '\tmhlen = 20;'
        self.assertEqual(VK.strip_arms(J(k), 'm68k', U.M68K_TAG)[0], self.m)                         # dropping the arms hides an arm change ...
        t = U.edit(self.m, self.k)[0].split('\n')
        with self.assertRaises(AssertionError):                                                      # a stray #endif
            U.unedit(J(t + [U.MARKS[2]]))
        with self.assertRaises(AssertionError):                                                      # a marker without its #if
            U.unedit(J([l for l in t if l != U.MARKS[0]]))
        changed = J([('\toff = hlen ;' if l == '\toff = hlen;' else l) for l in t])                  # an arm line changed: unedit still gives 07,
        self.assertEqual(U.unedit(changed), self.m)                                                   # so the stage check compares the whole text
        self.assertNotEqual(changed, J(t))

    def test_symbol_gate(self):
        ctrl = [('_ip_output', 'SECT', '__text', True, 0), ('_c', 'COMMON', None, True, 8), ('_x', 'UNDF', None, True, 0)]
        good = list(ctrl)
        self.assertTrue(U.symbol_gate(ctrl, good)['ok'])

        def rep(i, x):
            g = list(good); g[i] = x; return g
        bads = [rep(0, ('_ip_output', 'SECT', '__text', False, 0)),                 # text binding
                good + [('_ip_output', 'SECT', '__text', True, 0)],                   # duplicate
                good + [('_l', 'SECT', '__text', False, 40)],                         # a local appears
                good + [('_d', 'SECT', '__data', True, 0)],                           # an external data symbol appears
                rep(1, ('_c', 'COMMON', None, True, 4)),                              # COMMON size
                rep(1, ('_c', 'COMMON', None, False, 8)),                             # COMMON binding
                good[:2],                                                             # an undefined missing
                rep(2, ('_x', 'UNDF', None, False, 0)),                               # undefined binding
                good + [('_y', 'UNDF', None, True, 0)],                               # another undefined
                good + [('_z', 'SECT', '__bss', True, 0)],                            # another section
                good + [('_a', 'ABS', None, True, 0)]]                                # another kind
        for b in bads:
            self.assertFalse(U.symbol_gate(ctrl, b)['ok'], b)

    def test_keys_and_distance(self):
        self.assertEqual(U.word_key(0x40000010, ('_f',)), ('call', ('_f',)))
        self.assertEqual(U.word_key(0x12800004, None), ('br', 2, 9, 0))                              # bne, target masked
        self.assertEqual(U.word_key(0x12800004, None), U.word_key(0x12800040, None))
        self.assertNotEqual(U.word_key(0x32800004, None), U.word_key(0x12800004, None))              # the annul bit counts
        self.assertEqual(U.word_key(0x9de3bf50, None), ('w', 0x9de3bf50))                            # other words as they are
        a = [('w', 1), ('w', 2), ('w', 3)]
        self.assertEqual(U.distance(a, a), 0)
        self.assertEqual(U.distance(a, [('w', 1), ('w', 9), ('w', 3)]), 2)                            # one replaced: 1 + 1
        self.assertEqual(U.distance(a, [('w', 1), ('w', 3)]), 1)                                      # one deleted
        self.assertEqual(U.distance(a, a + [('w', 4)]), 1)

    def test_edit890(self):                                     # plan 890
        L = self.L
        base = U.decl_conditions(L)
        texts = {}
        for v in U.V890:
            t = U.edit890(self.m, v)
            n = t.split('\n')
            texts[v] = t
            self.assertEqual(len(n) - 1, 1035 if v == 'h10' else 1034, v)
            self.assertEqual(n[len(n) - len(L) + 85:], L[85:], v)                                   # body after the declarations kept
            self.assertEqual(n[:65], L[:65], v)
            dc = U.decl_conditions(n)
            changed = {'h04': {'\tnetbuf_t nb;': '\tregister netbuf_t nb;', '\tchar *map;': '\tregister char *map;'}, 'h05': {'\tint mhlen;': '\tregister int mhlen;'},
                       'h06': {'\tint len, off, error = 0;': '\tint off, len, error = 0;'}}.get(v, {})
            want = sorted((changed.get(l, l), c) for l, c in base if not (v == 'h10' and l == '\tint len, off, error = 0;'))
            if v == 'h10':
                want = sorted(want + [('\tint len, error = 0;', ()), ('\tint off;', ())])
            self.assertEqual(sorted(dc), want, v)                                                     # each declaration under the same conditions
            inits = [l for l, c in dc if '=' in l]
            self.assertEqual(len(inits), 4, v)                                                       # hlen, ia, m, error keep their initialisers
            self.assertEqual(sum('error = 0' in l for l in inits), 1, v)
        self.assertEqual(len(set(texts.values())), 10)                                               # ten different texts
        self.assertEqual(U.edit890(self.m, 'h08').split('\n')[65], '\tregister int flags;')
        self.assertEqual(U.decl_conditions(U.edit890(self.m, 'h07').split('\n'))[-1], ('\tstruct ip_moptions *imo;', ('#ifdef\tMULTICAST',)))
        for bad in (self.m.replace('\tchar *map;', '\tchar *mapp;', 1), self.m + '\n', U.edit890(self.m, 'h01')):   # anchor, lines, an edited text
            with self.assertRaises(AssertionError):
                U.edit890(bad, 'h01')
        with self.assertRaises(AssertionError):
            U.edit890(self.m, 'h11')                                                                 # not a variant name

    def test_pairing_and_rank(self):
        self.assertTrue(U.pairing_ok('08_build/runs/tools/m5p890-h03-stage', 'm5p890-sparc-h03', 'h03'))
        self.assertTrue(U.pairing_ok('08_build/runs/tools/m5p890-h03-stage/', 'm5p890-sparc-h03', 'h03'))
        for args in (('08_build/runs/tools/m5p890-h04-stage', 'm5p890-sparc-h03', 'h03'), ('08_build/runs/tools/m5p890-h03-stage', 'm5p890-sparc-h04', 'h03'),
                     ('08_build/runs/tools/m5p890-h11-stage', 'm5p890-sparc-h11', 'h11')):
            self.assertFalse(U.pairing_ok(*args), args)
        row = lambda v, d, lb, g=True, s=False, st='compiled': dict(vid=v, status=st, gates_ok=g, supported=s, closeness=dict(D=d, Lb=lb))
        self.assertEqual(U.rank890([row('h01', 85, 28), row('h02', 85, 20)])['outcome'], 'stop: no variant below D 85; ask the user')   # Lb alone: stop
        r = U.rank890([row('h01', 85, 28), row('h02', 40, 28), row('h03', 40, 20), row('h04', 1, 0, g=False)])
        self.assertEqual(r['order'], [['h03', 40, 20], ['h02', 40, 28], ['h01', 85, 28]])                 # gate failures out, (D, Lb)
        self.assertTrue(r['outcome'].startswith('closer: plan the next attempt from h03'))
        self.assertEqual(U.rank890([row('h01', 85, 28, s=True)])['outcome'], 'supported')
        self.assertEqual(U.rank890([row('h01', 0, 0, s=True), row('h02', 0, 0, s=True)])['outcome'], 'several supported: ask the user')
        self.assertEqual(U.rank890([row('h01', 0, 0, g=False), dict(vid='h02', status='compile failed')])['outcome'],
                         'test not established (no variant passed the gates)')
        self.assertEqual(U.rank890([row('h01', 0, 0, g=True, s=False)])['outcome'], 'closer: plan the next attempt from h01 (after a user decision)')   # D 0 is not support

    def test_alias_call_key(self):
        class FakeO:                                                                                  # two names at one address give one key
            text = dict(index=1)
            img = type('I', (), {'o': dict(symbols=[dict(kind='SECT', stab=False, sect=1, value=0x100, name='_bzero'),
                                                    dict(kind='SECT', stab=False, sect=1, value=0x100, name='_blkclr'),
                                                    dict(kind='SECT', stab=False, sect=1, value=0x200, name='_other')])})()
        IN = U.image_names(FakeO())
        self.assertEqual(IN[0x100], ('_blkclr', '_bzero'))
        self.assertEqual(U.word_key(0x40000000, IN[0x100]), U.word_key(0x40000010, IN[0x100]))
        self.assertNotEqual(U.word_key(0x40000000, IN[0x100]), U.word_key(0x40000000, IN[0x200]))

    def test_edit891(self):                                     # plan 891: whole expected texts built here in 07 coordinates
        L = self.L
        s0, s1 = '((char *)&iph.ip_sum)[0]', '((char *)&iph.ip_sum)[1]'
        two = ['\t\tmap[10] = %s;' % s0, '\t\tmap[11] = %s;' % s1]
        body = {'k02': ['\t\t\tcp = map + 10;', '\t\t\tcp[0] = %s;' % s0, '\t\t\tcp[1] = %s;' % s1],
                'k03': ['\t\t\tcp = map + 10;', '\t\t\tmap = 0;', '\t\t\tcp[0] = %s;' % s0, '\t\t\tcp[1] = %s;' % s1],
                'k04': ['\t\t\tcp = map + 10;', '\t\t\tsp = (char *)&iph.ip_sum;', '\t\t\tcp[0] = sp[0];', '\t\t\tcp[1] = sp[1];'],
                'k05': ['\t\t\tcp = (char *)&mhip->ip_sum;', '\t\t\tcp[0] = %s;' % s0, '\t\t\tcp[1] = %s;' % s1],
                'k06': ['\t\t\tcp = map + 10;', '\t\t\t*cp++ = %s;' % s0, '\t\t\t*cp = %s;' % s1],
                'k09': ['\t\t\tmap[10] = %s;' % s0, '\t\t\tcp = map + 10;', '\t\t\tmap = (char *)&iph.ip_sum;', '\t\t\tcp[1] = map[1];'],
                'k10': ['\t\t\tmap[10] = %s;' % s0, '\t\t\tcp = map + 10;', '\t\t\tcp[1] = %s;' % s1]}
        lhead = ['\toff = hlen;', '\tmhlen = sizeof (struct ip);', '\tfor (off += len; off < ip->ip_len; off += len) {']
        def want(v):
            head = lhead if v in ('k07', 'k08') else L[322:324]
            if v in ('k01', 'k07'):
                mid = L[324:351] + two + L[367:]
            else:
                b_ = body['k02' if v == 'k08' else v]
                mid = L[324:360] + ['\t\t\tchar *cp, *sp;' if v == 'k04' else L[360], L[361]] + b_ + L[366:]
            return '\n'.join(L[:322] + head + mid)
        seen = set()
        for v in U.V891:
            t = U.edit891(self.m, v)
            self.assertEqual(t, want(v), v)
            seen.add(t)
            n = t.split('\n')
            self.assertEqual(len(n) - 1, U.LINES891[v])
            self.assertEqual(n[310:313], L[310:313])                                              # the first fragment kept
            self.assertEqual(sum(1 for i in range(len(n) - 1) if n[i:i + 2] == U.OLD), 1 if v in ('k07', 'k08') else 2, v)   # front loop head replaced or kept (+ the #else NeXT copy)
            self.assertEqual(n[-(len(L) - 383):-(len(L) - 385)], U.OLD, v)                         # the #else NeXT loop kept
        self.assertEqual(len(seen), 10)
        for bad in (self.m.replace('\t\t\tcp[1] = map[1];', '\t\t\tcp[1] = map [1];', 1), self.m + '\n', self.m[:-1], U.edit891(self.m, 'k02')):
            with self.assertRaises(AssertionError):
                U.edit891(bad, 'k01')
        with self.assertRaises(AssertionError):
            U.edit891(self.m, 'k11')

    def test_rank891(self):
        row = lambda v, d, lb, g=True, s=False, st='compiled': dict(vid=v, status=st, gates_ok=g, supported=s, closeness=dict(D=d, Lb=lb))
        self.assertEqual(U.rank891([row('k01', 0, 0, s=True)], False)['outcome'], 'stop: global gate false')          # global gate first
        self.assertEqual(U.rank891([row('k01', 85, 28), row('k02', 85, 10)], True)['outcome'], 'stop: no variant below D 85; ask the user')   # Lb alone
        self.assertEqual(U.rank891([dict(vid='k01', status='compile failed'), row('k02', 50, 28)], True)['order'], [['k02', 50, 28]])   # compile failure mixed in
        self.assertEqual(U.rank891([dict(vid='k01', status='compile failed'), row('k02', 1, 1, g=False)], True)['outcome'], 'test not established (no variant passed the gates)')
        r = U.rank891([row('k03', 40, 5), row('k02', 40, 5)], True)                                  # (D, Lb) tie: the name decides the representative only
        self.assertEqual(r['order'], [['k02', 40, 5], ['k03', 40, 5]])
        self.assertEqual(U.rank891([row('k01', 0, 0)], True)['outcome'], 'closer: plan the next attempt from k01 (after a user decision)')   # D 0 is not support
        self.assertEqual(U.rank891([row('k01', 0, 0, s=True)], True)['outcome'], 'supported')
        self.assertEqual(U.rank891([row('k01', 0, 0, s=True), row('k02', 0, 0, s=True)], True)['outcome'], 'several supported: ask the user')

    def test_manifest_entry(self):
        import tempfile, shutil
        d = tempfile.mkdtemp(dir=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'scratch'))
        try:
            p = os.path.join(d, 'output.manifest')
            with open(p, 'w') as f:
                f.write('ab 3 stage/x.o\n')
            self.assertEqual(U.manifest_entry(d, 'stage/x.o'), ('ab', 3))
            self.assertIsNone(U.manifest_entry(d, 'stage/y.o'))
            with open(p, 'a') as f:
                f.write('cd 4 stage/x.o\n')
            with self.assertRaises(AssertionError):                                                  # the same path twice
                U.manifest_entry(d, 'stage/x.o')
        finally:
            shutil.rmtree(d)


if __name__ == '__main__':
    unittest.main()
