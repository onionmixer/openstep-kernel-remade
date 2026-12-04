#!/usr/bin/env python3
"""m4_sparc_ksadopt.py -- plan 964 (D277, D278, D279): the two new SPARC overlay files 07_kernel/v183.34/sparc/src/machdep/sparc/kern_softint.c
(= the plan 963 p02 text) and .../machdep.c (= the plan 963 p02 text with the trailing blanks of four notice lines restored, D279)
(stage_sparc.py --plan 964).  Run m3p964-cc recompiles from m3p964-stage the 250 objects of the plan 961 run m3p961-cc (output prefix
V961__ -> V964__ only) and then the four plan 963 p02 lines (both -M lines unchanged: their sources already are the adoption paths; each compile
line differs only in its output, P963p02__K1__kern_softint.o -> V964__S4_019__kern_softint.o, P963p02__K2__machdep.o -> V964__S4_020__machdep.o).
The 250 objects must be file-identical to m3p961-cc with equal status and logs (commands 0-497).  Each new object must have the code view of its
plan 963 p02 probe object (m4_sparc_ckd.obj_view; file and debug-entry equality recorded only), the probe's logs byte for byte with empty stderr,
and the plan 963 judgement (m4_sparc_ksm gates, data check, l1 with the pinned places): K1 'supported'; K2 'text and data supported, bss
unverified' plus its __bss placed by the plan 825 method (zerofill_sparc.analyse, unchanged; then the overlap with the 30 earlier SPARC
candidates of the plan 923 record and the conclusion zerofill_sparc.conclude), which must be 'reference-inferred' -> CODE+BSS_INFERRED
(the L1 verdict stays NOT_MATCH).  SPARC only, compile only; earlier tools are used, not changed.
  python3 10_tools/reconstruction/m4_sparc_ksadopt.py cmd | compare RECORD.json
"""
import sys, os, json, hashlib, collections, re

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vuadopt as VA
import m4_sparc_sccs as SC
import m4_sparc_maadopt as MAA
import m4_sparc_c3adopt as C3A
import m4_sparc_ckd as CKD
import m4_sparc_ckp as CKP
import m4_sparc_ksm as KSM
from m5_sparc_vmkern import obj_symbols

RUN, STAGE = 'm3p964-cc', '08_build/runs/tools/m3p964-stage'
PREFIX = 'V964__'
BASE_RUN, BASE_PREFIX = 'm3p961-cc', 'V961__'
BASE_CMD = ('08_build/runs/tools/m3p961-cc.cmd', '92d6cb7a5825f3a8cd8ec184eb8cb57d781a579c6d63eb8e9e428e03bb31c200')
BASE_N = (498, 250)
BASE_LAST = 'V961__S4_018__zsasm.o'
UNITS = [('kern_softint', 'S4_019'), ('machdep', 'S4_020')]
OUTNAME = {u: PREFIX + k + '__' + u + '.o' for u, k in UNITS}
REL = {u: KSM.U[u]['rel'] for u, k in UNITS}
OVL = {u: '07_kernel/v183.34/sparc/' + REL[u] for u, k in UNITS}
OVL_SHA = {'kern_softint': 'd522f97d70c885e5f5bd4a8235e099e11f6123b904dbb85d2d87763e249bb4c4',
           'machdep': 'a94475ce0e4652f6f63120fae341664a9d8ba0a5424be78c2febe9a956684720'}
P02_SHA = {'kern_softint': 'd522f97d70c885e5f5bd4a8235e099e11f6123b904dbb85d2d87763e249bb4c4',
           'machdep': 'd9f17c3d4ddd3d1e5e626605425efd39e7a9c6d68194908af82f3ca21523cf17'}
BLANK_LINES = [14, 27, 35, 43]                     # D279: machdep.c lines whose trailing blank is restored
PROBE_NN = '02'
PROBE_OBJ = {'kern_softint': 'a2a63a20cfce5e1e9d2d04cd9829312592a55d28fd5950cf6aff45dd628c008c',
             'machdep': 'aa46a5e68fcd031f869bbfef36a051ef86588e10b44a08c0134dd9d22a88daea'}
