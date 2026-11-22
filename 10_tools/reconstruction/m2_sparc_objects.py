#!/usr/bin/env python3
"""m2_sparc_objects.py -- plan 803 (M2-SPARC-8): the SPARC object candidate list and denominators, consolidated
from the plan 796-802 results without a new judgement.

  python3 10_tools/reconstruction/m2_sparc_objects.py TABLE.tsv RECORD.json

Rows are the plan 796 key runs (sparc-NNN); their ends come from the plan 802 boundary table (decided: lower ==
upper; undecided: lower < upper; the boundary location is the closed [lower, upper], the unowned bytes and entries
the half-open [lower, upper)).  Entries (function candidates, plan 797) go to the row core [start upper, end lower)
or to a boundary window.  Plan 800 data runs are linked by their owner key; owners without an equal __text key are
appended as unlinked data-owner candidates (sparc-dNN), not judged data-only objects.  Rows are bookkeeping key
runs, not recovered objects (plan 803.3).  Read-only apart from the outputs.
"""
import sys, os, json, csv, hashlib, collections, bisect

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj

IMG = '03_original/sparc/binaries/mach_kernel'
INPUTS = {
    IMG: '287ababa091f5f64b42cad2d289f0e828d88127cba858ba8fe440f88ae65b8e1',
    '06_reconstruction/sparc-text-map.tsv': '670be68c75543fafdb414e09185709bfcb1fb954159178f5a3d9f58356b010ca',
    '09_validation/reconstruction/m2-sparc-text-map-20261113.json': 'be479748f6f7ed3cfea2622949e4539412b66ded64e9118365c77ae2c3e94f85',
    '09_validation/reconstruction/m2-sparc-boundaries-20261113.json': 'a57950676192db8615ae76d18f2379d964f7419831b202801180b055f73cf04c',
    '09_validation/reconstruction/m2-sparc-data-order-20261113.json': '4faa5eeaf26e29c78b264686b5a1ecc6eafad48dc57401c223a1dfeeb4dda300',
    '06_reconstruction/sparc-data-map.tsv': '60aa43406c44493efd179fc543f1d7ad1c68804d43ebe336113fcb20818bbe90',
    '09_validation/reconstruction/m2-sparc-data-map-20261113.json': '573da7bd570ba7b2214a9deb9c3bc2fb0dfeb672179c6b271416a939816bb0af',
    '09_validation/reconstruction/m2-sparc-libs-20261113.json': 'c41e7da9968d90008a2dd23ba61d06311c9008f252bde68f8534c0959a0aaef8',
    '06_reconstruction/sparc-text-boundaries-libs.tsv': 'e2125b7ed1e0e44c9886709a15982686636cfe7ca104a29782dd794da6391a3d',
    '09_validation/reconstruction/m2-sparc-boundaries-libs-20261113.json': 'ba389d4369620d749715692cb694856096c77f39fa9a0ef2c7f39c48292291b0',
    '05_ida/exports/sparc/initial-functions.json': '4072cf4391d0e0e68d6ddf9ec9908e7fbe127d3a10564bb8d21c83503249c205',
}
MAP, MAPREC, R797, R799, DMAP, DREC, R801, B802, R802, IDA = list(INPUTS)[1:]
NOTE = '# plan 803: candidate list of plan 796 key runs with plan 802 ends; bookkeeping rows, not recovered objects or sources; M2 stays open'


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def tsv(p):
    return list(csv.DictReader((l for l in open(p) if not l.startswith('#')), delimiter='\t'))


H = lambda x: int(x, 16)


# ---- pure parts (tested by test_m2_sparc_objects.py) ----
def row_ends(bnd, t0, t1):
    """bnd: ordered [(lower, upper, decided)] between consecutive rows -> per row (start (l, u, d), end (l, u, d))."""
    for l, u, d in bnd:
        assert (d and l == u) or (not d and l < u), (hex(l), hex(u), d)
    for (l1, u1, _), (l2, u2, _) in zip(bnd, bnd[1:]):
        assert u1 <= l2, (hex(u1), hex(l2))
    cuts = [(t0, t0, True)] + list(bnd) + [(t1, t1, True)]
    return [(cuts[i], cuts[i + 1]) for i in range(len(cuts) - 1)]


