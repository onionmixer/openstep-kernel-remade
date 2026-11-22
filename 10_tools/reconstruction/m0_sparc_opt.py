#!/usr/bin/env python3
"""m0_sparc_opt.py -- plan 793 (M0-SPARC-3): which compile options does the SPARC kernel need?
The m68k method of plans 413/414 moved to SPARC (D182: m0_m68k_l1.py / m0_m68k_cause.py are not changed;
their arch-neutral helpers read_i and lines_by_source are imported).

  python3 10_tools/reconstruction/m0_sparc_opt.py stage
  python3 10_tools/reconstruction/m0_sparc_opt.py select TARGETS.json PP.cmd
  python3 10_tools/reconstruction/m0_sparc_opt.py ppcheck RUN_ID TARGETS.json PPCHECK.json
  python3 10_tools/reconstruction/m0_sparc_opt.py gridcmd TARGETS.json RUN_ID VARIANTS OUT.cmd
  python3 10_tools/reconstruction/m0_sparc_opt.py grid TARGETS.json RID:VARIANTS[,RID:VARIANTS...] WORKDIR REPORT.json

stage    s6l4-g1a-stage (manifest-checked) copied to m0p793-stage; the SDK SPARC headers of the six areas used for m68k
         (architecture, ansi, bsd, bsd/rpc, kernserv, mach) added next to their i386 counterparts; no file replaced.
select   plan-409 objects: grade A, not ObjC, OBJECT_MATCH in the x86 self-test and the i386 mk-183.34 slice, built in
         build group G1 (s6l4-g1a), external __TEXT,__text symbols all defined in the SPARC original, a .c outside an
         i386 directory, every i386 header an SDK copy with an SDK sparc counterpart, and the optimization triple
         '-g -O3 -fno-omit-frame-pointer' exactly once in the compile line.  Writes the funnel, the targets and the -E
         command file (i386 and sparc).
ppcheck  .i comparison (markers followed): identical / arch_only / expansion / source_structural, plus header
         conditional-structure lines (plan 414 method) outside the i386/ and sparc/ directories.
gridcmd  compile commands for the variants named (V0..V11 as plan 414); '-fwritable-strings' is removed only where
         present, and commands identical to another variant's are listed.
grid     strict L1 (l1_sparc, --place-from-image) and masked external-span comparison of every variant against the
         SPARC original; determinism between runs that built the same variant; diagnostics compared across variants.
"""
import sys, os, re, json, csv, shutil, hashlib, difflib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
import l1_sparc as L
import sparc_reloc as R
import m0_m68k_l1 as P413          # read_i, MARK (arch-neutral)
import m0_m68k_cause as P414       # lines_by_source (arch-neutral)

REC = '09_validation/reconstruction/m0-i386-18334-l1-20261009.json'
BASE_STAGE = '08_build/runs/tools/s6l4-g1a-stage'
BASE_RUN = '08_build/runs/s6l4-g1a'
STAGE = '08_build/runs/tools/m0p793-stage'
SDK = '08_build/artifacts/m0p792/sdk-sparc'
SDK_SHA = '08_build/artifacts/m0p792/sdk-sparc.target-sha.txt'
SDK_ROOT = '/NextDeveloper/Headers/'
SDK_MAP = {'architecture': 'components/architecture', 'ansi': 'nextdev/ansi', 'bsd': 'src/bsd',
           'bsd/rpc': 'src/bsd/rpc', 'kernserv': 'src/kernserv', 'mach': 'src/mach'}
