#!/usr/bin/env python3
"""m5_sparc_dfsadopt.py -- plan 1049 (M5-SPARC-DATA-4, D387): the SPARC forms of vers, init_sysent, vfs_conf and conf that plan 1048 found
'supported' put into 07 (07_kernel/v183.34/sparc/src/conf/vers.c, .../bsd/kern/init_sysent.c, .../bsd/vfs/vfs_conf.c: SPARC overlays of the 07 main
files; .../bsd/dev/sparc/conf.c: new) byte for byte, staged by stage_sparc.py --plan 1049 (m3p1049-stage) and added to the SPARC compile run.
Run m3p1049-cc = the m3p1047-cc lines (309 objects, output prefix V1047__ -> V1049__ only) + the -M and compile lines of m5p1048-sparc-p01
(output P1048p01__<unit>.o -> V1049__L2_<x86 number>__<unit>.o only), from m3p1049-stage.
Accepted only if: the four 07 files are the plan 1048 p01 texts and the pinned PS1049 texts (mode 644, no common overlay); the plan 1047 and 1048
records are the pinned ones and accepted / supported; the tool fingerprints before and after the run equal plan 1018's; the stage manifest is that
of plan 1049 (955 files; the m3p1044-stage files with the three replaced and conf.c added; precheck 16 all true) and its content equals the plan
1048 p01 probe stage; the gates are those of plan 1044 plus sparc1044 (99), all true; the run is whole (NT.integrity) and its RUN and EXPECT lists
are exactly the derived ones; the 309 objects and their logs equal m3p1047-cc; the four objects and their logs equal plan 1048's and are again
'supported' by m5_sparc_dfp.judge with the plan 1048 sizes; no external name is defined twice in the 313 objects; the names asked for and defined
by no object go 197 -> 202 (COMMON counted as a definition) and 351 -> 357 (not counted), losing and gaining exactly the pinned names; COMMON
names in both cohorts have the same sizes; the objects with a __bss are the 39 of m3p1047-cc; the 07 documents are those before plan 1049 plus
exactly the plan 1049 rows (pre1049_tree.py rules) and the evidence note names the four file hashes.  SPARC only, compile only (no link, no boot).
  python3 10_tools/reconstruction/m5_sparc_dfsadopt.py cmd | compare RECORD.json
"""
import sys, os, json, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
import l1_sparc as L
import m5_sparc_dfp as DF
import m5_sparc_dfsp as SP
import m5_sparc_dfadopt as DA
import m5_sparc_probe as P
import m4_sparc_ntadopt as NT
import m4_sparc_faadopt as FA
import m5_sparc_vuadopt as VA

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = '08_build/runs/'
RUN, PREFIX = 'm3p1049-cc', 'V1049__'
BASE_RUN, BASE_PREFIX, BASE_N = DA.RUN, DA.PREFIX, (616, 309)
BASE_CMD = (R + 'tools/m3p1047-cc.cmd', 'f20f0e411c4dff2bcfe843ddaf69842afac0c3fb41f07f2aa69bbeef06fa191a')
NN = '01'
PROBE_CMD = (R + 'tools/m5p1048-sparc-p01.cmd', '3167b9332b6e15ffe4996d4daeedb57d6cc88a05914fe1ff524a3c8788fbcc81')
PROBE_STAGE = (R + 'tools/m5p1048-p01-stage', '9a20bbd2abec4b520977cf24b10e89cea210f2433afb439f30aeb872912fb326')
STAGE = R + 'tools/m3p1049-stage'
STAGE_1044 = (R + 'tools/m3p1044-stage', 'ef294c1c149a0c2d9806afb05d3f18c156dc1be3d9a5675b7aac9ee3dcabde6d')
STAGE_N = (955, 76, 73, 16)                         # files, replaced, added (both against the x86 base), precheck
GATES, GATES1044 = '08_build/artifacts/m3p1049/gates/gates.json', '08_build/artifacts/m3p1044/gates/gates.json'
REC1048 = ('09_validation/reconstruction/m5-sparc-datafiles-forms-1048-20261221.json', '9b7fbd3c1b57fa8483ceb158301dceed2d7874ff851b8849530e1ce4ac4ff3d9')
REC1047 = ('09_validation/reconstruction/m5-sparc-datafiles-adopt-20261221.json', '634a7729a564aef430858fc490b0c74aa86a51417bd824eb5409726970a996bb')
FP = tuple('08_build/artifacts/m5p1049/full-tools-%s.txt' % x for x in ('pre', 'post'))
FP_BASE = DA.FP_BASE
UNITS = collections.OrderedDict([('vers', 397), ('init_sysent', 386), ('vfs_conf', 389), ('conf', 395)])     # the order of m5p1048-sparc-p01
OUTNAME = {u: '%sL2_%03d__%s.o' % (PREFIX, n, u) for u, n in UNITS.items()}
OVL = {u: '07_kernel/v183.34/sparc/' + SP.UNITS[u] for u in UNITS}
GONE_ALL = ['_bdevsw', '_cdevsw', '_nblkdev', '_nchrdev', '_nsysent', '_rootfs', '_sysent', '_version', '_vfsNVFS', '_vfssw']
GONE_STRICT = sorted(set(GONE_ALL) - {'_rootfs'})
NEW = sorted(['_km' + x for x in ('close', 'open', 'read', 'select', 'write')] + ['_sd' + x for x in ('close', 'ioctl', 'open', 'read', 'size', 'strategy', 'write')]
             + ['_sg' + x for x in ('close', 'ioctl', 'open')])
