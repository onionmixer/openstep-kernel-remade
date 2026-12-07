#!/usr/bin/env python3
"""m4_sparc_kdpadopt.py -- plan 994 (D329, D330): the new SPARC overlay file 07_kernel/v183.34/sparc/src/machdep/sparc/kdp_machdep.c (= the
plan 993 p02 text byte for byte: the p01 function lines with the Darwin 0.1 ppc kdp_machdep.c notices, a Modified line and a comment block)
(stage_sparc.py --plan 994).  Run m3p994-cc recompiles from m3p994-stage the 267 objects of the plan 992 run m3p992-cc (output prefix V992__ ->
V994__ only) and then the two plan 993 p02 lines (the -M line unchanged: its source already is the adoption path; the compile line differs
only in its output, P993p02__K__kdp.o -> V994__S4_036__kdp.o).  The 267 objects must be file-identical to m3p992-cc with equal status and logs
(commands 0-531).  The 07 file must be the p02 text, its notice lines those of the ppc file, and the evidence diff the one made now.  The new
object must have the code view (m4_sparc_ckd.obj_view) of both the p02 and the p01 probe objects (file and debug-entry equality recorded only),
the p02 probe's logs 00 and 01 byte for byte with empty stderr, and the plan 993 judgement (m4_sparc_kdpm original_ok, gates with the original
and the image names, data_check_k and const_check with the relocations and the L1 sections, l1 with the four pinned places, the measured
stderr_empty and __bss relocation count): 'text, data and const supported, bss unverified'; its __bss is then placed by the plan 825 method
(zerofill_sparc.analyse, unchanged; the overlap with the 32 earlier SPARC candidates = the plan 981 tool's 31 + the plan 981 scsi_resource
candidate; zerofill_sparc.conclude), which must be 'reference-inferred' -> CODE+BSS_INFERRED (plan 964 K2 / plan 981 form; the L1 verdict
stays NOT_MATCH).  The M4 ledger adds the fourteen named functions as CODE+BSS_INFERRED to the plan 992 totals; the two unnamed statics are
listed by address.  SPARC only, compile only; earlier tools are used, not changed.  Written on m4_sparc_rsadopt.py (plan 981) with the plan 992
base and the plan 993 judgement; the difference from m4_sparc_rsadopt.py is kept in scratch/p994/kdpadopt-vs-rsadopt.diff.
  python3 10_tools/reconstruction/m4_sparc_kdpadopt.py cmd | compare RECORD.json
"""
import sys, os, json, hashlib, collections, re, subprocess

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vuadopt as VA
import m4_sparc_sccs as SC
import m4_sparc_maadopt as MAA
import m4_sparc_c3adopt as C3A
import m4_sparc_ksadopt as KSA
import m4_sparc_ckd as CKD
import m4_sparc_ckp as CKP
import m4_sparc_rsadopt as RSA
import m4_sparc_leadopt as LEA
import m4_sparc_kdpm as K
from m5_sparc_vmkern import obj_symbols

