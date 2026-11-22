#!/usr/bin/env python3
"""m2_sparc_text_map.py -- plan 796 (M2-SPARC-1): candidate object map of the SPARC original's
__TEXT,__text from its external symbols and ObjC IMPs, against two cohorts of rebuilt objects:
the 402 x86 objects of the plan 409 record and the 296 m68k objects of the one-run rebuild
m7p787-cc1 (byte-identical m68k kernel, plan 787).

  python3 10_tools/reconstruction/m2_sparc_text_map.py RUNS.tsv OBJECTS.tsv RECORD.json

Entries are address groups of external __text symbols (aliases) and ObjC method IMPs
(objc_meta_sparc; method -> class/category -> module).  An IMP is owned by an x86 ObjC object
only when the SPARC module name and that object's module record name, each with its own
build's absolute prefix removed (plan 796.6), are exactly equal.  Per entry and cohort the owner set collects every name of the group;
a candidate key is derived in the order fixed by plan 796.2 step 4.  Runs are maximal
address-ordered sequences of entries with the same key value; a run's end is the next run's
start (an upper bound, a geometric provisional partition, not byte ownership).  Object
classification and order are projected per cohort on object identities, not on keys.
A same-name mapping names a counterpart, not a SPARC source.  Read-only apart from the outputs.
"""
import sys, os, re, json, csv, hashlib, collections, struct

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
import l1_sparc as L
import objc_meta_sparc as OM
from m2_m68k_text_map import lis, link_order as x86_link_order

IMG = '03_original/sparc/binaries/mach_kernel'
IMG_SHA = '287ababa091f5f64b42cad2d289f0e828d88127cba858ba8fe440f88ae65b8e1'
SYMS = '03_original/sparc/inventory/symbols.tsv'
REC = '09_validation/reconstruction/m0-i386-18334-l1-20261009.json'
M68K_CC = '08_build/runs/m7p787-cc1'
M68K_LN = '08_build/runs/m7p787-ln1'
INV = {'x86_slice': '03_original/x86-mk-183.34/inventory/symbols.tsv', 'x86': '03_original/x86/inventory/symbols.tsv',
       'm68k': '03_original/m68k/inventory/symbols.tsv'}
ABSPREFIX = '/private/Net/seaport/release/.sources/Sources6/mk_proj/mk-183.34/'
X86_ABSPREFIX = '/BinarySourceCache_Mario1A/mk/mk-183.34.4/'   # plan 796.6: the x86 build's own module prefix
PREFIXES = (r'^07_kernel/src/', r'^07_kernel/v183\.34/[^/]+/src/', r'^src/src/')
NOTE = '# plan 796: symbol/IMP correspondence candidates; not boundaries, not SPARC sources'


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def keypath(s):
    for p in PREFIXES:
        if re.match(p, s):
            return re.sub(p, '', s)
    raise AssertionError('unknown source path form %s' % s)


def archgen(s):
    return s.replace('/i386/', '/<arch>/').replace('/m68k/', '/<arch>/')


def text_defs(path):
    ob = macho_obj.parse(open(path, 'rb').read())
    osec = {s['index']: (s['segname'], s['sectname']) for s in ob['sections']}
    t, other = [], []
    for y in ob['symbols']:
        if y['stab'] or not y.get('ext') or y['kind'] != 'SECT':
            continue
        (t if osec[y['sect']] == ('__TEXT', '__text') else other).append(y['name'])
    return ob, t, other


def x86_module_name(path, ob):
    """name of the single module record of an i386 object, or None when it has no __module_info."""
    mi = [s for s in ob['sections'] if s['sectname'] == '__module_info']
    if not mi:
        return None
    assert len(mi) == 1 and mi[0]['size'] == 16, path
    d = open(path, 'rb').read()
    ver, size, name, symtab = struct.unpack('<4I', d[mi[0]['offset']:mi[0]['offset'] + 16])
    assert size == 16, path
    s = [s for s in ob['sections'] if s['size'] and s['addr'] <= name < s['addr'] + s['size']]
    assert len(s) == 1, (path, hex(name))
    off = s[0]['offset'] + name - s[0]['addr']
    return d[off:d.index(b'\0', off)].decode('latin1')


