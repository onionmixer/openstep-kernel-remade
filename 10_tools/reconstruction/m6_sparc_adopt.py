#!/usr/bin/env python3
"""m6_sparc_adopt.py -- plan 1062 (D396): the units of m6_sparc_set.py probes in the SPARC build, read from a configuration file.
Run <run> = the lines of the base run (prefix renamed) + the -M and compile lines of the listed probe units (output renamed), from the stage of
stage_sparc.py --plan <plan>.  compare accepts only if every *_ok entry holds: pinned inputs, stage, gates, run; the base objects and logs unchanged;
each unit equal to its probe object (m6_sparc_lkadopt.canon) and judged again in this run (m6_sparc_set.judge) as the probe object is; the __bss place
of each unit that has one inferred (zerofill_sparc.analyse, unique, negative check detected, no overlap); the name counts as configured.
Grades, counted apart: OBJECT_MATCH, L1_RESOLVED_MATCH (D189), CODE+BSS_INFERRED, L1_RESOLVED+BSS_INFERRED (rule F and an inferred __bss place);
plan 1073 (D402): L1_RESOLVED+BSS_UNREFERENCED (rule F; no relocation names the __bss, its place is the gap between its neighbours);
plan 1077 (D407): OBJECT_MATCH (place by content), a data unit whose place comes from its contents.  Units of kind data need rest [record, sha256], the survey of
the open ranges of the original (plan 1074): each new unit stands in one of them, a data unit in exactly its hole.
plan 1079 (D409): OBJECT_MATCH (copy, place by the open range), a section of an accepted object once more (place_by copy).  A configuration whose stage is the
stage of its base (new_gate null, gates of the base) adopts units of files that are already staged: the stage, the gates and the base run must be those the
base record names; rest may then be the survey that record used, its units counted as placed.
plan 1086 (D413): grown {base object: probe unit}: base objects that a changed source gives more sections or more bytes in a section (the data of locore.s, midasm.s
and sparcfb.c); their command lines stay, each equals its probe object, is judged again here, and keeps the old object (function growth).  rest_through [[record,
sha256] ...]: the adoption records between the survey and the base run, the last being the base record; the ranges of their units count as placed.  Data units
whose holes follow each other may fill one open range together.
plan 1090 (D413): replaced {base object: probe unit}: base objects that were held (no place for their __text: held in the survey rest too) and whose changed source now gives
the original (function replaced_judge): their command lines stay, each equals its probe object and is OBJECT_MATCH here again, with the names of the old object; its
__text fills one open range of the survey.  rest_through and bss_known read the grown and replaced objects of a record as well.
SPARC only, compile only (no link, no boot).
  python3 10_tools/reconstruction/m6_sparc_adopt.py cmd CONFIG | compare CONFIG RECORD.json
Configuration: plan, decision, run, prefix, stage, stage_counts, base {run, prefix, cmd_sha256, stage, record [path, sha256], gates}, probes [{spec, record, sha256, skip}],
  same_stage (the probe stage the stage must equal), new_gate, fingerprints, bss_known (records with inferred places after plan 1055), expect {names, bss_objects, modules_before}.
"""
import sys, os, re, json, collections

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import macho_obj
import m5_sparc_dfadopt as DA
import m5_sparc_probe as P
import m4_sparc_faadopt as FA
import m4_sparc_ksadopt as KSA
import m5_sparc_minimon as MM
import m5_sparc_vuadopt as VA
import m6_sparc_lkadopt as A
import m6_sparc_g2adopt as B
import m6_sparc_set as T
import zerofill_sparc as Z

ROOT, R, NDRV, sha, rb = A.ROOT, A.R, A.NDRV, A.sha, A.rb
GRADE = {'OBJECT_MATCH': ('OBJECT_MATCH', 'CODE+BSS_INFERRED'), 'OBJECT_MATCH (place by content)': ('OBJECT_MATCH (place by content)', None),
         'OBJECT_MATCH (copy, place by the open range)': ('OBJECT_MATCH (copy, place by the open range)', None), 'L1_RESOLVED_MATCH': ('L1_RESOLVED_MATCH', None),
         'text+data supported': (None, 'CODE+BSS_INFERRED'), 'text+data supported (rule F)': (None, 'L1_RESOLVED+BSS_INFERRED')}


def grade_key(status):
    """the status without its remark on COMMON (plan 1079: one status has a comma of its own)"""
    return status if status in GRADE else status.split(',')[0]


def load(path):
    c = json.load(open(os.path.join(ROOT, path)))
    assert set(c) == {'plan', 'decision', 'run', 'prefix', 'stage', 'stage_counts', 'base', 'probes', 'same_stage', 'new_gate', 'fingerprints', 'bss_known', 'expect'} | (set(c) & {'stage_changed', 'debug_only', 'debug_only_header', 'bss_pointer', 'bss_unreferenced', 'rest', 'grown', 'rest_through', 'replaced'})   # plans 1071, 1073 and 1077: optional keys
    assert os.path.basename(path) == '%d-adopt.json' % c['plan']
    return c


def units(c):
    """[(spec, unit, its index in the spec, its lines, output name in this run, record path)]"""
    table, res = T.rows_tsv(), []
    for q in c['probes']:
        assert sha(q['record']) == q['sha256'], q['record']
        s = T.load(q['spec'])
        assert not set(q['skip']) - {u['name'] for u in s['units']}
        L_ = T.lines(s, table)
        res += [(s, u, n, L_[n], '%sM6__%s.o' % (c['prefix'], u.get('out', u['name'])), q['record']) for n, u in enumerate(s['units']) if u['name'] not in q['skip']]
    o = [x[4].lower() for x in res]
    assert len(set(o)) == len(o) and len({x[1]['name'] for x in res}) == len(res)
    return res


def base_lines(c):
    b = c['base']
    return B.split(R + 'tools/' + b['run'] + '.cmd', b['cmd_sha256'])


def lines_now(c, us=None):
    br, be = base_lines(c)
    p, q = c['base']['prefix'], c['prefix']
    assert all(l.count(p) == l.count('stage/' + p) <= 1 and q not in l for l in br)
    runs, exps = [l.replace('stage/' + p, 'stage/' + q) for l in br], ['EXPECT ' + q + l.split()[1][len(p):] for l in be]
    for s, u, n, l, o, _ in us or units(c):
        assert l[2].endswith((' -o @R/stage/' + T.out(s, u), ' -o stage/' + T.out(s, u))) and l[2].count('stage/' + T.out(s, u)) == 1   # plan 1071: a unit
        runs += [l[1], l[2].replace('stage/' + T.out(s, u), 'stage/' + o)]                                            # compiled in the run directory has no @R/
        exps.append('EXPECT ' + o)
    assert len({e.lower() for e in exps}) == len(exps)
    return runs, exps


def has_abs(runs):
    """a command has a path under @ABS/ (plan 1077: of the base run or of a new unit): the run needs the ABSROOT line."""
    return any(w.startswith('@ABS/') for l in runs for w in l.split())


def span_names(z):
    """plan 1090: the names in rest.units of a summary z that stand for new parts of base objects: '<object> <section>', with the place and the size of that object's judgement."""
    res = set()
    for v in z.get('grown', {}).values():
        for q, n in [(q, n[1] - n[0]) for q, n in v['growth']['grown'].items()] + list(v['growth']['added'].items()):
            res.add((v['object'][0] + ' ' + q, v['placements'][q], n))
    for v in z.get('replaced', {}).values():
        res |= {(v['object'][0] + ' ' + q, v['placements'][q], v['sizes'][q]) for q in v['newly_placed']}
    assert all((z['rest']['units'][k]['place'], z['rest']['units'][k]['size']) == ('%#010x' % int(a, 16), n) for k, a, n in res)
    return {k for k, _, _ in res}