IMG = '03_original/sparc/binaries/mach_kernel'
IMG_SHA = '287ababa091f5f64b42cad2d289f0e828d88127cba858ba8fe440f88ae65b8e1'
SYMS = '03_original/sparc/inventory/symbols.tsv'
TEXT = '__TEXT,__text'
TRIPLE = '-g -O3 -fno-omit-frame-pointer'
WS = '-fwritable-strings'
VARIANTS = collections.OrderedDict([
    ('V0', '-g -O3 -fno-omit-frame-pointer'), ('V1', '-g -O2'), ('V2', '-g -O2 -fno-omit-frame-pointer'),
    ('V3', '-g -O3'), ('V4', '-g -O'), ('V5', '-O3'), ('V6', '-O2'),
    ('V7', '-g -O3 -fno-omit-frame-pointer -fno-builtin'),
    ('V8', '-O3 -fno-omit-frame-pointer'), ('V9', '-O2 -fno-omit-frame-pointer'),
    ('V10', '-g -O2'), ('V11', '-g -O3 -fno-omit-frame-pointer')])
DROP = {'V10': [WS], 'V11': [WS]}
ARCH_WORD = re.compile(r'\b(i386|__i386__|sparc|__sparc__|m68k|mc68000|__BIG_ENDIAN__|__LITTLE_ENDIAN__|BYTE_ORDER|hppa|ppc|__ppc__|__ARCHITECTURE__|__TARGET_ARCHITECTURE__)\b')
sha = P413.sha


def base_manifest():
    m = json.load(open(BASE_STAGE + '.manifest.json'))
    for e in m['files']:
        assert sha(os.path.join(BASE_STAGE, e[0])) == e[2], e[0]
    return m


def sdk_files():
    out, skipped = [], []
    for l in open(SDK_SHA):
        if not l.strip():
            continue
        h, sz, p = l.split()
        assert p.startswith(SDK_ROOT)
        rel = p[len(SDK_ROOT):]
        loc = os.path.join(SDK, rel)
        assert sha(loc) == h and os.path.getsize(loc) == int(sz), loc
        area, arch, name = rel.rsplit('/', 2)
        assert arch == 'sparc', rel
        if area not in SDK_MAP:
            skipped.append(rel)
            continue
        out.append((rel, h, os.path.join(SDK_MAP[area], 'sparc', name)))
    n = sum(len(f) for _, _, f in os.walk(SDK))
    assert n == len(out) + len(skipped), (n, len(out), len(skipped))
    return out, skipped


def cmd_stage():
    m = base_manifest()
    assert not os.path.exists(STAGE), STAGE
    files, skipped = sdk_files()
    shutil.copytree(BASE_STAGE, STAGE, symlinks=True)
    added, kept = [], []
    for rel, h, dst in files:
        assert os.path.isdir(os.path.join(STAGE, os.path.dirname(dst).rsplit('/', 1)[0], 'i386')), dst
        p = os.path.join(STAGE, dst)
        if os.path.exists(p):
            assert sha(p) == h, 'different file already at ' + dst
            kept.append([dst, SDK_ROOT + rel, h])
            continue
        os.makedirs(os.path.dirname(p), exist_ok=True)
        shutil.copyfile(os.path.join(SDK, rel), p)
        assert sha(p) == h
        added.append([dst, SDK_ROOT + rel, h])
    man = dict(plan=793, base=BASE_STAGE, base_manifest_sha256=sha(BASE_STAGE + '.manifest.json'),
               sdk_list=SDK_SHA, sdk_list_sha256=sha(SDK_SHA), added=added, already_present=kept, sdk_not_staged=skipped,
               files=[e[:3] for e in m['files']] + [[a, 'real machine ' + s, h] for a, s, h in added])
    on_disk = sorted(os.path.relpath(os.path.join(r, f), STAGE) for r, _, fs in os.walk(STAGE) for f in fs)
    assert on_disk == sorted(e[0] for e in man['files']), 'stage content differs from manifest'
    for e in man['files']:
        assert sha(os.path.join(STAGE, e[0])) == e[2], e[0]
    json.dump(man, open(STAGE + '.manifest.json', 'w'), indent=1)
    print('stage', STAGE, 'files', len(man['files']), 'added', len(added), 'already present', len(kept), 'not staged', len(skipped))


def run_lines():
    return [l.split() for l in open(os.path.join(BASE_RUN, 'run.cmd')).read().splitlines() if l.startswith('RUN ')]