STAGE_961 = '08_build/runs/tools/m3p961-stage'
STAGE_961_SHA = 'c3eebf3b61432a8ebdc3abd5ac923b19846fcb4fc006b51ba382fb955ed127b5'
GATES, GATES961 = '08_build/artifacts/m3p964/gates/gates.json', '08_build/artifacts/m3p961/gates/gates.json'
FP964 = ('08_build/artifacts/m3p964/tools-pre.txt', '08_build/artifacts/m3p964/tools-post.txt')
FP_BASE = '08_build/artifacts/m4p963/p02-tools-post.txt'
REC961 = ('09_validation/reconstruction/m4-sparc-c3-adopt-20261203.json', '9123648b')
REC963 = ('09_validation/reconstruction/m4-sparc-ksm-963-20261204.json', '915f99d2')
REC923 = ('09_validation/reconstruction/m5-sparc-nstimer-adopt-20261117.json', '666911f21ae061ef2321c0300af83b9b420c10c7e43a93106afe1c7a0bff3094')
NSTIMER_OBJ = 'L2_338__ns_timer.o'
TOOLS_REF = '08_build/runs/m3p832-cc/tools.actual'
REC = '09_validation/reconstruction/m4-sparc-ks-adopt-20261204.json'
README = '07_kernel/v183.34/README.md'
README_BEFORE = 'scratch/p964/README.md.before964'
ACCEPT_KEYS = ('global_ok', 'stage_ok', 'gates_ok', 'run_ok', 'cohort_ok', 'bss_set_ok', 'units_ok', 'provenance_ok', 'modifications_ok', 'readme_ok',
               'decision_ok')
TOK26 = tuple(C3A.TOK23) + tuple(C3A.NEW3)
NEW3 = ('`sparc/src/machdep/sparc/kern_softint.c`', '`sparc/src/machdep/sparc/machdep.c`', '`--plan 964`')
KIND = {'kern_softint': 'authored', 'machdep': 'authored+nextmach+darwin01'}
BSS_WANT = [0xf0131498, 0xf013149c]
STATUS_WANT = {'kern_softint': 'supported', 'machdep': 'text and data supported, bss unverified'}
GRADE = {'kern_softint': 'OBJECT_MATCH', 'machdep': 'CODE+BSS_INFERRED'}


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def shab(b):
    return hashlib.sha256(b).hexdigest()


# ---- pure parts (tested by test_m4_sparc_ksadopt.py) ----
def probe_out(u):
    return KSM.out(PROBE_NN, u)


def adopt_lines(base_text, p_runs, p_exps):
    """the m3p964-cc RUN and EXPECT lines: the m3p961-cc lines (V961__ -> V964__) and then the four plan 963 p02 lines (-M unchanged, compile
    output renamed only) with their two EXPECT lines."""
    Ls = base_text.split('\n')
    assert Ls[0].startswith('# ') and sum(1 for l in Ls if l.startswith('#')) == 1 and all(l.startswith(('RUN ', 'EXPECT ', '# ')) or l == '' for l in Ls)
    br, be = [l for l in Ls if l.startswith('RUN ')], [l for l in Ls if l.startswith('EXPECT ')]
    assert (len(br), len(be)) == BASE_N
    assert br[-1].endswith(' -o stage/' + BASE_LAST) and be[-1] == 'EXPECT ' + BASE_LAST
    assert len(p_runs) == 4 and p_exps == ['EXPECT ' + probe_out(u) for u, k in UNITS]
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
    assert len(r) == BASE_N[0] + 4 and len(e) == BASE_N[1] + 2 and len(set(e)) == len(e)
    assert sum(l.count(BASE_PREFIX) for l in r + e) == 0 and sum(l.count('P963') for l in r + e) == 0
    return r, e


def accept(S):
    return bool(all(S.get(k) is True for k in ACCEPT_KEYS))


def blanks_restored(new, old):
    """new = old with a trailing blank added at the end of exactly the BLANK_LINES lines (1-based), each '/*' or ' *'."""
    a, b = new.split(b'\n'), old.split(b'\n')
    return (len(a) == len(b) and [i + 1 for i in range(len(a)) if a[i] != b[i]] == BLANK_LINES
            and all(a[i - 1] == b[i - 1] + b' ' and b[i - 1] in (b'/*', b' *') for i in BLANK_LINES))


def bss_classify(z, overlapping, conclusion):
    """K2 __bss: the plan 825 analysis z (zerofill_sparc.analyse), the overlap names, the conclusion -> (ok, classification)."""
    ok = bool(not z.get('problems') and z.get('checks') and all(z['checks'].values()) and z.get('candidate') == BSS_WANT
              and overlapping == [] and z['negative_check']['detected'] is True and conclusion == 'reference-inferred')
    return ok, ('CODE+BSS_INFERRED' if ok else None)


