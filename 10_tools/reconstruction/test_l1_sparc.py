#!/usr/bin/env python3
"""Tests of the SPARC relocation reader and L1 comparison (plan 791).

  test_l1_sparc.py OUT_DIR OTOOL_DIR M68K_IMAGE LIBCC_A REPORT.json

OUT_DIR is the out/ of the probe run; OTOOL_DIR holds the target's `otool -arch sparc -r/-rv` text.
"""
import collections, hashlib, json, os, re, shutil, struct, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import l1_sparc as L
import macho_obj as M
import sparc_reloc as R

PROBE = [('a.o', 'probe.out'), ('b.o', 'probe.out'), ('d.o', 'probe.out'), ('c.o', 'probe.out'), ('e.o', 'probe.out'),
         ('a-g.o', 'probe-g.out'), ('b-g.o', 'probe-g.out'), ('d-g.o', 'probe-g.out'), ('e-g.o', 'probe-g.out'), ('c.o', 'probe-g.out')]
NAMES = {'HI22': 'HI22', 'LO10': 'LO10', 'WDISP22': 'DISP22', 'WDISP30': 'DISP30', 'VANILLA': 'VANILLA', 'PAIR': 'PAIR'}


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def parse_r(text):
    out, cur = {}, None
    for l in text.splitlines():
        m = re.match(r'Relocation information \((\S+)\) (\d+) entries', l)
        if m:
            cur = out.setdefault(m.group(1), [])
            continue
        w = l.split()
        if cur is not None and len(w) == 7 and w[0] != 'address':
            cur.append((int(w[0], 16), int(w[1]), int(w[2]), w[3], int(w[4]), int(w[5]), int(w[6], 0)))
    return out


def ours_r(o):
    out = {}
    for s in o['sections']:
        if s['relocs']:
            out['%s,%s' % (s['segname'], s['sectname'])] = [
                (r['address'], int(r['pcrel']), r['length'], 'n/a' if r['scattered'] else str(int(r['extern'])), r['type'],
                 int(r['scattered']), r['value'] if r['scattered'] else r['symbolnum']) for r in s['relocs']]
    return out


def ar_members(blob):
    assert blob[:8] == b'!<arch>\n'
    off, res = 8, []
    while off < len(blob):
        h = blob[off:off + 60]
        name, size = h[:16].decode().strip(), int(h[48:58])
        body = blob[off + 60:off + 60 + size]
        if name.startswith('#1/'):
            n = int(name[3:])
            name, body = body[:n].rstrip(b'\0').decode(), body[n:]
        if name != '__.SYMDEF' and not name.startswith('__.SYMDEF'):
            res.append((name, body))
        off += 60 + size + (size & 1)
    return res


def sparc_slice(blob):
    assert struct.unpack('>I', blob[:4])[0] == 0xcafebabe
    for i in range(struct.unpack('>I', blob[4:8])[0]):
        c, sub, off, size, al = struct.unpack('>5I', blob[8 + 20 * i:28 + 20 * i])
        if c == R.CPU_SPARC:
            return blob[off:off + size]
    raise SystemExit('no sparc slice')


def split_members(text):
    out, cur = {}, None
    for l in text.splitlines():
        m = re.match(r'/lib/libcc\.a\((.+)\):$', l)
        if m:
            cur = out.setdefault(m.group(1), [])
        elif cur is not None:
            cur.append(l)
    return {k: '\n'.join(v) for k, v in out.items()}


def types_rv(text):
    out = {}
    cur = None
    for l in text.splitlines():
        m = re.match(r'Relocation information \((\S+)\)', l)
        if m:
            cur = out.setdefault(m.group(1), [])
            continue
        w = l.split()
        if cur is None or not w or w[0] == 'address':
            continue
        if w[0] in ('True', 'False') and len(w) > 3 and w[3] == 'PAIR':
            cur.append(('PAIR', int(w[-1], 16)))
        elif len(w) >= 6:
            cur.append((w[4], None))
    return out


