#!/usr/bin/env python3
"""tests of m6_sparc_set.py (plan 1058): the units of plans 1054 and 1056 judged again give the recorded status."""
import os, sys, json, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m6_sparc_set as T

SPEC = '10_tools/reconstruction/m6_sparc_specs/1058-p01.json'
REC = '09_validation/reconstruction/'


class Set(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(T.ROOT)
        cls.ctx = T.context()

    def again(self, rec, run, stage, units, obj, var=None):
        img, o, g, recs, rows = self.ctx
        r = json.load(open(REC + rec))
        man = {e[0]: e[2] for e in json.load(open(stage + '.manifest.json'))['files']}
        for n, (k, name, row, kind) in enumerate(units):
            u = dict(name=name, row=row, kind=kind, module=None if kind == 'plain' else 'Kernel/%s.m' % name)
            x = T.judge(img, o, g, recs, rows, man, run, u, obj % k, 2 * n, ('src/src/driverkit/libDriver', '', '', '', 'Kernel/%s.m' % name))
            w = r['units'][k]
            self.assertEqual(x['status'], w['status'], k)
            for f in ('object_sha256', 'deps', 'placements', 'sizes', 'l1', 'module', 'undefined', 'commons', 'zero_fill', 'row'):
                self.assertEqual(x[f], w[f], (k, f))

    def test_plan_1054(self):
        self.again('m6-sparc-g2-1054-20261222.json', 'm6p1054-sparc-p05', '08_build/runs/tools/m6p1054-p05-stage',
                   [('generalFuncsPrivate', 'generalFuncsPrivate', 'sparc-417', 'objc0'), ('IOBufDevice', 'IOBufDevice', 'sparc-418', 'objc'), ('IONetwork', 'IONetwork', 'sparc-419', 'objc'),
                    ('IONetbufQueue', 'IONetbufQueue', 'sparc-420', 'objc'), ('devswAndVfssw', 'devswAndVfssw', 'sparc-421', 'plain')], 'P1054p05__%s.o')

    def test_plan_1056(self):
        self.again('m6-sparc-g3-1056-20261222.json', 'm6p1056-sparc-p01', '08_build/runs/tools/m6p1056-p01-stage',
                   [('IOTokenRing', 'IOTokenRing', 'sparc-426', 'objc'), ('SCSIDiskThread_pub', 'SCSIDiskThread', 'sparc-431', 'objccat'), ('SCSIDiskThread_prv', 'SCSIDiskThread', 'sparc-431', 'objccat')], 'P1056p01__%s.o')

    def test_warnings(self):
        img, o, g, recs, rows = self.ctx
        s = T.load(SPEC)
        man = {e[0]: e[2] for e in T.manifest(s)['files']}
        u = [u for u in s['units'] if u['name'] == 'EventDriver'][0]
        j = lambda u: T.judge(img, o, g, recs, rows, man, T.rid(s), u, T.out(s, u), 2, T.lines(s)[1])
        self.assertEqual(j(u)['checks'], [])
        for w in ([], u['warnings'][:-1], u['warnings'] + ['x']):
            self.assertEqual(j(dict(u, warnings=w))['checks'], ['stderr'])

    def test_spec(self):
        s = T.load(SPEC)
        r, e = T.flat(s)
        self.assertEqual((len(r), len(e)), (10, 5))
        self.assertTrue(all(' -arch sparc ' in x and 'i386' not in x and x.startswith('RUNIN src/src/driverkit/libDriver ') for x in r))
        self.assertEqual(len(T.manifest(s)['files']), 984 + 15)
        t = dict(s, units=[dict(s['units'][0], first_I=['a', 'b'])])
        self.assertIn(' -I@R/src/a -I@R/src/b -I@R/src/generated ', T.lines(t)[0][1])

    def test_row_range(self):
        rows = {'sparc-1': (0, 8, 0), 'sparc-2': (8, 16, 8), 'sparc-3': (16, 24, 16), 'sparc-4': (20, 28, 24)}
        self.assertEqual(T.row_range(rows, dict(row='sparc-3')), (16, 24, 16))
        self.assertEqual(T.row_range(rows, dict(row='sparc-3', row_from='sparc-1')), (0, 24, 0))
        with self.assertRaises(AssertionError):
            T.row_range(rows, dict(row='sparc-4', row_from='sparc-3'))

    def test_out(self):
        s = T.load('10_tools/reconstruction/m6_sparc_specs/1061-p02.json')
        self.assertEqual([T.out(s, u) for u in s['units']][:2], ['P1061p02__HashTable_class.o', 'P1061p02__List.o'])
        with self.assertRaises(AssertionError):                                                          # HashTable.o and hashtable.o
            T.load('10_tools/reconstruction/m6_sparc_specs/1061-p01.json')

    def test_swap_and_absolute(self):
        s = T.load('10_tools/reconstruction/m6_sparc_specs/1063-p04.json')
        L = [x for x in T.lines(s) if 'KernLock.m' in x[2]][0]
        self.assertTrue(L[2].startswith('RUN /bin/cc -arch sparc ') and ' -O2 ' in L[2] and ' -O3 ' not in L[2] and '@ABS' not in L[2])
        self.assertTrue(L[2].endswith(' -c src/src/driverkit/KernLock.m -o stage/P1063p04__KernLock.o'))
        s['units'][0]['swap'] = {'-O9': '-O2'}
        with self.assertRaises(AssertionError):
            T.lines(s)

    def test_like(self):
        s = T.load('10_tools/reconstruction/m6_sparc_specs/1064-p01.json')
        L = [x for x in T.lines(s) if x[4] == 'sparc/IOSPARCDirectDevice.m'][0]
        self.assertEqual(L[0], 'src/src/driverkit/libDriver')
        self.assertTrue(' -O3 ' in L[2] and L[2].endswith(' -c sparc/IOSPARCDirectDevice.m -o @R/stage/P1064p01__IOSPARCDirectDevice.o'))
        s['units'][1]['name'] = 'IODisk'                                # a unit with its own x86 row must not borrow one
        with self.assertRaises(AssertionError):
            T.lines(s)

    def test_like_c(self):
        s = T.load('10_tools/reconstruction/m6_sparc_specs/1070-p06.json')     # plan 1070: a C unit without an x86 row
        x, = T.lines(s)
        self.assertTrue(x[2].endswith(' -c src/src/driverkit/libDriver/sparc/sparcfb.c -o stage/P1070p06__sparcfb.o') and ' -O3 ' in x[2])
        self.assertNotIn('EventServer', x[1] + x[2])
        self.assertNotIn('i386', x[2])

    def test_abs(self):                                                          # plan 1072: the absolute module path through ABSROOT sparc
        s = T.load('10_tools/reconstruction/m6_sparc_specs/1072-p01.json')
        L = T.lines(s)
        self.assertEqual(len(L), 23)
        for u, x in zip(s['units'], L):
            c = ' -c @ABS/%s -o stage/%s' % (u['module'][len(T.abs_path()):], T.out(s, u))
            self.assertTrue(x[2].endswith(c) and x[1].endswith(' -M ' + x[4]) and ' -O2 ' in x[2] and 'i386' not in x[2] and x[0] is None)
            t = dict(s, units=[{k: v for k, v in u.items() if k != 'abs'}])
            self.assertEqual(T.lines(t)[0][2], x[2].replace('@ABS/', 'src/src/'))          # without the key the line of the earlier probes
        with self.assertRaises(AssertionError):
            T.lines(dict(s, units=[dict(s['units'][0], module=s['units'][1]['module'])]))
        a, pre = T.abs_path(), T.NDRV + T.R + 'x/src/'
        text = 'k.o: %sdriverkit/k.m %sdriverkit/k.h src/driverkit/k.h %sq.h /usr/z.h\n' % (a, a, pre)
        self.assertEqual(T.deps('x', None, text, True), (['k.o:'], ['src/driverkit/k.m', 'src/driverkit/k.h', 'driverkit/k.h', 'q.h', '?/usr/z.h']))
        self.assertEqual(T.deps('x', None, text)[1][0], '?' + a + 'driverkit/k.m')

    def test_copy(self):                                                         # plan 1078: a section of an accepted object once more, placed by the open range
        import shutil, struct, macho_obj
        img, o, g, recs, rows = self.ctx
        s = T.load('10_tools/reconstruction/m6_sparc_specs/1078-p01.json')
        man, L_, u = T.stage_check(s), T.lines(s), s['units'][0]
        J = lambda run=T.rid(s), **k: T.judge(img, o, g, recs, rows, man, run, dict(u, **k), T.out(s, u), 0, L_[0])
        self.assertTrue(L_[0][0] is None and L_[0][2].startswith('RUN /bin/cc -arch sparc ') and L_[0][2].endswith(' -c src/src/bsd/dev/sparc/PCKeymap.c -o stage/' + T.out(s, u)))
        x = J()
        self.assertEqual((x['status'], x['placements'], x['content_at'], x['before'], x['after']), ('OBJECT_MATCH (copy, place by the open range)', {'__TEXT,__const': '0xf00f9218'}, ['0xf00f8e90', '0xf00f9218'], 4, 6))
        for k, why in ((dict(place_by='content'), 'content: 2 places'), (dict(place_by='symbol'), 'no place'), (dict(copy_of=['0xf00f8e90', '0xf00f91ec']), 'not the copy'), (dict(copy_of=['0xf00f8e8c', '0xf00f91e6']), 'not the copy'),
                       (dict(copy_of=['0xf00f9218', '0xf00f9572']), 'not the copy'), (dict(hole=['0xf00f9210', '0xf00f9578']), 'not the hole'), (dict(hole=['0xf00f9214', '0xf00f957c']), 'not the hole'),
                       (dict(hole=['0xf00f921c', '0xf00f9578']), 'content: 0 places')):
            x = J(**k)
            self.assertTrue(x['status'] == 'not supported' and why in x['checks'], (k, x['checks']))
        new = 'm6p1078-sparc-test-copy'
        self.assertFalse(os.path.exists(T.R + new))
        for change in ('byte', 'longer', 'shorter'):                             # one byte; the zeros after the table taken into the section; the last byte left out
            os.makedirs(T.R + new + '/out')
            try:
                os.symlink(os.path.join(T.ROOT, T.R, T.rid(s), 'out/_log'), T.R + new + '/out/_log')
                b = bytearray(open(T.R + T.rid(s) + '/out/' + T.out(s, u), 'rb').read())
                q = [z for z in macho_obj.parse(bytes(b))['sections'] if z['sectname'] == '__const'][0]
                h = b.index(b'__const\0')                                       # the section header: its size is 36 bytes on
                self.assertEqual(struct.unpack('>I', b[h + 36:h + 40])[0], 858)
                if change == 'byte':
                    b[q['offset'] + 100] ^= 1
                else:
                    if change == 'longer':
                        self.assertEqual(bytes(b[q['offset'] + 858:q['offset'] + 860]), b'\0\0')
                    b[h + 36:h + 40] = struct.pack('>I', 860 if change == 'longer' else 857)
                with open(T.R + new + '/out/' + T.out(s, u), 'wb') as f:
                    f.write(b)
                x = J(new)
                self.assertTrue(x['status'] == 'not supported' and 'not the copy' in x['checks'], (change, x['checks']))
            finally:
                shutil.rmtree(T.R + new)

    def test_data(self):                                                         # plan 1075: objects without text; each case is a changed copy of an object, a unit or the log
        import shutil
        img, o, g, recs, rows = self.ctx
        s = T.load('10_tools/reconstruction/m6_sparc_specs/1075-p01.json')
        man, L_ = T.stage_check(s), T.lines(s)
        U = {u['name']: (n, u) for n, u in enumerate(s['units'])}
        J = lambda name, run=T.rid(s), **k: T.judge(img, o, g, recs, rows, man, run, dict(U[name][1], **k), T.out(s, U[name][1]), 2 * U[name][0], L_[U[name][0]])
        self.assertEqual([J(n)['status'] for n in ('SCSIGlobals', 'libDriver_dma', 'libDriver_vers')],
                         ['OBJECT_MATCH', 'OBJECT_MATCH, COMMON allocation unverified', 'OBJECT_MATCH (place by content)'])
        self.assertEqual((J('SCSIGlobals')['strings'], J('objc_vers')['before'], J('objc_vers')['after']), (49, 4, 2))
        for name, k, why in (('SCSIGlobals', dict(hole=['0xf012ecf8', '0xf012eea8']), 'not the hole'), ('SCSIGlobals', dict(hole=['0xf012ed00', '0xf012eeb0']), 'not the hole'),
                             ('objc_vers', dict(hole=['0xf00fa390', '0xf00fa43c']), None), ('objc_vers', dict(place_by='content'), 'content: 1 places'),
                             ('libDriver_vers', dict(place_by='symbol'), 'no place'), ('SCSIGlobals', dict(section='__TEXT,__const'), 'sections'), ('SCSIGlobals', dict(warnings=['x']), 'stderr')):
            x = J(name, **k)
            self.assertEqual((x['status'] == 'not supported', x['checks'] == [] if why is None else why in x['checks']), (why is not None, True), (name, k, x['checks']))
        new = 'm6p1075-sparc-test-data'
        self.assertFalse(os.path.exists(T.R + new))
        import macho_obj
        for name, sect, off, byte, why in (('SCSIGlobals', '__data', 3, 9, 'l1'), ('SCSIGlobals', '__cstring', 0, 88, 'l1'), ('SCSIGlobals', '__cstring', 24, 0, 'strings without a pointer'),
                                           ('libDriver_vers', '__const', 5, 88, 'content: 0 places'), ('objc_vers', '__const', 169, 1, 'l1')):
            os.makedirs(T.R + new + '/out')
            try:
                os.symlink(os.path.join(T.ROOT, T.R, T.rid(s), 'out/_log'), T.R + new + '/out/_log')
                p = T.R + new + '/out/' + T.out(s, U[name][1])
                shutil.copyfile(T.R + T.rid(s) + '/out/' + T.out(s, U[name][1]), p)
                b = bytearray(open(p, 'rb').read())
                q = [z for z in macho_obj.parse(bytes(b))['sections'] if z['sectname'] == sect][0]
                b[q['offset'] + off] = byte
                open(p, 'wb').write(b)
                x = J(name, new)
                self.assertTrue(x['status'] == 'not supported' and any(c.startswith(why) for c in x['checks']), (name, sect, off, x['checks']))
            finally:
                shutil.rmtree(T.R + new)

    def test_asm(self):                                                          # plan 1076: an assembly unit with literals; each case is a changed copy of the object or the unit
        import shutil
        import macho_obj
        img, o, g, recs, rows = self.ctx
        s = T.load('10_tools/reconstruction/m6_sparc_specs/1076-p01.json')
        man, L_ = T.stage_check(s), T.lines(s)
        U = {u['name']: (n, u) for n, u in enumerate(s['units'])}
        J = lambda name, run=T.rid(s), **k: T.judge(img, o, g, recs, rows, man, run, dict(U[name][1], **k), T.out(s, U[name][1]), 2 * U[name][0], L_[U[name][0]])
        self.assertEqual([J(n)['status'] for n in ('memcpy', 'objc_msg')], ['OBJECT_MATCH'] * 2)
        for k, why in ((dict(kind='plain'), 'unexpected ObjC section'), (dict(row='sparc-474'), 'asm: text does not fill the row'), (dict(row_from='sparc-474'), 'asm: text does not fill the row'),
                       (dict(deps_with=['x']), 'deps: without x')):
            x = J('objc_msg', **k)
            self.assertTrue(x['status'] == 'not supported' and why in x['checks'], (k, x['checks']))
        new = 'm6p1076-sparc-test-asm'
        self.assertFalse(os.path.exists(T.R + new))
        good = open(T.R + T.rid(s) + '/out/' + T.out(s, U['objc_msg'][1]), 'rb').read()
        ss = {z['sectname']: z for z in macho_obj.parse(good)['sections']}
        head = lambda n: good.index(n.encode().ljust(16, b'\0'))                  # the section header; its size is 36 bytes after the name
        refs = [r for r in ss['__message_refs']['relocs']]
        self.assertEqual(len(refs), 1)
        rel = int.from_bytes(good[head('__message_refs') + 48:head('__message_refs') + 52], 'big')
        for at, new_bytes, why in ((ss['__text']['offset'] + 883, b'\1', 'l1'), (ss['__meth_var_names']['offset'], b'F', 'l1'), (ss['__cstring']['offset'], b'd', 'l1'),
                                   (ss['__cstring']['offset'] + 8, b'\0', 'asm: strings without a reference __TEXT,__cstring'),
                                   (head('__text') + 36, (880).to_bytes(4, 'big'), 'asm: text does not fill the row'),
                                   (rel + 7, bytes([good[rel + 7] ^ 0x20]), 'asm: pointer slots')):          # another length of the relocation
            os.makedirs(T.R + new + '/out')
            try:
                os.symlink(os.path.join(T.ROOT, T.R, T.rid(s), 'out/_log'), T.R + new + '/out/_log')
                b = bytearray(good)
                b[at:at + len(new_bytes)] = new_bytes
                open(T.R + new + '/out/' + T.out(s, U['objc_msg'][1]), 'wb').write(b)
                x = J('objc_msg', new)
                self.assertTrue(x['status'] == 'not supported' and any(c.startswith(why) for c in x['checks'] + x['reasons']), (at, why, x['checks'], x['reasons']))
            finally:
                shutil.rmtree(T.R + new)

    def test_asm_data(self):                                                     # plan 1085: an assembly unit with data and bss; each case is a changed range or a changed copy of the object
        import shutil
        import macho_obj
        img, o, g, recs, rows = self.ctx
        s = T.load('10_tools/reconstruction/m6_sparc_specs/1085-p01.json')
        man, L_ = T.stage_check(s), T.lines(s)
        U = {u['name']: (n, u) for n, u in enumerate(s['units'])}
        def J(name, run=T.rid(s), without=(), **k):
            u = {x: y for x, y in dict(U[name][1], **k).items() if x not in without}
            return T.judge(img, o, g, recs, rows, man, run, u, T.out(s, U[name][1]), 2 * U[name][0], L_[U[name][0]])
        self.assertEqual([J(n)['status'] for n in ('sparc_locore', 'midasm')], ['text+data supported, bss unverified', 'OBJECT_MATCH'])
        for name, k, why in (('midasm', dict(without=('data',)), 'asm: sections'), ('sparc_locore', dict(without=('bss',)), 'asm: sections'), ('midasm', dict(bss=['0xf012f1f8', '0xf012f1fc']), 'asm: sections'),
                             ('midasm', dict(data=['0xf01128a0', '0xf0112910']), 'asm: not the open range __DATA,__data'), ('midasm', dict(data=['0xf01128b1', '0xf0112918']), 'asm: not the open range __DATA,__data'),
                             ('sparc_locore', dict(bss=['0xf012f1f8', '0xf012f1fd']), 'asm: not the open range __DATA,__bss')):
            x = J(name, **k)
            self.assertTrue(x['status'] == 'not supported' and why in x['checks'], (name, k, x['checks']))
        new = 'm6p1085-sparc-test-asm'
        self.assertFalse(os.path.exists(T.R + new))
        for name, sect, cases in (('midasm', '__data', ((16, 1, 'l1'), (3, 1, 'l1'), (28, 1, 'l1'), ('r', 0x80, 'asm: relocation kind'), ('n', None, 'asm: names of __DATA,__data'))),
                                  ('sparc_locore', '__data', ((0xc2e8 + 3, 4, 'l1'), (0xc368, 1, 'l1'), (0, 1, 'l1'))), ('sparc_locore', '__bss', (('z', 3, 'asm: not the open range __DATA,__bss'),))):
            good = open(T.R + T.rid(s) + '/out/' + T.out(s, U[name][1]), 'rb').read()
            z = [q for q in macho_obj.parse(good)['sections'] if q['sectname'] == sect][0]
            h = good.index(sect.encode().ljust(16, b'\0'))                         # the section header: size at 36, relocation offset at 48
            for at, x, why in cases:
                b = bytearray(good)
                if at == 'r':
                    b[int.from_bytes(good[h + 48:h + 52], 'big') + 7] ^= x                  # the pcrel bit
                elif at == 'n':
                    i = good.index(b'\0_fpu_version\0')
                    b[i + 1:i + 13] = b'_fpu_simulat'[:12]
                elif at == 'z':
                    b[h + 36:h + 40] = x.to_bytes(4, 'big')
                else:
                    b[z['offset'] + at] ^= x
                os.makedirs(T.R + new + '/out')
                try:
                    os.symlink(os.path.join(T.ROOT, T.R, T.rid(s), 'out/_log'), T.R + new + '/out/_log')
                    open(T.R + new + '/out/' + T.out(s, U[name][1]), 'wb').write(b)
                    r = J(name, new)
                    self.assertTrue(r['status'] == 'not supported' and any(c.startswith(why) for c in r['checks'] + r['reasons']), (name, at, why, r['checks'], r['reasons']))
                finally:
                    shutil.rmtree(T.R + new)

    def test_source(self):
        s = T.load('10_tools/reconstruction/m6_sparc_specs/1065-p02.json')
        L = T.lines(s)
        self.assertTrue(all(' -c src/src/bsd/dev/sparc/%s.m -o ' % u['name'] in x[2] and x[4] in x[1] and 'i386' not in x[2] for u, x in zip(s['units'], L)))
        s['units'][0]['source'] = 'src/src/bsd/dev/sparc/PCPointer.m'     # another file name is not the same unit
        with self.assertRaises(AssertionError):
            T.lines(s)

    def test_like_directory(self):
        s = T.load('10_tools/reconstruction/m6_sparc_specs/1066-p04.json')     # the x86 line names its source with a directory
        for u, x in zip(s['units'], T.lines(s)):
            self.assertEqual(x[2].count(' -c src/src/driverkit/sparc/%s.m -o stage/P1066p04__%s.o' % (u['name'], u['name'])), 1)
            self.assertNotIn('i386', x[2])

    def test_open_rows(self):
        rows = {'a': (0x100, 0x200, 0x100), 'b': (0x180, 0x300, 0x200), 'c': (0x300, 0x400, 0x300)}
        u = dict(row='c', row_from='a', open_rows=['b'])
        self.assertEqual(T.row_range(rows, u), (0x100, 0x400, 0x100))
        bad = [(rows, dict(u, open_rows=[])), (rows, dict(u, open_rows=['c']))] + [(dict(rows, b=b), u) for b in ((0x180, 0x300, 0x204), (0x100, 0x300, 0x200), (0x204, 0x300, 0x200))]
        for r, x in bad:
            with self.assertRaises(AssertionError):
                T.row_range(r, x)

    def test_start(self):
        rows = {'a': (0x100, 0x200, 0x100), 'b': (0x200, 0x300, 0x200)}
        self.assertEqual(T.row_range(rows, dict(row='b', row_from='a')), (0x100, 0x300, 0x100))
        self.assertEqual(T.row_range(rows, dict(row='b', row_from='a', start='0x180')), (0x180, 0x300, 0x180))
        for x in ('0x100', '0x200', '0x182'):
            with self.assertRaises(AssertionError):
                T.row_range(rows, dict(row='b', row_from='a', start=x))

    def test_deps(self):
        a = T.deps('m6x', 'src/src/driverkit/libDriver', 'A.o: Kernel/A.m \\\n /ndrv/openstep-kernel-remade/08_build/runs/m6x/src/src/b.h /usr/include/c.h')
        self.assertEqual(a, (['A.o:'], ['src/driverkit/libDriver/Kernel/A.m', 'src/b.h', '?/usr/include/c.h']))

    def test_flow(self):
        SETHI, NOP, B, BA_A = 0x1100000c, 0x01000000, 0x02800000, 0x30800000         # sethi 0xc, %o0; nop; be +d; ba,a +d
        LD, LDL = 0xd2022154, 0xd2042154                                             # ld [%o0+0x154], %o1; ld [%l0+0x154], %o1
        CALL, RET, RESTORE, RETL = 0x40000010, 0x81c7e008, 0x81e80000, 0x81c3e008
        W0 = 0x90102000                                                              # mov 0, %o0

        def f(ws, a=8):
            return T.flow(lambda x: ws[x // 4], a)
        # be to the reader at 0x18, ret; restore on the other path
        base = [NOP, B | 5, SETHI, RET, RESTORE, NOP, LD, W0]
        self.assertEqual(f(base), ([0x18], []))
        self.assertEqual(f([NOP, B | 5, SETHI, RETL, NOP, NOP, LD, W0])[0], None)                       # leaf return
        self.assertEqual(f([NOP, B | 5, SETHI, RET, 0x91ea0000, NOP, LD, W0]), ([0x10, 0x18], []))      # restore %o0, %g0, %o0 reads it
        self.assertEqual(f([NOP, B | 5, SETHI, RET, NOP, NOP, LD, W0])[0], None)
        c = [NOP, B | 6, SETHI, CALL, NOP, W0, NOP, LD, W0]
        self.assertEqual(f(c), ([0x1c], []))                                                            # call without a reader before it
        self.assertEqual(f(c[:5] + [LD] + c[5:6] + [LD, W0]), ([0x1c], [0x14]))                         # read after the call: open_items refuses a LO10 there
        self.assertIn('structure', f(c[:5] + [8] + c[6:])[1])
        l = [x if x != SETHI else 0x2100000c for x in c[:5]] + [LDL, 0xa0102000, LDL, 0xa0102000]        # %l0 is followed over the call
        self.assertEqual(f(l), ([0x14, 0x1c], []))
        o2 = [NOP, B | 6, 0x1500000c, CALL, NOP, 0xd2028000, 0x94102000, 0xd2028000, 0x94102000]        # %o2 read after a call
        self.assertIn('after a call', f(o2)[1])
        for w in (CALL, B | 3, 0x81c04000, 0x03800004):
            self.assertIn('itself in a delay slot', f([w] + base[1:])[1])
        self.assertIn('not a sethi', f([NOP, NOP] + base[2:])[1])
        self.assertIn('never executed', f([NOP, BA_A | 5] + base[2:])[1])
        self.assertIn('not followed', f([NOP, B | 5, 0x1f00000c] + base[3:])[1])
        self.assertTrue(T.address_reader(LD, 8) and not T.address_reader(LD, 9))
        self.assertFalse(T.address_reader(0xd0232154, 8))                                               # st %o0, [%o4+..]
        self.assertFalse(T.address_reader(0xd0222154, 8))                                               # st %o0, [%o0+..]

    def test_flow_plain(self):
        ws = [0x01000000, 0x1100000c, 0xd2022154, 0x90102000]                                            # nop; sethi, ld, mov 0, %o0
        f = lambda w, a: T.flow(lambda x: w[x // 4], a, True)
        self.assertEqual(f(ws, 4), ([8], []))
        self.assertEqual(f([0x40000010] + ws[1:], 4)[0], None)                                            # in the slot of a call
        self.assertEqual(T.flow(lambda x: ws[x // 4], 4)[0], None)

    def test_flow_copies(self):
        SAVE, HL, MOV, LD, RET, REST, NOP = 0x9de3bf90, 0x2100000c, 0xa4100010, 0xd204a154, 0x81c7e008, 0x81e80000, 0x01000000   # sethi, %l0; mov %l0, %l2; ld [%l2+0x154], %o1
        f = lambda w, h, t: T.flow_copies(lambda x: w[x // 4] if x >= 0 else 1 / 0, h, t)
        self.assertEqual(f([SAVE, HL, MOV, LD, RET, REST], 4, 12), ([12], None))
        self.assertEqual(f([SAVE, HL, MOV, 0x40000010, NOP, LD, RET, REST], 4, 20), ([20], None))          # over a call
        other = [SAVE, HL, 0x02800004, MOV, 0x25000001, NOP, LD, RET, REST]                               # be: one path sets %l2 again
        self.assertIn('another value', f(other, 4, 24)[1])
        self.assertIn('another value', f([SAVE, 0x02800004, NOP, HL, MOV, LD, RET, REST], 12, 20)[1])      # a path around the sethi
        self.assertIn('not followed', f([SAVE, HL, 0x90100010, LD, RET, REST], 4, 12)[1])                 # copied to %o0
        self.assertIn('does not add', f([SAVE, HL, MOV, 0xe0222000, LD, RET, REST], 4, 16)[1])            # st %l0, [%o0]
        self.assertIn('return', f([SAVE, HL, MOV, LD, RET, 0x81ec8000], 4, 12)[1])                        # restore reads %l2
        self.assertIn('outside delay', f([SAVE, 0x40000010, HL, MOV, LD, RET, REST], 8, 16)[1])

    def test_rule_j(self):
        G = T.G3.LIT_REASON
        fn = [dict(names=['f'], byte_differences=0, refs_differ=2, ref_diff_offsets=[0x20, 0x10], refs_unverified=[G], data_sections={}, verdict='DIFF')]
        l1 = ['__TEXT,__text: fail', '__TEXT,__text: 2 refs differ, 1 unverified']
        it = [dict(hi='0x8', ok=True, consumers=['0x20'])]
        w = [dict(lo='0x20', lo_lit=[3, 8], lo_scattered=False, hi=dict(hi='0x10', lit=[3, 4], ok=True, consumers=['0x14']))]
        z = T.rule_j(fn, l1, it, [], w)
        self.assertEqual((z[0][0]['verdict'], z[0][0]['refs_differ'], z[1]), ('MATCH_UNVERIFIED', 0, ['__TEXT,__text: unverified', '__TEXT,__text: 0 refs differ, 1 unverified']))
        h = w[0]['hi']
        for a in ((fn, l1, it, [0x30], w), ([dict(fn[0], ref_diff_offsets=[0x10, 0x20, 0x24])], l1, it, [], w), ([dict(fn[0], byte_differences=1)], l1, it, [], w),
                  (fn, l1, [dict(it[0], ok=False)], [], w), (fn, l1, [dict(it[0], consumers=['0x24'])], [], w), (fn, l1, it, [], [dict(w[0], lo_lit=[3, 4])]),
                  (fn, l1, it, [], [dict(w[0], hi=dict(h, ok=False))]), (fn, l1, it, [], [dict(w[0], hi=dict(h, consumers=['0x14', '0x20']))]), (fn, l1, it, [], [dict(w[0], lo_scattered=True)]),
                  (fn, l1 + [l1[0]], it, [], w)):
            self.assertIsNone(T.rule_j(*a))

    def test_flow_agrees_with_rule_f(self):
        img = self.ctx[0]
        n = 0
        for run, rec, units in (('m6p1056-sparc-p01', 'm6-sparc-g3-1056-20261222.json', ('IOTokenRing', 'SCSIDiskThread_pub', 'SCSIDiskThread_prv')),):
            r = json.load(open(REC + rec))
            for u in units:
                pl = {k: int(x, 16) for k, x in r['units'][u]['placements'].items() if x}
                a, b = [M.open_items(img, T.R + run + '/out/P1056p01__%s.o' % u, pl) for M in (T.G3, T)]
                self.assertEqual(a, b)
                n += len(a[0])
        self.assertGreater(n, 10)
        import l1_sparc as L
        p = T.R + 'm3p815-cc/out/V815__L2_206__audio_mix.o'                                              # plan 826, rule B: five
        pl = L.compare(img, p, L.placements_from_image(img, p), by_symbol=set(L.placements_from_image(img, p)))['placements']
        x = T.open_items(img, p, {k: v for k, v in pl.items() if v is not None})
        self.assertEqual([t['ok'] for t in x[0]], [True] * 5)
        self.assertFalse(x[1])

    def test_grade(self):
        G = T.G3.LIT_REASON
        f = dict(names=['f'], verdict='MATCH_UNVERIFIED', byte_differences=0, refs_differ=0, refs_unverified=[G], data_sections={})
        two = ['__TEXT,__text: unverified', '__TEXT,__text: 0 refs differ, 1 unverified']
        x = dict(kind='objc', checks=[], functions=[f], l1=dict(reasons=two), zero_fill=[], commons={})
        self.assertEqual(T.grade(x, (1, 1))[2], 1)
        np = 'methods: not placed (0 methods)'
        self.assertEqual(T.grade(dict(x, kind='objc0', l1=dict(reasons=[np] + two)), (0, 0))[2], 1)
        self.assertIsNone(T.grade(dict(x, l1=dict(reasons=[np] + two)), (1, 1))[2])
        self.assertIsNone(T.grade(dict(x, checks=['deps']), (1, 1))[2])
        self.assertIsNone(T.grade(dict(x, functions=[dict(f, refs_unverified=[G, 'x'])], l1=dict(reasons=[two[0], two[1].replace('1', '2')])), (1, 1))[2])
        self.assertIsNone(T.grade(dict(x, functions=[dict(f, data_sections={'__DATA,__data': 'unverified'})]), (1, 1))[2])
        b = dict(x, zero_fill=['__DATA,__bss'], l1=dict(reasons=two + ['__DATA,__bss: unverified']))
        self.assertEqual(T.grade(b, (1, 1))[2], 1)
        self.assertEqual(T.grade(dict(b, functions=[dict(f, data_sections={'__DATA,__bss': 'unverified'})]), (1, 1))[2], 1)


if __name__ == '__main__':
    unittest.main()