def cmd_select(out_json, pp_cmd):
    rec = json.load(open(REC))
    slice_objs = rec['slice']['objects']
    self_v = {o['object']: o['verdict'] for o in rec['selftest']['objects']}
    spc = {r['name'] for r in csv.DictReader(open(SYMS), delimiter='\t') if r['defined_external'] == '1'}
    bman = {e[0]: e for e in base_manifest()['files']}
    sman = json.load(open(STAGE + '.manifest.json'))
    sdk_added = {e[0] for e in sman['added']} | {e[0] for e in sman['already_present']}
    runs = run_lines()
    by_out, by_mdep = {}, {}
    for i, w in enumerate(runs):
        o = w[w.index('-o') + 1] if '-o' in w else None
        if '-M' in w:
            by_mdep.setdefault(w[-1], []).append(i)
        elif o:
            by_out[os.path.basename(o)] = i
    funnel = collections.OrderedDict(plan409_objects=len(slice_objs))
    targets, excluded = [], []
    step = collections.Counter()
    first_header = collections.Counter()
    for o in slice_objs:
        def drop(why):
            excluded.append(dict(object=o['object'], why=why))
            step[why.split(':')[0]] += 1
        if not (o['grade'] == 'A' and not o['objc'] and o['verdict'] == 'OBJECT_MATCH'
                and self_v.get(o['object']) == 'OBJECT_MATCH'):
            drop('not A/non-ObjC/OBJECT_MATCH in both')
            continue
        assert sha(o['obj']) == o['obj_sha256'], o['object']
        ob = macho_obj.parse(open(o['obj'], 'rb').read())
        tidx = [s['index'] for s in ob['sections'] if (s['segname'], s['sectname']) == ('__TEXT', '__text')]
        ext = [y['name'] for y in ob['symbols'] if y['kind'] == 'SECT' and not y['stab'] and y.get('ext') and y['sect'] in tidx]
        if not ext:
            drop('no external __text symbol')
            continue
        miss = [n for n in ext if n not in spc]
        if miss:
            drop('external __text symbol not in the SPARC original: ' + ','.join(miss[:3]))
            continue
        base = os.path.basename(o['obj'])
        if base not in by_out:
            drop('not in build group G1 (s6l4-g1a): ' + o['obj'])
            continue
        line = runs[by_out[base]]
        src = line[-3] if line[-2] == '-o' else None
        assert src and line[line.index('-c') + 1] == src, base
        if not src.endswith('.c'):
            drop('not a .c source')
            continue
        if '/i386/' in src:
            drop('source in an i386 directory')
            continue
        mi = by_mdep[src]
        assert len(mi) == 1, src
        txt = open(os.path.join(BASE_RUN, 'out', '_log', '%02d.out' % mi[0])).read().replace('\\\n', ' ')
        tgt, deps = txt.split(':', 1)
        assert tgt.strip() == os.path.basename(src)[:-2] + '.o', (tgt, src)
        deps = deps.split()
        assert deps[0] == src
        bad = []
        for d in deps:
            if '/i386/' not in d:
                continue
            rel = d[len('src/'):]
            note = bman[rel][3] if len(bman[rel]) > 3 else ''
            if 'real machine /NextDeveloper/Headers/' not in note:
                bad.append('not an SDK copy ' + rel)
            elif rel.replace('/i386/', '/sparc/') not in sdk_added:
                bad.append('no SDK sparc counterpart ' + rel)
        if bad:
            first_header[bad[0]] += 1
            drop('i386 header: ' + bad[0])
            continue
        joined = ' '.join(line)
        if joined.count(' %s ' % TRIPLE) != 1:
            drop('optimization triple not exactly once')
            continue
        targets.append(dict(object=o['object'], source=o['source'], obj_i386=o['obj'], obj_i386_sha256=o['obj_sha256'],
                            base=base[:-2], src=src, line=line, run_line=by_out[base], ext_text_symbols=ext, deps=deps,
                            writable_strings=(WS in line),
                            text_size=sum(s['size'] for s in ob['sections'] if s['index'] in tidx)))
    funnel['excluded'] = dict(step)
    funnel['first_failing_header'] = dict(first_header.most_common(12))
    funnel['targets'] = len(targets)
    funnel['target_text_bytes'] = sum(t['text_size'] for t in targets)
    funnel['targets_without_writable_strings'] = [t['object'] for t in targets if not t['writable_strings']]
    Lc = ['# m0p793-pp: plan 793 preprocessing of %d objects for i386 and sparc (m0_sparc_opt.py select)' % len(targets)]
    E = []
    for t in targets:
        for arch in ('i386', 'sparc'):
            w = list(t['line'])
            assert w[:4] == ['RUN', '/bin/cc', '-arch', 'i386'] and w.count('-c') == 1
            w[3] = arch
            w[w.index('-c')] = '-E'
            w[-1] = 'stage/%s.%s.i' % (t['base'], arch)
            Lc.append(' '.join(w))
            E.append('EXPECT %s.%s.i' % (t['base'], arch))
    open(pp_cmd, 'w').write('\n'.join(Lc + E) + '\n')
    json.dump(dict(plan=793, record=REC, record_sha256=sha(REC), stage_manifest_sha256=sha(STAGE + '.manifest.json'),
                   base_run_cmd_sha256=sha(os.path.join(BASE_RUN, 'run.cmd')), funnel=funnel,
                   excluded=excluded, targets=targets), open(out_json, 'w'), indent=1)
    print(json.dumps(funnel, indent=1))


