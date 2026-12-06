#!/usr/bin/env python3
"""m4_sparc_rsadopt.py -- plan 981 (D304, D305): the new SPARC overlay file 07_kernel/v183.34/sparc/src/bsd/dev/sparc/scsi_resource.c (= the
plan 980 p03 R1 text byte for byte) (stage_sparc.py --plan 981).  Run m3p981-cc recompiles from m3p981-stage the 259 objects of the plan 979
run m3p979-cc (output prefix V979__ -> V981__ only) and then the two plan 980 p03 R1 lines (the -M line unchanged: its source already is the
adoption path; the compile line differs only in its output, P980p03__R1__scsi_resource.o -> V981__S4_028__scsi_resource.o).  The 259 objects
must be file-identical to m3p979-cc with equal status and logs (commands 0-515).  The 07 file must be the plan 980 p03 R1 text.  The new object
must have the code view of its plan 980 p03 probe object (m4_sparc_ckd.obj_view; file and debug-entry equality recorded only), the probe's
logs 00 and 01 byte for byte with empty stderr, and the plan 980 judgement (m4_sparc_rdm original_ok, gates with the original and the image
names, data_check_s with the relocations and the L1 data section, l1 with the pinned places, the measured stderr_empty and __bss relocation
count): 'text and data supported, bss unverified'; its __bss is then placed by the plan 825 method (zerofill_sparc.analyse, unchanged; the
overlap with the 31 earlier SPARC candidates = the plan 923 record's 29 + ns_timer + the plan 964 machdep candidate; zerofill_sparc.conclude),
which must be 'reference-inferred' -> CODE+BSS_INFERRED (plan 964 K2 form; the L1 verdict stays NOT_MATCH).  The M4 ledger adds the twelve
named functions as CODE+BSS_INFERRED to the plan 979 totals; the three unnamed statics are listed by address.  SPARC only, compile only;
earlier tools are used, not changed.  Written on m4_sparc_sccadopt.py (plan 979) with the __bss parts of m4_sparc_ksadopt.py (plan 964); the
difference from m4_sparc_sccadopt.py is kept in scratch/p981/rsadopt-vs-sccadopt.diff.
  python3 10_tools/reconstruction/m4_sparc_rsadopt.py cmd | compare RECORD.json
"""
import sys, os, json, hashlib, collections, re

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vuadopt as VA
import m4_sparc_sccs as SC
import m4_sparc_maadopt as MAA
import m4_sparc_c3adopt as C3A
import m4_sparc_ksadopt as KSA
import m4_sparc_ckd as CKD
import m4_sparc_ckp as CKP
import m4_sparc_sccadopt as SCCA
import m4_sparc_rdm as RDM
from m5_sparc_vmkern import obj_symbols

RUN, STAGE = 'm3p981-cc', '08_build/runs/tools/m3p981-stage'
PREFIX = 'V981__'
BASE_RUN, BASE_PREFIX = 'm3p979-cc', 'V979__'
BASE_CMD = ('08_build/runs/tools/m3p979-cc.cmd', 'a94938ca')
BASE_N = (516, 259)
BASE_LAST = 'V979__S4_027__scsi_config.o'
UNITS = [('scsi_resource', 'S4_028')]
OUTNAME = {u: PREFIX + k + '__' + u + '.o' for u, k in UNITS}
REL = {u: RDM.U[u]['rel'] for u, k in UNITS}
OVL = {u: '07_kernel/v183.34/sparc/' + REL[u] for u, k in UNITS}
OVL_SHA = {'scsi_resource': '9fd5b4b0'}
PROBE_NN = '03'
PROBE_OBJ = {'scsi_resource': '18526bfb'}
NAMES = {'scsi_resource': ['_scsi_resalloc', '_scsi_pktalloc', '_scsi_dmaget', '_scsi_dmafree', '_scsi_resfree', '_scsi_rinit', '_scsi_addcmds',
                           '_scsi_std_pktalloc', '_scsi_std_pktfree', '_scsi_std_dmaget', '_scsi_std_dmafree', '_scsi_chkdma']}
