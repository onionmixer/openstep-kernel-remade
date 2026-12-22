#!/usr/bin/env python3
"""m7_sparc_survey.py -- plan 1094 (D415): what the SPARC link needs, read from the original kernel and the 408 objects of m3p1093-cc.  Read only, no ld.

  python3 10_tools/reconstruction/m7_sparc_survey.py OUT.json

The link order is the order of the matched __text places (adoption records); an object without __text goes after the last object whose __data or __const lies
before its own.  From that order alone the program lays out every section, merges the literal sections, applies the relocations and compares with the original:
layout   section starts and ends, each object's places against the recorded ones, bytes of every section of the result against the original
literals strings merged at first sight, aligned to the section alignment, each padding NUL of an object read as an empty string; pointers merged by their target
common   first mention order (rule (d) of plan 778.7: external undefined or COMMON names, link order then nlist order), alignment cap by neighbours, the names whose
         place asks for an earlier mention (the fewest) and the objects that could mention them, the layout with those mentions added
names    the names without a definition or a COMMON: address, distance to the next name, objects that ask for them, places in the reference trees
symbols  external names of the objects against those of the original
A result equal to the original says that the objects, this order and these rules are enough for these bytes.  It is not evidence for what ld does, nor for the
original link command or sources; the sizes of names without a declaration come from the distances in the original.
"""
import sys, os, re, json, struct, hashlib, bisect, collections

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import macho_obj
import sparc_reloc as R

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
ORIG = '03_original/sparc/binaries/mach_kernel'
ORIG_SHA = '287ababa091f5f64b42cad2d289f0e828d88127cba858ba8fe440f88ae65b8e1'
RUN = '08_build/runs/m3p1093-cc'
VAL = '09_validation/reconstruction/'
REST = VAL + 'sparc-rest-1074-20261222.json'
CONFIG = '10_tools/reconstruction/m6_sparc_specs/1093-adopt.json'
ADOPT = VAL + 'm4-sparc-adopt-1093-20261223.json'
PROBE = VAL + 'm4-sparc-scsi-1093-p01-20261223.json'
TEXT, DATA, CONST, BSS = '__TEXT,__text', '__DATA,__data', '__TEXT,__const', '__DATA,__bss'
STRINGS = ('__TEXT,__cstring', '__OBJC,__class_names', '__OBJC,__meth_var_types', '__OBJC,__meth_var_names')
POINTERS = ('__OBJC,__message_refs', '__OBJC,__cls_refs')
CAPS = (4, 8, 16, 32, None)
# two runs of objects taken as linked into one object first (first and last object with __text): in each the pointer literals stand in the reverse order and the
# sections begin at the alignment of the whole run; found by comparing with the original, not known from a build record
GROUPS = (('M6__IODevice', 'M6__SPARCFrameBufferDisplay'), ('M6__HashTable_class', 'M6__objc_sel'))
# one fact the 408 objects do not give: (section, object that stands later, bytes before it); nothing refers to them, the owner is open
ADDED = ((BSS, 'M6__PCPointer', 60),)
TREES = ('07_kernel', '01_resources/upstream/nextmach', '01_resources/upstream/mach4', '01_resources/upstream/darwin01', '01_resources/upstream/net2', '01_resources/upstream/bsd44lite')


def rb(p):
    with open(os.path.join(ROOT, p), 'rb') as f:
        return f.read()


def sha(p):
    return hashlib.sha256(rb(p)).hexdigest()


def up(v, a):
    return (v + a - 1) // a * a


def base(x):
    return re.sub(r'^V\d+__|\.o$', '', x)


def key(s):
    return s['segname'] + ',' + s['sectname']