def is_arch(f):
    return f is not None and ('/i386/' in f or '/sparc/' in f)


def cmd_ppcheck(rid, tj, pj):
    rdir = os.path.join('08_build/runs', rid)
    T = json.load(open(tj))['targets']
    rows = []
    for t in T:
        a = os.path.join(rdir, 'out', t['base'] + '.i386.i')
        b = os.path.join(rdir, 'out', t['base'] + '.sparc.i')
        A, B = P413.read_i(a), P413.read_i(b)
        sm = difflib.SequenceMatcher(None, [x[1] for x in A], [x[1] for x in B], autojunk=False)
        files, nd, src = collections.Counter(), 0, collections.Counter()
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op == 'equal':
                continue
            for f, _ in A[i1:i2] + B[j1:j2]:
                files[f] += 1
                nd += 1
                if f == t['src']:
                    src['replaced' if op == 'replace' and i2 - i1 == j2 - j1 else 'structural'] += 1
        shared = sorted(f for f in files if not is_arch(f))
        words = ['%d: %s' % (n, l.strip()[:120]) for n, l in enumerate(open(os.path.join(STAGE, t['src'][len('src/'):]), errors='replace'), 1)
                 if ARCH_WORD.search(l)]
        k = ('identical' if not nd else 'arch_only' if not shared else 'source_structural' if src['structural'] else 'expansion')
        la, lb = P414.lines_by_source(a), P414.lines_by_source(b)
        struct = collections.defaultdict(list)
        for kk in sorted(set(la) | set(lb), key=lambda kk: (kk[0] or '', kk[1])):
            if is_arch(kk[0]) or (kk in la) == (kk in lb):
                continue
            struct[kk[0]].append(dict(line=kk[1], only='i386' if kk in la else 'sparc'))
        rows.append(dict(object=t['object'], i386=a, i386_sha256=sha(a), sparc=b, sparc_sha256=sha(b), lines=[len(A), len(B)],
                         differing_lines=nd, klass=k, source_lines=dict(src), source_arch_words=words, shared_files=shared,
                         header_structural={f: v for f, v in struct.items()}))
    S = dict(klass=dict(collections.Counter(r['klass'] for r in rows)),
             header_structural_objects=sum(1 for r in rows if r['header_structural']),
             header_structural_files=dict(collections.Counter(f for r in rows for f in r['header_structural'])),
             source_arch_words_objects=[r['object'] for r in rows if r['source_arch_words']])
    json.dump(dict(plan=793, run=rid, summary=S, objects=rows), open(pj, 'w'), indent=1)
    print(json.dumps(S, indent=1))


