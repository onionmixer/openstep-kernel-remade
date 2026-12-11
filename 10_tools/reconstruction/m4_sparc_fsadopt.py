#!/usr/bin/env python3
"""m4_sparc_fsadopt.py -- plan 1005 (D342, D343): the two new SPARC overlay files 07_kernel/v183.34/sparc/src/machdep/sparc/fillsysinfo.c and
fpu.c (= the plan 1005 n01 texts byte for byte: the plan 1004 p04 FM_P unit texts fsysmem.c and fpu.c with changed comments; written from the
original bytes, no reference text) (stage_sparc.py --plan 1005).  Run m3p1005-cc recompiles from m3p1005-stage the 276 objects of the plan
1003 run m3p1003-cc (output prefix V1003__ -> V1005__ only) and then the four n01 lines (RUN 0-3 of m4p1005-sparc-n01: for each unit the -M
line unchanged, its source already being the adoption path, and the compile line with only its output renamed,
N1005n01__<key>__<unit>.o -> V1005__S4_04N__<unit>.o).  The 276 objects must be file-identical to m3p1003-cc with equal status and logs
(commands 0-549), and the set of objects with a non-empty __bss (prefix removed) must be the same in both runs (36; folded into cohort_ok,
plan 1005.4; the new objects have no __bss by the gates).  The 07 files must be the n01 texts.  Each new object (commands 550 + 2j,
551 + 2j) must have the code view of its n01 probe object and of its plan 1004 p04 probe object (m4_sparc_ckd.obj_view(...)[0]; file and
debug-entry equality recorded only), the n01 logs 2j and 2j + 1 byte for byte with empty stderr, statuses 0, no COMMON, and the plan 1004
judgement under its probe key (m4_sparc_fsm original_ok(O) once; per unit gates, want_places, data_check with the L1 __data section, L1 with
the pinned places, judge): both 'supported' -> OBJECT_MATCH.  The M4 ledger adds the eight named fillsysinfo functions and the six fpu
functions as OBJECT_MATCH to the plan 1003 totals only when every acceptance key holds (plan 1005.4); the two unnamed statics 0xf00981d0 and
0xf0098348 are listed by address.  compare exits 1 after writing the record when not accepted (plan 1005.4).  SPARC only, compile only;
earlier tools are used, not changed.  Written on m4_sparc_ccadopt.py (plan 1003) with the plan 1004 judgement and without the __bss
classification and notice checks; the difference is kept in scratch/p1005/fsadopt-vs-ccadopt.diff.
  python3 10_tools/reconstruction/m4_sparc_fsadopt.py cmd | compare RECORD.json
"""
import sys, os, json, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vuadopt as VA
import m4_sparc_sccs as SC
import m4_sparc_maadopt as MAA
import m4_sparc_c3adopt as C3A
import m4_sparc_ksadopt as KSA
import m4_sparc_ckd as CKD
import m4_sparc_ckp as CKP
import m4_sparc_fbm as FBM
import m4_sparc_ppadopt as PPA
import m4_sparc_ccadopt as CCA
import m4_sparc_fsm as X
import m4_sparc_fsn as N
from m5_sparc_vmkern import obj_symbols

