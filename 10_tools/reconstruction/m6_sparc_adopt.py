#!/usr/bin/env python3
"""m6_sparc_adopt.py -- plan 1062 (D396): the units of m6_sparc_set.py probes in the SPARC build, read from a configuration file.
Run <run> = the lines of the base run (prefix renamed) + the -M and compile lines of the listed probe units (output renamed), from the stage of
stage_sparc.py --plan <plan>.  compare accepts only if every *_ok entry holds: pinned inputs, stage, gates, run; the base objects and logs unchanged;
each unit equal to its probe object (m6_sparc_lkadopt.canon) and judged again in this run (m6_sparc_set.judge) as the probe object is; the __bss place
of each unit that has one inferred (zerofill_sparc.analyse, unique, negative check detected, no overlap); the name counts as configured.
Grades, counted apart: OBJECT_MATCH, L1_RESOLVED_MATCH (D189), CODE+BSS_INFERRED, L1_RESOLVED+BSS_INFERRED (rule F and an inferred __bss place).
SPARC only, compile only (no link, no boot).
  python3 10_tools/reconstruction/m6_sparc_adopt.py cmd CONFIG | compare CONFIG RECORD.json
Configuration: plan, decision, run, prefix, stage, stage_counts, base {run, prefix, cmd_sha256, stage, record [path, sha256], gates}, probes [{spec, record, sha256, skip}],
  same_stage (the probe stage the stage must equal), new_gate, fingerprints, bss_known (records with inferred places after plan 1055), expect {names, bss_objects, modules_before}.
"""
import sys, os, json, collections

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
GRADE = {'OBJECT_MATCH': ('OBJECT_MATCH', 'CODE+BSS_INFERRED'), 'L1_RESOLVED_MATCH': ('L1_RESOLVED_MATCH', None),
         'text+data supported': (None, 'CODE+BSS_INFERRED'), 'text+data supported (rule F)': (None, 'L1_RESOLVED+BSS_INFERRED')}


def load(path):
    c = json.load(open(os.path.join(ROOT, path)))
    assert set(c) == {'plan', 'decision', 'run', 'prefix', 'stage', 'stage_counts', 'base', 'probes', 'same_stage', 'new_gate', 'fingerprints', 'bss_known', 'expect'} | (set(c) & {'stage_changed', 'debug_only'})   # plan 1071: two optional keys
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


def cmd_cmd(c):
    import kr_run
    os.chdir(ROOT)
    runs, exps = lines_now(c)
    FA.write_cmd(c['run'], 'plan %d (%s): the %s lines (prefix renamed) and the units of %s, from %s'
                 % (c['plan'], c['decision'], c['base']['run'], ', '.join(os.path.basename(q['spec']) for q in c['probes']), c['stage']), runs, exps)
    r, e = kr_run.parse_cmdfile(R + 'tools/' + c['run'] + '.cmd')
    assert (len(r), len(e)) == (len(runs), len(exps))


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


def known_bss(c):
    """[(lo, hi, name)] of the inferred __bss places of the earlier runs."""
    res = B.others39() + [(B.BSS[0], B.BSS[1], B.OUTNAME[B.BSS_UNIT])]
    for p, h in c['bss_known']:
        assert sha(p) == h
        for u, v in json.load(open(p))['summary']['units'].items():
            if v['bss']:
                res.append((int(v['bss']['candidate'][0], 16), int(v['bss']['candidate'][1], 16), v['object'][0]))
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


