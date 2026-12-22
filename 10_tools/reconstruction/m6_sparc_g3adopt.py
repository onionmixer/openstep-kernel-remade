#!/usr/bin/env python3
"""m6_sparc_g3adopt.py -- plan 1057 (SPARC-M6-7, D395): IOTokenRing.m and SCSIDiskThread.m (plan 1056 probe) in the SPARC build at -O3.
Run m3p1057-cc = the m3p1055-cc lines (prefix V1055__ -> V1057__) + the first four lines of m6p1056-sparc-p01 (output renamed; the SCSIDiskThread
lines search public_sdk, the SDK text of kernserv/queue.h, first), from m3p1057-stage.  07 is unchanged.  compare accepts only if every *_ok entry
below holds (plan 1057.2); the two units are judged again in this run and are L1_RESOLVED_MATCH, counted apart from OBJECT_MATCH (D189).
SPARC only, compile only (no link, no boot).
  python3 10_tools/reconstruction/m6_sparc_g3adopt.py cmd | compare RECORD.json
"""
import sys, os, json, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
import l1_sparc as L
import m5_sparc_dfp as DF
import m5_sparc_dfadopt as DA
import m5_sparc_probe as P
import m4_sparc_faadopt as FA
import m5_sparc_vuadopt as VA
import m6_sparc_lkadopt as A
import m6_sparc_g2adopt as B
import m6_sparc_g3p as G

ROOT, R, NDRV, sha, rb = A.ROOT, A.R, A.NDRV, A.sha, A.rb
RUN, PREFIX, BASE_RUN, BASE_PREFIX = 'm3p1057-cc', 'V1057__', 'm3p1055-cc', 'V1055__'
BASE_CMD = ('08_build/runs/tools/m3p1055-cc.cmd', '9b687f114646448dbba0ab753f519c5f4f8f6b2e5942e2e5cfaef81b3d30b4a0')
G3_CMD = ('08_build/runs/tools/m6p1056-sparc-p01.cmd', '86a3b2af9f159dffcc51c948d7ff5303bc9ba30ecbd44f110a153dc3ec2608d6')
G3_RID = 'm6p1056-sparc-p01'
STAGE, STAGE_BASE, STAGE_G3 = R + 'tools/m3p1057-stage', R + 'tools/m3p1055-stage', R + 'tools/m6p1056-p01-stage'
STAGE_N = (984, 76, 102, 64)
GATES, GATES1055 = '08_build/artifacts/m3p1057/gates/gates.json', '08_build/artifacts/m3p1055/gates/gates.json'
RECS = {1055: ('09_validation/reconstruction/m6-sparc-g2-adopt-1055-20261222.json', 'aa74a7b9e5fbc7375aa9cc22c8ecc504e3e1ee2e4030aae839affd6d88fc7d1f'),
        1056: ('09_validation/reconstruction/m6-sparc-g3-1056-20261222.json', 'dc6f7224c8a1c210bea4951be78a37d0472f28d044645904c1173619a5f05819')}
FP = tuple('08_build/artifacts/m6p1057/full-tools-%s.txt' % x for x in ('pre', 'post'))
NEW = collections.OrderedDict([('IOTokenRing', (224, '', 1)), ('SCSIDiskThread', (240, 'pub', 9))])       # unit -> (L2 number, line of plan 1056, open HI22)
OUTNAME = {u: '%sL2_%03d__%s.o' % (PREFIX, n, u) for u, (n, _, _) in NEW.items()}
NB, NE, NO = 640, 321, 313                                    # base lines, base objects, objects without a run directory in their names
WANT = ['.objc_class_name_SCSIDisk', '_IOSCSIOpcodeStrings', '_IOSCSISenseStrings', '_IOScStatusStrings', '_volCheckEjecting', '_volCheckRequest']
DEFINED = ['.objc_category_name_IOTokenRing_PrivateMethods', '.objc_category_name_SCSIDisk_Thread', '.objc_class_name_DriverCmdtr', '.objc_class_name_IOTokenRing', '_sdIoThread']
COUNTS = dict(all=(215, 221), strict=(370, 376))


