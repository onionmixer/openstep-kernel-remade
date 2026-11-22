#!/usr/bin/env python3
"""m2_sparc_libs.py -- plan 801 (M2-SPARC-6): byte comparison of the SPARC original's __text helpers, libc and
millicode with the preserved SPARC library binaries (libcc.a, libcc_dynamic.a, System.sparc).

  python3 10_tools/reconstruction/m2_sparc_libs.py TABLE.tsv RECORD.json

1. libcc.a members whose external __text names are in the image: l1_sparc.py twice, (a) --place-from-image,
   (b) plus --place for the member __const when its bytes occur exactly once in the image __const.
2. Every image __text external name that System.sparc defines as an external __text name: comparison intervals
   (image: to the next distinct __text symbol address; System: to the next distinct external __text address) are
   classed EQUAL (same bytes), CALL_NAMES (only call words differ and every call in the interval resolves on both
   sides to intersecting names; System calls through __picsymbol_stub are resolved by LC_DYSYMTAB) or DIFFERS.
   An interval is a comparison span, not a function.
3. Image-only names of the front block (map runs 2-28): exact byte searches.  Order observation (LIS).
Classes are byte facts; they decide no source, object or name (plan 801.3).  Read-only apart from the outputs and
the ignored artifact directory 08_build/artifacts/m2p801/.
"""
import sys, os, json, csv, hashlib, struct, subprocess, difflib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
from m2_m68k_text_map import lis

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = '03_original/sparc/binaries/mach_kernel'
IMG_SHA = '287ababa091f5f64b42cad2d289f0e828d88127cba858ba8fe440f88ae65b8e1'
SYMS = '03_original/sparc/inventory/symbols.tsv'
UB = '03_original/x86/userland/binaries/'
LIBCC = UB + 'lib/libcc.a'
LIBCC_SHA = 'bccd689e3b5e7e8584857d2c589a32f9b567c78d01b00dc7502092ad12a2fda5'
LIBDYN = UB + 'lib/libcc_dynamic.a'
LIBDYN_SHA = '97e06997657cc32b21aeb57a4a4ee260a5590c2ac961e069e066e5372e382eb4'
SYS = UB + 'slices/System.sparc'
SYS_SHA = '48e7ccb17c9ef30f951f86d93277dae2ad1971156b2debfa2653c3ccaa9ba9dc'
SYSFAT = UB + 'NextLibrary/Frameworks/System.framework/Versions/A/System'
SYSFAT_SHA = 'a7fdc8ae3950bd58b25c735b2f9a057cc4a707511ac3865aafaffeed3641ba82'
D799 = '09_validation/reconstruction/m2-sparc-data-order-20261113.json'
D799_SHA = '4faa5eeaf26e29c78b264686b5a1ecc6eafad48dc57401c223a1dfeeb4dda300'
MAP = '06_reconstruction/sparc-text-map.tsv'
MAP_SHA = '670be68c75543fafdb414e09185709bfcb1fb954159178f5a3d9f58356b010ca'
FRONT_RUNS = (2, 28)
ART = '08_build/artifacts/m2p801'
CPU_SPARC = 14
INDIRECT_LOCAL, INDIRECT_ABS = 0x80000000, 0x40000000
S_SYMBOL_STUBS = 0x8
NOTE = '# plan 801: byte comparison with preserved SPARC library binaries; intervals are spans, not functions; no sources decided'


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def shab(b):
    return hashlib.sha256(b).hexdigest()


# ---- pure parts (tested by test_m2_sparc_libs.py) ----
def is_call(w):
    return w >> 30 == 1


def call_target(w, pc):
    d = w & 0x3fffffff
    if d & 0x20000000:
        d -= 0x40000000
    return (pc + 4 * d) & 0xffffffff


def branch_target(w, pc):
    """Bicc/FBfcc/CBccc target, or None for another word."""
    if w >> 30 != 0 or (w >> 22) & 7 not in (2, 6, 7):
        return None
    d = w & 0x3fffff
    if d & 0x200000:
        d -= 0x400000
    return (pc + 4 * d) & 0xffffffff


def words(b):
    assert len(b) % 4 == 0
    return [struct.unpack('>I', b[i:i + 4])[0] for i in range(0, len(b), 4)]