RUN, STAGE = 'm3p994-cc', '08_build/runs/tools/m3p994-stage'
PREFIX = 'V994__'
BASE_RUN, BASE_PREFIX = 'm3p992-cc', 'V992__'
BASE_CMD = ('08_build/runs/tools/m3p992-cc.cmd', '850fc7be')
BASE_N = (532, 267)
BASE_LAST = 'V992__S4_035__ledma.o'
UNITS = [('kdp', 'S4_036')]
OUTNAME = {u: PREFIX + k + '__' + u + '.o' for u, k in UNITS}
REL = {u: K.U[u]['rel'] for u, k in UNITS}
OVL = {u: '07_kernel/v183.34/sparc/' + REL[u] for u, k in UNITS}
OVL_SHA = {'kdp': 'a4ca40f7'}
PROBE_NN, P01_NN = '02', '01'
PROBE_OBJ = {'02': 'b3d287e3', '01': '5234bb4f'}
NAMES = {'kdp': [n for n, a, s in K.FUNCS if n not in K.LOCAL_TEXT]}
UNNAMED = {'kdp': [('_kdp_getstate', 0xf009444c, 192), ('_kdp_setstate', 0xf009450c, 192)]}
STAGE_992 = '08_build/runs/tools/m3p992-stage'
STAGE_992_SHA = '2a292e456a3f570b97f522aa78fe3af4729f05474eb5c6a0c6fd5b5ce0829883'
GATES, GATES992 = '08_build/artifacts/m3p994/gates/gates.json', '08_build/artifacts/m3p992/gates/gates.json'
FP994 = ('08_build/artifacts/m3p994/tools-pre.txt', '08_build/artifacts/m3p994/tools-post.txt')
FP_BASE = '08_build/artifacts/m4p993/p02-tools-post.txt'
REC992 = ('09_validation/reconstruction/m4-sparc-le-adopt-20261207.json', 'b8b066dd')
REC993 = ('09_validation/reconstruction/m4-sparc-kdpm-993-20261207.json', '1d7684c7')
REC993P02 = ('09_validation/reconstruction/m4-sparc-kdpm-993p02-20261207.json', '4b6fe1a9')
REC923, REC964 = RSA.REC923, RSA.REC964
REC981 = ('09_validation/reconstruction/m4-sparc-rs-adopt-20261205.json', '85cfb324')
SCSI_RES_OBJ = 'V981__S4_028__scsi_resource.o'
REC = '09_validation/reconstruction/m4-sparc-kdp-adopt-20261207.json'
README = '07_kernel/v183.34/README.md'
README_BEFORE = 'scratch/p994/README.md.before994'
PPC = ('01_resources/upstream/darwin01/kernel/machdep/ppc/kdp_machdep.c', '4ddef70f')
EVD = '06_reconstruction/evidence/sparc-kdp_machdep.diff'
MODLINE = b'/* Modified 2026-12-07: see 07_kernel/MODIFICATIONS.md */'
ACCEPT_KEYS = ('global_ok', 'stage_ok', 'gates_ok', 'run_ok', 'cohort_ok', 'bss_set_ok', 'units_ok', 'provenance_ok', 'modifications_ok', 'readme_ok',
               'decision_ok', 'notice_ok', 'evidence_diff_ok')
TOK54 = tuple(LEA.TOK51) + tuple(LEA.NEW3)
NEW2 = ('`sparc/src/machdep/sparc/kdp_machdep.c`', '`--plan 994`')
LEDGER_BEFORE = (449, {'OBJECT_MATCH': 424, 'CODE_BSS_INFERRED': 25})
STATUS_WANT = K.STATUS_BSS
BSS_WANT = [0xf0131268, 0xf0131468]
N_OTHERS = 32


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def shab(b):
    return hashlib.sha256(b).hexdigest()


# ---- pure parts (tested by test_m4_sparc_kdpadopt.py) ----
def probe_out(nn):
    return K.out(nn)


def adopt_lines(base_text, p_runs, p_exps):
    """the m3p994-cc RUN and EXPECT lines: the m3p992-cc lines (V992__ -> V994__) and then the two plan 993 p02 lines (-M unchanged, compile
    output renamed only) with their EXPECT line."""
    Ls = base_text.split('\n')
    assert Ls[0].startswith('# ') and sum(1 for l in Ls if l.startswith('#')) == 1 and all(l.startswith(('RUN ', 'EXPECT ', '# ')) or l == '' for l in Ls)
    br, be = [l for l in Ls if l.startswith('RUN ')], [l for l in Ls if l.startswith('EXPECT ')]
    assert (len(br), len(be)) == BASE_N
    assert br[-1].endswith(' -o stage/' + BASE_LAST) and be[-1] == 'EXPECT ' + BASE_LAST
    assert len(p_runs) == 2 * len(UNITS) and p_exps == ['EXPECT ' + probe_out(PROBE_NN)]
    r = MAA.rename(br, BASE_PREFIX, PREFIX, sum(1 for l in br if '-o' in l.split()), 0)
    e = MAA.rename(be, BASE_PREFIX, PREFIX, 0, len(be))
    for j, (u, k) in enumerate(UNITS):
        dep, comp = p_runs[2 * j], p_runs[2 * j + 1]
        a, b = dep.split(), comp.split()
        assert a[-2:] == ['-M', 'src/' + REL[u]] and b[b.index('-c') + 1] == 'src/' + REL[u] and b[-2:] == ['-o', 'stage/' + probe_out(PROBE_NN)]
        nb = list(b)
        nb[-1] = 'stage/' + OUTNAME[u]
        assert [i for i in range(len(b)) if b[i] != nb[i]] == [len(b) - 1]
        r += [dep, ' '.join(nb)]
        e.append('EXPECT ' + OUTNAME[u])
    assert len(r) == BASE_N[0] + 2 * len(UNITS) and len(e) == BASE_N[1] + len(UNITS) and len(set(e)) == len(e)
    assert sum(l.count(BASE_PREFIX) for l in r + e) == 0 and sum(l.count('P993') for l in r + e) == 0
    return r, e