class Obj(object):
    def __init__(self, name, data):
        self.name, self.data, self.o = name, data, macho_obj.parse(data)
        R.require_sparc(self.o, name)
        self.sec = {key(s): s for s in self.o['sections']}
        assert len(self.sec) == len(self.o['sections']), name
        self.ext = [y for y in self.o['symbols'] if y['ext'] and not y['stab']]

    def bytes(self, g):
        s = self.sec[g]
        return self.data[s['offset']:s['offset'] + s['size']]

    def size(self, g):
        return self.sec[g]['size'] if g in self.sec else 0


def load():
    names = [l.split()[1] for l in rb(RUN + '/run.cmd').decode().split('\n') if l.startswith('EXPECT ')]
    out = {base(x): Obj(base(x), rb(RUN + '/out/' + x)) for x in names}
    assert len(out) == len(names)
    return out


def places(objs):
    """recorded place of each section: {object: {section: address}}, and the records read"""
    P, used = collections.defaultdict(dict), [REST, CONFIG]
    for x, o in json.loads(rb(REST))['objects'].items():
        for g, z in o['sections'].items():
            if z.get('place'):
                P[base(x)][g] = int(z['place'], 16)
    for r in [q[0] for q in json.loads(rb(CONFIG))['rest_through']] + [ADOPT]:
        used.append(r)
        s = json.loads(rb(r))['summary']
        for v in s['units'].values():
            x = base(v['object'][0])
            if v.get('data'):
                P[x][v['data'][0]] = int(v['data'][1], 16)
            if v.get('text'):
                P[x][TEXT] = int(v['text'], 16)
            if v.get('bss'):
                P[x][BSS] = int(v['bss']['candidate'][0], 16)
        for v in list(s.get('grown', {}).values()) + list(s.get('replaced', {}).values()):
            for g, a in v['placements'].items():
                if a:
                    P[base(v['object'][0])][g] = int(a, 16)
    used.append(PROBE)
    for u, v in json.loads(rb(PROBE))['units'].items():
        for g, a in v['placements'].items():
            if a:
                P['M6__' + u][g] = int(a, 16)
    assert not set(P) - set(objs), sorted(set(P) - set(objs))
    return P, used


def order(objs, P):
    """link order, and for each object without __text the objects it may stand between"""
    T = sorted((P[k][TEXT], k) for k in objs if objs[k].size(TEXT))
    at = {k: i for i, (_, k) in enumerate(T)}
    free, ky = {}, {k: (i, 0) for k, i in at.items()}
    for k in objs:
        if k in at:
            continue
        g = [g for g in (DATA, CONST) if objs[k].size(g)]
        assert len(g) == 1, k
        g, p = g[0], P[k][g[0]]
        lo = max(at[c] for c in at if objs[c].size(g) and P[c].get(g, p) < p)
        hi = min([at[c] for c in at if objs[c].size(g) and P[c].get(g, p) > p] or [len(T)])
        ky[k] = (lo, p)
        free[k] = (lo, hi)
    L = sorted(objs, key=lambda k: ky[k])
    return L, {k: dict(after=T[lo][1], before=T[hi][1] if hi < len(T) else None, slots=hi - lo) for k, (lo, hi) in sorted(free.items())}, [k for _, k in T], free


def strings_of(b):
    """[(offset, bytes)]: a NUL right after a string's end is one more, empty, string"""
    out, p = [], 0
    while p < len(b):
        e = b.index(b'\0', p)
        out.append((p, b[p:e]))
        p = e + 1
    return out


