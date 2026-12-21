#!/usr/bin/env python3
"""objc_sparc_place.py -- plan 1051 (SPARC-M6-1, D389): L1 of a SPARC (big-endian) ObjC object against the SPARC original.

The x86 tools (objc_place.py, l1_compare --place-from-objc) are i386 only and stay unchanged; this is their SPARC form:
  methods  __TEXT,__text from l1_compare.placements_from_methods with the original's methods (objc_meta_sparc) of the object's
           own module only; the object's method set must equal that module's method set;
  records  every pointer the object's ObjC records hold (module -> symtab -> class / metaclass / ivars / method lists /
           protocol lists -> protocols -> method descriptions; category -> method lists / protocol lists) is paired with
           the same field of the original's record of the same module (module by name, class by name, category by
           (class, name), within that module only); a pair must land in sections of the same name on both sides;
           a section gets a placement only if all its pairs give one difference;
  symbols  l1_compare.placements_from_image (by_symbol, as x86);
then l1_sparc.compare with all of them (conflicting placements refuse).  Literal sections are checked by l1_sparc by content.
  python3 10_tools/reconstruction/objc_sparc_place.py IMAGE OBJECT [OUT.json]
"""
import json, os, struct, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
import l1_compare as C
import l1_sparc as L
import sparc_reloc as SR
import objc_meta_sparc as OM


class Refused(Exception):
    pass


class ObjView:
    """the object's own records, read from its section bytes (local relocation fields hold object addresses)."""
    def __init__(self, path):
        self.d = open(path, 'rb').read()
        self.o = macho_obj.parse(self.d)
        SR.require_sparc(self.o, 'objc_sparc_place object')
        self.by_name = {s['sectname']: s for s in self.o['sections'] if s['segname'] == '__OBJC'}

    def sect_at(self, a):
        for s in self.o['sections']:
            if s['size'] and s['addr'] <= a < s['addr'] + s['size']:
                return s
        return None

    def raw(self, a, n):
        s = self.sect_at(a)
        if s is None or a + n > s['addr'] + s['size']:
            raise Refused('object address %#x (+%d) not readable' % (a, n))
        o = s['offset'] + a - s['addr']
        return self.d[o:o + n]

    def w(self, a, n=1):
        return struct.unpack('>%dI' % n, self.raw(a, 4 * n))

    def cstr(self, a):
        s = self.sect_at(a)
        if s is None:
            raise Refused('object string %#x outside sections' % a)
        o = s['offset'] + a - s['addr']
        e = self.d.index(b'\0', o, s['offset'] + s['size'])
        return self.d[o:e].decode('latin1')


class ImgView:
    def __init__(self, img):
        self.img = img

    def sect_at(self, a):
        for s in self.img.secs:
            if s['size'] and s['addr'] <= a < s['addr'] + s['size']:
                return s
        return None

    def w(self, a, n=1):
        b = self.img.read(a, 4 * n)
        if b is None:
            raise Refused('image address %#x not readable' % a)
        return struct.unpack('>%dI' % n, b)

    def cstr(self, a):
        s = self.sect_at(a)
        b = self.img.read(a, s['addr'] + s['size'] - a) if s else None
        if b is None or b'\0' not in b:
            raise Refused('image string %#x not readable' % a)
        return b[:b.index(b'\0')].decode('latin1')


def image_records(img):
    """the original's ObjC records keyed by module name: objc_meta_sparc's walk plus the record addresses it does not keep."""
    meta = OM.Meta(img).read()
    names = [m['name'] for m in meta['modules']]
    if len(set(names)) != len(names):
        raise Refused('module names not unique in the image')
    mods = {m['name']: dict(address=m['address'], symtab=m['symtab'], classes={}, categories={}) for m in meta['modules']}
    v = ImgView(img)
    for c in meta['classes']:
        isa, sup, nm, ver, info, isz, iv, meths = v.w(c['address'], 8)
        prot = v.w(c['address'] + 36)[0]
        mi = v.w(isa, 10)
        mods[c['module']]['classes'][c['name']] = dict(address=c['address'], isa=isa, ivars=iv, methods=meths, protocols=prot,
                                                       meta_ivars=mi[6], meta_methods=mi[7], meta_protocols=mi[9])
    for c in meta['categories']:
        cn, cl, im, cm, prot = v.w(c['address'], 5)
        mods[c['module']]['categories'][(c['class_name'], c['name'])] = dict(address=c['address'], methods=im, meta_methods=cm, protocols=prot)
    for m in meta['modules']:
        mods[m['name']]['methods'] = [x for x in meta['methods']
                                      if (x['category'] is None and x['owner'] in mods[m['name']]['classes'])
                                      or (x['category'] is not None and (x['owner'], x['category']) in mods[m['name']]['categories'])]
    return dict(modules=mods, image=v)