def accept(S):
    return bool(all(S.get(k) is True for k in ACCEPT_KEYS))


def bss_classify(z, overlapping, conclusion):
    """the __bss: the plan 825 analysis z (zerofill_sparc.analyse), the overlap names, the conclusion -> (ok, classification) (plan 964 form)."""
    ok = bool(not z.get('problems') and z.get('checks') and all(z['checks'].values()) and z.get('candidate') == BSS_WANT
              and overlapping == [] and (z.get('negative_check') or {}).get('detected') is True and conclusion == 'reference-inferred')
    return ok, ('CODE+BSS_INFERRED' if ok else None)


def unit_ok(u):
    """plan 981 K2 form with the plan 994.4 additions: kdpm 'text, data and const supported, bss unverified' (supported False,
    bss_only_unverified True, text_data_supported True) with the __bss classification CODE+BSS_INFERRED; the code view of the p02 and of the
    p01 probe object, the p02 probe logs byte for byte with empty stderr, statuses 0, the data and the const checks."""
    return bool(u.get('code_equal_probe') is True and u.get('code_equal_p01') is True and u.get('logs_equal_probe') is True
                and u.get('stderr_empty') is True and u.get('cmd_status') == ['0', '0'] and (u.get('data') or {}).get('ok') is True
                and (u.get('const') or {}).get('ok') is True and u.get('status') == STATUS_WANT and u.get('supported') is False
                and u.get('bss_only_unverified') is True and u.get('text_data_supported') is True
                and (u.get('bss') or {}).get('classification') == 'CODE+BSS_INFERRED')


def ledger(before, names, ok):
    """the M4 ledger after plan 994: the plan 992 totals (accepted, by_grade) plus the named functions as CODE+BSS_INFERRED; None if not
    accepted."""
    acc, bg = before
    if not ok:
        return None, None
    nb = dict(bg)
    nb['CODE_BSS_INFERRED'] = nb['CODE_BSS_INFERRED'] + len(names)
    assert sum(nb.values()) == acc + len(names)
    return acc + len(names), nb


def others32(rec923, rec964, rec981):
    """the 32 earlier SPARC __bss candidates [(lo, hi, object)]: the plan 981 tool's 31 and the plan 981 scsi_resource candidate."""
    o = RSA.others31(rec923, rec964)
    c = rec981['summary']['units']['scsi_resource']['bss']
    assert c['classification'] == 'CODE+BSS_INFERRED'
    o = o + [(int(c['candidate'][0], 16), int(c['candidate'][1], 16), SCSI_RES_OBJ)]
    assert len(o) == N_OTHERS and len({n for a, b, n in o}) == N_OTHERS
    return o


def notice_check(text, ppc):
    """the 07 text: lines 1-23 = ppc 1-23 (APSL notice), line 25 = the Modified line, lines 27-44 = ppc 25-42 (Apple/NeXT notice), blank
    lines 24, 26 and 45."""
    a, p = text.split(b'\n'), ppc.split(b'\n')
    return bool(len(a) > 45 and len(p) > 43 and a[:23] == p[:23] and a[23] == b'' and a[24] == MODLINE and a[25] == b'' and a[26:44] == p[24:42]
                and a[44] == b'')