def rest_check(c, us, S, base_dir, base_names, prev=None, spans=()):
    """plan 1077: the pinned survey is of the objects of the base run; the main section of each new unit stands in one open range of it (a data unit: its hole is
    that range) and no two of the new units overlap.  prev (plan 1079): the accepted record of the base run, when the survey is of the objects before that run;
    its cohort check carried them over and its new units stand at the places it records.  spans (plan 1086): [(name, section, place, size)] of the new parts of grown objects."""
    j = json.load(open(c['rest'][0]))
    v = collections.OrderedDict(record=c['rest'][0], pinned=sha(c['rest'][0]) == c['rest'][1],
                                same_objects={k: x['sha256'] for k, x in j['objects'].items()} == {x: sha(base_dir + x) for x in base_names})
    at, v['units'] = [], collections.OrderedDict()
    if prev is not None:
        z = prev['summary']
        v['through'] = c['base']['record'][0]
        v['same_objects'] = (z['accepted'] is True and z['cohort_ok'] is True and z['rest_ok'] is True and z['rest']['ok'] is True and z['rest']['pinned'] is True and z['rest']['same_objects'] is True
                             and z['rest']['record'] == c['rest'][0] and prev['inputs'][c['rest'][0]] == c['rest'][1] and len(j['objects']) + len(z['rest']['units']) == len(base_names))
        at += [(int(x['place'], 16), int(x['place'], 16) + x['size'], u) for u, x in z['rest']['units'].items()]
    if c.get('rest_through'):                                                # plan 1086: the records in order; each names the one before it (the first one the survey) in its inputs
        assert prev is None
        v['through'], v['same_objects'], n, last = [], True, len(j['objects']), c['rest']
        for p, h in c['rest_through']:
            q = json.load(open(p))
            z = q['summary']
            v['same_objects'] = bool(v['same_objects'] and sha(p) == h and q['inputs'].get(last[0]) == last[1] and q['inputs'].get(c['rest'][0]) == c['rest'][1] and z['accepted'] is True and z['cohort_ok'] is True and z['rest_ok'] is True
                                     and z['rest']['record'] == c['rest'][0] and z['rest']['pinned'] is True and z['rest']['same_objects'] is True and set(z['rest']['units']) == set(z['units']) | span_names(z))
            at += [(int(x['place'], 16), int(x['place'], 16) + x['size'], u) for u, x in z['rest']['units'].items()]
            n, last = n + len(z['units']), [p, h]                            # plan 1090: a grown or replaced object is one of the base run
            v['through'].append(p)
        v['same_objects'] = v['same_objects'] and last == list(c['base']['record']) and n == len(base_names)
    tiles = {}                                                               # plan 1086: open range -> the holes of the data units in it
    for _, u, _, _, _, _ in us:
        if u['kind'] == 'data':
            for q in j['holes']:
                if q['section'] == u['section'] and int(q['start'], 16) <= int(u['hole'][0], 16) and int(u['hole'][1], 16) <= int(q['end'], 16):
                    tiles.setdefault((q['start'], q['end']), []).append([int(z, 16) for z in u['hole']])
    filled = {k for k, z in tiles.items() for z in [sorted(z)] if z[0][0] == int(k[0], 16) and z[-1][1] == int(k[1], 16) and all(a[1] == b[0] for a, b in zip(z, z[1:]))}
    for _, u, _, _, _, _ in us:
        x = S['units'][u['name']]
        sec, a, n = x['data'] if u['kind'] == 'data' else ('__TEXT,__text', x['text'], x['bytes'])
        a = int(a, 16)
        h = [q for q in j['holes'] if q['section'] == sec and int(q['start'], 16) <= a and a + n <= int(q['end'], 16)]
        v['units'][u['name']] = dict(section=sec, place='%#010x' % a, size=n, hole=[h[0]['start'], h[0]['end']] if len(h) == 1 else None,
                                     ok=n > 0 and len(h) == 1 and (u['kind'] != 'data' or [h[0]['start'], h[0]['end']] == u['hole'] or (h[0]['start'], h[0]['end']) in filled))
        if u.get('place_by') == 'copy':                                      # plan 1079: the section it repeats is all of one section of one surveyed object
            f = [k for k, o in j['objects'].items() for q, s in o['sections'].items() if q == sec and s.get('place') and [int(s['place'], 16), int(s['place'], 16) + s['size']] == [int(z, 16) for z in u['copy_of']]]
            v['units'][u['name']]['copy_of'] = f
            v['units'][u['name']]['ok'] = v['units'][u['name']]['ok'] and len(f) == 1
        at.append((a, a + n, u['name']))
    for u, sec, a, n in spans:
        h = [q for q in j['holes'] if q['section'] == sec and int(q['start'], 16) <= a and a + n <= int(q['end'], 16)]
        v['units'][u + ' ' + sec] = dict(section=sec, place='%#010x' % a, size=n, hole=[h[0]['start'], h[0]['end']] if len(h) == 1 else None, ok=n > 0 and len(h) == 1)
        at.append((a, a + n, u))
    at.sort()
    v['overlap'] = [(p[2], q[2]) for p, q in zip(at, at[1:]) if p[1] > q[0]]
    v['ok'] = v['pinned'] and v['same_objects'] and all(x['ok'] for x in v['units'].values()) and not v['overlap']
    return v


def cmd_cmd(c):
    import kr_run
    os.chdir(ROOT)
    runs, exps = lines_now(c)
    absolute = [T.ABSLINE] if has_abs(runs) else []                          # plan 1073; plan 1077: the base lines too
    FA.write_cmd(c['run'], 'plan %d (%s): the %s lines (prefix renamed) and the units of %s, from %s'
                 % (c['plan'], c['decision'], c['base']['run'], ', '.join(os.path.basename(q['spec']) for q in c['probes']), c['stage']), absolute + runs, exps)
    r, e = kr_run.parse_cmdfile(R + 'tools/' + c['run'] + '.cmd')
    assert r[:len(absolute)] == [x.split() for x in absolute] and (len(r) - len(absolute), len(e)) == (len(runs), len(exps))   # the parser puts the marker first


def same_as(rid, new, k, old_rid, old, pk):
    """object new of rid (its lines k, k+1) against the object old of old_rid (lines pk, pk+1): canon, and the logs with the run directory renamed."""
    p, q, v = R + rid + '/out/' + new, R + old_rid + '/out/' + old, collections.OrderedDict()
    a, na = A.canon(p, rid)
    b, nb = A.canon(q, old_rid)
    v['object'] = [new, sha(p), sha(q)]
    v['equal'] = a == b and na == nb
    logs = lambda r, i: [x.replace((NDRV + R + r + '/').encode(), b'@R/') for j in (i, i + 1) for x in VA.log(R + r + '/out/_log', j)]
    v['logs_equal'] = logs(rid, k) == logs(old_rid, pk)
    v['ok'] = v['equal'] and v['logs_equal']
    return v


def no_debug(o):
    """a canon object without its debug records (plan 1071): header, sections, the symbols that are no stabs (full records, in order) and the
    relocations, an external one by the place of its symbol in that list; None when a relocation names a stab."""
    ns = [y for y in o['symbols'] if not y['stab']]
    at = {y['index']: i for i, y in enumerate(ns)}
    secs = []
    for s in o['sections']:
        rel = [dict(r, symbolnum=at.get(r['symbolnum'])) if r.get('extern') else dict(r) for r in s['relocs']]
        if any(r.get('extern') and r['symbolnum'] is None for r in rel):
            return None
        secs.append(dict(s, relocs=rel))
    return dict(head=o['head'], sections=secs, symbols=[{k: v for k, v in y.items() if k != 'index'} for y in ns])