class Link(object):
    def __init__(self, objs, L, img, added=(), groups=()):
        self.objs, self.L, self.img, self.added, self.todo_ptr = objs, L, img, {(g, k): n for g, k, n in added}, []
        self.groups = [L[L.index(a):L.index(b) + 1] for a, b in groups]
        self.isec = {key(s): s for s in img.o['sections']}
        self.at, self.fill = {}, {}          # (object, section) -> address; section -> bytearray
        self.start, self.end = {}, {}
        self.lit = {}                        # (object, section) -> {offset: address}
        self.layout()

    def layout(self):
        seg = None
        for s in self.img.o['sections']:
            g = key(s)
            if g == '__DATA,__common':
                self.start[g] = up(a, 1 << s['align'])
                continue
            if s['segname'] != seg:
                seg = s['segname']
                a = s['addr']                # the first section of a segment: taken from the original (page and header rules are not modelled)
            al = max([1 << self.objs[k].sec[g]['align'] for k in self.L if g in self.objs[k].sec] + [1])
            a = up(a, al)
            self.start[g] = a
            if g in STRINGS:
                a = self.merge_strings(g, a, al)
            elif g in POINTERS:
                a = self.merge_pointers(g, a)
            else:
                f, lead = bytearray(), {}
                for q in self.groups:
                    q = [k for k in q if self.objs[k].size(g)]
                    if q:
                        lead[q[0]] = max(self.objs[k].sec[g]['align'] for k in q)
                for k in self.L:
                    o = self.objs[k]
                    if not o.size(g):
                        continue
                    b = up(a + self.added.get((g, k), 0), 1 << lead.get(k, o.sec[g]['align']))
                    f += b'\0' * (b - a)
                    self.at[k, g] = b
                    if o.sec[g]['flags'] & 0xff != 1:
                        f += o.bytes(g)
                    a = b + o.size(g)
                self.fill[g] = f if s['flags'] & 0xff != 1 else None
            self.end[g] = a

    def merge_strings(self, g, a, al):
        seen, f, a0 = {}, bytearray(), a
        for k in self.L:
            if not self.objs[k].size(g):
                continue
            m = self.lit[k, g] = {}
            for p, t in strings_of(self.objs[k].bytes(g)):
                if t not in seen:
                    seen[t] = a0 + len(f)
                    f += t + b'\0'
                    f += b'\0' * (up(len(f), al) - len(f))
                m[p] = seen[t]
        self.fill[g] = f
        return a0 + len(f)

    def pointers(self, g, k):
        """[(offset, literal, its section, its address in the object)] of one object"""
        o, out = self.objs[k], []
        if o.size(g):
            rel = {r['address']: r for r in o.sec[g]['relocs']}
            assert len(rel) == len(o.sec[g]['relocs']) == o.size(g) // 4 and all(not r['scattered'] and not r['extern'] and r['type'] == 0 for r in rel.values()), (k, g)
            for p in range(0, o.size(g), 4):
                v = struct.unpack('>I', o.bytes(g)[p:p + 4])[0]
                sec = o.o['sections'][rel[p]['symbolnum'] - 1]
                out.append((p, (key(sec), self.literal_text(k, sec, v)), sec, v))
        return out

    def merge_pointers(self, g, a):
        seen, f, items, done = {}, bytearray(), [], set()
        for k in self.L:
            if k in done:
                continue
            q = [z for z in self.groups if k in z]
            if q:
                once = {}
                for x in q[0]:
                    for p, lit, sec, v in self.pointers(g, x):
                        once.setdefault(lit, (lit, x, sec, v))
                items += list(once.values())[::-1]
                done.update(q[0])
            else:
                items += [(lit, k, sec, v) for p, lit, sec, v in self.pointers(g, k)]
        for lit, k, sec, v in items:
            if lit not in seen:
                seen[lit] = a + len(f)
                self.todo_ptr.append((g, len(f), k, sec, v))
                f += struct.pack('>I', 0)
        for k in self.L:
            if self.objs[k].size(g):
                self.lit[k, g] = {p: seen[lit] for p, lit, sec, v in self.pointers(g, k)}
        self.fill[g] = f
        return a + len(f)

    def literal_text(self, k, s, v):
        b = self.objs[k].bytes(key(s))
        p = v - s['addr']
        return b[p:b.index(b'\0', p)]

    def target(self, k, s, v):
        """address in the result of address v of section s of object k"""
        g, p = key(s), v - s['addr']
        if (k, g) in self.lit:
            m = sorted(self.lit[k, g])
            q = m[bisect.bisect_right(m, p) - 1]
            return self.lit[k, g][q] + p - q
        return self.at[k, g] + p

    def relocate(self, symbol):
        """apply every relocation; symbol(name) -> address"""
        n = collections.Counter()
        for g, p, k, s, v in self.todo_ptr:
            struct.pack_into('>I', self.fill[g], p, self.target(k, s, v))
            n['pointer literal'] += 1
        for k in self.L:
            o = self.objs[k]
            for s in o.o['sections']:
                g = key(s)
                if not s['size'] or g in STRINGS or g in POINTERS or s['flags'] & 0xff == 1:
                    assert g in POINTERS or not s['relocs']
                    continue
                f, a0 = self.fill[g], self.start[g]
                for _, r, pair in R.entries(s['relocs']):
                    t = R.type_name(r)
                    assert r['length'] == 2 and t not in R.UNSUPPORTED, (k, g, r)
                    q = self.at[k, g] - a0 + r['address']
                    w = struct.unpack('>I', f[q:q + 4])[0]
                    here = s['addr'] + r['address']
                    v = w if t == 'VANILLA' else R.split_value(t, w, pair) if t in ('HI22', 'LO10') else R.disp_of(t, w) + here
                    v &= 0xffffffff
                    if r['scattered']:
                        z = [z for z in o.o['sections'] if z['addr'] <= r['value'] < z['addr'] + z['size']]
                        assert len(z) == 1, (k, g, r)
                        a = self.target(k, z[0], r['value']) + v - r['value']
                    elif r['extern']:
                        a = symbol(o.o['symbols'][r['symbolnum']]['name']) + v
                    else:
                        a = self.target(k, o.o['sections'][r['symbolnum'] - 1], v)
                    a &= 0xffffffff
                    if t == 'VANILLA':
                        w = a
                    elif t in ('HI22', 'LO10'):
                        w = w & ~R.MASK[t] & 0xffffffff | R.split_field(t, a)
                    else:
                        d = R.disp_field(t, R.sign_extend((a - (self.at[k, g] + r['address'])) & 0xffffffff, 32))
                        assert d is not None, (k, g, r)
                        w = w & ~R.MASK[t] & 0xffffffff | d
                    struct.pack_into('>I', f, q, w)
                    n[t + (' scattered' if r['scattered'] else ' external' if r['extern'] else ' local')] += 1
        return dict(sorted(n.items()))