def readme_sentence_ok(lines, before):
    """61 split entries; entry 46 = its plan 994 backup entry followed by the plan 994 sentence; the other entries unchanged; the 54 earlier
    tokens once each; the new path and --plan 994 once each, in the new tail."""
    if len(lines) != 61 or len(before) != 61 or lines[:45] != before[:45] or lines[46:] != before[46:] or not lines[45].startswith(before[45]):
        return False
    tail = lines[45][len(before[45]):]
    cnt = lambda s: sum(l.count(s) for l in lines)
    return tail.startswith(' kdp 조각(') and all(cnt(t) == 1 for t in TOK54) and all(cnt(t) == 1 and t in tail for t in NEW2)


def decision_ok(lines):
    return bool(sum(1 for l in lines if l.startswith('| D329 | 사용자 확정(권장안 위임) |')) == 1
                and sum(1 for l in lines if l.startswith('| D330 | 사용자 확정 |')) == 1
                and any(l.startswith('| D330 | 사용자 확정 |') and '"kdp 07 반영 계획 (Recommended)"' in l for l in lines))


def provenance_ok(rows, path, file_sha):
    pr = [r for r in rows if r[0] == path]
    return bool(len(pr) == 1 and len(pr[0]) == 7 and pr[0][1] == 'darwin01+authored' and pr[0][5].endswith('file SHA-256 ' + file_sha)
                and pr[0][6].split('; ') == [REC993[0], REC993P02[0], REC] and 'APSL-1.0.txt' in pr[0][4])


# ---- file parts ----
def probe_lines():
    runs, exps = K.commands(PROBE_NN)
    frozen = open(os.path.join('08_build/runs/tools', K.rid(PROBE_NN) + '.cmd')).read().split('\n')
    assert [l for l in frozen if l.startswith('RUN ')] == runs and [l for l in frozen if l.startswith('EXPECT ')] == exps
    return runs, exps


def lines_now():
    r, e = probe_lines()
    assert sha(BASE_CMD[0]).startswith(BASE_CMD[1])
    return adopt_lines(open(BASE_CMD[0]).read(), r, e)


def evidence_diff():
    ov = OVL['kdp']
    d = subprocess.run(['diff', '-u', '--label', PPC[0], '--label', ov, PPC[0], ov], capture_output=True)
    return d.returncode, d.stderr, d.stdout


def cmd_cmd():
    runs, exps = lines_now()
    p = os.path.join('08_build/runs/tools', RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 994 (D329, D330): the plan 992 m3p992-cc lines (267 objects; output prefix renamed only) and then the plan 993 p02 '
                'kdp_machdep.c -M and compile lines (output renamed only), from m3p994-stage\n')
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def check_probe_record(r, it, src):
    u = r['summary']['units']['kdp']
    return bool(r['plan'] == 993 and r['decision'] == ['D329'] and r['iteration'] == 'p' + it and r['summary']['global_ok'] is True
                and r['summary']['run']['run_ok'] is True and r['summary']['supported'] is False and r['summary']['text_data_supported'] is True
                and u['status'] == STATUS_WANT and u['supported'] is False and u['bss_only_unverified'] is True and u['text_data_supported'] is True
                and u['stderr_empty'] is True and u['source_sha256'] == shab(src))


