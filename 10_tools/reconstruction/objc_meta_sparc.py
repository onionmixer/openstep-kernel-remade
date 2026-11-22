#!/usr/bin/env python3
"""objc_meta_sparc.py -- plan 795 (D182): NeXT ObjC 1 metadata of a linked SPARC (big-endian) Mach-O image.
The walk of objc_meta.py (i386, unchanged) with big-endian words and stricter checks:
  module   {version, size, name*, symtab*}                       (16 B; size must be 16)
  symtab   {sel_ref_cnt, refs*, cls_def_cnt, cat_def_cnt (2 x unsigned short), defs*[]}
  class    {isa*, super*, name*, version, info, instance_size, ivars*, methods*, cache*, protocols*}   (40 B)
  category {category_name*, class_name*, instance_methods*, class_methods*, protocols*}               (20 B)
  method list {first word, count, {sel*, types*, imp*}[count]}   first word followed as a chain while nonzero
  ivar list {count, {name*, type*, offset}[count]}          (class and metaclass)
  protocol {isa, name*, protocol list*, instance descr*, class descr*}  (20 B, __OBJC,__protocol; recorded only)
Every record read is noted as an extent; extents() returns them per section so a caller can check that they
tile a section exactly.
Every pointer must land inside a section of the expected kind; every IMP is 4-byte aligned inside __TEXT,__text;
a method list may not repeat.  The chain through a nonzero first word is not exercised by the plan 795 images.

  objc_meta_sparc.py IMAGE [REPORT.json]
"""
import json, os, struct, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import l1_sparc as L
import sparc_reloc as R


class Bad(Exception):
    pass