def variant_line(t, v):
    w = list(t['line'])
    assert w[:4] == ['RUN', '/bin/cc', '-arch', 'i386']
    w[3] = 'sparc'
    s = ' '.join(w)
    assert s.count(' %s ' % TRIPLE) == 1, t['object']
    s = s.replace(' %s ' % TRIPLE, ' %s ' % VARIANTS[v])
    for d in DROP.get(v, []):
        if (' %s ' % d) in s:
            assert s.split().count(d) == 1
            s = s.replace(' %s ' % d, ' ', 1)
    s = s[:s.rindex(' stage/')] + ' stage/%s__%s.o' % (v, t['base'])
    return s


def cmd_gridcmd(tj, rid, names, out):
    T = json.load(open(tj))['targets']
    V = [v for v in names.split(',')]
    assert all(v in VARIANTS for v in V)
    Lc, E = [], []
    same = collections.defaultdict(list)
    for v in V:
        for t in T:
            Lc.append(variant_line(t, v))
            E.append('EXPECT %s__%s.o' % (v, t['base']))
    for t in T:
        lines = {v: re.sub(r' stage/\S+$', '', variant_line(t, v)) for v in VARIANTS}
        for v in VARIANTS:
            eq = [u for u in VARIANTS if u != v and lines[u] == lines[v]]
            if eq:
                same[t['object']].append([v] + eq)
    head = '# %s: plan 793 SPARC option grid, %d variants x %d objects (m0_sparc_opt.py gridcmd); %s' % (
        rid, len(V), len(T), '; '.join('%s=%s%s' % (v, VARIANTS[v], ''.join(' without ' + w for w in DROP.get(v, []))) for v in V))
    open(out, 'w').write('\n'.join([head] + Lc + E) + '\n')
    json.dump(dict(plan=793, run=rid, variants=V, identical_commands=same), open(out + '.json', 'w'), indent=1)
    print('commands', len(Lc), 'objects with identical variant commands', len(same))


def span_masks(obj, ts):
    """per-byte bit masks of relocated bits in __text, and offsets of entries with unsupported types"""
    mask = [0] * ts['size']
    unsupported = []
    for i, r, pair in R.entries(ts['relocs']):
        t = R.type_name(r)
        w = 1 << r['length']
        if t in R.UNSUPPORTED:
            unsupported.append(r['address'])
        m = ((1 << (8 * w)) - 1) if t == 'VANILLA' else R.MASK.get(t, (1 << 32) - 1)
        for j, b in enumerate(m.to_bytes(w, 'big')):
            mask[r['address'] + j] |= b
    return mask, unsupported


class Img:
    def __init__(self):
        assert sha(IMG) == IMG_SHA
        self.img = L.Image(IMG)
        o = self.img.o
        self.text = [s for s in o['sections'] if (s['segname'], s['sectname']) == ('__TEXT', '__text')][0]
        self.starts = sorted({y['value'] for y in o['symbols'] if y['kind'] == 'SECT' and not y['stab'] and y['sect'] == self.text['index']})
        self.end = self.text['addr'] + self.text['size']

    def extent(self, a):
        i = self.starts.index(a)
        return (self.starts[i + 1] if i + 1 < len(self.starts) else self.end) - a


def compare_object(img, path, ext_names):
    ob = open(path, 'rb').read()
    obj = macho_obj.parse(ob)
    ts = [s for s in obj['sections'] if (s['segname'], s['sectname']) == ('__TEXT', '__text')][0]
    mask, unsup = span_masks(obj, ts)
    spans = []
    for n, (o, e, statics) in sorted(P414.ext_spans(obj, ob, ts, ext_names).items(), key=lambda kv: kv[1][0]):
        ia = img.img.symbol(n)
        if ia is None:
            spans.append(dict(name=n, image=None))
            continue
        iext = img.extent(ia)
        got = img.img.read(ia, min(e - o, iext))
        mine = ob[ts['offset'] + o:ts['offset'] + e]
        k = len(got) if got is not None else 0
        first = next((j for j in range(k) if (mine[j] ^ got[j]) & ~mask[o + j] & 0xff), None)
        bad = [a for a in unsup if o <= a < e]
        spans.append(dict(name=n, image_address=ia, object_span=e - o, image_extent=iext, statics=statics,
                          unsupported_relocations=bad, masked_equal_prefix=(got is not None and first is None),
                          first_diff=first, equal=(got is not None and first is None and e - o == iext and not bad)))
    return obj, ts, spans