UNNAMED = {'scsi_resource': [('_scsi_dma_callback', 0xf00b8d20, 168), ('_scsi_cbq_add', 0xf00b8e1c, 104), ('_scsi_cbq_remove', 0xf00b8e84, 56)]}
STAGE_979 = '08_build/runs/tools/m3p979-stage'
STAGE_979_SHA = 'd9bfa8f0dc4a188891222290f1b013b5b4d2f9b72e09bdc87f37072898d6a9bf'
GATES, GATES979 = '08_build/artifacts/m3p981/gates/gates.json', '08_build/artifacts/m3p979/gates/gates.json'
FP981 = ('08_build/artifacts/m3p981/tools-pre.txt', '08_build/artifacts/m3p981/tools-post.txt')
FP_BASE = '08_build/artifacts/m4p980/p03-tools-post.txt'
REC979 = ('09_validation/reconstruction/m4-sparc-scc-adopt-20261205.json', '6c983c5e')
REC980 = ('09_validation/reconstruction/m4-sparc-rdm-980-20261205.json', '3699641b')
REC923 = ('09_validation/reconstruction/m5-sparc-nstimer-adopt-20261117.json', '666911f2')
REC964 = ('09_validation/reconstruction/m4-sparc-ks-adopt-20261204.json', '455a47aa')
MACHDEP_OBJ = 'V964__S4_020__machdep.o'
REC = '09_validation/reconstruction/m4-sparc-rs-adopt-20261205.json'
README = '07_kernel/v183.34/README.md'
README_BEFORE = 'scratch/p981/README.md.before981'
ACCEPT_KEYS = ('global_ok', 'stage_ok', 'gates_ok', 'run_ok', 'cohort_ok', 'bss_set_ok', 'units_ok', 'provenance_ok', 'modifications_ok', 'readme_ok',
               'decision_ok')
TOK42 = tuple(SCCA.TOK40) + tuple(SCCA.NEW2)
NEW2 = ('`sparc/src/bsd/dev/sparc/scsi_resource.c`', '`--plan 981`')
LEDGER_BEFORE = (422, {'OBJECT_MATCH': 409, 'CODE_BSS_INFERRED': 13})
STATUS_WANT = 'text and data supported, bss unverified'
BSS_WANT = [0xf013179c, 0xf0131808]
N_OTHERS = 31


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def shab(b):
    return hashlib.sha256(b).hexdigest()


# ---- pure parts (tested by test_m4_sparc_rsadopt.py) ----
def probe_out(u):
    return RDM.out(PROBE_NN, u)


def r1_lines(runs, exps):
    """the R1 part of the plan 980 probe lines: the first two RUN lines and the first EXPECT line (m4_sparc_rdm writes R1 first)."""
    assert len(runs) == 4 and len(exps) == 2 and exps == ['EXPECT ' + RDM.out(PROBE_NN, u) for u in RDM.U]
    assert runs[0].split()[-1] == 'src/' + REL['scsi_resource'] and runs[1].split()[-1] == 'stage/' + probe_out('scsi_resource')
    return runs[:2], exps[:1]


def adopt_lines(base_text, p_runs, p_exps):
    """the m3p981-cc RUN and EXPECT lines: the m3p979-cc lines (V979__ -> V981__) and then the two plan 980 p03 R1 lines (-M unchanged, compile
    output renamed only) with their EXPECT line."""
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
    assert sum(l.count(BASE_PREFIX) for l in r + e) == 0 and sum(l.count('P980') for l in r + e) == 0
    return r, e


def accept(S):
    return bool(all(S.get(k) is True for k in ACCEPT_KEYS))