class Meta:
    def __init__(self, img):
        R.require_sparc(img.o, 'objc_meta_sparc')
        self.img = img
        self.sec = {(s['segname'], s['sectname']): s for s in img.secs}
        self.text = self.sec[('__TEXT', '__text')]
        self.ext = []

    def note(self, a, n):
        self.ext.append((self.where(a), a, n))

    def extents(self):
        out = {}
        for w, a, n in sorted(set(self.ext), key=lambda e: e[1]):
            out.setdefault(w, []).append((a, n))
        return out

    def protolist(self, a):
        # protocol list {next, count, protocol*[count]}
        if not a:
            return
        self.need(a, ('__OBJC',), 'protocol list')
        nxt, n = self.w(a, 2)
        if nxt:
            raise Bad('protocol list %#x has a next pointer (not exercised)' % a)
        self.note(a, 8 + 4 * n)
        for x in self.w(a + 8, n) if n else ():
            self.need(x, ('__OBJC',), 'protocol')

    def where(self, a):
        for s in self.img.secs:
            if s['size'] and s['addr'] <= a < s['addr'] + s['size']:
                return s['segname'], s['sectname']
        return None

    def need(self, a, segs, what):
        w = self.where(a)
        if w is None or (segs and w[0] not in segs):
            raise Bad('%s %#x lands in %s' % (what, a, w))
        return w

    def w(self, a, n=1):
        b = self.img.read(a, 4 * n)
        if b is None:
            raise Bad('unreadable %#x' % a)
        return struct.unpack('>%dI' % n, b)

    def cstr(self, a, what):
        w = self.need(a, None, what)
        s = self.sec[w]
        b = self.img.read(a, s['addr'] + s['size'] - a)
        i = b.find(b'\0')
        if i < 0:
            raise Bad('unterminated %s at %#x' % (what, a))
        return b[:i].decode('latin1')

    def methods_of(self, lst, owner, cat, kind, out, seen):
        while lst:
            if lst in seen:
                raise Bad('method list %#x repeats' % lst)
            seen.add(lst)
            self.need(lst, ('__OBJC',), 'method list')
            nxt, count = self.w(lst, 2)
            if count and self.where(lst + 8 + 12 * count - 1) != self.where(lst):
                raise Bad('method list %#x runs out of its section' % lst)
            self.note(lst, 8 + 12 * count)
            for i in range(count):
                ma = lst + 8 + 12 * i
                sel, typ, imp = self.w(ma, 3)
                if imp % 4 or not self.text['addr'] <= imp < self.text['addr'] + self.text['size']:
                    raise Bad('IMP %#x of %s outside __text or unaligned' % (imp, owner))
                out.append(dict(owner=owner, category=cat, kind=kind, selector=self.cstr(sel, 'selector'),
                                types=self.cstr(typ, 'method types'), imp=imp, metadata_address=ma, list_address=lst,
                                list_first_word=nxt))
            lst = nxt

    def ivars_of(self, a, owner, kind, out):
        if not a:
            return
        self.need(a, ('__OBJC',), 'ivar list')
        n = self.w(a)[0]
        if n and self.where(a + 4 + 12 * n - 1) != self.where(a):
            raise Bad('ivar list %#x runs out of its section' % a)
        self.note(a, 4 + 12 * n)
        for i in range(n):
            nm, ty, off = self.w(a + 4 + 12 * i, 3)
            out.append(dict(owner=owner, kind=kind, name=self.cstr(nm, 'ivar name'), type=self.cstr(ty, 'ivar type'),
                            offset=off))

    def protocols(self):
        p = self.sec.get(('__OBJC', '__protocol'))
        out = []
        if not p or not p['size']:
            return out
        if p['size'] % 20:
            raise Bad('__protocol size %d not a multiple of 20' % p['size'])
        for k in range(p['size'] // 20):
            a = p['addr'] + 20 * k
            isa, nm, lst, im, cm = self.w(a, 5)
            self.note(a, 20)
            d = dict(address=a, isa=isa, name=self.cstr(nm, 'protocol name'), protocol_list=lst)
            self.protolist(lst)
            for key, x in (('instance', im), ('class', cm)):
                n = 0
                if x:
                    self.need(x, ('__OBJC',), 'protocol descriptions')
                    n = self.w(x)[0]
                    self.note(x, 4 + 8 * n)
                    self.cstr(self.w(x + 4)[0], 'description name') if n else None
                d[key + '_descriptions'] = n
            out.append(d)
        return out

    def read(self):
        mi = self.sec.get(('__OBJC', '__module_info'))
        out, classes, cats, mods, ivars, seen = [], [], [], [], [], set()
        if not mi or not mi['size']:
            return dict(methods=out, classes=classes, categories=cats, modules=mods, ivars=ivars)
        if mi['size'] % 16:
            raise Bad('__module_info size %d not a multiple of 16' % mi['size'])
        for k in range(mi['size'] // 16):
            ver, size, name, symtab = self.w(mi['addr'] + 16 * k, 4)
            self.note(mi['addr'] + 16 * k, 16)
            if size != 16:
                raise Bad('module %d size field %d' % (k, size))
            mods.append(dict(address=mi['addr'] + 16 * k, version=ver, name=self.cstr(name, 'module name') if name else None,
                             symtab=symtab, classes=[], categories=[]))
            if not symtab:
                continue
            self.need(symtab, ('__OBJC',), 'symtab')
            selcnt, refs = self.w(symtab, 2)
            ncls, ncat = struct.unpack('>2H', self.img.read(symtab + 8, 4))
            self.note(symtab, 12 + 4 * (ncls + ncat))
            mods[-1].update(sel_ref_cnt=selcnt, refs=refs, cls=ncls, cat=ncat)
            defs = self.w(symtab + 12, ncls + ncat) if ncls + ncat else ()
            for i, d in enumerate(defs):
                self.need(d, ('__OBJC',), 'definition')
                if i < ncls:
                    isa, sup, nm, v, info, isz, iv, meths = self.w(d, 8)
                    cname = self.cstr(nm, 'class name')
                    self.need(isa, ('__OBJC',), 'metaclass')
                    misa, msup, mnm, mv, minfo, misz, mivars, mmeths = self.w(isa, 8)
                    self.note(d, 40)
                    self.note(isa, 40)
                    self.protolist(self.w(d + 36)[0])
                    if self.cstr(mnm, 'metaclass name') != cname:
                        raise Bad('metaclass name of %s' % cname)
                    classes.append(dict(name=cname, address=d, info=info, meta_info=minfo, instance_size=isz,
                                        superclass=self.cstr(sup, 'superclass name') if sup else None,
                                        module=mods[-1]['name']))
                    mods[-1]['classes'].append(cname)
                    self.ivars_of(iv, cname, 'instance', ivars)
                    self.ivars_of(mivars, cname, 'class', ivars)
                    self.methods_of(meths, cname, None, 'instance', out, seen)
                    self.methods_of(mmeths, cname, None, 'class', out, seen)
                else:
                    cn, cl, im, cm = self.w(d, 4)
                    self.note(d, 20)
                    self.protolist(self.w(d + 16)[0])
                    cat, cls = self.cstr(cn, 'category name'), self.cstr(cl, 'category class')
                    cats.append(dict(name=cat, class_name=cls, address=d, module=mods[-1]['name']))
                    mods[-1]['categories'].append([cls, cat])
                    self.methods_of(im, cls, cat, 'instance', out, seen)
                    self.methods_of(cm, cls, cat, 'class', out, seen)
        return dict(methods=out, classes=classes, categories=cats, modules=mods, ivars=ivars)


def main():
    img = L.Image(sys.argv[1])
    m = Meta(img).read()
    print('modules %d classes %d categories %d methods %d ivars %d' % (len(m['modules']), len(m['classes']), len(m['categories']),
                                                                      len(m['methods']), len(m['ivars'])))
    if len(sys.argv) > 2:
        json.dump(m, open(sys.argv[2], 'w'), indent=1)


if __name__ == '__main__':
    main()
