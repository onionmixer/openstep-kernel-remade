#!/usr/bin/env python3
"""m4_sparc_md4adopt.py -- plan 950 (D263, D264): four same-path SPARC overlays 07_kernel/v183.34/sparc/src/machdep/i386/{kern_machdep,vm_machdep,
mem,cons}.c (the plan 949 candidates; stage_sparc.py --plan 950).  Run m3p950-cc recompiles from m3p950-stage the 238 objects of the plan 948
run m3p948-cc (output prefix V948__ -> V950__ only) and then the four units' -M and compile lines (the plan 949 p08 lines, output renamed only).
The 238 objects must be file-identical to m3p948-cc with equal status and logs (commands 0-473); each new object must be file-identical to its
plan 949 p08 probe object with equal logs and be supported by the plan 949 judgement (mem with its __data pinned).  SPARC only, compile only;
earlier tools are used, not changed.
  python3 10_tools/reconstruction/m4_sparc_md4adopt.py cmd | compare RECORD.json
"""
import sys, os, json, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vuadopt as VA
import m5_sparc_vmimpact as VI
import m4_sparc_sccs as SC
import m4_sparc_mdb as MDB
from m5_sparc_vmkern import obj_symbols

RUN, STAGE = 'm3p950-cc', '08_build/runs/tools/m3p950-stage'
PREFIX = 'V950__'
BASE_RUN, BASE_PREFIX = 'm3p948-cc', 'V948__'
BASE_CMD = '08_build/runs/tools/m3p948-cc.cmd'
BASE_N = (474, 238)
UNITS = [('kern_machdep', 'S4_007'), ('vm_machdep', 'S4_008'), ('mem', 'S4_009'), ('cons', 'S4_010')]
OUTNAME = lambda unit, key: PREFIX + key + '__' + unit + '.o'
STAGE_948 = '08_build/runs/tools/m3p948-stage'
STAGE_948_SHA = 'b1bd5e6b77dc9c0847e77319e55e424a70c16f7264cee088c903a031eb559abf'
STAGE_809 = '08_build/runs/tools/m3p809-stage'
STAGE_809_SHA = '59becee0e91acec5563ca4ddb682f30b220e38db2b52fb3a193c1e906814cdaa'
GATES, GATES948 = '08_build/artifacts/m3p950/gates/gates.json', '08_build/artifacts/m3p948/gates/gates.json'
FP950 = ('08_build/artifacts/m3p950/tools-pre.txt', '08_build/artifacts/m3p950/tools-post.txt')
FP_BASE = '08_build/artifacts/m4p949/p08-tools-post.txt'
REC948 = ('09_validation/reconstruction/m4-sparc-md-adopt-20261127.json', '14a3654649b9576ad65f28c85a2d844c6fd26277aa0fa7f2c1c83eb4d6e62c5c')
REC949 = ('09_validation/reconstruction/m4-sparc-mdb-949-20261127.json', '6f5b9292c681c6782c93d762b7e748a045f1973e95d48bfa57fffa03599bab2c')
PROBE_NN = '08'
CAND_SHA = {'kern_machdep': '4a78481b65a9ece28b43e1e69d8b7862cb8f925f0e46cff66376c90c0c0558ed',
            'vm_machdep': '79f9e53eafe81d81117ad2dabbf673d5eedc12db79d0337fcd5af4267ca70fc2',
            'mem': '0ca4ed61c275edf5629d9540268ca57be611277afbd8d85c595271464fbc452f',
            'cons': '040a57cb98e2c2e37311603e9c1072a0a900277d2d66e77bab7c485ce18c62ca'}
PROBE_OBJ_SHA = {'kern_machdep': '96c2f1cc02015dcae7e5ab85eff7d52e3f4564d21a6b18276a4912408f297ee9',
                 'vm_machdep': '92c60f5f34a098316404307d242d3794f346c819b77a2be4dd4007ce04672ed8',
                 'mem': '0ca42a3629dcaa42a9852d58cbc4e21ae3315cdf2d0a9adda59a17b00dbae3ba',
                 'cons': 'a2102b9d1a7d82be10f755059e7f6883b050d15f7b18a4611c4fac25a10fe1b1'}