def place_entry(e, ends):
    """('row', i) when start upper <= e < end lower of row i, ('window', i) when lower <= e < upper of boundary i/i+1."""
    starts = [s[1] for s, _ in ends]
    i = bisect.bisect_right(starts, e) - 1
    if i < 0:
        return None
    s, en = ends[i]
    if s[1] <= e < en[0]:
        return ('row', i)
    if en[0] <= e < en[1]:
        return ('window', i)
    return None


def link_owner(owner, text_rows):
    """owner string of a plan 800 data run -> ('row', [i]) | ('rows', [i...]) | ('none', [])."""
    if owner.startswith('unmapped#'):
        return ('row', [int(owner.split('#')[1])])
    rows = text_rows.get(owner, [])
    if len(rows) == 1:
        return ('row', rows)
    if rows:
        return ('rows', rows)
    return ('none', [])


def main(tsv_out, json_out):
    for p, h in INPUTS.items():
        assert sha(p) == h, p
    io = macho_obj.parse(open(IMG, 'rb').read())
    text = [s for s in io['sections'] if (s['segname'], s['sectname']) == ('__TEXT', '__text')][0]
    t0, t1 = text['addr'], text['addr'] + text['size']

    runs = tsv(MAP)
    assert [int(r['run']) for r in runs] == list(range(len(runs))) and len(runs) == 492
    bnd = tsv(B802)
    assert len(bnd) == len(runs) - 1
    for i, b in enumerate(bnd):
        assert (int(b['a_run']), int(b['b_run'])) == (i, i + 1)
    assert sum(b['decided'] == '1' for b in bnd) == json.load(open(R802))['summary']['decided'] == 467
    ends = row_ends([(H(b['lower']), H(b['upper']), b['decided'] == '1') for b in bnd], t0, t1)
    rule802 = {i for i, b in enumerate(bnd) if b['rule_802'].startswith('decided')}

    keyruns = collections.defaultdict(list)
    for r in runs:
        keyruns[r['key']].append(int(r['run']))
    split = {k: v for k, v in keyruns.items() if k != 'unmapped' and len(v) > 1}

    # entries
    m796 = json.load(open(MAPREC))
    r797 = json.load(open(R797))
    named = {H(e['address']): e for e in m796['entries']}
    ents = {H(e['address']): e for e in r797['entries']}
    assert len(ents) == 5077 and set(named) <= set(ents)
    per = collections.defaultdict(collections.Counter)
    win = collections.Counter()
    kinds = collections.Counter(tuple(sorted(e['kinds'])) for e in ents.values())
    for a, e in ents.items():
        p = place_entry(a, ends)
        assert p is not None, hex(a)
        if p[0] == 'window':
            win[p[1]] += 1
            continue
        c = per[p[1]]
        c['entries'] += 1
        if 'symbol' in e['kinds']:
            c['symbol_groups'] += 1
            c['symbols'] += len(named[a]['names'])
        elif 'imp' in e['kinds']:
            c['imps'] += 1
        else:
            c['unnamed'] += 1
    assert sum(c['entries'] for c in per.values()) + sum(win.values()) == 5077

    # unnamed owners vs rows
    r799 = json.load(open(R799))
    bridges = []
    for u in r799['unnamed']:
        a = H(u['address'])
        if u['owner'][0] != 'tok':
            continue
        p = place_entry(a, ends)
        if not p or p[0] != 'row':
            continue
        own = json.loads(u['owner'][1])
        i = p[1]
        want = ['unmapped', i] if runs[i]['key'] == 'unmapped' else runs[i]['key']
        if own != want:
            bridges.append(dict(entry='%#x' % a, owner=own, row=i, row_key=runs[i]['key']))

    # validation objects (repetition of plan 797/799)
    vals = []
    for o in r797['validation']['objects']:
        s, e = H(o['start']), H(o['end'])
        rr = sorted({i for i, (st, en) in enumerate(ends) if st[0] <= s <= st[1] or (st[1] < s < en[0])} &
                    {i for i, (st, en) in enumerate(ends) if en[0] <= e <= en[1] or (st[1] < e < en[0])})
        exact = len(rr) == 1 and ends[rr[0]][0][:2] == (s, s) and ends[rr[0]][1][:2] == (e, e)
        inside = len(rr) == 1 and ends[rr[0]][0][0] <= s <= ends[rr[0]][0][1] and ends[rr[0]][1][0] <= e <= ends[rr[0]][1][1]
        vals.append(dict(object=o['object'], variant=o['variant'], start=o['start'], end=o['end'], rows=rr, exact=exact, within=inside))
    assert all(v['within'] for v in vals)

    # plan 801 diagnostics per row
    r801 = json.load(open(R801))
    libs = collections.defaultdict(collections.Counter)
    for x in r801['comparison']:
        if x['cls'] in ('EQUAL', 'CALL_NAMES'):
            p = place_entry(H(x['image']), ends)
            if p and p[0] == 'row':
                libs[p[1]][x['cls']] += 1
    l1match = {n for e in r801['libcc_l1'].values() if e['a']['object_verdict'] == 'OBJECT_MATCH' for n in e['names']}
    l1rows = collections.defaultdict(list)
    for a, e in named.items():
        for n in e['names']:
            if n in l1match:
                p = place_entry(a, ends)
                l1rows[p[1]].append(n)

    # data
    dmap = tsv(DMAP)
    assert len(dmap) == 171
    linked = collections.defaultdict(list)
    unlinked = collections.defaultdict(list)
    dlink = collections.Counter()
    for d in dmap:
        kind, rows = link_owner(d['owner'], keyruns)
        dlink[kind] += 1
        for i in rows:
            linked[i].append(d)
        if kind == 'none':
            unlinked[d['owner']].append(d)
    diag_owner = {}
    for own in sorted(unlinked):
        comp = [(i, k) for k, v in keyruns.items() if k != own and own in k.split('|') for i in v]
        stem = own.rsplit('/', 1)[-1]
        objc = [(i, k) for k, v in keyruns.items() if k.startswith('objc:') and k.rsplit('/', 1)[-1] == stem for i in v]
        anchors = sum(int(d['anchors_ext']) + int(d['anchors_rule798']) + int(d['anchors_order']) for d in unlinked[own])
        diag_owner[own] = dict(composite_rows=comp, objc_rows=objc, anchors=anchors, data_runs=len(unlinked[own]))

    # ObjC and other sections
    objc_secs = [s for s in io['sections'] if s['segname'] == '__OBJC']
    mods = m796['objc_modules']
    modrows = {}
    for name, m in mods.items():
        rows = sorted({place_entry(a, ends)[1] for a, e in named.items() if e['kind'] == 'imp' and e['module'] == name})
        modrows[name] = dict(classification=m['classification'], imps=m['imps'], rows=rows)
    sect = {s['sectname']: s['size'] for s in io['sections'] if s['segname'] in ('__TEXT', '__DATA')}

    # IDA diagnostic
    ida = {H(f['start']) for f in json.load(open(IDA))}
    ida_t = {a for a in ida if t0 <= a < t1}

    # rows
    out = []
    for i, r in enumerate(runs):
        (sl, su, sd), (el, eu, ed) = ends[i]
        c = per[i]
        bracket = r['key'] == 'unmapped' and 0 < i < len(runs) - 1 and runs[i - 1]['key'] == runs[i + 1]['key']
        out.append(dict(id='sparc-%03d' % i, row=i, kind='unassigned' if r['key'] == 'unmapped' else 'candidate',
                        labels=r['labels'], mixed=',' in r['labels'], key=r['key'],
                        start_lower='%#x' % sl, start_upper='%#x' % su, start_decided=sd,
                        end_lower='%#x' % el, end_upper='%#x' % eu, end_decided=ed,
                        bytes_min=el - su, bytes_max=eu - sl, exact=sd and ed,
                        symbols=c['symbols'], symbol_groups=c['symbol_groups'], imps=c['imps'], unnamed=c['unnamed'],
                        window_entries_after=win[i], data_runs=len(linked[i]),
                        data_uncertain=sum(int(d['uncertain_inside']) for d in linked[i]),
                        split_rows=[x for x in split.get(r['key'], []) if x != i], bracket=bracket,
                        rule802=(i - 1 in rule802) or (i in rule802),
                        lib_equal=libs[i]['EQUAL'], lib_call_names=libs[i]['CALL_NAMES'], libcc_match=sorted(l1rows[i])))
    drows = [dict(id='sparc-d%02d' % k, owner=own, **diag_owner[own]) for k, own in enumerate(sorted(unlinked))]
    ex = [x for x in out if x['exact']]
    smin, smax = sum(x['bytes_min'] for x in out), sum(x['bytes_max'] for x in out)
    swin = sum(H(b['upper']) - H(b['lower']) for b in bnd)
    assert smin + swin == t1 - t0 and all(x['bytes_min'] > 0 for x in out)
    ex_entries = sum(per[x['row']]['entries'] for x in ex)
    summary = dict(
        rows=len(out), candidate_rows=sum(x['kind'] == 'candidate' for x in out), unassigned_rows=sum(x['kind'] == 'unassigned' for x in out),
        keys=len(keyruns), candidate_keys=len([k for k in keyruns if k != 'unmapped']), split_keys=len(split),
        split_rows=sum(len(v) for v in split.values()), mixed_label_rows=[x['row'] for x in out if x['mixed']],
        single_label_rows=dict(collections.Counter(x['labels'].split(':')[0] for x in out if not x['mixed'])),
        boundaries=len(bnd), decided=sum(b['decided'] == '1' for b in bnd), static_heads=sum(1 for b in bnd if b['decided'] == '1' and H(b['upper']) < H(b['b_first_seed'])),
        exact_rows=len(ex), exact_bytes=sum(x['bytes_min'] for x in ex), exact_percent=round(100 * sum(x['bytes_min'] for x in ex) / (t1 - t0), 2),
        exact_unassigned=sum(1 for x in ex if x['kind'] == 'unassigned'), exact_via_802=[x['row'] for x in ex if x['rule802']],
        bytes_min=smin, bytes_windows=swin, bytes_max=smax, text_bytes=t1 - t0,
        entries=len(ents), entry_kinds={'+'.join(k): v for k, v in sorted(kinds.items())}, entries_in_rows=sum(c['entries'] for c in per.values()),
        entries_in_windows=sum(win.values()), entries_in_exact_rows=ex_entries,
        bridges=len(bridges), validation=len(vals), validation_exact=sum(v['exact'] for v in vals),
        data_runs=len(dmap), data_owner_keys=len({d['owner'] for d in dmap}), data_links=dict(dlink),
        unlinked_owners=len(unlinked), unlinked_with_composite=sum(1 for v in diag_owner.values() if v['composite_rows']),
        bracket_rows=[x['row'] for x in out if x['bracket']], bracket_bytes_max=sum(x['bytes_max'] for x in out if x['bracket']),
        objc_sections=len(objc_secs), objc_bytes=sum(s['size'] for s in objc_secs), objc_modules=len(mods),
        objc_modules_no_imps=sum(1 for m in mods.values() if m['imps'] == 0),
        unassigned_sections={k: sect.get(k) for k in ('__cstring', '__bss', '__common')},
        ida=dict(starts=len(ida), in_text=len(ida_t), shared=len(ida_t & set(ents)), ida_only=sorted('%#x' % a for a in ida_t - set(ents)),
                 entries_only=len(set(ents) - ida_t)))
    tools = {os.path.relpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), x)): sha(os.path.join(os.path.dirname(os.path.abspath(__file__)), x))
             for x in ('m2_sparc_objects.py', 'macho_obj.py')}
    rec = dict(plan=803, note=NOTE[2:], summary=summary, inputs=dict(INPUTS), tools=tools, rows=out, data_owner_candidates=drows,
               bridges=bridges, validation=vals, modules=modrows,
               data_runs=[dict(section=d['section'], run=d['run'], owner=d['owner'], link=link_owner(d['owner'], keyruns),
                               uncertain_inside=d['uncertain_inside'], split=d['split'], caps_beyond=d['caps_beyond'],
                               first_anchor=d['first_anchor'], next_first=d['next_first']) for d in dmap])
    with open(json_out, 'w') as f:
        f.write(json.dumps(rec, indent=1, sort_keys=True) + '\n')
    cols = ['id', 'row', 'kind', 'labels', 'key', 'start_lower', 'start_upper', 'end_lower', 'end_upper', 'exact', 'bytes_min',
            'bytes_max', 'symbols', 'imps', 'unnamed', 'window_entries_after', 'data_runs', 'split_rows', 'bracket', 'rule802',
            'lib_equal', 'lib_call_names', 'libcc_match']
    with open(tsv_out, 'w') as f:
        f.write(NOTE + '\n')
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(cols)
        for x in out:
            w.writerow([int(x[c]) if isinstance(x[c], bool) else (','.join(map(str, x[c])) if isinstance(x[c], list) else x[c]) for c in cols])
        for d in drows:
            w.writerow([d['id'], '', 'data-owner-candidate', '', d['owner']] + [''] * 11 + [d['data_runs']] + [''] * 6)
    print(json.dumps(summary, indent=1, sort_keys=True))


if __name__ == '__main__':
    main(*sys.argv[1:])