def lines_now():
    br, be = B.split(*BASE_CMD)
    assert (len(br), len(be)) == (NB, NE) and all(l.count(BASE_PREFIX) == l.count('stage/' + BASE_PREFIX) <= 1 and PREFIX not in l for l in br)
    runs = [l.replace('stage/' + BASE_PREFIX, 'stage/' + PREFIX) for l in br]
    exps = ['EXPECT ' + PREFIX + l.split()[1][len(BASE_PREFIX):] for l in be]
    gr, ge = B.split(*G3_CMD)
    assert (len(gr), len(ge)) == (6, 3)
    for j, (u, (_, v, _)) in enumerate(NEW.items()):
        o = G.out('01', u, v)
        assert ge[j] == 'EXPECT ' + o and gr[2 * j].endswith(' -M Kernel/%s.m' % u) and gr[2 * j + 1].endswith(' -o @R/stage/' + o)
        assert all(' -O3 ' in x and (' -I@R/src/public_sdk ' in x) == (v == 'pub') for x in gr[2 * j:2 * j + 2]), u
        runs += [gr[2 * j], gr[2 * j + 1].replace('@R/stage/' + o, '@R/stage/' + OUTNAME[u])]
        exps.append('EXPECT ' + OUTNAME[u])
    assert (len(runs), len(exps), len(set(exps))) == (644, 323, 323)
    assert [i for i, x in enumerate(runs) if 'public_sdk' in x] == [642, 643]
    return runs, exps


def cmd_cmd():
    import kr_run
    os.chdir(ROOT)
    runs, exps = lines_now()
    FA.write_cmd(RUN, 'plan 1057 (D395): the m3p1055-cc lines (prefix renamed) and the units IOTokenRing and SCSIDiskThread (public kernserv/queue.h) of %s, from %s' % (G3_RID, STAGE), runs, exps)
    r, e = kr_run.parse_cmdfile(R + 'tools/' + RUN + '.cmd')
    assert (len(r), len(e)) == (644, 323)


def same_as(new, k, old, old_rid, pk):
    """object new of RUN (its lines k, k+1) against the object old of old_rid (lines pk, pk+1): canon, the logs with the run directory renamed."""
    p, q, v = R + RUN + '/out/' + new, R + old_rid + '/out/' + old, collections.OrderedDict()
    a, na = A.canon(p, RUN)
    b, nb = A.canon(q, old_rid)
    x, y = [VA.log(R + RUN + '/out/_log', i) for i in (k, k + 1)], [VA.log(R + old_rid + '/out/_log', i) for i in (pk, pk + 1)]
    v['object'] = [new, sha(p), sha(q)]
    v['equal'] = a == b and na == nb
    v['run_dir_names'] = na
    v['stderr_empty'] = x[0][0] == x[1][0] == b''
    v['logs_equal'] = x[0][1].replace((NDRV + R + RUN + '/').encode(), (NDRV + R + old_rid + '/').encode()) == y[0][1] and x[1][1] == y[1][1] == b''
    v['ok'] = v['equal'] and v['stderr_empty'] and v['logs_equal']
    return v


def judge_again(img, o, g, man, recs, rows, u, n):
    """the plan 1056 judgement (m6_sparc_g2p.judge, then rule F) of the object of this run; n: half its first line number."""
    J = G.judge_module('01', NEW[u][1])
    J.rid, J.out = (lambda nn: RUN), (lambda nn, u_: OUTNAME[u_])
    x = J.judge(img, o, g, man, '01', n, u, recs, rows)
    x['queue_h'] = [d for d in x['deps'] if d.endswith('/queue.h')]
    G.resolve(img, x, R + RUN + '/out/' + OUTNAME[u])
    return x


