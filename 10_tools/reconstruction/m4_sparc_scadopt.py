#!/usr/bin/env python3
"""m4_sparc_scadopt.py -- plan 977 (D298): the two new SPARC overlay files 07_kernel/v183.34/sparc/src/bsd/dev/sparc/scsi_control.c and
.../scsi_transport.c (= the plan 976 p01 texts byte for byte) (stage_sparc.py --plan 977).  Run m3p977-cc recompiles from m3p977-stage the 256
objects of the plan 974 run m3p974-cc (output prefix V974__ -> V977__ only) and then the four plan 976 p01 lines (both -M lines unchanged: their
sources already are the adoption paths; each compile line differs only in its output, P976p01__C1__scsi_control.o -> V977__S4_025__scsi_control.o,
P976p01__T1__scsi_transport.o -> V977__S4_026__scsi_transport.o).  The 256 objects must be file-identical to m3p974-cc with equal status and logs
(commands 0-509).  The 07 files must be the plan 976 p01 texts.  Each new object must have the code view of its plan 976 p01 probe object
(m4_sparc_ckd.obj_view; file and debug-entry equality recorded only), the probe's logs byte for byte with empty stderr, and the plan 976
judgement (m4_sparc_scm original_ok, gates with the image names, data_check, l1 with the pinned places, the measured stderr_empty):
'supported' -> OBJECT_MATCH.  The M4 ledger adds the five named functions to the plan 974 grade totals.  SPARC only, compile only; earlier tools
are used, not changed.  Written on m4_sparc_zaadopt.py (plan 974) with the two-unit loop of m4_sparc_ksadopt.py (plan 964); the difference from
m4_sparc_zaadopt.py is kept in scratch/p977/scadopt-vs-zaadopt.diff.
  python3 10_tools/reconstruction/m4_sparc_scadopt.py cmd | compare RECORD.json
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
import m4_sparc_zaadopt as ZA
import m4_sparc_scm as SCM
from m5_sparc_vmkern import obj_symbols

RUN, STAGE = 'm3p977-cc', '08_build/runs/tools/m3p977-stage'
PREFIX = 'V977__'
BASE_RUN, BASE_PREFIX = 'm3p974-cc', 'V974__'
BASE_CMD = ('08_build/runs/tools/m3p974-cc.cmd', '9f74e22462d5be970c6b942d99dac254fba1bc98708b59a2f3e3fc1c54a3c77f')
BASE_N = (510, 256)
BASE_LAST = 'V974__S4_024__zs_async.o'
UNITS = [('scsi_control', 'S4_025'), ('scsi_transport', 'S4_026')]
OUTNAME = {u: PREFIX + k + '__' + u + '.o' for u, k in UNITS}
REL = {u: SCM.U[u]['rel'] for u, k in UNITS}
OVL = {u: '07_kernel/v183.34/sparc/' + REL[u] for u, k in UNITS}
OVL_SHA = {'scsi_control': '9f81a06dc4cb5fafde3417e6b3fd13ff9f2a7a93948ec93d8d56927a66eb2d7a',
           'scsi_transport': 'f6dfdf12255cce5b2d98e2f339bf924e7bb27c19c59a04897d300e97a0899994'}
PROBE_NN = '01'
PROBE_OBJ = {'scsi_control': '673a504b15ccab0822894e5510ace073985c0ec127421f30d58a93c05a2c2ba1',
             'scsi_transport': 'ba952205a6aaec6655d0cf189e2937986d95c19afaa3663480111874c20fb656'}
NAMES = {'scsi_control': ['_scsi_ifgetcap', '_scsi_ifsetcap', '_scsi_abort', '_scsi_reset'], 'scsi_transport': ['_pkt_transport']}
STAGE_974 = '08_build/runs/tools/m3p974-stage'
STAGE_974_SHA = '247cad62e656e01c8ac87db0fc602c1bbd9ecce3870f7bc485ffe6c69c61dc6c'
GATES, GATES974 = '08_build/artifacts/m3p977/gates/gates.json', '08_build/artifacts/m3p974/gates/gates.json'
FP977 = ('08_build/artifacts/m3p977/tools-pre.txt', '08_build/artifacts/m3p977/tools-post.txt')
FP_BASE = '08_build/artifacts/m4p976/p01-tools-post.txt'
REC974 = ('09_validation/reconstruction/m4-sparc-za-adopt-20261204.json', '703fa135')
REC976 = ('09_validation/reconstruction/m4-sparc-scm-976-20261204.json', '32e988eb')
REC = '09_validation/reconstruction/m4-sparc-sc-adopt-20261204.json'
README = '07_kernel/v183.34/README.md'
README_BEFORE = 'scratch/p977/README.md.before977'
ACCEPT_KEYS = ('global_ok', 'stage_ok', 'gates_ok', 'run_ok', 'cohort_ok', 'units_ok', 'provenance_ok', 'modifications_ok', 'readme_ok', 'decision_ok')
TOK37 = tuple(ZA.TOK35) + tuple(ZA.NEW2)
NEW3 = ('`sparc/src/bsd/dev/sparc/scsi_control.c`', '`sparc/src/bsd/dev/sparc/scsi_transport.c`', '`--plan 977`')
LEDGER_BEFORE = (413, {'OBJECT_MATCH': 400, 'CODE_BSS_INFERRED': 13})


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def shab(b):
    return hashlib.sha256(b).hexdigest()


# ---- pure parts (tested by test_m4_sparc_scadopt.py) ----
def probe_out(u):
    return SCM.out(PROBE_NN, u)


def adopt_lines(base_text, p_runs, p_exps):
    """the m3p977-cc RUN and EXPECT lines: the m3p974-cc lines (V974__ -> V977__) and then the four plan 976 p01 lines (-M unchanged, compile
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
    assert sum(l.count(BASE_PREFIX) for l in r + e) == 0 and sum(l.count('P976') for l in r + e) == 0
    return r, e


def accept(S):
    return bool(all(S.get(k) is True for k in ACCEPT_KEYS))


def unit_ok(u):
    """SCM 'supported' with the code view of the probe object, the probe logs byte for byte with empty stderr, statuses 0, data check."""
    return bool(u.get('code_equal_probe') is True and u.get('logs_equal_probe') is True and u.get('stderr_empty') is True
                and u.get('cmd_status') == ['0', '0'] and (u.get('data') or {}).get('ok') is True and u.get('status') == 'supported'
                and u.get('supported') is True)


def ledger(before, names, ok):
    """the M4 ledger after plan 977: the plan 974 totals (accepted, by_grade) plus the named functions as OBJECT_MATCH; None if not accepted."""
    acc, bg = before
    if not ok:
        return None, None
    nb = dict(bg)
    nb['OBJECT_MATCH'] = nb['OBJECT_MATCH'] + len(names)
    assert sum(nb.values()) == acc + len(names)
    return acc + len(names), nb


def readme_sentence_ok(lines, before):
    """61 split entries; entry 46 = its plan 977 backup entry followed by the plan 977 sentence; the other entries unchanged; the 37 earlier tokens
    once each; the two new paths and --plan 977 once each, in the new tail."""
    if len(lines) != 61 or len(before) != 61 or lines[:45] != before[:45] or lines[46:] != before[46:] or not lines[45].startswith(before[45]):
        return False
    tail = lines[45][len(before[45]):]
    cnt = lambda s: sum(l.count(s) for l in lines)
    return tail.startswith(' `scsi_control.c` 묶음의 작은 두 단위는') and all(cnt(t) == 1 for t in TOK37) and all(cnt(t) == 1 and t in tail for t in NEW3)


# ---- file parts ----
def probe_lines():
    runs, exps = SCM.commands(PROBE_NN)
    frozen = open(os.path.join('08_build/runs/tools', SCM.rid(PROBE_NN) + '.cmd')).read().split('\n')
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
        f.write('# plan 977 (D298): the plan 974 m3p974-cc lines (256 objects; output prefix renamed only) and then the plan 976 p01 '
                'scsi_control.c and scsi_transport.c -M and compile lines (outputs renamed only), from m3p977-stage\n')
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def cmd_compare(out):
    import macho_obj
    assert out.endswith('.json') and not os.path.exists(out), out
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    r76 = json.load(open(REC976[0]))
    p01 = {u: open(SCM.cand(PROBE_NN, u), 'rb').read() for u, k in UNITS}
    ovl = {u: open(OVL[u], 'rb').read() for u, k in UNITS}
    S['overlay_ok'] = all(shab(ovl[u]) == OVL_SHA[u] == shab(p01[u]) == r76['summary']['units'][u]['source_sha256'] and ovl[u] == p01[u]
                          and not os.path.exists('07_kernel/' + REL[u]) and not os.path.exists('07_kernel/v183.34/common/' + REL[u]) for u, k in UNITS)
    fp = [open(x).read() for x in FP977]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP_BASE).read() and sha(FP_BASE) == r76['inputs'][FP_BASE]
    S['records_ok'] = (sha(REC974[0]).startswith(REC974[1]) and sha(REC976[0]).startswith(REC976[1])
                       and r76['summary']['supported'] is True and r76['summary']['global_ok'] is True and r76['summary']['run']['run_ok'] is True
                       and r76['iteration'] == 'p' + PROBE_NN and r76['plan'] == 976 and r76['decision'] == ['D296', 'D297']
                       and all(r76['summary']['units'][u]['status'] == 'supported' and r76['summary']['units'][u]['supported'] is True
                               and r76['summary']['units'][u]['stderr_empty'] is True for u, k in UNITS))
    prdir = os.path.join('08_build/runs', SCM.rid(PROBE_NN))
    S['probe_object_ok'] = all(sha(os.path.join(prdir, 'out', probe_out(u))) == PROBE_OBJ[u] == r76['summary']['units'][u]['object'][1] for u, k in UNITS)
    S['original_ok'] = SCM.original_ok(O)
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'overlay_ok', 'fingerprints_ok', 'records_ok', 'probe_object_ok', 'original_ok'))
    # stage and gates
    m = json.load(open(STAGE + '.manifest.json'))
    b = {e[0]: e for e in json.load(open(STAGE_974 + '.manifest.json'))['files']}
    f = {e[0]: e for e in m['files']}
    S['stage'] = dict(plan=m['plan'], base=m['base'], test_stage=m['test_stage'], files=len(m['files']), replaced=len(m['replaced']), added=len(m['added']),
                      precheck=[x['check'] for x in m['precheck']], precheck_ok=len(m['precheck']) == 6 and all(x['ok'] for x in m['precheck']),
                      differ_from_974=sorted(k for k in f if k in b and f[k][2] != b[k][2]), new_paths=sorted(set(f) - set(b)), gone=sorted(set(b) - set(f)),
                      manifest_sha256=sha(STAGE + '.manifest.json'))
    S['stage_ok'] = (m['plan'] == 977 and m['base'] == C3A.STAGE_809 and m['base_manifest_sha256'] == C3A.STAGE_809_SHA == sha(C3A.STAGE_809 + '.manifest.json')
                     and m['overlays'] == ['07_kernel/v183.34/common', '07_kernel/v183.34/sparc'] and m['test_stage'] == STAGE_974
                     and m['test_stage_manifest_sha256'] == STAGE_974_SHA == sha(STAGE_974 + '.manifest.json')
                     and (len(m['replaced']), len(m['added'])) == (73, 28) and all(m['added'].count(REL[u]) == 1 for u, k in UNITS)
                     and S['stage']['precheck_ok'] and all(f[REL[u]] == [REL[u], OVL[u], sha(OVL[u])] for u, k in UNITS)
                     and S['stage']['differ_from_974'] == [] and S['stage']['new_paths'] == sorted(REL.values())
                     and S['stage']['gone'] == [] and P.walk(STAGE) == {e[0]: e[2] for e in m['files']})
    g = json.load(open(GATES))
    g974 = json.load(open(GATES974))['gates']
    S['gates'] = {k: v['ok'] for k, v in g['gates'].items()}
    S['gates_ok'] = (g['plan'] == 977 and set(g['gates']) == set(g974) | {'sparc974'} and 'sparc974' not in g974 and all(v['ok'] for v in g['gates'].values()))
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
    # the 256 objects and commands 0-509 against m3p974-cc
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
    # the two units
    plog = os.path.join(prdir, 'out', '_log')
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
        gt = SCM.gates(ob, syms, un, image_names)
        u['gates'] = gt
        places = {kk: int(v, 16) for kk, v in SCM.want_places(un).items()}
        c = O.mod.compare(O.img, p, places, None, {'__TEXT,__text'})
        u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
        u['placements'] = {kk: (hex(x) if x is not None else None) for kk, x in c['placements'].items()}
        u['functions'] = [dict(names=x['names'], section=x['section'], range=x['object_range'], image_range=x['image_range'], verdict=x['verdict'],
                               bytes=x['byte_differences'], refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified'])) for x in c['functions']]
        ds = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__DATA', '__data')]
        orig_data = O.img.read(SCM.U[un]['data'][0], SCM.U[un]['orig_data_len'])
        u['data'] = SCM.data_check(un, dd[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if len(ds) == 1 else None, orig_data)
        u.update(SCM.judge(S['run_ok'] and u['cmd_status'] == ['0', '0'], True, True, gt, u['l1'], u['placements'], u['functions'], un, S['global_ok'],
                           u['data']['ok'], u['stderr_empty']))
        u['names'] = [nm for nm, a, s_ in SCM.U[un]['funcs'] if nm not in SCM.U[un]['local_text']]
        assert u['names'] == NAMES[un]
        u['ok'] = unit_ok(u)
        units[un] = u
    S['units'] = units
    S['units_ok'] = all(units[un]['ok'] for un, k in UNITS)
    before = json.load(open(REC974[0]))['summary']['m4_ledger']
    assert (before['accepted'], before['by_grade']) == LEDGER_BEFORE
    allnames = [nm for un, k in UNITS for nm in units[un]['names']]
    assert len(allnames) == 5 and len(set(allnames)) == 5
    added = collections.OrderedDict((nm, 'OBJECT_MATCH' if S['units_ok'] else 'not accepted') for nm in allnames)
    acc, bg = ledger(LEDGER_BEFORE, allnames, S['units_ok'])
    S['m4_ledger'] = dict(added=added, before_accepted=before['accepted'], before_by_grade=before['by_grade'],
                          note=before['note'] + '; plan 977: scsi_control 4 + scsi_transport 1 (OBJECT_MATCH) (D296-D298)',
                          unnamed=[], accepted=acc, by_grade=bg)
    # documents (own rows and sentence only)
    prov = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l]
    pr = {u: [r for r in prov if r[0] == OVL[u]] for u, k in UNITS}
    S['provenance_ok'] = all(len(pr[u]) == 1 and len(pr[u][0]) == 7 and pr[u][0][1] == 'authored' and pr[u][0][5].endswith('file SHA-256 ' + sha(OVL[u]))
                             and pr[u][0][6].split('; ') == [REC976[0], REC] for u, k in UNITS)
    md = open('07_kernel/MODIFICATIONS.md', encoding='utf-8').read().split('\n')
    mr = {u: [l for l in md if '`v183.34/sparc/%s`' % REL[u] in l] for u, k in UNITS}
    S['modifications_ok'] = all(len(mr[u]) == 1 and mr[u][0].startswith('| 2026-12-04 | ') and 'plan 977 (D298)' in mr[u][0] for u, k in UNITS)
    S['readme_ok'] = readme_sentence_ok(open(README, encoding='utf-8').read().split('\n'), open(README_BEFORE, encoding='utf-8').read().split('\n'))
    dl = open('02_plan/DECISIONS.md', encoding='utf-8').read().split('\n')
    S['decision_ok'] = (all(sum(1 for l in dl if l.startswith('| %s | 사용자 확정 |' % x)) == 1 for x in ('D296', 'D297', 'D298'))
                        and any(l.startswith('| D297 | 사용자 확정 |') and '"T+C 함께 탐침 (Recommended)"' in l for l in dl)
                        and any(l.startswith('| D298 | 사용자 확정 |') and '"07 반영 계획 (Recommended)"' in l for l in dl))
    S['accepted'] = accept(S)
    here = os.path.dirname(os.path.abspath(__file__))
    files = list(OVL.values()) + [SCM.cand(PROBE_NN, u) for u, k in UNITS] + [BASE_CMD[0], STAGE + '.manifest.json', STAGE_974 + '.manifest.json', GATES,
                                                                              GATES974, REC974[0], REC976[0],
                                                                              os.path.join('08_build/runs/tools', SCM.rid(PROBE_NN) + '.cmd'), FP_BASE] + \
        [os.path.join(prdir, 'out', probe_out(u)) for u, k in UNITS] + list(FP977) + \
        [os.path.join('08_build/runs/tools', RUN + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'input.expected'),
         os.path.join(rdir, 'output.manifest'), README_BEFORE]
    files = list(collections.OrderedDict.fromkeys(files))
    json.dump(dict(plan=977, decisions=['D296', 'D297', 'D298'], run=RUN, stage=STAGE, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={nm: sha(os.path.join(here, nm)) for nm in ('m4_sparc_scadopt.py', 'stage_sparc.py', 'm4_sparc_scm.py', 'm4_sparc_zaadopt.py',
                                                                    'm4_sparc_zam.py', 'm4_sparc_zcadopt.py', 'm4_sparc_zcm.py', 'm4_sparc_zcp.py',
                                                                    'm4_sparc_edadopt.py', 'm4_sparc_edm.py', 'm4_sparc_icadopt.py', 'm4_sparc_icm.py',
                                                                    'm4_sparc_ksadopt.py', 'm4_sparc_ksm.py', 'm4_sparc_c3adopt.py', 'm4_sparc_maadopt.py',
                                                                    'm4_sparc_ckd.py', 'm4_sparc_ckp.py', 'm4_sparc_sccs.py', 'm4_sparc_mdc.py',
                                                                    'm5_sparc_vuadopt.py', 'm5_sparc_vmkern.py', 'm5_sparc_vmunix.py', 'm3_sparc_wide.py',
                                                                    'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); 07 main tree unchanged; scsi_control.c and scsi_transport.c are written from the '
                          'original bytes (D024, D237); the units C and T (plan 975.2) are clues from the text references, the SCCS strings and the '
                          'alignment, not proven original object boundaries; the owner of _scsi_slave is not decided; the structure and field names and '
                          'the int return type are provisional; the link order is left to the link',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict({k: S[k] for k in ACCEPT_KEYS}, accepted=S['accepted'], cohort=S['cohort'],
                          units={un: dict(cmd_status=u['cmd_status'], status=u['status'], code_equal_probe=u['code_equal_probe'],
                                          file_equal_probe=u['file_equal_probe'], stabs=u['stabs'], logs_equal_probe=u['logs_equal_probe'], l1=u['l1'],
                                          data=u['data'], ok=u['ok']) for un, u in units.items()},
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