REL = lambda unit: 'src/machdep/i386/%s.c' % unit
OVL = lambda unit: '07_kernel/v183.34/sparc/' + REL(unit)
CAND = lambda unit: 'scratch/p949/iter/p08/%s.c' % unit
TOOLS_REF = '08_build/runs/m3p832-cc/tools.actual'
REC = '09_validation/reconstruction/m4-sparc-md4-adopt-20261127.json'
README = '07_kernel/v183.34/README.md'
README_BEFORE = 'scratch/p950/README.md.before950'
ACCEPT_KEYS = ('global_ok', 'stage_ok', 'gates_ok', 'run_ok', 'cohort_ok', 'units_ok', 'provenance_ok', 'modifications_ok', 'readme_ok', 'decision_ok')
TOK9 = ('sparc/src/machdep/i386/libc/', '`dihelp.c`', '`sparclib.s`', '`sparc/src/machdep/sparc/locore.s`', '`--plan 943`',
        '`sparc/src/machdep/sparc/midasm.s`', '`--plan 946`', '`sparc/src/machdep/i386/checksum_16.c`', '`--plan 948`')


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def shab(b):
    return hashlib.sha256(b).hexdigest()


# ---- pure parts (tested by test_m4_sparc_md4adopt.py) ----
def rename(lines, old, new, n_out, n_exp):
    out, n_o, n_e = VI.rename_cmd(lines, new, old)
    assert (n_o, n_e) == (n_out, n_exp), (n_o, n_e)
    for a, b in zip(lines, out):
        wa, wb = a.split(), b.split()
        assert len(wa) == len(wb) and [i for i, (x, y) in enumerate(zip(wa, wb)) if x != y] == \
            ([wa.index('-o') + 1] if wa[0] == 'RUN' and '-o' in wa else [1] if wa[0] == 'EXPECT' else []), a[:80]
    return out



def adopt_lines(base_text, probe):
    """the m3p950-cc RUN and EXPECT lines: the m3p948-cc lines (V948__ -> V950__) and then, per unit, the plan 949 p08 -M and compile lines (output
    renamed to V950__S4_0NN__<unit>.o) and its EXPECT at the end, after ufs_machdep.  probe: {unit: (dep line, compile line, probe output name)}."""
    Ls = base_text.split('\n')
    assert Ls[0].startswith('# ') and sum(1 for l in Ls if l.startswith('#')) == 1 and all(l.startswith(('RUN ', 'EXPECT ', '# ')) or l == '' for l in Ls)
    br, be = [l for l in Ls if l.startswith('RUN ')], [l for l in Ls if l.startswith('EXPECT ')]
    assert (len(br), len(be)) == BASE_N
    assert br[-1].endswith(' -o stage/V948__S4_006__ufs_machdep.o') and be[-1] == 'EXPECT V948__S4_006__ufs_machdep.o'
    r = rename(br, BASE_PREFIX, PREFIX, sum(1 for l in br if '-o' in l.split()), 0)
    e = rename(be, BASE_PREFIX, PREFIX, 0, len(be))
    for unit, key in UNITS:
        dep, comp, pout = probe[unit]
        assert dep.endswith(' -M src/' + REL(unit)) and comp.endswith(' -o stage/' + pout) and pout.startswith('P949p08__') and (' -c src/%s ' % REL(unit)) in comp
        c = comp[:-len(pout)] + OUTNAME(unit, key)
        assert c.split()[:-1] == comp.split()[:-1] and c.count(OUTNAME(unit, key)) == 1
        r += [dep, c]
        e.append('EXPECT ' + OUTNAME(unit, key))
    assert len(r) == 482 and len(e) == 242 and len(set(e)) == 242
    assert sum(l.count(BASE_PREFIX) for l in r + e) == 0 and sum(l.count('P949') for l in r + e) == 0
    return r, e


def accept(S):
    return bool(all(S.get(k) is True for k in ACCEPT_KEYS))


def readme_sentence_ok(lines, before):
    """61 split entries; line 46 = its plan 950 backup line followed by the plan 950 sentence; the other lines unchanged; the nine earlier tokens
    still once; the four overlay paths and --plan 950 once."""
    if len(lines) != 61 or len(before) != 61 or lines[:45] != before[:45] or lines[46:] != before[46:] or not lines[45].startswith(before[45]):
        return False
    tail = lines[45][len(before[45]):]
    cnt = lambda s: sum(l.count(s) for l in lines)
    return (tail.startswith(' 같은 가운데 구간의 `kern_machdep`') and '`--plan 950`' in tail and cnt('`--plan 950`') == 1
            and all(cnt('`sparc/%s`' % REL(u)) == 1 for u, k in UNITS) and all(cnt(t) == 1 for t in TOK9))