def placements(img, op):
    """symbol placements, plus the same-named __OBJC sections of the image (the probe links one ObjC object)."""
    pl = L.placements_from_image(img, op)
    by = set(pl)
    o = M.read(op)
    for s in o['sections']:
        if s['segname'] == '__OBJC' and s['size'] and L.key(s) not in pl:
            t = [x for x in img.secs if x['segname'] == s['segname'] and x['sectname'] == s['sectname']]
            if len(t) == 1 and t[0]['size'] == s['size']:
                pl[L.key(s)] = t[0]['addr']
    return pl, by


def run(img_path, obj_path, extra=None):
    img = L.Image(img_path)
    pl, by = placements(img, obj_path)
    pl.update(extra or {})
    return L.compare(img, obj_path, pl, None, by)


def main():
    out, otd, m68k, libcc, rep = sys.argv[1:6]
    res = []

    def check(tid, what, ok, detail=''):
        res.append(dict(id=tid, what=what, ok=bool(ok), detail=str(detail)[:300]))
        print('%-4s %-5s %s %s' % ('ok' if ok else 'FAIL', tid, what, str(detail)[:150]))

    # G1 decoding against the target otool
    census = collections.Counter()
    for f in sorted({p[0] for p in PROBE}):
        o = M.read(os.path.join(out, f))
        a = parse_r(open(os.path.join(otd, f + '.r.txt')).read())
        check('D', '%s entries equal otool -r' % f, a == ours_r(o))
        rv = types_rv(open(os.path.join(otd, f + '.rv.txt')).read())
        exp = {}
        for s in o['sections']:
            if s['relocs']:
                exp['%s,%s' % (s['segname'], s['sectname'])] = [
                    (NAMES[R.type_name(r)], r['address'] if R.type_name(r) == 'PAIR' else None) for r in s['relocs']]
        check('D', '%s type names and PAIR parts equal otool -rv' % f, rv == exp,
              '' if rv == exp else [k for k in exp if rv.get(k) != exp[k]])
        for s in o['sections']:
            for _, e, p in R.entries(s['relocs']):
                census['%s %s len%d pcrel%d ext%d scat%d' % (s['sectname'], R.type_name(e), e['length'], e['pcrel'], bool(e.get('extern')), e['scattered'])] += 1
    blob = open(libcc, 'rb').read()
    mem = ar_members(sparc_slice(blob))
    r_txt, rv_txt = (split_members(open(os.path.join(otd, 'libcc.%s.txt' % t)).read()) for t in ('r', 'rv'))
    bad, n = [], 0
    for name, body in mem:
        o = M.parse(body)
        a = parse_r(r_txt.get(name, ''))
        v = types_rv(rv_txt.get(name, ''))
        e = {'%s,%s' % (s['segname'], s['sectname']): [(NAMES[R.type_name(r)], r['address'] if R.type_name(r) == 'PAIR' else None)
                                                         for r in s['relocs']] for s in o['sections'] if s['relocs']}
        n += sum(len(x) for x in e.values())
        if a != ours_r(o) or v != e:
            bad.append(name)
        for s in o['sections']:
            R.entries(s['relocs'])
    check('D', 'libcc.a SPARC members equal otool (%d members, %d entries)' % (len(mem), n), not bad and len(mem) == len(r_txt), bad[:6])
    # G2 positives
    for f, im in PROBE:
        r = run(os.path.join(out, im), os.path.join(out, f))
        check('P', '%s vs %s OBJECT_MATCH' % (f, im), r['object_verdict'] == 'OBJECT_MATCH', r['object_reasons'][:4])
    d = run(os.path.join(out, 'probe.out'), os.path.join(out, 'd.o'))
    lits = sum(s.get('literal_refs', 0) for s in d['sections'].values())
    check('P', 'd.o literal references were checked by content', lits > 0, lits)
    # negatives on copies of the link
    tmp = tempfile.mkdtemp(prefix='p791', dir='scratch/p791')
    A, IM = os.path.join(out, 'a.o'), os.path.join(out, 'probe.out')
    obj = M.read(A)
    text = [s for s in obj['sections'] if s['sectname'] == '__text'][0]
    data = [s for s in obj['sections'] if s['sectname'] == '__data'][0]
    img = L.Image(IM)
    pl, by = placements(img, A)

    def file_off(addr):
        for s in img.secs:
            if s['addr'] <= addr < s['addr'] + s['size']:
                return s['offset'] + addr - s['addr']
        raise SystemExit('no file offset')

    def mutate(name, addr, xor):
        p = os.path.join(tmp, name)
        b = bytearray(open(IM, 'rb').read())
        o = file_off(addr)
        v = struct.unpack('>I', b[o:o + 4])[0] ^ xor
        b[o:o + 4] = struct.pack('>I', v)
        open(p, 'wb').write(b)
        return p

    def sect_refs(r, k='__TEXT,__text'):
        return r['sections'][k]

    def rel_addr(s, a):
        return pl[L.key(s)] + a

    ents = R.entries(text['relocs'])
    by_t = collections.defaultdict(list)
    for i, r, p in ents:
        by_t[R.type_name(r)].append((i, r, p))
    covered = {r['address'] for _, r, _ in ents}
    plain = next(a for a in range(0, text['size'], 4) if a not in covered)

    def mut_check(tid, what, addr, xor, want_ref=None):
        p = mutate(tid + '.out', addr, xor)
        r = run(p, A)
        t = sect_refs(r)
        ok = r['object_verdict'] == 'NOT_MATCH' and (t['byte_differences'] or t['refs_differ'])
        if want_ref is not None:
            ok = ok and t['refs_differ'] == want_ref[0] and t['byte_differences'] == want_ref[1]
        check(tid, what, ok, {k: t.get(k) for k in ('byte_differences', 'refs_differ', 'refs_unverified')})

    mut_check('N1', 'word with no relocation changed', rel_addr(text, plain), 1)
    hi = next(r for _, r, _ in by_t['HI22'])
    lo = next(r for _, r, _ in by_t['LO10'])
    w30 = next(r for _, r, _ in by_t['WDISP30'])
    mut_check('N2', 'HI22 instruction bit outside the field', rel_addr(text, hi['address']), 1 << 22, (0, 1))
    mut_check('N3', 'LO10 bits 12..10 (outside the field)', rel_addr(text, lo['address']), 1 << 11, (0, 1))
    mut_check('N4', 'HI22 field', rel_addr(text, hi['address']), 1, (1, 0))
    mut_check('N5', 'LO10 field', rel_addr(text, lo['address']), 1, (1, 0))
    mut_check('N6', 'WDISP30 field', rel_addr(text, w30['address']), 1, (1, 0))
    p = mutate('N7.out', pl['__DATA,__data'] + data['relocs'][0]['address'], 1)
    r = run(p, A)
    check('N7', '__data VANILLA field', r['object_verdict'] == 'NOT_MATCH' and sect_refs(r, '__DATA,__data')['refs_differ'] == 1, r['object_reasons'][:2])
    # independent HI22 / LO10 of one local reference
    pairs = [(h, l) for _, h, _ in by_t['HI22'] for _, l, _ in by_t['LO10'] if not h['scattered'] and not l['scattered'] and not h['extern']
             and not l['extern'] and h['symbolnum'] == l['symbolnum'] and l['address'] == h['address'] + 4]
    h, l = pairs[0]
    mut_check('N8', 'HI22 of a reference changed alone', rel_addr(text, h['address']), 2, (1, 0))
    mut_check('N9', 'LO10 of the same reference changed alone', rel_addr(text, l['address']), 2, (1, 0))
    # WDISP22 in c.o
    C_ = os.path.join(out, 'c.o')
    co = M.read(C_)
    ct = [s for s in co['sections'] if s['sectname'] == '__text'][0]
    wd = next(r for _, r, _ in R.entries(ct['relocs']) if R.type_name(r) == 'WDISP22' and r['extern'])
    cpl, cby = placements(img, C_)
    p = os.path.join(tmp, 'N10.out')
    b = bytearray(open(IM, 'rb').read())
    o2 = file_off(cpl['__TEXT,__text'] + wd['address'])
    b[o2:o2 + 4] = struct.pack('>I', struct.unpack('>I', b[o2:o2 + 4])[0] ^ 1)
    open(p, 'wb').write(b)
    r = run(p, C_)
    check('N10', 'WDISP22 field (c.o)', r['object_verdict'] == 'NOT_MATCH' and r['sections']['__TEXT,__text']['refs_differ'] == 1)
    # moved target section
    r = L.compare(img, A, dict(pl, **{'__DATA,__data': pl['__DATA,__data'] + 8}), None, by)
    check('N11', 'target section moved', r['object_verdict'] == 'NOT_MATCH' and sect_refs(r)['refs_differ'] > 0)
    # external symbol value changed in the image symbol table
    b = bytearray(open(IM, 'rb').read())
    m = M.parse(bytes(b))
    d = b[:]
    lc = 28
    for _ in range(m['ncmds']):
        cmd, size = struct.unpack('>2I', d[lc:lc + 8])
        if cmd == 2:
            symoff, nsyms, stroff, strsize = struct.unpack('>4I', d[lc + 8:lc + 24])
        lc += size
    for k in range(nsyms):
        q = symoff + 12 * k
        strx, _, _, _, val = struct.unpack('>IBBhI', d[q:q + 12])
        if d[stroff + strx:d.index(b'\0', stroff + strx)] == b'_kr_b_data':
            b[q + 8:q + 12] = struct.pack('>I', val + 0x10)
    p = os.path.join(tmp, 'N12.out')
    open(p, 'wb').write(b)
    r = run(p, A)
    check('N12', 'external symbol value changed', r['object_verdict'] == 'NOT_MATCH' and sect_refs(r)['refs_differ'] > 0)
    # object PAIR changes: only those that change the result
    D = pl['__DATA,__data'] - data['addr']
    hp = next((i, rr, pp) for i, rr, pp in by_t['HI22'] if not rr['scattered'] and not rr['extern'] and rr['symbolnum'] == data['index'])
    i, rr, pp = hp
    insn = struct.unpack('>I', open(A, 'rb').read()[text['offset'] + rr['address']:text['offset'] + rr['address'] + 4])[0]
    V0 = ((insn & R.MASK['HI22']) << 10) | (pp['address'] & 0x3ff)
    new = next(n for n in range(1024) if ((V0 & ~0x3ff | n) + D) >> 10 != (V0 + D) >> 10)
    blob2 = bytearray(open(A, 'rb').read())
    q = text['reloff'] + 8 * i        # entries() returns the index of the PAIR for a paired entry
    w = struct.unpack('>I', blob2[q:q + 4])[0]
    blob2[q:q + 4] = struct.pack('>I', (w & ~0x3ff) | new)
    P_ = os.path.join(tmp, 'pair.o')
    open(P_, 'wb').write(blob2)
    r = run(IM, P_)
    check('N13', 'HI22 PAIR low bits that change the carry', r['object_verdict'] == 'NOT_MATCH' and sect_refs(r)['refs_differ'] == 1, new)

    def set_type(name, sec, idx, t):
        b2 = bytearray(open(A, 'rb').read())
        q2 = sec['reloff'] + 8 * idx + 4
        v = struct.unpack('>I', b2[q2:q2 + 4])[0]
        b2[q2:q2 + 4] = struct.pack('>I', (v & ~0xf) | t)
        p2 = os.path.join(tmp, name)
        open(p2, 'wb').write(b2)
        return p2

    def refuse(tid, what, fn, exc):
        try:
            fn()
            check(tid, what, False, 'no error')
        except exc as e:
            check(tid, what, True, e)

    i_hi = next(i for i, x, p in ents if R.type_name(x) == 'HI22' and p is not None)
    # the entry index of the PAIR that follows entry i_hi (entries() returns the index of the PAIR)
    refuse('R1', 'HI22 whose PAIR is replaced is refused', lambda: run(IM, set_type('r1.o', text, i_hi, 0)), R.RelocError)
    i_w = next(i for i, x, p in ents if R.type_name(x) == 'WDISP30')
    refuse('R2', 'stray PAIR is refused', lambda: run(IM, set_type('r2.o', text, i_w, 1)), R.RelocError)
    refuse('R3', 'object against a non-SPARC image is refused', lambda: L.compare(L.Image(m68k), A, {}), M.MachOError)
    r = run(IM, set_type('r4.o', text, i_w, 9))
    check('R4', 'unsupported type is unverified, never equal', r['object_verdict'] == 'NOT_MATCH' and sect_refs(r)['refs_unverified'] == 1, r['object_reasons'][:2])
    shutil.rmtree(tmp)
    # plan 793.8: inferred placement at the SPARC kernel address and the delta / displacement helpers
    check('I1', 'placed_delta: high image address (0x378 -> 0xf010f8f8)', L.placed_delta(0x378, (0xf010f8f8 - 0x378) % (1 << 32)) == 0xf010f8f8 - 0x378)
    check('I2', 'placed_delta: image below the object gives a negative delta', L.placed_delta(0x1000, (0x800 - 0x1000) % (1 << 32)) == -0x800)
    check('I3', 'WDISP22 modular displacement (source 0xfffffff0, target 0x10)',
          R.disp_field('WDISP22', L.signed32(0x10 - 0xfffffff0)) == (32 >> 2))
    HO = os.environ.get('L1S_HOST_OBJ')
    if HO:
        K = L.Image('03_original/sparc/binaries/mach_kernel')
        pl = L.placements_from_image(K, HO)
        r = L.compare(K, HO, pl, None, set(pl))
        dsec = r['sections'].get('__DATA,__data', {})
        check('I4', 'real kernel object: __DATA,__data inferred inside the image __data and OBJECT_MATCH',
              dsec.get('placement', '').startswith('inferred') and 0xf00fe000 <= (dsec.get('address') or 0) < 0xf00fe000 + 201204
              and r['object_verdict'] == 'OBJECT_MATCH', (dsec.get('placement'), dsec.get('address'), r['object_reasons'][:3]))
    # the original kernel
    K = L.Image('03_original/sparc/binaries/mach_kernel')
    n_sect = sum(1 for y in K.o['symbols'] if y['kind'] == 'SECT' and not y['stab'])
    check('O', 'original SPARC kernel read', K.o['cputype'] == 14 and K.o['endian'] == 'big' and len(K.secs) == 26 and n_sect == 4436,
          (K.o['cputype'], K.o['endian'], len(K.secs), n_sect))
    print(sum(1 for x in res if x['ok']), '/', len(res))
    json.dump(dict(plan='791', results=res, census=dict(sorted(census.items())),
                   tools={p: sha('10_tools/reconstruction/' + p) for p in ('sparc_reloc.py', 'l1_sparc.py', 'test_l1_sparc.py')},
                   inputs={f: sha(os.path.join(out, f)) for f in sorted({x for pair in PROBE for x in pair})},
                   libcc=dict(path=libcc, sha256=sha(libcc))), open(rep, 'w'), indent=1)
    sys.exit(0 if all(x['ok'] for x in res) else 1)


if __name__ == '__main__':
    main()
