#!/usr/bin/env python3
"""m4_sparc_pcadopt.py -- plan 1009 (D345, D346, D347): the new SPARC overlay file 07_kernel/v183.34/sparc/src/machdep/sparc/pcb.c (= the
plan 1009 n01 text byte for byte: the plan 1007 p06 unit text pcb.c with changed comments; written from the original bytes, no reference
text) (stage_sparc.py --plan 1009).  Run m3p1009-cc recompiles from m3p1009-stage the 278 objects of the plan 1005 run m3p1005-cc (output
prefix V1005__ -> V1009__ only) and then the two n01 lines (RUN 0-1 of m4p1009-sparc-n01: the -M line unchanged, its source already being
the adoption path, and the compile line with only its output renamed, N1009n01__B__pcb.o -> V1009__S4_047__pcb.o).  The 278 objects must be
file-identical to m3p1005-cc with equal status and logs (commands 0-553), and the set of objects with a non-empty __bss (prefix removed)
must be the same in both runs (36; folded into cohort_ok; the new object has no __bss).  The 07 file must be the n01 text.  The new object
(commands 554, 555) must have the code view of the n01 probe object and of the plan 1007 p06 probe object (m4_sparc_ckd.obj_view(...)[0];
file and debug-entry equality recorded only), the n01 logs 0 and 1 byte for byte with empty stderr, statuses 0, exactly the external
COMMON _pcb_zone (value 8; the §1003 fault_copy form), and the plan 1007 judgement (m4_sparc_pcbm original_ok(O) once; gates,
want_places, data_check with the L1 __data section, L1 with the pinned places, judge): 'supported' -> OBJECT_MATCH.  The M4 ledger adds
the 24 pcb functions as OBJECT_MATCH to the plan 1005 totals only when every acceptance key holds; compare exits 1 after writing the record
when not accepted.  compare runs only on a collected run (plan 1009.4).  SPARC only, compile only; earlier tools are used, not changed.
Written on m4_sparc_fsadopt.py (plan 1005) for one unit with the COMMON condition and the three decisions; the difference is kept in
scratch/p1009/pcadopt-vs-fsadopt.diff.
  python3 10_tools/reconstruction/m4_sparc_pcadopt.py cmd | compare RECORD.json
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
import m4_sparc_fsadopt as FSA
import m4_sparc_pcbm as X
import m4_sparc_pcn as N
from m5_sparc_vmkern import obj_symbols

RUN, STAGE = 'm3p1009-cc', '08_build/runs/tools/m3p1009-stage'
PREFIX = 'V1009__'
BASE_RUN, BASE_PREFIX = 'm3p1005-cc', 'V1005__'
BASE_CMD = ('08_build/runs/tools/m3p1005-cc.cmd', '781f5e99')
BASE_N = (554, 278)
BASE_LAST = 'V1005__S4_046__fpu.o'
UNIT, UKEY = 'pcb', 'S4_047'
KEY = N.KEY                                                                  # the plan 1007 output key 'B'
OUTNAME = PREFIX + UKEY + '__' + UNIT + '.o'
REL = X.rel(UNIT)
OVL = '07_kernel/v183.34/sparc/' + REL
OVL_SHA = N.SRC_SHA
PROBE_OBJ = 'e932c3dd'                                                       # the n01 object (asserted against the n01 record)
P06_OBJ = N.P06_OBJ                                                          # the plan 1007 p06 object
N_BSS = 36                                                                   # objects of m3p1005-cc with a non-empty __bss
STAGE_1005 = '08_build/runs/tools/m3p1005-stage'
STAGE_1005_SHA = '345b3c2b950c24e7e9688af33b2d66010e5ce5d722a6a82b644930606bb6291c'
GATES, GATES1005 = '08_build/artifacts/m3p1009/gates/gates.json', '08_build/artifacts/m3p1005/gates/gates.json'
FP1009 = ('08_build/artifacts/m3p1009/tools-pre.txt', '08_build/artifacts/m3p1009/tools-post.txt')
FP_BASE = '08_build/artifacts/m4p1009/n01-tools-post.txt'
REC1005 = ('09_validation/reconstruction/m4-sparc-fs-adopt-20261212.json', '5b232208')
REC1007 = N.REC1007
REC1008 = ('09_validation/reconstruction/m4-sparc-pcd-1008-20261213.json', 'a95cd957')
RECN01 = ('09_validation/reconstruction/m4-sparc-pcn-1009-20261218.json', 'a7c83be8')
REC = '09_validation/reconstruction/m4-sparc-pc-adopt-20261218.json'
NOTE = '06_reconstruction/evidence/sparc-pcb.md'
README = '07_kernel/v183.34/README.md'
README_BEFORE = 'scratch/p1009/README.md.before1009'
ACCEPT_KEYS = FSA.ACCEPT_KEYS
TOK70 = tuple(FSA.TOK67) + tuple(FSA.NEW3)
NEW2 = ('`sparc/%s`' % REL, '`--plan 1009`')
COMMONS_WANT = N.COMMONS_WANT
LEDGER_BEFORE = (528, {'OBJECT_MATCH': 467, 'CODE_BSS_INFERRED': 61})


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def shab(b):
    return hashlib.sha256(b).hexdigest()


# ---- pure parts (tested by test_m4_sparc_pcadopt.py) ----
def probe_out():
    return N.out()


def adopt_lines(base_text, p_runs, p_exps):
    """the m3p1009-cc RUN and EXPECT lines: the m3p1005-cc lines (V1005__ -> V1009__) and then the two n01 lines (-M unchanged, compile
    output renamed only) with their EXPECT line."""
    Ls = base_text.split('\n')
    assert Ls[0].startswith('# ') and sum(1 for l in Ls if l.startswith('#')) == 1 and all(l.startswith(('RUN ', 'EXPECT ', '# ')) or l == '' for l in Ls)
    br, be = [l for l in Ls if l.startswith('RUN ')], [l for l in Ls if l.startswith('EXPECT ')]
    assert (len(br), len(be)) == BASE_N
    assert br[-1].endswith(' -o stage/' + BASE_LAST) and be[-1] == 'EXPECT ' + BASE_LAST
    assert len(p_runs) == 2 and p_exps == ['EXPECT ' + probe_out()]
    r = MAA.rename(br, BASE_PREFIX, PREFIX, sum(1 for l in br if '-o' in l.split()), 0)
    e = MAA.rename(be, BASE_PREFIX, PREFIX, 0, len(be))
    dep, comp = p_runs
    a, b = dep.split(), comp.split()
    assert a[-2:] == ['-M', 'src/' + REL] and b[b.index('-c') + 1] == 'src/' + REL and b[-2:] == ['-o', 'stage/' + probe_out()]
    nb = list(b)
    nb[-1] = 'stage/' + OUTNAME
    assert [i for i in range(len(b)) if b[i] != nb[i]] == [len(b) - 1]
    r += [dep, ' '.join(nb)]
    e.append('EXPECT ' + OUTNAME)
    assert len(r) == BASE_N[0] + 2 and len(e) == BASE_N[1] + 1 and len(set(e)) == len(e)
    assert sum(l.count(BASE_PREFIX) for l in r + e) == 0 and sum(l.count('N1009') + l.count('P1007') for l in r + e) == 0
    return r, e


def accept(S):
    return bool(all(S.get(k) is True for k in ACCEPT_KEYS))


def bss_sets_ok(base_nonempty, new_nonempty, new_units_nonempty):
    """the normalised names of the objects with a non-empty __bss: the same N_BSS names in the base and the adoption run; the new unit has none."""
    return bool(len(base_nonempty) == N_BSS and sorted(base_nonempty) == sorted(new_nonempty) and len(set(base_nonempty)) == N_BSS
                and new_units_nonempty == [])


def unit_ok(u):
    """pcbm 'supported' (supported True); the code view of the n01 and of the p06 probe object, the n01 logs byte for byte with empty stderr,
    statuses 0, the data check true, exactly the external COMMON _pcb_zone (value 8)."""
    return bool(u.get('status') == 'supported' and u.get('supported') is True and u.get('code_equal_probe') is True
                and u.get('code_equal_p06') is True and u.get('logs_equal_probe') is True and u.get('stderr_empty') is True
                and u.get('cmd_status') == ['0', '0'] and (u.get('data') or {}).get('ok') is True and u.get('commons') == COMMONS_WANT
                and u.get('commons_external') is True)


def ledger(before, om_names, ok):
    """the M4 ledger after plan 1009: the plan 1005 totals (accepted, by_grade) plus om_names as OBJECT_MATCH; (None, None) if not accepted."""
    return PPA.ledger(before, om_names, [], ok)


def readme_sentence_ok(lines, before):
    """61 split entries; entry 46 = its plan 1009 backup entry followed by the plan 1009 sentence; the other entries unchanged; the 70 earlier
    tokens once each; the new path and --plan 1009 once each, in the new tail."""
    if len(lines) != 61 or len(before) != 61 or lines[:45] != before[:45] or lines[46:] != before[46:] or not lines[45].startswith(before[45]):
        return False
    tail = lines[45][len(before[45]):]
    cnt = lambda s: sum(l.count(s) for l in lines)
    return tail.startswith(' pcb 조각(') and all(cnt(t) == 1 for t in TOK70) and all(cnt(t) == 1 and t in tail for t in NEW2)


def decision_ok(lines):
    return bool(all(sum(1 for l in lines if l.startswith('| %s | 사용자 확정 |' % x)) == 1 for x in ('D345', 'D346', 'D347'))
                and any(l.startswith('| D345 | 사용자 확정 |') and '사용자 답 "가장 안전하고 확실한 방법으로 다음 작업을 진행합니다' in l for l in lines)
                and any(l.startswith('| D346 | 사용자 확정 |') and '사용자 답 "1 로 진행합니다.' in l for l in lines)
                and any(l.startswith('| D347 | 사용자 확정 |') and '사용자 답 "다음작업을 신중하게 진행합니다."' in l for l in lines))


def provenance_ok(rows, path, file_sha):
    pr = [r for r in rows if r[0] == path]
    return bool(len(pr) == 1 and len(pr[0]) == 7 and pr[0][1] == 'authored' and pr[0][5].endswith('file SHA-256 ' + file_sha)
                and pr[0][6].split('; ') == [REC1007[0], REC1008[0], RECN01[0], REC, NOTE] and 'APSL' not in pr[0][4]
                and 'plan 1009 (D345, D346, D347)' in pr[0][5])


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
        f.write('# plan 1009 (D345, D346, D347): the plan 1005 m3p1005-cc lines (278 objects; output prefix renamed only) and then the plan 1009 '
                'n01 pcb.c -M and compile lines (output renamed only), from m3p1009-stage\n')
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def nonempty_bss(macho_obj, d, names):
    return FSA.nonempty_bss(macho_obj, d, names)


def cmd_compare(out):
    import macho_obj
    assert out.endswith('.json') and not os.path.exists(out), out
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    rn = json.load(open(RECN01[0]))
    r07 = json.load(open(REC1007[0]))
    r08 = json.load(open(REC1008[0]))
    n01 = open(N.SRC, 'rb').read()
    ovl = open(OVL, 'rb').read()
    S['overlay_ok'] = bool(shab(ovl).startswith(OVL_SHA) and shab(ovl) == shab(n01) == rn['summary']['unit']['source_sha256'] and ovl == n01
                           and not os.path.exists('07_kernel/' + REL) and not os.path.exists('07_kernel/v183.34/common/' + REL)
                           and not os.path.exists('07_kernel/v183.34/' + REL[4:]))
    fp = [open(x).read() for x in FP1009]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP_BASE).read() and sha(FP_BASE) == rn['inputs'][N.FP[1]]
    S['records_ok'] = bool(sha(REC1005[0]).startswith(REC1005[1]) and sha(REC1007[0]).startswith(REC1007[1]) and sha(REC1008[0]).startswith(REC1008[1])
                           and sha(RECN01[0]).startswith(RECN01[1]) and r07['plan'] == 1007 and r07['iteration'] == 'p' + N.P06
                           and r07['summary']['forms'] == {'P1': True} and r07['summary']['units'][UNIT]['status'] == 'supported' and r08['plan'] == 1008
                           and rn['plan'] == 1009 and rn['decision'] == ['D347'] and rn['iteration'] == N.NN and rn['summary']['supported_n01'] is True
                           and rn['summary']['global_ok'] is True and rn['summary']['run_ok'] is True and rn['summary']['status'] == 'supported'
                           and rn['summary']['unit']['ok'] is True and rn['summary']['unit']['probe_key'] == KEY)
    prdir = os.path.join('08_build/runs', N.RID)
    p6dir = os.path.join('08_build/runs', X.rid(N.P06))
    S['probe_object_ok'] = bool(sha(os.path.join(prdir, 'out', probe_out())).startswith(PROBE_OBJ)
                                and sha(os.path.join(prdir, 'out', probe_out())) == rn['summary']['unit']['object'][1]
                                and sha(os.path.join(p6dir, 'out', X.out(N.P06, UNIT))).startswith(P06_OBJ)
                                and sha(os.path.join(p6dir, 'out', X.out(N.P06, UNIT))) == r07['summary']['units'][UNIT]['object'][1])
    S['original_ok'] = X.original_ok(O)
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'overlay_ok', 'fingerprints_ok', 'records_ok', 'probe_object_ok', 'original_ok'))
    # stage and gates
    m = json.load(open(STAGE + '.manifest.json'))
    b = {e[0]: e for e in json.load(open(STAGE_1005 + '.manifest.json'))['files']}
    f = {e[0]: e for e in m['files']}
    S['stage'] = dict(plan=m['plan'], base=m['base'], test_stage=m['test_stage'], files=len(m['files']), replaced=len(m['replaced']), added=len(m['added']),
                      precheck=[x['check'] for x in m['precheck']], precheck_ok=len(m['precheck']) == 3 and all(x['ok'] for x in m['precheck']),
                      differ_from_1005=sorted(k for k in f if k in b and f[k][2] != b[k][2]), new_paths=sorted(set(f) - set(b)), gone=sorted(set(b) - set(f)),
                      manifest_sha256=sha(STAGE + '.manifest.json'))
    S['stage_ok'] = (m['plan'] == 1009 and m['base'] == C3A.STAGE_809 and m['base_manifest_sha256'] == C3A.STAGE_809_SHA == sha(C3A.STAGE_809 + '.manifest.json')
                     and m['overlays'] == ['07_kernel/v183.34/common', '07_kernel/v183.34/sparc'] and m['test_stage'] == STAGE_1005
                     and m['test_stage_manifest_sha256'] == STAGE_1005_SHA == sha(STAGE_1005 + '.manifest.json')
                     and (len(m['replaced']), len(m['added'])) == (73, 49) and len(m['files']) == 931 and m['added'].count(REL) == 1
                     and S['stage']['precheck_ok'] and f[REL] == [REL, OVL, sha(OVL)]
                     and S['stage']['differ_from_1005'] == [] and S['stage']['new_paths'] == [REL]
                     and S['stage']['gone'] == [] and P.walk(STAGE) == {e[0]: e[2] for e in m['files']})
    g = json.load(open(GATES))
    g1005 = json.load(open(GATES1005))['gates']
    S['gates'] = {k: v['ok'] for k, v in g['gates'].items()}
    S['gates_ok'] = (g['plan'] == 1009 and set(g['gates']) == set(g1005) | {'sparc1005'} and 'sparc1005' not in g1005 and len(g['gates']) == 87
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
    # the 278 objects and commands 0-553 against m3p1005-cc; the non-empty __bss sets
    bdir = os.path.join('08_build/runs', BASE_RUN)
    bnames = [l.split()[1] for l in open(BASE_CMD[0]).read().split('\n') if l.startswith('EXPECT ')]
    nb = len(bnames)
    keys = [x[len(PREFIX):] for x in names[:nb]]
    S['cohort_keys_ok'] = keys == [x[len(BASE_PREFIX):] for x in bnames] and nb == BASE_N[1] and names[nb:] == [OUTNAME]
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
    # the unit
    plog = os.path.join(prdir, 'out', '_log')
    original_names = {y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT'}
    image_names = {y['name'] for y in O.img.o['symbols'] if not y['stab']}
    k = n
    s_ = X.spec(UNIT)
    u = collections.OrderedDict(index=[k, k + 1], probe_index=[0, 1], probe_key=KEY)
    p = os.path.join(rdir, 'out', OUTNAME)
    dd = open(p, 'rb').read()
    u['object'] = [p, shab(dd)]
    pd = open(os.path.join(prdir, 'out', probe_out()), 'rb').read()
    p6 = open(os.path.join(p6dir, 'out', X.out(N.P06, UNIT)), 'rb').read()
    u['logs_equal_probe'] = VA.log(logd, k) == VA.log(plog, 0) and VA.log(logd, k + 1) == VA.log(plog, 1)
    u['stderr_empty'] = VA.log(logd, k)[0] == b'' and VA.log(logd, k + 1)[0] == b''
    u['cmd_status'] = [status[k][1], status[k + 1][1]] if chk['status'] else None
    ob = macho_obj.parse(dd)
    pob = macho_obj.parse(pd)
    p6ob = macho_obj.parse(p6)
    u['code_equal_probe'] = CKD.obj_view(ob, dd)[0] == CKD.obj_view(pob, pd)[0]
    u['code_equal_p06'] = CKD.obj_view(ob, dd)[0] == CKD.obj_view(p6ob, p6)[0]
    sa, sb = CKP.stab_list(ob), CKP.stab_list(pob)
    u['stabs'] = [len(sa), len(sb)]
    u['stab_differences'] = [[list(x), list(y)] for x, y in zip(sa, sb) if x != y][:10]
    u['file_equal_probe'] = dd == pd
    u['file_equal_p06'] = dd == p6
    u['sections'] = [[s['segname'], s['sectname'], s['size'], s.get('nreloc')] for s in ob['sections']]
    syms = obj_symbols(ob)
    u['commons'] = sorted([x[0], x[4]] for x in syms if x[1] == 'COMMON')
    u['commons_external'] = all(x[3] is True for x in syms if x[1] == 'COMMON')
    tg = FBM.reloc_targets(ob, dd)
    u['targets_outside'] = [list(t) for t in tg if not t[5]][:20]
    gt = X.gates(ob, syms, UNIT, original_names, image_names, tg)
    u['gates'] = gt
    places = {kk: int(v, 16) for kk, v in X.want_places(UNIT).items()}
    sname = {x['index']: '%s,%s' % (x['segname'], x['sectname']) for x in ob['sections']}
    c = O.mod.compare(O.img, p, places, None, {'__TEXT,__text'})
    u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    u['placements'] = {kk: (hex(x) if x is not None else None) for kk, x in c['placements'].items()}
    u['functions'] = [dict(names=x['names'], section=x['section'], range=x['object_range'], image_range=x['image_range'], verdict=x['verdict'],
                           bytes=x['byte_differences'], refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified']),
                           data_sections={sname[kk]: v for kk, v in sorted(x['data_sections'].items())}) for x in c['functions']]
    ds = [x for x in ob['sections'] if (x['segname'], x['sectname']) == ('__DATA', '__data')]
    l1d = (c.get('sections') or {}).get('__DATA,__data')
    u['data'] = X.data_check(UNIT, dd[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if len(ds) == 1 else None,
                             ds[0]['relocs'] if len(ds) == 1 else [], O.img.read(s_['data']['addr'], s_['data']['orig']), l1d)
    dep_ok = S['run_ok'] and chk['status'] and status[k][1] == '0'
    compiled = S['run_ok'] and chk['status'] and status[k + 1][1] == '0' and os.path.isfile(p)
    u.update(X.judge(UNIT, S['run_ok'], dep_ok, compiled, gt, u['l1'], u['placements'], u['functions'], S['global_ok'], u['data']['ok'],
                     u['stderr_empty']))
    u['names'] = [nm for nm, a, sz in s_['funcs'] if nm not in s_['local_text']]
    u['unnamed'] = [dict(address=hex(a), size=sz, provisional_name=nm) for nm, a, sz in s_['funcs'] if nm in s_['local_text']]
    u['ok'] = unit_ok(u)
    S['units'] = {UNIT: u}
    S['units_ok'] = u['ok']
    # documents (own row and sentence only) and the evidence note
    prov = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l]
    S['provenance_ok'] = provenance_ok(prov, OVL, sha(OVL))
    md = open('07_kernel/MODIFICATIONS.md', encoding='utf-8').read().split('\n')
    mr = [l for l in md if '`v183.34/sparc/%s`' % REL in l]
    S['modifications_ok'] = len(mr) == 1 and mr[0].startswith('| 2026-12-18 | ') and 'plan 1009 (D345, D346, D347)' in mr[0]
    S['readme_ok'] = readme_sentence_ok(open(README, encoding='utf-8').read().split('\n'), open(README_BEFORE, encoding='utf-8').read().split('\n'))
    S['decision_ok'] = decision_ok(open('02_plan/DECISIONS.md', encoding='utf-8').read().split('\n'))
    note = open(NOTE, encoding='ascii').read()
    S['note_ok'] = (note.count(sha(OVL)) == 1 and note.count(REC) == 1 and note.count(RECN01[0]) == 1 and note.count(REC1007[0]) == 1
                    and note.count(REC1008[0]) == 1 and not any(w in ovl for w in (b'Copyright', b'APPLE_LICENSE')))
    S['accepted'] = accept(S)
    before = json.load(open(REC1005[0]))['summary']['m4_ledger']
    assert (before['accepted'], before['by_grade']) == LEDGER_BEFORE
    om = list(u['names'])
    assert len(om) == 24 and len(set(om)) == 24 and u['unnamed'] == []
    added = collections.OrderedDict((nm, 'OBJECT_MATCH' if S['accepted'] else 'not accepted') for nm in om)
    acc, bg = ledger(LEDGER_BEFORE, om, S['accepted'])
    S['m4_ledger'] = dict(added=added, before_accepted=before['accepted'], before_by_grade=before['by_grade'],
                          note=before['note'] + '; plan 1009: pcb 24 (OBJECT_MATCH; COMMON _pcb_zone) (D345, D346, D347)',
                          accepted=acc, by_grade=bg)
    here = os.path.dirname(os.path.abspath(__file__))
    files = [OVL, N.SRC, N.P06_SRC, BASE_CMD[0], STAGE + '.manifest.json', STAGE_1005 + '.manifest.json', GATES, GATES1005, REC1005[0], REC1007[0],
             REC1008[0], RECN01[0], os.path.join('08_build/runs/tools', N.RID + '.cmd'), os.path.join('08_build/runs/tools', X.rid(N.P06) + '.cmd'),
             FP_BASE, NOTE, os.path.join(prdir, 'out', probe_out()), os.path.join(p6dir, 'out', X.out(N.P06, UNIT))] + list(FP1009) + \
        [os.path.join('08_build/runs/tools', RUN + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'input.expected'),
         os.path.join(rdir, 'output.manifest'), README_BEFORE]
    files = list(collections.OrderedDict.fromkeys(files))
    json.dump(dict(plan=1009, decisions=['D345', 'D346', 'D347'], run=RUN, stage=STAGE, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={nm: sha(os.path.join(here, nm)) for nm in ('m4_sparc_pcadopt.py', 'm4_sparc_pcn.py', 'm4_sparc_pcbm.py', 'm4_sparc_fsadopt.py',
                                                                    'm4_sparc_ppadopt.py', 'stage_sparc.py', 'm4_sparc_fbm.py', 'm4_sparc_mdc.py',
                                                                    'm4_sparc_ksadopt.py', 'm4_sparc_c3adopt.py', 'm4_sparc_maadopt.py', 'm4_sparc_ckd.py',
                                                                    'm4_sparc_ckp.py', 'm4_sparc_sccs.py', 'm5_sparc_vuadopt.py', 'm5_sparc_vmkern.py',
                                                                    'm5_sparc_vmunix.py', 'm3_sparc_wide.py', 'm5_sparc_probe.py', 'l1_sparc.py',
                                                                    'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); 07 main tree unchanged; one file pcb.c is the probed form (P1) and the '
                          'original file division is not decided; written from the original bytes (D024, D237; no reference text); where the '
                          'original had volatile (the two casts in set_thread_state) is not decided by the bytes (plan 1008); pcb_zone as a '
                          'tentative definition (COMMON) is the choice of this text, extern or definition is decided by the link; the file, '
                          'structure, field, macro and variable names are provisional',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict({kk: S[kk] for kk in ACCEPT_KEYS}, accepted=S['accepted'], cohort=S['cohort'],
                          unit=dict(cmd_status=u['cmd_status'], status=u['status'], code_equal_probe=u['code_equal_probe'],
                                    code_equal_p06=u['code_equal_p06'], file_equal_probe=u['file_equal_probe'], stabs=u['stabs'],
                                    logs_equal_probe=u['logs_equal_probe'], l1=u['l1'], data=u['data'], commons=u['commons'],
                                    commons_external=u['commons_external'], ok=u['ok']),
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
