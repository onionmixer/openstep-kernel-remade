#!/usr/bin/env python3
"""m4_sparc_mdadopt.py -- plan 948 (D261, D262): checksum_16 and ufs_machdep in the SPARC kernel compile.  checksum_16 is the same-path SPARC
overlay 07_kernel/v183.34/sparc/src/machdep/i386/checksum_16.c (the m68k 07 file, NeXTMach text); ufs_machdep is the 07 main file
src/machdep/i386/ufs_machdep.c unchanged (stage_sparc.py --plan 948).  Run m3p948-cc recompiles from m3p948-stage the 236 objects of the plan
946 run m3p946-cc (output prefix V946__ -> V948__ only) and then the two units' -M and compile lines (the plan 947 x lines, output renamed only).
The 236 objects must be file-identical to m3p946-cc with equal status and logs (commands 0-469); the two objects must be supported by the plan
947 judgement; ufs_machdep must be file-identical to its plan 947 probe object, checksum_16 may differ from its plan 947 m object only inside the
STABS source path (m68k -> i386, same length).  SPARC only, compile only; earlier tools are used, not changed.
  python3 10_tools/reconstruction/m4_sparc_mdadopt.py cmd | compare RECORD.json
"""
import sys, os, json, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vuadopt as VA
import m5_sparc_vmimpact as VI
import m4_sparc_sccs as SC
import m4_sparc_mdc as MDC
from m5_sparc_vmkern import obj_symbols

RUN, STAGE = 'm3p948-cc', '08_build/runs/tools/m3p948-stage'
PREFIX = 'V948__'
BASE_RUN, BASE_PREFIX = 'm3p946-cc', 'V946__'
BASE_CMD = '08_build/runs/tools/m3p946-cc.cmd'
BASE_N = (470, 236)
UNITS = [('checksum_16', 'S4_005'), ('ufs_machdep', 'S4_006')]
OUTNAME = lambda unit, key: PREFIX + key + '__' + unit + '.o'
STAGE_946 = '08_build/runs/tools/m3p946-stage'
STAGE_946_SHA = '48e79644fa66fb5faba0082b87c21aac896a0306fd3b49186d898f9d7262c197'
STAGE_809 = '08_build/runs/tools/m3p809-stage'
STAGE_809_SHA = '59becee0e91acec5563ca4ddb682f30b220e38db2b52fb3a193c1e906814cdaa'
GATES, GATES946 = '08_build/artifacts/m3p948/gates/gates.json', '08_build/artifacts/m3p946/gates/gates.json'
FP948 = ('08_build/artifacts/m3p948/tools-pre.txt', '08_build/artifacts/m3p948/tools-post.txt')
FP_BASE = '08_build/artifacts/m4p947/tools-post.txt'
REC946 = ('09_validation/reconstruction/m4-sparc-midasm-adopt-20261127.json', '4cd92921')
REC947 = ('09_validation/reconstruction/m4-sparc-mdc-947-20261127.json', '869cc226')
PROBE_OBJ = {'checksum_16': ('08_build/runs/m4p947-sparc/stage/P947m__L2_026__checksum_16.o', '575bc0de'),
             'ufs_machdep': ('08_build/runs/m4p947-sparc/stage/P947x__L2_165__ufs_machdep.o', 'cf4a9e29')}
PROBE_PATH = {'checksum_16': (b'src/src/machdep/m68k/checksum_16.c', b'src/src/machdep/i386/checksum_16.c'), 'ufs_machdep': None}
CKSUM, UFS = 'src/machdep/i386/checksum_16.c', 'src/machdep/i386/ufs_machdep.c'
OVL = '07_kernel/v183.34/sparc/' + CKSUM
OVL_SHA = 'dbc35e13e0242f890742187d645be1cb8f285bb50892f2c48b77a46ac18c4259'
M68K = '07_kernel/src/machdep/m68k/checksum_16.c'
UFS_SHA = 'd0558fcb6cf811cb09180a225bbf599bc0961b3638611e3c70fac7ad39637e1f'
TOOLS_REF = '08_build/runs/m3p832-cc/tools.actual'
REC = '09_validation/reconstruction/m4-sparc-md-adopt-20261127.json'
README = '07_kernel/v183.34/README.md'
README_BEFORE = 'scratch/p948/README.md.before948'
ACCEPT_KEYS = ('global_ok', 'stage_ok', 'gates_ok', 'run_ok', 'cohort_ok', 'units_ok', 'provenance_ok', 'modifications_ok', 'readme_ok', 'decision_ok')
TOK7 = ('sparc/src/machdep/i386/libc/', '`dihelp.c`', '`sparclib.s`', '`sparc/src/machdep/sparc/locore.s`', '`--plan 943`',
        '`sparc/src/machdep/sparc/midasm.s`', '`--plan 946`')


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def shab(b):
    return hashlib.sha256(b).hexdigest()