COUNTS = dict(all=(197, 202), strict=(351, 357))
N_BSS = 39
LEDGER_M4 = DA.LEDGER_M4
TAG = 'plan 1049 (D387)'
NOTE = '06_reconstruction/evidence/sparc-datafiles.md'


def sha(p):
    with open(os.path.join(ROOT, p), 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def rb(p):
    with open(os.path.join(ROOT, p), 'rb') as f:
        return f.read()


def lines_now():
    """the RUN and EXPECT lines of RUN, derived from the pinned base and probe command files."""
    assert sha(BASE_CMD[0]) == BASE_CMD[1] and sha(PROBE_CMD[0]) == PROBE_CMD[1]
    b = rb(BASE_CMD[0]).decode('latin1').split('\n')
    br, be = [l for l in b if l.startswith('RUN ')], [l for l in b if l.startswith('EXPECT ')]
    assert (len(br), len(be)) == BASE_N
    runs = []
    for l in br:                                       # the output name only: ' stage/V1047__' once in a compile line, never elsewhere
        c = l.count(BASE_PREFIX)
        assert c == l.count(' stage/' + BASE_PREFIX) and c <= 1 and PREFIX not in l, l[-120:]
        runs.append(l.replace(' stage/' + BASE_PREFIX, ' stage/' + PREFIX))
    assert sum(PREFIX in l for l in runs) == BASE_N[1] and [x.replace(PREFIX, BASE_PREFIX) for x in runs] == br
    assert all(l.split()[1].startswith(BASE_PREFIX) for l in be)
    exps = ['EXPECT ' + PREFIX + l.split()[1][len(BASE_PREFIX):] for l in be]
    p = [l for l in rb(PROBE_CMD[0]).decode('latin1').split('\n') if l.startswith('RUN ')]
    pe = [l for l in rb(PROBE_CMD[0]).decode('latin1').split('\n') if l.startswith('EXPECT ')]
    assert len(p) == 2 * len(UNITS) and pe == ['EXPECT ' + SP.out(NN, u) for u in UNITS] and list(SP.UNITS) == list(UNITS)
    for i, u in enumerate(UNITS):
        dep, comp = p[2 * i], p[2 * i + 1]
        assert dep.split()[-2:] == ['-M', 'src/' + SP.UNITS[u]] and comp.split()[-2:] == ['-o', 'stage/' + SP.out(NN, u)] and comp.count(SP.out(NN, u)) == 1
        runs += [dep, comp.replace('stage/' + SP.out(NN, u), 'stage/' + OUTNAME[u])]
        exps.append('EXPECT ' + OUTNAME[u])
    return runs, exps


def cmd_cmd():
    os.chdir(ROOT)
    runs, exps = lines_now()
    FA.write_cmd(RUN, 'plan 1049 (D387): the m3p1047-cc lines (309 objects, prefix renamed) and the lines of the four SPARC data-file forms of '
                 'm5p1048-sparc-p01 (output renamed), from %s' % STAGE, runs, exps)


def names_check(bpaths, spaths):
    bd, bu, bc, b2 = DA.cohort(bpaths)
    ad, au, ac, a2 = DA.cohort(bpaths + spaths)
    sd, su, sc, s2 = DA.cohort(spaths)
    r = collections.OrderedDict()
    r['defined_twice'] = a2
    r['four_define'] = sorted(sd)
    r['four_overlap'] = sorted(sd & bd)
    for k, cc in (('all', True), ('strict', False)):
        x, y = DA.missing(bd, bu, bc, cc), DA.missing(ad, au, ac, cc)
        r[k] = dict(before=len(x), after=len(y), gone=sorted(x - y), new=sorted(y - x))
    r['common_shared'] = sorted(set(bc) & set(sc))
    r['common_sizes_differ'] = sorted(n for n in r['common_shared'] if bc[n] != sc[n])
    r['ok'] = (not a2 and not b2 and not r['four_overlap'] and len(sd) == 12 and not r['common_sizes_differ']
               and (r['all']['before'], r['all']['after']) == COUNTS['all'] and r['all']['gone'] == GONE_ALL and r['all']['new'] == NEW
               and (r['strict']['before'], r['strict']['after']) == COUNTS['strict'] and r['strict']['gone'] == GONE_STRICT and r['strict']['new'] == NEW)
    return r


def documents_ok():
    """the 07 documents = those before plan 1049 (pre1049.json hashes, pre1049_tree.py rules) plus the plan 1049 rows, and the evidence note."""
    import pre1049_tree as PT
    T = json.load(open(PT.TABLE, encoding='utf-8'))
    rd = lambda p: open(p, encoding='utf-8', newline='').read()
    back = {PT.PROV: PT.restore_provenance(rd(PT.PROV)), PT.MODS: PT.restore_modifications(rd(PT.MODS)), PT.README: PT.restore_readme(rd(PT.README), T['readme_sentence'])}
    r = collections.OrderedDict()
    r['before_ok'] = all(PT.shab(t.encode('utf-8')) == T['documents'][p] for p, t in back.items()) and T['added'] == [OVL[u] for u in UNITS]
    rows = [l.split('\t') for l in rd(PT.PROV).split('\n') if TAG in l]
    r['provenance_rows'] = len(rows)
    r['provenance_ok'] = (sorted(x[0] for x in rows) == sorted(OVL.values()) and all(len(x) == 7 and ('file SHA-256 %s' % sha(x[0])) in x[5] and NOTE in x[6] for x in rows)
                          and {x[0]: x[1] for x in rows} == {OVL['vers']: 'authored', OVL['conf']: 'authored', OVL['init_sysent']: 'nextmach+darwin01', OVL['vfs_conf']: 'nextmach'})
    m = [l for l in rd(PT.MODS).split('\n') if l.startswith('| ') and TAG in l]
    r['modifications_ok'] = len(m) == 4 and all(sum('`%s`' % OVL[u][len('07_kernel/'):] in l for l in m) == 1 for u in UNITS) and all('OBJECT_MATCH' in l for l in m)
    L_ = rd(PT.README).split('\n')
    r['readme_ok'] = len(L_) == 61 and L_[45].endswith(T['readme_sentence']) and rd(PT.README).count(T['readme_sentence']) == 1
    n = rd(NOTE)
    r['note_ok'] = all(n.count(sha(OVL[u])) == 1 and n.count('`%s`' % SP.UNITS[u]) >= 1 for u in UNITS)
    r['ok'] = all(v for k, v in r.items() if k.endswith('_ok'))
    return r


def cmd_compare(outp):
    import stage_sparc as SS
    os.chdir(ROOT)
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    S = collections.OrderedDict()
    S['image_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    S['texts_ok'] = (SP.texts_ok(NN) and all(rb(OVL[u]) == rb(SP.tdir(NN) + SP.UNITS[u]) and SS.PS1049[SP.UNITS[u]] == sha(OVL[u]) and SS.SPARC_C[SP.UNITS[u]] == 1049
                                             and os.stat(OVL[u]).st_mode & 0o777 == 0o644 and not os.path.exists('07_kernel/v183.34/common/' + SP.UNITS[u]) for u in UNITS)
                     and sorted(k for k, v in SS.SPARC_C.items() if v == 1049) == sorted(SP.UNITS.values()))
    r48, r47 = json.load(open(REC1048[0])), json.load(open(REC1047[0]))
    S['records_ok'] = (sha(REC1048[0]) == REC1048[1] and sha(REC1047[0]) == REC1047[1] and r48['plan'] == 1048 and r48['iteration'] == SP.it(NN)
                       and all(r48['summary']['supported'][u] for u in UNITS) and r47['plan'] == 1047 and r47['summary']['accepted'] is True
                       and r47['summary']['m5_data_files']['remaining'] == sorted(UNITS))
    S['fingerprints_ok'] = rb(FP[0]) == rb(FP[1]) == rb(FP_BASE)
    m, b = json.load(open(STAGE + '.manifest.json')), {e[0]: e for e in json.load(open(STAGE_1044[0] + '.manifest.json'))['files']}
    f = {e[0]: e for e in m['files']}
    S['stage'] = dict(files=len(f), replaced=len(m['replaced']), added=len(m['added']), precheck=len(m['precheck']), manifest_sha256=sha(STAGE + '.manifest.json'))
    pw = P.walk(PROBE_STAGE[0])
    S['stage_ok'] = (m['plan'] == 1049 and m['test_stage'] == STAGE_1044[0] and m['test_stage_manifest_sha256'] == STAGE_1044[1] == sha(STAGE_1044[0] + '.manifest.json')
                     and (len(f), len(m['replaced']), len(m['added']), len(m['precheck'])) == STAGE_N and all(x['ok'] for x in m['precheck'])
                     and set(f) == set(b) | {SP.UNITS['conf']} and all(f[k] == b[k] for k in b if k not in SP.UNITS.values())
                     and all(f[SP.UNITS[u]] == [SP.UNITS[u], OVL[u], sha(OVL[u])] for u in UNITS)
                     and sha(PROBE_STAGE[0] + '.manifest.json') == PROBE_STAGE[1] and P.walk(STAGE) == {k: e[2] for k, e in f.items()} == pw)
    g, g0 = json.load(open(GATES)), json.load(open(GATES1044))
    S['gates_ok'] = g['plan'] == 1049 and g0['plan'] == 1044 and set(g['gates']) == set(g0['gates']) | {'sparc1044'} and len(g['gates']) == 99 and all(v['ok'] for v in g['gates'].values())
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
    pd = R + SP.rid(NN) + '/out/'
    img = L.Image(P.IMG['sparc'])
    o = macho_obj.parse(rb(P.IMG['sparc']))
    g_ = DF.orig_symbols(o)
    S['units'] = collections.OrderedDict()
    for j, u in enumerate(UNITS):
        k = n + 2 * j
        logs_now = [VA.log(rd + '/out/_log', k), VA.log(rd + '/out/_log', k + 1)]
        v = DF.judge(img, o, g_, rd + '/out/' + OUTNAME[u], u, all(x[0] == b'' for x in logs_now))      # statuses: NT.integrity
        ob = macho_obj.parse(rb(rd + '/out/' + OUTNAME[u]))
        ds = [s['size'] for s in ob['sections'] if (s['segname'], s['sectname']) == ('__DATA', '__data')]
        v['size'] = ds[0] if ds else None
        v['object'] = [OUTNAME[u], sha(rd + '/out/' + OUTNAME[u])]
        v['file_equal_1048'] = rb(rd + '/out/' + OUTNAME[u]) == rb(pd + SP.out(NN, u)) and sha(pd + SP.out(NN, u)) == r48['summary']['units'][u]['object_sha256']
        v['logs_equal_1048'] = logs_now == [VA.log(pd + '_log', 2 * j), VA.log(pd + '_log', 2 * j + 1)]
        v['stderr_empty'] = all(x[0] == b'' for x in logs_now)
        v['ok'] = v['status'] == 'supported' and v['size'] == SP.SIZE[u] and v['file_equal_1048'] and v['logs_equal_1048'] and v['stderr_empty']
        S['units'][u] = v
    S['units_ok'] = all(v['ok'] for v in S['units'].values())
    was, now = FA.bss_objects(bd, bn), FA.bss_objects(rd, names)
    S['bss_set'] = dict(before=len(was), now=len(now), new=sorted(set(now) - set(was)))
    S['bss_set_ok'] = len(was) == N_BSS and now == was
    S['names'] = names_check([rd + '/out/' + x for x in names[:len(bn)]], [rd + '/out/' + OUTNAME[u] for u in UNITS])
    S['names_ok'] = S['names']['ok']
    S['documents'] = documents_ok()
    S['documents_ok'] = S['documents']['ok']
    S['accepted'] = all(S[k] for k in S if k.endswith('_ok'))
    S['m4_ledger'] = dict(accepted=LEDGER_M4[0], by_grade=LEDGER_M4[1], changed=False)
    S['m5_data_files'] = dict(files=len(DF.FILES), OBJECT_MATCH=sorted(DF.FILES) if S['accepted'] else sorted(set(DF.FILES) - set(UNITS)),
                              remaining=[] if S['accepted'] else sorted(UNITS))
    files = [BASE_CMD[0], PROBE_CMD[0], PROBE_STAGE[0] + '.manifest.json', STAGE + '.manifest.json', STAGE_1044[0] + '.manifest.json', GATES, GATES1044, REC1048[0], REC1047[0],
             R + 'tools/' + RUN + '.cmd', rd + '/run.cmd', rd + '/output.manifest', FP_BASE] + list(FP) + [OVL[u] for u in UNITS] + list(SP.FROM07.values()) \
        + ['07_kernel/PROVENANCE.tsv', '07_kernel/MODIFICATIONS.md', '07_kernel/v183.34/README.md', NOTE]
    here = os.path.dirname(os.path.abspath(__file__))
    rec = dict(plan=1049, decisions=['D386', 'D387'], run=RUN, stage=STAGE, inputs={x: sha(x) for x in files},
               tools={t: sha(os.path.join(here, t)) for t in ('m5_sparc_dfsadopt.py', 'm5_sparc_dfsp.py', 'm5_sparc_dfadopt.py', 'm5_sparc_dfp.py', 'stage_sparc.py', 'pre1049_tree.py',
                                                             'm5_sparc_probe.py', 'm4_sparc_ntadopt.py', 'm4_sparc_faadopt.py', 'm5_sparc_vuadopt.py', 'l1_sparc.py', 'l1_compare.py',
                                                             'macho_obj.py', 'sparc_reloc.py')},
               limits='SPARC only, compile only (no link, no boot); the four 07 files are the plan 1048 p01 texts (D024 forms; the marker form, the int indir() '
                      'declaration, the place of conf.c and the seven-item cdevsw[14] initializer are not decided by the bytes); link-time name resolution, layout, '
                      'COMMON sizes, alignment and placement are not verified; the bytes after each object range in the original are not owned here',
               summary=S)
    with open(outp, 'x') as f:
        f.write(json.dumps(rec, indent=1) + '\n')
    print(json.dumps({k: S[k] for k in S if k.endswith('_ok') or k in ('accepted', 'stage', 'bss_set', 'm5_data_files')}, indent=1))
    print(json.dumps({k: {x: S['names'][k][x] for x in ('before', 'after')} for k in ('all', 'strict')}))
    for u, v in S['units'].items():
        print(u, v['status'], v['size'], v['file_equal_1048'], v['logs_equal_1048'], v['ok'])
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
