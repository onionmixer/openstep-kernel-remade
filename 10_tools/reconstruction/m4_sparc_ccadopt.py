#!/usr/bin/env python3
"""m4_sparc_ccadopt.py -- plan 1003 (D340, D341): the two new SPARC overlay files 07_kernel/v183.34/sparc/src/machdep/sparc/machine_clock.c
and fault_copy.c (= the plan 1003 n01 texts byte for byte: the plan 1002 p07 K2 texts with changed comments; fault_copy.c carries the Darwin
0.1 ppc APSL and Apple/NeXT notices) (stage_sparc.py --plan 1003).  Run m3p1003-cc recompiles from m3p1003-stage the 274 objects of the
plan 1000 run m3p1000-cc (output prefix V1000__ -> V1003__ only) and then the four n01 probe lines (RUN 0-3 of m4p1003-sparc-n01: for each
unit the -M line unchanged, its source already being the adoption path, and the compile line with only its output renamed,
N1003n01__<key>__<unit>.o -> V1003__S4_04N__<unit>.o).  The 274 objects must be file-identical to m3p1000-cc with equal status and logs
(commands 0-545).  The 07 files must be the n01 texts.  Each new object (commands 546 + 2j, 547 + 2j) must have the code view of its n01
probe object and of its plan 1002 p07 probe object (m4_sparc_ckd.obj_view(...)[0]; file and debug-entry equality recorded only), the n01
logs 2j and 2j + 1 byte for byte with empty stderr, statuses 0, the single COMMON _master_cpu (8; kern/cpu_number.h), and the plan 1002
judgement (m4_sparc_ccm original_ok(O) once; per unit gates, want_places, const_check with the L1 const section, L1 with the pinned places,
judge with the bss relocation count): fault_copy 'supported' -> OBJECT_MATCH; machine_clock 'text and const supported, bss unverified' with
the __bss placed by the plan 825 method (zerofill_sparc.analyse, unchanged; overlap with the 35 earlier SPARC candidates = the plan 1000
tool's 33 + the plan 1000 peekpoke and memlist candidates; zerofill_sparc.conclude), which must be 'reference-inferred' at
[0xf0131468, 0xf0131498) -> CODE+BSS_INFERRED (plan 994 form; the L1 verdict stays NOT_MATCH).  The objects of m3p1000-cc with a non-empty
__bss must be the 35 earlier candidates (bss_set_ok).  The 07 fault_copy.c notice lines must be those of the ppc file (notice_ok) and the
evidence diff the one made now (evidence_diff_ok).  The M4 ledger adds the nine fault_copy names as OBJECT_MATCH and the fourteen named
machine_clock functions as CODE+BSS_INFERRED to the plan 1000 totals; the unnamed static 0xf0097ab4 is listed by address.  SPARC only,
compile only; earlier tools are used, not changed.  Written on m4_sparc_ppadopt.py (plan 1000) with the plan 1002 judgement and the plan 994
notice checks; the difference is kept in scratch/p1003/ccadopt-vs-ppadopt.diff.
  python3 10_tools/reconstruction/m4_sparc_ccadopt.py cmd | compare RECORD.json
"""
import sys, os, json, hashlib, collections, subprocess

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
import m4_sparc_kdpadopt as KA
import m4_sparc_ppadopt as PPA
import m4_sparc_ccm as X
import m4_sparc_ccn as N
from m5_sparc_vmkern import obj_symbols

