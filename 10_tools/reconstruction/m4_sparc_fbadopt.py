#!/usr/bin/env python3
"""m4_sparc_fbadopt.py -- plan 987 (D321, D322): the four new SPARC overlay files 07_kernel/v183.34/sparc/src/bsd/dev/sparc/fbutil.c,
cg14.c, sx.c and s24.c (= the plan 986 p02 F4 texts byte for byte) (stage_sparc.py --plan 987).  Run m3p987-cc recompiles from m3p987-stage
the 260 objects of the plan 981 run m3p981-cc (output prefix V981__ -> V987__ only) and then the eight plan 986 p02 F4 lines (for each of
fbutil, cg14, sx, s24 the -M line unchanged, its source already being the adoption path, and the compile line with only its output renamed,
P986p02__<key>__<unit>.o -> V987__S4_0NN__<unit>.o).  The 260 objects must be file-identical to m3p981-cc with equal status and logs
(commands 0-517).  The 07 files must be the plan 986 p02 F4 texts.  Each new object (commands 518 + 2j, 519 + 2j) must have the code view
of its plan 986 p02 probe object (m4_sparc_ckd.obj_view; file and debug-entry equality recorded only), the probe's logs 2 + 2j and 3 + 2j
byte for byte with empty stderr, and the plan 986 judgement (m4_sparc_fbm original_ok, gates with the SECT/ABS and image names and the
relocation targets, data_check with the relocations and the L1 data section, L1 with the pinned places, judge): 'supported' ->
OBJECT_MATCH.  The M4 ledger adds the eight named functions to the plan 981 grade totals as OBJECT_MATCH.  SPARC only, compile only;
earlier tools are used, not changed.  Written on m4_sparc_sccadopt.py (plan 979) with four units and the m4_sparc_fbm interfaces (plan
987.4); the difference from m4_sparc_sccadopt.py is kept in scratch/p987/fbadopt-vs-sccadopt.diff.
  python3 10_tools/reconstruction/m4_sparc_fbadopt.py cmd | compare RECORD.json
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
import m4_sparc_rsadopt as RSA
import m4_sparc_fbm as FBM
from m5_sparc_vmkern import obj_symbols

RUN, STAGE = 'm3p987-cc', '08_build/runs/tools/m3p987-stage'
PREFIX = 'V987__'
BASE_RUN, BASE_PREFIX = 'm3p981-cc', 'V981__'
BASE_CMD = ('08_build/runs/tools/m3p981-cc.cmd', '6c98be5b')
BASE_N = (518, 260)
BASE_LAST = 'V981__S4_028__scsi_resource.o'
UNITS = [('fbutil', 'S4_029'), ('cg14', 'S4_030'), ('sx', 'S4_031'), ('s24', 'S4_032')]
F4 = [u for u, k in UNITS]
OUTNAME = {u: PREFIX + k + '__' + u + '.o' for u, k in UNITS}
REL = {u: FBM.U[u]['rel'] for u, k in UNITS}
OVL = {u: '07_kernel/v183.34/sparc/' + REL[u] for u, k in UNITS}
OVL_SHA = {'fbutil': '03f49771', 'cg14': 'dab9b1d6', 'sx': 'ea807da8', 's24': 'c30a3a2a'}
PROBE_NN = '02'
PROBE_OBJ = {'fbutil': '014399e2', 'cg14': 'e2ad1558', 'sx': '13cb461c', 's24': '7ac1c43a'}
PROBE_J = {u: 1 + j for j, u in enumerate(F4)}          # the unit's place in the plan 986 probe run (fball is 0)
NAMES = {'fbutil': ['_fbopen', '_fbgetpage'], 'cg14': ['_cg14_identify', '_cg14_attach'], 'sx': ['_sx_identify', '_sx_attach'],
         's24': ['_s24_identify', '_s24_attach']}
STAGE_981 = '08_build/runs/tools/m3p981-stage'
STAGE_981_SHA = 'db0a5174681ea29fd8c6d9528d387b94552bcd42e44a14e4567de34773759a77'
GATES, GATES981 = '08_build/artifacts/m3p987/gates/gates.json', '08_build/artifacts/m3p981/gates/gates.json'
FP987 = ('08_build/artifacts/m3p987/tools-pre.txt', '08_build/artifacts/m3p987/tools-post.txt')
FP_BASE = '08_build/artifacts/m4p986/p02-tools-post.txt'
REC981 = ('09_validation/reconstruction/m4-sparc-rs-adopt-20261205.json', '85cfb324')
REC986 = ('09_validation/reconstruction/m4-sparc-fbm-986-20261207.json', '2df37716')
REC = '09_validation/reconstruction/m4-sparc-fb-adopt-20261207.json'
README = '07_kernel/v183.34/README.md'
README_BEFORE = 'scratch/p987/README.md.before987'
ACCEPT_KEYS = ('global_ok', 'stage_ok', 'gates_ok', 'run_ok', 'cohort_ok', 'units_ok', 'provenance_ok', 'modifications_ok', 'readme_ok', 'decision_ok')
TOK44 = tuple(RSA.TOK42) + tuple(RSA.NEW2)
NEW5 = tuple('`sparc/%s`' % REL[u] for u, k in UNITS) + ('`--plan 987`',)
LEDGER_BEFORE = (434, {'OBJECT_MATCH': 409, 'CODE_BSS_INFERRED': 25})

def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def shab(b):
    return hashlib.sha256(b).hexdigest()


# ---- pure parts (tested by test_m4_sparc_sccadopt.py) ----
def probe_out(u):
    return FBM.out(PROBE_NN, u)


def f4_lines(runs, exps):
    """the F4 part of the plan 986 probe lines: RUN lines 2-9 (fbutil, cg14, sx, s24; -M then compile each) and EXPECT lines 1-4
    (m4_sparc_fbm writes fball first)."""
    assert len(runs) == 10 and len(exps) == 5 and exps == ['EXPECT ' + FBM.out(PROBE_NN, u) for u in FBM.U] and list(FBM.U)[0] == 'fball'
    for j, u in enumerate(F4):
        assert runs[2 + 2 * j].split()[-1] == 'src/' + REL[u] and runs[3 + 2 * j].split()[-1] == 'stage/' + probe_out(u)
    return runs[2:10], exps[1:5]


def adopt_lines(base_text, p_runs, p_exps):
    """the m3p987-cc RUN and EXPECT lines: the m3p981-cc lines (V981__ -> V987__) and then the eight plan 986 p02 F4 lines (-M unchanged,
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
    assert sum(l.count(BASE_PREFIX) for l in r + e) == 0 and sum(l.count('P986') for l in r + e) == 0 and sum(l.count('fball') for l in r + e) == 0
    return r, e


def accept(S):
    return bool(all(S.get(k) is True for k in ACCEPT_KEYS))


def unit_ok(u):
    """FBM 'supported' with the code view of the probe object, the probe logs byte for byte with empty stderr, statuses 0, data check."""
    return bool(u.get('code_equal_probe') is True and u.get('logs_equal_probe') is True and u.get('stderr_empty') is True
                and u.get('cmd_status') == ['0', '0'] and (u.get('data') or {}).get('ok') is True and u.get('status') == 'supported'
                and u.get('supported') is True)


def ledger(before, names, ok):
    """the M4 ledger after plan 987: the plan 981 totals (accepted, by_grade) plus the named functions as OBJECT_MATCH; None if not accepted."""
    acc, bg = before
    if not ok:
        return None, None
    nb = dict(bg)
    nb['OBJECT_MATCH'] = nb['OBJECT_MATCH'] + len(names)
    assert sum(nb.values()) == acc + len(names)
    return acc + len(names), nb


def readme_sentence_ok(lines, before):
    """61 split entries; entry 46 = its plan 987 backup entry followed by the plan 987 sentence; the other entries unchanged; the 44 earlier tokens
    once each; the four new paths and --plan 987 once each, in the new tail."""
    if len(lines) != 61 or len(before) != 61 or lines[:45] != before[:45] or lines[46:] != before[46:] or not lines[45].startswith(before[45]):
        return False
    tail = lines[45][len(before[45]):]
    cnt = lambda s: sum(l.count(s) for l in lines)
    return tail.startswith(' fb 조각(') and all(cnt(t) == 1 for t in TOK44) and all(cnt(t) == 1 and t in tail for t in NEW5)


# ---- file parts ----
def probe_lines():
    runs, exps = FBM.commands(PROBE_NN)
    frozen = open(os.path.join('08_build/runs/tools', FBM.rid(PROBE_NN) + '.cmd')).read().split('\n')
    assert [l for l in frozen if l.startswith('RUN ')] == runs and [l for l in frozen if l.startswith('EXPECT ')] == exps
    return f4_lines(runs, exps)


def lines_now():
    r, e = probe_lines()
    assert sha(BASE_CMD[0]).startswith(BASE_CMD[1])
    return adopt_lines(open(BASE_CMD[0]).read(), r, e)


def cmd_cmd():
    runs, exps = lines_now()
    p = os.path.join('08_build/runs/tools', RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 987 (D321, D322): the plan 981 m3p981-cc lines (260 objects; output prefix renamed only) and then the plan 986 p02 '
                'F4 fbutil.c, cg14.c, sx.c and s24.c -M and compile lines (output renamed only), from m3p987-stage\n')
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def cmd_compare(out):
    import macho_obj
    assert out.endswith('.json') and not os.path.exists(out), out
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    r86 = json.load(open(REC986[0]))
    p02 = {u: open(FBM.cand(PROBE_NN, u), 'rb').read() for u, k in UNITS}
    ovl = {u: open(OVL[u], 'rb').read() for u, k in UNITS}
    S['overlay_ok'] = all(shab(ovl[u]).startswith(OVL_SHA[u]) and shab(ovl[u]) == shab(p02[u]) == r86['summary']['units'][u]['source_sha256']
                          and ovl[u] == p02[u] and not os.path.exists('07_kernel/' + REL[u]) and not os.path.exists('07_kernel/v183.34/common/' + REL[u])
                          for u, k in UNITS)
    fp = [open(x).read() for x in FP987]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP_BASE).read() and sha(FP_BASE) == r86['inputs'][FP_BASE]
    S['records_ok'] = (sha(REC981[0]).startswith(REC981[1]) and sha(REC986[0]).startswith(REC986[1])
                       and r86['summary']['forms'] == {'F1': False, 'F4': True} and r86['summary']['global_ok'] is True
                       and r86['summary']['run']['run_ok'] is True and r86['iteration'] == 'p' + PROBE_NN and r86['plan'] == 986 and r86['decision'] == ['D321']
                       and all(r86['summary']['units'][u]['status'] == 'supported' and r86['summary']['units'][u]['supported'] is True
                               and r86['summary']['units'][u]['stderr_empty'] is True for u, k in UNITS))
    prdir = os.path.join('08_build/runs', FBM.rid(PROBE_NN))
    S['probe_object_ok'] = all(sha(os.path.join(prdir, 'out', probe_out(u))).startswith(PROBE_OBJ[u])
                               and sha(os.path.join(prdir, 'out', probe_out(u))) == r86['summary']['units'][u]['object'][1] for u, k in UNITS)
    S['original_ok'] = FBM.original_ok(O)
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'overlay_ok', 'fingerprints_ok', 'records_ok', 'probe_object_ok', 'original_ok'))
    # stage and gates
    m = json.load(open(STAGE + '.manifest.json'))
    b = {e[0]: e for e in json.load(open(STAGE_981 + '.manifest.json'))['files']}
    f = {e[0]: e for e in m['files']}
    S['stage'] = dict(plan=m['plan'], base=m['base'], test_stage=m['test_stage'], files=len(m['files']), replaced=len(m['replaced']), added=len(m['added']),
                      precheck=[x['check'] for x in m['precheck']], precheck_ok=len(m['precheck']) == 12 and all(x['ok'] for x in m['precheck']),
                      differ_from_981=sorted(k for k in f if k in b and f[k][2] != b[k][2]), new_paths=sorted(set(f) - set(b)), gone=sorted(set(b) - set(f)),
                      manifest_sha256=sha(STAGE + '.manifest.json'))
    S['stage_ok'] = (m['plan'] == 987 and m['base'] == C3A.STAGE_809 and m['base_manifest_sha256'] == C3A.STAGE_809_SHA == sha(C3A.STAGE_809 + '.manifest.json')
                     and m['overlays'] == ['07_kernel/v183.34/common', '07_kernel/v183.34/sparc'] and m['test_stage'] == STAGE_981
                     and m['test_stage_manifest_sha256'] == STAGE_981_SHA == sha(STAGE_981 + '.manifest.json')
                     and (len(m['replaced']), len(m['added'])) == (73, 34) and len(m['files']) == 916 and all(m['added'].count(REL[u]) == 1 for u, k in UNITS)
                     and S['stage']['precheck_ok'] and all(f[REL[u]] == [REL[u], OVL[u], sha(OVL[u])] for u, k in UNITS)
                     and S['stage']['differ_from_981'] == [] and S['stage']['new_paths'] == sorted(REL.values())
                     and S['stage']['gone'] == [] and P.walk(STAGE) == {e[0]: e[2] for e in m['files']})
    g = json.load(open(GATES))
    g981 = json.load(open(GATES981))['gates']
    S['gates'] = {k: v['ok'] for k, v in g['gates'].items()}
    S['gates_ok'] = (g['plan'] == 987 and set(g['gates']) == set(g981) | {'sparc981'} and 'sparc981' not in g981 and len(g['gates']) == 79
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
    # the 260 objects and commands 0-517 against m3p981-cc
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
        gt = FBM.gates(ob, syms, un, defined_names, image_names, tg)
        u['gates'] = gt
        places = {kk: int(v, 16) for kk, v in FBM.want_places(un).items()}
        sname = {x['index']: '%s,%s' % (x['segname'], x['sectname']) for x in ob['sections']}
        c = O.mod.compare(O.img, p, places, None, {'__TEXT,__text'})
        u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
        u['placements'] = {kk: (hex(x) if x is not None else None) for kk, x in c['placements'].items()}
        u['functions'] = [dict(names=x['names'], section=x['section'], range=x['object_range'], image_range=x['image_range'], verdict=x['verdict'],
                               bytes=x['byte_differences'], refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified']),
                               data_sections={sname[kk]: v for kk, v in sorted(x['data_sections'].items())}) for x in c['functions']]
        ds = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__DATA', '__data')]
        l1d = (c.get('sections') or {}).get('__DATA,__data')
        u['data'] = FBM.data_check(un, dd[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if len(ds) == 1 else None, ds[0]['relocs'] if len(ds) == 1 else [],
                                   O.img.read(FBM.U[un]['data'], FBM.U[un]['dmax']), l1d)
        dep_ok = S['run_ok'] and chk['status'] and status[k][1] == '0'
        compiled = S['run_ok'] and chk['status'] and status[k + 1][1] == '0' and os.path.isfile(p)
        u.update(FBM.judge(un, S['run_ok'], dep_ok, compiled, gt, u['l1'], u['placements'], u['functions'], S['global_ok'], u['data']['ok'], u['stderr_empty']))
        u['names'] = [nm for nm, a, s_ in FBM.U[un]['funcs']]
        assert u['names'] == NAMES[un]
        u['ok'] = unit_ok(u)
        units[un] = u
    S['units'] = units
    S['units_ok'] = all(units[un]['ok'] for un, k in UNITS)
    before = json.load(open(REC981[0]))['summary']['m4_ledger']
    assert (before['accepted'], before['by_grade']) == LEDGER_BEFORE
    allnames = [nm for un, k in UNITS for nm in units[un]['names']]
    assert len(allnames) == 8 and len(set(allnames)) == 8
    added = collections.OrderedDict((nm, 'OBJECT_MATCH' if S['units_ok'] else 'not accepted') for nm in allnames)
    acc, bg = ledger(LEDGER_BEFORE, allnames, S['units_ok'])
    S['m4_ledger'] = dict(added=added, before_accepted=before['accepted'], before_by_grade=before['by_grade'],
                          note=before['note'] + '; plan 987: fbutil 2, cg14 2, sx 2, s24 2 (OBJECT_MATCH) (D321, D322)',
                          unnamed=[], accepted=acc, by_grade=bg)
    # documents (own row and sentence only)
    prov = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l]
    pr = {u: [r for r in prov if r[0] == OVL[u]] for u, k in UNITS}
    S['provenance_ok'] = all(len(pr[u]) == 1 and len(pr[u][0]) == 7 and pr[u][0][1] == 'authored' and pr[u][0][5].endswith('file SHA-256 ' + sha(OVL[u]))
                             and pr[u][0][6].split('; ') == [REC986[0], REC] for u, k in UNITS)
    md = open('07_kernel/MODIFICATIONS.md', encoding='utf-8').read().split('\n')
    mr = {u: [l for l in md if '`v183.34/sparc/%s`' % REL[u] in l] for u, k in UNITS}
    S['modifications_ok'] = all(len(mr[u]) == 1 and mr[u][0].startswith('| 2026-12-07 | ') and 'plan 987 (D321, D322)' in mr[u][0] for u, k in UNITS)
    S['readme_ok'] = readme_sentence_ok(open(README, encoding='utf-8').read().split('\n'), open(README_BEFORE, encoding='utf-8').read().split('\n'))
    dl = open('02_plan/DECISIONS.md', encoding='utf-8').read().split('\n')
    S['decision_ok'] = (all(sum(1 for l in dl if l.startswith('| %s | 사용자 확정 |' % x)) == 1 for x in ('D321', 'D322'))
                        and any(l.startswith('| D321 | 사용자 확정 |') and '"fb 조각 탐침 (Recommended)"' in l for l in dl)
                        and any(l.startswith('| D322 | 사용자 확정 |') and '"네 진행하세요."' in l for l in dl))
    S['accepted'] = accept(S)
    here = os.path.dirname(os.path.abspath(__file__))
    files = list(OVL.values()) + [FBM.cand(PROBE_NN, u) for u, k in UNITS] + [BASE_CMD[0], STAGE + '.manifest.json', STAGE_981 + '.manifest.json', GATES,
                                                                              GATES981, REC981[0], REC986[0],
                                                                              os.path.join('08_build/runs/tools', FBM.rid(PROBE_NN) + '.cmd'), FP_BASE] + \
        [os.path.join(prdir, 'out', probe_out(u)) for u, k in UNITS] + list(FP987) + \
        [os.path.join('08_build/runs/tools', RUN + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'input.expected'),
         os.path.join(rdir, 'output.manifest'), README_BEFORE]
    files = list(collections.OrderedDict.fromkeys(files))
    json.dump(dict(plan=987, decisions=['D321', 'D322'], run=RUN, stage=STAGE, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={nm: sha(os.path.join(here, nm)) for nm in ('m4_sparc_fbadopt.py', 'stage_sparc.py', 'm4_sparc_fbm.py', 'm4_sparc_sccadopt.py', 'm4_sparc_rsadopt.py',
                                                                    'm4_sparc_scm.py', 'm4_sparc_zaadopt.py', 'm4_sparc_ksadopt.py', 'm4_sparc_c3adopt.py',
                                                                    'm4_sparc_maadopt.py', 'm4_sparc_ckd.py', 'm4_sparc_ckp.py', 'm4_sparc_sccs.py',
                                                                    'm4_sparc_mdc.py', 'm5_sparc_vuadopt.py', 'm5_sparc_vmkern.py', 'm5_sparc_vmunix.py',
                                                                    'm3_sparc_wide.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py',
                                                                    'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); 07 main tree unchanged; the four files are written from the original bytes (D024, '
                          'D237); the four-file division rests on the plan 986 result (F4 matches, the tested one-file form F1 does not) and is not a '
                          'proven original object boundary; the owners of the four commons are not decided; the file, structure, field and variable '
                          'names are provisional; the shared head comment names the whole fragment; the link order is left to the link',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict({k: S[k] for k in ACCEPT_KEYS}, accepted=S['accepted'], cohort=S['cohort'],
                          units={un: dict(cmd_status=u['cmd_status'], status=u['status'], code_equal_probe=u['code_equal_probe'],
                                          file_equal_probe=u['file_equal_probe'], stabs=u['stabs'], logs_equal_probe=u['logs_equal_probe'], l1=u['l1'],
                                          data=u['data'], ok=u['ok']) for un, u in units.items()},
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
