#!/usr/bin/env python3
"""m6_sparc_lkadopt.py -- plan 1052 (SPARC-M6-2, D390): the libDriver lock classes Kernel/NXSpinLock.m, Kernel/NXConditionLock.m and
Kernel/NXLock.m (07 main-tree files, unchanged; plan 1051 found them OBJECT_MATCH at -O2 and -O3, the level is not decided by the bytes;
D390 takes -O2) put into the SPARC build: staged by stage_sparc.py --plan 1052 (MAIN_07; m3p1052-stage) and added to the SPARC compile run.
Run m3p1052-cc = the m3p1049-cc RUN lines (313 objects, output prefix V1049__ -> V1052__ only) + the -O2 RUNIN lines of m6p1051-sparc-p01
(output P1051p01__<unit>_O2.o -> V1052__L2_<x86 number>__<unit>.o only), from m3p1052-stage.
Accepted only if (plan 1052.2): the three 07 texts, the plan 1051 record, both donor command files and the SPARC original are pinned; the tool
fingerprints before and after the run equal plan 1018's; the stage manifest is that of plan 1052 (958 files, replaced 76, added 76, precheck 12
all true, test stage m3p1049-stage pinned) and its content equals the plan 1051 probe stage; the gates are those of plan 1049 plus sparc1049
(100), all true; the run is whole (RUNIN counted; 630 commands with their status rows in order, 316 EXPECT) and its command and EXPECT lists are
exactly the derived ones; the 313 objects and their logs equal m3p1049-cc; the three objects equal the plan 1051 -O2 objects in header,
sections (bytes, relocations) and every symbol field, with the run directory in debug-symbol names (absolute -I@R header paths) the only
difference (canon), their stderr is empty, their -M output equals plan 1051's once the run directory is renamed, and its headers are in the stage; they are again OBJECT_MATCH by
objc_sparc_place.compare with the original module names; no external name is defined twice in the 316 objects; the names asked for and defined
by no object go 202 -> 206 (COMMON counted) and 357 -> 361 (not counted), gaining exactly the four pinned ObjC runtime names; the three have
no COMMON or __bss; the objects with a __bss are the 39 of m3p1049-cc by name; the 07 documents are those of the plan 1049 record.
SPARC only, compile only (no link, no boot).
  python3 10_tools/reconstruction/m6_sparc_lkadopt.py cmd | compare RECORD.json
"""
import sys, os, json, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
import l1_sparc as L
import m5_sparc_dfp as DF
import m5_sparc_dfadopt as DA
import m5_sparc_probe as P
import m4_sparc_faadopt as FA
import m5_sparc_vuadopt as VA
import m6_sparc_lkp as K

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = '08_build/runs/'
RUN, PREFIX = 'm3p1052-cc', 'V1052__'
BASE_RUN, BASE_PREFIX, BASE_N = 'm3p1049-cc', 'V1049__', (624, 313)
BASE_CMD = (R + 'tools/m3p1049-cc.cmd', '76040b7579ee3d18f7ae4f735656b402dcf7907dfa51ab2a5db45ceb37b18aca')
NN = '01'
PROBE_CMD = (R + 'tools/m6p1051-sparc-p01.cmd', '09eea5ec90ee8e00079a1943b90568486388dc829fc4c15e64c327d00ec4ff1f')
PROBE_STAGE = (R + 'tools/m6p1051-p01-stage', '4f46e46031e6765d725fef4d67891845189f51f90b414daaa4964b002e4a01a3')
STAGE = R + 'tools/m3p1052-stage'
STAGE_1049 = (R + 'tools/m3p1049-stage', '376445e3908850561a5d35fce3f5bcfa2fc03a7d838e84bf891fe991f60b33f4')
STAGE_N = (958, 76, 76, 12)                         # files, replaced, added (both against the x86 base), precheck
GATES, GATES1049 = '08_build/artifacts/m3p1052/gates/gates.json', '08_build/artifacts/m3p1049/gates/gates.json'
REC1051 = ('09_validation/reconstruction/m6-sparc-locks-1051-20261221.json', '95600a84eab5292edf58646af9c7f3ff659dcf7dd4792d0502870948d24b8fb1')
REC1049 = ('09_validation/reconstruction/m5-sparc-datafiles-forms-adopt-20261221.json', '80159a00a8efb5a519081e7123f77579b9291d8e85930dd63c323b9ab6ba6aa8')
REC1050 = ('09_validation/reconstruction/sparc-m6-survey-1050-20261221.json', 'fb138664b72875fb9cbc3f5fbc96c7f65ef65bb9a6fa6bb67da57c92e57ea9b6')
FP = tuple('08_build/artifacts/m6p1052/full-tools-%s.txt' % x for x in ('pre', 'post'))
FP_BASE = DA.FP_BASE
LV = 'O2'                                            # D390
UNITS = collections.OrderedDict([('NXSpinLock', 212), ('NXConditionLock', 213), ('NXLock', 214)])     # the order of m6p1051-sparc-p01
OUTNAME = {u: '%sL2_%03d__%s.o' % (PREFIX, n, u) for u, n in UNITS.items()}
NEW = ['.objc_class_name_Object', '.objc_class_name_Protocol', '_objc_msgSend', '_objc_msgSendSuper']
COUNTS = dict(all=(202, 206), strict=(357, 361))
N_BSS = 39
DOCS = ['07_kernel/PROVENANCE.tsv', '07_kernel/MODIFICATIONS.md', '07_kernel/v183.34/README.md', '06_reconstruction/evidence/sparc-datafiles.md']
LEDGER_M4 = DA.LEDGER_M4
NDRV = '/ndrv/openstep-kernel-remade/'


