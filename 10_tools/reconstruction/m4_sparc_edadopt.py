#!/usr/bin/env python3
"""m4_sparc_edadopt.py -- plan 968 (D286): the new SPARC overlay file 07_kernel/v183.34/sparc/src/bsd/dev/sparc/espdma.c (= the plan 967 p01
text) (stage_sparc.py --plan 968).  Run m3p968-cc recompiles from m3p968-stage the 253 objects of the plan 966 run m3p966-cc (output prefix
V966__ -> V968__ only) and then the two plan 967 p01 lines (the -M line unchanged: its source already is the adoption path; the compile line
differs only in its output, P967p01__E1__espdma.o -> V968__S4_022__espdma.o).  The 253 objects must be file-identical to m3p966-cc with
equal status and logs (commands 0-503).  The new object must have the code view of the p01 probe object (m4_sparc_ckd.obj_view; file and
debug-entry equality recorded only), the probe's logs byte for byte with empty stderr, and the plan 967 judgement (m4_sparc_edm gates with the
image names, data_check_e with the relocation addresses [4, 8], l1 with the pinned places, the measured stderr_empty): 'supported' ->
OBJECT_MATCH.  The M4 ledger adds the 3 named functions to the plan 966 grade totals.  SPARC only, compile only; earlier tools are used, not
changed.  Derived from m4_sparc_icadopt.py (plan 966) by scratch/p968/derive_edadopt.py.
  python3 10_tools/reconstruction/m4_sparc_edadopt.py cmd | compare RECORD.json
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
import m4_sparc_icadopt as ICA
import m4_sparc_edm as EDM
from m5_sparc_vmkern import obj_symbols

RUN, STAGE = 'm3p968-cc', '08_build/runs/tools/m3p968-stage'
PREFIX = 'V968__'
BASE_RUN, BASE_PREFIX = 'm3p966-cc', 'V966__'
BASE_CMD = ('08_build/runs/tools/m3p966-cc.cmd', '6ef20f8fc80d16c5a719e2771615a1244a267e553966b5e408c157727ebbcae6')
BASE_N = (504, 253)
BASE_LAST = 'V966__S4_021__intr_iom.o'
UNIT, KEY = EDM.UNIT, 'S4_022'
OUTNAME = PREFIX + KEY + '__' + UNIT + '.o'
REL = EDM.REL
OVL = '07_kernel/v183.34/sparc/' + REL
OVL_SHA = '0d9a92fca22a436ceb9d6c156ecbafead626661dc934edb151435bb186847797'
PROBE_NN = '01'
PROBE_OBJ = 'c2a482e136f66bb9617c3ba5834d2ad93e42d44b1d058536421895294a115bce'
STAGE_966 = '08_build/runs/tools/m3p966-stage'
STAGE_966_SHA = '887b7ec7e4860467ca54cac53945c555304a18961567da6fa9d59b3af978c82b'
GATES, GATES966 = '08_build/artifacts/m3p968/gates/gates.json', '08_build/artifacts/m3p966/gates/gates.json'
FP968 = ('08_build/artifacts/m3p968/tools-pre.txt', '08_build/artifacts/m3p968/tools-post.txt')
FP_BASE = '08_build/artifacts/m4p967/p01-tools-post.txt'
REC966 = ('09_validation/reconstruction/m4-sparc-ic-adopt-20261204.json', 'fa34189b')
REC967 = ('09_validation/reconstruction/m4-sparc-edm-967-20261204.json', '0a2ae5ad')
REC = '09_validation/reconstruction/m4-sparc-ed-adopt-20261204.json'
README = '07_kernel/v183.34/README.md'
README_BEFORE = 'scratch/p968/README.md.before968'
ACCEPT_KEYS = ('global_ok', 'stage_ok', 'gates_ok', 'run_ok', 'cohort_ok', 'unit_ok', 'provenance_ok', 'modifications_ok', 'readme_ok', 'decision_ok')
TOK31 = tuple(ICA.TOK29) + tuple(ICA.NEW2)
NEW2 = ('`sparc/src/bsd/dev/sparc/espdma.c`', '`--plan 968`')
LEDGER_BEFORE = (380, {'OBJECT_MATCH': 367, 'CODE_BSS_INFERRED': 13})


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def shab(b):
    return hashlib.sha256(b).hexdigest()


# ---- pure parts (tested by test_m4_sparc_icadopt.py) ----
def probe_out():
    return EDM.out(PROBE_NN)


def adopt_lines(base_text, p_runs, p_exps):
    """the m3p968-cc RUN and EXPECT lines: the m3p966-cc lines (V966__ -> V968__) and then the two plan 967 p01 lines (-M unchanged, compile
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
    assert sum(l.count(BASE_PREFIX) for l in r + e) == 0 and sum(l.count('P967') for l in r + e) == 0
    return r, e


def accept(S):
    return bool(all(S.get(k) is True for k in ACCEPT_KEYS))


def unit_ok(u):
    """ICM 'supported' with the code view of the probe object, the probe logs byte for byte with empty stderr, statuses 0, data check."""
    return bool(u.get('code_equal_probe') is True and u.get('logs_equal_probe') is True and u.get('stderr_empty') is True
                and u.get('cmd_status') == ['0', '0'] and (u.get('data') or {}).get('ok') is True and u.get('status') == 'supported'
                and u.get('supported') is True)


def ledger(before, names, ok):
    """the M4 ledger after plan 968: the plan 966 totals (accepted, by_grade) plus the named functions as OBJECT_MATCH; None if not accepted."""
    acc, bg = before
    if not ok:
        return None, None
    nb = dict(bg)
    nb['OBJECT_MATCH'] = nb['OBJECT_MATCH'] + len(names)
    assert sum(nb.values()) == acc + len(names)
    return acc + len(names), nb


def readme_sentence_ok(lines, before):
    """61 split entries; entry 46 = its plan 968 backup entry followed by the plan 968 sentence; the other entries unchanged; the 31 earlier tokens
    once each; the new path and --plan 968 once each, in the new tail."""
    if len(lines) != 61 or len(before) != 61 or lines[:45] != before[:45] or lines[46:] != before[46:] or not lines[45].startswith(before[45]):
        return False
    tail = lines[45][len(before[45]):]
    cnt = lambda s: sum(l.count(s) for l in lines)
    return tail.startswith(' `espdma` 구간은') and all(cnt(t) == 1 for t in TOK31) and all(cnt(t) == 1 and t in tail for t in NEW2)


# ---- file parts ----
def probe_lines():
    runs, exps = EDM.commands(PROBE_NN)
    frozen = open(os.path.join('08_build/runs/tools', EDM.rid(PROBE_NN) + '.cmd')).read().split('\n')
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
        f.write('# plan 968 (D286): the plan 966 m3p966-cc lines (253 objects; output prefix renamed only) and then the plan 967 p01 '
                'espdma.c -M and compile lines (output renamed only), from m3p968-stage\n')
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def cmd_compare(out):
    import macho_obj
    assert out.endswith('.json') and not os.path.exists(out), out
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    r09 = json.load(open(REC967[0]))
    p09 = open(EDM.cand(PROBE_NN), 'rb').read()
    ovl = open(OVL, 'rb').read()
    S['overlay_ok'] = (shab(ovl) == OVL_SHA == shab(p09) == r09['summary']['unit']['source_sha256'] and ovl == p09
                       and not os.path.exists('07_kernel/' + REL) and not os.path.exists('07_kernel/v183.34/common/' + REL))
    fp = [open(x).read() for x in FP968]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP_BASE).read() and sha(FP_BASE) == r09['inputs'][FP_BASE]
    S['records_ok'] = (sha(REC966[0]).startswith(REC966[1]) and sha(REC967[0]).startswith(REC967[1])
                       and r09['summary']['unit']['status'] == 'supported' and r09['summary']['global_ok'] is True and r09['iteration'] == 'p' + PROBE_NN
                       and r09['decision'] == ['D284', 'D285'] and r09['summary']['unit']['stderr_empty'] is True)
    prdir = os.path.join('08_build/runs', EDM.rid(PROBE_NN))
    S['probe_object_ok'] = sha(os.path.join(prdir, 'out', probe_out())) == PROBE_OBJ == r09['summary']['unit']['object'][1]
    ook, data_defs, strings, orig_data = EDM.original_facts(O)
    S['original_ok'] = ook
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'overlay_ok', 'fingerprints_ok', 'records_ok', 'probe_object_ok', 'original_ok'))
    # stage and gates
    m = json.load(open(STAGE + '.manifest.json'))
    b = {e[0]: e for e in json.load(open(STAGE_966 + '.manifest.json'))['files']}
    f = {e[0]: e for e in m['files']}
    S['stage'] = dict(plan=m['plan'], base=m['base'], test_stage=m['test_stage'], files=len(m['files']), replaced=len(m['replaced']), added=len(m['added']),
                      precheck=[x['check'] for x in m['precheck']], precheck_ok=len(m['precheck']) == 3 and all(x['ok'] for x in m['precheck']),
                      differ_from_966=sorted(k for k in f if k in b and f[k][2] != b[k][2]), new_paths=sorted(set(f) - set(b)), gone=sorted(set(b) - set(f)),
                      manifest_sha256=sha(STAGE + '.manifest.json'))
    S['stage_ok'] = (m['plan'] == 968 and m['base'] == C3A.STAGE_809 and m['base_manifest_sha256'] == C3A.STAGE_809_SHA == sha(C3A.STAGE_809 + '.manifest.json')
                     and m['overlays'] == ['07_kernel/v183.34/common', '07_kernel/v183.34/sparc'] and m['test_stage'] == STAGE_966
                     and m['test_stage_manifest_sha256'] == STAGE_966_SHA == sha(STAGE_966 + '.manifest.json')
                     and (len(m['replaced']), len(m['added'])) == (73, 24) and m['added'].count(REL) == 1 and S['stage']['precheck_ok']
                     and f[REL] == [REL, OVL, sha(OVL)] and S['stage']['differ_from_966'] == [] and S['stage']['new_paths'] == [REL]
                     and S['stage']['gone'] == [] and P.walk(STAGE) == {e[0]: e[2] for e in m['files']})
    g = json.load(open(GATES))
    g966 = json.load(open(GATES966))['gates']
    S['gates'] = {k: v['ok'] for k, v in g['gates'].items()}
    S['gates_ok'] = (g['plan'] == 968 and set(g['gates']) == set(g966) | {'sparc966'} and 'sparc966' not in g966 and all(v['ok'] for v in g['gates'].values()))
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
    # the 253 objects and commands 0-503 against m3p966-cc
    bdir = os.path.join('08_build/runs', BASE_RUN)
    bnames = [l.split()[1] for l in open(BASE_CMD[0]).read().split('\n') if l.startswith('EXPECT ')]
    nb = len(bnames)
    keys = [x[len(PREFIX):] for x in names[:nb]]
    S['cohort_keys_ok'] = keys == [x[len(BASE_PREFIX):] for x in bnames] and nb == BASE_N[1] and names[nb:] == [OUTNAME]
    rows = [dict(key=k, base_equal=sha(os.path.join(rdir, 'out', PREFIX + k)) == sha(os.path.join(bdir, 'out', bn))) for k, bn in zip(keys, bnames)]
    bst = [l.split() for l in open(os.path.join(bdir, 'out', '_log', 'status')).read().splitlines()]
    n = BASE_N[0]
    S['cohort'] = dict(objects=len(rows), file_identical=sum(r['base_equal'] for r in rows), not_identical=sorted(r['key'] for r in rows if not r['base_equal']),
                       logs_differ=[k for k in range(n) if VA.log(os.path.join(bdir, 'out', '_log'), k) != VA.log(logd, k)],
                       shared_status_equal=len(bst) == n and status[:n] == bst)
    S['cohort_ok'] = (S['cohort_keys_ok'] and S['run_ok'] and S['cohort']['objects'] == nb and not S['cohort']['not_identical']
                      and not S['cohort']['logs_differ'] and S['cohort']['shared_status_equal'])
    # the unit
    plog = os.path.join(prdir, 'out', '_log')
    orig_names = {y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT'}
    image_names = {y['name'] for y in O.img.o['symbols'] if not y['stab']}
    u = collections.OrderedDict(index=[n, n + 1])
    p = os.path.join(rdir, 'out', OUTNAME)
    dd = open(p, 'rb').read()
    u['object'] = [p, shab(dd)]
    pd = open(os.path.join(prdir, 'out', probe_out()), 'rb').read()
    u['logs_equal_probe'] = VA.log(logd, n) == VA.log(plog, 0) and VA.log(logd, n + 1) == VA.log(plog, 1)
    u['stderr_empty'] = VA.log(logd, n)[0] == b'' and VA.log(logd, n + 1)[0] == b''
    u['cmd_status'] = [status[n][1], status[n + 1][1]] if chk['status'] else None
    ob = macho_obj.parse(dd)
    pob = macho_obj.parse(pd)
    u['code_equal_probe'] = CKD.obj_view(ob, dd)[0] == CKD.obj_view(pob, pd)[0]
    sa, sb = CKP.stab_list(ob), CKP.stab_list(pob)
    u['stabs'] = [len(sa), len(sb)]
    u['stab_differences'] = [[list(x), list(y)] for x, y in zip(sa, sb) if x != y][:10]
    u['file_equal_probe'] = dd == pd
    u['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
    syms = obj_symbols(ob)
    gt = EDM.gates(ob, syms, orig_names, data_defs, image_names)
    u['gates'] = gt
    places = {kk: int(v, 16) for kk, v in EDM.want_places().items()}
    c = O.mod.compare(O.img, p, places, None, {'__TEXT,__text'})
    u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    u['placements'] = {kk: (hex(x) if x is not None else None) for kk, x in c['placements'].items()}
    u['functions'] = [dict(names=x['names'], section=x['section'], range=x['object_range'], image_range=x['image_range'], verdict=x['verdict'],
                           bytes=x['byte_differences'], refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified']),
                           data_sections=sorted(x['data_sections'].items())) for x in c['functions']]
    ds = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__DATA', '__data')]
    l1d = (c.get('sections') or {}).get('__DATA,__data')
    u['data'] = EDM.data_check_e(dd[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if ds else None, ds[0]['relocs'] if ds else [], orig_data,
                               strings, l1d)
    u.update(EDM.judge(S['run_ok'] and u['cmd_status'] == ['0', '0'], True, True, gt, u['l1'], u['placements'], u['functions'], S['global_ok'],
                       u['data']['ok'], u['stderr_empty']))
    u['names'] = [nm for nm, a, s_ in EDM.FUNCS if nm not in EDM.LOCAL_TEXT]
    u['unnamed'] = [dict(address=hex(a), size=s_, provisional_name=nm) for nm, a, s_ in EDM.FUNCS if nm in EDM.LOCAL_TEXT]
    u['ok'] = unit_ok(u)
    S['unit'] = u
    S['unit_ok'] = u['ok']
    before = json.load(open(REC966[0]))['summary']['m4_ledger']
    assert (before['accepted'], before['by_grade']) == LEDGER_BEFORE and len(u['names']) == 3 and u['unnamed'] == []
    added = collections.OrderedDict((nm, 'OBJECT_MATCH' if S['unit_ok'] else 'not accepted') for nm in u['names'])
    acc, bg = ledger(LEDGER_BEFORE, u['names'], S['unit_ok'])
    S['m4_ledger'] = dict(added=added, before_accepted=before['accepted'], before_by_grade=before['by_grade'],
                          note=before['note'] + '; plan 968: espdma 3 (OBJECT_MATCH) (D284-D286)',
                          unnamed=u['unnamed'], accepted=acc, by_grade=bg)
    # documents (own row and sentence only)
    prov = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l]
    pr = [r for r in prov if r[0] == OVL]
    S['provenance_ok'] = (len(pr) == 1 and len(pr[0]) == 7 and pr[0][1] == 'authored' and pr[0][5].endswith('file SHA-256 ' + sha(OVL))
                          and pr[0][6].split('; ') == [REC967[0], REC])
    md = open('07_kernel/MODIFICATIONS.md', encoding='utf-8').read().split('\n')
    mr = [l for l in md if '`v183.34/sparc/%s`' % REL in l]
    S['modifications_ok'] = len(mr) == 1 and mr[0].startswith('| 2026-12-04 | ') and 'plan 968 (D286)' in mr[0]
    S['readme_ok'] = readme_sentence_ok(open(README, encoding='utf-8').read().split('\n'), open(README_BEFORE, encoding='utf-8').read().split('\n'))
    dl = open('02_plan/DECISIONS.md', encoding='utf-8').read().split('\n')
    S['decision_ok'] = (all(sum(1 for l in dl if l.startswith('| %s | 사용자 확정 |' % x)) == 1 for x in ('D284', 'D285', 'D286'))
                        and any(l.startswith('| D285 | 사용자 확정 |') and '"E 먼저, 단위별로 (Recommended)"' in l for l in dl)
                        and any(l.startswith('| D286 | 사용자 확정 |') and '"§968 에서 받아들임 (Recommended)"' in l for l in dl))
    S['accepted'] = accept(S)
    here = os.path.dirname(os.path.abspath(__file__))
    files = [OVL, EDM.cand(PROBE_NN), BASE_CMD[0], STAGE + '.manifest.json', STAGE_966 + '.manifest.json', GATES, GATES966, REC966[0], REC967[0],
             os.path.join('08_build/runs/tools', EDM.rid(PROBE_NN) + '.cmd'), FP_BASE, os.path.join(prdir, 'out', probe_out())] + \
        list(FP968) + [os.path.join('08_build/runs/tools', RUN + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'input.expected'),
                       os.path.join(rdir, 'output.manifest'), README_BEFORE]
    files = list(collections.OrderedDict.fromkeys(files))
    json.dump(dict(plan=968, decisions=['D284', 'D285', 'D286'], run=RUN, stage=STAGE, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={nm: sha(os.path.join(here, nm)) for nm in ('m4_sparc_edadopt.py', 'stage_sparc.py', 'm4_sparc_edm.py', 'm4_sparc_icadopt.py', 'm4_sparc_icm.py', 'm4_sparc_ksadopt.py',
                                                                    'm4_sparc_c3adopt.py', 'm4_sparc_maadopt.py', 'm4_sparc_ckd.py', 'm4_sparc_ckp.py',
                                                                    'm4_sparc_sccs.py', 'm4_sparc_mdc.py', 'm5_sparc_vuadopt.py', 'm5_sparc_vmkern.py',
                                                                    'm5_sparc_vmunix.py', 'm3_sparc_wide.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py',
                                                                    'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); 07 main tree unchanged; espdma.c is written from the original bytes (D024, D237); '
                          'the unit (the espdma part of the scsi_transport.c SCCS interval, data from offset 40) is a clue from the text references, the '
                          'string alignment and the names, not a proven original object boundary; the byte at __data 63 comes from a provisional local '
                          'static char; the link order is left to the link',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict({k: S[k] for k in ACCEPT_KEYS}, accepted=S['accepted'], cohort=S['cohort'],
                          unit=dict(cmd_status=u['cmd_status'], status=u['status'], code_equal_probe=u['code_equal_probe'], file_equal_probe=u['file_equal_probe'],
                                    stabs=u['stabs'], logs_equal_probe=u['logs_equal_probe'], l1=u['l1'], data=u['data'], ok=u['ok']),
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