def nlist_walk(b, text_index):
    """independent big-endian LC_SYMTAB walk: (value, name) of non-stab N_SECT symbols in text_index."""
    ncmds = struct.unpack('>I', b[16:20])[0]
    off = 28
    for _ in range(ncmds):
        cmd, sz = struct.unpack('>2I', b[off:off + 8])
        if cmd == 2:
            symoff, nsyms, stroff, strsize = struct.unpack('>4I', b[off + 8:off + 24])
            out = []
            for i in range(nsyms):
                strx, typ, sect, desc, val = struct.unpack('>IBBhI', b[symoff + 12 * i:symoff + 12 * i + 12])
                if typ & 0xe0 or (typ & 0x0e) != 0x0e or sect != text_index:
                    continue
                e = b.index(b'\0', stroff + strx)
                out.append((val, b[stroff + strx:e].decode('latin1')))
            return sorted(out)
        off += sz
    raise AssertionError('no LC_SYMTAB')


def main(runs_tsv, objs_tsv, out_json):
    b = open(IMG, 'rb').read()
    img_sha = hashlib.sha256(b).hexdigest()
    assert img_sha == IMG_SHA, img_sha
    img = macho_obj.parse(b)
    text = [s for s in img['sections'] if (s['segname'], s['sectname']) == ('__TEXT', '__text')][0]
    tstart, tend = text['addr'], text['addr'] + text['size']
    isyms = [y for y in img['symbols'] if y['kind'] == 'SECT' and not y['stab'] and y['sect'] == text['index']]
    assert all(y.get('ext') for y in isyms)
    mine = sorted((y['value'], y['name']) for y in isyms)
    inv = sorted((int(r['value'], 16), r['name']) for r in csv.DictReader(open(SYMS), delimiter='\t')
                 if r['debug'] == '0' and r['section'] == str(text['index']))
    assert mine == inv, 'inventory differs from the image'
    assert mine == nlist_walk(b, text['index']), 'independent nlist walk differs'

    # cohorts
    rec = json.load(open(REC))['slice']['objects']
    X, xown, xother, by_sha, xmod = {}, {}, {}, {}, {}
    for o in rec:
        assert sha(o['obj']) == o['obj_sha256'], o['object']
        by_sha[o['obj_sha256']] = o['n']
        ob, t, other = text_defs(o['obj'])
        for n in t + other:
            assert n not in xown and n not in xother, n
        for n in t:
            xown[n] = o['n']
        for n in other:
            xother[n] = o['n']
        mname = x86_module_name(o['obj'], ob) if o['objc'] else None
        if mname is not None:
            assert not mname.startswith('/') or mname.startswith(X86_ABSPREFIX), mname
            bname = mname[len(X86_ABSPREFIX):] if mname.startswith(X86_ABSPREFIX) else mname
            assert bname not in xmod, mname
            xmod[bname] = o['n']
        X[o['n']] = dict(cohort='x86', id=o['n'], object=o['object'], source=o['source'], key=keypath(o['source']),
                         text_symbols=t, objc=o['objc'], module=mname)
    xorder = x86_link_order(by_sha)

    man = {}
    for line in open(os.path.join(M68K_CC, 'output.manifest')):
        h, sz, p = line.split()
        if p.endswith('.o'):
            man[os.path.basename(p)] = h
    cmds = [l.split() for l in open(os.path.join(M68K_CC, 'run.cmd')).read().splitlines() if l.startswith('RUN ')]
    msrc = {os.path.basename(w[w.index('-o') + 1]): w[w.index('-c') + 1] for w in cmds}
    lnw = [l.split() for l in open(os.path.join(M68K_LN, 'run.cmd')).read().splitlines() if l.startswith('RUN /bin/ld')]
    assert len(lnw) == 1
    lnw = lnw[0]
    assert not [x for x in lnw if x.startswith('-l') or x.endswith('.a')], 'm68k link has a library'
    lin = [os.path.basename(x) for x in lnw if x.endswith('.o') and x != lnw[lnw.index('-o') + 1]]
    assert len(lin) == len(set(lin)) == len(msrc) == len(man) == 296 and set(lin) == set(msrc) == set(man)
    M, mown, mother = {}, {}, {}
    for name in lin:
        p = os.path.join(M68K_CC, 'out', name)
        assert sha(p) == man[name], name
        ob, t, other = text_defs(p)
        for n in t + other:
            assert n not in mown and n not in mother, n
        for n in t:
            mown[n] = name
        for n in other:
            mother[n] = name
        M[name] = dict(cohort='m68k', id=name, object=name, source=msrc[name], key=keypath(msrc[name]), text_symbols=t)
    assert len(set(man[n] for n in lin)) == 296

    # ObjC
    meta = OM.Meta(L.Image(IMG))
    mm = meta.read()
    cmod = {c['name']: c['module'] for c in mm['classes']}
    catmod = {(c['class_name'], c['name']): c['module'] for c in mm['categories']}
    modules = mm['modules']
    modidx = {m['name']: i for i, m in enumerate(modules)}
    assert len(modidx) == len(modules)

    def bare(mn):
        return mn[len(ABSPREFIX):] if mn.startswith(ABSPREFIX) else mn
    assert all(not m['name'].startswith('/') or m['name'].startswith(ABSPREFIX) for m in modules)
    bridge = {m['name']: xmod.get(bare(m['name'])) for m in modules}

    # entries
    groups = collections.OrderedDict()
    for a, n in inv:
        groups.setdefault(a, []).append(n)
    E = []
    for a, names in groups.items():
        E.append(dict(address=a, kind='symbols', names=names,
                      x86=sorted({xown[n] for n in names if n in xown}),
                      m68k=sorted({mown[n] for n in names if n in mown}),
                      per_name={n: [xown.get(n), mown.get(n)] for n in names}))
    imps = set()
    for x in mm['methods']:
        mn = catmod[(x['owner'], x['category'])] if x['category'] else cmod[x['owner']]
        assert x['imp'] not in groups and x['imp'] not in imps and tstart <= x['imp'] < tend
        imps.add(x['imp'])
        sel = ('-' if x['kind'] == 'instance' else '+') + '[%s%s %s]' % (x['owner'], '(%s)' % x['category'] if x['category'] else '', x['selector'])
        br = bridge[mn]
        E.append(dict(address=x['imp'], kind='imp', names=[sel], module=mn, x86=[br] if br is not None else [], m68k=[]))
    E.sort(key=lambda e: e['address'])
    assert E[0]['address'] == tstart
    for e in E:
        xs, ms = e['x86'], e['m68k']
        if len(xs) > 1 or len(ms) > 1:
            e['label'], e['key'] = 'ambiguous', 'ambiguous:' + '|'.join([X[n]['key'] for n in xs] + [M[n]['key'] for n in ms])
        elif xs and ms:
            a, c = X[xs[0]]['key'], M[ms[0]]['key']
            if a == c:
                e['label'], e['key'] = 'agree', a
            elif archgen(a) == archgen(c):
                e['label'], e['key'] = 'arch', archgen(a)
            else:
                e['label'], e['key'] = 'conflict', a + '|' + c
        elif xs:
            e['label'], e['key'] = 'x86_only', X[xs[0]]['key']
        elif ms:
            e['label'], e['key'] = 'm68k_only', M[ms[0]]['key']
        elif e['kind'] == 'imp':
            e['label'], e['key'] = 'objc', 'objc:' + bare(e['module'])
        else:
            e['label'], e['key'] = 'unmapped', None
        if e['kind'] == 'symbols':
            nl = set()
            for n in e['names']:
                xo, mo = e['per_name'][n]
                nl.add((xo, mo))
            e['alias_split'] = len(e['names']) > 1 and len(nl) > 1
    for i, e in enumerate(E):
        e['end_upper'] = E[i + 1]['address'] if i + 1 < len(E) else tend
        assert e['end_upper'] > e['address']

    # runs
    R = []
    for e in E:
        if R and R[-1]['key'] == e['key']:
            R[-1]['entries'].append(e)
        else:
            R.append(dict(key=e['key'], entries=[e]))
    for r in R:
        r['start'] = r['entries'][0]['address']
    for i, r in enumerate(R):
        r['end_upper'] = R[i + 1]['start'] if i + 1 < len(R) else tend
        r['labels'] = dict(collections.Counter(e['label'] for e in r['entries']))
    part = sum(r['end_upper'] - r['start'] for r in R)
    assert part == text['size'] == sum(e['end_upper'] - e['address'] for e in E), (part, text['size'])

    # per-cohort object projection
    def classify(objs, cohort):
        pos = collections.defaultdict(list)
        for i, e in enumerate(E):
            for o in e[cohort]:
                pos[o].append(i)
        out = {}
        for o, d in objs.items():
            p = pos.get(o, [])
            if not p:
                cls = 'absent' if d['text_symbols'] or (cohort == 'x86' and d.get('module')) else 'no_text_symbols'
                out[o] = dict(classification=cls, segments=0, entries=0, between_other=[], between_unmapped=0, first=None)
                continue
            others, unm = set(), 0
            for k in range(p[0], p[-1] + 1):
                ow = E[k][cohort]
                if o in ow:
                    continue
                if ow:
                    others.update(ow)
                else:
                    unm += 1
            # segments: maximal runs of the object's entries not broken by another owner of the cohort
            seg, last = 0, None
            for k in range(p[0], p[-1] + 1):
                ow = E[k][cohort]
                if o in ow:
                    if last != 'own':
                        seg += 1
                    last = 'own'
                elif ow:
                    last = 'other'
            out[o] = dict(classification='contiguous' if seg == 1 else 'split', segments=seg, entries=len(p),
                          between_other=sorted(map(str, others)), between_unmapped=unm, first=E[p[0]]['address'])
        return out
    XC, MC = classify(X, 'x86'), classify(M, 'm68k')

    # ObjC module classification (over the IMP sequence)
    impseq = [e for e in E if e['kind'] == 'imp']
    MOD = {}
    for i, m in enumerate(modules):
        idx = [k for k, e in enumerate(impseq) if e['module'] == m['name']]
        if not idx:
            MOD[m['name']] = dict(index=i, classification='no_imps', blocks=0, imps=0, bridge=bridge[m['name']], first=None)
            continue
        blocks = 1 + sum(1 for a, c in zip(idx, idx[1:]) if c != a + 1)
        lo, hi = impseq[idx[0]]['address'], impseq[idx[-1]]['address']
        syms_between = collections.Counter(e['label'] for e in E if e['kind'] == 'symbols' and lo < e['address'] < hi)
        MOD[m['name']] = dict(index=i, classification='contiguous' if blocks == 1 else 'split', blocks=blocks, imps=len(idx),
                              bridge=bridge[m['name']], first=lo, symbol_entries_between=dict(syms_between))

    # order (diagnostic)
    def order(cls, rank):
        c = sorted([o for o, v in cls.items() if v['classification'] == 'contiguous' and o in rank], key=lambda o: cls[o]['first'])
        seq = [rank[o] for o in c]
        keep = set(lis(seq))
        return dict(contiguous_ranked=len(c), lis=len(keep), outside=[str(c[i]) for i in range(len(c)) if i not in keep])
    ORD = dict(m68k_link=order(MC, {n: i for i, n in enumerate(lin)}),
               x86_link_compiled=order(XC, {n: i for i, n in enumerate(xorder)}),
               objc_module_info=order(MOD, {m: v['index'] for m, v in MOD.items()}))

    # unmapped names
    invn = {k: {r['name'] for r in csv.DictReader(open(p), delimiter='\t')} for k, p in INV.items()}
    un = [n for e in E if e['kind'] == 'symbols' for n in e['names'] if n not in xown and n not in mown]
    UNC = collections.Counter(('dot' if n.startswith('.') else 'name', tuple(k for k in ('x86_slice', 'x86', 'm68k') if n in invn[k])) for n in un)

    # outputs
    with open(runs_tsv, 'w') as f:
        f.write(NOTE + '\n')
        f.write('\t'.join(['run', 'start', 'end_upper', 'bytes_upper', 'key', 'labels', 'entries', 'symbol_groups', 'imps',
                           'first', 'last']) + '\n')
        for i, r in enumerate(R):
            es = r['entries']
            f.write('\t'.join([str(i), '0x%x' % r['start'], '0x%x' % r['end_upper'], str(r['end_upper'] - r['start']),
                               r['key'] or 'unmapped', ','.join('%s:%d' % kv for kv in sorted(r['labels'].items())), str(len(es)),
                               str(sum(e['kind'] == 'symbols' for e in es)), str(sum(e['kind'] == 'imp' for e in es)),
                               es[0]['names'][0], es[-1]['names'][0]]) + '\n')
    with open(objs_tsv, 'w') as f:
        f.write(NOTE + '\n')
        f.write('\t'.join(['cohort', 'id', 'source', 'classification', 'segments', 'entries', 'text_symbols', 'between_other',
                           'between_unmapped']) + '\n')
        for objs, cls in ((X, XC), (M, MC)):
            for o, d in objs.items():
                c = cls[o]
                f.write('\t'.join([d['cohort'], str(o), d['source'], c['classification'], str(c['segments']), str(c['entries']),
                                   str(len(d['text_symbols'])), ','.join(c['between_other']), str(c['between_unmapped'])]) + '\n')
        for m, v in MOD.items():
            f.write('\t'.join(['objc_module', str(v['index']), m, v['classification'], str(v['blocks']), str(v['imps']), '',
                               'x86:%s' % v['bridge'] if v['bridge'] is not None else '', '']) + '\n')

    S = dict(
        symbols=len(inv), address_groups=len(groups), alias_groups=sum(len(v) > 1 for v in groups.values()),
        alias_split=[dict(address='0x%x' % e['address'], names=e['names'], per_name=e['per_name'],
                          per_name_keys={n: [X[x]['key'] if x is not None else None, M[m]['key'] if m is not None else None]
                                         for n, (x, m) in e['per_name'].items()})
                     for e in E if e['kind'] == 'symbols' and e['alias_split']],
        imps=len(impseq), entries=len(E), runs=len(R),
        runs_by_key_kind=dict(collections.Counter('unmapped' if r['key'] is None else r['key'].split(':')[0] if r['key'].startswith(('objc:', 'ambiguous:')) else 'source' for r in R)),
        entry_labels=dict(collections.Counter(e['label'] for e in E)),
        names_mapped=dict(x86=sum(n in xown for _, n in inv), m68k=sum(n in mown for _, n in inv),
                          both=sum(n in xown and n in mown for _, n in inv), either=sum(n in xown or n in mown for _, n in inv),
                          x86_non_text=sum(n in xother for _, n in inv), m68k_non_text=sum(n in mother for _, n in inv)),
        x86_objc_objects=sum(1 for d in X.values() if d['objc']), x86_module_records=len(xmod),
        x86_objc_without_module_record=sorted(d['source'] for d in X.values() if d['objc'] and d['module'] is None),
        modules=len(modules), modules_absolute=sum(m['name'].startswith('/') for m in modules),
        modules_bridged=sum(v is not None for v in bridge.values()),
        modules_not_bridged=sorted(m for m, v in bridge.items() if v is None),
        module_classification=dict(collections.Counter(v['classification'] for v in MOD.values())),
        x86_classification=dict(collections.Counter(v['classification'] for v in XC.values())),
        m68k_classification=dict(collections.Counter(v['classification'] for v in MC.values())),
        order=ORD, unmapped_names=len(un),
        unmapped_by_inventory={'%s %s' % (k[0], '+'.join(k[1]) or 'none'): v for k, v in sorted(UNC.items())})
    lb = collections.Counter()
    for e in E:
        lb[e['label']] += e['end_upper'] - e['address']
    S['entry_label_bytes'] = dict(lb)
    S['entry_label_percent'] = {k: round(100.0 * v / text['size'], 2) for k, v in lb.items()}
    tool = os.path.abspath(__file__)
    inputs = {IMG: img_sha, SYMS: sha(SYMS), REC: sha(REC), os.path.join(M68K_CC, 'output.manifest'): sha(os.path.join(M68K_CC, 'output.manifest')),
              os.path.join(M68K_CC, 'run.cmd'): sha(os.path.join(M68K_CC, 'run.cmd')), os.path.join(M68K_LN, 'run.cmd'): sha(os.path.join(M68K_LN, 'run.cmd'))}
    inputs.update({p: sha(p) for p in INV.values()})
    tools = {os.path.basename(p): sha(p) for p in (tool, OM.__file__, L.__file__, macho_obj.__file__,
                                                     sys.modules['m2_m68k_text_map'].__file__)}
    json.dump(dict(plan='796', note=NOTE[2:], summary=S, inputs=inputs, tools=tools,
                   text=dict(addr='0x%x' % tstart, end='0x%x' % tend, size=text['size']),
                   x86_objects={str(o): dict(XC[o], source=X[o]['source'], module=X[o]['module']) for o in X},
                   m68k_objects={o: dict(MC[o], source=M[o]['source']) for o in M},
                   objc_modules=MOD,
                   entries=[dict(address='0x%x' % e['address'], end_upper='0x%x' % e['end_upper'], kind=e['kind'], names=e['names'],
                                 label=e['label'], key=e['key'], x86=e['x86'], m68k=e['m68k'], module=e.get('module'))
                            for e in E]),
              open(out_json, 'w'), indent=1)
    print(json.dumps(S, indent=1, ensure_ascii=False)[:6000])


if __name__ == '__main__':
    main(*sys.argv[1:4])