# ---- pure parts (tested by test_m4_sparc_mdadopt.py) ----
def rename(lines, old, new, n_out, n_exp):
    out, n_o, n_e = VI.rename_cmd(lines, new, old)
    assert (n_o, n_e) == (n_out, n_exp), (n_o, n_e)
    for a, b in zip(lines, out):
        wa, wb = a.split(), b.split()
        assert len(wa) == len(wb) and [i for i, (x, y) in enumerate(zip(wa, wb)) if x != y] == \
            ([wa.index('-o') + 1] if wa[0] == 'RUN' and '-o' in wa else [1] if wa[0] == 'EXPECT' else []), a[:80]
    return out


def adopt_lines(base_text, probe):
    """the m3p948-cc RUN and EXPECT lines: the m3p946-cc lines (V946__ -> V948__) and then, per unit, the plan 947 x -M and compile lines (output
    renamed to V948__S4_00N__<unit>.o) and its EXPECT at the end, after midasm.  probe: {unit: (dep line, compile line, probe output name)}."""
    Ls = base_text.split('\n')
    assert Ls[0].startswith('# ') and sum(1 for l in Ls if l.startswith('#')) == 1 and all(l.startswith(('RUN ', 'EXPECT ', '# ')) or l == '' for l in Ls)
    br, be = [l for l in Ls if l.startswith('RUN ')], [l for l in Ls if l.startswith('EXPECT ')]
    assert (len(br), len(be)) == BASE_N
    assert br[-1].endswith(' -o stage/V946__S4_004__midasm.o') and be[-1] == 'EXPECT V946__S4_004__midasm.o'
    r = rename(br, BASE_PREFIX, PREFIX, sum(1 for l in br if '-o' in l.split()), 0)
    e = rename(be, BASE_PREFIX, PREFIX, 0, len(be))
    for unit, key in UNITS:
        dep, comp, pout = probe[unit]
        assert ' -M src/src/%s' % ('machdep/i386/%s.c' % unit) in dep + ' ' and comp.endswith(' -o stage/' + pout) and pout.startswith('P947x__')
        c = comp[:-len(pout)] + OUTNAME(unit, key)
        assert c.split()[:-1] == comp.split()[:-1] and c.count(OUTNAME(unit, key)) == 1
        r += [dep, c]
        e.append('EXPECT ' + OUTNAME(unit, key))
    assert len(r) == 474 and len(e) == 238 and len(set(e)) == 238
    assert sum(l.count(BASE_PREFIX) for l in r + e) == 0 and sum(l.count('P947') for l in r + e) == 0
    return r, e


def path_only_diff(new, old, old_path, new_path):
    """new and old have the same length and differ only at bytes inside the occurrences of old_path in old, where new holds new_path."""
    if len(new) != len(old) or len(old_path) != len(new_path) or old_path == new_path:
        return False
    sites = []
    k = old.find(old_path)
    while k >= 0:
        sites.append(k)
        k = old.find(old_path, k + 1)
    if not sites or any(new[s:s + len(new_path)] != new_path for s in sites):
        return False
    inside = set(j for s in sites for j in range(s, s + len(old_path)))
    return all(j in inside for j in range(len(old)) if new[j] != old[j])


def accept(S):
    return bool(all(S.get(k) is True for k in ACCEPT_KEYS))


def readme_sentence_ok(lines, before):
    """61 split entries; line 46 = its plan 948 backup line followed by the plan 948 sentence; the other lines unchanged; the seven earlier tokens
    still once; the checksum overlay path and --plan 948 once."""
    if len(lines) != 61 or len(before) != 61 or lines[:45] != before[:45] or lines[46:] != before[46:] or not lines[45].startswith(before[45]):
        return False
    tail = lines[45][len(before[45]):]
    cnt = lambda s: sum(l.count(s) for l in lines)
    return (tail.startswith(' 가운데 구간의 `checksum_16`') and '`--plan 948`' in tail and cnt('`sparc/src/machdep/i386/checksum_16.c`') == 1 and cnt('`--plan 948`') == 1
            and all(cnt(t) == 1 for t in TOK7))


