#!/usr/bin/env python3
"""m5_sparc_dfadopt.py -- plan 1047 (M5-SPARC-DATA-2, D385): the seven x86 data-only files of 07 that plan 1046 found 'supported' (tty_conf,
uipc_proto, in_proto, ufs_tables, param, counters, ioconf; 07 and the stage unchanged) added to the SPARC compile run.
Run m3p1047-cc = the m3p1044-cc lines (302 objects, output prefix V1044__ -> V1047__ only) + the -M and compile lines of the seven units of
m5p1046-sparc-d01 (output D1046d01__<unit>.o -> V1047__L2_<x86 number>__<unit>.o only), from m3p1044-stage.
Accepted only if: the run is whole (ended, inputs = the stage, tools, statuses, outputs, commands; NT.integrity); the stage manifest is the pinned
one; the RUN and EXPECT lists are exactly the derived ones in that order; the 302 objects and the stdout/stderr of their commands equal m3p1044-cc;
the seven objects and their logs equal plan 1046's; the seven are again 'supported' by m5_sparc_dfp.judge and supported in the pinned plan 1046
record; no external name is defined twice in the 309 objects; the names asked for and defined by no object go 217 -> 197 (COMMON counted as a
definition) and 370 -> 351 (not counted), losing exactly the pinned names and gaining none; the COMMON names in both cohorts have the same sizes;
the objects with a __bss are the 39 of m3p1044-cc.  SPARC only, compile only (no link, no boot): link-time resolution, layout and COMMON
placement are not verified.
  python3 10_tools/reconstruction/m5_sparc_dfadopt.py cmd | compare RECORD.json
"""
import sys, os, json, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
import l1_sparc as L
import m5_sparc_dfp as DF
import m5_sparc_probe as P
import m4_sparc_ntadopt as NT
import m4_sparc_faadopt as FA
import m5_sparc_vuadopt as VA

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = '08_build/runs/'
RUN, PREFIX = 'm3p1047-cc', 'V1047__'
BASE_RUN, BASE_PREFIX, BASE_N = 'm3p1044-cc', 'V1044__', (602, 302)
BASE_CMD = (R + 'tools/m3p1044-cc.cmd', '2b50f56f24b2598eceb716bf6bde86547ebfd7deda3d451de8f4183fd27f2451')
PROBE_CMD = (R + 'tools/m5p1046-sparc-d01.cmd', '58da6404925305b84e2ba6a1b598f3ad48776078d4434dc95f8ccf68a39d3076')
STAGE = R + 'tools/m3p1044-stage'
STAGE_SHA = 'ef294c1c149a0c2d9806afb05d3f18c156dc1be3d9a5675b7aac9ee3dcabde6d'
REC1046 = ('09_validation/reconstruction/m5-sparc-datafiles-1046-20261221.json', 'a27614ca352c624e7971e914ea19f922879b2bcfb16a62fae99a230f6cc16385')
REC1044 = ('09_validation/reconstruction/m4-sparc-bcon-adopt-20261221.json', 'b511212e6ba76d9c9b06f9e33ff6d82119a10ee4cd0f860afda171ad079f37e9')
FP = tuple('08_build/artifacts/m5p1047/full-tools-%s.txt' % x for x in ('pre', 'post'))
FP_BASE = '08_build/artifacts/m3p1018/tools-post.txt'
UNITS = collections.OrderedDict([('tty_conf', 387), ('uipc_proto', 388), ('in_proto', 390), ('ufs_tables', 391), ('param', 392), ('counters', 393), ('ioconf', 396)])
OUTNAME = {u: '%sL2_%03d__%s.o' % (PREFIX, n, u) for u, n in UNITS.items()}
GONE_ALL = ['_around', '_c_thread_handoff_hits', '_c_thread_handoff_misses', '_c_thread_invoke_csw', '_c_thread_invoke_hits', '_c_thread_invoke_misses',
            '_cfree', '_cfreecount', '_cfreelist', '_domains', '_fragtbl', '_inetdomain', '_inetsw', '_inside', '_linesw', '_max_proc', '_nclist',
            '_nldisp', '_pseudo_inits', '_unixdomain']        # asked for, no definition, COMMON counted as one: 217 -> 197