RUN, STAGE = 'm3p1005-cc', '08_build/runs/tools/m3p1005-stage'
PREFIX = 'V1005__'
BASE_RUN, BASE_PREFIX = 'm3p1003-cc', 'V1003__'
BASE_CMD = ('08_build/runs/tools/m3p1003-cc.cmd', '753f9f88')
BASE_N = (550, 276)
BASE_LAST = 'V1003__S4_044__fault_copy.o'
UNITS = [('fillsysinfo', 'S4_045'), ('fpu', 'S4_046')]
KEY = {u: N.UNITS[u][0] for u, k in UNITS}                                   # the plan 1004 probe key (fsysmem, fpu)
OUTNAME = {u: PREFIX + k + '__' + u + '.o' for u, k in UNITS}
REL = {u: X.rel(u) for u, k in UNITS}
OVL = {u: '07_kernel/v183.34/sparc/' + REL[u] for u, k in UNITS}
OVL_SHA = dict(N.SRC_SHA)
PROBE_OBJ = {'fillsysinfo': 'fde69e90', 'fpu': '17bc856e'}                     # the n01 objects (asserted against the n01 record)
P04_OBJ = dict(N.P04_OBJ)                                                    # the plan 1004 p04 objects
PROBE_J = {u: j for j, (u, k) in enumerate(UNITS)}                           # the unit's place in the n01 run
N_BSS = 36                                                                   # objects of m3p1003-cc with a non-empty __bss (plan 1005.4)
STAGE_1003 = '08_build/runs/tools/m3p1003-stage'
STAGE_1003_SHA = '52c23bdfbb590d879a1d91bf2822f503207b8b9119b62a4d4108db9a14c7c23a'
GATES, GATES1003 = '08_build/artifacts/m3p1005/gates/gates.json', '08_build/artifacts/m3p1003/gates/gates.json'
FP1005 = ('08_build/artifacts/m3p1005/tools-pre.txt', '08_build/artifacts/m3p1005/tools-post.txt')
FP_BASE = '08_build/artifacts/m4p1005/n01-tools-post.txt'
REC1003 = ('09_validation/reconstruction/m4-sparc-cc-adopt-20261211.json', '03e8c6e7')
REC1004 = N.REC1004
RECN01 = ('09_validation/reconstruction/m4-sparc-fsn-1005-20261212.json', '1ba1f982')
REC = '09_validation/reconstruction/m4-sparc-fs-adopt-20261212.json'
NOTE = '06_reconstruction/evidence/sparc-fillsysinfo_fpu.md'
README = '07_kernel/v183.34/README.md'
README_BEFORE = 'scratch/p1005/README.md.before1005'
ACCEPT_KEYS = ('global_ok', 'stage_ok', 'gates_ok', 'run_ok', 'cohort_ok', 'units_ok', 'provenance_ok', 'modifications_ok', 'readme_ok',
               'decision_ok', 'note_ok')
TOK67 = tuple(CCA.TOK64) + tuple(CCA.NEW3)
NEW3 = tuple('`sparc/%s`' % REL[u] for u, k in UNITS) + ('`--plan 1005`',)
LEDGER_BEFORE = (514, {'OBJECT_MATCH': 453, 'CODE_BSS_INFERRED': 61})


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def shab(b):
    return hashlib.sha256(b).hexdigest()


# ---- pure parts (tested by test_m4_sparc_fsadopt.py) ----
def probe_out(u):
    return N.out(u)


def adopt_lines(base_text, p_runs, p_exps):
    """the m3p1005-cc RUN and EXPECT lines: the m3p1003-cc lines (V1003__ -> V1005__) and then the four n01 lines (-M unchanged, compile
    output renamed only) with their EXPECT lines."""
    Ls = base_text.split('\n')
    assert Ls[0].startswith('# ') and sum(1 for l in Ls if l.startswith('#')) == 1 and all(l.startswith(('RUN ', 'EXPECT ', '# ')) or l == '' for l in Ls)
    br, be = [l for l in Ls if l.startswith('RUN ')], [l for l in Ls if l.startswith('EXPECT ')]
    assert (len(br), len(be)) == BASE_N
    assert br[-1].endswith(' -o stage/' + BASE_LAST) and be[-1] == 'EXPECT ' + BASE_LAST
    assert len(p_runs) == 2 * len(UNITS) and p_exps == ['EXPECT ' + probe_out(u) for u, k in UNITS]
    r = MAA.rename(br, BASE_PREFIX, PREFIX, sum(1 for l in br if '-o' in l.split()), 0)
    e = MAA.rename(be, BASE_PREFIX, PREFIX, 0, len(be))
    for j, (u, k) in enumerate(UNITS):
        dep, comp = p_runs[2 * j], p_runs[2 * j + 1]
        a, b = dep.split(), comp.split()
        assert a[-2:] == ['-M', 'src/' + REL[u]] and b[b.index('-c') + 1] == 'src/' + REL[u] and b[-2:] == ['-o', 'stage/' + probe_out(u)]
        nb = list(b)
        nb[-1] = 'stage/' + OUTNAME[u]
        assert [i for i in range(len(b)) if b[i] != nb[i]] == [len(b) - 1]
        r += [dep, ' '.join(nb)]
        e.append('EXPECT ' + OUTNAME[u])
    assert len(r) == BASE_N[0] + 2 * len(UNITS) and len(e) == BASE_N[1] + len(UNITS) and len(set(e)) == len(e)
    assert sum(l.count(BASE_PREFIX) for l in r + e) == 0 and sum(l.count('N1005') + l.count('P1004') for l in r + e) == 0
    assert sum(l.count('fsysmem') for l in r + e) == 0
    return r, e


