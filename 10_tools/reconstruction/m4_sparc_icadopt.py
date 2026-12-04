#!/usr/bin/env python3
"""m4_sparc_icadopt.py -- plan 966 (D282, D283): the new SPARC overlay file 07_kernel/v183.34/sparc/src/machdep/sparc/intr_iom.c (= the plan 965
p09 text) (stage_sparc.py --plan 966).  Run m3p966-cc recompiles from m3p966-stage the 252 objects of the plan 964 run m3p964-cc (output prefix
V964__ -> V966__ only) and then the two plan 965 p09 lines (the -M line unchanged: its source already is the adoption path; the compile line
differs only in its output, P965p09__I1__intr_iom.o -> V966__S4_021__intr_iom.o).  The 252 objects must be file-identical to m3p964-cc with
equal status and logs (commands 0-501).  The new object must have the code view of the p09 probe object (m4_sparc_ckd.obj_view; file and
debug-entry equality recorded only), the probe's logs byte for byte with empty stderr, and the plan 965 judgement (m4_sparc_icm gates with the
image names, data check, l1 with the pinned places): 'supported' -> OBJECT_MATCH.  The M4 ledger adds the 14 named functions to the plan 964
grade totals (the unnamed static helper is recorded by address).  SPARC only, compile only; earlier tools are used, not changed.
  python3 10_tools/reconstruction/m4_sparc_icadopt.py cmd | compare RECORD.json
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
import m4_sparc_icm as ICM
from m5_sparc_vmkern import obj_symbols

RUN, STAGE = 'm3p966-cc', '08_build/runs/tools/m3p966-stage'
PREFIX = 'V966__'
BASE_RUN, BASE_PREFIX = 'm3p964-cc', 'V964__'
BASE_CMD = ('08_build/runs/tools/m3p964-cc.cmd', '0b3cbbce8ffff34569635fe74e91dac1f83a02ea6d980eed9a843e59f27c5518')
BASE_N = (502, 252)
BASE_LAST = 'V964__S4_020__machdep.o'
UNIT, KEY = ICM.UNIT, 'S4_021'
OUTNAME = PREFIX + KEY + '__' + UNIT + '.o'
REL = ICM.REL
OVL = '07_kernel/v183.34/sparc/' + REL
OVL_SHA = '5dee57b498c5f1008604a24f8bc3b9d45c9a7479084129779fb49766d27c558a'
PROBE_NN = '09'
PROBE_OBJ = '5fa75eda78c2ec0688bc8c8355fc0f8d73ec0e404e3ab881cf0d67ce6a0ca41f'
STAGE_964 = '08_build/runs/tools/m3p964-stage'
STAGE_964_SHA = '36381fed11117d16369620646df3f7ed73db3d78051843aa6c88013381a50410'
GATES, GATES964 = '08_build/artifacts/m3p966/gates/gates.json', '08_build/artifacts/m3p964/gates/gates.json'
FP966 = ('08_build/artifacts/m3p966/tools-pre.txt', '08_build/artifacts/m3p966/tools-post.txt')
FP_BASE = '08_build/artifacts/m4p965/p09-tools-post.txt'
REC964 = ('09_validation/reconstruction/m4-sparc-ks-adopt-20261204.json', '455a47aa')
REC965 = ('09_validation/reconstruction/m4-sparc-icm-965-20261204.json', '3a395065')
REC965P09 = ('09_validation/reconstruction/m4-sparc-icm-965p09-20261204.json', '6976358f')
REC = '09_validation/reconstruction/m4-sparc-ic-adopt-20261204.json'
README = '07_kernel/v183.34/README.md'
README_BEFORE = 'scratch/p966/README.md.before966'
ACCEPT_KEYS = ('global_ok', 'stage_ok', 'gates_ok', 'run_ok', 'cohort_ok', 'unit_ok', 'provenance_ok', 'modifications_ok', 'readme_ok', 'decision_ok')
TOK29 = tuple(KSA.TOK26) + tuple(KSA.NEW3)
NEW2 = ('`sparc/src/machdep/sparc/intr_iom.c`', '`--plan 966`')
LEDGER_BEFORE = (366, {'OBJECT_MATCH': 353, 'CODE_BSS_INFERRED': 13})


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def shab(b):
    return hashlib.sha256(b).hexdigest()


# ---- pure parts (tested by test_m4_sparc_icadopt.py) ----
def probe_out():
    return ICM.out(PROBE_NN)


def adopt_lines(base_text, p_runs, p_exps):
    """the m3p966-cc RUN and EXPECT lines: the m3p964-cc lines (V964__ -> V966__) and then the two plan 965 p09 lines (-M unchanged, compile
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
    assert sum(l.count(BASE_PREFIX) for l in r + e) == 0 and sum(l.count('P965') for l in r + e) == 0
    return r, e


def accept(S):
    return bool(all(S.get(k) is True for k in ACCEPT_KEYS))


def unit_ok(u):
    """ICM 'supported' with the code view of the probe object, the probe logs byte for byte with empty stderr, statuses 0, data check."""
    return bool(u.get('code_equal_probe') is True and u.get('logs_equal_probe') is True and u.get('stderr_empty') is True
                and u.get('cmd_status') == ['0', '0'] and (u.get('data') or {}).get('ok') is True and u.get('status') == 'supported'
                and u.get('supported') is True)


def ledger(before, names, ok):
    """the M4 ledger after plan 966: the plan 964 totals (accepted, by_grade) plus the named functions as OBJECT_MATCH; None if not accepted."""
    acc, bg = before
    if not ok:
        return None, None
    nb = dict(bg)
    nb['OBJECT_MATCH'] = nb['OBJECT_MATCH'] + len(names)
    assert sum(nb.values()) == acc + len(names)
    return acc + len(names), nb


def readme_sentence_ok(lines, before):
    """61 split entries; entry 46 = its plan 966 backup entry followed by the plan 966 sentence; the other entries unchanged; the 29 earlier tokens
    once each; the new path and --plan 966 once each, in the new tail."""
    if len(lines) != 61 or len(before) != 61 or lines[:45] != before[:45] or lines[46:] != before[46:] or not lines[45].startswith(before[45]):
        return False
    tail = lines[45][len(before[45]):]
    cnt = lambda s: sum(l.count(s) for l in lines)
    return tail.startswith(' `intr_iom` 구간은') and all(cnt(t) == 1 for t in TOK29) and all(cnt(t) == 1 and t in tail for t in NEW2)


# ---- file parts ----
def probe_lines():
    runs, exps = ICM.commands(PROBE_NN)
    frozen = open(os.path.join('08_build/runs/tools', ICM.rid(PROBE_NN) + '.cmd')).read().split('\n')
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
        f.write('# plan 966 (D282, D283): the plan 964 m3p964-cc lines (252 objects; output prefix renamed only) and then the plan 965 p09 '
                'intr_iom.c -M and compile lines (output renamed only), from m3p966-stage\n')
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def cmd_compare(out):
    import macho_obj
    assert out.endswith('.json') and not os.path.exists(out), out
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    r09 = json.load(open(REC965P09[0]))
    r08 = json.load(open(REC965[0]))
    p09 = open(ICM.cand(PROBE_NN), 'rb').read()
    ovl = open(OVL, 'rb').read()
    S['overlay_ok'] = (shab(ovl) == OVL_SHA == shab(p09) == r09['summary']['unit']['source_sha256'] and ovl == p09
                       and not os.path.exists('07_kernel/' + REL) and not os.path.exists('07_kernel/v183.34/common/' + REL))
    fp = [open(x).read() for x in FP966]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP_BASE).read() and sha(FP_BASE) == r09['inputs'][FP_BASE]
    S['records_ok'] = (sha(REC964[0]).startswith(REC964[1]) and sha(REC965[0]).startswith(REC965[1]) and sha(REC965P09[0]).startswith(REC965P09[1])
                       and r09['summary']['unit']['status'] == 'supported' and r09['summary']['global_ok'] is True and r09['iteration'] == 'p' + PROBE_NN
                       and r09['decision'] == ['D280', 'D281', 'D283'] and r08['summary']['unit']['status'] == 'supported' and r08['iteration'] == 'p08')
    prdir = os.path.join('08_build/runs', ICM.rid(PROBE_NN))
    S['probe_object_ok'] = sha(os.path.join(prdir, 'out', probe_out())) == PROBE_OBJ == r09['summary']['unit']['object'][1]
    ook, data_defs, strings, orig_data = ICM.original_facts(O)
    S['original_ok'] = ook
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'overlay_ok', 'fingerprints_ok', 'records_ok', 'probe_object_ok', 'original_ok'))
    # stage and gates
    m = json.load(open(STAGE + '.manifest.json'))
    b = {e[0]: e for e in json.load(open(STAGE_964 + '.manifest.json'))['files']}
    f = {e[0]: e for e in m['files']}
    S['stage'] = dict(plan=m['plan'], base=m['base'], test_stage=m['test_stage'], files=len(m['files']), replaced=len(m['replaced']), added=len(m['added']),
                      precheck=[x['check'] for x in m['precheck']], precheck_ok=len(m['precheck']) == 3 and all(x['ok'] for x in m['precheck']),
                      differ_from_964=sorted(k for k in f if k in b and f[k][2] != b[k][2]), new_paths=sorted(set(f) - set(b)), gone=sorted(set(b) - set(f)),
                      manifest_sha256=sha(STAGE + '.manifest.json'))
    S['stage_ok'] = (m['plan'] == 966 and m['base'] == C3A.STAGE_809 and m['base_manifest_sha256'] == C3A.STAGE_809_SHA == sha(C3A.STAGE_809 + '.manifest.json')
                     and m['overlays'] == ['07_kernel/v183.34/common', '07_kernel/v183.34/sparc'] and m['test_stage'] == STAGE_964
                     and m['test_stage_manifest_sha256'] == STAGE_964_SHA == sha(STAGE_964 + '.manifest.json')
                     and (len(m['replaced']), len(m['added'])) == (73, 23) and m['added'].count(REL) == 1 and S['stage']['precheck_ok']
                     and f[REL] == [REL, OVL, sha(OVL)] and S['stage']['differ_from_964'] == [] and S['stage']['new_paths'] == [REL]
                     and S['stage']['gone'] == [] and P.walk(STAGE) == {e[0]: e[2] for e in m['files']})
    g = json.load(open(GATES))
    g964 = json.load(open(GATES964))['gates']
    S['gates'] = {k: v['ok'] for k, v in g['gates'].items()}
    S['gates_ok'] = (g['plan'] == 966 and set(g['gates']) == set(g964) | {'sparc964'} and 'sparc964' not in g964 and all(v['ok'] for v in g['gates'].values()))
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
    # the 252 objects and commands 0-501 against m3p964-cc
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
    gt = ICM.gates(ob, syms, orig_names, data_defs, image_names)
    u['gates'] = gt
    places = {kk: int(v, 16) for kk, v in ICM.want_places().items()}
    c = O.mod.compare(O.img, p, places, None, {'__TEXT,__text'})
    u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    u['placements'] = {kk: (hex(x) if x is not None else None) for kk, x in c['placements'].items()}
    u['functions'] = [dict(names=x['names'], section=x['section'], range=x['object_range'], image_range=x['image_range'], verdict=x['verdict'],
                           bytes=x['byte_differences'], refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified']),
                           data_sections=sorted(x['data_sections'].items())) for x in c['functions']]
    ds = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__DATA', '__data')]
    l1d = (c.get('sections') or {}).get('__DATA,__data')
    u['data'] = ICM.data_check(dd[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if ds else None, ds[0]['relocs'] if ds else [], orig_data,
                               strings, l1d)
    u.update(ICM.judge(S['run_ok'] and u['cmd_status'] == ['0', '0'], True, True, gt, u['l1'], u['placements'], u['functions'], S['global_ok'],
                       u['data']['ok']))
    u['names'] = [nm for nm, a, s_ in ICM.FUNCS if nm not in ICM.LOCAL_TEXT]
    u['unnamed'] = [dict(address=hex(a), size=s_, provisional_name=nm) for nm, a, s_ in ICM.FUNCS if nm in ICM.LOCAL_TEXT]
    u['ok'] = unit_ok(u)
    S['unit'] = u
    S['unit_ok'] = u['ok']
    before = json.load(open(REC964[0]))['summary']['m4_ledger']
    assert (before['accepted'], before['by_grade']) == LEDGER_BEFORE and len(u['names']) == 14
    added = collections.OrderedDict((nm, 'OBJECT_MATCH' if S['unit_ok'] else 'not accepted') for nm in u['names'])
    acc, bg = ledger(LEDGER_BEFORE, u['names'], S['unit_ok'])
    S['m4_ledger'] = dict(added=added, before_accepted=before['accepted'], before_by_grade=before['by_grade'],
                          note=before['note'] + '; plan 966: intr_iom 14 (OBJECT_MATCH; the unnamed static helper 0xf009921c not counted) (D280-D283)',
                          unnamed=u['unnamed'], accepted=acc, by_grade=bg)
    # documents (own row and sentence only)
    prov = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l]
    pr = [r for r in prov if r[0] == OVL]
    S['provenance_ok'] = (len(pr) == 1 and len(pr[0]) == 7 and pr[0][1] == 'authored' and pr[0][5].endswith('file SHA-256 ' + sha(OVL))
                          and pr[0][6].split('; ') == [REC965[0], REC965P09[0], REC])
    md = open('07_kernel/MODIFICATIONS.md', encoding='utf-8').read().split('\n')
    mr = [l for l in md if '`v183.34/sparc/%s`' % REL in l]
    S['modifications_ok'] = len(mr) == 1 and mr[0].startswith('| 2026-12-04 | ') and 'plan 966 (D282, D283)' in mr[0]
    S['readme_ok'] = readme_sentence_ok(open(README, encoding='utf-8').read().split('\n'), open(README_BEFORE, encoding='utf-8').read().split('\n'))
    dl = open('02_plan/DECISIONS.md', encoding='utf-8').read().split('\n')
    S['decision_ok'] = (all(sum(1 for l in dl if l.startswith('| %s | 사용자 확정 |' % x)) == 1 for x in ('D280', 'D281', 'D282', 'D283'))
                        and any(l.startswith('| D282 | 사용자 확정 |') and '"§966 에서 받아들임 (Recommended)"' in l for l in dl)
                        and any(l.startswith('| D283 | 사용자 확정 |') and '"p09 에서 고친 뒤 받아들임 (Recommended)"' in l for l in dl))
    S['accepted'] = accept(S)
    here = os.path.dirname(os.path.abspath(__file__))
    files = [OVL, ICM.cand(PROBE_NN), BASE_CMD[0], STAGE + '.manifest.json', STAGE_964 + '.manifest.json', GATES, GATES964, REC964[0], REC965[0],
             REC965P09[0], os.path.join('08_build/runs/tools', ICM.rid(PROBE_NN) + '.cmd'), FP_BASE, os.path.join(prdir, 'out', probe_out())] + \
        list(FP966) + [os.path.join('08_build/runs/tools', RUN + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'input.expected'),
                       os.path.join(rdir, 'output.manifest'), README_BEFORE]
    files = list(collections.OrderedDict.fromkeys(files))
    json.dump(dict(plan=966, decisions=['D280', 'D281', 'D282', 'D283'], run=RUN, stage=STAGE, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={nm: sha(os.path.join(here, nm)) for nm in ('m4_sparc_icadopt.py', 'stage_sparc.py', 'm4_sparc_icm.py', 'm4_sparc_ksadopt.py',
                                                                    'm4_sparc_c3adopt.py', 'm4_sparc_maadopt.py', 'm4_sparc_ckd.py', 'm4_sparc_ckp.py',
                                                                    'm4_sparc_sccs.py', 'm4_sparc_mdc.py', 'm5_sparc_vuadopt.py', 'm5_sparc_vmkern.py',
                                                                    'm5_sparc_vmunix.py', 'm3_sparc_wide.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py',
                                                                    'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); 07 main tree unchanged; intr_iom.c is written from the original bytes (D024, D237); '
                          'the one-file unit is a clue from the string order and the M2 row, not a proven original object boundary; the 4 zero bytes at '
                          '__data 14908 come from a provisional local static (D281; not told apart by the bytes from an 8-aligned _dvma_incoherent); _DVMA '
                          'is an ABS symbol of the original (a link obligation); the link order is left to the link',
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