def bss_classify(z, overlapping, conclusion):
    """the __bss: the plan 825 analysis z (zerofill_sparc.analyse), the overlap names, the conclusion -> (ok, classification) (plan 964 form)."""
    ok = bool(not z.get('problems') and z.get('checks') and all(z['checks'].values()) and z.get('candidate') == BSS_WANT
              and overlapping == [] and (z.get('negative_check') or {}).get('detected') is True and conclusion == 'reference-inferred')
    return ok, ('CODE+BSS_INFERRED' if ok else None)


def unit_ok(u):
    """plan 964 K2 form: RDM 'text and data supported, bss unverified' (supported False, bss_only_unverified True, text_data_supported True)
    with the __bss classification CODE+BSS_INFERRED; the code view of the probe object, the probe logs byte for byte with empty stderr,
    statuses 0, data check."""
    return bool(u.get('code_equal_probe') is True and u.get('logs_equal_probe') is True and u.get('stderr_empty') is True
                and u.get('cmd_status') == ['0', '0'] and (u.get('data') or {}).get('ok') is True and u.get('status') == STATUS_WANT
                and u.get('supported') is False and u.get('bss_only_unverified') is True and u.get('text_data_supported') is True
                and (u.get('bss') or {}).get('classification') == 'CODE+BSS_INFERRED')


def ledger(before, names, ok):
    """the M4 ledger after plan 981: the plan 979 totals (accepted, by_grade) plus the named functions as CODE+BSS_INFERRED; None if not
    accepted."""
    acc, bg = before
    if not ok:
        return None, None
    nb = dict(bg)
    nb['CODE_BSS_INFERRED'] = nb['CODE_BSS_INFERRED'] + len(names)
    assert sum(nb.values()) == acc + len(names)
    return acc + len(names), nb


def others31(rec923, rec964):
    """the 31 earlier SPARC __bss candidates [(lo, hi, object)]: the plan 923 record's 29 + ns_timer (m4_sparc_ksadopt.bss_others) and the
    plan 964 machdep candidate."""
    o = KSA.bss_others(rec923)
    c = rec964['summary']['units']['machdep']['bss']['candidate']
    o = o + [(int(c[0], 16), int(c[1], 16), MACHDEP_OBJ)]
    assert len(o) == N_OTHERS and len({n for a, b, n in o}) == N_OTHERS
    return o


def bss_relocs(ob):
    """text relocations designating the __bss (the m4_sparc_rdm.compare_unit form, plan 963)."""
    import sparc_reloc as R
    tsec = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__TEXT', '__text')][0]
    bidx = [s['index'] for s in ob['sections'] if (s['segname'], s['sectname']) == ('__DATA', '__bss')]
    n = 0
    if bidx:
        for i, r, pair in R.entries(tsec['relocs']):
            if not r.get('extern') and r.get('symbolnum') == bidx[0]:
                n += 1
            elif r.get('scattered') and r.get('value') is not None and any(s['index'] == bidx[0] and s['addr'] <= r['value'] < s['addr'] + s['size']
                                                                            for s in ob['sections']):
                n += 1
    return n


def readme_sentence_ok(lines, before):
    """61 split entries; entry 46 = its plan 981 backup entry followed by the plan 981 sentence; the other entries unchanged; the 42 earlier tokens
    once each; the new path and --plan 981 once each, in the new tail."""
    if len(lines) != 61 or len(before) != 61 or lines[:45] != before[:45] or lines[46:] != before[46:] or not lines[45].startswith(before[45]):
        return False
    tail = lines[45][len(before[45]):]
    cnt = lambda s: sum(l.count(s) for l in lines)
    return tail.startswith(' 같은 묶음의 단위 R 은') and all(cnt(t) == 1 for t in TOK42) and all(cnt(t) == 1 and t in tail for t in NEW2)


# ---- file parts ----
def probe_lines():
    runs, exps = RDM.commands(PROBE_NN)
    frozen = open(os.path.join('08_build/runs/tools', RDM.rid(PROBE_NN) + '.cmd')).read().split('\n')
    assert [l for l in frozen if l.startswith('RUN ')] == runs and [l for l in frozen if l.startswith('EXPECT ')] == exps
    return r1_lines(runs, exps)