def accept(S):
    return bool(all(S.get(k) is True for k in ACCEPT_KEYS))


def bss_sets_ok(base_nonempty, new_nonempty, new_units_nonempty):
    """the normalised names of the objects with a non-empty __bss: the same N_BSS names in the base and the adoption run; no new unit has one."""
    return bool(len(base_nonempty) == N_BSS and sorted(base_nonempty) == sorted(new_nonempty) and len(set(base_nonempty)) == N_BSS
                and new_units_nonempty == [])


def unit_ok(un, u):
    """fsm 'supported' (supported True) under the probe key; the code view of the n01 and of the p04 probe object, the n01 logs byte for byte
    with empty stderr, statuses 0, the data check true, no COMMON."""
    return bool(un in KEY and u.get('status') == 'supported' and u.get('supported') is True and u.get('code_equal_probe') is True
                and u.get('code_equal_p04') is True and u.get('logs_equal_probe') is True and u.get('stderr_empty') is True
                and u.get('cmd_status') == ['0', '0'] and (u.get('data') or {}).get('ok') is True and u.get('commons') == [])


def ledger(before, om_names, ok):
    """the M4 ledger after plan 1005: the plan 1003 totals (accepted, by_grade) plus om_names as OBJECT_MATCH; (None, None) if not accepted."""
    return PPA.ledger(before, om_names, [], ok)


def readme_sentence_ok(lines, before):
    """61 split entries; entry 46 = its plan 1005 backup entry followed by the plan 1005 sentence; the other entries unchanged; the 67 earlier
    tokens once each; the two new paths and --plan 1005 once each, in the new tail."""
    if len(lines) != 61 or len(before) != 61 or lines[:45] != before[:45] or lines[46:] != before[46:] or not lines[45].startswith(before[45]):
        return False
    tail = lines[45][len(before[45]):]
    cnt = lambda s: sum(l.count(s) for l in lines)
    return tail.startswith(' fillsysinfo·memerr·fpu 조각(') and all(cnt(t) == 1 for t in TOK67) and all(cnt(t) == 1 and t in tail for t in NEW3)


def decision_ok(lines):
    return bool(all(sum(1 for l in lines if l.startswith('| %s | 사용자 확정 |' % x)) == 1 for x in ('D342', 'D343'))
                and any(l.startswith('| D342 | 사용자 확정 |') and '사용자 답 "git commit 을 진행하고 fillsysinfo 쪽 조각 을 진행합니다."' in l for l in lines)
                and any(l.startswith('| D343 | 사용자 확정 |') and '사용자 답 "07 에 반영합니다. 파일은 기존 작업을 참고해서 권장안으로 진행하세요"' in l
                        for l in lines))


def provenance_ok(rows, path, file_sha):
    pr = [r for r in rows if r[0] == path]
    return bool(len(pr) == 1 and len(pr[0]) == 7 and pr[0][1] == 'authored' and pr[0][5].endswith('file SHA-256 ' + file_sha)
                and pr[0][6].split('; ') == [REC1004[0], RECN01[0], REC, NOTE] and 'APSL' not in pr[0][4] and 'plan 1005 (D342, D343)' in pr[0][5])


# ---- file parts ----
def probe_lines():
    runs, exps = N.commands()
    frozen = open(os.path.join('08_build/runs/tools', N.RID + '.cmd')).read().split('\n')
    assert [l for l in frozen if l.startswith('RUN ')] == runs and [l for l in frozen if l.startswith('EXPECT ')] == exps
    return runs, exps


