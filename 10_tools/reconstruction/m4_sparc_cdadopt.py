#!/usr/bin/env python3
"""m4_sparc_cdadopt.py -- plan 996 (D332, D333): the two new SPARC overlay files 07_kernel/v183.34/sparc/src/bsd/dev/sparc/consconf.c and
dma.c (= the plan 995 p03 C2 texts byte for byte) (stage_sparc.py --plan 996).  Run m3p996-cc recompiles from m3p996-stage the 268 objects
of the plan 994 run m3p994-cc (output prefix V994__ -> V996__ only) and then the four plan 995 p03 C2 lines (RUN 2-5 of the probe: for each of
ccf and dma the -M line unchanged, its source already being the adoption path, and the compile line with only its output renamed,
P995p03__<key>__<unit>.o -> V996__S4_0NN__<unit>.o).  The 268 objects must be file-identical to m3p994-cc with equal status and logs
(commands 0-533).  The 07 files must be the plan 995 p03 texts.  Each new object (commands 534 + 2j, 535 + 2j) must have the code view of its
plan 995 p03 probe object (m4_sparc_ckd.obj_view; file and debug-entry equality recorded only), the probe's logs 2 + 2j and 3 + 2j byte for
byte with empty stderr, and the plan 995 judgement (m4_sparc_cdm original_ok(O) once; per unit gates with the SECT/ABS and image names and
the relocation targets (m4_sparc_fbm.reloc_targets), data_check with the relocations and the L1 data section, L1 with the pinned places,
judge; and the COMMON sizes against the original spacing, common_gaps and commons_check): 'supported' with commons_ok -> OBJECT_MATCH.  The M4
ledger adds the nine named functions to the plan 994 grade totals as OBJECT_MATCH.  SPARC only, compile only; earlier tools are used, not
changed.  Written on m4_sparc_leadopt.py (plan 992); the difference is kept in scratch/p996/cdadopt-vs-leadopt.diff.
  python3 10_tools/reconstruction/m4_sparc_cdadopt.py cmd | compare RECORD.json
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
import m4_sparc_sgadopt as SGA
import m4_sparc_fbm as FBM
import m4_sparc_cdm as CDM
import m4_sparc_kdpadopt as KA
from m5_sparc_vmkern import obj_symbols

RUN, STAGE = 'm3p996-cc', '08_build/runs/tools/m3p996-stage'
PREFIX = 'V996__'
BASE_RUN, BASE_PREFIX = 'm3p994-cc', 'V994__'
BASE_CMD = ('08_build/runs/tools/m3p994-cc.cmd', '59a4b583')
BASE_N = (534, 268)
BASE_LAST = 'V994__S4_036__kdp.o'
UNITS = [('ccf', 'S4_037'), ('dma', 'S4_038')]
C2 = [u for u, k in UNITS]
OUTNAME = {u: PREFIX + k + '__' + u + '.o' for u, k in UNITS}
REL = {u: CDM.U[u]['rel'] for u, k in UNITS}
OVL = {u: '07_kernel/v183.34/sparc/' + REL[u] for u, k in UNITS}
OVL_SHA = {'ccf': '5854af41', 'dma': '0d3c06a6'}
PROBE_NN = '03'
PROBE_OBJ = {'ccf': '5497135a', 'dma': '28465a74'}
PROBE_J = {u: 1 + j for j, u in enumerate(C2)}          # the unit's place in the plan 995 probe run (cdall is 0, cplus 3)
NAMES = {'ccf': ['_cninit', '_consconfig', '_findcons', '_set_keyclick'], 'dma': ['_dmaidentify', '_dmaattach', '_dma_alloc', '_dma_free', '_dmaintr']}
STAGE_994 = '08_build/runs/tools/m3p994-stage'
STAGE_994_SHA = 'beb1a83983888ab2b8bab8e29b32ef144fd09f32a665c7fe7af36e6ce5b856a1'
GATES, GATES994 = '08_build/artifacts/m3p996/gates/gates.json', '08_build/artifacts/m3p994/gates/gates.json'
FP996 = ('08_build/artifacts/m3p996/tools-pre.txt', '08_build/artifacts/m3p996/tools-post.txt')
FP_BASE = '08_build/artifacts/m4p995/p03-tools-post.txt'
REC994 = ('09_validation/reconstruction/m4-sparc-kdp-adopt-20261207.json', '559d3c9a')
REC995 = ('09_validation/reconstruction/m4-sparc-cdm-995-20261208.json', '35c14f99')
REC = '09_validation/reconstruction/m4-sparc-cd-adopt-20261208.json'
README = '07_kernel/v183.34/README.md'
README_BEFORE = 'scratch/p996/README.md.before996'
ACCEPT_KEYS = ('global_ok', 'stage_ok', 'gates_ok', 'run_ok', 'cohort_ok', 'units_ok', 'provenance_ok', 'modifications_ok', 'readme_ok', 'decision_ok')
TOK56 = tuple(KA.TOK54) + tuple(KA.NEW2)
NEW3 = tuple('`sparc/%s`' % REL[u] for u, k in UNITS) + ('`--plan 996`',)
LEDGER_BEFORE = (463, {'OBJECT_MATCH': 424, 'CODE_BSS_INFERRED': 39})

def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def shab(b):
    return hashlib.sha256(b).hexdigest()


# ---- pure parts (tested by test_m4_sparc_leadopt.py) ----
def probe_out(u):
    return CDM.out(PROBE_NN, u)


def c2_lines(runs, exps):
    """the C2 part of the plan 995 probe lines: RUN lines 2-5 (ccf, dma; -M then compile each) and EXPECT lines 1-2 (m4_sparc_cdm writes
    cdall first, cplus after)."""
    assert list(CDM.U) == ['cdall', 'ccf', 'dma', 'cplus'] and C2 == list(CDM.U)[1:3] and CDM.FORMS['C2'] == C2
    assert len(runs) == 8 and len(exps) == 4 and exps == ['EXPECT ' + CDM.out(PROBE_NN, u) for u in CDM.U]
    for j, u in enumerate(C2):
        assert runs[2 + 2 * j].split()[-1] == 'src/' + REL[u] and runs[3 + 2 * j].split()[-1] == 'stage/' + probe_out(u)
    return runs[2:6], exps[1:3]


def adopt_lines(base_text, p_runs, p_exps):
    """the m3p996-cc RUN and EXPECT lines: the m3p994-cc lines (V994__ -> V996__) and then the four plan 995 p03 C2 lines (-M unchanged,
    compile output renamed only) with their EXPECT lines."""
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
    assert sum(l.count(BASE_PREFIX) for l in r + e) == 0 and sum(l.count('P995') for l in r + e) == 0
    assert sum(l.count(x) for l in r + e for x in ('cdall', 'cplus', 'consdma', 'consplus')) == 0
    return r, e


def accept(S):
    return bool(all(S.get(k) is True for k in ACCEPT_KEYS))


def unit_ok(u):
    """CDM 'supported' with the code view of the probe object, the probe logs byte for byte with empty stderr, statuses 0, data check, and the
    COMMON sizes within the original spacing."""
    return bool(u.get('code_equal_probe') is True and u.get('logs_equal_probe') is True and u.get('stderr_empty') is True
                and u.get('cmd_status') == ['0', '0'] and (u.get('data') or {}).get('ok') is True and u.get('status') == 'supported'
                and u.get('supported') is True and u.get('commons_ok') is True)


def ledger(before, names, ok):
    """the M4 ledger after plan 996: the plan 994 totals (accepted, by_grade) plus the named functions as OBJECT_MATCH; None if not accepted."""
    acc, bg = before
    if not ok:
        return None, None
    nb = dict(bg)
    nb['OBJECT_MATCH'] = nb['OBJECT_MATCH'] + len(names)
    assert sum(nb.values()) == acc + len(names)
    return acc + len(names), nb


def readme_sentence_ok(lines, before):
    """61 split entries; entry 46 = its plan 996 backup entry followed by the plan 996 sentence; the other entries unchanged; the 56 earlier tokens
    once each; the two new paths and --plan 996 once each, in the new tail."""
    if len(lines) != 61 or len(before) != 61 or lines[:45] != before[:45] or lines[46:] != before[46:] or not lines[45].startswith(before[45]):
        return False
    tail = lines[45][len(before[45]):]
    cnt = lambda s: sum(l.count(s) for l in lines)
    return tail.startswith(' sparc-354 조각(') and all(cnt(t) == 1 for t in TOK56) and all(cnt(t) == 1 and t in tail for t in NEW3)


# ---- file parts ----
def probe_lines():
    runs, exps = CDM.commands(PROBE_NN)
    frozen = open(os.path.join('08_build/runs/tools', CDM.rid(PROBE_NN) + '.cmd')).read().split('\n')
    assert [l for l in frozen if l.startswith('RUN ')] == runs and [l for l in frozen if l.startswith('EXPECT ')] == exps
    return c2_lines(runs, exps)


def lines_now():
    r, e = probe_lines()
    assert sha(BASE_CMD[0]).startswith(BASE_CMD[1])
    return adopt_lines(open(BASE_CMD[0]).read(), r, e)


def cmd_cmd():
    runs, exps = lines_now()
    p = os.path.join('08_build/runs/tools', RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 996 (D332, D333): the plan 994 m3p994-cc lines (268 objects; output prefix renamed only) and then the plan 995 p03 '
                'C2 consconf.c and dma.c -M and compile lines (output renamed only), from m3p996-stage\n')
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def cmd_compare(out):
    import macho_obj
    assert out.endswith('.json') and not os.path.exists(out), out
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    r95 = json.load(open(REC995[0]))
    p03 = {u: open(CDM.cand(PROBE_NN, u), 'rb').read() for u, k in UNITS}
    ovl = {u: open(OVL[u], 'rb').read() for u, k in UNITS}
    S['overlay_ok'] = all(shab(ovl[u]).startswith(OVL_SHA[u]) and shab(ovl[u]) == shab(p03[u]) == r95['summary']['units'][u]['source_sha256']
                          and ovl[u] == p03[u] and not os.path.exists('07_kernel/' + REL[u]) and not os.path.exists('07_kernel/v183.34/common/' + REL[u])
                          for u, k in UNITS)
    fp = [open(x).read() for x in FP996]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP_BASE).read() and sha(FP_BASE) == r95['inputs'][FP_BASE]
    S['records_ok'] = (sha(REC994[0]).startswith(REC994[1]) and sha(REC995[0]).startswith(REC995[1])
                       and r95['summary']['forms']['C2'] is True and r95['summary']['global_ok'] is True
                       and r95['summary']['run']['run_ok'] is True and r95['iteration'] == 'p' + PROBE_NN and r95['plan'] == 995 and r95['decision'] == ['D332']
                       and all(r95['summary']['units'][u]['status'] == 'supported' and r95['summary']['units'][u]['supported'] is True
                               and r95['summary']['units'][u]['stderr_empty'] is True and r95['summary']['units'][u]['commons_ok'] is True
                               for u, k in UNITS))
    prdir = os.path.join('08_build/runs', CDM.rid(PROBE_NN))
    S['probe_object_ok'] = all(sha(os.path.join(prdir, 'out', probe_out(u))).startswith(PROBE_OBJ[u])
                               and sha(os.path.join(prdir, 'out', probe_out(u))) == r95['summary']['units'][u]['object'][1] for u, k in UNITS)
    S['original_ok'] = CDM.original_ok(O)
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'overlay_ok', 'fingerprints_ok', 'records_ok', 'probe_object_ok', 'original_ok'))
    # stage and gates
    m = json.load(open(STAGE + '.manifest.json'))
    b = {e[0]: e for e in json.load(open(STAGE_994 + '.manifest.json'))['files']}
    f = {e[0]: e for e in m['files']}
    S['stage'] = dict(plan=m['plan'], base=m['base'], test_stage=m['test_stage'], files=len(m['files']), replaced=len(m['replaced']), added=len(m['added']),
                      precheck=[x['check'] for x in m['precheck']], precheck_ok=len(m['precheck']) == 6 and all(x['ok'] for x in m['precheck']),
                      differ_from_994=sorted(k for k in f if k in b and f[k][2] != b[k][2]), new_paths=sorted(set(f) - set(b)), gone=sorted(set(b) - set(f)),
                      manifest_sha256=sha(STAGE + '.manifest.json'))
    S['stage_ok'] = (m['plan'] == 996 and m['base'] == C3A.STAGE_809 and m['base_manifest_sha256'] == C3A.STAGE_809_SHA == sha(C3A.STAGE_809 + '.manifest.json')
                     and m['overlays'] == ['07_kernel/v183.34/common', '07_kernel/v183.34/sparc'] and m['test_stage'] == STAGE_994
                     and m['test_stage_manifest_sha256'] == STAGE_994_SHA == sha(STAGE_994 + '.manifest.json')
                     and (len(m['replaced']), len(m['added'])) == (73, 40) and len(m['files']) == 922 and all(m['added'].count(REL[u]) == 1 for u, k in UNITS)
                     and S['stage']['precheck_ok'] and all(f[REL[u]] == [REL[u], OVL[u], sha(OVL[u])] for u, k in UNITS)
                     and S['stage']['differ_from_994'] == [] and S['stage']['new_paths'] == sorted(REL.values())
                     and S['stage']['gone'] == [] and P.walk(STAGE) == {e[0]: e[2] for e in m['files']})
    g = json.load(open(GATES))
    g994 = json.load(open(GATES994))['gates']
    S['gates'] = {k: v['ok'] for k, v in g['gates'].items()}
    S['gates_ok'] = (g['plan'] == 996 and set(g['gates']) == set(g994) | {'sparc994'} and 'sparc994' not in g994 and len(g['gates']) == 83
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
    # the 268 objects and commands 0-533 against m3p994-cc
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
    # the units
    plog = os.path.join(prdir, 'out', '_log')
    defined_names = {y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] in ('SECT', 'ABS')}
    image_names = {y['name'] for y in O.img.o['symbols'] if not y['stab']}
    units = collections.OrderedDict()
    for j, (un, key) in enumerate(UNITS):
        k = n + 2 * j
        pj = PROBE_J[un]
        u = collections.OrderedDict(index=[k, k + 1], probe_index=[2 * pj, 2 * pj + 1])
        p = os.path.join(rdir, 'out', OUTNAME[un])
        dd = open(p, 'rb').read()
        u['object'] = [p, shab(dd)]
        pd = open(os.path.join(prdir, 'out', probe_out(un)), 'rb').read()
        u['logs_equal_probe'] = VA.log(logd, k) == VA.log(plog, 2 * pj) and VA.log(logd, k + 1) == VA.log(plog, 2 * pj + 1)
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
        tg = FBM.reloc_targets(ob, dd)
        u['targets_outside'] = [list(t) for t in tg if not t[5]][:20]
        gt = CDM.gates(un, ob, syms, defined_names, image_names, tg)
        u['gates'] = gt
        places = {kk: int(v, 16) for kk, v in CDM.want_places(un).items()}
        sname = {x['index']: '%s,%s' % (x['segname'], x['sectname']) for x in ob['sections']}
        c = O.mod.compare(O.img, p, places, None, {'__TEXT,__text'})
        u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
        u['placements'] = {kk: (hex(x) if x is not None else None) for kk, x in c['placements'].items()}
        u['functions'] = [dict(names=x['names'], section=x['section'], range=x['object_range'], image_range=x['image_range'], verdict=x['verdict'],
                               bytes=x['byte_differences'], refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified']),
                               data_sections={sname[kk]: v for kk, v in sorted(x['data_sections'].items())}) for x in c['functions']]
        ds = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__DATA', '__data')]
        l1d = (c.get('sections') or {}).get('__DATA,__data')
        u['data'] = CDM.data_check(un, dd[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if len(ds) == 1 else None, ds[0]['relocs'] if len(ds) == 1 else [],
                                   O.img.read(CDM.U[un]['data'], CDM.U[un]['dmax']), l1d)
        dep_ok = S['run_ok'] and chk['status'] and status[k][1] == '0'
        compiled = S['run_ok'] and chk['status'] and status[k + 1][1] == '0' and os.path.isfile(p)
        u.update(CDM.judge(un, S['run_ok'], dep_ok, compiled, gt, u['l1'], u['placements'], u['functions'], S['global_ok'], u['data']['ok'], u['stderr_empty']))
        u['commons_sizes'] = sorted([x[0], x[4]] for x in syms if x[1] == 'COMMON')
        u['commons_gaps'] = CDM.common_gaps(O, [x[0] for x in u['commons_sizes']])
        u['commons_ok'] = CDM.commons_check([tuple(x) for x in u['commons_sizes']], u['commons_gaps'])
        u['names'] = [nm for nm, a, s_ in CDM.U[un]['funcs']]
        assert u['names'] == NAMES[un]
        u['ok'] = unit_ok(u)
        units[un] = u
    S['units'] = units
    S['units_ok'] = all(units[un]['ok'] for un, k in UNITS)
    before = json.load(open(REC994[0]))['summary']['m4_ledger']
    assert (before['accepted'], before['by_grade']) == LEDGER_BEFORE
    allnames = [nm for un, k in UNITS for nm in units[un]['names']]
    assert len(allnames) == 9 and len(set(allnames)) == 9
    added = collections.OrderedDict((nm, 'OBJECT_MATCH' if S['units_ok'] else 'not accepted') for nm in allnames)
    acc, bg = ledger(LEDGER_BEFORE, allnames, S['units_ok'])
    S['m4_ledger'] = dict(added=added, before_accepted=before['accepted'], before_by_grade=before['by_grade'],
                          note=before['note'] + '; plan 996: consconf 4, dma 5 (OBJECT_MATCH) (D332, D333)',
                          unnamed=[], accepted=acc, by_grade=bg)
    # documents (own row and sentence only)
    prov = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l]
    pr = {u: [r for r in prov if r[0] == OVL[u]] for u, k in UNITS}
    S['provenance_ok'] = all(len(pr[u]) == 1 and len(pr[u][0]) == 7 and pr[u][0][1] == 'authored' and pr[u][0][5].endswith('file SHA-256 ' + sha(OVL[u]))
                             and pr[u][0][6].split('; ') == [REC995[0], REC] for u, k in UNITS)
    md = open('07_kernel/MODIFICATIONS.md', encoding='utf-8').read().split('\n')
    mr = {u: [l for l in md if '`v183.34/sparc/%s`' % REL[u] in l] for u, k in UNITS}
    S['modifications_ok'] = all(len(mr[u]) == 1 and mr[u][0].startswith('| 2026-12-08 | ') and 'plan 996 (D332, D333)' in mr[u][0] for u, k in UNITS)
    S['readme_ok'] = readme_sentence_ok(open(README, encoding='utf-8').read().split('\n'), open(README_BEFORE, encoding='utf-8').read().split('\n'))
    dl = open('02_plan/DECISIONS.md', encoding='utf-8').read().split('\n')
    S['decision_ok'] = (all(sum(1 for l in dl if l.startswith('| %s | 사용자 확정 |' % x)) == 1 for x in ('D332', 'D333'))
                        and any(l.startswith('| D332 | 사용자 확정 |') and '"sparc-354 탐침 (Recommended)"' in l for l in dl)
                        and any(l.startswith('| D333 | 사용자 확정 |') and '"C2 로 07 반영 계획 (Recommended)"' in l for l in dl))
    S['accepted'] = accept(S)
    here = os.path.dirname(os.path.abspath(__file__))
    files = list(OVL.values()) + [CDM.cand(PROBE_NN, u) for u, k in UNITS] + [BASE_CMD[0], STAGE + '.manifest.json', STAGE_994 + '.manifest.json', GATES,
                                                                              GATES994, REC994[0], REC995[0],
                                                                              os.path.join('08_build/runs/tools', CDM.rid(PROBE_NN) + '.cmd'), FP_BASE] + \
        [os.path.join(prdir, 'out', probe_out(u)) for u, k in UNITS] + list(FP996) + \
        [os.path.join('08_build/runs/tools', RUN + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'input.expected'),
         os.path.join(rdir, 'output.manifest'), README_BEFORE]
    files = list(collections.OrderedDict.fromkeys(files))
    json.dump(dict(plan=996, decisions=['D332', 'D333'], run=RUN, stage=STAGE, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={nm: sha(os.path.join(here, nm)) for nm in ('m4_sparc_cdadopt.py', 'm4_sparc_cdm.py', 'm4_sparc_kdpadopt.py', 'm4_sparc_leadopt.py', 'stage_sparc.py', 'm4_sparc_lem.py', 'm4_sparc_fbm.py', 'm4_sparc_sgadopt.py', 'm4_sparc_fbadopt.py',
                                                                    'm4_sparc_scm.py', 'm4_sparc_zaadopt.py', 'm4_sparc_ksadopt.py', 'm4_sparc_c3adopt.py',
                                                                    'm4_sparc_maadopt.py', 'm4_sparc_ckd.py', 'm4_sparc_ckp.py', 'm4_sparc_sccs.py',
                                                                    'm4_sparc_mdc.py', 'm5_sparc_vuadopt.py', 'm5_sparc_vmkern.py', 'm5_sparc_vmunix.py',
                                                                    'm3_sparc_wide.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py',
                                                                    'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); 07 main tree unchanged; the two files are written from the original bytes (D024, '
                          'D237); the file division C2 is the user choice (D333): plan 995 found C1, C2 and C3 all matching, so the original file '
                          'boundaries are not decided; the file, structure, field, macro and static names are provisional; the shared head comment names '
                          'the plan 995 probe; the tty.h tentative definitions stay COMMON in the objects; the link order is left to the link',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict({k: S[k] for k in ACCEPT_KEYS}, accepted=S['accepted'], cohort=S['cohort'],
                          units={un: dict(cmd_status=u['cmd_status'], status=u['status'], code_equal_probe=u['code_equal_probe'],
                                          file_equal_probe=u['file_equal_probe'], stabs=u['stabs'], logs_equal_probe=u['logs_equal_probe'], l1=u['l1'],
                                          data=u['data'], commons_ok=u['commons_ok'], ok=u['ok']) for un, u in units.items()},
                          m4=dict(accepted=S['m4_ledger']['accepted'], by_grade=S['m4_ledger']['by_grade'])),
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