def mentions(objs, L, defined):
    return [(i, y['name'], y['value'] if y['kind'] == 'COMMON' else 0) for i, k in enumerate(L) for y in objs[k].ext if y['kind'] in ('UNDF', 'COMMON') and y['name'] not in defined]


def first_seen(M):
    out = {}
    for i, nm, _ in M:
        out.setdefault(nm, i)
    return out


def common(objs, L, W, end, defined):
    M = mentions(objs, L, defined)
    first, size = first_seen(M), collections.defaultdict(int)
    who = collections.defaultdict(list)
    for i, nm, v in M:
        size[nm] = max(size[nm], v)
        who[nm].append(i)
    place = dict((nm, a) for a, nm in W)
    nxt = {nm: (W[i + 1][0] if i + 1 < len(W) else end) for i, (a, nm) in enumerate(W)}
    seen = [nm for a, nm in W if nm in first]
    q = sorted(seen, key=lambda nm: (first[nm], nm))
    only = first_seen([m for m in M if m[2]])
    oq = sorted((nm for nm in seen if nm in only), key=lambda nm: (only[nm], nm))
    back = lambda z: sum(1 for x, y in zip(z, z[1:]) if place[y] < place[x])
    caps = {}
    pairs = [(x, y) for (_, x), (_, y) in zip(W, W[1:]) if size[x] and size[y]]
    for c in CAPS:
        fail = [(x, y) for x, y in pairs if up(place[x] + size[x], min(c or 1 << 30, 1 << (size[y] - 1).bit_length())) != place[y]]
        caps[str(c)] = len(fail)
    # a mention can be added to an object, not taken away (each is in the object with a relocation or a declaration): the latest object that can mention each name first,
    # going back from the last name; a name whose own first mention is late enough keeps it, so the names that need another mention are the fewest possible
    last, lim = {}, (len(L), '')
    for a, nm in reversed(W):
        p = first.get(nm, len(L) - 1)
        if not (p, nm) < lim:
            p = lim[0] if nm < lim[1] else lim[0] - 1
        last[nm], lim = p, (p, nm)
    odd = [nm for a, nm in W if last[nm] != first.get(nm)]
    out, lim = [], (-1, '')
    for a, nm in W:
        p = first[nm] if nm not in odd else lim[0] if nm > lim[1] else lim[0] + 1
        lim = (p, nm)
        if nm in odd:
            assert 0 <= p <= last[nm], 'this order has no answer: ' + nm
            out.append(dict(name=nm, address='%#x' % place[nm], first_mention=L[first[nm]] if nm in first else None, candidates=[L[x] for x in range(p, last[nm] + 1)], chosen=L[last[nm]]))
    f2 = dict(first)
    f2.update({nm: last[nm] for nm in odd})
    lay, a = {}, W[0][0]
    for nm in sorted(f2, key=lambda nm: (f2[nm], nm)):
        if nm not in place:
            continue
        z = size[nm] or nxt[nm] - place[nm]
        a = up(a, min(16, 1 << (z - 1).bit_length()))
        lay[nm] = a
        a += z
    return dict(names=len(W), mentioned=len(seen), with_size=sum(1 for a, nm in W if size[nm]), breaks_first_mention=back(q), breaks_common_only=back(oq), neighbour_pairs=len(pairs), failing_pairs_by_cap=caps,
                sizes_differ={nm: sorted(set(v for i, n2, v in M if n2 == nm and v)) for a, nm in W if len(set(v for i, n2, v in M if n2 == nm and v)) > 1},
                need_other_mention=out, layout_with_added_mentions=dict(names=len(lay), wrong=[nm for nm in lay if lay[nm] != place[nm]][:20], end='%#x' % a, end_original='%#x' % end)), first, who, size, nxt