def stub_name(a, stub, ind, symname):
    """Name of the indirect symbol of the stub entry starting at a, or None (not a boundary, special, out of range)."""
    if not stub['addr'] <= a < stub['addr'] + stub['size'] or stub['r2'] <= 0:
        return None
    off = a - stub['addr']
    if off % stub['r2']:
        return None
    k = stub['r1'] + off // stub['r2']
    if k >= len(ind):
        return None
    i = ind[k]
    if i & (INDIRECT_LOCAL | INDIRECT_ABS):
        return None
    return symname.get(i)


def classify(a, b, pa, pb, names_a, names_b):
    """a, b: interval bytes at pa, pb; names_x(target) -> set of names.  -> (class, reason, all calls named)."""
    if len(a) != len(b):
        return 'DIFFERS', 'length %d vs %d' % (len(a), len(b)), None
    changed, named_all = False, True
    for k, (x, y) in enumerate(zip(words(a), words(b))):
        if is_call(x) and is_call(y):
            same = bool(names_a(call_target(x, pa + 4 * k)) & names_b(call_target(y, pb + 4 * k)))
            if x != y:
                changed = True
                if not same:
                    return 'DIFFERS', 'call names at +%#x' % (4 * k), False
            elif not same:
                named_all = False
            continue
        if x != y:
            return 'DIFFERS', 'word at +%#x' % (4 * k), None
    if not changed:
        return 'EQUAL', '', named_all
    if not named_all:
        return 'DIFFERS', 'unchanged call names', False
    return 'CALL_NAMES', '', True


def intervals(addrs, end):
    """{address: length to the next distinct address or end}."""
    s = sorted(set(addrs))
    return {v: (s[i + 1] if i + 1 < len(s) else end) - v for i, v in enumerate(s)}


def outside_targets(b, pc):
    n = 0
    for k, w in enumerate(words(b)):
        t = call_target(w, pc + 4 * k) if is_call(w) else branch_target(w, pc + 4 * k)
        if t is not None and not pc <= t < pc + len(b):
            n += 1
    return n


def find_all(hay, needle):
    out, p = [], hay.find(needle)
    while p >= 0:
        out.append(p)
        p = hay.find(needle, p + 1)
    return out


def similarity(a, b):
    m = difflib.SequenceMatcher(None, words(a), words(b), autojunk=False)
    return sum(x.size for x in m.get_matching_blocks())


# ---- file formats ----
def fat_slice(blob, cputype):
    magic, n = struct.unpack('>II', blob[:8])
    assert magic == 0xcafebabe and 8 + 20 * n <= len(blob)
    got = []
    for i in range(n):
        ct, cs, off, size, al = struct.unpack('>iiIII', blob[8 + 20 * i:28 + 20 * i])
        assert off + size <= len(blob)
        if ct == cputype:
            got.append((off, size))
    assert len(got) == 1, got
    off, size = got[0]
    return blob[off:off + size], off, size


def ar_members(sl):
    assert sl[:8] == b'!<arch>\n'
    p, out = 8, []
    while p < len(sl):
        h = sl[p:p + 60]
        assert len(h) == 60 and h[58:60] == b'`\n', p
        name, size = h[:16].decode().strip(), int(h[48:58])
        data = sl[p + 60:p + 60 + size]
        assert len(data) == size
        if name.startswith('#1/'):
            k = int(name[3:])
            name, data = data[:k].rstrip(b'\0').decode(), data[k:]
        out.append((name, data))
        p += 60 + size
        p += p & 1
    assert p == len(sl)
    return out


def raw_dylib(d):
    """Sections with reserved1/2 and the indirect symbol table, with bounds checks (macho_obj reads neither)."""
    magic, ct, cs, ft, ncmds, sizeofcmds, fl = struct.unpack('>7I', d[:28])
    assert magic == 0xfeedface and ct == CPU_SPARC and 28 + sizeofcmds <= len(d)
    p, secs, dys = 28, [], None
    for _ in range(ncmds):
        cmd, csz = struct.unpack('>II', d[p:p + 8])
        assert csz >= 8 and p + csz <= 28 + sizeofcmds
        if cmd == 1:
            nsects = struct.unpack('>I', d[p + 48:p + 52])[0]
            assert 56 + 68 * nsects <= csz
            for k in range(nsects):
                q = p + 56 + 68 * k
                addr, size, off, al, ro, nr, flg, r1, r2 = struct.unpack('>9I', d[q + 32:q + 68])
                secs.append(dict(sectname=d[q:q + 16].rstrip(b'\0').decode(), segname=d[q + 16:q + 32].rstrip(b'\0').decode(),
                                 addr=addr, size=size, flags=flg, r1=r1, r2=r2))
        elif cmd == 0xb:
            assert dys is None and csz >= 80
            f = struct.unpack('>18I', d[p + 8:p + 80])
            dys = (f[12], f[13])
        p += csz
    assert dys is not None
    off, n = dys
    assert off + 4 * n <= len(d)
    return secs, struct.unpack('>%dI' % n, d[off:off + 4 * n]), dys