def unit_ok(unit, u):
    """K1: KSM 'supported'; K2: KSM 'text and data supported, bss unverified' with the __bss classification CODE+BSS_INFERRED; both: code view
    of the probe object, probe logs byte for byte with empty stderr, statuses 0, data check."""
    common = (u.get('code_equal_probe') is True and u.get('logs_equal_probe') is True and u.get('stderr_empty') is True
              and u.get('cmd_status') == ['0', '0'] and (u.get('data') or {}).get('ok') is True and u.get('status') == STATUS_WANT[unit])
    if unit == 'kern_softint':
        return bool(common and u.get('supported') is True)
    return bool(common and u.get('supported') is False and u.get('bss_only_unverified') is True and u.get('text_data_supported') is True
                and (u.get('bss') or {}).get('classification') == 'CODE+BSS_INFERRED')


def readme_sentence_ok(lines, before):
    """61 split entries; entry 46 = its plan 964 backup entry followed by the plan 964 sentence; the other entries unchanged; the 26 earlier tokens
    once each; the two new paths and --plan 964 once each, in the new tail."""
    if len(lines) != 61 or len(before) != 61 or lines[:45] != before[:45] or lines[46:] != before[46:] or not lines[45].startswith(before[45]):
        return False
    tail = lines[45][len(before[45]):]
    cnt = lambda s: sum(l.count(s) for l in lines)
    return tail.startswith(' `kern_softint` 구간 묶음') and all(cnt(t) == 1 for t in TOK26) and all(cnt(t) == 1 and t in tail for t in NEW3)


def bss_others(rec923):
    """the 30 earlier SPARC __bss candidates [(lo, hi, object)]: the plan 923 record's bss_others (29) and its own candidate (ns_timer)."""
    o = [(int(a, 16) if isinstance(a, str) else a, int(b, 16) if isinstance(b, str) else b, n) for a, b, n in rec923['bss_others']]
    c = rec923['summary']['bss']['candidate']
    o.append((int(c[0], 16), int(c[1], 16), NSTIMER_OBJ))
    assert len(o) == 30 and len({n for a, b, n in o}) == 30
    return o


def neighbours(cand, others):
    """the nearest earlier candidate below (hi <= cand lo) and above (lo >= cand hi), as [lo, hi, name] in hex."""
    if not cand:
        return None
    lo_ = [o for o in others if o[1] <= cand[0]]
    hi_ = [o for o in others if o[0] >= cand[1]]
    f = lambda o: [hex(o[0]), hex(o[1]), o[2]]
    return dict(below=f(max(lo_, key=lambda o: o[1])) if lo_ else None, above=f(min(hi_, key=lambda o: o[0])) if hi_ else None)


def norm(name):
    return re.sub(r'^V\d+__', '', name)


# ---- file parts ----
def probe_lines():
    runs, exps = KSM.commands(PROBE_NN)
    frozen = open(os.path.join('08_build/runs/tools', KSM.rid(PROBE_NN) + '.cmd')).read().split('\n')
    assert [l for l in frozen if l.startswith('RUN ')] == runs and [l for l in frozen if l.startswith('EXPECT ')] == exps
    return runs, exps


def lines_now():
    r, e = probe_lines()
    assert sha(BASE_CMD[0]) == BASE_CMD[1]
    return adopt_lines(open(BASE_CMD[0]).read(), r, e)


