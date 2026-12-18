#!/usr/bin/env python3
"""m4_sparc_tradopt.py -- plan 1018 (D349, D355, D356): the new SPARC overlay file 07_kernel/v183.34/sparc/src/machdep/sparc/trap.c (= the
plan 1018 n01 text byte for byte: the plan 1011 p06 unit text trap.c, form T1, with the Darwin APSL, NeXT 1992 and NeXTMach notices and a
SPARC comment) (stage_sparc.py --plan 1018).  Run m3p1018-cc recompiles from m3p1018-stage the 279 objects of the plan 1009 run m3p1009-cc
(output prefix V1009__ -> V1018__ only) and then the two n01 lines (RUN 0-1 of m4p1018-sparc-n01: the -M line unchanged and the compile
line with only its output renamed, N1018n01__TR__trap.o -> V1018__S4_048__trap.o).  The 279 objects must be file-identical to m3p1009-cc
with equal status and logs (commands 0-555), and the set of objects with a non-empty __bss (prefix removed) must be the same in both runs
(36; folded into cohort_ok; the new object has no __bss).  The 07 file must be the n01 text and hold the three notices byte for byte.  The
new object (commands 556, 557) must have the code view of the n01 probe object and of the plan 1011 p06 probe object
(m4_sparc_ckd.obj_view(...)[0]; file and debug-entry equality recorded only), the n01 logs 0 and 1 byte for byte with empty stderr, statuses
0, exactly the external COMMON _master_cpu (value 8), and the plan 1011 judgement (m4_sparc_trm original_ok(O) once; gates with the 46
jump-table words, want_places, data_check with the 48 pointer words and the L1 __data section, L1 with the pinned places, judge):
'supported' -> OBJECT_MATCH.  The M4 ledger adds the 18 named trap functions as OBJECT_MATCH to the plan 1009 totals only when every
acceptance key holds (the three unnamed statics are listed by address); compare exits 1 after writing the record when not accepted.
compare runs only on a collected run (plan 1018.4).  SPARC only, compile only; earlier tools are used, not changed.  Written on
m4_sparc_pcadopt.py (plan 1009); the difference is kept in scratch/p1018/tradopt-vs-pcadopt.diff.
  python3 10_tools/reconstruction/m4_sparc_tradopt.py cmd | compare RECORD.json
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
import m4_sparc_pcadopt as PCA
import m4_sparc_trm as X
import m4_sparc_trn as N
from m5_sparc_vmkern import obj_symbols

RUN, STAGE = 'm3p1018-cc', '08_build/runs/tools/m3p1018-stage'
PREFIX = 'V1018__'
BASE_RUN, BASE_PREFIX = 'm3p1009-cc', 'V1009__'
BASE_CMD = ('08_build/runs/tools/m3p1009-cc.cmd', 'fbefdaef')
BASE_N = (556, 279)
BASE_LAST = 'V1009__S4_047__pcb.o'
UNIT, UKEY = 'trap', 'S4_048'
KEY = N.KEY                                                                  # the plan 1011 output key 'TR'
OUTNAME = PREFIX + UKEY + '__' + UNIT + '.o'
REL = X.rel(UNIT)
OVL = '07_kernel/v183.34/sparc/' + REL
OVL_SHA = N.SRC_SHA
PROBE_OBJ = '728c60fc'                                                       # the n01 object (asserted against the n01 record)
P06_OBJ = N.P06_OBJ                                                          # the plan 1011 p06 object
N_BSS = 36                                                                   # objects of m3p1009-cc with a non-empty __bss
STAGE_1009 = '08_build/runs/tools/m3p1009-stage'
STAGE_1009_SHA = X.BASE_SHA
GATES, GATES1009 = '08_build/artifacts/m3p1018/gates/gates.json', '08_build/artifacts/m3p1009/gates/gates.json'
FP1018 = ('08_build/artifacts/m3p1018/tools-pre.txt', '08_build/artifacts/m3p1018/tools-post.txt')
FP_BASE = '08_build/artifacts/m4p1018/n01-tools-post.txt'
REC1009 = X.REC1009
REC1011 = N.REC1011
CMP06 = N.CMP06
REC1012 = ('09_validation/reconstruction/m4-sparc-trd-1012-20261218.json', '5e195b41')
RECN01 = ('09_validation/reconstruction/m4-sparc-trn-1018-20261218.json', 'a46f654d')
REC = '09_validation/reconstruction/m4-sparc-tr-adopt-20261218.json'
NOTE = '06_reconstruction/evidence/sparc-trap.md'
README = '07_kernel/v183.34/README.md'
README_BEFORE = 'scratch/p1018/README.md.before1018'
DARWIN = ('01_resources/upstream/darwin01/kernel/machdep/i386/trap.c', '01_resources/upstream/nextmach/mk-108.1/next/trap.c')    # the notices' sources
ACCEPT_KEYS = FSA.ACCEPT_KEYS
TOK72 = tuple(PCA.TOK70) + tuple(PCA.NEW2)
NEW2 = ('`sparc/%s`' % REL, '`--plan 1018`')
COMMONS_WANT = N.COMMONS_WANT
LEDGER_BEFORE = (552, {'OBJECT_MATCH': 491, 'CODE_BSS_INFERRED': 61})
CHANGE = 'plan 1018 (D349-D356)'


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def shab(b):
    return hashlib.sha256(b).hexdigest()


# ---- pure parts (tested by test_m4_sparc_tradopt.py) ----
def probe_out():
    return N.out()


def adopt_lines(base_text, p_runs, p_exps):
    """the m3p1018-cc RUN and EXPECT lines: the m3p1009-cc lines (V1009__ -> V1018__) and then the two n01 lines (-M unchanged, compile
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
    assert sum(l.count(BASE_PREFIX) for l in r + e) == 0 and sum(l.count('N1018') + l.count('P1011') for l in r + e) == 0
    return r, e


def accept(S):
    return bool(all(S.get(k) is True for k in ACCEPT_KEYS))


def bss_sets_ok(base_nonempty, new_nonempty, new_units_nonempty):
    """the normalised names of the objects with a non-empty __bss: the same N_BSS names in the base and the adoption run; the new unit has none."""
    return bool(len(base_nonempty) == N_BSS and sorted(base_nonempty) == sorted(new_nonempty) and len(set(base_nonempty)) == N_BSS
                and new_units_nonempty == [])


def unit_ok(u):
    """trm 'supported' (supported True); the code view of the n01 and of the p06 probe object, the n01 logs byte for byte with empty stderr,
    statuses 0, the data check true, exactly the external COMMON _master_cpu (value 8)."""
    return bool(u.get('status') == 'supported' and u.get('supported') is True and u.get('code_equal_probe') is True
                and u.get('code_equal_p06') is True and u.get('logs_equal_probe') is True and u.get('stderr_empty') is True
                and u.get('cmd_status') == ['0', '0'] and (u.get('data') or {}).get('ok') is True and u.get('commons') == COMMONS_WANT
                and u.get('commons_external') is True)


def ledger(before, om_names, ok):
    """the M4 ledger after plan 1018: the plan 1009 totals (accepted, by_grade) plus om_names as OBJECT_MATCH; (None, None) if not accepted."""
    return PPA.ledger(before, om_names, [], ok)


def readme_sentence_ok(lines, before):
    """61 split entries; entry 46 = its plan 1018 backup entry followed by the plan 1018 sentence; the other entries unchanged; the 72 earlier
    tokens once each; the new path and --plan 1018 once each, in the new tail."""
    if len(lines) != 61 or len(before) != 61 or lines[:45] != before[:45] or lines[46:] != before[46:] or not lines[45].startswith(before[45]):
        return False
    tail = lines[45][len(before[45]):]
    cnt = lambda s: sum(l.count(s) for l in lines)
    return tail.startswith(' trap 조각(') and all(cnt(t) == 1 for t in TOK72) and all(cnt(t) == 1 and t in tail for t in NEW2)


def decision_ok(lines):
    return bool(all(sum(1 for l in lines if l.startswith('| %s | 사용자 확정 |' % x)) == 1 for x in ('D349', 'D355', 'D356'))
                and any(l.startswith('| D349 | 사용자 확정 |') and '"다음작업을 신중하게 진행합니다."' in l for l in lines)
                and all(any(l.startswith('| %s | 사용자 확정 |' % x) and '사용자 답 "1"' in l for l in lines) for x in ('D355', 'D356')))


def notices():
    """the notice blocks that the file must hold, read from the upstream files: the APSL notice (lines 1-23) and the NeXT 1992 notice
    (25-34) of the Darwin i386 trap.c, the copyright line of NeXTMach next/trap.c (line 2)."""
    dw = open(DARWIN[0], 'rb').read().split(b'\n')
    nx = open(DARWIN[1], 'rb').read().split(b'\n')
    return b'\n'.join(dw[:23]) + b'\n', b'\n'.join(dw[24:34]) + b'\n', nx[1] + b'\n'


def notices_ok(text, blocks):
    """the whole APSL block at the start of the file, the other two whole and once, and the Modified line."""
    apsl, next92, nmach = blocks
    return bool(apsl.startswith(b'/*\n * Copyright (c) 1999 Apple') and b'@APPLE_LICENSE_HEADER_END@' in apsl and b'1992 NeXT' in next92
                and b'1987, 1988 NeXT' in nmach and text.startswith(apsl) and text.count(apsl) == 1 and text.count(next92) == 1
                and text.count(nmach) == 1 and text.count(b'/* Modified 2026-12-18: see 07_kernel/MODIFICATIONS.md */\n') == 1)


def provenance_ok(rows, path, file_sha):
    pr = [r for r in rows if r[0] == path]
    return bool(len(pr) == 1 and len(pr[0]) == 7 and pr[0][1] == 'darwin01+nextmach+authored' and pr[0][5].endswith('file SHA-256 ' + file_sha)
                and pr[0][6].split('; ') == [REC1011[0], REC1012[0], RECN01[0], REC, NOTE] and 'APSL' in pr[0][4] and 'NeXTMach' in pr[0][4]
                and all(x in pr[0][3] for x in ('darwin01/kernel/machdep/i386/trap.c:1-23 (APSL notice)', '25-34', '590-611', '717-766',
                                                'mk-108.1/next/trap.c:2 (notice)', '925-945', '946-1013'))
                and CHANGE in pr[0][5])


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
        f.write('# plan 1018 (D349, D355, D356): the plan 1009 m3p1009-cc lines (279 objects; output prefix renamed only) and then the plan 1018 '
                'n01 trap.c -M and compile lines (output renamed only), from m3p1018-stage\n')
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
    r11 = json.load(open(REC1011[0]))
    c06 = json.load(open(CMP06[0]))
    r12 = json.load(open(REC1012[0]))
    n01 = open(N.SRC, 'rb').read()
    ovl = open(OVL, 'rb').read()
    S['overlay_ok'] = bool(shab(ovl).startswith(OVL_SHA) and shab(ovl) == shab(n01) == rn['summary']['unit']['source_sha256'] and ovl == n01
                           and not os.path.exists('07_kernel/' + REL) and not os.path.exists('07_kernel/v183.34/common/' + REL)
                           and not os.path.exists('07_kernel/v183.34/' + REL[4:]) and notices_ok(ovl, notices()))
    fp = [open(x).read() for x in FP1018]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP_BASE).read() and sha(FP_BASE) == rn['inputs'][N.FP[1]]
    cu = c06['summary']['units'][UNIT]
    S['records_ok'] = bool(all(sha(p_).startswith(h_) for p_, h_ in (REC1009, REC1011, CMP06, REC1012, RECN01))
                           and r11['plan'] == 1011 and r11['closed_by_plan'] == 1017 and r11['iterations']['p' + N.P06]['compare'] == [CMP06[0], sha(CMP06[0])]
                           and c06['plan'] == 1011 and c06['iteration'] == 'p' + N.P06 and c06['summary']['forms'] == {'T1': True, 'T2': True}
                           and cu['status'] == 'supported' and r12['plan'] == 1012
                           and rn['plan'] == 1018 and rn['decision'] == ['D356'] and rn['iteration'] == N.NN and rn['summary']['supported_n01'] is True
                           and rn['summary']['global_ok'] is True and rn['summary']['run_ok'] is True and rn['summary']['status'] == 'supported'
                           and rn['summary']['unit']['ok'] is True and rn['summary']['unit']['probe_key'] == KEY)
    prdir = os.path.join('08_build/runs', N.RID)
    p6dir = os.path.join('08_build/runs', X.rid(N.P06))
    S['probe_object_ok'] = bool(sha(os.path.join(prdir, 'out', probe_out())).startswith(PROBE_OBJ)
                                and sha(os.path.join(prdir, 'out', probe_out())) == rn['summary']['unit']['object'][1]
                                and sha(os.path.join(p6dir, 'out', X.out(N.P06, UNIT))).startswith(P06_OBJ)
                                and sha(os.path.join(p6dir, 'out', X.out(N.P06, UNIT))) == cu['object'][1])
    S['original_ok'] = X.original_ok(O)
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'overlay_ok', 'fingerprints_ok', 'records_ok', 'probe_object_ok', 'original_ok'))
    # stage and gates
    m = json.load(open(STAGE + '.manifest.json'))
    b = {e[0]: e for e in json.load(open(STAGE_1009 + '.manifest.json'))['files']}
    f = {e[0]: e for e in m['files']}
    S['stage'] = dict(plan=m['plan'], base=m['base'], test_stage=m['test_stage'], files=len(m['files']), replaced=len(m['replaced']), added=len(m['added']),
                      precheck=[x['check'] for x in m['precheck']], precheck_ok=len(m['precheck']) == 3 and all(x['ok'] for x in m['precheck']),
                      differ_from_1009=sorted(k for k in f if k in b and f[k][2] != b[k][2]), new_paths=sorted(set(f) - set(b)), gone=sorted(set(b) - set(f)),
                      manifest_sha256=sha(STAGE + '.manifest.json'))
    S['stage_ok'] = (m['plan'] == 1018 and m['base'] == C3A.STAGE_809 and m['base_manifest_sha256'] == C3A.STAGE_809_SHA == sha(C3A.STAGE_809 + '.manifest.json')
                     and m['overlays'] == ['07_kernel/v183.34/common', '07_kernel/v183.34/sparc'] and m['test_stage'] == STAGE_1009
                     and m['test_stage_manifest_sha256'] == STAGE_1009_SHA == sha(STAGE_1009 + '.manifest.json')
                     and (len(m['replaced']), len(m['added'])) == (73, 50) and len(m['files']) == 932 and m['added'].count(REL) == 1
                     and S['stage']['precheck_ok'] and f[REL] == [REL, OVL, sha(OVL)]
                     and S['stage']['differ_from_1009'] == [] and S['stage']['new_paths'] == [REL]
                     and S['stage']['gone'] == [] and P.walk(STAGE) == {e[0]: e[2] for e in m['files']})
    g = json.load(open(GATES))
    g1009 = json.load(open(GATES1009))['gates']
    S['gates'] = {k: v['ok'] for k, v in g['gates'].items()}
    S['gates_ok'] = (g['plan'] == 1018 and set(g['gates']) == set(g1009) | {'sparc1009'} and 'sparc1009' not in g1009 and len(g['gates']) == 88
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
    # the 279 objects and commands 0-555 against m3p1009-cc; the non-empty __bss sets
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
    S['modifications_ok'] = len(mr) == 1 and mr[0].startswith('| 2026-12-18 | ') and CHANGE in mr[0] and 'NeXTMach' in mr[0] and 'APSL' in mr[0]
    S['readme_ok'] = readme_sentence_ok(open(README, encoding='utf-8').read().split('\n'), open(README_BEFORE, encoding='utf-8').read().split('\n'))
    S['decision_ok'] = decision_ok(open('02_plan/DECISIONS.md', encoding='utf-8').read().split('\n'))
    note = open(NOTE, encoding='ascii').read()
    S['note_ok'] = bool(all(note.count(x) == 1 for x in (sha(OVL), REC, RECN01[0], REC1011[0], REC1012[0])) and 'was not exact' in note
                        and all(x in note for x in ('`check_for_ast`', '`mach_kernel_trap`', '`unix_syscall`')) and notices_ok(ovl, notices()))
    S['accepted'] = accept(S)
    before = json.load(open(REC1009[0]))['summary']['m4_ledger']
    assert (before['accepted'], before['by_grade']) == LEDGER_BEFORE
    om = list(u['names'])
    assert len(om) == 18 and len(set(om)) == 18 and [(x['address'], x['size']) for x in u['unnamed']] == [('0xf00a96f0', 108), ('0xf00a975c', 72), ('0xf00a9fdc', 132)]
    added = collections.OrderedDict((nm, 'OBJECT_MATCH' if S['accepted'] else 'not accepted') for nm in om)
    acc, bg = ledger(LEDGER_BEFORE, om, S['accepted'])
    S['m4_ledger'] = dict(added=added, before_accepted=before['accepted'], before_by_grade=before['by_grade'],
                          note=before['note'] + '; plan 1018: trap 18 (OBJECT_MATCH; COMMON _master_cpu; three unnamed statics by address) (D349, D355, D356)',
                          unnamed=u['unnamed'],
                          accepted=acc, by_grade=bg)
    here = os.path.dirname(os.path.abspath(__file__))
    files = [OVL, N.SRC, N.P06_SRC, BASE_CMD[0], STAGE + '.manifest.json', STAGE_1009 + '.manifest.json', GATES, GATES1009, REC1009[0], REC1011[0], CMP06[0],
             REC1012[0], RECN01[0], os.path.join('08_build/runs/tools', N.RID + '.cmd'), os.path.join('08_build/runs/tools', X.rid(N.P06) + '.cmd'),
             FP_BASE, NOTE, DARWIN[0], DARWIN[1], os.path.join(prdir, 'out', probe_out()), os.path.join(p6dir, 'out', X.out(N.P06, UNIT))] + list(FP1018) + \
        [os.path.join('08_build/runs/tools', RUN + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'input.expected'),
         os.path.join(rdir, 'output.manifest'), README_BEFORE, os.path.join(bdir, 'output.manifest'), os.path.join(p6dir, 'output.manifest')]
    files = list(collections.OrderedDict.fromkeys(files))
    json.dump(dict(plan=1018, decisions=['D349', 'D355', 'D356'], run=RUN, stage=STAGE, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={nm: sha(os.path.join(here, nm)) for nm in ('m4_sparc_tradopt.py', 'm4_sparc_trn.py', 'm4_sparc_trm.py', 'm4_sparc_pcadopt.py', 'm4_sparc_fsadopt.py',
                                                                    'm4_sparc_ppadopt.py', 'stage_sparc.py', 'm4_sparc_fbm.py', 'm4_sparc_mdc.py',
                                                                    'm4_sparc_ksadopt.py', 'm4_sparc_c3adopt.py', 'm4_sparc_maadopt.py', 'm4_sparc_ckd.py',
                                                                    'm4_sparc_ckp.py', 'm4_sparc_sccs.py', 'm5_sparc_vuadopt.py', 'm5_sparc_vmkern.py',
                                                                    'm5_sparc_vmunix.py', 'm3_sparc_wide.py', 'm5_sparc_probe.py', 'l1_sparc.py',
                                                                    'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); 07 main tree unchanged; one file trap.c (T1) is adopted, two files (T2) were '
                          'supported too, so the original file division is not decided; parts have the text of Darwin 0.1 machdep/i386/trap.c and '
                          'NeXTMach next/trap.c (notices kept), the rest is written from the original bytes; the text of simulate_unimp and fix_addr '
                          'around x is not decided (plan 1016); the structure, field, macro, variable and static function names are provisional',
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