def cmd_grid(tj, rspec, workdir, outj):
    T = json.load(open(tj))['targets']
    built = collections.defaultdict(list)          # variant -> [run ids]
    for part in rspec.split(','):
        rid, vs = part.split(':')
        for v in vs.split('+'):
            built[v].append(rid)
    img = Img()
    os.makedirs(workdir, exist_ok=True)
    rows, determinism = [], {}
    x86err = {}
    for t in T:
        p = os.path.join(BASE_RUN, 'out', '_log', '%02d.err' % t['run_line'])
        x86err[t['object']] = open(p).read() if os.path.exists(p) else None
    for v in [v for v in VARIANTS if v in built]:
        rid = built[v][0]
        lines = [l for l in open(os.path.join('08_build/runs', rid, 'run.cmd')).read().splitlines() if l.startswith('RUN ')]
        for t in T:
            p = os.path.join('08_build/runs', rid, 'out', '%s__%s.o' % (v, t['base']))
            h = sha(p)
            for other in built[v][1:]:
                determinism.setdefault(v, []).append(h == sha(os.path.join('08_build/runs', other, 'out', '%s__%s.o' % (v, t['base']))))
            k = [i for i, l in enumerate(lines) if l.endswith(' stage/%s__%s.o' % (v, t['base']))]
            assert len(k) == 1
            ep = os.path.join('08_build/runs', rid, 'out', '_log', '%02d.err' % k[0])
            err = open(ep).read() if os.path.exists(ep) else ''
            pl = L.placements_from_image(img.img, p)
            d = L.compare(img.img, p, pl, None, set(pl))
            json.dump(d, open(os.path.join(workdir, 'l1-%s-%s.json' % (v, t['object'])), 'w'), indent=1)
            _, ts, spans = compare_object(img, p, t['ext_text_symbols'])
            funcs = [dict(names=f['names'], size=f['object_range'][1] - f['object_range'][0], verdict=f['verdict'])
                     for f in d['functions'] if f['section'] == TEXT]
            strip = lambda s: re.sub(r'^\S+?:\d+: ', '', s, flags=re.M) if s else s
            rows.append(dict(variant=v, object=t['object'], obj=p, obj_sha256=h, verdict=d['object_verdict'],
                             reasons=d['object_reasons'][:6], text_size=ts['size'], text_placed=d['placements'].get(TEXT) is not None,
                             functions=funcs, spans=spans, stderr=err,
                             stderr_same_as_x86=(strip(err.replace('sparc', 'ARCH')) == strip((x86err[t['object']] or '').replace('i386', 'ARCH')))))
        print(v, 'done', file=sys.stderr)
    V = [v for v in VARIANTS if v in built]
    S = collections.OrderedDict()
    sets = {}
    for v in V:
        Rr = [r for r in rows if r['variant'] == v]
        strict = {(r['object'], f['names'][0]) for r in Rr for f in r['functions'] if f['verdict'] == 'MATCH'}
        span = {(r['object'], s['name']) for r in Rr for s in r['spans'] if s.get('equal')}
        sets[v] = (strict, span)
        fv = collections.Counter(f['verdict'] for r in Rr for f in r['functions'])
        fb = collections.Counter()
        for r in Rr:
            for f in r['functions']:
                fb[f['verdict']] += f['size']
        S[v] = dict(flags=VARIANTS[v] + ''.join(' without ' + w for w in DROP.get(v, [])),
                    object_match=sum(r['verdict'] == 'OBJECT_MATCH' for r in Rr), text_unplaced=sum(not r['text_placed'] for r in Rr),
                    functions=dict(fv), function_bytes=dict(fb), text_bytes=sum(r['text_size'] for r in Rr),
                    spans=sum(1 for r in Rr for s in r['spans'] if 'image_address' in s), span_equal=len(span),
                    spans_with_unsupported=sum(1 for r in Rr for s in r['spans'] if s.get('unsupported_relocations')),
                    stderr_nonempty=sum(1 for r in Rr if r['stderr']), stderr_differs_from_x86=sum(1 for r in Rr if not r['stderr_same_as_x86']))
    for v in V:
        for name, i in (('strict', 0), ('span', 1)):
            for ref in [x for x in ('V0', 'V1') if x in sets]:
                S[v]['%s_gained_vs_%s' % (name, ref)] = sorted('%s %s' % x for x in sets[v][i] - sets[ref][i])
                S[v]['%s_lost_vs_%s' % (name, ref)] = sorted('%s %s' % x for x in sets[ref][i] - sets[v][i])
    cand = {}
    for name, i in (('strict', 0), ('span', 1)):
        cand[name] = [v for v in V if v != 'V0' and not (sets['V0'][i] - sets[v][i]) and (sets[v][i] - sets['V0'][i])]
    pairs = {}
    for a, b in (('V10', 'V1'), ('V11', 'V0')):
        if a in sets and b in sets:
            pairs['%s_vs_%s' % (a, b)] = {name: dict(gained=len(sets[a][i] - sets[b][i]), lost=len(sets[b][i] - sets[a][i]))
                                          for name, i in (('strict', 0), ('span', 1))}
    stderr_by_object = {}
    for t in T:
        e = {r['variant']: r['stderr'] for r in rows if r['object'] == t['object']}
        stderr_by_object[t['object']] = len(set(re.sub(r'stage/V\d+__', 'stage/', x) for x in e.values()))
    out = dict(plan=793, tool='10_tools/reconstruction/m0_sparc_opt.py', tool_sha256=sha(os.path.abspath(__file__)),
               l1_sparc_sha256=sha('10_tools/reconstruction/l1_sparc.py'), sparc_reloc_sha256=sha('10_tools/reconstruction/sparc_reloc.py'),
               runs=dict(built), variants=VARIANTS, dropped=DROP, image=dict(path=IMG, sha256=IMG_SHA),
               determinism={v: dict(compared=len(x), equal=sum(x)) for v, x in determinism.items()},
               candidates=cand, pairs=pairs, stderr_variants_per_object=dict(collections.Counter(stderr_by_object.values())),
               summary=S, objects=rows)
    json.dump(out, open(outj, 'w'), indent=1)
    for v in V:
        s = S[v]
        print(v, s['flags'].ljust(52), 'OM', s['object_match'], 'unplaced', s['text_unplaced'], 'MATCH', s['functions'].get('MATCH', 0),
              s['function_bytes'].get('MATCH', 0), 'span_eq', s['span_equal'], '/', s['spans'],
              'strict +%d -%d' % (len(s['strict_gained_vs_V0']), len(s['strict_lost_vs_V0'])),
              'span +%d -%d' % (len(s['span_gained_vs_V0']), len(s['span_lost_vs_V0'])))
    print('candidates', cand, 'pairs', pairs, 'determinism', out['determinism'])


def main():
    a = sys.argv[1:]
    if a[:1] == ['stage']:
        cmd_stage()
    elif a[:1] == ['select'] and len(a) == 3:
        cmd_select(a[1], a[2])
    elif a[:1] == ['ppcheck'] and len(a) == 4:
        cmd_ppcheck(a[1], a[2], a[3])
    elif a[:1] == ['gridcmd'] and len(a) == 5:
        cmd_gridcmd(a[1], a[2], a[3], a[4])
    elif a[:1] == ['grid'] and len(a) == 5:
        cmd_grid(a[1], a[2], a[3], a[4])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