def lines_now():
    r, e = probe_lines()
    assert sha(BASE_CMD[0]).startswith(BASE_CMD[1])
    return adopt_lines(open(BASE_CMD[0]).read(), r, e)


def cmd_cmd():
    runs, exps = lines_now()
    p = os.path.join('08_build/runs/tools', RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 981 (D304, D305): the plan 979 m3p979-cc lines (259 objects; output prefix renamed only) and then the plan 980 p03 '
                'R1 scsi_resource.c -M and compile lines (output renamed only), from m3p981-stage\n')
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def cmd_compare(out):
    import macho_obj
    import zerofill_sparc as Z
    import m5_sparc_minimon as MM
    assert out.endswith('.json') and not os.path.exists(out), out
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    r80 = json.load(open(REC980[0]))
    p03 = {u: open(RDM.cand(PROBE_NN, u), 'rb').read() for u, k in UNITS}
    ovl = {u: open(OVL[u], 'rb').read() for u, k in UNITS}
    S['overlay_ok'] = all(shab(ovl[u]).startswith(OVL_SHA[u]) and shab(ovl[u]) == shab(p03[u]) == r80['summary']['units'][u]['source_sha256']
                          and ovl[u] == p03[u] and not os.path.exists('07_kernel/' + REL[u]) and not os.path.exists('07_kernel/v183.34/common/' + REL[u])
                          for u, k in UNITS)
    fp = [open(x).read() for x in FP981]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP_BASE).read() and sha(FP_BASE) == r80['inputs'][FP_BASE]
    S['records_ok'] = (sha(REC979[0]).startswith(REC979[1]) and sha(REC980[0]).startswith(REC980[1]) and sha(REC923[0]).startswith(REC923[1])
                       and sha(REC964[0]).startswith(REC964[1])
                       and r80['summary']['supported'] is False and r80['summary']['global_ok'] is True and r80['summary']['run']['run_ok'] is True
                       and r80['iteration'] == 'p' + PROBE_NN and r80['plan'] == 980 and r80['decision'] == ['D304']
                       and all(r80['summary']['units'][u]['status'] == STATUS_WANT and r80['summary']['units'][u]['supported'] is False
                               and r80['summary']['units'][u]['bss_only_unverified'] is True and r80['summary']['units'][u]['text_data_supported'] is True
                               and r80['summary']['units'][u]['stderr_empty'] is True for u, k in UNITS))
    prdir = os.path.join('08_build/runs', RDM.rid(PROBE_NN))
    S['probe_object_ok'] = all(sha(os.path.join(prdir, 'out', probe_out(u))).startswith(PROBE_OBJ[u])
                               and sha(os.path.join(prdir, 'out', probe_out(u))) == r80['summary']['units'][u]['object'][1] for u, k in UNITS)
    S['original_ok'] = RDM.original_ok(O)
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'overlay_ok', 'fingerprints_ok', 'records_ok', 'probe_object_ok', 'original_ok'))
    # stage and gates
    m = json.load(open(STAGE + '.manifest.json'))
    b = {e[0]: e for e in json.load(open(STAGE_979 + '.manifest.json'))['files']}
    f = {e[0]: e for e in m['files']}
    S['stage'] = dict(plan=m['plan'], base=m['base'], test_stage=m['test_stage'], files=len(m['files']), replaced=len(m['replaced']), added=len(m['added']),
                      precheck=[x['check'] for x in m['precheck']], precheck_ok=len(m['precheck']) == 3 and all(x['ok'] for x in m['precheck']),
                      differ_from_979=sorted(k for k in f if k in b and f[k][2] != b[k][2]), new_paths=sorted(set(f) - set(b)), gone=sorted(set(b) - set(f)),
                      manifest_sha256=sha(STAGE + '.manifest.json'))
    S['stage_ok'] = (m['plan'] == 981 and m['base'] == C3A.STAGE_809 and m['base_manifest_sha256'] == C3A.STAGE_809_SHA == sha(C3A.STAGE_809 + '.manifest.json')
                     and m['overlays'] == ['07_kernel/v183.34/common', '07_kernel/v183.34/sparc'] and m['test_stage'] == STAGE_979
                     and m['test_stage_manifest_sha256'] == STAGE_979_SHA == sha(STAGE_979 + '.manifest.json')
                     and (len(m['replaced']), len(m['added'])) == (73, 30) and all(m['added'].count(REL[u]) == 1 for u, k in UNITS)
                     and S['stage']['precheck_ok'] and all(f[REL[u]] == [REL[u], OVL[u], sha(OVL[u])] for u, k in UNITS)
                     and S['stage']['differ_from_979'] == [] and S['stage']['new_paths'] == sorted(REL.values())
                     and S['stage']['gone'] == [] and len(m['files']) == 912 and P.walk(STAGE) == {e[0]: e[2] for e in m['files']})
    g = json.load(open(GATES))
    g979 = json.load(open(GATES979))['gates']
    S['gates'] = {k: v['ok'] for k, v in g['gates'].items()}
    S['gates_ok'] = (g['plan'] == 981 and set(g['gates']) == set(g979) | {'sparc979'} and 'sparc979' not in g979 and len(g['gates']) == 78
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
    # the 259 objects and commands 0-515 against m3p979-cc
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
    # the earlier __bss candidates = the objects of m3p979-cc with a non-empty __bss (normalised names)
    others = others31(json.load(open(REC923[0])), json.load(open(REC964[0])))
    nonempty = []
    for bn in bnames:
        ob = macho_obj.parse(open(os.path.join(bdir, 'out', bn), 'rb').read())
        if any((s['segname'], s['sectname']) == ('__DATA', '__bss') and s['size'] for s in ob['sections']):
            nonempty.append(KSA.norm(bn))
    S['bss_set'] = dict(base_nonempty=len(nonempty), candidates=len(others), missing=sorted(set(nonempty) - {KSA.norm(x[2]) for x in others}),
                        extra=sorted({KSA.norm(x[2]) for x in others} - set(nonempty)))
    S['bss_set_ok'] = len(nonempty) == N_OTHERS and not S['bss_set']['missing'] and not S['bss_set']['extra']
    # the unit
    plog = os.path.join(prdir, 'out', '_log')
    original_names = {y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT'}
    image_names = {y['name'] for y in O.img.o['symbols'] if not y['stab']}
    units = collections.OrderedDict()
    for j, (un, key) in enumerate(UNITS):
        k = n + 2 * j
        u = collections.OrderedDict(index=[k, k + 1])
        p = os.path.join(rdir, 'out', OUTNAME[un])
        dd = open(p, 'rb').read()
        u['object'] = [p, shab(dd)]
        pd = open(os.path.join(prdir, 'out', probe_out(un)), 'rb').read()
        u['logs_equal_probe'] = VA.log(logd, k) == VA.log(plog, 2 * j) and VA.log(logd, k + 1) == VA.log(plog, 2 * j + 1)
        u['stderr_empty'] = VA.log(logd, k)[0] == b'' and VA.log(logd, k + 1)[0] == b''
        u['cmd_status'] = [status[k][1], status[k + 1][1]] if chk['status'] else None
        ob = macho_obj.parse(dd)
        pob = macho_obj.parse(pd)
        u['code_equal_probe'] = CKD.obj_view(ob, dd)[0] == CKD.obj_view(pob, pd)[0]
        sa, sb = CKP.stab_list(ob), CKP.stab_list(pob)
        u['stabs'] = [len(sa), len(sb)]
        u['stab_differences'] = [[list(x), list(y)] for x, y in zip(sa, sb) if x != y][:10]
        u['file_equal_probe'] = dd == pd
        u['sections'] = [[s['segname'], s['sectname'], s['size'], s.get('nreloc')] for s in ob['sections']]
        syms = obj_symbols(ob)
        gt = RDM.gates(ob, syms, un, original_names, image_names)
        u['gates'] = gt
        sname = {s['index']: '%s,%s' % (s['segname'], s['sectname']) for s in ob['sections']}
        places = {kk: int(v, 16) for kk, v in RDM.want_places(un).items()}
        c = O.mod.compare(O.img, p, places, None, {'__TEXT,__text'})
        u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
        u['placements'] = {kk: (hex(x) if x is not None else None) for kk, x in c['placements'].items()}
        u['functions'] = [dict(names=x['names'], section=x['section'], range=x['object_range'], image_range=x['image_range'], verdict=x['verdict'],
                               bytes=x['byte_differences'], refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified']),
                               data_sections={sname[kk]: v for kk, v in sorted(x['data_sections'].items())}) for x in c['functions']]
        ds = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__DATA', '__data')]
        l1d = (c.get('sections') or {}).get('__DATA,__data')
        u['data'] = RDM.data_check_s(dd[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if len(ds) == 1 else None, ds[0]['relocs'] if len(ds) == 1 else [],
                                     O.img.read(RDM.DATA, RDM.ORIG_DATA_LEN), l1d)
        u['bss_relocs'] = bss_relocs(ob)
        u.update(RDM.judge(S['run_ok'] and u['cmd_status'] == ['0', '0'], True, True, gt, u['l1'], u['placements'], u['functions'], un, S['global_ok'],
                           u['data']['ok'], u['stderr_empty'], u['bss_relocs']))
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
        u['names'] = [nm for nm, a, s_ in RDM.U[un]['funcs'] if nm not in RDM.U[un]['local_text']]
        u['unnamed'] = [dict(address=hex(a), size=s_, provisional_name=nm) for nm, a, s_ in RDM.U[un]['funcs'] if nm in RDM.U[un]['local_text']]
        assert u['names'] == NAMES[un] and [(x['provisional_name'], int(x['address'], 16), x['size']) for x in u['unnamed']] == UNNAMED[un]
        u['ok'] = unit_ok(u)
        units[un] = u
    S['units'] = units
    S['units_ok'] = all(units[un]['ok'] for un, k in UNITS)
    before = json.load(open(REC979[0]))['summary']['m4_ledger']
    assert (before['accepted'], before['by_grade']) == LEDGER_BEFORE
    allnames = [nm for un, k in UNITS for nm in units[un]['names']]
    assert len(allnames) == 12 and len(set(allnames)) == 12
    added = collections.OrderedDict((nm, 'CODE+BSS_INFERRED' if S['units_ok'] else 'not accepted') for nm in allnames)
    acc, bg = ledger(LEDGER_BEFORE, allnames, S['units_ok'])
    S['m4_ledger'] = dict(added=added, before_accepted=before['accepted'], before_by_grade=before['by_grade'],
                          note=before['note'] + '; plan 981: scsi_resource 12 (CODE+BSS_INFERRED; the unnamed statics 0xf00b8d20, 0xf00b8e1c, '
                                                '0xf00b8e84 by address) (D304, D305)',
                          unnamed=[x for un, k in UNITS for x in units[un]['unnamed']], accepted=acc, by_grade=bg)
    # documents (own row and sentence only)
    prov = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l]
    pr = {u: [r for r in prov if r[0] == OVL[u]] for u, k in UNITS}
    S['provenance_ok'] = all(len(pr[u]) == 1 and len(pr[u][0]) == 7 and pr[u][0][1] == 'authored' and pr[u][0][5].endswith('file SHA-256 ' + sha(OVL[u]))
                             and pr[u][0][6].split('; ') == [REC980[0], REC] for u, k in UNITS)
    md = open('07_kernel/MODIFICATIONS.md', encoding='utf-8').read().split('\n')
    mr = {u: [l for l in md if '`v183.34/sparc/%s`' % REL[u] in l] for u, k in UNITS}
    S['modifications_ok'] = all(len(mr[u]) == 1 and mr[u][0].startswith('| 2026-12-05 | ') and 'plan 981 (D304, D305)' in mr[u][0] for u, k in UNITS)
    S['readme_ok'] = readme_sentence_ok(open(README, encoding='utf-8').read().split('\n'), open(README_BEFORE, encoding='utf-8').read().split('\n'))
    dl = open('02_plan/DECISIONS.md', encoding='utf-8').read().split('\n')
    S['decision_ok'] = (all(sum(1 for l in dl if l.startswith('| %s | 사용자 확정 |' % x)) == 1 for x in ('D304', 'D305'))
                        and any(l.startswith('| D304 | 사용자 확정 |') and '"R/D 단위 바이트 탐침"' in l for l in dl)
                        and any(l.startswith('| D305 | 사용자 확정 |') and '"R1 07 반영 계획 (Recommended)"' in l for l in dl))
    S['accepted'] = accept(S)
    here = os.path.dirname(os.path.abspath(__file__))
    files = list(OVL.values()) + [RDM.cand(PROBE_NN, u) for u, k in UNITS] + [BASE_CMD[0], STAGE + '.manifest.json', STAGE_979 + '.manifest.json', GATES,
                                                                              GATES979, REC979[0], REC980[0], REC923[0], REC964[0],
                                                                              os.path.join('08_build/runs/tools', RDM.rid(PROBE_NN) + '.cmd'), FP_BASE] + \
        [os.path.join(prdir, 'out', probe_out(u)) for u, k in UNITS] + list(FP981) + \
        [os.path.join('08_build/runs/tools', RUN + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'input.expected'),
         os.path.join(rdir, 'output.manifest'), README_BEFORE]
    files = list(collections.OrderedDict.fromkeys(files))
    json.dump(dict(plan=981, decisions=['D304', 'D305'], run=RUN, stage=STAGE, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={nm: sha(os.path.join(here, nm)) for nm in ('m4_sparc_rsadopt.py', 'stage_sparc.py', 'm4_sparc_rdm.py', 'm4_sparc_sccadopt.py',
                                                                    'm4_sparc_ksadopt.py', 'm4_sparc_c3adopt.py', 'm4_sparc_maadopt.py', 'm4_sparc_ckd.py',
                                                                    'm4_sparc_ckp.py', 'm4_sparc_sccs.py', 'm4_sparc_mdc.py', 'zerofill_sparc.py',
                                                                    'm5_sparc_minimon.py', 'm5_sparc_vuadopt.py', 'm5_sparc_vmkern.py', 'm5_sparc_vmunix.py',
                                                                    'm3_sparc_wide.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py',
                                                                    'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); 07 main tree unchanged; scsi_resource.c is written from the original bytes '
                          '(D024, D237); the text and the data match, the zero-fill __bss cannot be compared by content and its place is inferred from '
                          'the references (reference-inferred, CODE+BSS_INFERRED); the unit R (plan 975.2) is a clue, not a proven original object '
                          'boundary; the forms with and without _scsi_chkdma both match, so the owner of _scsi_chkdma is not decided (D305 chose the '
                          'form with it), nor whether the tables (D) belong to the same file; the source order is a hypothesis supported by the bytes; '
                          'the owners of the commons and of _dvmasize are not decided; the file, structure, field, static and variable names are '
                          'provisional; the link order is left to the link',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict({k: S[k] for k in ACCEPT_KEYS}, accepted=S['accepted'], cohort=S['cohort'], bss_set=S['bss_set'],
                          units={un: dict(cmd_status=u['cmd_status'], status=u['status'], code_equal_probe=u['code_equal_probe'],
                                          file_equal_probe=u['file_equal_probe'], stabs=u['stabs'], logs_equal_probe=u['logs_equal_probe'], l1=u['l1'],
                                          data=u['data'], bss_relocs=u['bss_relocs'],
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