def cmd_compare(out):
    import macho_obj
    import zerofill_sparc as Z
    import m5_sparc_minimon as MM
    assert out.endswith('.json') and not os.path.exists(out), out
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    r93, r93b = json.load(open(REC993[0])), json.load(open(REC993P02[0]))
    p01, p02 = open(K.cand(P01_NN), 'rb').read(), open(K.cand(PROBE_NN), 'rb').read()
    ovl = {u: open(OVL[u], 'rb').read() for u, k in UNITS}
    S['overlay_ok'] = all(shab(ovl[u]).startswith(OVL_SHA[u]) and ovl[u] == p02 and shab(p02) == r93b['summary']['units'][u]['source_sha256']
                          and p02.split(b'\n')[-280:] == p01.split(b'\n')[9:] and not os.path.exists('07_kernel/' + REL[u])
                          and not os.path.exists('07_kernel/v183.34/common/' + REL[u]) for u, k in UNITS)
    fp = [open(x).read() for x in FP994]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP_BASE).read() and sha(FP_BASE) == r93b['inputs'][FP_BASE]
    S['records_ok'] = (all(sha(x[0]).startswith(x[1]) for x in (REC992, REC993, REC993P02, REC923, REC964, REC981))
                       and check_probe_record(r93, P01_NN, p01) and check_probe_record(r93b, PROBE_NN, p02))
    prdir = {nn: os.path.join('08_build/runs', K.rid(nn)) for nn in (PROBE_NN, P01_NN)}
    S['probe_object_ok'] = all(sha(os.path.join(prdir[nn], 'out', probe_out(nn))).startswith(PROBE_OBJ[nn])
                               and sha(os.path.join(prdir[nn], 'out', probe_out(nn))) == r['summary']['units']['kdp']['object'][1]
                               for nn, r in ((PROBE_NN, r93b), (P01_NN, r93)))
    S['original_ok'] = K.original_ok(O)
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'overlay_ok', 'fingerprints_ok', 'records_ok', 'probe_object_ok', 'original_ok'))
    # stage and gates
    m = json.load(open(STAGE + '.manifest.json'))
    b = {e[0]: e for e in json.load(open(STAGE_992 + '.manifest.json'))['files']}
    f = {e[0]: e for e in m['files']}
    S['stage'] = dict(plan=m['plan'], base=m['base'], test_stage=m['test_stage'], files=len(m['files']), replaced=len(m['replaced']), added=len(m['added']),
                      precheck=[x['check'] for x in m['precheck']], precheck_ok=len(m['precheck']) == 3 and all(x['ok'] for x in m['precheck']),
                      differ_from_992=sorted(k for k in f if k in b and f[k][2] != b[k][2]), new_paths=sorted(set(f) - set(b)), gone=sorted(set(b) - set(f)),
                      manifest_sha256=sha(STAGE + '.manifest.json'))
    S['stage_ok'] = (m['plan'] == 994 and m['base'] == C3A.STAGE_809 and m['base_manifest_sha256'] == C3A.STAGE_809_SHA == sha(C3A.STAGE_809 + '.manifest.json')
                     and m['overlays'] == ['07_kernel/v183.34/common', '07_kernel/v183.34/sparc'] and m['test_stage'] == STAGE_992
                     and m['test_stage_manifest_sha256'] == STAGE_992_SHA == sha(STAGE_992 + '.manifest.json')
                     and (len(m['replaced']), len(m['added'])) == (73, 38) and all(m['added'].count(REL[u]) == 1 for u, k in UNITS)
                     and S['stage']['precheck_ok'] and all(f[REL[u]] == [REL[u], OVL[u], sha(OVL[u])] for u, k in UNITS)
                     and S['stage']['differ_from_992'] == [] and S['stage']['new_paths'] == sorted(REL.values())
                     and S['stage']['gone'] == [] and len(m['files']) == 920 and P.walk(STAGE) == {e[0]: e[2] for e in m['files']})
    g = json.load(open(GATES))
    g992 = json.load(open(GATES992))['gates']
    S['gates'] = {k: v['ok'] for k, v in g['gates'].items()}
    S['gates_ok'] = (g['plan'] == 994 and set(g['gates']) == set(g992) | {'sparc992'} and 'sparc992' not in g992 and len(g['gates']) == 82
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
    # the 267 objects and commands 0-531 against m3p992-cc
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
    # the earlier __bss candidates = the objects of m3p992-cc with a non-empty __bss (normalised names)
    others = others32(json.load(open(REC923[0])), json.load(open(REC964[0])), json.load(open(REC981[0])))
    nonempty = []
    for bn in bnames:
        ob = macho_obj.parse(open(os.path.join(bdir, 'out', bn), 'rb').read())
        if any((s['segname'], s['sectname']) == ('__DATA', '__bss') and s['size'] for s in ob['sections']):
            nonempty.append(KSA.norm(bn))
    S['bss_set'] = dict(base_nonempty=len(nonempty), candidates=len(others), missing=sorted(set(nonempty) - {KSA.norm(x[2]) for x in others}),
                        extra=sorted({KSA.norm(x[2]) for x in others} - set(nonempty)))
    S['bss_set_ok'] = len(nonempty) == N_OTHERS and not S['bss_set']['missing'] and not S['bss_set']['extra']
    # the unit
    plog = os.path.join(prdir[PROBE_NN], 'out', '_log')
    original_names = {y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT'}
    image_names = {y['name'] for y in O.img.o['symbols'] if not y['stab']}
    units = collections.OrderedDict()
    for j, (un, key) in enumerate(UNITS):
        k = n + 2 * j
        u = collections.OrderedDict(index=[k, k + 1])
        p = os.path.join(rdir, 'out', OUTNAME[un])
        dd = open(p, 'rb').read()
        u['object'] = [p, shab(dd)]
        pd = open(os.path.join(prdir[PROBE_NN], 'out', probe_out(PROBE_NN)), 'rb').read()
        p1d = open(os.path.join(prdir[P01_NN], 'out', probe_out(P01_NN)), 'rb').read()
        u['logs_equal_probe'] = VA.log(logd, k) == VA.log(plog, 0) and VA.log(logd, k + 1) == VA.log(plog, 1)
        u['stderr_empty'] = VA.log(logd, k)[0] == b'' and VA.log(logd, k + 1)[0] == b''
        u['cmd_status'] = [status[k][1], status[k + 1][1]] if chk['status'] else None
        ob = macho_obj.parse(dd)
        pob = macho_obj.parse(pd)
        p1ob = macho_obj.parse(p1d)
        u['code_equal_probe'] = CKD.obj_view(ob, dd)[0] == CKD.obj_view(pob, pd)[0]
        u['code_equal_p01'] = CKD.obj_view(ob, dd)[0] == CKD.obj_view(p1ob, p1d)[0]
        sa, sb = CKP.stab_list(ob), CKP.stab_list(pob)
        u['stabs'] = [len(sa), len(sb)]
        u['stab_differences'] = [[list(x), list(y)] for x, y in zip(sa, sb) if x != y][:10]
        u['file_equal_probe'] = dd == pd
        u['sections'] = [[s['segname'], s['sectname'], s['size'], s.get('nreloc')] for s in ob['sections']]
        syms = obj_symbols(ob)
        gt = K.gates(ob, syms, original_names, image_names)
        u['gates'] = gt
        sname = {s['index']: '%s,%s' % (s['segname'], s['sectname']) for s in ob['sections']}
        places = {kk: int(v, 16) for kk, v in K.want_places().items()}
        c = O.mod.compare(O.img, p, places, None, {'__TEXT,__text'})
        u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
        u['placements'] = {kk: (hex(x) if x is not None else None) for kk, x in c['placements'].items()}
        u['functions'] = [dict(names=x['names'], section=x['section'], range=x['object_range'], image_range=x['image_range'], verdict=x['verdict'],
                               bytes=x['byte_differences'], refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified']),
                               data_sections={sname[kk]: v for kk, v in sorted(x['data_sections'].items())}) for x in c['functions']]
        sec = lambda sg, sn: [s for s in ob['sections'] if (s['segname'], s['sectname']) == (sg, sn)]
        ds, cs = sec('__DATA', '__data'), sec('__TEXT', '__const')
        l1s = c.get('sections') or {}
        u['data'] = K.data_check_k(dd[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if len(ds) == 1 else None, ds[0]['relocs'] if len(ds) == 1 else [],
                                   O.img.read(K.DATA, K.ORIG_DATA_LEN), l1s.get('__DATA,__data'))
        u['const'] = K.const_check(dd[cs[0]['offset']:cs[0]['offset'] + cs[0]['size']] if len(cs) == 1 else None, cs[0]['relocs'] if len(cs) == 1 else [],
                                   O.img.read(K.CONST[0], K.CONST[1]), l1s.get('__TEXT,__const'))
        u['bss_relocs'] = RSA.bss_relocs(ob)
        u.update(K.judge(S['run_ok'] and u['cmd_status'] == ['0', '0'], True, True, gt, u['l1'], u['placements'], u['functions'], S['global_ok'],
                         u['data']['ok'], u['const']['ok'], u['stderr_empty'], u['bss_relocs']))
        z = Z.analyse(O, OUTNAME[un], p)
        over = MM.overlaps(z['candidate'], others) if 'candidate' in z else None
        checks_ok = bool(not z['problems'] and z.get('checks') and all(z['checks'].values()) and over == [])
        nd = bool(z.get('negative_check', {}).get('detected'))
        concl = Z.conclude(checks_ok, nd, Z.split_single(checks_ok, nd, z['records']))
        okb, cls = bss_classify(z, over, concl)
        u['bss'] = dict(candidate=[hex(x) for x in z.get('candidate', [])], references=z['references'], kinds=z['kinds'], problems=z['problems'],
                        checks=dict(z.get('checks', {})), overlapping=over, neighbours=KSA.neighbours(z.get('candidate'), others),
                        negative_check=z.get('negative_check'), scattered_addends=z.get('scattered_addends'), conclusion=concl, ok=okb,
                        classification=cls, records=z['records'])
        u['names'] = [nm for nm, a, s_ in K.U[un]['funcs'] if nm not in K.U[un]['local_text']]
        u['unnamed'] = [dict(address=hex(a), size=s_, provisional_name=nm) for nm, a, s_ in K.U[un]['funcs'] if nm in K.U[un]['local_text']]
        assert u['names'] == NAMES[un] and [(x['provisional_name'], int(x['address'], 16), x['size']) for x in u['unnamed']] == UNNAMED[un]
        u['ok'] = unit_ok(u)
        units[un] = u
    S['units'] = units
    S['units_ok'] = all(units[un]['ok'] for un, k in UNITS)
    before = json.load(open(REC992[0]))['summary']['m4_ledger']
    assert (before['accepted'], before['by_grade']) == LEDGER_BEFORE
    allnames = [nm for un, k in UNITS for nm in units[un]['names']]
    assert len(allnames) == 14 and len(set(allnames)) == 14
    added = collections.OrderedDict((nm, 'CODE+BSS_INFERRED' if S['units_ok'] else 'not accepted') for nm in allnames)
    acc, bg = ledger(LEDGER_BEFORE, allnames, S['units_ok'])
    S['m4_ledger'] = dict(added=added, before_accepted=before['accepted'], before_by_grade=before['by_grade'],
                          note=before['note'] + '; plan 994: kdp 14 (CODE+BSS_INFERRED; the unnamed statics 0xf009444c, 0xf009450c by address) '
                                                '(D329, D330)',
                          unnamed=[x for un, k in UNITS for x in units[un]['unnamed']], accepted=acc, by_grade=bg)
    # documents (own row and sentence only), notice lines, evidence diff
    prov = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l]
    S['provenance_ok'] = all(provenance_ok(prov, OVL[u], sha(OVL[u])) for u, k in UNITS)
    md = open('07_kernel/MODIFICATIONS.md', encoding='utf-8').read().split('\n')
    mr = {u: [l for l in md if '`v183.34/sparc/%s`' % REL[u] in l] for u, k in UNITS}
    S['modifications_ok'] = all(len(mr[u]) == 1 and mr[u][0].startswith('| 2026-12-07 | ') and 'plan 994 (D329, D330)' in mr[u][0]
                                and '`%s`' % EVD in mr[u][0] for u, k in UNITS)
    S['readme_ok'] = readme_sentence_ok(open(README, encoding='utf-8').read().split('\n'), open(README_BEFORE, encoding='utf-8').read().split('\n'))
    S['decision_ok'] = decision_ok(open('02_plan/DECISIONS.md', encoding='utf-8').read().split('\n'))
    ppc = open(PPC[0], 'rb').read()
    S['notice_ok'] = shab(ppc).startswith(PPC[1]) and all(notice_check(ovl[u], ppc) for u, k in UNITS)
    rcd, err, dout = evidence_diff()
    S['evidence_diff'] = dict(returncode=rcd, stderr=err.decode('latin1'), lines=dout.count(b'\n'), sha256=shab(dout))
    S['evidence_diff_ok'] = rcd == 1 and err == b'' and open(EVD, 'rb').read() == dout
    S['accepted'] = accept(S)
    here = os.path.dirname(os.path.abspath(__file__))
    files = list(OVL.values()) + [K.cand(PROBE_NN), K.cand(P01_NN), BASE_CMD[0], STAGE + '.manifest.json', STAGE_992 + '.manifest.json', GATES, GATES992,
                                  REC992[0], REC993[0], REC993P02[0], REC923[0], REC964[0], REC981[0], PPC[0], EVD,
                                  os.path.join('08_build/runs/tools', K.rid(PROBE_NN) + '.cmd'), os.path.join('08_build/runs/tools', K.rid(P01_NN) + '.cmd'),
                                  FP_BASE] + \
        [os.path.join(prdir[nn], 'out', probe_out(nn)) for nn in (PROBE_NN, P01_NN)] + list(FP994) + \
        [os.path.join('08_build/runs/tools', RUN + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'input.expected'),
         os.path.join(rdir, 'output.manifest'), README_BEFORE]
    files = list(collections.OrderedDict.fromkeys(files))
    json.dump(dict(plan=994, decisions=['D329', 'D330'], run=RUN, stage=STAGE, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={nm: sha(os.path.join(here, nm)) for nm in ('m4_sparc_kdpadopt.py', 'stage_sparc.py', 'm4_sparc_kdpm.py', 'm4_sparc_rsadopt.py',
                                                                    'm4_sparc_leadopt.py', 'm4_sparc_ksadopt.py', 'm4_sparc_c3adopt.py', 'm4_sparc_maadopt.py',
                                                                    'm4_sparc_ckd.py', 'm4_sparc_ckp.py', 'm4_sparc_sccs.py', 'm4_sparc_mdc.py',
                                                                    'zerofill_sparc.py', 'm5_sparc_minimon.py', 'm5_sparc_vuadopt.py', 'm5_sparc_vmkern.py',
                                                                    'm5_sparc_vmunix.py', 'm3_sparc_wide.py', 'm5_sparc_probe.py', 'l1_sparc.py',
                                                                    'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); 07 main tree unchanged; kdp_machdep.c follows Darwin 0.1 machdep/ppc/'
                          'kdp_machdep.c (APSL notice and the Apple/NeXT notice kept) where the original bytes agree and is written from the bytes '
                          'elsewhere (D024, D237, D330); the plan 993 p01 and p02 records keep the fixed wording of the plan 993 tool ("read for '
                          'structure only"), which plan 994.4 corrects: the function bodies follow the ppc text; the text, the data and the const '
                          'match, the zero-fill __bss cannot be compared by content and its place is inferred from the references (reference-'
                          'inferred, CODE+BSS_INFERRED); the fragment (plan 990.5) is a ledger clue, not a proven original object boundary; that '
                          '_kdp_printf belongs to the same file follows the ppc file (a clue); the owner of the COMMON _master_cpu is not decided; '
                          'the file, static and buffer names are provisional; the link order is left to the link',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict({k: S[k] for k in ACCEPT_KEYS}, accepted=S['accepted'], cohort=S['cohort'], bss_set=S['bss_set'],
                          evidence_diff=S['evidence_diff'],
                          units={un: dict(cmd_status=u['cmd_status'], status=u['status'], code_equal_probe=u['code_equal_probe'],
                                          code_equal_p01=u['code_equal_p01'], file_equal_probe=u['file_equal_probe'], stabs=u['stabs'],
                                          logs_equal_probe=u['logs_equal_probe'], l1=u['l1'], data=u['data'], const=u['const'], bss_relocs=u['bss_relocs'],
                                          bss={kk: v for kk, v in u['bss'].items() if kk != 'records'}, ok=u['ok']) for un, u in units.items()},
                          m4=dict(accepted=S['m4_ledger']['accepted'], by_grade=S['m4_ledger']['by_grade'], unnamed=S['m4_ledger']['unnamed'])),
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