RUN, STAGE = 'm3p1003-cc', '08_build/runs/tools/m3p1003-stage'
PREFIX = 'V1003__'
BASE_RUN, BASE_PREFIX = 'm3p1000-cc', 'V1000__'
BASE_CMD = ('08_build/runs/tools/m3p1000-cc.cmd', '942df928')
BASE_N = (546, 274)
BASE_LAST = 'V1000__S4_042__obio.o'
UNITS = [('machine_clock', 'S4_043'), ('fault_copy', 'S4_044')]
BSS_UNITS = ('machine_clock',)
OUTNAME = {u: PREFIX + k + '__' + u + '.o' for u, k in UNITS}
REL = {u: X.rel(u) for u, k in UNITS}
OVL = {u: '07_kernel/v183.34/sparc/' + REL[u] for u, k in UNITS}
OVL_SHA = {'machine_clock': '06606bbe', 'fault_copy': '6f73b994'}
PROBE_OBJ = {'machine_clock': 'eb316782', 'fault_copy': '757329b4'}          # the n01 objects
P07_OBJ = dict(N.P07_OBJ)                                                    # the plan 1002 p07 objects
PROBE_J = {u: j for j, (u, k) in enumerate(UNITS)}                           # the unit's place in the n01 run
STATUS_WANT = {'machine_clock': X.STATUS_BSS, 'fault_copy': 'supported'}
BSS_WANT = {'machine_clock': [0xf0131468, 0xf0131498]}
COMMONS_WANT = [['_master_cpu', 8]]
STAGE_1000 = '08_build/runs/tools/m3p1000-stage'
STAGE_1000_SHA = 'fe592d4156546c6c7d266d6d5ead003c7b9005096f37f466fb2acf774d4fc0c8'
GATES, GATES1000 = '08_build/artifacts/m3p1003/gates/gates.json', '08_build/artifacts/m3p1000/gates/gates.json'
FP1003 = ('08_build/artifacts/m3p1003/tools-pre.txt', '08_build/artifacts/m3p1003/tools-post.txt')
FP_BASE = '08_build/artifacts/m4p1003/n01-tools-post.txt'
REC1000 = ('09_validation/reconstruction/m4-sparc-pp-adopt-20261208.json', '70b9a810')
REC1002 = ('09_validation/reconstruction/m4-sparc-ccm-1002-20261211.json', '8d911f46')
RECN01 = ('09_validation/reconstruction/m4-sparc-ccn-1003-20261211.json', '907bcba1')
REC = '09_validation/reconstruction/m4-sparc-cc-adopt-20261211.json'
NOTE = '06_reconstruction/evidence/sparc-machine_clock_fault_copy.md'
README = '07_kernel/v183.34/README.md'
README_BEFORE = 'scratch/p1003/README.md.before1003'
PPC = ('01_resources/upstream/darwin01/kernel/machdep/ppc/fault_copy.c', '61aa058b')
EVD = '06_reconstruction/evidence/sparc-fault_copy.diff'
MODLINE = b'/* Modified 2026-12-11: see 07_kernel/MODIFICATIONS.md */'
ACCEPT_KEYS = ('global_ok', 'stage_ok', 'gates_ok', 'run_ok', 'cohort_ok', 'bss_set_ok', 'units_ok', 'provenance_ok', 'modifications_ok',
               'readme_ok', 'decision_ok', 'notice_ok', 'evidence_diff_ok')
TOK64 = tuple(PPA.TOK59) + tuple(PPA.NEW5)
NEW3 = tuple('`sparc/%s`' % REL[u] for u, k in UNITS) + ('`--plan 1003`',)
LEDGER_BEFORE = (491, {'OBJECT_MATCH': 444, 'CODE_BSS_INFERRED': 47})
N_OTHERS = 35


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def shab(b):
    return hashlib.sha256(b).hexdigest()


# ---- pure parts (tested by test_m4_sparc_ccadopt.py) ----
def probe_out(u):
    return N.out(u)