def trees(names):
    rx = re.compile(rb'(?<![A-Za-z0-9_])(' + b'|'.join(re.escape(n[1:].encode()) for n in names) + rb')(?![A-Za-z0-9_])')
    out = {n: {} for n in names}
    for t in TREES:
        for d, ds, fs in os.walk(os.path.join(ROOT, t)):
            ds[:] = sorted(x for x in ds if not re.search('gpl|linux|\\.index\\.store|nextdev_private', x, re.I))
            for f in sorted(fs):
                p = os.path.join(d, f)
                if not re.search(r'\.(c|h|m|s|S|defs)$', f) or re.search('gpl|linux', f, re.I) or os.path.islink(p):
                    continue
                with open(p, 'rb') as z:
                    b = z.read()
                for i, line in enumerate(b.split(b'\n')):
                    for m in set(rx.findall(line)):
                        h = out['_' + m.decode()].setdefault(t, [0, []])
                        h[0] += 1
                        if len(h[1]) < 4:
                            h[1].append('%s:%d' % (os.path.relpath(p, os.path.join(ROOT, t)), i + 1))
    return out


def by_strings(objs, L, T, slots, img):
    """an object without __text that has strings: the slots at which the merged __cstring is the original one"""
    g, out = STRINGS[0], {}
    s = [s for s in img.o['sections'] if key(s) == g][0]
    want = img.data[s['offset']:s['offset'] + s['size']]
    for o, (lo, hi) in sorted(slots.items()):
        if not objs[o].size(g):
            continue
        good = []
        for h in range(lo, hi):
            q = [x for x in L if x != o]
            q.insert(q.index(T[h]) + 1, o)
            k = Link.__new__(Link)
            k.objs, k.L, k.lit, k.fill = objs, q, {}, {}
            k.merge_strings(g, 0, 1 << s['align'])
            if bytes(k.fill[g]) == want:
                good.append(T[h])
        out[o] = dict(after=good)
        if good:
            L = [x for x in L if x != o]
            L.insert(L.index(good[0]) + 1, o)
    return L, out