def debug_only(rid, new, old_rid, old):
    """the two objects differ, and in their debug records only (plan 1071)."""
    a, b = A.canon(R + rid + '/out/' + new, rid)[0], A.canon(R + old_rid + '/out/' + old, old_rid)[0]
    stabs = lambda o: [{k: v for k, v in y.items() if k != 'index'} for y in o['symbols'] if y['stab']]
    return stabs(a) != stabs(b) and no_debug(a) is not None and no_debug(a) == no_debug(b)


def growth(new, old):
    """plan 1086: what object file new has more than old: {grown: section -> [old size, new size], added: section -> size, problems}.  Every section of old is in new; one of
    the same size has the same relocation places and kinds and the same bytes outside them; a larger one has no relocation in old and ends with the old bytes; an
    external name old defines stays at the same place of the old part; the COMMONs are the same; every name new does not define is one that old does not define."""
    import sparc_reloc as RL
    (a, x), (b, y) = [(macho_obj.parse(z), z) for z in (rb(new), rb(old))]
    key = lambda s: '%s,%s' % (s['segname'], s['sectname'])
    na, nb = {key(s): s for s in a['sections'] if s['size']}, {key(s): s for s in b['sections'] if s['size']}
    v, bad, shift = dict(grown={}, added={k: na[k]['size'] for k in na if k not in nb}), [], {}
    kinds = lambda s: sorted((r['address'], r['type'], r['length'], bool(r['pcrel'])) for r in s['relocs'] if RL.type_name(r) != 'PAIR')
    zero = lambda s: s['flags'] & 0xff == 1

    def plain(z, s):
        w = bytearray(z[s['offset']:s['offset'] + s['size']])
        for r in s['relocs']:
            n = RL.type_name(r)
            if n != 'PAIR':
                m = RL.MASK.get(n, 0xffffffff)
                assert n in RL.MASK or (n == 'VANILLA' and r['length'] == 2), n
                q = int.from_bytes(w[r['address']:r['address'] + 4], 'big') & ~m & 0xffffffff
                w[r['address']:r['address'] + 4] = q.to_bytes(4, 'big')
        return bytes(w)
    for k, s in nb.items():
        n = na.get(k)
        if n is None or n['flags'] != s['flags'] or n['align'] < s['align'] or n['size'] < s['size']:
            bad.append('section ' + k)
            continue
        shift[k] = n['size'] - s['size']
        if shift[k] == 0:
            if kinds(n) != kinds(s) or (not zero(s) and plain(x, n) != plain(y, s)):
                bad.append('bytes of ' + k)
        else:
            v['grown'][k] = [s['size'], n['size']]
            if zero(s) or s['relocs'] or x[n['offset'] + shift[k]:n['offset'] + n['size']] != y[s['offset']:s['offset'] + s['size']]:
                bad.append('old part of ' + k)
    ext = lambda o, kind: {q['name']: q for q in o['symbols'] if not q['stab'] and q['ext'] and q['kind'] == kind}
    place = lambda o, q: (key(o['sections'][q['sect'] - 1]), q['value'] - o['sections'][q['sect'] - 1]['addr'])
    da, db = ext(a, 'SECT'), ext(b, 'SECT')
    bad += ['name ' + n for n, q in db.items() if n not in da or (place(b, q)[0], place(b, q)[1] + shift.get(place(b, q)[0], 0)) != place(a, da[n])]
    if {n: q['value'] for n, q in ext(a, 'COMMON').items()} != {n: q['value'] for n, q in ext(b, 'COMMON').items()}:
        bad.append('commons')
    v['defines_more'] = sorted(set(da) - set(db))
    v['undefined_more'] = sorted(set(ext(a, 'UNDF')) - set(ext(b, 'UNDF')))
    bad += ['undefined ' + n for n in v['undefined_more'] if n in db]
    if not v['grown'] and not v['added']:
        bad.append('nothing more')
    v['problems'] = bad
    return v


def grown_judge(c, img, o, gs, recs, rows, man, runs, recs_, known):
    """plan 1086: {base object: its judgement} and [(name, section, place, size)] of the new parts."""
    rid, b, res, spans, bss = c['run'], c['base'], collections.OrderedDict(), [], []
    J = lambda x: json.loads(json.dumps({k: v for k, v in x.items() if k != 'object_sha256'}))
    for x, un in c['grown'].items():
        hit = [(s, i, u, recs_[q['record']]) for q in c['probes'] for s in [T.load(q['spec'])] for i, u in enumerate(s['units']) if u['name'] == un and un in q['skip']]
        on = c['prefix'] + x[len(b['prefix']):]
        k = [i for i, l in enumerate(runs) if l.endswith((' -o @R/stage/' + on, ' -o stage/' + on))]
        assert len(hit) == 1 and len(k) == 1 and k[0] > 0 and runs[k[0] - 1] == runs[k[0]].split(' -o ')[0].replace(' -c ', ' -M '), x
        (s, i, u, r), k = hit[0], k[0] - 1
        l = T.lines(s)[i]
        v = same_as(rid, on, k, T.rid(s), T.out(s, u), 2 * i)
        g, p = T.judge(img, o, gs, recs, rows, man, rid, u, on, k, l), T.judge(img, o, gs, recs, rows, man, T.rid(s), u, T.out(s, u), 2 * i, l)
        v.update(unit=un, status=g['status'], placements=g['placements'], sizes=g['sizes'], probe_run=T.rid(s))
        v['probe_ok'] = r['run'] == T.rid(s) and r['units'][un]['object_sha256'] == v['object'][2] and J(p) == J(r['units'][un]) == J(g)
        v['growth'] = w = growth(R + rid + '/out/' + on, R + b['run'] + '/out/' + x)
        own = Z.L.placements_from_image(img, R + b['run'] + '/out/' + x)
        v['text_place'] = own.get('__TEXT,__text') is not None and '%#010x' % own['__TEXT,__text'] == g['placements']['__TEXT,__text']
        at = {q: int(z, 16) for q, z in g['placements'].items() if z is not None}
        new = [(q, at.get(q), n[1] - n[0]) for q, n in w['grown'].items()] + [(q, at.get(q), n) for q, n in w['added'].items()]
        v['placed'] = all(a is not None for _, a, _ in new)
        spans += [(on, q, a, n) for q, a, n in new if a is not None]
        sta = grade_key(g['status'])
        v['grade'] = GRADE.get(sta, (None, None))[0] if not g['zero_fill'] else None
        if g['zero_fill'] == ['__DATA,__bss']:
            q = '__DATA,__bss'
            if q in w['added']:                                              # placed by its external name (m6_sparc_set.asm_checks: the names and the size of the open range)
                bss.append(on)
                v['bss'] = 'placed by its symbol'
                v['grade'] = 'OBJECT_MATCH, bss placed by its symbol' if sta == 'text+data supported' and u.get('bss') and at.get(q) == int(u['bss'][0], 16) else None
            else:                                                            # as the earlier record found it
                v['bss'] = [hex(lo) for lo, hi, n in known if KSA.norm(n) == KSA.norm(x) and hi - lo == g['sizes'][q] and (at.get(q) in (None, lo))]
                v['grade'] = GRADE.get(sta, (None, None))[1] if len(v['bss']) == 1 and q not in w['grown'] else None
        v['ok'] = v['ok'] and v['probe_ok'] and v['text_place'] and v['placed'] and not w['problems'] and v['grade'] is not None
        res[x] = v
    return res, spans, bss