def text_of(o):
    t = [s for s in o['sections'] if (s['segname'], s['sectname']) == ('__TEXT', '__text')]
    assert len(t) == 1
    return t[0]


def reader(d, s):
    def rd(a, n):
        assert s['addr'] <= a and a + n <= s['addr'] + s['size'], (hex(a), n)
        return d[s['offset'] + a - s['addr']:s['offset'] + a - s['addr'] + n]
    return rd


def check_inventory(o):
    rows = list(csv.DictReader(open(SYMS), delimiter='\t'))
    assert len(rows) == len(o['symbols'])
    for r, y in zip(rows, o['symbols']):
        mine = dict(index=str(y['index']), value='%#x' % y['value'], name=y['name'], type='%#x' % y['type'],
                    section=str(y['sect']), description=str(y['desc']), debug='1' if y['stab'] else '0',
                    defined_external='1' if y['ext'] and y['kind'] != 'UNDF' else '0')
        assert all(r[k] == v for k, v in mine.items()), (r, mine)
    return len(rows)


def run_l1(obj, place, out):
    cmd = [sys.executable, os.path.join(HERE, 'l1_sparc.py'), '--image', IMG, '--obj', obj, '--place-from-image', '--out', out]
    for k, v in place:
        cmd += ['--place', '%s=%#x' % (k, v)]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
    r = json.load(open(out))
    return dict(command=' '.join(cmd[1:]), object_verdict=r['object_verdict'], object_reasons=r['object_reasons'],
                placements={k: (None if v is None else '%#x' % v) for k, v in r['placements'].items()},
                sections={k: {x: v[x] for x in ('placement', 'size', 'byte_differences', 'refs_differ', 'refs_unverified')
                              if x in v} for k, v in r['sections'].items()},
                functions=[dict(names=f['names'], section=f['section'], verdict=f['verdict'], byte_differences=f['byte_differences'],
                                refs_differ=f['refs_differ'], refs_unverified=f['refs_unverified'],
                                image_range=['%#x' % x for x in f['image_range']]) for f in r['functions']])