def lines_now():
    r, e = probe_lines()
    assert sha(BASE_CMD[0]).startswith(BASE_CMD[1])
    return adopt_lines(open(BASE_CMD[0]).read(), r, e)


def cmd_cmd():
    runs, exps = lines_now()
    p = os.path.join('08_build/runs/tools', RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 1005 (D342, D343): the plan 1003 m3p1003-cc lines (276 objects; output prefix renamed only) and then the plan 1005 n01 '
                'fillsysinfo.c and fpu.c -M and compile lines (output renamed only), from m3p1005-stage\n')
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def nonempty_bss(macho_obj, d, names):
    out = []
    for nm in names:
        ob = macho_obj.parse(open(os.path.join(d, 'out', nm), 'rb').read())
        if any((s['segname'], s['sectname']) == ('__DATA', '__bss') and s['size'] for s in ob['sections']):
            out.append(KSA.norm(nm))
    return out


def cmd_compare(out):
    import macho_obj
    assert out.endswith('.json') and not os.path.exists(out), out
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    rn = json.load(open(RECN01[0]))
    r04 = json.load(open(REC1004[0]))
    n01 = {u: open(N.SRC[u], 'rb').read() for u, k in UNITS}
    ovl = {u: open(OVL[u], 'rb').read() for u, k in UNITS}
    S['overlay_ok'] = all(shab(ovl[u]).startswith(OVL_SHA[u]) and shab(ovl[u]) == shab(n01[u]) == rn['summary']['units'][u]['source_sha256']
                          and ovl[u] == n01[u] and not os.path.exists('07_kernel/' + REL[u]) and not os.path.exists('07_kernel/v183.34/common/' + REL[u])
                          and not os.path.exists('07_kernel/v183.34/' + REL[u][4:]) for u, k in UNITS)
    fp = [open(x).read() for x in FP1005]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP_BASE).read() and sha(FP_BASE) == rn['inputs'][N.FP[1]]
    S['records_ok'] = (sha(REC1003[0]).startswith(REC1003[1]) and sha(REC1004[0]).startswith(REC1004[1]) and sha(RECN01[0]).startswith(RECN01[1])
                       and r04['summary']['forms'] == {'FM_P': True, 'S1': True} and r04['iteration'] == 'p' + N.P04 and r04['plan'] == 1004
                       and rn['plan'] == 1005 and rn['decision'] == ['D343'] and rn['iteration'] == N.NN and rn['summary']['supported_n01'] is True
                       and rn['summary']['global_ok'] is True and rn['summary']['run_ok'] is True
                       and all(rn['summary']['units'][u]['status'] == 'supported' and rn['summary']['units'][u]['ok'] is True
                               and rn['summary']['units'][u]['probe_key'] == KEY[u]
                               and r04['summary']['units'][KEY[u]]['status'] == 'supported' for u, k in UNITS))
    prdir = os.path.join('08_build/runs', N.RID)
    p4dir = os.path.join('08_build/runs', X.rid(N.P04))
    S['probe_object_ok'] = all(sha(os.path.join(prdir, 'out', probe_out(u))).startswith(PROBE_OBJ[u])
                               and sha(os.path.join(prdir, 'out', probe_out(u))) == rn['summary']['units'][u]['object'][1]
                               and sha(os.path.join(p4dir, 'out', X.out(N.P04, KEY[u]))).startswith(P04_OBJ[u])
                               and sha(os.path.join(p4dir, 'out', X.out(N.P04, KEY[u]))) == r04['summary']['units'][KEY[u]]['object'][1] for u, k in UNITS)
    S['original_ok'] = X.original_ok(O)
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'overlay_ok', 'fingerprints_ok', 'records_ok', 'probe_object_ok', 'original_ok'))
    # stage and gates
    m = json.load(open(STAGE + '.manifest.json'))
    b = {e[0]: e for e in json.load(open(STAGE_1003 + '.manifest.json'))['files']}
    f = {e[0]: e for e in m['files']}
    S['stage'] = dict(plan=m['plan'], base=m['base'], test_stage=m['test_stage'], files=len(m['files']), replaced=len(m['replaced']), added=len(m['added']),
                      precheck=[x['check'] for x in m['precheck']], precheck_ok=len(m['precheck']) == 6 and all(x['ok'] for x in m['precheck']),
                      differ_from_1003=sorted(k for k in f if k in b and f[k][2] != b[k][2]), new_paths=sorted(set(f) - set(b)), gone=sorted(set(b) - set(f)),
                      manifest_sha256=sha(STAGE + '.manifest.json'))
    S['stage_ok'] = (m['plan'] == 1005 and m['base'] == C3A.STAGE_809 and m['base_manifest_sha256'] == C3A.STAGE_809_SHA == sha(C3A.STAGE_809 + '.manifest.json')
                     and m['overlays'] == ['07_kernel/v183.34/common', '07_kernel/v183.34/sparc'] and m['test_stage'] == STAGE_1003
                     and m['test_stage_manifest_sha256'] == STAGE_1003_SHA == sha(STAGE_1003 + '.manifest.json')
                     and (len(m['replaced']), len(m['added'])) == (73, 48) and len(m['files']) == 930 and all(m['added'].count(REL[u]) == 1 for u, k in UNITS)
                     and S['stage']['precheck_ok'] and all(f[REL[u]] == [REL[u], OVL[u], sha(OVL[u])] for u, k in UNITS)
                     and S['stage']['differ_from_1003'] == [] and S['stage']['new_paths'] == sorted(REL.values())
                     and S['stage']['gone'] == [] and P.walk(STAGE) == {e[0]: e[2] for e in m['files']})
    g = json.load(open(GATES))
    g1003 = json.load(open(GATES1003))['gates']
    S['gates'] = {k: v['ok'] for k, v in g['gates'].items()}
    S['gates_ok'] = (g['plan'] == 1005 and set(g['gates']) == set(g1003) | {'sparc1003'} and 'sparc1003' not in g1003 and len(g['gates']) == 86
                     and all(v['ok'] for v in g['gates'].values()))
    # the run
    runs, exps = lines_now()
    rdir = os.path.join('08_build/runs', RUN)
    chk = collections.OrderedDict()
    chk['no_FAILED'] = not os.path.exists(os.path.join(rdir, 'FAILED'))
    chk['DONE_id'] = open(os.path.join(rdir, 'DONE')).read().split() == [RUN, str(len(runs))]
    exp = open(os.path.join(rdir, 'input.expected')).read()
    chk['inputs'] = open(os.path.join(rdir, 'input.actual')).read() == exp == open(os.path.join(rdir, 'input.actual2')).read()
    chk['input_files_now'] = all(sha(os.path.join(rdir, rel)) == h and os.path.getsize(os.path.join(rdir, rel)) == int(sz)
                                 for h, sz, rel in (l.split(' ') for l in exp.split('\n') if l))
    chk['src_is_stage'] = SC.src_entries(exp) == {k: (h, os.path.getsize(os.path.join(STAGE, k))) for k, h in P.walk(STAGE).items()}
    chk['tools'] = open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read() == open(KSA.TOOLS_REF).read()
    chk['prepare_src'] = os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == STAGE
    chk['regular_only'] = open(os.path.join(rdir, 'nonregular')).read() == '' and open(os.path.join(rdir, 'hardlinks')).read() == ''
    rc = open(os.path.join(rdir, 'run.cmd')).read().split('\n')
    chk['run_line'] = [l for l in rc if l.startswith('RUN ')] == runs and [l for l in rc if l.startswith('EXPECT ')] == exps
    chk['cmd_file'] = open(os.path.join('08_build/runs/tools', RUN + '.cmd')).read().split('\n')[1:-1] == runs + exps
    pub = os.path.isdir(os.path.join(rdir, 'out'))
    logd = os.path.join(rdir, 'out', '_log')
    status = [l.split() for l in open(os.path.join(logd, 'status')).read().splitlines()] if pub else []
    chk['published'] = pub
    chk['status'] = VA.status_ok(status, len(runs))
    names = [e.split()[1] for e in exps]
    chk['output_manifest'] = pub and VA.output_manifest_ok(rdir, names)
    S['run_checks'] = chk
    S['run_ok'] = all(chk.values())
    # the 276 objects and commands 0-549 against m3p1003-cc; the non-empty __bss sets
    bdir = os.path.join('08_build/runs', BASE_RUN)
    bnames = [l.split()[1] for l in open(BASE_CMD[0]).read().split('\n') if l.startswith('EXPECT ')]
    nb = len(bnames)
    keys = [x[len(PREFIX):] for x in names[:nb]]
    S['cohort_keys_ok'] = keys == [x[len(BASE_PREFIX):] for x in bnames] and nb == BASE_N[1] and names[nb:] == [OUTNAME[u] for u, k in UNITS]
    rows = [dict(key=k, base_equal=sha(os.path.join(rdir, 'out', PREFIX + k)) == sha(os.path.join(bdir, 'out', bn))) for k, bn in zip(keys, bnames)]
    bst = [l.split() for l in open(os.path.join(bdir, 'out', '_log', 'status')).read().splitlines()]
    n = BASE_N[0]
    bne = nonempty_bss(macho_obj, bdir, bnames)
    nne = nonempty_bss(macho_obj, rdir, names[:nb])
    une = nonempty_bss(macho_obj, rdir, names[nb:])
    S['cohort'] = dict(objects=len(rows), file_identical=sum(r['base_equal'] for r in rows), not_identical=sorted(r['key'] for r in rows if not r['base_equal']),
                       logs_differ=[k for k in range(n) if VA.log(os.path.join(bdir, 'out', '_log'), k) != VA.log(logd, k)],
                       shared_status_equal=len(bst) == n and status[:n] == bst,
                       bss_nonempty=dict(base=len(bne), adopted=len(nne), new_units=une, only_base=sorted(set(bne) - set(nne)),
                                         only_adopted=sorted(set(nne) - set(bne)), ok=bss_sets_ok(bne, nne, une)))
    S['cohort_ok'] = (S['cohort_keys_ok'] and S['run_ok'] and S['cohort']['objects'] == nb and not S['cohort']['not_identical']
                      and not S['cohort']['logs_differ'] and S['cohort']['shared_status_equal'] and S['cohort']['bss_nonempty']['ok'])
    # the units
    plog = os.path.join(prdir, 'out', '_log')
    original_names = {y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT'}
    image_names = {y['name'] for y in O.img.o['symbols'] if not y['stab']}
    units = collections.OrderedDict()
    for j, (un, key) in enumerate(UNITS):
        k = n + 2 * j
        pj = PROBE_J[un]
        pu = KEY[un]
        s_ = X.spec(pu)
        u = collections.OrderedDict(index=[k, k + 1], probe_index=[2 * pj, 2 * pj + 1], probe_key=pu)
        p = os.path.join(rdir, 'out', OUTNAME[un])
        dd = open(p, 'rb').read()
        u['object'] = [p, shab(dd)]
        pd = open(os.path.join(prdir, 'out', probe_out(un)), 'rb').read()
        p4 = open(os.path.join(p4dir, 'out', X.out(N.P04, pu)), 'rb').read()
        u['logs_equal_probe'] = VA.log(logd, k) == VA.log(plog, 2 * pj) and VA.log(logd, k + 1) == VA.log(plog, 2 * pj + 1)
        u['stderr_empty'] = VA.log(logd, k)[0] == b'' and VA.log(logd, k + 1)[0] == b''
        u['cmd_status'] = [status[k][1], status[k + 1][1]] if chk['status'] else None
        ob = macho_obj.parse(dd)
        pob = macho_obj.parse(pd)
        p4ob = macho_obj.parse(p4)
        u['code_equal_probe'] = CKD.obj_view(ob, dd)[0] == CKD.obj_view(pob, pd)[0]
        u['code_equal_p04'] = CKD.obj_view(ob, dd)[0] == CKD.obj_view(p4ob, p4)[0]
        sa, sb = CKP.stab_list(ob), CKP.stab_list(pob)
        u['stabs'] = [len(sa), len(sb)]
        u['stab_differences'] = [[list(x), list(y)] for x, y in zip(sa, sb) if x != y][:10]
        u['file_equal_probe'] = dd == pd
        u['file_equal_p04'] = dd == p4
        u['sections'] = [[s['segname'], s['sectname'], s['size'], s.get('nreloc')] for s in ob['sections']]
        syms = obj_symbols(ob)
        u['commons'] = sorted([x[0], x[4]] for x in syms if x[1] == 'COMMON')
        tg = FBM.reloc_targets(ob, dd)
        u['targets_outside'] = [list(t) for t in tg if not t[5]][:20]
        gt = X.gates(ob, syms, pu, original_names, image_names, tg)
        u['gates'] = gt
        places = {kk: int(v, 16) for kk, v in X.want_places(pu).items()}
        sname = {x['index']: '%s,%s' % (x['segname'], x['sectname']) for x in ob['sections']}
        c = O.mod.compare(O.img, p, places, None, {'__TEXT,__text'})
        u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
        u['placements'] = {kk: (hex(x) if x is not None else None) for kk, x in c['placements'].items()}
        u['functions'] = [dict(names=x['names'], section=x['section'], range=x['object_range'], image_range=x['image_range'], verdict=x['verdict'],
                               bytes=x['byte_differences'], refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified']),
                               data_sections={sname[kk]: v for kk, v in sorted(x['data_sections'].items())}) for x in c['functions']]
        ds = [x for x in ob['sections'] if (x['segname'], x['sectname']) == ('__DATA', '__data')]
        l1d = (c.get('sections') or {}).get('__DATA,__data')
        u['data'] = X.data_check(pu, dd[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if len(ds) == 1 else None,
                                 ds[0]['relocs'] if len(ds) == 1 else [], O.img.read(s_['data']['addr'], s_['data']['orig']), l1d)
        dep_ok = S['run_ok'] and chk['status'] and status[k][1] == '0'
        compiled = S['run_ok'] and chk['status'] and status[k + 1][1] == '0' and os.path.isfile(p)
        u.update(X.judge(pu, S['run_ok'], dep_ok, compiled, gt, u['l1'], u['placements'], u['functions'], S['global_ok'], u['data']['ok'],
                         u['stderr_empty']))
        u['names'] = [nm for nm, a, sz in s_['funcs'] if nm not in s_['local_text']]
        u['unnamed'] = [dict(address=hex(a), size=sz, provisional_name=nm) for nm, a, sz in s_['funcs'] if nm in s_['local_text']]
        u['ok'] = unit_ok(un, u)
        units[un] = u
    S['units'] = units
    S['units_ok'] = all(units[un]['ok'] for un, k in UNITS)
    # documents (own rows and sentence only) and the evidence note
    prov = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l]
    S['provenance_ok'] = all(provenance_ok(prov, OVL[u], sha(OVL[u])) for u, k in UNITS)
    md = open('07_kernel/MODIFICATIONS.md', encoding='utf-8').read().split('\n')
    mr = {u: [l for l in md if '`v183.34/sparc/%s`' % REL[u] in l] for u, k in UNITS}
    S['modifications_ok'] = all(len(mr[u]) == 1 and mr[u][0].startswith('| 2026-12-12 | ') and 'plan 1005 (D342, D343)' in mr[u][0] for u, k in UNITS)
    S['readme_ok'] = readme_sentence_ok(open(README, encoding='utf-8').read().split('\n'), open(README_BEFORE, encoding='utf-8').read().split('\n'))
    S['decision_ok'] = decision_ok(open('02_plan/DECISIONS.md', encoding='utf-8').read().split('\n'))
    note = open(NOTE, encoding='ascii').read()
    S['note_ok'] = (all(note.count(sha(OVL[u])) == 1 for u, k in UNITS) and note.count(REC) == 1 and note.count(RECN01[0]) == 1
                    and note.count(REC1004[0]) == 1 and not any(w in ovl[u] for u, k in UNITS for w in (b'Copyright', b'APPLE_LICENSE')))
    S['accepted'] = accept(S)
    before = json.load(open(REC1003[0]))['summary']['m4_ledger']
    assert (before['accepted'], before['by_grade']) == LEDGER_BEFORE
    om = [nm for un, k in UNITS for nm in units[un]['names']]
    assert len(om) == 14 and len(set(om)) == 14
    added = collections.OrderedDict((nm, 'OBJECT_MATCH' if S['accepted'] else 'not accepted') for nm in om)
    acc, bg = ledger(LEDGER_BEFORE, om, S['accepted'])
    unnamed = [x for un, k in UNITS for x in units[un]['unnamed']]
    assert len(unnamed) == 2
    S['m4_ledger'] = dict(added=added, before_accepted=before['accepted'], before_by_grade=before['by_grade'],
                          note=before['note'] + '; plan 1005: fillsysinfo 8 and fpu 6 (OBJECT_MATCH; the unnamed statics 0xf00981d0 and 0xf0098348 '
                                                'by address) (D342, D343)',
                          unnamed=unnamed, accepted=acc, by_grade=bg)
    here = os.path.dirname(os.path.abspath(__file__))
    files = list(OVL.values()) + list(N.SRC.values()) + list(N.P04_SRC.values()) + \
        [BASE_CMD[0], STAGE + '.manifest.json', STAGE_1003 + '.manifest.json', GATES, GATES1003, REC1003[0], REC1004[0], RECN01[0],
         os.path.join('08_build/runs/tools', N.RID + '.cmd'), os.path.join('08_build/runs/tools', X.rid(N.P04) + '.cmd'), FP_BASE, NOTE] + \
        [os.path.join(prdir, 'out', probe_out(u)) for u, k in UNITS] + [os.path.join(p4dir, 'out', X.out(N.P04, KEY[u])) for u, k in UNITS] + list(FP1005) + \
        [os.path.join('08_build/runs/tools', RUN + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'input.expected'),
         os.path.join(rdir, 'output.manifest'), README_BEFORE]
    files = list(collections.OrderedDict.fromkeys(files))
    json.dump(dict(plan=1005, decisions=['D342', 'D343'], run=RUN, stage=STAGE, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={nm: sha(os.path.join(here, nm)) for nm in ('m4_sparc_fsadopt.py', 'm4_sparc_fsn.py', 'm4_sparc_fsm.py', 'm4_sparc_ccadopt.py',
                                                                    'm4_sparc_ppadopt.py', 'stage_sparc.py', 'm4_sparc_fbm.py', 'm4_sparc_mdc.py',
                                                                    'm4_sparc_ksadopt.py', 'm4_sparc_c3adopt.py', 'm4_sparc_maadopt.py', 'm4_sparc_ckd.py',
                                                                    'm4_sparc_ckp.py', 'm4_sparc_sccs.py', 'm5_sparc_vuadopt.py', 'm5_sparc_vmkern.py',
                                                                    'm5_sparc_vmunix.py', 'm3_sparc_wide.py', 'm5_sparc_probe.py', 'l1_sparc.py',
                                                                    'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); 07 main tree unchanged; the file division FM_P is the user choice (D343): plan '
                          '1004 found FM_P and the joined S1 both matching, so the original file boundary is not decided; both files are written '
                          'from the original bytes (D024, D237; no reference text); fillsysinfo.c is named after its sccsid string, fpu.c is '
                          'provisional; the structure, field, static and variable names and the two unnamed statics map_tree and map_dev are '
                          'provisional; the 95 B of __data before 0xf0112910 and the undefined names are not defined here; the link order is left '
                          'to the link',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict({k: S[k] for k in ACCEPT_KEYS}, accepted=S['accepted'], cohort=S['cohort'],
                          units={un: dict(cmd_status=u['cmd_status'], status=u['status'], code_equal_probe=u['code_equal_probe'],
                                          code_equal_p04=u['code_equal_p04'], file_equal_probe=u['file_equal_probe'], stabs=u['stabs'],
                                          logs_equal_probe=u['logs_equal_probe'], l1=u['l1'], data=u['data'], commons=u['commons'], ok=u['ok'])
                                 for un, u in units.items()},
                          m4=dict(accepted=S['m4_ledger']['accepted'], by_grade=S['m4_ledger']['by_grade'])),
                     indent=1, ensure_ascii=False))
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
