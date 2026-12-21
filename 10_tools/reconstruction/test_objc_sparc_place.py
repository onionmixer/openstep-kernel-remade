#!/usr/bin/env python3
"""test_objc_sparc_place.py -- plan 1051: tests of objc_sparc_place.py on the plan 1051 probe objects (m6p1051-sparc-p01) and on broken
copies of one of them (a method byte, a __class word, the module name, a relocated name field, a __message_refs slot), a record
moved to another module, a conflicting placement and an i386 object."""
import copy, os, shutil, struct, sys, tempfile, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
import l1_sparc as L
import objc_sparc_place as Q

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
IMG = '03_original/sparc/binaries/mach_kernel'
D = '08_build/runs/m6p1051-sparc-p01/out/'
UNITS = (('NXSpinLock', 4), ('NXConditionLock', 8), ('NXLock', 4))
X86 = '08_build/runs/s5p288-it2/out/F__NXLock.o'
_img = _recs = None


def setUpModule():
    global _img, _recs
    os.chdir(ROOT)
    _img = L.Image(IMG)
    _recs = Q.image_records(_img)


class T(unittest.TestCase):
    def setUp(self):
        os.chdir(ROOT)
        self.tmp = tempfile.mkdtemp(prefix='t1051', dir='scratch/p1051')

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def broken(self, name, at, new):
        """a copy of NXLock -O2 with the bytes at object address `at` replaced."""
        p = D + 'P1051p01__NXLock_O2.o'
        b = bytearray(open(p, 'rb').read())
        v = Q.ObjView(p)
        s = v.sect_at(at)
        o = s['offset'] + at - s['addr']
        self.assertNotEqual(bytes(b[o:o + len(new)]), new)
        b[o:o + len(new)] = new
        q = os.path.join(self.tmp, name + '.o')
        with open(q, 'xb') as f:
            f.write(bytes(b))
        return q, v

    def test_probe_objects(self):
        for u, n in UNITS:
            for lv in ('O2', 'O3'):
                r = Q.compare(_img, D + 'P1051p01__%s_%s.o' % (u, lv), _recs)
                self.assertEqual((r['object_verdict'], r['object_reasons']), ('OBJECT_MATCH', []), (u, lv))
                self.assertEqual(r['objc']['module'], 'Kernel/%s.m' % u)
                self.assertEqual((r['objc']['methods']['methods'], r['objc']['methods']['placed'], r['objc']['methods']['same_method_set']), (n, True, True))
                self.assertEqual((r['objc']['records']['pairs'], r['objc']['records']['error'], r['objc']['conflicts']), (10, None, []))
                self.assertEqual([f['verdict'] for f in r['functions']], ['MATCH'] * n)

    def test_method_byte(self):
        v = Q.ObjView(D + 'P1051p01__NXLock_O2.o')
        t = [s for s in v.o['sections'] if s['sectname'] == '__text'][0]
        relocs = set(r['address'] for r in t['relocs'])
        a = next(x for x in range(t['addr'] + 40, t['addr'] + t['size'], 4) if all((x - t['addr'] + k) not in relocs for k in range(-3, 4)))
        old = v.raw(a, 1)
        q, _ = self.broken('text', a, bytes([old[0] ^ 0x10]))
        r = Q.compare(_img, q, _recs)
        self.assertEqual(r['object_verdict'], 'NOT_MATCH')
        self.assertIn('DIFF', [f['verdict'] for f in r['functions']])

    def test_class_word(self):
        v = Q.ObjView(D + 'P1051p01__NXLock_O2.o')
        c = v.by_name['__class']['addr']
        q, _ = self.broken('class', c + 20, struct.pack('>I', v.w(c + 20)[0] + 4))   # instance_size
        r = Q.compare(_img, q, _recs)
        self.assertEqual(r['object_verdict'], 'NOT_MATCH')
        self.assertTrue(r['sections']['__OBJC,__class']['byte_differences'] > 0)

    def test_module_name(self):
        v = Q.ObjView(D + 'P1051p01__NXLock_O2.o')
        a = v.w(v.by_name['__module_info']['addr'] + 8)[0]
        self.assertEqual(v.cstr(a), 'Kernel/NXLock.m')
        q, _ = self.broken('module', a + 7, b'Q')
        r = Q.compare(_img, q, _recs)
        self.assertEqual(r['object_verdict'], 'NOT_MATCH')
        self.assertTrue(r['object_reasons'][0].startswith("objc records: module 'Kernel/QXLock.m' not in image"), r['object_reasons'][:2])

    def test_relocated_name_field(self):
        v = Q.ObjView(D + 'P1051p01__NXLock_O2.o')
        c = v.by_name['__meta_class']['addr']
        q, _ = self.broken('name', c + 8, struct.pack('>I', v.w(c + 8)[0] + 1))   # metaclass name -> "XLock"
        r = Q.compare(_img, q, _recs)
        self.assertEqual(r['object_verdict'], 'NOT_MATCH')
        self.assertTrue(r['sections']['__OBJC,__meta_class']['refs_differ'] > 0, r['object_reasons'])

    def test_message_ref_slot(self):
        v = Q.ObjView(D + 'P1051p01__NXLock_O2.o')
        m = v.by_name['__message_refs']['addr']
        q, _ = self.broken('msgref', m, struct.pack('>I', v.w(m)[0] + 1))
        r = Q.compare(_img, q, _recs)
        self.assertEqual(r['object_verdict'], 'NOT_MATCH')

    def test_other_module(self):
        recs = copy.deepcopy(_recs)
        recs['image'] = _recs['image']
        mv = recs['modules']['Kernel/NXLock.m']['classes'].pop('NXLock')
        recs['modules']['Kernel/NXSpinLock.m']['classes']['NXLock'] = mv
        r = Q.compare(_img, D + 'P1051p01__NXLock_O2.o', recs)
        self.assertEqual(r['object_verdict'], 'NOT_MATCH')
        self.assertTrue(r['object_reasons'][0].startswith('objc records: module Kernel/NXLock.m: 1 classes, 0 categories; image 0, 0'), r['object_reasons'][:2])

    def test_conflict(self):
        old = Q.L.placements_from_image
        try:
            Q.L.placements_from_image = lambda img, p: {'__TEXT,__text': 0xf0001000}
            r = Q.compare(_img, D + 'P1051p01__NXLock_O2.o', _recs)
        finally:
            Q.L.placements_from_image = old
        self.assertEqual(r['object_verdict'], 'NOT_MATCH')
        self.assertTrue(r['object_reasons'][0].startswith('placement conflicts: __TEXT,__text: 0xf0001000 and '))

    def test_i386_refused(self):
        self.assertTrue(os.path.isfile(X86))
        with self.assertRaises(macho_obj.MachOError):
            Q.compare(_img, X86, _recs)

    def test_image_records(self):
        m = _recs['modules']
        self.assertEqual(len(m), 73)
        for u, n in UNITS:
            x = m['Kernel/%s.m' % u]
            self.assertEqual((list(x['classes']), len(x['categories']), len(x['methods'])), ([u], 0, n))


if __name__ == '__main__':
    unittest.main()