GONE_STRICT = sorted(set(GONE_ALL) - {'_cfree', '_domains'} | {'_ncsize'})     # COMMON not counted: 370 -> 351
COUNTS = dict(all=(217, 197), strict=(370, 351))
N_BSS = 39
LEDGER_M4 = (871, {'OBJECT_MATCH': 735, 'CODE_BSS_INFERRED': 136})


def sha(p):
    with open(os.path.join(ROOT, p), 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def rb(p):
    with open(os.path.join(ROOT, p), 'rb') as f:
        return f.read()


def lines_now():
    """the RUN and EXPECT lines of RUN, derived from the pinned base and probe command files."""
    assert sha(BASE_CMD[0]) == BASE_CMD[1] and sha(PROBE_CMD[0]) == PROBE_CMD[1]
    b = [l for l in rb(BASE_CMD[0]).decode('latin1').split('\n')]
    br, be = [l for l in b if l.startswith('RUN ')], [l for l in b if l.startswith('EXPECT ')]
    assert (len(br), len(be)) == BASE_N
    runs = []
    for l in br:                                       # the output name only: ' stage/V1044__' once in a compile line, never elsewhere
        c = l.count(BASE_PREFIX)
        assert c == l.count(' stage/' + BASE_PREFIX) and c <= 1 and PREFIX not in l, l[-120:]
        runs.append(l.replace(' stage/' + BASE_PREFIX, ' stage/' + PREFIX))
    assert sum(PREFIX in l for l in runs) == BASE_N[1] and [x.replace(PREFIX, BASE_PREFIX) for x in runs] == br
    exps = ['EXPECT ' + PREFIX + l.split()[1][len(BASE_PREFIX):] for l in be]
    assert all(l.split()[1].startswith(BASE_PREFIX) for l in be)
    p = [l for l in rb(PROBE_CMD[0]).decode('latin1').split('\n') if l.startswith('RUN ')]
    order = list(DF.FILES)
    for u in UNITS:
        i = order.index(u)
        dep, comp = p[2 * i], p[2 * i + 1]
        assert dep.split()[-2:] == ['-M', 'src/src/' + DF.FILES[u]] and comp.split()[-2:] == ['-o', 'stage/' + DF.out(u)]
        runs += [dep, comp.replace('stage/' + DF.out(u), 'stage/' + OUTNAME[u])]
        exps.append('EXPECT ' + OUTNAME[u])
    return runs, exps


def cmd_cmd():
    runs, exps = lines_now()
    FA.write_cmd(RUN, 'plan 1047 (D385): the m3p1044-cc lines (302 objects, prefix renamed) and the lines of the seven supported data files of '
                 'm5p1046-sparc-d01 (output renamed), from %s' % STAGE, runs, exps)


def cohort(paths):
    """defined (SECT/ABS), undefined and COMMON (name -> sizes) external names, and the names defined more than once."""
    d, u, c, n = set(), set(), collections.defaultdict(set), collections.Counter()
    for p in paths:
        for y in macho_obj.parse(rb(p))['symbols']:
            if y['stab'] or not y['ext']:
                continue
            if y['kind'] in ('SECT', 'ABS'):
                d.add(y['name']); n[y['name']] += 1
            elif y['kind'] == 'UNDF':
                u.add(y['name'])
            elif y['kind'] == 'COMMON':
                c[y['name']].add(y['value'])
            else:
                raise AssertionError((p, y['name'], y['kind']))
    return d, u, c, sorted(k for k, v in n.items() if v > 1)


def missing(d, u, c, common_counts):
    return u - d - (set(c) if common_counts else set())


def names_check(bpaths, spaths):
    bd, bu, bc, b2 = cohort(bpaths)
    ad, au, ac, a2 = cohort(bpaths + spaths)
    sd, su, sc, s2 = cohort(spaths)
    r = collections.OrderedDict()
    r['defined_twice'] = a2
    for k, cc in (('all', True), ('strict', False)):
        x, y = missing(bd, bu, bc, cc), missing(ad, au, ac, cc)
        r[k] = dict(before=len(x), after=len(y), gone=sorted(x - y), new=sorted(y - x))
    r['common_shared'] = sorted(set(bc) & set(sc))
    r['common_sizes_differ'] = sorted(n for n in r['common_shared'] if bc[n] != sc[n])
    r['common_added'] = sorted(set(sc) - set(bc) - bd)
    r['ok'] = (not a2 and not b2 and (r['all']['before'], r['all']['after']) == COUNTS['all'] and r['all']['gone'] == GONE_ALL and not r['all']['new']
               and (r['strict']['before'], r['strict']['after']) == COUNTS['strict'] and r['strict']['gone'] == GONE_STRICT and not r['strict']['new']
               and not r['common_sizes_differ'])
    return r


def cmd_compare(outp):
    assert outp.endswith('.json') and not os.path.exists(os.path.join(ROOT, outp)), outp
    os.chdir(ROOT)
    S = collections.OrderedDict()
    S['image_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    S['stage_ok'] = sha(STAGE + '.manifest.json') == STAGE_SHA and P.walk(STAGE) == {e[0]: e[2] for e in json.load(open(STAGE + '.manifest.json'))['files']}
    S['seven_in_07_ok'] = all(rb(STAGE + '/src/' + DF.FILES[u]) == rb('07_kernel/src/' + DF.FILES[u]) and not os.path.exists('07_kernel/v183.34/sparc/src/' + DF.FILES[u])
                              and not os.path.exists('07_kernel/v183.34/common/src/' + DF.FILES[u]) for u in UNITS)
    S['fingerprints_ok'] = rb(FP[0]) == rb(FP[1]) == rb(FP_BASE)
    r46, r44 = json.load(open(REC1046[0])), json.load(open(REC1044[0]))
    S['records_ok'] = (sha(REC1046[0]) == REC1046[1] and sha(REC1044[0]) == REC1044[1] and r46['plan'] == 1046 and r44['summary']['accepted'] is True
                       and all(r46['units'][u]['status'] == 'supported' for u in UNITS) and r46['summary']['supported'] == 7
                       and (r44['summary']['m4_ledger']['accepted'], r44['summary']['m4_ledger']['by_grade']) == LEDGER_M4)
    runs, exps = lines_now()
    S['run'], names = NT.integrity(RUN, STAGE)
    S['run_ok'] = all(S['run'].values())
    S['commands_ok'] = NT.runs_of(RUN) == runs and ['EXPECT ' + x for x in names] == exps
    bn = [l.split()[1] for l in rb(BASE_CMD[0]).decode('latin1').split('\n') if l.startswith('EXPECT ')]
    bd, rd, n = R + BASE_RUN, R + RUN, BASE_N[0]
    S['cohort'] = dict(objects=len(bn), keys=[x[len(PREFIX):] for x in names[:len(bn)]] == [x[len(BASE_PREFIX):] for x in bn] and names[len(bn):] == [OUTNAME[u] for u in UNITS],
                       differ=[x for x in bn if rb(bd + '/out/' + x) != rb(rd + '/out/' + PREFIX + x[len(BASE_PREFIX):])],
                       logs_differ=[k for k in range(n) if VA.log(bd + '/out/_log', k) != VA.log(rd + '/out/_log', k)])
    S['cohort_ok'] = S['run_ok'] and S['cohort']['objects'] == BASE_N[1] and S['cohort']['keys'] and not S['cohort']['differ'] and not S['cohort']['logs_differ']
    pd = R + DF.RUN + '/out/'
    img = L.Image(P.IMG['sparc'])
    o = macho_obj.parse(rb(P.IMG['sparc']))
    g = DF.orig_symbols(o)
    S['units'] = collections.OrderedDict()
    order = list(DF.FILES)
    for j, u in enumerate(UNITS):
        i = order.index(u)
        k = n + 2 * j
        logs_now = [VA.log(rd + '/out/_log', k), VA.log(rd + '/out/_log', k + 1)]
        v = DF.judge(img, o, g, rd + '/out/' + OUTNAME[u], u, all(x[0] == b'' for x in logs_now))      # statuses: NT.integrity
        v['object'] = [OUTNAME[u], sha(rd + '/out/' + OUTNAME[u])]
        v['file_equal_1046'] = rb(rd + '/out/' + OUTNAME[u]) == rb(pd + DF.out(u)) and sha(pd + DF.out(u)) == r46['units'][u]['object_sha256']
        v['logs_equal_1046'] = logs_now == [VA.log(pd + '_log', 2 * i), VA.log(pd + '_log', 2 * i + 1)]
        v['stderr_empty'] = all(x[0] == b'' for x in logs_now)
        v['ok'] = v['status'] == 'supported' and v['file_equal_1046'] and v['logs_equal_1046'] and v['stderr_empty']
        S['units'][u] = v
    S['units_ok'] = all(v['ok'] for v in S['units'].values())
    was, now = FA.bss_objects(bd, bn), FA.bss_objects(rd, names)
    S['bss_set'] = dict(before=len(was), now=len(now), new=sorted(set(now) - set(was)))
    S['bss_set_ok'] = len(was) == N_BSS and now == was
    S['names'] = names_check([rd + '/out/' + x for x in names[:len(bn)]], [rd + '/out/' + OUTNAME[u] for u in UNITS])
    S['names_ok'] = S['names']['ok']
    S['accepted'] = all(S[k] for k in S if k.endswith('_ok'))
    S['m4_ledger'] = dict(accepted=LEDGER_M4[0], by_grade=LEDGER_M4[1], changed=False)
    S['m5_data_files'] = dict(files=len(DF.FILES), OBJECT_MATCH=sorted(UNITS) if S['accepted'] else [],
                              remaining=sorted(set(DF.FILES) - set(UNITS)) if S['accepted'] else sorted(DF.FILES))
    files = [BASE_CMD[0], PROBE_CMD[0], STAGE + '.manifest.json', REC1046[0], REC1044[0], R + 'tools/' + RUN + '.cmd', rd + '/run.cmd', rd + '/output.manifest',
             R + DF.RUN + '/output.manifest', FP_BASE] + list(FP) + ['07_kernel/src/' + DF.FILES[u] for u in UNITS]
    here = os.path.dirname(os.path.abspath(__file__))
    rec = dict(plan=1047, decisions=['D384', 'D385'], run=RUN, stage=STAGE, inputs={x: sha(x) for x in files},
               tools={t: sha(os.path.join(here, t)) for t in ('m5_sparc_dfadopt.py', 'm5_sparc_dfp.py', 'm5_sparc_probe.py', 'm4_sparc_ntadopt.py', 'm4_sparc_faadopt.py',
                                                             'm5_sparc_vuadopt.py', 'l1_sparc.py', 'l1_compare.py', 'macho_obj.py', 'sparc_reloc.py')},
               limits='SPARC only, compile only (no link, no boot); the seven are the 07 x86 texts unchanged (nothing in 07 or the stage is changed); link-time name '
                      'resolution, layout, COMMON sizes, alignment and placement are not verified; the bytes after each object range in the original are not owned here',
               summary=S)
    with open(outp, 'x') as f:
        f.write(json.dumps(rec, indent=1) + '\n')
    print(json.dumps({k: S[k] for k in S if k.endswith('_ok') or k in ('accepted', 'bss_set', 'm5_data_files')}, indent=1))
    print(json.dumps({k: {x: S['names'][k][x] for x in ('before', 'after')} for k in ('all', 'strict')}))
    for u, v in S['units'].items():
        print(u, v['status'], v['file_equal_1046'], v['logs_equal_1046'], v['ok'])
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