def bss_judge(c, O, found, known):
    """found: [(unit, path, judgement)]; every place against the known ones and the other new ones."""
    z = {u: infer(O, p, x) for u, p, x in found}
    new = {u: tuple(v['candidate']) for u, v in z.items() if v.get('candidate')}
    res = {}
    for u, v in z.items():
        oth = known + [(a, b, n) for n, (a, b) in new.items() if n != u]
        neg = v.get('negative_check', {}).get('detected') is True
        ck = v['problems'] == [] and v['solve'] == 'unique' and len(v['checks']) == 7 and u in new and MM.overlaps(new[u], oth) == []
        failed = sorted(k for k, t in v['checks'].items() if not t)
        ck = ck and failed == []
        res[u] = dict(candidate=[hex(t) for t in new.get(u, ())], against=len(oth), overlapping=MM.overlaps(new[u], oth) if u in new else None, neighbours=KSA.neighbours(new[u], oth) if u in new else None,
                      analysis={k: t for k, t in v.items() if k != 'records'}, conclusion=Z.conclude(ck, neg))
    return res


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
    S['stage_ok'] = (m['plan'] == c['plan'] and m['test_stage'] == b['stage'] and m['test_stage_manifest_sha256'] == sha(b['stage'] + '.manifest.json')
                     and [len(f), len(m['replaced']), len(m['added']), len(m['precheck'])] == c['stage_counts'] and all(x['ok'] for x in m['precheck'])
                     and chg == c.get('stage_changed', []) and w == {k: e[2] for k, e in f.items()} == P.walk(c['same_stage']) and all(e[1].startswith(('07_kernel/', '08_build/')) or k in m0 for k, e in f.items()))
    gp = os.path.dirname(c['fingerprints'][0]).replace('m6p', 'm3p') + '/gates/gates.json'
    g, g0 = json.load(open(gp)), json.load(open(b['gates']))
    S['gates_ok'] = g['plan'] == c['plan'] and set(g['gates']) == set(g0['gates']) | {c['new_gate']} and all(v['ok'] for v in g['gates'].values())
    runs, exps = lines_now(c, us)
    S['run'], names = A.integrity(rid, c['stage'])
    S['run_ok'] = all(S['run'].values())
    S['commands_ok'] = A.run_lines(rid) == runs and ['EXPECT ' + x for x in names] == exps
    br, be = base_lines(c)
    bn, nb = [l.split()[1] for l in be], len(br)
    rd, bd = R + rid + '/out/', R + b['run'] + '/out/'
    ren = lambda x: c['prefix'] + x[len(b['prefix']):]
    byte = [x for x in bn if rb(bd + x) == rb(rd + ren(x))]
    can = [x for x in bn if x not in byte and A.canon(rd + ren(x), rid) == A.canon(bd + x, b['run'])]
    dbg = [x for x in bn if x in c.get('debug_only', {}) and x not in byte and x not in can and debug_only(rid, ren(x), b['run'], x)]
    norm = lambda r, k: [x.replace((NDRV + R + r + '/').encode(), b'@R/') for x in VA.log(R + r + '/out/_log', k)]
    S['cohort'] = dict(objects=len(bn), same_bytes=len(byte), same_but_the_run_directory=can, differ=[x for x in bn if x not in byte and x not in can and x not in dbg], logs_differ=[k for k in range(nb) if norm(b['run'], k) != norm(rid, k)])
    if c.get('debug_only'):                                                  # plan 1071: each is also the object of its probe, judged against the original there
        S['cohort']['debug_records_only'] = collections.OrderedDict()
        for x in dbg:
            un = c['debug_only'][x]
            s, i, r = [(s, i, recs_[q['record']]) for q in c['probes'] for s in [T.load(q['spec'])] for i, u in enumerate(s['units']) if u['name'] == un and un in q['skip']][0]
            k = [i_ for i_, l in enumerate(runs) if l.endswith(' -o @R/stage/' + ren(x))][0] - 1
            y = same_as(rid, ren(x), k, T.rid(s), T.out(s, s['units'][i]), 2 * i)
            y['probe_status'], y['probe_run'] = r['status'][un], T.rid(s)
            y['ok'] = y['ok'] and r['run'] == T.rid(s) and r['units'][un]['object_sha256'] == y['object'][2] and r['status'][un].split(',')[0] in GRADE
            S['cohort']['debug_records_only'][x] = y
    S['cohort_ok'] = S['run_ok'] and dbg == sorted(c.get('debug_only', {}), key=bn.index) and all(y['ok'] for y in S['cohort'].get('debug_records_only', {}).values()) and len(byte) + len(can) + len(dbg) == len(bn) and not S['cohort']['differ'] and not S['cohort']['logs_differ'] and all(A.canon(rd + ren(x), rid)[1] > 0 for x in can)
    img, o, gs, recs, rows = T.context()
    man, S['units'], found = {k: e[2] for k, e in f.items()}, collections.OrderedDict(), []
    J = lambda x: json.loads(json.dumps({k: v for k, v in x.items() if k != 'object_sha256'}))
    for j, (s, u, n, l, on, rp) in enumerate(us):
        k, r = nb + 2 * j, recs_[rp]
        v = same_as(rid, on, k, T.rid(s), T.out(s, u), 2 * n)
        x, y = T.judge(img, o, gs, recs, rows, man, rid, u, on, k, l), T.judge(img, o, gs, recs, rows, man, T.rid(s), u, T.out(s, u), 2 * n, l)
        v['probe_ok'] = r['run'] == T.rid(s) and r['units'][u['name']]['object_sha256'] == v['object'][2] and r['status'][u['name']] == y['status']
        v['judgement_equal_probe'] = J(x) == J(y)
        v.update((t, x[t]) for t in ('row', 'module', 'status', 'first_status', 'rule_f', 'rule_j', 'rule_k', 'commons', 'zero_fill'))
        v['text'], v['bytes'], v['probe_run'], v['bss'], v['grade'] = x['placements']['__TEXT,__text'], x['sizes'].get('__TEXT,__text', 0), T.rid(s), None, None
        S['units'][u['name']] = v
        if x['zero_fill']:
            found.append((u['name'], rd + on, x))
    known = known_bss(c)
    for u, z in bss_judge(c, P.OrigImg('sparc'), found, known).items():
        S['units'][u]['bss'] = z
    for v in S['units'].values():
        a, i = GRADE.get(v['status'].split(',')[0], (None, None))
        v['grade'] = a if not v['zero_fill'] else i if v['zero_fill'] == ['__DATA,__bss'] and v['bss']['conclusion'] == 'reference-inferred' else None
        v['ok'] = v['ok'] and v['probe_ok'] and v['judgement_equal_probe'] and v['grade'] is not None
    S['units_ok'] = len(S['units']) == len(us) and all(v['ok'] for v in S['units'].values())
    t = sorted((int(v['text'], 16), int(v['text'], 16) + v['bytes'], u) for u, v in S['units'].items())
    S['text_overlap'] = [(p[2], q[2]) for p, q in zip(t, t[1:]) if p[1] > q[0]]
    S['text_ok'] = not S['text_overlap']
    old, new = [rd + x for x in names[:len(bn)]], [rd + x[4] for x in us]
    d1, u1, c1, _ = DA.cohort(old)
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
    S['bss_set_ok'] = [len(was), len(now)] == e['bss_objects'] and set(was) <= set(now) and {KSA.norm(n) for _, _, n in known} == set(was) and len(known) == len(was) and len(now) - len(was) == len(found)
    S['accepted'] = all(S[k] for k in S if k.endswith('_ok'))
    cnt = lambda q: dict(sorted(collections.Counter(v['grade'] for v in S['units'].values() if q(v)).items()))
    if S['accepted']:
        k = cnt(lambda v: v['module'])
        tot = collections.Counter(e['modules_before']) + collections.Counter(k)
        S['m6_objc_modules'] = dict(modules=73, added=k, now=dict(sorted(tot.items())), remaining=73 - sum(tot.values()))
        S['m6_other_files'] = dict(added=cnt(lambda v: not v['module']))
        S['m6_bytes_added'] = sum(v['bytes'] for v in S['units'].values())
        S['m4_ledger'] = dict(accepted=DA.LEDGER_M4[0], by_grade=DA.LEDGER_M4[1], changed=False)
    files = ([path, P.IMG['sparc'], T.TSV[0], T.ROWS[0], gp, b['gates'], b['record'][0], DA.FP_BASE] + list(c['fingerprints']) + [x + '.manifest.json' for x in (c['stage'], b['stage'], c['same_stage'])]
             + [y for q in c['probes'] for y in (q['spec'], q['record'])] + [R + 'tools/' + b['run'] + '.cmd', R + 'tools/' + rid + '.cmd', R + rid + '/run.cmd', R + rid + '/output.manifest'] + [p for p, _ in c['bss_known']])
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