def main(tsv_out, json_out):
    # 0. inputs
    for p, h in ((IMG, IMG_SHA), (LIBCC, LIBCC_SHA), (LIBDYN, LIBDYN_SHA), (SYS, SYS_SHA), (SYSFAT, SYSFAT_SHA),
                 (D799, D799_SHA), (MAP, MAP_SHA)):
        assert sha(p) == h, p
    idd = open(IMG, 'rb').read()
    io = macho_obj.parse(idd)
    sd = open(SYS, 'rb').read()
    so = macho_obj.parse(sd)
    fs, fo, fz = fat_slice(open(SYSFAT, 'rb').read(), CPU_SPARC)
    assert fs == sd
    assert so['filetype'] == 6 and so['cputype'] == CPU_SPARC
    ninv = check_inventory(io)

    it, st = text_of(io), text_of(so)
    iread, sread = reader(idd, it), reader(sd, st)
    iend, send = it['addr'] + it['size'], st['addr'] + st['size']
    isy = [y for y in io['symbols'] if y['kind'] == 'SECT' and not y['stab'] and y['sect'] == it['index']]
    assert all(y['ext'] for y in isy)
    iaddr = {}
    for y in isy:
        assert y['name'] not in iaddr
        iaddr[y['name']] = y['value']
    iint = intervals(iaddr.values(), iend)
    iname_at = collections.defaultdict(set)
    for y in isy:
        iname_at[y['value']].add(y['name'])
    ssy = [y for y in so['symbols'] if y['kind'] == 'SECT' and not y['stab'] and y['sect'] == st['index']]
    saddr = {}
    for y in ssy:
        if y['ext']:
            assert y['name'] not in saddr
            saddr[y['name']] = y['value']
    sint = intervals(saddr.values(), send)
    sname_at = collections.defaultdict(set)
    slocal_at = collections.defaultdict(list)
    for y in ssy:
        sname_at[y['value']].add(y['name'])
        if not y['ext']:
            slocal_at[y['value']].append(y['name'])
    secs, ind, dys = raw_dylib(sd)
    stubs = [s for s in secs if s['sectname'] == '__picsymbol_stub']
    assert len(stubs) == 1
    stub = stubs[0]
    assert stub['flags'] & 0xff == S_SYMBOL_STUBS and stub['r2'] > 0 and stub['size'] % stub['r2'] == 0
    assert stub['r1'] + stub['size'] // stub['r2'] <= len(ind)
    nspecial = sum(1 for x in ind if x & (INDIRECT_LOCAL | INDIRECT_ABS))
    nout = sum(1 for x in ind if not x & (INDIRECT_LOCAL | INDIRECT_ABS) and x >= len(so['symbols']))
    symname = {y['index']: y['name'] for y in so['symbols']}

    def names_i(t):
        return iname_at.get(t, set())

    def names_s(t):
        if stub['addr'] <= t < stub['addr'] + stub['size']:
            n = stub_name(t, stub, ind, symname)
            return {n} if n else set()
        return sname_at.get(t, set())

    rec799 = json.load(open(D799))
    unnamed = sorted(int(x['address'], 16) for x in rec799['unnamed'])
    refs = [(int(q[0], 16), int(q[2], 16)) for q in rec799['references']]

    mrows = [r for r in csv.DictReader((l for l in open(MAP) if not l.startswith('#')), delimiter='\t')]
    front = [r for r in mrows if FRONT_RUNS[0] <= int(r['run']) <= FRONT_RUNS[1]]
    flo, fhi = int(front[0]['start'], 16), int(front[-1]['end_upper'], 16)
    assert all(int(a['end_upper'], 16) == int(b['start'], 16) for a, b in zip(front, front[1:]))

    def containing(a):
        c = [v for v in iint if v <= a < v + iint[v]]
        return sorted(iname_at[c[0]]) if c else []

    # 1. unpack
    libs = {}
    for tag, path in (('libcc', LIBCC), ('libcc_dynamic', LIBDYN)):
        sl, off, size = fat_slice(open(path, 'rb').read(), CPU_SPARC)
        mem = ar_members(sl)
        d = os.path.join(ART, tag + '-sparc')
        os.makedirs(d, exist_ok=True)
        lst = []
        for name, data in mem:
            p = os.path.join(d, name)
            if os.path.exists(p):
                assert open(p, 'rb').read() == data, 'different file exists: ' + p
            else:
                open(p, 'wb').write(data)
            lst.append([name, len(data), shab(data)])
        libs[tag] = dict(slice_offset=off, slice_size=size, members=lst, dir=d, data=dict(mem))

    def member_info(data):
        o = macho_obj.parse(data)
        tx = [s for s in o['sections'] if s['sectname'] == '__text']
        defs = [y['name'] for y in o['symbols'] if y['kind'] == 'SECT' and not y['stab'] and y['ext']
                and tx and y['sect'] == tx[0]['index']]
        return o, (tx[0] if tx else None), defs

    # 2. libcc members: L1
    l1dir = os.path.join(ART, 'l1')
    os.makedirs(l1dir, exist_ok=True)
    ic = [s for s in io['sections'] if (s['segname'], s['sectname']) == ('__TEXT', '__const')][0]
    icb = idd[ic['offset']:ic['offset'] + ic['size']]
    l1 = {}
    for name, data in libs['libcc']['data'].items():
        if name.startswith('__.SYMDEF'):
            continue
        o, tx, defs = member_info(data)
        hit = [n for n in defs if n in iaddr]
        if not hit:
            continue
        objp = os.path.join(libs['libcc']['dir'], name)
        ent = dict(names=hit, text_size=tx['size'], image=[['%#x' % iaddr[n], iint[iaddr[n]]] for n in hit],
                   undefined=sorted(y['name'] for y in o['symbols'] if y['kind'] == 'UNDF' and not y['stab']))
        ent['a'] = run_l1(objp, [], os.path.join(l1dir, name + '.a.json'))
        place, cev = [], []
        for s in o['sections']:
            if s['sectname'] == '__const' and s['size']:
                b = data[s['offset']:s['offset'] + s['size']]
                hits = find_all(icb, b)
                ev = dict(section='%s,%s' % (s['segname'], s['sectname']), size=s['size'], sha256=shab(b),
                          hits=['%#x' % (ic['addr'] + h) for h in hits], whole_file_hits=len(find_all(idd, b)))
                if len(hits) == 1:
                    a = ic['addr'] + hits[0]
                    place.append((ev['section'], a))
                    ev['referenced_by'] = sorted({n for f, v in refs if v == a for n in containing(f)})
                    ev['reference_sites'] = ['%#x' % f for f, v in refs if v == a]
                    ev['image_names_at'] = sorted(y['name'] for y in io['symbols'] if not y['stab'] and y['value'] == a)
                cev.append(ev)
        ent['const'] = cev
        ent['b'] = run_l1(objp, place, os.path.join(l1dir, name + '.b.json')) if place else None
        tb = data[tx['offset']:tx['offset'] + 24]
        ent['text_head24_hits'] = len(find_all(idd, tb))
        l1[name] = ent
    dyn = {}
    for name, data in libs['libcc_dynamic']['data'].items():
        if name.startswith('__.SYMDEF') or name not in l1:
            continue
        o, tx, defs = member_info(data)
        so_, stx, _ = member_info(libs['libcc']['data'][name])
        dyn[name] = dict(stub=any(s['sectname'] == '__picsymbol_stub' for s in o['sections']), text_size=tx['size'],
                         text_equals_libcc=data[tx['offset']:tx['offset'] + tx['size']] ==
                         libs['libcc']['data'][name][stx['offset']:stx['offset'] + stx['size']])

    # 4. System.sparc comparison
    rows, cls = [], collections.Counter()
    mism = []
    common = sorted((n for n in iaddr if n in saddr), key=lambda n: (iaddr[n], n))
    sext_sorted = sorted(sint)
    for n in common:
        v, sv = iaddr[n], saddr[n]
        il, sl = iint[v], sint[sv]
        a, b = iread(v, il), sread(sv, sl)
        c, why, named = classify(a, b, v, sv, names_i, names_s)
        cls[c] += 1
        locs = [[ '%#x' % x, nm] for x in sorted(slocal_at) if sv < x < sv + sl for nm in slocal_at[x]]
        row = dict(name=n, image='%#x' % v, image_bytes=il, front=flo <= v < fhi, system='%#x' % sv, system_bytes=sl,
                   cls=c, reason=why, calls_named=named, system_locals=locs,
                   unnamed_entries=sum(1 for u in unnamed if v < u < v + il),
                   outside_targets=outside_targets(a, v), aligned_equal_words=similarity(a, b), image_words=il // 4,
                   alias=sorted(iname_at[v] - {n}))
        if why.startswith('call names'):
            k = int(why.split('+')[1], 16)
            x, y = words(a)[k // 4], words(b)[k // 4]
            ti, ts = call_target(x, v + k), call_target(y, sv + k)
            mism.append(dict(name=n, at='%#x' % (v + k), image_target='%#x' % ti, image_names=sorted(names_i(ti)),
                             system_names=sorted(names_s(ts)), system_target_local=bool(slocal_at.get(ts))))
        rows.append(row)

    # 5. measurement: next System external function
    cross = []
    for n in common:
        sv = saddr[n]
        i = sext_sorted.index(sv)
        if i + 1 >= len(sext_sorted):
            continue
        nv = sext_sorted[i + 1]
        nn = sorted(x for x in sname_at[nv] if x in saddr)
        a = iread(iaddr[n], iint[iaddr[n]])
        b = sread(nv, sint[nv])
        c, why, named = classify(a, b, iaddr[n], nv, names_i, names_s)
        if c != 'DIFFERS':
            cross.append(dict(image_name=n, system_names=nn, cls=c, bytes=len(a)))

    # 6. image-only names in the front block
    hay = {'System.sparc __text': sd[st['offset']:st['offset'] + st['size']]}
    for tag in ('libcc', 'libcc_dynamic'):
        parts = []
        for name, data in libs[tag]['data'].items():
            if name.startswith('__.SYMDEF'):
                continue
            o, tx, _ = member_info(data)
            if tx:
                parts.append(data[tx['offset']:tx['offset'] + tx['size']])
        hay[tag + ' member __text'] = parts
    only = []
    for v in sorted(iint):
        if not flo <= v < fhi:
            continue
        ns = sorted(iname_at[v])
        if any(n in saddr for n in ns):
            continue
        b = iread(v, iint[v])
        ent = dict(names=ns, image='%#x' % v, bytes=len(b), searches={})
        for tag, h in hay.items():
            for lab, needle in (('full', b), ('head24', b[:24])):
                hs = [p for x in (h if isinstance(h, list) else [h]) for p in find_all(x, needle)]
                ent['searches']['%s %s' % (tag, lab)] = [len(hs), sum(1 for p in hs if p % 4 == 0)]
        only.append(ent)

    # 7. order
    fr = [r for r in rows if r['front']]
    seq = [int(r['system'], 16) for r in fr]
    keep = lis(seq)
    order = dict(names=len(fr), lis=len(keep), outside=[fr[i]['name'] for i in range(len(fr)) if i not in set(keep)])

    # outputs
    summary = dict(inventory_rows=ninv, system_fat_slice=[fo, fz], stub=dict(addr='%#x' % stub['addr'], size=stub['size'],
                   reserved1=stub['r1'], entry=stub['r2'], indirect_offset=dys[0], indirect_count=dys[1],
                   special=nspecial, out_of_range=nout),
                   front=['%#x' % flo, '%#x' % fhi, fhi - flo, len(front)], common=len(common), classes=dict(cls),
                   class_bytes={k: sum(r['image_bytes'] for r in rows if r['cls'] == k) for k in cls},
                   front_classes=dict(collections.Counter(r['cls'] for r in fr)),
                   call_name_mismatches=len(mism), cross_name_accepted=len(cross),
                   libcc_l1={n: [e['a']['object_verdict'], e['b']['object_verdict'] if e['b'] else None] for n, e in l1.items()},
                   image_only_front=len(only), order=dict(names=order['names'], lis=order['lis']))
    tools = {p: sha(p) for p in (os.path.join(HERE, x) for x in ('m2_sparc_libs.py', 'l1_sparc.py', 'sparc_reloc.py',
                                                                  'l1_compare.py', 'macho_obj.py', 'm2_m68k_text_map.py'))}
    tools = {os.path.relpath(k): v for k, v in tools.items()}
    rec = dict(plan=801, note=NOTE[2:], summary=summary,
               inputs={p: sha(p) for p in (IMG, SYMS, LIBCC, LIBDYN, SYS, SYSFAT, D799, MAP)}, tools=tools,
               libraries={t: dict(slice_offset=x['slice_offset'], slice_size=x['slice_size'], dir=x['dir'], members=x['members'])
                          for t, x in libs.items()},
               libcc_l1=l1, libcc_dynamic=dyn, comparison=rows, call_name_mismatches=mism, cross_name_accepted=cross,
               image_only_front=only, order=order)
    with open(json_out, 'w') as f:
        f.write(json.dumps(rec, indent=1, sort_keys=True) + '\n')
    l1n = {n: e for e in l1.values() for n in e['names']}
    with open(tsv_out, 'w') as f:
        f.write(NOTE + '\n')
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(['name', 'image', 'image_bytes', 'front', 'target', 'system', 'system_bytes', 'class', 'reason',
                    'system_locals', 'unnamed_entries', 'outside_targets', 'aligned_equal_words', 'libcc_l1_a', 'libcc_l1_b'])
        allrows = [(int(r['image'], 16), r['name'], r) for r in rows] + \
                  [(int(e['image'], 16), e['names'][0], dict(e, only=True)) for e in only]
        for v, n, r in sorted(allrows, key=lambda x: (x[0], x[1])):
            lc = l1n.get(n)
            la = lc['a']['object_verdict'] if lc else ''
            lb = (lc['b']['object_verdict'] if lc['b'] else '') if lc else ''
            if r.get('only'):
                w.writerow([','.join(r['names']), r['image'], r['bytes'], 1, 'none', '', '', 'IMAGE_ONLY', '', '', '', '', '', la, lb])
            else:
                w.writerow([n, r['image'], r['image_bytes'], int(r['front']), 'System.sparc', r['system'], r['system_bytes'],
                            r['cls'], r['reason'], len(r['system_locals']), r['unnamed_entries'], r['outside_targets'],
                            r['aligned_equal_words'], la, lb])
    print(json.dumps(summary, indent=1, sort_keys=True))


if __name__ == '__main__':
    main(*sys.argv[1:])