def pairs(objpath, recs):
    """([(section name, object address, image address, what)], module name); Refused on any mismatch."""
    v, iv = ObjView(objpath), recs['image']
    out, seen = [], set()

    def pair(oa, ia, what):
        if not oa and not ia:
            return False
        if not oa or not ia:
            raise Refused('%s: object %#x, image %#x' % (what, oa, ia))
        so, si = v.sect_at(oa), iv.sect_at(ia)
        if so is None or si is None or (so['segname'], so['sectname']) != (si['segname'], si['sectname']):
            raise Refused('%s: object section %s, image section %s' % (what, so and so['sectname'], si and si['sectname']))
        out.append((so['sectname'], oa, ia, what))
        return True

    def protolist(oa, ia, what):
        while pair(oa, ia, what + ' protocol list'):
            if (oa, ia) in seen:
                return
            seen.add((oa, ia))
            nxt, cnt = v.w(oa, 2)
            inxt, icnt = iv.w(ia, 2)
            if cnt != icnt:
                raise Refused('%s protocol list count %d, image %d' % (what, cnt, icnt))
            for k in range(cnt):
                po, pi = v.w(oa + 8 + 4 * k)[0], iv.w(ia + 8 + 4 * k)[0]
                if not pair(po, pi, what + ' protocol'):
                    continue
                isa, nm, pl, im, cm = v.w(po, 5)
                iisa, inm, ipl, iim, icm = iv.w(pi, 5)
                pname = v.cstr(nm)
                if pname != iv.cstr(inm):
                    raise Refused('%s protocol name %r, image %r' % (what, pname, iv.cstr(inm)))
                protolist(pl, ipl, 'protocol ' + pname)
                for x, ix, kind in ((im, iim, 'instance'), (cm, icm, 'class')):
                    if pair(x, ix, 'protocol %s %s descriptions' % (pname, kind)) and v.w(x)[0] != iv.w(ix)[0]:
                        raise Refused('protocol %s %s description count' % (pname, kind))
            oa, ia = nxt, inxt

    mi = v.by_name.get('__module_info')
    if not mi or not mi['size'] or mi['size'] % 16:
        raise Refused('no or odd __module_info')
    names = []
    for k in range(mi['size'] // 16):
        ma = mi['addr'] + 16 * k
        ver, size, name, symtab = v.w(ma, 4)
        mname = v.cstr(name)
        names.append(mname)
        im = recs['modules'].get(mname)
        if im is None:
            raise Refused('module %r not in image' % mname)
        pair(ma, im['address'], 'module ' + mname)
        if not pair(symtab, im['symtab'], 'symtab ' + mname):
            continue
        ncls, ncat = struct.unpack('>2H', v.raw(symtab + 8, 4))
        if (ncls, ncat) != (len(im['classes']), len(im['categories'])):
            raise Refused('module %s: %d classes, %d categories; image %d, %d' % (mname, ncls, ncat, len(im['classes']), len(im['categories'])))
        defs = v.w(symtab + 12, ncls + ncat) if ncls + ncat else ()
        for i, d in enumerate(defs):
            if i < ncls:
                isa, sup, nm, ver, info, isz, ivars, meths = v.w(d, 8)
                cname = v.cstr(nm)
                ic = im['classes'].get(cname)
                if ic is None:
                    raise Refused('class %r not in image module %s' % (cname, mname))
                pair(d, ic['address'], 'class ' + cname)
                pair(isa, ic['isa'], 'metaclass ' + cname)
                pair(ivars, ic['ivars'], 'ivars ' + cname)
                pair(meths, ic['methods'], 'instance methods ' + cname)
                m = v.w(isa, 10)
                pair(m[6], ic['meta_ivars'], 'class ivars ' + cname)
                pair(m[7], ic['meta_methods'], 'class methods ' + cname)
                protolist(v.w(d + 36)[0], ic['protocols'], 'class ' + cname)
                protolist(m[9], ic['meta_protocols'], 'metaclass ' + cname)
            else:
                cn, cl, imth, cmth, prot = v.w(d, 5)
                k2 = (v.cstr(cl), v.cstr(cn))
                ik = im['categories'].get(k2)
                if ik is None:
                    raise Refused('category %s(%s) not in image module %s' % (k2 + (mname,)))
                pair(d, ik['address'], 'category %s(%s)' % k2)
                pair(imth, ik['methods'], 'cat instance methods %s(%s)' % k2)
                pair(cmth, ik['meta_methods'], 'cat class methods %s(%s)' % k2)
                protolist(prot, ik['protocols'], 'category %s(%s)' % k2)
    if len(names) != 1:
        raise Refused('object has %d modules' % len(names))
    return out, names[0]


def record_placements(objpath, recs):
    """{'__OBJC,<sect>': image address of the object's section start}, info"""
    info = dict(pairs=0, error=None, sections={}, module=None)
    try:
        ps, info['module'] = pairs(objpath, recs)
    except Refused as e:
        info['error'] = str(e)
        return {}, info
    info['pairs'] = len(ps)
    v = ObjView(objpath)
    by = {}
    for sect, oa, ia, what in ps:
        by.setdefault(sect, set()).add(ia - oa)
    out = {}
    for sect, ds in sorted(by.items()):
        s = v.by_name[sect]
        if L.is_lit(s):
            info['sections'][sect] = 'literal section (left to l1_sparc)'
        elif len(ds) == 1:
            out['__OBJC,%s' % sect] = s['addr'] + next(iter(ds))
            info['sections'][sect] = 'one delta'
        else:
            info['sections'][sect] = '%d different deltas (refused)' % len(ds)
    return out, info


def method_placements(objpath, recs, module):
    obj = macho_obj.parse(open(objpath, 'rb').read())
    ms = recs['modules'][module]['methods'] if module in recs['modules'] else []
    own = set()
    for y in obj['symbols']:
        mm = C.METH_RE.match(y['name'])
        if mm and y['kind'] == 'SECT':
            own.add((mm.group(2), mm.group(3), 'instance' if mm.group(1) == '-' else 'class', mm.group(4)))
    img = set((m['owner'], m['category'], m['kind'], m['selector']) for m in ms)
    out, info = C.placements_from_methods(ms, objpath)
    info['same_method_set'] = own == img
    info['only_in_object'] = sorted(map(str, own - img))
    info['only_in_image'] = sorted(map(str, img - own))
    if set(out) - {'__TEXT,__text'} or not info['same_method_set']:
        return {}, info
    return out, info


def compare(img, objpath, recs=None):
    recs = recs or image_records(img)
    rp, rinfo = record_placements(objpath, recs)
    mp, minfo = method_placements(objpath, recs, rinfo['module'])
    sp = L.placements_from_image(img, objpath)
    pl, conflicts = dict(sp), []
    for k, v in list(mp.items()) + list(rp.items()):
        if k in pl and pl[k] != v:
            conflicts.append('%s: %#x and %#x' % (k, pl[k], v))
        pl[k] = v
    r = L.compare(img, objpath, pl, by_symbol=set(sp) - set(mp) - set(rp))
    extra = []
    if conflicts:
        extra.append('placement conflicts: ' + '; '.join(conflicts))
    if rinfo['error']:
        extra.append('objc records: ' + rinfo['error'])
    if not minfo['placed']:
        extra.append('methods: not placed (%d methods, %d missing, %d ambiguous, %d deltas, same set %s)'
                     % (minfo['methods'], len(minfo['missing']), len(minfo['ambiguous']), minfo['deltas'], minfo['same_method_set']))
    if extra:
        r['object_reasons'] = extra + r['object_reasons']
        r['object_verdict'] = 'NOT_MATCH'
    r['objc'] = dict(module=rinfo['module'], records=rinfo, methods=minfo, by_symbol=sorted(sp), conflicts=conflicts)
    return r


def main():
    a = sys.argv[1:]
    if len(a) not in (2, 3):
        sys.exit(__doc__)
    r = compare(L.Image(a[0]), a[1])
    if len(a) == 3:
        with open(a[2], 'x') as f:
            f.write(json.dumps(r, indent=1, sort_keys=True) + '\n')
    for f in r['functions']:
        print('%-18s %-40s %s' % (f['verdict'], ','.join(f['names']), f['section']))
    print('object:', r['object_verdict'], r['object_reasons'][:8])
    sys.exit(0 if r['object_verdict'] == 'OBJECT_MATCH' else 1)


if __name__ == '__main__':
    main()