def names_of(path):
    """plan 1090: the names of an object that are no stabs: defined (with their section), undefined, COMMON with their size, and the local ones."""
    ob = macho_obj.parse(rb(path))
    y = [q for q in ob['symbols'] if not q['stab']]
    sec = lambda q: '%s,%s' % tuple(ob['sections'][q['sect'] - 1][k] for k in ('segname', 'sectname')) if q['kind'] == 'SECT' else None
    return dict(external=sorted((q['name'], q['kind'], sec(q)) for q in y if q['ext']), commons=sorted((q['name'], q['value']) for q in y if q['ext'] and q['kind'] == 'COMMON'),
                local=sorted((q['name'], q['kind'], sec(q)) for q in y if not q['ext']))


def warnings_only(now, was):
    """plan 1090: two compile logs that are the same but for the line numbers in 'file:NN: warning:'."""
    f = lambda x: re.sub(rb'(?m)^(\S+\.[cm]):\d+: warning: ', rb'\1:N: warning: ', x)
    return len(now) == len(was) and [f(x) for x in now] == [f(x) for x in was]


def held_in(survey, x):
    """plan 1090: (the entry of base object x in the survey of the open ranges, it was held: L1 not matched and no place for its __text)"""
    f = [v for k, v in survey['objects'].items() if KSA.norm(k) == KSA.norm(x)]
    if len(f) != 1 or '__TEXT,__text' not in f[0]['sections']:
        return None, False
    s = f[0]['sections']['__TEXT,__text']
    return f[0], f[0]['l1'] == 'NOT_MATCH' and 'place' not in s


def replaced_judge(c, img, o, gs, recs, rows, man, runs, recs_):
    """plan 1090: {base object: its judgement}, [(name, section, place, size)] of the sections that had no place before, and the numbers of the compile logs that may differ."""
    rid, b, res, spans, logs = c['run'], c['base'], collections.OrderedDict(), [], set()
    J = lambda x: json.loads(json.dumps({k: v for k, v in x.items() if k != 'object_sha256'}))
    survey = json.load(open(c['rest'][0]))
    assert len(set(c['replaced'].values())) == len(c['replaced']) and not set(c['replaced']) & (set(c.get('grown', {})) | set(c.get('debug_only', {})))
    for x, un in c['replaced'].items():
        hit = [(s, i, u, recs_[q['record']]) for q in c['probes'] for s in [T.load(q['spec'])] for i, u in enumerate(s['units']) if u['name'] == un and un in q['skip']]
        on = c['prefix'] + x[len(b['prefix']):]
        k = [i for i, l in enumerate(runs) if l.endswith((' -o @R/stage/' + on, ' -o stage/' + on))]
        assert len(hit) == 1 and len(k) == 1, x
        (s, i, u, r), k = hit[0], k[0]
        mk = [z for z in (k - 1, k + 1) if 0 <= z < len(runs) and runs[z] == runs[k].split(' -o ')[0].replace(' -c ', ' -M ')]     # its -M line: before it, or after it (the L2 lines)
        assert len(mk) == 1, x
        mk = mk[0]
        l = T.lines(s)[i]
        log = lambda rr, j: [z.replace((NDRV + R + rr + '/').encode(), b'@R/') for z in VA.log(R + rr + '/out/_log', j)]
        was, now = R + b['run'] + '/out/' + x, R + rid + '/out/' + on
        a, z = A.canon(now, rid), A.canon(R + T.rid(s) + '/out/' + T.out(s, u), T.rid(s))
        v = collections.OrderedDict(object=[on, sha(now), sha(R + T.rid(s) + '/out/' + T.out(s, u))], equal=a == z, logs_equal=[log(rid, mk), log(rid, k)] == [log(T.rid(s), 2 * i), log(T.rid(s), 2 * i + 1)])
        v['ok'] = v['equal'] and v['logs_equal']
        g = T.judge(img, o, gs, recs, rows, man, T.rid(s), u, T.out(s, u), 2 * i, l)
        sp = Z.L.placements_from_image(img, now)                             # the object of this run against the original once more
        q = Z.L.compare(img, now, sp, by_symbol=set(sp))
        v['l1_here'] = q['object_verdict']
        v.update(unit=un, status=g['status'], placements=g['placements'], sizes=g['sizes'], zero_fill=g['zero_fill'], probe_run=T.rid(s))
        v['probe_ok'] = r['run'] == T.rid(s) and r['units'][un]['object_sha256'] == v['object'][2] and J(g) == J(r['units'][un]) and q['object_verdict'] == g['l1']['verdict'] == 'OBJECT_MATCH' and {z: '%#010x' % y for z, y in q['placements'].items() if y is not None} == {z: y for z, y in g['placements'].items() if y is not None}
        own = Z.L.placements_from_image(img, was)
        e, held = held_in(survey, x)
        v['held_before'] = bool(held and own.get('__TEXT,__text') is None)
        old = {q: e['sections'].get(q, {}).get('place') or ('%#010x' % own[q] if own.get(q) is not None else None) for q in g['sizes']} if e else {}
        v['newly_placed'] = [q for q in g['sizes'] if old.get(q) is None]
        v['old_places_kept'] = all(int(old[q], 16) == int(g['placements'][q], 16) for q in g['sizes'] if old.get(q) is not None)
        v['names_equal'] = names_of(now) == names_of(was)
        v['warnings_only'] = log(rid, mk) == log(b['run'], mk) and warnings_only(log(rid, k), log(b['run'], k))
        logs.add(k)
        v['fills'] = [[h['start'], h['end']] for h in survey['holes'] if h['section'] == '__TEXT,__text' and int(h['start'], 16) == int(g['placements']['__TEXT,__text'], 16) and int(h['end'], 16) - int(h['start'], 16) == g['sizes']['__TEXT,__text']]
        spans += [(on, q, int(g['placements'][q], 16), g['sizes'][q]) for q in v['newly_placed']]
        v['grade'] = 'OBJECT_MATCH' if grade_key(g['status']) == 'OBJECT_MATCH' and not g['zero_fill'] else None
        v['ok'] = bool(v['ok'] and v['probe_ok'] and v['held_before'] and '__TEXT,__text' in v['newly_placed'] and v['old_places_kept'] and v['names_equal'] and v['warnings_only'] and len(v['fills']) == 1 and v['grade'])
        res[x] = v
    return res, spans, logs


def stab_type(s, i, nums):
    """one stabs type of GCC 2.7 at s[i:]; (its text with every type number as '#', next i); the type numbers go to nums as [number, defined here]."""
    k = s[i]
    if k.isdigit():
        j = i
        while j < len(s) and s[j].isdigit():
            j += 1
        nums.append([int(s[i:j]), s[j:j + 1] == '='])
        if s[j:j + 1] != '=':
            return '#', j
        t, j = stab_type(s, j + 1, nums)
        return '#=' + t, j
    if k in '*f&Bk':
        t, j = stab_type(s, i + 1, nums)
        return k + t, j
    if k == 'x':                                                             # a cross reference: xs<tag>:
        j = s.index(':', i) + 1
        assert s[i + 1] in 'sue'
        return s[i:j], j
    if k == 'r':
        t, j = stab_type(s, i + 1, nums)
        m = re.compile(r';-?\d+;-?\d+;').match(s, j)
        return 'r' + t + m.group(0), m.end()
    if k == 'a':
        assert s[i + 1] == 'r'
        t, j = stab_type(s, i + 1, nums)
        u, j = stab_type(s, j, nums)
        return 'a' + t + u, j
    if k == 'e':
        m = re.compile(r'e(?:[\w$]+:-?\d+,)*;').match(s, i)
        return m.group(0), m.end()
    if k in 'su':
        m = re.compile(r'\d+').match(s, i + 1)
        out, j = k + m.group(0), m.end()
        while s[j] != ';':
            n = s.index(':', j)
            assert re.match(r'[\w$]*$', s[j:n]), s[j:n]
            v = n + 3 if s[n + 1] == '/' else n + 1                          # an instance variable: /0, /1 or /2 (private, protected, public) before its type
            t, e = stab_type(s, v, nums)
            m = re.compile(r',\d+,\d+;').match(s, e)
            out, j = out + s[j:v] + t + m.group(0), m.end()
        return out + ';', j + 1
    raise AssertionError('stabs type %r' % s[i:i + 40])