# ---- file parts ----
def probe_lines():
    runs, exps = MDB.commands(PROBE_NN)
    frozen = open(os.path.join('08_build/runs/tools', MDB.rid(PROBE_NN) + '.cmd')).read().split('\n')
    assert [l for l in frozen if l.startswith('RUN ')] == runs and [l for l in frozen if l.startswith('EXPECT ')] == exps
    idx = {u: j for j, (u, k, f) in enumerate(MDB.UNITS)}
    return {unit: (runs[2 * idx[unit]], runs[2 * idx[unit] + 1], exps[idx[unit]].split()[1], 2 * idx[unit]) for unit, key in UNITS}


def lines_now():
    pr = probe_lines()
    return adopt_lines(open(BASE_CMD).read(), {u: v[:3] for u, v in pr.items()})


def cmd_cmd():
    runs, exps = lines_now()
    p = os.path.join('08_build/runs/tools', RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 950 (D263, D264): the plan 948 m3p948-cc lines (238 objects; output prefix renamed only) and then the plan 949 p08 lines of '
                'kern_machdep, vm_machdep, mem and cons (output renamed only), from m3p950-stage\n')
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def cmd_compare(out):
    import macho_obj
    assert out.endswith('.json') and not os.path.exists(out), out
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    S['overlay_ok'] = all(sha(OVL(u)) == CAND_SHA[u] == sha(CAND(u)) and open(OVL(u), 'rb').read() == open(os.path.join(MDB.stage(PROBE_NN), REL(u)), 'rb').read()
                          and not os.path.exists('07_kernel/v183.34/common/' + REL(u)) for u, k in UNITS)
    fp = [open(x).read() for x in FP950]
    r949 = json.load(open(REC949[0]))
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP_BASE).read() and sha(FP_BASE) == r949['inputs'][FP_BASE]
    S['records_ok'] = sha(REC948[0]) == REC948[1] and sha(REC949[0]) == REC949[1] and sorted(r949['summary']['supported']) == ['cons', 'kern_machdep', 'mem', 'vm_machdep']
    pr = probe_lines()
    S['probe_objects_ok'] = all(sha(os.path.join('08_build/runs', MDB.rid(PROBE_NN), 'out', pr[u][2])) == PROBE_OBJ_SHA[u]
                                and r949['summary']['p' + PROBE_NN]['units'][u]['object'][1] == PROBE_OBJ_SHA[u] for u, k in UNITS)
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'overlay_ok', 'fingerprints_ok', 'records_ok', 'probe_objects_ok'))
    # stage and gates
    m = json.load(open(STAGE + '.manifest.json'))
    b = {e[0]: e for e in json.load(open(STAGE_948 + '.manifest.json'))['files']}
    f = {e[0]: e for e in m['files']}
    want_diff = sorted(REL(u) for u, k in UNITS)
    S['stage'] = dict(plan=m['plan'], base=m['base'], test_stage=m['test_stage'], files=len(m['files']), replaced=len(m['replaced']), added=len(m['added']),
                      precheck=[x['check'] for x in m['precheck']], precheck_ok=len(m['precheck']) == 8 and all(x['ok'] for x in m['precheck']),
                      differ_from_948=sorted(k for k in f if k in b and f[k][2] != b[k][2]), new_paths=sorted(set(f) - set(b)), gone=sorted(set(b) - set(f)),
                      manifest_sha256=sha(STAGE + '.manifest.json'))
    S['stage_ok'] = (m['plan'] == 950 and m['base'] == STAGE_809 and m['base_manifest_sha256'] == STAGE_809_SHA == sha(STAGE_809 + '.manifest.json')
                     and m['overlays'] == ['07_kernel/v183.34/common', '07_kernel/v183.34/sparc'] and m['test_stage'] == STAGE_948
                     and m['test_stage_manifest_sha256'] == STAGE_948_SHA == sha(STAGE_948 + '.manifest.json')
                     and (len(m['replaced']), len(m['added'])) == (72, 13) and all(m['replaced'].count(x) == 1 for x in want_diff) and S['stage']['precheck_ok']
                     and all(f[REL(u)] == [REL(u), OVL(u), CAND_SHA[u]] for u, k in UNITS)
                     and S['stage']['differ_from_948'] == want_diff and S['stage']['new_paths'] == [] and S['stage']['gone'] == []
                     and P.walk(STAGE) == {e[0]: e[2] for e in m['files']})
    g = json.load(open(GATES))
    g948 = json.load(open(GATES948))['gates']
    S['gates'] = {k: v['ok'] for k, v in g['gates'].items()}
    S['gates_ok'] = (g['plan'] == 950 and set(g['gates']) == set(g948) | {'sparc948'} and 'sparc948' not in g948 and all(v['ok'] for v in g['gates'].values()))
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
    chk['status'] = VA.status_ok(status, len(runs)) and all(x[1] == '0' for x in status)
    names = [e.split()[1] for e in exps]
    chk['output_manifest'] = pub and VA.output_manifest_ok(rdir, names)
    S['run_checks'] = chk
    S['run_ok'] = all(chk.values())
    # the 238 objects and commands 0-473 against m3p948-cc
    bdir = os.path.join('08_build/runs', BASE_RUN)
    bnames = [l.split()[1] for l in open(BASE_CMD).read().split('\n') if l.startswith('EXPECT ')]
    keys = [n[len(PREFIX):] for n in names[:-4]]
    S['cohort_keys_ok'] = keys == [n[len(BASE_PREFIX):] for n in bnames] and len(keys) == 238 and names[-4:] == [OUTNAME(u, k) for u, k in UNITS]
    rows = [dict(key=k, base_equal=sha(os.path.join(rdir, 'out', PREFIX + k)) == sha(os.path.join(bdir, 'out', bn))) for k, bn in zip(keys, bnames)]
    bst = [l.split() for l in open(os.path.join(bdir, 'out', '_log', 'status')).read().splitlines()]
    n = BASE_N[0]
    S['cohort'] = dict(objects=len(rows), file_identical=sum(r['base_equal'] for r in rows), not_identical=sorted(r['key'] for r in rows if not r['base_equal']),
                       logs_differ=[k for k in range(n) if VA.log(os.path.join(bdir, 'out', '_log'), k) != VA.log(logd, k)],
                       shared_status_equal=len(bst) == n and status[:n] == bst)
    S['cohort_ok'] = (S['cohort_keys_ok'] and S['run_ok'] and S['cohort']['objects'] == 238 and not S['cohort']['not_identical']
                      and not S['cohort']['logs_differ'] and S['cohort']['shared_status_equal'])
    # the four units
    prs, pexs = MDB.commands(PROBE_NN)
    prdir, ppub, pbase, pstatus, pchk, plogs, pfailed = MDB.run_info(PROBE_NN, prs, pexs)
    pl = os.path.join(pbase, '_log')
    orig_names = {y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT'}
    funcs_of = {u: f for u, k, f in MDB.UNITS}
    UU = collections.OrderedDict()
    for j, (unit, key) in enumerate(UNITS):
        u = collections.OrderedDict(index=[n + 2 * j, n + 2 * j + 1])
        p = os.path.join(rdir, 'out', OUTNAME(unit, key))
        d = open(p, 'rb').read()
        u['object'] = [p, shab(d)]
        pi = pr[unit][3]
        u['probe_run_ok'] = all(pchk.values()) and ppub
        u['probe_file_equal'] = shab(d) == PROBE_OBJ_SHA[unit]
        u['logs_equal_probe'] = VA.log(logd, n + 2 * j) == VA.log(pl, pi) and VA.log(logd, n + 2 * j + 1) == VA.log(pl, pi + 1)
        u['stderr_empty'] = VA.log(logd, n + 2 * j)[0] == b'' and VA.log(logd, n + 2 * j + 1)[0] == b''
        u['cmd_status'] = [status[n + 2 * j][1], status[n + 2 * j + 1][1]] if chk['status'] else None
        ob = macho_obj.parse(d)
        syms = obj_symbols(ob)
        funcs = funcs_of[unit]
        data = MDB.DATA.get(unit)
        g = MDB.gates(ob, syms, funcs, data, MDB.LOCAL.get(unit), orig_names)
        u['gates'] = g
        pin = {'__TEXT,__text': funcs[0][1]}
        if data:
            pin['__DATA,__data'] = data[0]
        c = O.mod.compare(O.img, p, dict(pin), None, {'__TEXT,__text'})
        u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
        u['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
        u['functions'] = [dict(names=x['names'], section=x['section'], range=x['object_range'], image_range=x['image_range'], verdict=x['verdict'],
                               bytes=x['byte_differences'], refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified'])) for x in c['functions']]
        u.update(MDB.judge(S['run_ok'] and u['cmd_status'] == ['0', '0'], True, True, g, u['l1'], u['placements'], u['functions'], funcs, data, S['global_ok']))
        u['ok'] = u['supported'] is True and u['probe_file_equal'] and u['logs_equal_probe'] and u['probe_run_ok'] and u['stderr_empty']
        UU[unit] = u
    S['units'] = UU
    S['units_ok'] = all(u['ok'] for u in UU.values())
    before = json.load(open(REC948[0]))['summary']['m4_ledger']
    added = [nm for u, k in UNITS for nm, a, s in funcs_of[u]]
    S['m4_ledger'] = dict(added=collections.OrderedDict((nm, 'OBJECT_MATCH' if S['units_ok'] else 'not accepted') for nm in added), before_accepted=before['accepted'],
                          note='plan 935: libc 6; plan 939: the 64-bit helpers 14; plan 941: the front-range tail 30 (one object, D253); '
                               'plan 943: the kernel front 32 (one object, D256); plan 946: the middle-range assembly block 224 (one object, D259); '
                               'plan 948: checksum_16 1 and ufs_machdep 2 (D261, D262); plan 950: kern_machdep 2, vm_machdep 1, mem 3, cons 7 (D263, D264)')
    S['m4_ledger']['accepted'] = (before['accepted'] + len(added)) if S['units_ok'] else None
    # documents
    prov = [l for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l]
    pr_rows = {u: [l for l in prov if l.split('\t')[0] == OVL(u)] for u, k in UNITS}
    kinds = {'kern_machdep': 'authored', 'vm_machdep': 'authored', 'mem': 'authored', 'cons': 'nextmach+darwin01'}
    S['provenance_ok'] = all(len(r) == 1 and len(r[0].split('\t')) == 7 and r[0].split('\t')[1] == kinds[u] and r[0].split('\t')[5].endswith('file SHA-256 ' + CAND_SHA[u])
                             and REC in r[0].split('\t')[6] for u, r in pr_rows.items())
    md = open('07_kernel/MODIFICATIONS.md', encoding='utf-8').read().split('\n')
    S['modifications_ok'] = all(len([l for l in md if '`v183.34/sparc/%s`' % REL(u) in l]) == 1 and
                                [l for l in md if '`v183.34/sparc/%s`' % REL(u) in l][0].startswith('| 2026-11-27 | ') and
                                'plan 950 (D263, D264)' in [l for l in md if '`v183.34/sparc/%s`' % REL(u) in l][0] for u, k in UNITS)
    S['readme_ok'] = readme_sentence_ok(open(README, encoding='utf-8').read().split('\n'), open(README_BEFORE, encoding='utf-8').read().split('\n'))
    dl = open('02_plan/DECISIONS.md', encoding='utf-8').read().split('\n')
    S['decision_ok'] = all(sum(1 for l in dl if l.startswith('| %s | 사용자 확정 |' % x)) == 1 for x in ('D263', 'D264')) and \
        any(l.startswith('| D264 | 사용자 확정 |') and '"넷을 받아들임 (Recommended)"' in l for l in dl)
    S['accepted'] = accept(S)
    here = os.path.dirname(os.path.abspath(__file__))
    files = [OVL(u) for u, k in UNITS] + [CAND(u) for u, k in UNITS] + [BASE_CMD, STAGE + '.manifest.json', STAGE_948 + '.manifest.json', GATES, GATES948, REC948[0], REC949[0]] + \
        [os.path.join('08_build/runs', MDB.rid(PROBE_NN), 'out', pr[u][2]) for u, k in UNITS] + [os.path.join('08_build/runs/tools', MDB.rid(PROBE_NN) + '.cmd'), FP_BASE] + list(FP950) + \
        [os.path.join('08_build/runs/tools', RUN + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'input.expected'), os.path.join(rdir, 'output.manifest'), README_BEFORE]
    files = list(collections.OrderedDict.fromkeys(files))
    json.dump(dict(plan=950, decisions=['D263', 'D264'], run=RUN, stage=STAGE, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={nm: sha(os.path.join(here, nm)) for nm in ('m4_sparc_md4adopt.py', 'stage_sparc.py', 'm4_sparc_mdb.py', 'm4_sparc_mdc.py', 'm4_sparc_sccs.py',
                                                                    'm5_sparc_vuadopt.py', 'm5_sparc_vmimpact.py', 'm5_sparc_vmkern.py', 'm5_sparc_vmunix.py', 'm3_sparc_wide.py',
                                                                    'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); 07 main tree unchanged; four same-path SPARC overlays of x86 07 files (two written '
                          'from the original bytes, two adjusted 07 texts); the unit boundaries are the plan 944 M2 key rows; the link order is left to the link',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict({k: S[k] for k in ACCEPT_KEYS}, accepted=S['accepted'], cohort=S['cohort'],
                          units={u: dict(status=v['status'], ok=v['ok'], probe_file_equal=v['probe_file_equal'], cmd_status=v['cmd_status']) for u, v in UU.items()},
                          m4_accepted=S['m4_ledger']['accepted']), indent=1, ensure_ascii=False))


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