def adopt_lines(base_text, p_runs, p_exps):
    """the m3p1003-cc RUN and EXPECT lines: the m3p1000-cc lines (V1000__ -> V1003__) and then the four n01 lines (-M unchanged, compile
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
    assert sum(l.count(BASE_PREFIX) for l in r + e) == 0 and sum(l.count('N1003') + l.count('P1002') for l in r + e) == 0
    assert sum(l.count('clockcopy') for l in r + e) == 0
    return r, e


def accept(S):
    return bool(all(S.get(k) is True for k in ACCEPT_KEYS))


def bss_classify(unit, z, overlapping, conclusion):
    """the __bss of a bss unit: the plan 825 analysis z (zerofill_sparc.analyse), the overlap names, the conclusion -> (ok, classification)
    (plan 994 form, the unit's candidate)."""
    ok = bool(unit in BSS_UNITS and not z.get('problems') and z.get('checks') and all(z['checks'].values()) and z.get('candidate') == BSS_WANT[unit]
              and overlapping == [] and (z.get('negative_check') or {}).get('detected') is True and conclusion == 'reference-inferred')
    return ok, ('CODE+BSS_INFERRED' if ok else None)


def unit_ok(un, u):
    """fault_copy: ccm 'supported' (supported True, no bss classification); machine_clock: ccm 'text and const supported, bss unverified'
    (supported False, bss_only_unverified True) with the __bss classification CODE+BSS_INFERRED (plan 994 form).  Both: const ok,
    text_const_supported, the code view of the n01 and of the p07 probe object, the n01 logs byte for byte with empty stderr, statuses 0, the
    single COMMON _master_cpu."""
    common = bool(u.get('code_equal_probe') is True and u.get('code_equal_p07') is True and u.get('logs_equal_probe') is True
                  and u.get('stderr_empty') is True and u.get('cmd_status') == ['0', '0'] and (u.get('const') or {}).get('ok') is True
                  and u.get('commons') == COMMONS_WANT and u.get('text_const_supported') is True)
    if un in BSS_UNITS:
        return bool(common and u.get('status') == STATUS_WANT[un] and u.get('supported') is False and u.get('bss_only_unverified') is True
                    and (u.get('bss') or {}).get('ok') is True and (u.get('bss') or {}).get('classification') == 'CODE+BSS_INFERRED')
    return bool(common and un in STATUS_WANT and u.get('status') == 'supported' and u.get('supported') is True and u.get('bss') is None)


def ledger(before, om_names, cbi_names, ok):
    """the M4 ledger after plan 1003: the plan 1000 totals (accepted, by_grade) plus om_names as OBJECT_MATCH and cbi_names as
    CODE+BSS_INFERRED; None if not accepted."""
    return PPA.ledger(before, om_names, cbi_names, ok)


def readme_sentence_ok(lines, before):
    """61 split entries; entry 46 = its plan 1003 backup entry followed by the plan 1003 sentence; the other entries unchanged; the 64 earlier
    tokens once each; the two new paths and --plan 1003 once each, in the new tail."""
    if len(lines) != 61 or len(before) != 61 or lines[:45] != before[:45] or lines[46:] != before[46:] or not lines[45].startswith(before[45]):
        return False
    tail = lines[45][len(before[45]):]
    cnt = lambda s: sum(l.count(s) for l in lines)
    return tail.startswith(' 시계·복사 조각(') and all(cnt(t) == 1 for t in TOK64) and all(cnt(t) == 1 and t in tail for t in NEW3)


def others35(rec923, rec964, rec981, rec994, rec1000):
    """the 35 earlier SPARC __bss candidates [(lo, hi, object)]: the plan 1000 tool's 33 and the plan 1000 peekpoke and memlist candidates."""
    o = PPA.others33(rec923, rec964, rec981, rec994)
    for u in PPA.BSS_UNITS:
        c = rec1000['summary']['units'][u]['bss']
        assert c['classification'] == 'CODE+BSS_INFERRED'
        o = o + [(int(c['candidate'][0], 16), int(c['candidate'][1], 16), PPA.OUTNAME[u])]
    assert len(o) == N_OTHERS and len({n for a, b, n in o}) == N_OTHERS
    return o


def notice_check(text, ppc):
    """the 07 fault_copy.c text: lines 1-23 = ppc 1-23 (APSL notice), line 25 = the Modified line, lines 27-48 = ppc 25-46 (Apple/NeXT notice
    and history), blank lines 24, 26 and 49."""
    a, p = text.split(b'\n'), ppc.split(b'\n')
    return bool(len(a) > 49 and len(p) > 47 and a[:23] == p[:23] and a[23] == b'' and a[24] == MODLINE and a[25] == b'' and a[26:48] == p[24:46]
                and a[48] == b'')


def decision_ok(lines):
    return bool(all(sum(1 for l in lines if l.startswith('| %s | 사용자 확정 |' % x)) == 1 for x in ('D340', 'D341'))
                and any(l.startswith('| D340 | 사용자 확정 |') and '사용자 답 "시계·복사 탐침 계획 (Recommended)"' in l for l in lines)
                and any(l.startswith('| D341 | 사용자 확정 |') and '사용자 답 "K2 두 파일로 07 반영 (Recommended)"' in l for l in lines))


def provenance_ok(rows, u, path, file_sha):
    pr = [r for r in rows if r[0] == path]
    want = {'machine_clock': 'authored', 'fault_copy': 'darwin01+authored'}[u]
    return bool(len(pr) == 1 and len(pr[0]) == 7 and pr[0][1] == want and pr[0][5].endswith('file SHA-256 ' + file_sha)
                and pr[0][6].split('; ') == [REC1002[0], RECN01[0], REC, NOTE] and (('APSL-1.0.txt' in pr[0][4]) is (u == 'fault_copy')))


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


def evidence_diff():
    ov = OVL['fault_copy']
    d = subprocess.run(['diff', '-u', '--label', PPC[0], '--label', ov, PPC[0], ov], capture_output=True)
    return d.returncode, d.stderr, d.stdout


def cmd_cmd():
    runs, exps = lines_now()
    p = os.path.join('08_build/runs/tools', RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 1003 (D340, D341): the plan 1000 m3p1000-cc lines (274 objects; output prefix renamed only) and then the plan 1003 n01 '
                'machine_clock.c and fault_copy.c -M and compile lines (output renamed only), from m3p1003-stage\n')
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def bss_relocs(ob, tsec):
    """the m4_sparc_ccm count of text relocations into the object's __bss (as m4_sparc_ccn)."""
    import sparc_reloc as R
    bidx = [x['index'] for x in ob['sections'] if (x['segname'], x['sectname']) == ('__DATA', '__bss')]
    n = 0
    if bidx:
        for i, r, pair in R.entries(tsec['relocs']):
            if not r.get('extern') and r.get('symbolnum') == bidx[0]:
                n += 1
            elif r.get('scattered') and r.get('value') is not None and any(x['index'] == bidx[0] and x['addr'] <= r['value'] < x['addr'] + x['size'] for x in ob['sections']):
                n += 1
    return n


def cmd_compare(out):
    import macho_obj
    import zerofill_sparc as Z
    import m5_sparc_minimon as MM
    assert out.endswith('.json') and not os.path.exists(out), out
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    rn = json.load(open(RECN01[0]))
    r02 = json.load(open(REC1002[0]))
    n01 = {u: open(N.SRC[u], 'rb').read() for u, k in UNITS}
    ovl = {u: open(OVL[u], 'rb').read() for u, k in UNITS}
    S['overlay_ok'] = all(shab(ovl[u]).startswith(OVL_SHA[u]) and shab(ovl[u]) == shab(n01[u]) == rn['summary']['units'][u]['source_sha256']
                          and ovl[u] == n01[u] and not os.path.exists('07_kernel/' + REL[u]) and not os.path.exists('07_kernel/v183.34/common/' + REL[u])
                          and not os.path.exists('07_kernel/v183.34/' + REL[u][4:]) for u, k in UNITS)
    fp = [open(x).read() for x in FP1003]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP_BASE).read() and sha(FP_BASE) == rn['inputs'][FP_BASE]
    S['records_ok'] = (sha(REC1000[0]).startswith(REC1000[1]) and sha(REC1002[0]).startswith(REC1002[1]) and sha(RECN01[0]).startswith(RECN01[1])
                       and sha(PPA.REC994[0]).startswith(PPA.REC994[1])
                       and r02['summary']['forms'] == {'K2': True, 'K1': True} and r02['iteration'] == 'p' + N.P07 and r02['plan'] == 1002
                       and rn['plan'] == 1003 and rn['decision'] == ['D341'] and rn['iteration'] == N.NN and rn['summary']['supported_n01'] is True
                       and rn['summary']['global_ok'] is True and rn['summary']['run_ok'] is True
                       and all(rn['summary']['units'][u]['status'] == STATUS_WANT[u] and rn['summary']['units'][u]['ok'] is True
                               and r02['summary']['units'][u]['status'] == STATUS_WANT[u] for u, k in UNITS))
    prdir = os.path.join('08_build/runs', N.RID)
    p7dir = os.path.join('08_build/runs', X.rid(N.P07))
    S['probe_object_ok'] = all(sha(os.path.join(prdir, 'out', probe_out(u))).startswith(PROBE_OBJ[u])
                               and sha(os.path.join(prdir, 'out', probe_out(u))) == rn['summary']['units'][u]['object'][1]
                               and sha(os.path.join(p7dir, 'out', X.out(N.P07, u))).startswith(P07_OBJ[u])
                               and sha(os.path.join(p7dir, 'out', X.out(N.P07, u))) == r02['summary']['units'][u]['object'][1] for u, k in UNITS)
    S['original_ok'] = X.original_ok(O)
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'overlay_ok', 'fingerprints_ok', 'records_ok', 'probe_object_ok', 'original_ok'))
    # stage and gates
    m = json.load(open(STAGE + '.manifest.json'))
    b = {e[0]: e for e in json.load(open(STAGE_1000 + '.manifest.json'))['files']}
    f = {e[0]: e for e in m['files']}
    S['stage'] = dict(plan=m['plan'], base=m['base'], test_stage=m['test_stage'], files=len(m['files']), replaced=len(m['replaced']), added=len(m['added']),
                      precheck=[x['check'] for x in m['precheck']], precheck_ok=len(m['precheck']) == 6 and all(x['ok'] for x in m['precheck']),
                      differ_from_1000=sorted(k for k in f if k in b and f[k][2] != b[k][2]), new_paths=sorted(set(f) - set(b)), gone=sorted(set(b) - set(f)),
                      manifest_sha256=sha(STAGE + '.manifest.json'))
    S['stage_ok'] = (m['plan'] == 1003 and m['base'] == C3A.STAGE_809 and m['base_manifest_sha256'] == C3A.STAGE_809_SHA == sha(C3A.STAGE_809 + '.manifest.json')
                     and m['overlays'] == ['07_kernel/v183.34/common', '07_kernel/v183.34/sparc'] and m['test_stage'] == STAGE_1000
                     and m['test_stage_manifest_sha256'] == STAGE_1000_SHA == sha(STAGE_1000 + '.manifest.json')
                     and (len(m['replaced']), len(m['added'])) == (73, 46) and len(m['files']) == 928 and all(m['added'].count(REL[u]) == 1 for u, k in UNITS)
                     and S['stage']['precheck_ok'] and all(f[REL[u]] == [REL[u], OVL[u], sha(OVL[u])] for u, k in UNITS)
                     and S['stage']['differ_from_1000'] == [] and S['stage']['new_paths'] == sorted(REL.values())
                     and S['stage']['gone'] == [] and P.walk(STAGE) == {e[0]: e[2] for e in m['files']})
    g = json.load(open(GATES))
    g1000 = json.load(open(GATES1000))['gates']
    S['gates'] = {k: v['ok'] for k, v in g['gates'].items()}
    S['gates_ok'] = (g['plan'] == 1003 and set(g['gates']) == set(g1000) | {'sparc1000'} and 'sparc1000' not in g1000 and len(g['gates']) == 85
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
    # the 274 objects and commands 0-545 against m3p1000-cc
    bdir = os.path.join('08_build/runs', BASE_RUN)
    bnames = [l.split()[1] for l in open(BASE_CMD[0]).read().split('\n') if l.startswith('EXPECT ')]
    nb = len(bnames)
    keys = [x[len(PREFIX):] for x in names[:nb]]
    S['cohort_keys_ok'] = keys == [x[len(BASE_PREFIX):] for x in bnames] and nb == BASE_N[1] and names[nb:] == [OUTNAME[u] for u, k in UNITS]
    rows = [dict(key=k, base_equal=sha(os.path.join(rdir, 'out', PREFIX + k)) == sha(os.path.join(bdir, 'out', bn))) for k, bn in zip(keys, bnames)]
    bst = [l.split() for l in open(os.path.join(bdir, 'out', '_log', 'status')).read().splitlines()]
    n = BASE_N[0]
    S['cohort'] = dict(objects=len(rows), file_identical=sum(r['base_equal'] for r in rows), not_identical=sorted(r['key'] for r in rows if not r['base_equal']),
                       logs_differ=[k for k in range(n) if VA.log(os.path.join(bdir, 'out', '_log'), k) != VA.log(logd, k)],
                       shared_status_equal=len(bst) == n and status[:n] == bst)
    S['cohort_ok'] = (S['cohort_keys_ok'] and S['run_ok'] and S['cohort']['objects'] == nb and not S['cohort']['not_identical']
                      and not S['cohort']['logs_differ'] and S['cohort']['shared_status_equal'])
    # the earlier __bss candidates = the objects of m3p1000-cc with a non-empty __bss (normalised names)
    others = others35(json.load(open(KA.REC923[0])), json.load(open(KA.REC964[0])), json.load(open(KA.REC981[0])), json.load(open(PPA.REC994[0])),
                      json.load(open(REC1000[0])))
    nonempty = []
    for bn in bnames:
        obb = macho_obj.parse(open(os.path.join(bdir, 'out', bn), 'rb').read())
        if any((s['segname'], s['sectname']) == ('__DATA', '__bss') and s['size'] for s in obb['sections']):
            nonempty.append(KSA.norm(bn))
    S['bss_set'] = dict(base_nonempty=len(nonempty), candidates=len(others), missing=sorted(set(nonempty) - {KSA.norm(x[2]) for x in others}),
                        extra=sorted({KSA.norm(x[2]) for x in others} - set(nonempty)))
    S['bss_set_ok'] = len(nonempty) == N_OTHERS and not S['bss_set']['missing'] and not S['bss_set']['extra']
    # the units
    plog = os.path.join(prdir, 'out', '_log')
    original_names = {y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT'}
    image_names = {y['name'] for y in O.img.o['symbols'] if not y['stab']}
    units = collections.OrderedDict()
    for j, (un, key) in enumerate(UNITS):
        k = n + 2 * j
        pj = PROBE_J[un]
        s_ = X.spec(un)
        u = collections.OrderedDict(index=[k, k + 1], probe_index=[2 * pj, 2 * pj + 1])
        p = os.path.join(rdir, 'out', OUTNAME[un])
        dd = open(p, 'rb').read()
        u['object'] = [p, shab(dd)]
        pd = open(os.path.join(prdir, 'out', probe_out(un)), 'rb').read()
        p7 = open(os.path.join(p7dir, 'out', X.out(N.P07, un)), 'rb').read()
        u['logs_equal_probe'] = VA.log(logd, k) == VA.log(plog, 2 * pj) and VA.log(logd, k + 1) == VA.log(plog, 2 * pj + 1)
        u['stderr_empty'] = VA.log(logd, k)[0] == b'' and VA.log(logd, k + 1)[0] == b''
        u['cmd_status'] = [status[k][1], status[k + 1][1]] if chk['status'] else None
        ob = macho_obj.parse(dd)
        pob = macho_obj.parse(pd)
        p7ob = macho_obj.parse(p7)
        u['code_equal_probe'] = CKD.obj_view(ob, dd)[0] == CKD.obj_view(pob, pd)[0]
        u['code_equal_p07'] = CKD.obj_view(ob, dd)[0] == CKD.obj_view(p7ob, p7)[0]
        sa, sb = CKP.stab_list(ob), CKP.stab_list(pob)
        u['stabs'] = [len(sa), len(sb)]
        u['stab_differences'] = [[list(x), list(y)] for x, y in zip(sa, sb) if x != y][:10]
        u['file_equal_probe'] = dd == pd
        u['file_equal_p07'] = dd == p7
        u['sections'] = [[s['segname'], s['sectname'], s['size'], s.get('nreloc')] for s in ob['sections']]
        syms = obj_symbols(ob)
        u['commons'] = sorted([x[0], x[4]] for x in syms if x[1] == 'COMMON')
        tg = FBM.reloc_targets(ob, dd)
        u['targets_outside'] = [list(t) for t in tg if not t[5]][:20]
        gt = X.gates(ob, syms, un, original_names, image_names, tg)
        u['gates'] = gt
        places = {kk: int(v, 16) for kk, v in X.want_places(un).items()}
        sname = {x['index']: '%s,%s' % (x['segname'], x['sectname']) for x in ob['sections']}
        c = O.mod.compare(O.img, p, places, None, {'__TEXT,__text'})
        u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
        u['placements'] = {kk: (hex(x) if x is not None else None) for kk, x in c['placements'].items()}
        u['functions'] = [dict(names=x['names'], section=x['section'], range=x['object_range'], image_range=x['image_range'], verdict=x['verdict'],
                               bytes=x['byte_differences'], refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified']),
                               data_sections={sname[kk]: v for kk, v in sorted(x['data_sections'].items())}) for x in c['functions']]
        cs = [x for x in ob['sections'] if (x['segname'], x['sectname']) == ('__TEXT', '__const')]
        l1c = (c.get('sections') or {}).get('__TEXT,__const')
        u['const'] = X.const_check(un, dd[cs[0]['offset']:cs[0]['offset'] + cs[0]['size']] if len(cs) == 1 else None,
                                   cs[0]['relocs'] if len(cs) == 1 else [], O.img.read(X.CONST[0], X.CONST[1]), l1c)
        tsec = [x for x in ob['sections'] if (x['segname'], x['sectname']) == ('__TEXT', '__text')][0]
        u['bss_relocs'] = bss_relocs(ob, tsec)
        dep_ok = S['run_ok'] and chk['status'] and status[k][1] == '0'
        compiled = S['run_ok'] and chk['status'] and status[k + 1][1] == '0' and os.path.isfile(p)
        u.update(X.judge(un, S['run_ok'], dep_ok, compiled, gt, u['l1'], u['placements'], u['functions'], S['global_ok'], u['const']['ok'],
                         u['stderr_empty'], u['bss_relocs']))
        u['bss'] = None
        if un in BSS_UNITS:
            z = Z.analyse(O, OUTNAME[un], p)
            over = MM.overlaps(z['candidate'], others) if 'candidate' in z else None
            checks_ok = bool(not z['problems'] and z.get('checks') and all(z['checks'].values()) and over == [])
            nd = bool(z.get('negative_check', {}).get('detected'))
            concl = Z.conclude(checks_ok, nd, Z.split_single(checks_ok, nd, z['records']))
            okb, cls = bss_classify(un, z, over, concl)
            u['bss'] = dict(candidate=[hex(x) for x in z.get('candidate', [])], against=len(others),
                            references=z['references'], kinds=z['kinds'], problems=z['problems'], checks=dict(z.get('checks', {})),
                            overlapping=over, neighbours=KSA.neighbours(z.get('candidate'), others), negative_check=z.get('negative_check'),
                            scattered_addends=z.get('scattered_addends'), conclusion=concl, ok=okb, classification=cls, records=z['records'])
        u['names'] = [nm for nm, a, sz in s_['funcs'] if nm not in s_['local_text']]
        u['unnamed'] = [dict(address=hex(a), size=sz, provisional_name=nm) for nm, a, sz in s_['funcs'] if nm in s_['local_text']]
        u['ok'] = unit_ok(un, u)
        units[un] = u
    S['units'] = units
    S['units_ok'] = all(units[un]['ok'] for un, k in UNITS)
    before = json.load(open(REC1000[0]))['summary']['m4_ledger']
    assert (before['accepted'], before['by_grade']) == LEDGER_BEFORE
    om = [nm for un, k in UNITS if un not in BSS_UNITS for nm in units[un]['names']]
    cbi = [nm for un, k in UNITS if un in BSS_UNITS for nm in units[un]['names']]
    assert (len(om), len(cbi)) == (9, 14) and len(set(om + cbi)) == 23
    added = collections.OrderedDict((nm, ('CODE+BSS_INFERRED' if nm in cbi else 'OBJECT_MATCH') if S['units_ok'] else 'not accepted') for nm in om + cbi)
    acc, bg = ledger(LEDGER_BEFORE, om, cbi, S['units_ok'])
    unnamed = [x for un, k in UNITS for x in units[un]['unnamed']]
    assert len(unnamed) == 1
    S['m4_ledger'] = dict(added=added, before_accepted=before['accepted'], before_by_grade=before['by_grade'],
                          note=before['note'] + '; plan 1003: fault_copy 9 (OBJECT_MATCH), machine_clock 14 (CODE+BSS_INFERRED; the unnamed static '
                                                '0xf0097ab4 by address) (D340, D341)',
                          unnamed=unnamed, accepted=acc, by_grade=bg)
    # documents (own rows and sentence only), notice lines, evidence diff
    prov = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l]
    note = open(NOTE, encoding='ascii').read()
    S['provenance_ok'] = (all(provenance_ok(prov, u, OVL[u], sha(OVL[u])) for u, k in UNITS)
                          and all(note.count(sha(OVL[u])) == 1 for u, k in UNITS) and note.count(REC) == 1)
    md = open('07_kernel/MODIFICATIONS.md', encoding='utf-8').read().split('\n')
    mr = {u: [l for l in md if '`v183.34/sparc/%s`' % REL[u] in l] for u, k in UNITS}
    S['modifications_ok'] = all(len(mr[u]) == 1 and mr[u][0].startswith('| 2026-12-11 | ') and 'plan 1003 (D340, D341)' in mr[u][0] for u, k in UNITS)
    S['readme_ok'] = readme_sentence_ok(open(README, encoding='utf-8').read().split('\n'), open(README_BEFORE, encoding='utf-8').read().split('\n'))
    S['decision_ok'] = decision_ok(open('02_plan/DECISIONS.md', encoding='utf-8').read().split('\n'))
    ppc = open(PPC[0], 'rb').read()
    S['notice_ok'] = (shab(ppc).startswith(PPC[1]) and notice_check(ovl['fault_copy'], ppc) and b'APPLE_LICENSE' not in ovl['machine_clock']
                      and b'Copyright' not in ovl['machine_clock'])
    rcd, err, dout = evidence_diff()
    S['evidence_diff'] = dict(returncode=rcd, stderr=err.decode('latin1'), lines=dout.count(b'\n'), sha256=shab(dout))
    S['evidence_diff_ok'] = rcd == 1 and err == b'' and open(EVD, 'rb').read() == dout
    S['accepted'] = accept(S)
    here = os.path.dirname(os.path.abspath(__file__))
    files = list(OVL.values()) + list(N.SRC.values()) + list(N.P07_SRC.values()) + \
        [BASE_CMD[0], STAGE + '.manifest.json', STAGE_1000 + '.manifest.json', GATES, GATES1000, REC1000[0], REC1002[0], RECN01[0], PPA.REC994[0],
         KA.REC923[0], KA.REC964[0], KA.REC981[0], os.path.join('08_build/runs/tools', N.RID + '.cmd'),
         os.path.join('08_build/runs/tools', X.rid(N.P07) + '.cmd'), FP_BASE, PPC[0], EVD, NOTE] + \
        [os.path.join(prdir, 'out', probe_out(u)) for u, k in UNITS] + [os.path.join(p7dir, 'out', X.out(N.P07, u)) for u, k in UNITS] + list(FP1003) + \
        [os.path.join('08_build/runs/tools', RUN + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'input.expected'),
         os.path.join(rdir, 'output.manifest'), README_BEFORE]
    files = list(collections.OrderedDict.fromkeys(files))
    json.dump(dict(plan=1003, decisions=['D340', 'D341'], run=RUN, stage=STAGE, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={nm: sha(os.path.join(here, nm)) for nm in ('m4_sparc_ccadopt.py', 'm4_sparc_ccn.py', 'm4_sparc_ccm.py', 'm4_sparc_ppadopt.py',
                                                                    'm4_sparc_kdpadopt.py', 'zerofill_sparc.py', 'm5_sparc_minimon.py', 'stage_sparc.py',
                                                                    'm4_sparc_fbm.py', 'm4_sparc_mdc.py', 'm4_sparc_ksadopt.py', 'm4_sparc_c3adopt.py',
                                                                    'm4_sparc_maadopt.py', 'm4_sparc_ckd.py', 'm4_sparc_ckp.py', 'm4_sparc_sccs.py',
                                                                    'm5_sparc_vuadopt.py', 'm5_sparc_vmkern.py', 'm5_sparc_vmunix.py',
                                                                    'm3_sparc_wide.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py',
                                                                    'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); 07 main tree unchanged; the file division K2 is the user choice (D341): plan '
                          '1002 found K2 and the joined K1 both matching, so the original file boundaries are not decided; machine_clock.c is written '
                          'from the original bytes in the layout of the project-authored 07 x86 machine_clock.c (D024, D237); in fault_copy.c '
                          'lbcopytoz has the Darwin 0.1 ppc body (ANSI form), copyinstr and copyoutstr follow the Darwin ppc loops and local names, '
                          'and copywithin, copystr, copyin, copyout, copyinmsg and copyoutmsg are written from the bytes (this corrects the plan '
                          '1002 record wording "compared for shape only"); the ppc notices are kept; the file, static and variable names are '
                          'provisional; the machine_clock __bss is reference-inferred (CODE+BSS_INFERRED, the L1 verdict stays NOT_MATCH) and its '
                          '8 B at offset 8 are not referenced; _tick, _time and the other undefined names are not defined here; the link order is '
                          'left to the link',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict({k: S[k] for k in ACCEPT_KEYS}, accepted=S['accepted'], cohort=S['cohort'], bss_set=S['bss_set'],
                          units={un: dict(cmd_status=u['cmd_status'], status=u['status'], code_equal_probe=u['code_equal_probe'],
                                          code_equal_p07=u['code_equal_p07'], file_equal_probe=u['file_equal_probe'], stabs=u['stabs'],
                                          logs_equal_probe=u['logs_equal_probe'], l1=u['l1'], const=u['const'], commons=u['commons'],
                                          bss=(dict(candidate=u['bss']['candidate'], overlapping=u['bss']['overlapping'], conclusion=u['bss']['conclusion'],
                                                    classification=u['bss']['classification']) if u['bss'] else None), ok=u['ok'])
                                 for un, u in units.items()},
                          evidence_diff=S['evidence_diff'], m4=dict(accepted=S['m4_ledger']['accepted'], by_grade=S['m4_ledger']['by_grade'])),
                     indent=1, ensure_ascii=False))


def main():
    a = sys.argv[1:]
    if a == ['cmd']:
        cmd_cmd()
    elif len(a) == 2 and a[0] == 'compare':
        cmd_compare(a[1])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