def stab_text(name):
    """(the text of a symbol stab with its type numbers as '#', the type numbers)"""
    m = re.match(r'[-+]\[[^\]]*\]:|[^:]*:', name)
    m2 = re.compile(r'[A-Za-z]*').match(name, m.end())
    nums = []
    t, j = stab_type(name, m2.end(), nums)
    rest = name[j:]
    assert re.match(r'(,[\w$]+,[\w$]+)?$', rest), rest
    return name[:m2.end()] + t + rest, nums


def stab_records(syms):
    """the debug records of a canon object in order: [everything but the place in the table, text, type numbers]; continued strings joined."""
    res, open_ = [], False
    for y in syms:
        if y['stab']:
            if open_:
                assert y['name'] and y['type'] == res[-1][0]['type']
                res[-1][1] += y['name']
            else:
                res.append([{k: v for k, v in y.items() if k not in ('index', 'name')}, y['name'], []])
            open_ = res[-1][1].endswith('\\')
            if open_:
                res[-1][1] = res[-1][1][:-1]
    assert not open_
    for r in res:
        if r[0]['type'] in (0x20, 0x24, 0x26, 0x28, 0x40, 0x80, 0xa0) and ':' in r[1]:                 # GSYM FUN STSYM LCSYM RSYM LSYM PSYM
            r[1], r[2] = stab_text(r[1])
    return res


def stabs_plus(old, new, added):
    """new = old plus the records whose texts are added (one place), the type numbers renamed one to one."""
    texts = [r[1] for r in new]
    at = [i for i in range(len(new) - len(added) + 1) if texts[i:i + len(added)] == added]
    if len(at) != 1 or len(new) != len(old) + len(added) or any(r[1] in added for r in old):
        return False
    rest, own = new[:at[0]] + new[at[0] + len(added):], [n for r in new[at[0]:at[0] + len(added)] for n in r[2]]
    made = {n for n, d in own if d}
    if {n for n, _ in own} != made:                                          # an added type names no type but the added ones
        return False
    fwd, back = {}, {}
    for a, b in zip(old, rest):
        if a[:2] != b[:2] or [d for _, d in a[2]] != [d for _, d in b[2]]:
            return False
        for (x, _), (y, _) in zip(a[2], b[2]):
            if fwd.setdefault(x, y) != y or back.setdefault(y, x) != x:
                return False
    return not made & set(back)


def header_only(rid, new, old_rid, old, added):
    """the objects differ only by the debug records of the types a header declares more (plan 1073)."""
    a, b = A.canon(R + rid + '/out/' + new, rid)[0], A.canon(R + old_rid + '/out/' + old, old_rid)[0]
    return no_debug(a) is not None and no_debug(a) == no_debug(b) and stabs_plus(stab_records(b['symbols']), stab_records(a['symbols']), added)


def known_bss(c):
    """[(lo, hi, name)] of the inferred __bss places of the earlier runs."""
    res = B.others39() + [(B.BSS[0], B.BSS[1], B.OUTNAME[B.BSS_UNIT])]
    for p, h in c['bss_known']:
        assert sha(p) == h
        for u, v in json.load(open(p))['summary']['units'].items():
            if v['bss']:
                res.append((int(v['bss']['candidate'][0], 16), int(v['bss']['candidate'][1], 16), v['object'][0]))
        for v in json.load(open(p))['summary'].get('grown', {}).values():    # plan 1090: a __bss that came with the grown object (plan 1086: locore.s)
            if v.get('bss') == 'placed by its symbol':
                q = '__DATA,__bss'
                assert q in v['growth']['added'] and v['ok'] is True
                res.append((int(v['placements'][q], 16), int(v['placements'][q], 16) + v['sizes'][q], v['object'][0]))
    return res


def infer(O, path, x):
    """the __bss place; the section places of the judgement x are used (an object without a text symbol gets them from its ObjC records)."""
    pl = {k: int(v, 16) for k, v in x['placements'].items() if v is not None and k != '__DATA,__bss'}
    keep = Z.L.placements_from_image
    own = keep(O.img, path)
    assert all(own[k] == pl[k] for k in own if own[k] is not None and k in pl), 'places'
    Z.L.placements_from_image = lambda img, p: dict(own, **pl)
    try:
        return Z.analyse(O, os.path.basename(path), path)
    finally:
        Z.L.placements_from_image = keep


def to_bss(path):
    """[(section, relocation)] of the relocations that name the __bss of the object: local, scattered or by a symbol in it (plan 1073)."""
    ob = macho_obj.parse(rb(path))
    z = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__DATA', '__bss')][0]
    inside = {y['index'] for y in ob['symbols'] if not y['stab'] and y['kind'] == 'SECT' and y['sect'] == z['index']}
    res = []
    for s in ob['sections']:
        for r in s['relocs']:
            hit = z['addr'] <= r['value'] < z['addr'] + z['size'] if r['scattered'] else r['symbolnum'] in inside if r['extern'] else r['type'] != 1 and r['symbolnum'] == z['index']
            if hit:
                res.append((Z.L.key(s), r))
    return ob, z, res