def section_table(k):
    sec = {}
    for g, s in k.isec.items():
        if g == '__DATA,__common':
            continue
        r = dict(start_ok=k.start[g] == s['addr'], end='%#x' % k.end[g], end_original='%#x' % (s['addr'] + s['size']), end_ok=k.end[g] == s['addr'] + s['size'], bytes=s['size'])
        if s['flags'] & 0xff != 1:
            w = k.img.data[s['offset']:s['offset'] + s['size']]
            r['differing_bytes'] = sum(a != b for a, b in zip(w, k.fill[g])) + abs(len(w) - len(k.fill[g]))
        sec[g] = r
    return sec


def survey():
    assert sha(ORIG) == ORIG_SHA
    objs, img = load(), Obj('mach_kernel', rb(ORIG))
    P, used = places(objs)
    L, free, T, slots = order(objs, P)
    osym = {y['name']: y for y in img.ext}
    L, strs = by_strings(objs, L, T, slots, img)
    L, strs = by_strings(objs, L, T, slots, img)          # once more: the slots found first may have been judged beside a wrong one
    plain = Link(objs, L, img)
    k = Link(objs, L, img, ADDED, GROUPS)
    J = collections.OrderedDict(plan=1094, decision='D415', limits='the objects, one order and the listed rules give these bytes; no ld was run; the header, the symbol table, the first address of each segment and the link command are not modelled; the two groups, the 60 bytes of __bss and the added mentions are inferred from the original; the addresses of __common names used for the relocations are those of the original; sizes of undeclared names come from distances')
    # layout
    wrong, unrec = [], []
    for (o, g), a in k.at.items():
        if g not in P[o]:
            unrec.append((o, g, '%#x' % a, objs[o].size(g)))
        elif P[o][g] != a:
            wrong.append((o, g, '%#x' % a, '%#x' % P[o][g]))
    defs = {}
    for o in L:
        for y in objs[o].ext:
            if y['kind'] in ('SECT', 'ABS'):
                assert y['name'] not in defs, y['name']
                s = objs[o].o['sections'][y['sect'] - 1] if y['kind'] == 'SECT' else None
                defs[y['name']] = k.target(o, s, y['value']) if s else y['value']
    com = [s for s in img.o['sections'] if s['sectname'] == '__common'][0]
    W = sorted((y['value'], n) for n, y in osym.items() if y['kind'] == 'SECT' and y['sect'] == com['index'])
    cpl = set(n for _, n in W)
    outside = {n: '%#x' % y['value'] for n, y in osym.items() if n not in defs and n not in cpl}
    assert all(osym[n]['kind'] == 'ABS' for n in outside)
    val = dict({n: osym[n]['value'] for n in outside}, **dict((n, a) for a, n in W))
    assert not set(val) & set(defs)
    val.update(defs)
    plain.relocate(lambda x: val[x])
    n = k.relocate(lambda x: val[x])
    J['order'] = dict(objects=len(L), with_text=len(T), link_order=L, without_text=free, slot_by_strings=strs)
    J['layout'] = dict(sections=section_table(k), relocations=n, added_fill=[list(x) for x in ADDED], groups=[dict(first=q[0], last=q[-1], objects=len(q)) for q in k.groups],
                       sections_without_groups_and_fill=section_table(plain),
                       places_different_without_groups_and_fill=[(o, g, '%#x' % a, '%#x' % P[o][g]) for (o, g), a in plain.at.items() if P[o].get(g, a) != a], places_checked=len(k.at) - len(unrec), places_different=wrong, places_not_recorded=unrec)
    # common
    J['common'], first, who, size, nxt = common(objs, L, W, com['addr'] + com['size'], set(defs))
    # does the slot of an object without __text matter for the order of __common?
    var, moved = {}, 0
    for o, (lo, hi) in sorted(slots.items()):
        for h in range(lo + 1, hi):
            q = [x for x in L if x != o]
            q.insert(q.index(T[h]) + 1, o)
            moved += 1
            m = common(objs, q, W, com['addr'] + com['size'], set(defs))[0]
            r = (m['breaks_first_mention'], [x['name'] for x in m['need_other_mention']])
            if r != (J['common']['breaks_first_mention'], [x['name'] for x in J['common']['need_other_mention']]):
                var.setdefault(o, []).append(dict(after=T[h], breaks=r[0], need_other_mention=len(r[1])))
    J['common']['other_slots'] = dict(tried=moved, different=var, mention_free_names={o: sorted(set(y['name'] for y in objs[o].ext if y['kind'] in ('UNDF', 'COMMON') and y['name'] not in defs)) for o in slots})
    # names
    miss = [n2 for _, n2 in W if not size[n2]] + sorted(outside)
    tr = trees(miss)
    J['names'] = collections.OrderedDict((n2, dict(address='%#x' % val[n2], section='__common' if n2 in cpl else 'absolute', to_next=nxt[n2] - val[n2] if n2 in cpl else None,
                                                    asked_by=[L[i] for i in sorted(set(who.get(n2, [])))], found=tr[n2])) for n2 in miss)
    # symbols
    J['symbols'] = dict(original=len(osym), objects_define=len(defs), only_in_objects=sorted(set(defs) - set(osym)), values_differ=[n2 for n2 in defs if n2 in osym and (defs[n2] != osym[n2]['value'] or osym[n2]['kind'] != 'SECT' and osym[n2]['kind'] != 'ABS')],
                        only_in_original=len([n2 for n2 in osym if n2 not in defs and not size[n2]]), original_kinds=dict(collections.Counter(y['kind'] for y in osym.values())),
                        object_absolute=sum(1 for o in L for y in objs[o].ext if y['kind'] == 'ABS'), private=sum(1 for o in L for y in objs[o].ext if y['type'] & 0x10))
    J['inputs'] = {p: sha(p) for p in [ORIG, RUN + '/run.cmd'] + used}
    h = hashlib.sha256()
    for o in sorted(objs):
        h.update(o.encode() + b' ' + hashlib.sha256(objs[o].data).hexdigest().encode() + b'\n')
    J['objects_sha256'] = h.hexdigest()
    J['tools'] = {f: sha('10_tools/reconstruction/' + f) for f in ('m7_sparc_survey.py', 'macho_obj.py', 'sparc_reloc.py')}
    return J


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    J = survey()
    with open(sys.argv[1], 'x') as f:
        json.dump(J, f, indent=1)
        f.write('\n')
    for g, r in J['layout']['sections'].items():
        print('%-28s' % g, r)
    print(J['order']['slot_by_strings'], len(J['layout']['places_different_without_groups_and_fill']))
    print(J['layout']['relocations'], 'places', J['layout']['places_checked'], 'different', J['layout']['places_different'], 'new', J['layout']['places_not_recorded'])
    c = J['common']
    print({k: v for k, v in c.items() if k not in ('need_other_mention', 'other_slots')})
    for x in c['need_other_mention']:
        print('  ', x['name'], x['address'], x['first_mention'], len(x['candidates']), x['candidates'][:6], x['chosen'])
    print(c['other_slots']['tried'], c['other_slots']['different'])
    print({k: v if not isinstance(v, list) else len(v) for k, v in J['symbols'].items()})


if __name__ == '__main__':
    main()