def cmd_cmd():
    runs, exps = lines_now()
    p = os.path.join('08_build/runs/tools', RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 964 (D277, D278, D279): the plan 961 m3p961-cc lines (250 objects; output prefix renamed only) and then the plan 963 p02 '
                'kern_softint.c and machdep.c -M and compile lines (outputs renamed only), from m3p964-stage\n')
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def bss_relocs(ob):
    import sparc_reloc as R
    bidx = [s['index'] for s in ob['sections'] if (s['segname'], s['sectname']) == ('__DATA', '__bss')]
    tsec = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__TEXT', '__text')][0]
    n = 0
    if bidx:
        for i, r, pair in R.entries(tsec['relocs']):
            if not r.get('scattered') and not r.get('extern') and r.get('symbolnum') == bidx[0]:
                n += 1
            elif r.get('scattered') and any(s['index'] == bidx[0] and s['addr'] <= r['value'] < s['addr'] + s['size'] for s in ob['sections']):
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
    r963 = json.load(open(REC963[0]))
    p02 = {u: open(KSM.cand(PROBE_NN, u), 'rb').read() for u, k in UNITS}
    ovl = {u: open(OVL[u], 'rb').read() for u, k in UNITS}
    S['overlay_ok'] = (all(shab(ovl[u]) == OVL_SHA[u] and shab(p02[u]) == P02_SHA[u] == r963['summary']['units'][u]['source_sha256']
                           and not os.path.exists('07_kernel/' + REL[u]) and not os.path.exists('07_kernel/v183.34/common/' + REL[u]) for u, k in UNITS)
                       and ovl['kern_softint'] == p02['kern_softint'] and blanks_restored(ovl['machdep'], p02['machdep']))
    fp = [open(x).read() for x in FP964]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP_BASE).read() and sha(FP_BASE) == r963['inputs'][FP_BASE]
    S['records_ok'] = (sha(REC961[0]).startswith(REC961[1]) and sha(REC963[0]).startswith(REC963[1]) and sha(REC923[0]) == REC923[1]
                       and r963['summary']['status'] == STATUS_WANT and r963['summary']['global_ok'] is True and r963['iteration'] == 'p' + PROBE_NN)
    S['probe_objects_ok'] = all(sha(os.path.join('08_build/runs', KSM.rid(PROBE_NN), 'out', probe_out(u))) == PROBE_OBJ[u]
                                == r963['summary']['units'][u]['object'][1] for u, k in UNITS)
    S['original_ok'] = KSM.original_ok(O)
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'overlay_ok', 'fingerprints_ok', 'records_ok', 'probe_objects_ok', 'original_ok'))
    # stage and gates
    m = json.load(open(STAGE + '.manifest.json'))
    b = {e[0]: e for e in json.load(open(STAGE_961 + '.manifest.json'))['files']}
    f = {e[0]: e for e in m['files']}
    S['stage'] = dict(plan=m['plan'], base=m['base'], test_stage=m['test_stage'], files=len(m['files']), replaced=len(m['replaced']), added=len(m['added']),
                      precheck=[x['check'] for x in m['precheck']], precheck_ok=len(m['precheck']) == 6 and all(x['ok'] for x in m['precheck']),
                      differ_from_961=sorted(k for k in f if k in b and f[k][2] != b[k][2]), new_paths=sorted(set(f) - set(b)), gone=sorted(set(b) - set(f)),
                      manifest_sha256=sha(STAGE + '.manifest.json'))
    S['stage_ok'] = (m['plan'] == 964 and m['base'] == C3A.STAGE_809 and m['base_manifest_sha256'] == C3A.STAGE_809_SHA == sha(C3A.STAGE_809 + '.manifest.json')
                     and m['overlays'] == ['07_kernel/v183.34/common', '07_kernel/v183.34/sparc'] and m['test_stage'] == STAGE_961
                     and m['test_stage_manifest_sha256'] == STAGE_961_SHA == sha(STAGE_961 + '.manifest.json')
                     and (len(m['replaced']), len(m['added'])) == (73, 22) and all(m['added'].count(REL[u]) == 1 for u, k in UNITS) and S['stage']['precheck_ok']
                     and all(f[REL[u]] == [REL[u], OVL[u], sha(OVL[u])] for u, k in UNITS) and S['stage']['differ_from_961'] == []
                     and S['stage']['new_paths'] == sorted(REL.values()) and S['stage']['gone'] == [] and P.walk(STAGE) == {e[0]: e[2] for e in m['files']})
    g = json.load(open(GATES))
    g961 = json.load(open(GATES961))['gates']
    S['gates'] = {k: v['ok'] for k, v in g['gates'].items()}
    S['gates_ok'] = (g['plan'] == 964 and set(g['gates']) == set(g961) | {'sparc961'} and 'sparc961' not in g961 and all(v['ok'] for v in g['gates'].values()))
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
    chk['tools'] = open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read() == open(TOOLS_REF).read()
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
    # the 250 objects and commands 0-497 against m3p961-cc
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
    # the earlier __bss candidates = the objects of m3p961-cc with a non-empty __bss (normalised names)
    r923 = json.load(open(REC923[0]))
    others = bss_others(r923)
    nonempty = []
    for bn in bnames:
        ob = macho_obj.parse(open(os.path.join(bdir, 'out', bn), 'rb').read())
        if any((s['segname'], s['sectname']) == ('__DATA', '__bss') and s['size'] for s in ob['sections']):
            nonempty.append(norm(bn))
    S['bss_set'] = dict(base_nonempty=len(nonempty), candidates=len(others), missing=sorted(set(nonempty) - {norm(x[2]) for x in others}),
                        extra=sorted({norm(x[2]) for x in others} - set(nonempty)))
    S['bss_set_ok'] = len(nonempty) == 30 and not S['bss_set']['missing'] and not S['bss_set']['extra']
    # the two units
    pr_runs, pr_exps = probe_lines()
    prdir = os.path.join('08_build/runs', KSM.rid(PROBE_NN))
    plog = os.path.join(prdir, 'out', '_log')
    orig_names = {y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT'}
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
        u['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
        syms = obj_symbols(ob)
        gt = KSM.gates(ob, syms, un, orig_names)
        u['gates'] = gt
        ds = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__DATA', '__data')]
        u['data'] = KSM.data_check(un, dd[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if ds else None,
                                   O.img.read(KSM.U[un]['data'][0], KSM.U[un]['orig_data_len']))
        sname = {s['index']: '%s,%s' % (s['segname'], s['sectname']) for s in ob['sections']}
        places = {kk: int(v, 16) for kk, v in KSM.want_places(un).items()}
        c = O.mod.compare(O.img, p, places, None, {'__TEXT,__text'})
        u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
        u['placements'] = {kk: (hex(x) if x is not None else None) for kk, x in c['placements'].items()}
        u['functions'] = [dict(names=x['names'], section=x['section'], range=x['object_range'], image_range=x['image_range'], verdict=x['verdict'],
                               bytes=x['byte_differences'], refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified']),
                               data_sections={sname[kk]: v for kk, v in sorted(x['data_sections'].items())}) for x in c['functions']]
        u['bss_relocs'] = bss_relocs(ob)
        u.update(KSM.judge(S['run_ok'] and u['cmd_status'] == ['0', '0'], True, True, gt, u['l1'], u['placements'], u['functions'], un, S['global_ok'],
                           u['data']['ok'], u['bss_relocs']))
        if un == 'machdep':
            z = Z.analyse(O, OUTNAME[un], p)
            over = MM.overlaps(z['candidate'], others) if 'candidate' in z else None
            checks_ok = bool(not z['problems'] and z.get('checks') and all(z['checks'].values()) and over == [])
            nd = bool(z.get('negative_check', {}).get('detected'))
            concl = Z.conclude(checks_ok, nd, Z.split_single(checks_ok, nd, z['records']))
            okb, cls = bss_classify(z, over, concl)
            u['bss'] = dict(candidate=[hex(x) for x in z.get('candidate', [])], references=z['references'], kinds=z['kinds'], problems=z['problems'],
                            checks=dict(z.get('checks', {})), overlapping=over,
                            neighbours=neighbours(z.get('candidate'), others),
                            negative_check=z.get('negative_check'), conclusion=concl, ok=okb, classification=cls, records=z['records'])
        u['names'] = [nm for nm, a, s_ in KSM.U[un]['funcs'] if nm not in KSM.U[un]['local_text']]
        u['unnamed'] = [dict(address=hex(a), size=s_, provisional_name=nm) for nm, a, s_ in KSM.U[un]['funcs'] if nm in KSM.U[un]['local_text']]
        u['ok'] = unit_ok(un, u)
        units[un] = u
    S['units'] = units
    S['units_ok'] = all(u['ok'] for u in units.values())
    before = json.load(open(REC961[0]))['summary']['m4_ledger']
    added = collections.OrderedDict()
    for un, k in UNITS:
        for nm in units[un]['names']:
            added[nm] = GRADE[un] if S['units_ok'] else 'not accepted'
    assert len(added) == 15 and before['accepted'] == 351
    S['m4_ledger'] = dict(added=added, before_accepted=before['accepted'],
                          note=before['note'] + '; plan 964: kern_softint 2 (OBJECT_MATCH), machdep 13 (CODE+BSS_INFERRED; the unnamed static helper '
                                                '0xf0099fc8 not counted) (D277-D279)',
                          unnamed=[x for un, k in UNITS for x in units[un]['unnamed']])
    S['m4_ledger']['accepted'] = (before['accepted'] + len(added)) if S['units_ok'] else None
    S['m4_ledger']['by_grade'] = (dict(OBJECT_MATCH=before['accepted'] + sum(1 for v in added.values() if v == 'OBJECT_MATCH'),
                                       CODE_BSS_INFERRED=sum(1 for v in added.values() if v == 'CODE+BSS_INFERRED')) if S['units_ok'] else None)
    # documents (own rows and sentence only)
    prov = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l]
    pr = {u: [r for r in prov if r[0] == OVL[u]] for u, k in UNITS}
    S['provenance_ok'] = all(len(pr[u]) == 1 and len(pr[u][0]) == 7 and pr[u][0][1] == KIND[u] and pr[u][0][5].endswith('file SHA-256 ' + sha(OVL[u]))
                             and pr[u][0][6].split('; ') == [REC963[0], REC] for u, k in UNITS)
    md = open('07_kernel/MODIFICATIONS.md', encoding='utf-8').read().split('\n')
    mr = {u: [l for l in md if '`v183.34/sparc/%s`' % REL[u] in l] for u, k in UNITS}
    S['modifications_ok'] = all(len(mr[u]) == 1 and mr[u][0].startswith('| 2026-12-04 | ') and 'plan 964 (D277, D278' in mr[u][0] for u, k in UNITS) and \
        'D279' in mr['machdep'][0]
    S['readme_ok'] = readme_sentence_ok(open(README, encoding='utf-8').read().split('\n'), open(README_BEFORE, encoding='utf-8').read().split('\n'))
    dl = open('02_plan/DECISIONS.md', encoding='utf-8').read().split('\n')
    S['decision_ok'] = (all(sum(1 for l in dl if l.startswith('| %s | 사용자 확정 |' % x)) == 1 for x in ('D277', 'D278', 'D279'))
                        and any(l.startswith('| D278 | 사용자 확정 |') and '"둘 다 받아들임 (Recommended)"' in l for l in dl)
                        and any(l.startswith('| D279 | 사용자 확정 |') and '"공백 넷 되살려 넣음 (Recommended)"' in l for l in dl))
    S['accepted'] = accept(S)
    here = os.path.dirname(os.path.abspath(__file__))
    files = [OVL[u] for u, k in UNITS] + [KSM.cand(PROBE_NN, u) for u, k in UNITS] + [BASE_CMD[0], STAGE + '.manifest.json', STAGE_961 + '.manifest.json',
             GATES, GATES961, REC961[0], REC963[0], REC923[0], os.path.join('08_build/runs/tools', KSM.rid(PROBE_NN) + '.cmd'), FP_BASE] + \
        [os.path.join(prdir, 'out', probe_out(u)) for u, k in UNITS] + list(FP964) + \
        [os.path.join('08_build/runs/tools', RUN + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'input.expected'), os.path.join(rdir, 'output.manifest'), README_BEFORE]
    files = list(collections.OrderedDict.fromkeys(files))
    json.dump(dict(plan=964, decisions=['D277', 'D278', 'D279'], run=RUN, stage=STAGE, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={nm: sha(os.path.join(here, nm)) for nm in ('m4_sparc_ksadopt.py', 'stage_sparc.py', 'm4_sparc_ksm.py', 'm4_sparc_c3adopt.py',
                                                                    'm4_sparc_maadopt.py', 'm4_sparc_ckd.py', 'm4_sparc_ckp.py', 'm4_sparc_sccs.py', 'm4_sparc_mdc.py',
                                                                    'zerofill_sparc.py', 'm5_sparc_minimon.py', 'm5_sparc_vuadopt.py', 'm5_sparc_vmkern.py',
                                                                    'm5_sparc_vmunix.py', 'm3_sparc_wide.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py',
                                                                    'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); 07 main tree unchanged; kern_softint.c is written from the original bytes, '
                          'machdep.c is the 07 x86 text adjusted to the SPARC bytes (NeXTMach addupc and a Darwin 0.1 line with their notices); '
                          'the split into the two files is a clue from the data, the commons and the accepted neighbours, not a proven original object '
                          'boundary; the machdep __bss word cannot be compared by content (zero-fill) and its place is inferred from six references '
                          '(CODE+BSS_INFERRED; L1 NOT_MATCH); the link order is left to the link',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict({k: S[k] for k in ACCEPT_KEYS}, accepted=S['accepted'], cohort=S['cohort'], bss_set=S['bss_set'],
                          units={k: dict(cmd_status=v['cmd_status'], status=v['status'], code_equal_probe=v['code_equal_probe'],
                                         file_equal_probe=v['file_equal_probe'], stabs=v['stabs'], logs_equal_probe=v['logs_equal_probe'],
                                         l1=v['l1'], data=v['data'], bss=({kk: vv for kk, vv in v['bss'].items() if kk != 'records'} if 'bss' in v else None),
                                         ok=v['ok']) for k, v in units.items()},
                          m4=dict(accepted=S['m4_ledger']['accepted'], by_grade=S['m4_ledger']['by_grade'])), indent=1, ensure_ascii=False))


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