def cmd_compare(outp):
    import stage_sparc as SS
    import objc_sparc_place as Q
    os.chdir(ROOT)
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    S = collections.OrderedDict()
    rec = {k: json.load(open(p)) for k, (p, _) in RECS.items()}
    S['image_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc'] and sha(G.ROWS[0]) == G.ROWS[1]
    S['records_ok'] = (all(sha(p) == h for p, h in RECS.values()) and rec[1055]['summary']['accepted'] is True and all(rec[1056]['integrity'].values())
                       and rec[1056]['level'] == '-O3' and [rec[1056]['status'][k].split(',')[0] for k in ('IOTokenRing', 'SCSIDiskThread_pub')] == ['L1_RESOLVED_MATCH'] * 2)
    S['texts_ok'] = sorted(SS.ADD_1057) == sorted(SS.PS1057) == sorted(G.ADDED) and all(v == (G.ADDED[k], 1057) for k, v in SS.ADD_1057.items()) and all(sha(SS.ADD_1057[k][0]) == h for k, h in SS.PS1057.items())
    S['fingerprints_ok'] = rb(FP[0]) == rb(FP[1]) == rb(DA.FP_BASE)
    m, b = json.load(open(STAGE + '.manifest.json')), {e[0]: e for e in json.load(open(STAGE_BASE + '.manifest.json'))['files']}
    f = {e[0]: e for e in m['files']}
    S['stage'] = dict(files=len(f), replaced=len(m['replaced']), added=len(m['added']), precheck=len(m['precheck']), manifest_sha256=sha(STAGE + '.manifest.json'))
    S['stage_ok'] = (m['plan'] == 1057 and m['test_stage'] == STAGE_BASE and m['test_stage_manifest_sha256'] == SS.STAGE_1055_SHA == sha(STAGE_BASE + '.manifest.json')
                     and (len(f), len(m['replaced']), len(m['added']), len(m['precheck'])) == STAGE_N and all(x['ok'] for x in m['precheck'])
                     and set(f) == set(b) | set(SS.ADD_1057) and all(f[k] == b[k] for k in b) and P.walk(STAGE) == {k: e[2] for k, e in f.items()} == P.walk(STAGE_G3))
    g, g0 = json.load(open(GATES)), json.load(open(GATES1055))
    S['gates_ok'] = g['plan'] == 1057 and set(g['gates']) == set(g0['gates']) | {'sparc1055'} and len(g['gates']) == 102 and all(v['ok'] for v in g['gates'].values())
    runs, exps = lines_now()
    S['run'], names = A.integrity(RUN, STAGE)
    S['run_ok'] = all(S['run'].values())
    S['commands_ok'] = A.run_lines(RUN) == runs and ['EXPECT ' + x for x in names] == exps
    bd, rd = R + BASE_RUN + '/out/', R + RUN + '/out/'
    bn = [l.split()[1] for l in B.split(*BASE_CMD)[1]]
    S['cohort'] = dict(objects=NO, differ=[x for x in bn[:NO] if rb(bd + x) != rb(rd + PREFIX + x[len(BASE_PREFIX):])],
                       logs_differ=[k for k in range(624) if VA.log(bd + '_log', k) != VA.log(rd + '_log', k)])
    S['eight'] = collections.OrderedDict((x[len(BASE_PREFIX):], same_as(PREFIX + x[len(BASE_PREFIX):], 624 + 2 * j, x, BASE_RUN, 624 + 2 * j)) for j, x in enumerate(bn[NO:]))
    S['cohort_ok'] = S['run_ok'] and not S['cohort']['differ'] and not S['cohort']['logs_differ'] and len(S['eight']) == 8 and all(v['ok'] for v in S['eight'].values())
    img = L.Image(P.IMG['sparc'])
    o = macho_obj.parse(rb(P.IMG['sparc']))
    recs, syms, man = Q.image_records(img), DF.orig_symbols(o), {k: e[2] for k, e in f.items()}
    rows = {w[0]: (int(w[5], 16), int(w[8], 16)) for w in (l.split('\t') for l in open(G.ROWS[0]).read().split('\n')) if w[0] in [x[0] for x in G.UNITS.values()]}
    S['units'] = collections.OrderedDict()
    for j, (u, (_, w, n)) in enumerate(NEW.items()):
        r = rec[1056]['units'][u + ('_' + w if w else '')]
        v = same_as(OUTNAME[u], NB + 2 * j, G.out('01', u, w), G3_RID, 2 * j)
        x = judge_again(img, o, syms, man, recs, rows, u, NB // 2 + j)
        v['probe_sha_ok'] = v['object'][2] == r['object_sha256']
        v['judgement_equal_probe'] = {k: x[k] for k in x if k != 'object_sha256'} == {k: r[k] for k in r if k != 'object_sha256'}
        v.update((k, x[k]) for k in ('row', 'module', 'status', 'first_status', 'first_reasons', 'rule_f', 'queue_h', 'commons'))
        v['ok'] = (v['ok'] and v['probe_sha_ok'] and v['judgement_equal_probe'] and x['status'].split(',')[0] == 'L1_RESOLVED_MATCH' and len(x['rule_f']) == n and all(t['ok'] for t in x['rule_f'])
                   and (G.QUEUE in x['queue_h']) == (w == 'pub') and x['module'] == 'Kernel/%s.m' % u)
        S['units'][u] = v
    S['units_ok'] = all(v['ok'] for v in S['units'].values())
    old, two = [rd + x for x in names[:NE]], [rd + OUTNAME[u] for u in NEW]
    bd_, bu, bc, b2 = DA.cohort(old)
    ad, au, ac, a2 = DA.cohort(old + two)
    sd, su, sc, s2 = DA.cohort(two)
    n_ = S['names'] = collections.OrderedDict(defined_twice=a2, overlap=sorted(sd & bd_), defined=sorted(sd), common_sizes_differ=sorted(n for n in sc if len(ac[n]) != 1), common_added=sorted(set(sc) - set(bc) - bd_))
    for k, cc in (('all', True), ('strict', False)):
        x, y = DA.missing(bd_, bu, bc, cc), DA.missing(ad, au, ac, cc)
        n_[k] = dict(before=len(x), after=len(y), gone=sorted(x - y), new=sorted(y - x))
    S['names_ok'] = (not a2 and not n_['overlap'] and n_['defined'] == DEFINED and not n_['common_sizes_differ'] and not n_['common_added']
                     and all((n_[k]['before'], n_[k]['after'], n_[k]['gone'], n_[k]['new']) == COUNTS[k] + ([], WANT) for k in COUNTS))
    was, now = FA.bss_objects(R + BASE_RUN, bn), FA.bss_objects(R + RUN, names)
    S['bss_set'] = dict(before=len(was), now=len(now), new=sorted(set(now) - set(was)))
    S['bss_set_ok'] = len(was) == len(now) == 40 and set(was) == set(now)
    S['accepted'] = all(S[k] for k in S if k.endswith('_ok'))
    t = rec[1055]['summary']['m6_objc_modules']
    S['m6_objc_modules'] = dict(modules=73, OBJECT_MATCH=t['OBJECT_MATCH'], CODE_BSS_INFERRED=t['CODE_BSS_INFERRED'], L1_RESOLVED_MATCH=['Kernel/%s.m' % u for u in NEW],
                                remaining=t['remaining'] - len(NEW)) if S['accepted'] else None
    S['m4_ledger'] = dict(accepted=DA.LEDGER_M4[0], by_grade=DA.LEDGER_M4[1], changed=False)
    files = ([P.IMG['sparc'], G.ROWS[0], BASE_CMD[0], G3_CMD[0], STAGE + '.manifest.json', STAGE_BASE + '.manifest.json', STAGE_G3 + '.manifest.json', GATES, GATES1055] + [p for p, _ in RECS.values()]
             + [R + 'tools/' + RUN + '.cmd', R + RUN + '/run.cmd', R + RUN + '/output.manifest', DA.FP_BASE] + list(FP) + [v[0] for v in SS.ADD_1057.values()])
    here = os.path.dirname(os.path.abspath(__file__))
    out = dict(plan=1057, decisions=['D189', 'D394', 'D395'], run=RUN, stage=STAGE, inputs={x: sha(x) for x in files},
               tools={t: sha(os.path.join(here, t)) for t in ('m6_sparc_g3adopt.py', 'm6_sparc_g3p.py', 'm6_sparc_g2p.py', 'm6_sparc_g2adopt.py', 'm6_sparc_lkadopt.py', 'm6_sparc_lkp.py', 'm5_sparc_l1resolve.py',
                                                             'objc_sparc_place.py', 'objc_meta_sparc.py', 'stage_sparc.py', 'm5_sparc_dfadopt.py', 'm5_sparc_dfp.py', 'm5_sparc_probe.py', 'm4_sparc_faadopt.py',
                                                             'm5_sparc_vuadopt.py', 'l1_sparc.py', 'l1_compare.py', 'macho_obj.py', 'sparc_reloc.py', 'kr_run.py')},
               limits='SPARC only, compile only (no link, no boot); the two units are L1_RESOLVED_MATCH (rule F, which does not tell two addresses with equal contents apart), counted apart from OBJECT_MATCH (D189); '
                      'COMMON allocation, link-time name resolution, __OBJC section order, selector and string pooling are not verified',
               summary=S)
    with open(outp, 'x') as f_:
        f_.write(json.dumps(out, indent=1) + '\n')
    print({k: S[k] for k in S if k.endswith('_ok') or k == 'accepted'})
    print(S['stage'], S['bss_set'], S['m6_objc_modules'])
    for u, v in S['units'].items():
        print('%-20s %-18s %s' % (u, v['status'], v['ok']))
    return S['accepted']


def main():
    a = sys.argv[1:]
    if a == ['cmd']:
        cmd_cmd()
    elif len(a) == 2 and a[0] == 'compare':
        sys.exit(0 if cmd_compare(a[1]) else 1)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