def bss_pointer(O, path, v, places, at):
    """plan 1073: as m4_sparc_srmadopt.bss_infer (plan 1028): the place is solved by the instruction references, then the one pointer word of __data at
    offset `at`, which zerofill_sparc.py has no rule for, is checked against it.  v = the analysis (rejected for that pointer only)."""
    ob, z, refs = to_bss(path)
    f = lambda k: [(x['field'], x['V']) for x in v['records'] if x['type'] == k]
    v = dict(v, tool_problems=list(v['problems']), tool_solve=v['solve'])
    only = v['problems'] == ['unsupported VANILLA length 2 pcrel 0 at __DATA,__data+%#x' % at] and v['solve'] == 'problems'
    d, why = Z.solve(f('HI22'), f('LO10'))
    v['solve'] = why
    if d is None or not only:
        return dict(v, checks={})
    lo = Z.place(z['addr'], d)
    hi = lo + z['size']
    q = [r for k, r in refs if k == '__DATA,__data']
    b, s = rb(path), [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__DATA', '__data')][0]
    word = int.from_bytes(b[s['offset'] + at:s['offset'] + at + 4], 'big')
    g = O.img.read(int(places['__DATA,__data'], 16) + at, 4)
    c = collections.OrderedDict()
    c['range_not_wrapping'] = hi <= Z.M
    c['aligned'] = lo % (1 << z['align']) == 0
    c['inside_zero_fill_image_section'] = any((t['segname'], t['sectname'], t['flags'] & 0xff) == ('__DATA', '__bss', 1) and t['addr'] <= lo and hi <= t['addr'] + t['size'] for t in O.img.o['sections'])
    c['no_image_symbol_inside'] = not [y for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT' and lo <= y['value'] < hi]
    c['field_targets_in_range'] = bool(v['records']) and all(Z.target_in_range(x, z['addr'], z['size']) for x in v['records'])
    c['equal_to_l1_placement'] = places['__DATA,__bss'] is not None and int(places['__DATA,__bss'], 16) == lo
    c['pointer_relocation'] = len(q) == 1 and (q[0]['address'], q[0]['type'], q[0]['length'], bool(q[0]['pcrel']), bool(q[0]['extern']), bool(q[0]['scattered'])) == (at, 0, 2, False, False, False)
    c['pointer_word'] = 0 <= word - z['addr'] < z['size'] and g is not None and int.from_bytes(g, 'big') == Z.place(word, d)
    los = sorted((x for x in v['records'] if x['type'] == 'LO10'), key=lambda x: (x['section'], x['address']))
    d2, why2 = Z.solve(f('HI22'), [((x['field'] + 4) % Z.B if k == 0 else x['field'], x['V']) for k, x in enumerate(los)])
    return dict(v, problems=[], candidate=[lo, hi], checks=c, negative_check=dict(detected=d2 is None, why=why2), pointer=[at, hex(word), g and g.hex()])


def bss_unreferenced(O, path, v, place, known):
    """plan 1073: no relocation names the __bss; its place is the gap between two known places, which it fills exactly.  This is a place by the order of the
    objects, no proof that the original has the variable."""
    ob, z, refs = to_bss(path)
    lo, hi = int(place[0], 16), int(place[1], 16)
    c = collections.OrderedDict()
    c['no_relocation'] = refs == [] and v['references'] == 0 and v['problems'] == []
    c['size'] = hi - lo == z['size']
    c['aligned'] = lo % (1 << z['align']) == 0
    c['inside_zero_fill_image_section'] = any((t['segname'], t['sectname'], t['flags'] & 0xff) == ('__DATA', '__bss', 1) and t['addr'] <= lo and hi <= t['addr'] + t['size'] for t in O.img.o['sections'])
    c['no_image_symbol_inside'] = not [y for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT' and lo <= y['value'] < hi]
    c['neighbours'] = [n for a, b, n in known if b == lo] == [place[2]] and [n for a, b, n in known if a == hi] == [place[3]]
    c['no_overlap'] = MM.overlaps((lo, hi), known) == []
    return dict(candidate=[hex(lo), hex(hi)], against=len(known), overlapping=MM.overlaps((lo, hi), known), neighbours=KSA.neighbours((lo, hi), known), checks=c, analysis={k: t for k, t in v.items() if k != 'records'},
                conclusion='gap-inferred' if all(c.values()) else 'fail')


def bss_judge(c, O, found, known):
    """found: [(unit, path, judgement)]; every place against the known ones and the other new ones."""
    z = {u: infer(O, p, x) for u, p, x in found}
    ptr, unref = c.get('bss_pointer', {}), c.get('bss_unreferenced', {})
    assert set(ptr) | set(unref) <= set(z) and not set(ptr) & set(unref)
    pre = {}
    for u, p, x in found:                                                    # plan 1073
        if u in ptr:
            z[u] = bss_pointer(O, p, z[u], x['placements'], ptr[u])
        elif u in unref:
            pre[u] = (p, z.pop(u))
    new = {u: tuple(v['candidate']) for u, v in z.items() if v.get('candidate')}
    res = {}
    for u, v in z.items():
        oth = known + [(a, b, n) for n, (a, b) in new.items() if n != u]
        neg = v.get('negative_check', {}).get('detected') is True
        ck = v['problems'] == [] and v['solve'] == 'unique' and len(v['checks']) == (8 if u in ptr else 7) and u in new and MM.overlaps(new[u], oth) == []
        failed = sorted(k for k, t in v['checks'].items() if not t)
        ck = ck and failed == []
        res[u] = dict(candidate=[hex(t) for t in new.get(u, ())], against=len(oth), overlapping=MM.overlaps(new[u], oth) if u in new else None, neighbours=KSA.neighbours(new[u], oth) if u in new else None,
                      analysis={k: t for k, t in v.items() if k != 'records'}, conclusion=Z.conclude(ck, neg))
    for u, (p, v) in pre.items():                                            # against the places just found as well; each of them must be inferred
        res[u] = bss_unreferenced(O, p, v, unref[u], known + [(a, b, n) for n, (a, b) in new.items() if res[n]['conclusion'] == 'reference-inferred'])
    return {u: res[u] for u, _, _ in found}


def cmd_compare(c, path, outp):
    os.chdir(ROOT)
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    S, b, rid = collections.OrderedDict(), c['base'], c['run']
    us = units(c)
    recs_ = {q['record']: json.load(open(q['record'])) for q in c['probes']}
    prev = json.load(open(b['record'][0]))
    S['records_ok'] = sha(b['record'][0]) == b['record'][1] and prev['summary']['accepted'] is True and prev['run'] == b['run'] and all(all(r['integrity'].values()) for r in recs_.values())
    S['fingerprints_ok'] = rb(c['fingerprints'][0]) == rb(c['fingerprints'][1]) == rb(DA.FP_BASE)
    m, m0 = json.load(open(c['stage'] + '.manifest.json')), {e[0]: e for e in json.load(open(b['stage'] + '.manifest.json'))['files']}
    f = {e[0]: e for e in m['files']}
    w = P.walk(c['stage'])
    S['stage'] = dict(files=len(f), replaced=len(m['replaced']), added=len(m['added']), precheck=len(m['precheck']), manifest_sha256=sha(c['stage'] + '.manifest.json'))
    chg = sorted(k for k in m0 if f.get(k) != m0[k])
    if c.get('stage_changed'):
        S['stage']['changed'] = chg
    reuse = c['stage'] == b['stage']                                         # plan 1079: no new file, the stage and the gates of the base record
    if reuse:
        pin = lambda p: prev['inputs'].get(p) == sha(p)
        S['base_ok'] = (c['new_gate'] is None and not c.get('stage_changed') and prev['stage'] == c['stage'] and pin(c['stage'] + '.manifest.json') and pin(b['gates']) and m['plan'] == prev['plan']
                        and pin(R + 'tools/' + b['run'] + '.cmd') and pin(R + b['run'] + '/run.cmd') and pin(R + b['run'] + '/output.manifest') and VA.output_manifest_ok(R + b['run'], [l.split()[1] for l in base_lines(c)[1]])
                        and c['expect']['modules_before'] == prev['summary']['m6_objc_modules']['now'])
    S['stage_ok'] = ([len(f), len(m['replaced']), len(m['added']), len(m['precheck'])] == c['stage_counts'] and all(x['ok'] for x in m['precheck']) and w == {k: e[2] for k, e in f.items()} == P.walk(c['same_stage'])
                     ) if reuse else (m['plan'] == c['plan'] and m['test_stage'] == b['stage'] and m['test_stage_manifest_sha256'] == sha(b['stage'] + '.manifest.json')
                     and [len(f), len(m['replaced']), len(m['added']), len(m['precheck'])] == c['stage_counts'] and all(x['ok'] for x in m['precheck'])
                     and chg == c.get('stage_changed', []) and w == {k: e[2] for k, e in f.items()} == P.walk(c['same_stage']) and all(e[1].startswith(('07_kernel/', '08_build/')) or k in m0 for k, e in f.items()))
    gp = b['gates'] if reuse else os.path.dirname(c['fingerprints'][0]).replace('m6p', 'm3p') + '/gates/gates.json'
    g, g0 = json.load(open(gp)), json.load(open(b['gates']))
    S['gates_ok'] = (g['plan'] == prev['plan'] if reuse else g['plan'] == c['plan'] and set(g['gates']) == set(g0['gates']) | {c['new_gate']}) and all(v['ok'] for v in g['gates'].values())
    runs, exps = lines_now(c, us)
    S['run'], names = A.integrity(rid, c['stage'])
    if has_abs(runs):                                     # plan 1073: the marker of the run and the ABSROOT line in both command files
        T.abs_integrity(None, S['run'], rid, c['stage'])
    S['run_ok'] = all(S['run'].values())
    S['commands_ok'] = A.run_lines(rid) == runs and ['EXPECT ' + x for x in names] == exps
    br, be = base_lines(c)
    bn, nb = [l.split()[1] for l in be], len(br)
    rd, bd = R + rid + '/out/', R + b['run'] + '/out/'
    ren = lambda x: c['prefix'] + x[len(b['prefix']):]
    byte = [x for x in bn if rb(bd + x) == rb(rd + ren(x))]
    can = [x for x in bn if x not in byte and A.canon(rd + ren(x), rid) == A.canon(bd + x, b['run'])]
    dbg = [x for x in bn if x in c.get('debug_only', {}) and x not in byte and x not in can and debug_only(rid, ren(x), b['run'], x)]
    hd = c.get('debug_only_header')
    if hd:                                                                   # plan 1073: a header declares more types; every object that differs reads it
        want, line = {}, {l.split(' -o ')[1]: i for i, l in enumerate(runs) if ' -c ' in l}
        for x in [x for x in bn if x not in byte and x not in can and x not in dbg]:
            i = [i for o, i in line.items() if o.endswith('stage/' + ren(x))]
            assert len(i) == 1
            src, dirn = runs[i[0]].split(' -c ')[1].split(' -o ')[0], runs[i[0]].split()[1] if runs[i[0]].startswith('RUNIN ') else None
            mk = [k for k in (i[0] - 1, i[0] + 1) if 0 <= k < len(runs) and runs[k] == runs[i[0]].split(' -c ')[0] + ' -M ' + src]    # its -M line, before or after it
            assert len(mk) == (0 if x in hd['no_dependency_line'] else 1), x
            if mk:
                reads = hd['header'] in T.deps(rid, dirn, rb(R + rid + '/out/_log/%02d.out' % mk[0]).decode('latin1'))[1]
            else:                                                            # no -M line in the run: the old object has the record of a structure that only this header declares
                reads = sum(r[1].startswith(hd['own_record']) for r in stab_records(A.canon(R + b['run'] + '/out/' + x, b['run'])[0]['symbols'])) == 1
            want[x] = reads and header_only(rid, ren(x), b['run'], x, hd['added'])
        hdr = [x for x in bn if want.get(x)]
        dbg = [x for x in bn if x in dbg or x in hdr]
        S['cohort_header'] = dict(header=hd['header'], added=hd['added'], objects=hdr, no_dependency_line=[x for x in hdr if x in hd['no_dependency_line']], failed=sorted(x for x in want if not want[x]))
    grw = [x for x in bn if x in c.get('grown', {}) and x not in byte and x not in can and x not in dbg]      # plan 1086
    rep = [x for x in bn if x in c.get('replaced', {}) and x not in byte and x not in can and x not in dbg and x not in grw]      # plan 1090
    norm = lambda r, k: [x.replace((NDRV + R + r + '/').encode(), b'@R/') for x in VA.log(R + r + '/out/_log', k)]
    S['cohort'] = dict(objects=len(bn), same_bytes=len(byte), same_but_the_run_directory=can, differ=[x for x in bn if x not in byte and x not in can and x not in dbg and x not in grw and x not in rep], logs_differ=[k for k in range(nb) if norm(b['run'], k) != norm(rid, k)])
    log_ok = set()                                                           # plan 1077: compile logs that may differ (line numbers of warnings): those of debug_only, equal to the probe's
    if c.get('debug_only'):                                                  # plan 1071: each is also the object of its probe, judged against the original there
        S['cohort']['debug_records_only'] = collections.OrderedDict()
        for x in [x for x in dbg if x in c['debug_only']]:
            un = c['debug_only'][x]
            s, i, r = [(s, i, recs_[q['record']]) for q in c['probes'] for s in [T.load(q['spec'])] for i, u in enumerate(s['units']) if u['name'] == un and un in q['skip']][0]
            k = [i_ for i_, l in enumerate(runs) if l.endswith((' -o @R/stage/' + ren(x), ' -o stage/' + ren(x)))]   # plan 1077: both forms, its -M line before it
            assert len(k) == 1 and k[0] > 0 and runs[k[0] - 1] == runs[k[0]].split(' -o ')[0].replace(' -c ', ' -M '), x
            k = k[0] - 1
            log_ok.add(k + 1)
            y = same_as(rid, ren(x), k, T.rid(s), T.out(s, s['units'][i]), 2 * i)
            y['probe_status'], y['probe_run'] = r['status'][un], T.rid(s)
            y['ok'] = y['ok'] and r['run'] == T.rid(s) and r['units'][un]['object_sha256'] == y['object'][2] and grade_key(r['status'][un]) in GRADE
            S['cohort']['debug_records_only'][x] = y
    if c.get('replaced'):                                                    # plan 1090: judged before the cohort is, their compile logs may differ
        ctx = T.context()
        S['replaced'], rspans, rlogs = replaced_judge(c, *ctx, {k: e[2] for k, e in f.items()}, runs, recs_)
        S['replaced_ok'] = list(S['replaced']) == list(c['replaced']) and all(v['ok'] for v in S['replaced'].values())
        log_ok |= rlogs
    else:
        ctx, rspans = None, []
    S['cohort_ok'] = S['run_ok'] and [x for x in dbg if not hd or x not in hdr] == sorted(c.get('debug_only', {}), key=bn.index) and (not hd or len(hdr) == hd['objects']) and all(y['ok'] for y in S['cohort'].get('debug_records_only', {}).values()) and len(byte) + len(can) + len(dbg) + len(grw) + len(rep) == len(bn) and sorted(grw) == sorted(c.get('grown', {})) and sorted(rep) == sorted(c.get('replaced', {})) and not S['cohort']['differ'] and not set(S['cohort']['logs_differ']) - log_ok and all(A.canon(rd + ren(x), rid)[1] > 0 for x in can)
    img, o, gs, recs, rows = ctx or T.context()
    man, S['units'], found = {k: e[2] for k, e in f.items()}, collections.OrderedDict(), []
    J = lambda x: json.loads(json.dumps({k: v for k, v in x.items() if k != 'object_sha256'}))
    for j, (s, u, n, l, on, rp) in enumerate(us):
        k, r = nb + 2 * j, recs_[rp]
        v = same_as(rid, on, k, T.rid(s), T.out(s, u), 2 * n)
        x, y = T.judge(img, o, gs, recs, rows, man, rid, u, on, k, l), T.judge(img, o, gs, recs, rows, man, T.rid(s), u, T.out(s, u), 2 * n, l)
        v['probe_ok'] = r['run'] == T.rid(s) and r['units'][u['name']]['object_sha256'] == v['object'][2] and r['status'][u['name']] == y['status'] and (c['plan'] < 1077 or J(y) == J(r['units'][u['name']]))   # plan 1077: all of the pinned judgement (the plan 1058 records have an older form)
        v['judgement_equal_probe'] = J(x) == J(y)
        v.update((t, x[t]) for t in (('row', 'module', 'status', 'first_status', 'rule_f', 'rule_j', 'rule_k', 'commons', 'zero_fill') if u['kind'] != 'data' else ('module', 'status', 'commons', 'zero_fill')))
        if u['kind'] == 'data':                                              # plan 1077: no text
            assert '__TEXT,__text' not in x['sizes']
            v['data'] = [u['section'], x['placements'][u['section']], x['sizes'][u['section']]]
        v['text'], v['bytes'], v['probe_run'], v['bss'], v['grade'] = x['placements']['__TEXT,__text'] if u['kind'] != 'data' else None, x['sizes'].get('__TEXT,__text', 0), T.rid(s), None, None
        S['units'][u['name']] = v
        if x['zero_fill']:
            found.append((u['name'], rd + on, x))
    known = known_bss(c)
    spans, grown_bss = [], []
    if c.get('grown'):
        S['grown'], spans, grown_bss = grown_judge(c, img, o, gs, recs, rows, man, runs, recs_, known)
        S['grown_ok'] = list(S['grown']) == list(c['grown']) and all(v['ok'] for v in S['grown'].values())
    for u, z in bss_judge(c, P.OrigImg('sparc'), found, known).items():
        S['units'][u]['bss'] = z
    for v in S['units'].values():
        a, i = GRADE.get(grade_key(v['status']), (None, None))
        v['grade'] = a if not v['zero_fill'] else i if v['zero_fill'] == ['__DATA,__bss'] and v['bss']['conclusion'] == 'reference-inferred' else None
        if v['zero_fill'] == ['__DATA,__bss'] and v['bss']['conclusion'] == 'gap-inferred' and i == 'L1_RESOLVED+BSS_INFERRED':   # plan 1073
            v['grade'] = 'L1_RESOLVED+BSS_UNREFERENCED'
        v['ok'] = v['ok'] and v['probe_ok'] and v['judgement_equal_probe'] and v['grade'] is not None
    S['units_ok'] = len(S['units']) == len(us) and all(v['ok'] for v in S['units'].values())
    t = sorted((int(v['text'], 16), int(v['text'], 16) + v['bytes'], u) for u, v in S['units'].items() if v['text'])
    S['text_overlap'] = [(p[2], q[2]) for p, q in zip(t, t[1:]) if p[1] > q[0]]
    S['text_ok'] = not S['text_overlap']
    spans = spans + rspans                                                   # plan 1090
    if c.get('rest') or c.get('grown') or any(x[1]['kind'] == 'data' for x in us):             # plan 1077
        S['rest'] = rest_check(c, us, S, bd, bn, prev if reuse else None, spans)
        S['rest_ok'] = S['rest']['ok']
    old, new = [rd + x for x in names[:len(bn)]], [rd + x[4] for x in us]
    d1, u1, c1, _ = DA.cohort([bd + x if x in grw or x in rep else q for x, q in zip(bn, old)])         # plan 1086: before, the grown and replaced objects as they were
    d2, u2, c2, tw = DA.cohort(old + new)
    dn, un, cn, _ = DA.cohort(new)
    n_ = S['names'] = collections.OrderedDict(defined_twice=tw, overlap=sorted(dn & d1), common_sizes_differ=sorted(n for n in cn if len(c2[n]) != 1), common_added=sorted(set(cn) - set(c1) - d1))
    for k, cc in (('all', True), ('strict', False)):
        x, y = DA.missing(d1, u1, c1, cc), DA.missing(d2, u2, c2, cc)
        n_[k] = dict(before=len(x), after=len(y), gone=sorted(x - y), new=sorted(y - x))
    e = c['expect']
    S['names_ok'] = not tw and not n_['overlap'] and not n_['common_sizes_differ'] and n_['common_added'] == e['names']['common_added'] and all([n_[k]['before'], n_[k]['after'], len(n_[k]['gone']), len(n_[k]['new'])] == e['names'][k] for k in ('all', 'strict'))
    was, now = FA.bss_objects(R + b['run'], bn), FA.bss_objects(R + rid, names)
    S['bss_set'] = dict(before=len(was), now=len(now), known_places=len(known), new=sorted(set(now) - set(was)))
    S['bss_set_ok'] = [len(was), len(now)] == e['bss_objects'] and set(was) <= set(now) and {KSA.norm(n) for _, _, n in known} == set(was) and len(known) == len(was) and len(now) - len(was) == len(found) + len(grown_bss)
    S['accepted'] = all(S[k] for k in S if k.endswith('_ok'))
    cnt = lambda q: dict(sorted(collections.Counter(v['grade'] for v in S['units'].values() if q(v)).items()))
    if S['accepted']:
        k = cnt(lambda v: v['module'])
        tot = collections.Counter(e['modules_before']) + collections.Counter(k)
        S['m6_objc_modules'] = dict(modules=73, added=k, now=dict(sorted(tot.items())), remaining=73 - sum(tot.values()))
        S['m6_other_files'] = dict(added=cnt(lambda v: not v['module']))
        S['m6_bytes_added'] = sum(v['bytes'] for v in S['units'].values())
        if any('data' in v for v in S['units'].values()):
            S['m6_data_bytes_added'] = sum(v['data'][2] for v in S['units'].values() if 'data' in v)
        if c.get('grown'):
            S['grown_bytes'] = {q: sum(n for _, z, _, n in spans if z == q) for q in sorted({z for _, z, _, _ in spans})}
        if c.get('replaced'):
            S['replaced_bytes'] = {q: sum(n for _, z, _, n in rspans if z == q) for q in sorted({z for _, z, _, _ in rspans})}
        S['m4_ledger'] = dict(accepted=DA.LEDGER_M4[0], by_grade=DA.LEDGER_M4[1], changed=False)
    files = ([path, P.IMG['sparc'], T.TSV[0], T.ROWS[0], gp, b['gates'], b['record'][0], DA.FP_BASE] + list(c['fingerprints']) + [x + '.manifest.json' for x in (c['stage'], b['stage'], c['same_stage'])]
             + [y for q in c['probes'] for y in (q['spec'], q['record'])] + [R + 'tools/' + b['run'] + '.cmd', R + 'tools/' + rid + '.cmd', R + rid + '/run.cmd', R + rid + '/output.manifest'] + [p for p, _ in c['bss_known']] + c.get('rest', [])[:1] + [p for p, _ in c.get('rest_through', [])])
    out = dict(plan=c['plan'], decisions=['D189', c['decision']], run=rid, stage=c['stage'], inputs={x: sha(x) for x in files},
               tools={x: sha(os.path.join(HERE, x)) for x in ('m6_sparc_adopt.py', 'm6_sparc_set.py', 'm6_sparc_g3p.py', 'm6_sparc_g2p.py', 'm6_sparc_g2adopt.py', 'm6_sparc_lkadopt.py', 'm6_sparc_lkp.py', 'm5_sparc_l1resolve.py',
                                                             'objc_sparc_place.py', 'objc_meta_sparc.py', 'stage_sparc.py', 'zerofill_sparc.py', 'm5_sparc_dfadopt.py', 'm5_sparc_dfp.py', 'm5_sparc_probe.py', 'm5_sparc_minimon.py',
                                                             'm4_sparc_ksadopt.py', 'm4_sparc_faadopt.py', 'm5_sparc_vuadopt.py', 'l1_sparc.py', 'l1_compare.py', 'macho_obj.py', 'sparc_reloc.py', 'kr_run.py')},
               limits='SPARC only, compile only (no link, no boot); L1_RESOLVED (rules F, J, K) does not tell two addresses with equal contents apart and is counted apart from OBJECT_MATCH (D189); a __bss place is inferred from the '
                      'references, its owner is not verified; COMMON allocation, link-time name resolution, __OBJC section order, selector and string pooling are not verified',
               summary=S)
    with open(outp, 'x') as f_:
        f_.write(json.dumps(out, indent=1) + '\n')
    for u, v in S['units'].items():
        print('%-22s %-28s %s' % (u, v['grade'], v['ok'] if v['ok'] else {k: v[k] for k in ('equal', 'logs_equal', 'probe_ok', 'judgement_equal_probe', 'status')}))
    print({k: S[k] for k in S if k.endswith('_ok') or k == 'accepted'})
    print(S['stage'], S['bss_set'], {k: S.get(k) for k in ('m6_objc_modules', 'm6_other_files', 'm6_bytes_added')})
    return S['accepted']


def main():
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == 'cmd':
        cmd_cmd(load(a[1]))
    elif len(a) == 3 and a[0] == 'compare':
        sys.exit(0 if cmd_compare(load(a[1]), a[1], a[2]) else 1)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