def sha(p):
    with open(os.path.join(ROOT, p), 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def rb(p):
    with open(os.path.join(ROOT, p), 'rb') as f:
        return f.read()


def lines_now():
    """the command and EXPECT lines of RUN, derived from the pinned base and probe command files."""
    assert sha(BASE_CMD[0]) == BASE_CMD[1] and sha(PROBE_CMD[0]) == PROBE_CMD[1]
    b = rb(BASE_CMD[0]).decode('latin1').split('\n')
    br, be = [l for l in b if l.startswith('RUN ')], [l for l in b if l.startswith('EXPECT ')]
    assert (len(br), len(be)) == BASE_N and not any(l.startswith('RUNIN ') for l in b)
    runs = []
    for l in br:                                       # the output name only: ' stage/V1049__' once in a compile line, never elsewhere
        c = l.count(BASE_PREFIX)
        assert c == l.count(' stage/' + BASE_PREFIX) and c <= 1 and PREFIX not in l, l[-120:]
        runs.append(l.replace(' stage/' + BASE_PREFIX, ' stage/' + PREFIX))
    assert sum(PREFIX in l for l in runs) == BASE_N[1] and [x.replace(PREFIX, BASE_PREFIX) for x in runs] == br
    assert all(l.split()[1].startswith(BASE_PREFIX) for l in be)
    exps = ['EXPECT ' + PREFIX + l.split()[1][len(BASE_PREFIX):] for l in be]
    p = rb(PROBE_CMD[0]).decode('latin1').split('\n')
    pr, pe = [l for l in p if l.startswith('RUNIN ')], [l for l in p if l.startswith('EXPECT ')]
    assert not any(l.startswith('RUN ') for l in p) and (len(pr), len(pe)) == (12, 6) and list(K.UNITS) == list(UNITS)
    for j, u in enumerate(UNITS):
        dep, comp = pr[4 * j + 2 * K.OPTS.index(LV)], pr[4 * j + 2 * K.OPTS.index(LV) + 1]
        o = '@R/stage/' + K.out(NN, u, LV)
        assert (' -%s ' % LV) in dep and (' -%s ' % LV) in comp and dep.split()[-2:] == ['-M', 'Kernel/%s.m' % u] and comp.split()[-2:] == ['-o', o] and comp.count(K.out(NN, u, LV)) == 1
        runs += [dep, comp.replace(o, '@R/stage/' + OUTNAME[u])]
        exps.append('EXPECT ' + OUTNAME[u])
    return runs, exps


def cmd_cmd():
    import kr_run
    os.chdir(ROOT)
    runs, exps = lines_now()
    FA.write_cmd(RUN, 'plan 1052 (D390): the m3p1049-cc lines (313 objects, prefix renamed) and the -O2 RUNIN lines of the three lock classes of '
                 'm6p1051-sparc-p01 (output renamed), from %s' % STAGE, runs, exps)
    r, e = kr_run.parse_cmdfile(R + 'tools/' + RUN + '.cmd')
    assert (len(r), len(e)) == (len(runs), len(exps)) == (630, 316), (len(r), len(e))


def run_lines(rid):
    return [l for l in open(R + rid + '/run.cmd').read().split('\n') if l.startswith('RUN ') or l.startswith('RUNIN ')]


def integrity(rid, stage):
    """m6_sparc_lkp.integrity for any run: RUN and RUNIN lines counted, the status rows in order."""
    import m4_sparc_ksadopt as KSA
    d = R + rid + '/'
    exp = open(d + 'input.expected').read()
    ent = {l.split(' ')[2]: l.split(' ')[0] for l in exp.split('\n') if l}
    names = [l.split()[1] for l in open(d + 'run.cmd').read().split('\n') if l.startswith('EXPECT ')]
    st = [l.split() for l in open(d + 'out/_log/status').read().splitlines()]
    n = len(run_lines(rid))
    c = collections.OrderedDict()
    c['ended'] = not os.path.exists(d + 'FAILED') and open(d + 'DONE').read().split() == [rid, str(n)]
    c['inputs'] = open(d + 'input.actual').read() == exp == open(d + 'input.actual2').read()
    c['inputs_are_stage'] = {k[4:]: h for k, h in ent.items() if k.startswith('src/')} == P.walk(stage)
    c['tools'] = open(d + 'tools.actual').read() == open(d + 'tools.expected').read() == open(KSA.TOOLS_REF).read()
    c['status'] = [x[0] for x in st] == ['%02d' % i for i in range(n)] and all(x[1:] == ['0'] for x in st)
    c['outputs'] = VA.output_manifest_ok(R + rid, names)
    c['commands'] = [l for l in open(R + 'tools/' + rid + '.cmd').read().split('\n') if l.startswith('RUN ') or l.startswith('RUNIN ')] == run_lines(rid)
    return c, names


def canon(path, rid):
    """the object without the run directory: header, sections (no file offsets) and symbols, the prefix of rid in names replaced."""
    b = rb(path)
    o = macho_obj.parse(b)
    pre = NDRV + R + rid + '/'
    head = {k: o[k] for k in o if k not in ('sections', 'symbols')}
    secs = [dict({k: s[k] for k in s if k not in ('offset', 'reloff')}, data=b[s['offset']:s['offset'] + s['size']].hex() if (s['flags'] & 0xff) != 1 else None) for s in o['sections']]
    syms = [dict(y, name=y['name'].replace(pre, '<RUN>/')) for y in o['symbols']]
    return dict(head=head, sections=secs, symbols=syms), sum(pre in y['name'] for y in o['symbols'])


def judge(img, g, recs, man, path, u):
    import objc_sparc_place as Q
    ob = macho_obj.parse(rb(path))
    r = Q.compare(img, path, recs)
    v = collections.OrderedDict()
    v['verdict'] = r['object_verdict']
    v['reasons'] = r['object_reasons']
    v['module'] = r['objc']['module']
    v['functions'] = [(f['names'][0], f['verdict']) for f in r['functions']]
    v['placements'] = {k: ('%#010x' % x if x is not None else None) for k, x in r['placements'].items()}
    und = sorted(y['name'] for y in ob['symbols'] if not y['stab'] and y['ext'] and y['kind'] == 'UNDF')
    ab = [(y['name'], y['value']) for y in ob['symbols'] if not y['stab'] and y['ext'] and y['kind'] == 'ABS']
    v['abs_ok'] = ab == [('.objc_class_name_' + u, 0)] and [(z['kind'], z['value']) for z in g.get(ab[0][0], [])] == [('ABS', 0)]
    v['names_ok'] = all(len(g.get(n, [])) == 1 for n in und) and not [y for y in ob['symbols'] if not y['stab'] and y['ext'] and y['kind'] in ('SECT', 'COMMON')]
    v['no_bss'] = not any(s['sectname'] == '__bss' and s['size'] for s in ob['sections'])
    v['ok'] = v['verdict'] == 'OBJECT_MATCH' and v['module'] == K.MODULE[u] and v['abs_ok'] and v['names_ok'] and v['no_bss']
    return v


def names_check(bpaths, spaths):
    bd, bu, bc, b2 = DA.cohort(bpaths)
    ad, au, ac, a2 = DA.cohort(bpaths + spaths)
    sd, su, sc, s2 = DA.cohort(spaths)
    r = collections.OrderedDict()
    r['defined_twice'] = a2
    r['three_define'] = sorted(sd)
    r['three_overlap'] = sorted(sd & bd)
    r['three_common'] = sorted(sc)
    for k, cc in (('all', True), ('strict', False)):
        x, y = DA.missing(bd, bu, bc, cc), DA.missing(ad, au, ac, cc)
        r[k] = dict(before=len(x), after=len(y), gone=sorted(x - y), new=sorted(y - x))
    r['ok'] = (not a2 and not b2 and not r['three_overlap'] and r['three_define'] == sorted('.objc_class_name_' + u for u in UNITS) and not sc
               and all((r[k]['before'], r[k]['after']) == COUNTS[k] and r[k]['gone'] == [] and r[k]['new'] == NEW for k in COUNTS))
    return r


def cmd_compare(outp):
    import stage_sparc as SS
    import objc_sparc_place as Q
    os.chdir(ROOT)
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    S = collections.OrderedDict()
    S['image_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    S['texts_ok'] = (K.texts_ok() and sorted(SS.MAIN_07) == sorted(K.REL.values()) and set(SS.MAIN_07.values()) == {1052}
                     and all(SS.PS1052[K.REL[u]] == K.SHA07[u] == sha(K.FROM07[u]) for u in UNITS)
                     and not any(os.path.exists(os.path.join(o, K.REL[u])) for o in SS.OVL for u in UNITS))
    r51, r49, r50 = json.load(open(REC1051[0])), json.load(open(REC1049[0])), json.load(open(REC1050[0]))
    S['records_ok'] = (sha(REC1051[0]) == REC1051[1] and sha(REC1049[0]) == REC1049[1] and sha(REC1050[0]) == REC1050[1]
                       and r51['plan'] == 1051 and r51['iteration'] == K.it(NN) and all(all(x.values()) for x in r51['summary']['supported'].values())
                       and r49['summary']['accepted'] is True and len(r50['modules']) == 73)
    S['fingerprints_ok'] = rb(FP[0]) == rb(FP[1]) == rb(FP_BASE)
    m, b = json.load(open(STAGE + '.manifest.json')), {e[0]: e for e in json.load(open(STAGE_1049[0] + '.manifest.json'))['files']}
    f = {e[0]: e for e in m['files']}
    S['stage'] = dict(files=len(f), replaced=len(m['replaced']), added=len(m['added']), precheck=len(m['precheck']), manifest_sha256=sha(STAGE + '.manifest.json'))
    S['stage_ok'] = (m['plan'] == 1052 and m['test_stage'] == STAGE_1049[0] and m['test_stage_manifest_sha256'] == STAGE_1049[1] == sha(STAGE_1049[0] + '.manifest.json')
                     and (len(f), len(m['replaced']), len(m['added']), len(m['precheck'])) == STAGE_N and all(x['ok'] for x in m['precheck'])
                     and set(f) == set(b) | set(K.REL.values()) and all(f[k] == b[k] for k in b)
                     and all(f[K.REL[u]] == [K.REL[u], K.FROM07[u], K.SHA07[u]] for u in UNITS)
                     and sha(PROBE_STAGE[0] + '.manifest.json') == PROBE_STAGE[1] and P.walk(STAGE) == {k: e[2] for k, e in f.items()} == P.walk(PROBE_STAGE[0]))
    g, g0 = json.load(open(GATES)), json.load(open(GATES1049))
    S['gates_ok'] = g['plan'] == 1052 and g0['plan'] == 1049 and set(g['gates']) == set(g0['gates']) | {'sparc1049'} and len(g['gates']) == 100 and all(v['ok'] for v in g['gates'].values())
    runs, exps = lines_now()
    S['run'], names = integrity(RUN, STAGE)
    S['run_ok'] = all(S['run'].values())
    S['commands_ok'] = run_lines(RUN) == runs and ['EXPECT ' + x for x in names] == exps
    bn = [l.split()[1] for l in rb(BASE_CMD[0]).decode('latin1').split('\n') if l.startswith('EXPECT ')]
    bd, rd, n = R + BASE_RUN, R + RUN, BASE_N[0]
    S['cohort'] = dict(objects=len(bn), keys=[x[len(PREFIX):] for x in names[:len(bn)]] == [x[len(BASE_PREFIX):] for x in bn] and names[len(bn):] == [OUTNAME[u] for u in UNITS],
                       differ=[x for x in bn if rb(bd + '/out/' + x) != rb(rd + '/out/' + PREFIX + x[len(BASE_PREFIX):])],
                       logs_differ=[k for k in range(n) if VA.log(bd + '/out/_log', k) != VA.log(rd + '/out/_log', k)])
    S['cohort_ok'] = S['run_ok'] and S['cohort']['objects'] == BASE_N[1] and S['cohort']['keys'] and not S['cohort']['differ'] and not S['cohort']['logs_differ']
    pd = R + K.rid(NN) + '/out/'
    img = L.Image(P.IMG['sparc'])
    o = macho_obj.parse(rb(P.IMG['sparc']))
    g_ = DF.orig_symbols(o)
    recs = Q.image_records(img)
    man = set(f)
    S['units'] = collections.OrderedDict()
    for j, u in enumerate(UNITS):
        k, pk = n + 2 * j, 4 * j + 2 * K.OPTS.index(LV)
        now, was = [VA.log(rd + '/out/_log', k), VA.log(rd + '/out/_log', k + 1)], [VA.log(pd + '_log', pk), VA.log(pd + '_log', pk + 1)]
        v = judge(img, g_, recs, man, rd + '/out/' + OUTNAME[u], u)
        v['object'] = [OUTNAME[u], sha(rd + '/out/' + OUTNAME[u])]
        v['file_equal_1051'] = rb(rd + '/out/' + OUTNAME[u]) == rb(pd + K.out(NN, u, LV))
        ca, na = canon(rd + '/out/' + OUTNAME[u], RUN)
        cb, nb = canon(pd + K.out(NN, u, LV), K.rid(NN))
        v['run_dir_names'] = [na, nb]
        v['equal_1051'] = ca == cb and na == nb and sha(pd + K.out(NN, u, LV)) == r51['summary']['units'][u][LV]['object_sha256']
        v['stderr_empty'] = all(x[0] == b'' for x in now)
        mo = now[0][1].replace((NDRV + R + RUN + '/').encode(), (NDRV + R + K.rid(NN) + '/').encode())
        v['deps_equal_1051'] = mo == was[0][1] and now[1][1] == was[1][1] == b'' and (NDRV + R + K.rid(NN) + '/').encode() not in now[0][1]
        pre = NDRV + R + RUN + '/src/'
        w = now[0][1].decode('latin1').replace('\\\n', ' ').split()
        dp = [x[len(pre):] if x.startswith(pre) else ('?' + x if x.startswith('/') else 'src/driverkit/libDriver/' + x) for x in w[1:]]
        v['deps'] = len(dp)
        v['deps_in_stage'] = w[0] == u + '.o:' and dp[0] == K.REL[u] and all(x in man for x in dp)
        v['ok'] = v['ok'] and v['equal_1051'] and v['stderr_empty'] and v['deps_equal_1051'] and v['deps_in_stage']
        S['units'][u] = v
    S['units_ok'] = all(v['ok'] for v in S['units'].values())
    was, now = FA.bss_objects(bd, bn), FA.bss_objects(rd, names)
    S['bss_set'] = dict(before=len(was), now=len(now), new=sorted(set(now) - set(was)))
    S['bss_set_ok'] = len(was) == N_BSS and now == was
    S['names'] = names_check([rd + '/out/' + x for x in names[:len(bn)]], [rd + '/out/' + OUTNAME[u] for u in UNITS])
    S['names_ok'] = S['names']['ok']
    S['documents_ok'] = all(sha(p) == r49['inputs'][p] for p in DOCS)
    S['accepted'] = all(S[k] for k in S if k.endswith('_ok'))
    S['m4_ledger'] = dict(accepted=LEDGER_M4[0], by_grade=LEDGER_M4[1], changed=False)
    S['m6_objc_modules'] = dict(modules=len(r50['modules']), OBJECT_MATCH=[K.MODULE[u] for u in UNITS] if S['accepted'] else [],
                                remaining=len(r50['modules']) - (len(UNITS) if S['accepted'] else 0))
    files = [P.IMG['sparc'], BASE_CMD[0], PROBE_CMD[0], PROBE_STAGE[0] + '.manifest.json', STAGE + '.manifest.json', STAGE_1049[0] + '.manifest.json', GATES, GATES1049,
             REC1051[0], REC1049[0], REC1050[0], R + 'tools/' + RUN + '.cmd', rd + '/run.cmd', rd + '/output.manifest', FP_BASE] + list(FP) + list(K.FROM07.values()) + DOCS
    here = os.path.dirname(os.path.abspath(__file__))
    rec = dict(plan=1052, decisions=['D389', 'D390'], run=RUN, stage=STAGE, inputs={x: sha(x) for x in files},
               tools={t: sha(os.path.join(here, t)) for t in ('m6_sparc_lkadopt.py', 'm6_sparc_lkp.py', 'objc_sparc_place.py', 'objc_meta_sparc.py', 'stage_sparc.py',
                                                             'm5_sparc_dfadopt.py', 'm5_sparc_dfp.py', 'm5_sparc_probe.py', 'm4_sparc_faadopt.py', 'm5_sparc_vuadopt.py',
                                                             'm4_sparc_ksadopt.py', 'l1_sparc.py', 'l1_compare.py', 'macho_obj.py', 'sparc_reloc.py', 'kr_run.py')},
               limits='SPARC only, compile only (no link, no boot); the three 07 texts are the x86 ones, unchanged; -O2 is a user decision (D390): the -O2 and '
                      '-O3 objects have the same section bytes (plan 1051); the literal sections are checked through the references to them; link-time name '
                      'resolution, __OBJC section order and alignment, selector and string pooling and placement are not verified',
               summary=S)
    with open(outp, 'x') as f_:
        f_.write(json.dumps(rec, indent=1) + '\n')
    print(json.dumps({k: S[k] for k in S if k.endswith('_ok') or k in ('accepted', 'stage', 'bss_set', 'm6_objc_modules')}, indent=1))
    print(json.dumps({k: {x: S['names'][k][x] for x in ('before', 'after', 'new')} for k in ('all', 'strict')}))
    for u, v in S['units'].items():
        print(u, v['verdict'], v['file_equal_1051'], v['equal_1051'], v['run_dir_names'], v['deps_equal_1051'], v['deps_in_stage'], v['deps'], v['ok'])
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