# ---- file parts ----
def probe_lines():
    runs, exps = MDC.commands()
    frozen = open(os.path.join('08_build/runs/tools', MDC.RID + '.cmd')).read().split('\n')
    assert [l for l in frozen if l.startswith('RUN ')] == runs and [l for l in frozen if l.startswith('EXPECT ')] == exps
    idx = {u: j for j, (u, k, f) in enumerate(MDC.UNITS)}
    out = {}
    for unit, key in UNITS:
        j = 2 * idx[unit]                                     # the x variant of the unit
        out[unit] = (runs[2 * j], runs[2 * j + 1], exps[j].split()[1], 2 * j)
    return out


def lines_now():
    pr = probe_lines()
    return adopt_lines(open(BASE_CMD).read(), {u: v[:3] for u, v in pr.items()})


def cmd_cmd():
    runs, exps = lines_now()
    p = os.path.join('08_build/runs/tools', RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 948 (D261, D262): the plan 946 m3p946-cc lines (236 objects; output prefix renamed only) and then the plan 947 x lines of '
                'checksum_16 and ufs_machdep (output renamed only), from m3p948-stage\n')
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def cmd_compare(out):
    import macho_obj
    assert out.endswith('.json') and not os.path.exists(out), out
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    ovl = open(OVL, 'rb').read()
    S['overlay_ok'] = (shab(ovl) == OVL_SHA == sha(M68K) and ovl == open(M68K, 'rb').read() and not os.path.exists('07_kernel/v183.34/common/' + CKSUM)
                       and sha('07_kernel/' + UFS) == UFS_SHA and not os.path.exists('07_kernel/v183.34/sparc/' + UFS) and not os.path.exists('07_kernel/v183.34/common/' + UFS))
    fp = [open(x).read() for x in FP948]
    r947 = json.load(open(REC947[0]))
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP_BASE).read() and sha(FP_BASE) == r947['inputs'][FP_BASE]
    S['records_ok'] = sha(REC946[0]).startswith(REC946[1]) and sha(REC947[0]).startswith(REC947[1]) and \
        sorted(r947['summary']['supported']) == ['m:checksum_16', 'm:ufs_machdep', 'x:ufs_machdep']
    S['probe_objects_ok'] = all(sha(p).startswith(h) for p, h in PROBE_OBJ.values()) and \
        r947['summary']['run']['units']['m:checksum_16']['object'][1] == sha(PROBE_OBJ['checksum_16'][0]) and \
        r947['summary']['run']['units']['x:ufs_machdep']['object'][1] == sha(PROBE_OBJ['ufs_machdep'][0])
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'overlay_ok', 'fingerprints_ok', 'records_ok', 'probe_objects_ok'))
    # stage and gates
    m = json.load(open(STAGE + '.manifest.json'))
    b = {e[0]: e for e in json.load(open(STAGE_946 + '.manifest.json'))['files']}
    f = {e[0]: e for e in m['files']}
    S['stage'] = dict(plan=m['plan'], base=m['base'], test_stage=m['test_stage'], files=len(m['files']), replaced=len(m['replaced']), added=len(m['added']),
                      precheck=[x['check'] for x in m['precheck']], precheck_ok=len(m['precheck']) == 4 and all(x['ok'] for x in m['precheck']),
                      differ_from_946=sorted(k for k in f if k in b and f[k][2] != b[k][2]), new_paths=sorted(set(f) - set(b)), gone=sorted(set(b) - set(f)),
                      manifest_sha256=sha(STAGE + '.manifest.json'))
    S['stage_ok'] = (m['plan'] == 948 and m['base'] == STAGE_809 and m['base_manifest_sha256'] == STAGE_809_SHA == sha(STAGE_809 + '.manifest.json')
                     and m['overlays'] == ['07_kernel/v183.34/common', '07_kernel/v183.34/sparc'] and m['test_stage'] == STAGE_946
                     and m['test_stage_manifest_sha256'] == STAGE_946_SHA == sha(STAGE_946 + '.manifest.json')
                     and (len(m['replaced']), len(m['added'])) == (68, 13) and m['replaced'].count(CKSUM) == 1 and S['stage']['precheck_ok']
                     and f[CKSUM] == [CKSUM, OVL, OVL_SHA] and f[UFS] == [UFS, '07_kernel/' + UFS, UFS_SHA]
                     and S['stage']['differ_from_946'] == [CKSUM] and S['stage']['new_paths'] == [] and S['stage']['gone'] == []
                     and P.walk(STAGE) == {e[0]: e[2] for e in m['files']})
    g = json.load(open(GATES))
    g946 = json.load(open(GATES946))['gates']
    S['gates'] = {k: v['ok'] for k, v in g['gates'].items()}
    S['gates_ok'] = (g['plan'] == 948 and set(g['gates']) == set(g946) | {'sparc946'} and 'sparc946' not in g946 and all(v['ok'] for v in g['gates'].values()))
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
    # the 236 objects and commands 0-469 against m3p946-cc
    bdir = os.path.join('08_build/runs', BASE_RUN)
    bnames = [l.split()[1] for l in open(BASE_CMD).read().split('\n') if l.startswith('EXPECT ')]
    keys = [n[len(PREFIX):] for n in names[:-2]]
    S['cohort_keys_ok'] = keys == [n[len(BASE_PREFIX):] for n in bnames] and len(keys) == 236 and names[-2:] == [OUTNAME(u, k) for u, k in UNITS]
    rows = [dict(key=k, base_equal=sha(os.path.join(rdir, 'out', PREFIX + k)) == sha(os.path.join(bdir, 'out', bn))) for k, bn in zip(keys, bnames)]
    bst = [l.split() for l in open(os.path.join(bdir, 'out', '_log', 'status')).read().splitlines()]
    n = BASE_N[0]
    S['cohort'] = dict(objects=len(rows), file_identical=sum(r['base_equal'] for r in rows), not_identical=sorted(r['key'] for r in rows if not r['base_equal']),
                       logs_differ=[k for k in range(n) if VA.log(os.path.join(bdir, 'out', '_log'), k) != VA.log(logd, k)],
                       shared_status_equal=len(bst) == n and status[:n] == bst)
    S['cohort_ok'] = (S['cohort_keys_ok'] and S['run_ok'] and S['cohort']['objects'] == 236 and not S['cohort']['not_identical']
                      and not S['cohort']['logs_differ'] and S['cohort']['shared_status_equal'])
    # the two units
    pr = probe_lines()
    prs, pexs = MDC.commands()
    prdir, ppub, pbase, pstatus, pchk, plogs, pfailed = MDC.run_info(prs, pexs)
    orig_names = {y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT'}
    funcs_of = {u: f for u, k, f in MDC.UNITS}
    UU = collections.OrderedDict()
    for j, (unit, key) in enumerate(UNITS):
        u = collections.OrderedDict(index=[n + 2 * j, n + 2 * j + 1])
        p = os.path.join(rdir, 'out', OUTNAME(unit, key))
        d = open(p, 'rb').read()
        u['object'] = [p, shab(d)]
        pi = pr[unit][3]
        u['probe_run_ok'] = all(pchk.values()) and not ppub
        pl = os.path.join(pbase, '_log')
        dep = VA.log(logd, n + 2 * j)[1]
        u['dep_names_source'] = dep.startswith(('%s.o: src/src/machdep/i386/%s.c ' % (unit, unit)).encode())
        u['dep_out_equal_probe'] = dep == VA.log(pl, pi)[1]                     # expected for ufs_machdep (same text); checksum_16's probe x was the x86 text
        u['stderr_empty'] = VA.log(logd, n + 2 * j)[0] == b'' and VA.log(logd, n + 2 * j + 1)[0] == b''
        u['cmd_status'] = [status[n + 2 * j][1], status[n + 2 * j + 1][1]] if chk['status'] else None
        pd = open(PROBE_OBJ[unit][0], 'rb').read()
        if PROBE_PATH[unit] is None:
            u['probe_relation'] = 'file-identical' if d == pd else 'differs'
            u['probe_ok'] = d == pd and VA.log(logd, n + 2 * j + 1) == VA.log(pl, pi + 1)
        else:
            u['probe_relation'] = 'path-only' if MDC_path(d, pd, unit) else 'differs'
            u['probe_ok'] = u['probe_relation'] == 'path-only'
        ob = macho_obj.parse(d)
        syms = obj_symbols(ob)
        funcs = funcs_of[unit]
        g = MDC.gates(ob, syms, funcs, orig_names)
        u['gates'] = g
        pin = {'__TEXT,__text': funcs[0][1]}
        c = O.mod.compare(O.img, p, dict(pin), None, set(pin))
        u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
        u['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
        u['functions'] = [dict(names=x['names'], section=x['section'], range=x['object_range'], image_range=x['image_range'], verdict=x['verdict'],
                               bytes=x['byte_differences'], refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified'])) for x in c['functions']]
        u.update(MDC.judge(S['run_ok'] and u['cmd_status'] == ['0', '0'], True, True, g, u['l1'], u['placements'], u['functions'], funcs, S['global_ok']))
        u['ok'] = (u['supported'] is True and u['probe_ok'] and u['probe_run_ok'] and u['dep_names_source'] and u['stderr_empty']
                   and (u['dep_out_equal_probe'] if PROBE_PATH[unit] is None else True))
        UU[unit] = u
    S['units'] = UU
    S['units_ok'] = all(u['ok'] for u in UU.values())
    before = json.load(open(REC946[0]))['summary']['m4_ledger']
    added = [nm for u, k in UNITS for nm, a, s in funcs_of[u]]
    S['m4_ledger'] = dict(added=collections.OrderedDict((nm, 'OBJECT_MATCH' if S['units_ok'] else 'not accepted') for nm in added), before_accepted=before['accepted'],
                          note='plan 935: libc 6; plan 939: the 64-bit helpers 14; plan 941: the front-range tail 30 (one object, D253); '
                               'plan 943: the kernel front 32 (one object, D256); plan 946: the middle-range assembly block 224 (one object, D259); '
                               'plan 948: checksum_16 1 and ufs_machdep 2 (NeXTMach text, D261, D262)')
    S['m4_ledger']['accepted'] = (before['accepted'] + len(added)) if S['units_ok'] else None
    # documents
    prov = [l for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l]
    pr_rows = [l for l in prov if l.split('\t')[0] == OVL]
    S['provenance_ok'] = (len(pr_rows) == 1 and len(pr_rows[0].split('\t')) == 7 and pr_rows[0].split('\t')[1] == 'nextmach'
                          and pr_rows[0].split('\t')[5].endswith('file SHA-256 ' + OVL_SHA) and REC in pr_rows[0].split('\t')[6]
                          and not any(l.split('\t')[0] == '07_kernel/v183.34/sparc/' + UFS for l in prov))
    md = open('07_kernel/MODIFICATIONS.md', encoding='utf-8').read().split('\n')
    mr = [l for l in md if '`v183.34/sparc/%s`' % CKSUM in l]
    S['modifications_ok'] = len(mr) == 1 and mr[0].startswith('| 2026-11-27 | ') and 'plan 948 (D261, D262)' in mr[0]
    S['readme_ok'] = readme_sentence_ok(open(README, encoding='utf-8').read().split('\n'), open(README_BEFORE, encoding='utf-8').read().split('\n'))
    dl = open('02_plan/DECISIONS.md', encoding='utf-8').read().split('\n')
    S['decision_ok'] = all(sum(1 for l in dl if l.startswith('| %s | 사용자 확정 |' % x)) == 1 for x in ('D261', 'D262')) and \
        any(l.startswith('| D261 | 사용자 확정 |') and '"둘을 받아들임 (Recommended)"' in l for l in dl) and \
        any(l.startswith('| D262 | 사용자 확정 |') and '"(나) 탐침 자리 그대로 (Recommended)"' in l for l in dl)
    S['accepted'] = accept(S)
    here = os.path.dirname(os.path.abspath(__file__))
    files = [OVL, M68K, '07_kernel/' + UFS, BASE_CMD, STAGE + '.manifest.json', STAGE_946 + '.manifest.json', GATES, GATES946, REC946[0], REC947[0]] + \
        [p for p, h in PROBE_OBJ.values()] + [os.path.join('08_build/runs/tools', MDC.RID + '.cmd'), FP_BASE] + list(FP948) + \
        [os.path.join('08_build/runs/tools', RUN + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'input.expected'), os.path.join(rdir, 'output.manifest'), README_BEFORE]
    files = list(collections.OrderedDict.fromkeys(files))
    json.dump(dict(plan=948, decisions=['D261', 'D262'], run=RUN, stage=STAGE, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={nm: sha(os.path.join(here, nm)) for nm in ('m4_sparc_mdadopt.py', 'stage_sparc.py', 'm4_sparc_mdc.py', 'm4_sparc_sccs.py', 'm5_sparc_vuadopt.py',
                                                                    'm5_sparc_vmimpact.py', 'm5_sparc_vmkern.py', 'm5_sparc_vmunix.py', 'm3_sparc_wide.py',
                                                                    'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); 07 main tree unchanged; checksum_16 is the m68k NeXTMach text in a same-path SPARC '
                          'overlay of the x86 file, ufs_machdep the 07 main file; the unit boundaries are the plan 944 M2 key rows, not proven original '
                          'objects; the link order is left to the link',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict({k: S[k] for k in ACCEPT_KEYS}, accepted=S['accepted'], cohort=S['cohort'],
                          units={u: dict(status=v['status'], probe_relation=v['probe_relation'], ok=v['ok'], cmd_status=v['cmd_status']) for u, v in UU.items()},
                          m4_accepted=S['m4_ledger']['accepted']), indent=1, ensure_ascii=False))


def MDC_path(new, old, unit):
    a, b = PROBE_PATH[unit]
    return path_only_diff(new, old, a, b)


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
