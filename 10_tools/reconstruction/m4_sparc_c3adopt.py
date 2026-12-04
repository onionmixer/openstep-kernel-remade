#!/usr/bin/env python3
"""m4_sparc_c3adopt.py -- plan 961 (D274, D275): the two new SPARC overlay assembly files 07_kernel/v183.34/sparc/src/bsd/dev/sparc/EventShmemLock.s
and .../src/machdep/sparc/zsasm.s (the plan 960 p01 texts; stage_sparc.py --plan 961).  Run m3p961-cc recompiles from m3p961-stage the 248 objects
of the plan 959 run m3p959-cc (output prefix V959__ -> V961__ only) and then the four plan 960 p01 lines (both -M lines unchanged: their sources
already are the adoption paths; each compile line differs only in its output, P960p01__<unit>.o -> V961__S4_017__EventShmemLock.o /
V961__S4_018__zsasm.o).  The 248 objects must be file-identical to m3p959-cc with equal status and logs (commands 0-493); each new object must be
file-identical to its plan 960 probe object (no debug entries), have the probe's logs byte for byte with empty stderr, and be supported by the
plan 960 judgement (gates with the generator's undefined names and relocation sites; l1 OBJECT_MATCH, every function MATCH).
SPARC only, compile only; earlier tools are used, not changed.
  python3 10_tools/reconstruction/m4_sparc_c3adopt.py cmd | compare RECORD.json
"""
import sys, os, json, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vuadopt as VA
import m4_sparc_sccs as SC
import m4_sparc_maadopt as MAA
import m4_sparc_usadopt as USA
import m4_sparc_c3 as C3
from m5_sparc_vmkern import obj_symbols

RUN, STAGE = 'm3p961-cc', '08_build/runs/tools/m3p961-stage'
PREFIX = 'V961__'
BASE_RUN, BASE_PREFIX = 'm3p959-cc', 'V959__'
BASE_CMD = ('08_build/runs/tools/m3p959-cc.cmd', '03d3a937f6e29c45df42291cdf7d7da2ba7f061710a193900b55c5fac1a2cb28')
BASE_N = (494, 248)
BASE_LAST = 'V959__S4_016__unix_startup.o'
UNITS = [('EventShmemLock', 'S4_017'), ('zsasm', 'S4_018')]
OUTNAME = {u: PREFIX + k + '__' + u + '.o' for u, k in UNITS}
CU = {u['unit']: u for u in C3.UNITS}
REL = {u: CU[u]['rel'] for u, k in UNITS}
OVL = {u: '07_kernel/v183.34/sparc/' + REL[u] for u, k in UNITS}
OVL_SHA = {'EventShmemLock': '122bf0d9', 'zsasm': 'bcbb0a18'}
PROBE_NN = '01'
PROBE_OBJ = {'EventShmemLock': 'fc7e3d7917a5e369cc333f05c8e6d53d39652daa0dbea37c0614ed566eb0705f',
             'zsasm': '698e5d3ad8966e267cd30f2ae14946d6f87eedd8fdf7715ce201231ecd542546'}
STAGE_959 = '08_build/runs/tools/m3p959-stage'
STAGE_959_SHA = 'f92f8460b42f16320f5adb5ae2f32600c382c21d8274b2b5c24a7262d20535f7'
STAGE_809 = '08_build/runs/tools/m3p809-stage'
STAGE_809_SHA = '59becee0e91acec5563ca4ddb682f30b220e38db2b52fb3a193c1e906814cdaa'
GATES, GATES959 = '08_build/artifacts/m3p961/gates/gates.json', '08_build/artifacts/m3p959/gates/gates.json'
FP961 = ('08_build/artifacts/m3p961/tools-pre.txt', '08_build/artifacts/m3p961/tools-post.txt')
FP_BASE = '08_build/artifacts/m4p960/p01-tools-post.txt'
REC959 = ('09_validation/reconstruction/m4-sparc-us-adopt-20261203.json', 'a9923217')
REC960 = ('09_validation/reconstruction/m4-sparc-c3-960-20261203.json', 'a52a449c')
TOOLS_REF = '08_build/runs/m3p832-cc/tools.actual'
REC = '09_validation/reconstruction/m4-sparc-c3-adopt-20261203.json'
README = '07_kernel/v183.34/README.md'
README_BEFORE = 'scratch/p961/README.md.before961'
ACCEPT_KEYS = ('global_ok', 'stage_ok', 'gates_ok', 'run_ok', 'cohort_ok', 'units_ok', 'provenance_ok', 'modifications_ok', 'readme_ok', 'decision_ok')
TOK23 = tuple(USA.TOK21) + ('`sparc/src/machdep/sparc/unix_startup.c`', '`--plan 959`')
NEW3 = ('`sparc/src/bsd/dev/sparc/EventShmemLock.s`', '`sparc/src/machdep/sparc/zsasm.s`', '`--plan 961`')


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def shab(b):
    return hashlib.sha256(b).hexdigest()


# ---- pure parts (tested by test_m4_sparc_c3adopt.py) ----
def adopt_lines(base_text, p_runs, p_exps):
    """the m3p961-cc RUN and EXPECT lines: the m3p959-cc lines (V959__ -> V961__) and then the four plan 960 p01 lines (-M unchanged, compile
    output renamed only) with their two EXPECT lines."""
    Ls = base_text.split('\n')
    assert Ls[0].startswith('# ') and sum(1 for l in Ls if l.startswith('#')) == 1 and all(l.startswith(('RUN ', 'EXPECT ', '# ')) or l == '' for l in Ls)
    br, be = [l for l in Ls if l.startswith('RUN ')], [l for l in Ls if l.startswith('EXPECT ')]
    assert (len(br), len(be)) == BASE_N
    assert br[-1].endswith(' -o stage/' + BASE_LAST) and be[-1] == 'EXPECT ' + BASE_LAST
    assert len(p_runs) == 4 and p_exps == ['EXPECT P960p01__%s.o' % u for u, k in UNITS]
    r = MAA.rename(br, BASE_PREFIX, PREFIX, sum(1 for l in br if '-o' in l.split()), 0)
    e = MAA.rename(be, BASE_PREFIX, PREFIX, 0, len(be))
    for j, (u, k) in enumerate(UNITS):
        dep, comp = p_runs[2 * j], p_runs[2 * j + 1]
        a, b = dep.split(), comp.split()
        assert a[-2:] == ['-M', 'src/' + REL[u]] and b[b.index('-c') + 1] == 'src/' + REL[u] and b[-2:] == ['-o', 'stage/P960p01__%s.o' % u]
        nb = list(b)
        nb[-1] = 'stage/' + OUTNAME[u]
        assert [i for i in range(len(b)) if b[i] != nb[i]] == [len(b) - 1]
        r += [dep, ' '.join(nb)]
        e.append('EXPECT ' + OUTNAME[u])
    assert len(r) == BASE_N[0] + 4 and len(e) == BASE_N[1] + 2 and len(set(e)) == len(e)
    assert sum(l.count(BASE_PREFIX) for l in r + e) == 0 and sum(l.count('P960') for l in r + e) == 0
    return r, e


def accept(S):
    return bool(all(S.get(k) is True for k in ACCEPT_KEYS))


def readme_sentence_ok(lines, before):
    """61 split entries; entry 46 = its plan 961 backup entry followed by the plan 961 sentence; the other entries unchanged; the 23 earlier tokens
    once each; the two new paths and --plan 961 once each, in the new tail."""
    if len(lines) != 61 or len(before) != 61 or lines[:45] != before[:45] or lines[46:] != before[46:] or not lines[45].startswith(before[45]):
        return False
    tail = lines[45][len(before[45]):]
    cnt = lambda s: sum(l.count(s) for l in lines)
    return (tail.startswith(' 가운데 구간의 작은 어셈블리 조각 둘') and all(cnt(t) == 1 for t in TOK23) and all(cnt(t) == 1 and t in tail for t in NEW3))


def unit_ok(u):
    return bool(u['supported'] is True and u['probe_file_equal'] and u['logs_equal_probe'] and u['cmd_status'] == ['0', '0'])


# ---- file parts ----
def probe_lines():
    runs, exps = C3.commands(PROBE_NN)
    frozen = open(C3.cmdfile(PROBE_NN)).read().split('\n')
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
        f.write('# plan 961 (D274, D275): the plan 959 m3p959-cc lines (248 objects; output prefix renamed only) and then the plan 960 p01 '
                'EventShmemLock.s and zsasm.s -M and compile lines (outputs renamed only), from m3p961-stage\n')
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def cmd_compare(out):
    import macho_obj
    assert out.endswith('.json') and not os.path.exists(out), out
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    r960 = json.load(open(REC960[0]))
    S['overlay_ok'] = all(sha(OVL[u]).startswith(OVL_SHA[u]) and open(OVL[u], 'rb').read() == open(C3.src(PROBE_NN, CU[u]), 'rb').read()
                          and open(OVL[u]).read() == C3.generated(O, CU[u])[0] and sha(OVL[u]) == r960['summary']['units'][u]['source']['sha256']
                          and not os.path.exists('07_kernel/' + REL[u]) and not os.path.exists('07_kernel/v183.34/common/' + REL[u]) for u, k in UNITS)
    fp = [open(x).read() for x in FP961]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP_BASE).read() and sha(FP_BASE) == r960['inputs'][FP_BASE]
    S['records_ok'] = (sha(REC959[0]).startswith(REC959[1]) and sha(REC960[0]).startswith(REC960[1]) and r960['summary']['supported'] == [u for u, k in UNITS]
                       and r960['summary']['global_ok'] is True)
    S['probe_objects_ok'] = all(sha(os.path.join('08_build/runs', C3.rid(PROBE_NN), 'out', C3.out(PROBE_NN, CU[u]))) == PROBE_OBJ[u]
                                == r960['summary']['units'][u]['object'][1] for u, k in UNITS)
    S['original_ok'] = all(C3.original_ok(O, CU[u]) for u, k in UNITS)
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'overlay_ok', 'fingerprints_ok', 'records_ok', 'probe_objects_ok', 'original_ok'))
    # stage and gates
    m = json.load(open(STAGE + '.manifest.json'))
    b = {e[0]: e for e in json.load(open(STAGE_959 + '.manifest.json'))['files']}
    f = {e[0]: e for e in m['files']}
    S['stage'] = dict(plan=m['plan'], base=m['base'], test_stage=m['test_stage'], files=len(m['files']), replaced=len(m['replaced']), added=len(m['added']),
                      precheck=[x['check'] for x in m['precheck']], precheck_ok=len(m['precheck']) == 6 and all(x['ok'] for x in m['precheck']),
                      differ_from_959=sorted(k for k in f if k in b and f[k][2] != b[k][2]), new_paths=sorted(set(f) - set(b)), gone=sorted(set(b) - set(f)),
                      manifest_sha256=sha(STAGE + '.manifest.json'))
    S['stage_ok'] = (m['plan'] == 961 and m['base'] == STAGE_809 and m['base_manifest_sha256'] == STAGE_809_SHA == sha(STAGE_809 + '.manifest.json')
                     and m['overlays'] == ['07_kernel/v183.34/common', '07_kernel/v183.34/sparc'] and m['test_stage'] == STAGE_959
                     and m['test_stage_manifest_sha256'] == STAGE_959_SHA == sha(STAGE_959 + '.manifest.json')
                     and (len(m['replaced']), len(m['added'])) == (73, 20) and all(m['added'].count(REL[u]) == 1 for u, k in UNITS) and S['stage']['precheck_ok']
                     and all(f[REL[u]] == [REL[u], OVL[u], sha(OVL[u])] for u, k in UNITS) and S['stage']['differ_from_959'] == []
                     and S['stage']['new_paths'] == sorted(REL.values()) and S['stage']['gone'] == [] and P.walk(STAGE) == {e[0]: e[2] for e in m['files']})
    g = json.load(open(GATES))
    g959 = json.load(open(GATES959))['gates']
    S['gates'] = {k: v['ok'] for k, v in g['gates'].items()}
    S['gates_ok'] = (g['plan'] == 961 and set(g['gates']) == set(g959) | {'sparc959'} and 'sparc959' not in g959 and all(v['ok'] for v in g['gates'].values()))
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
    # the 248 objects and commands 0-493 against m3p959-cc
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
    pr_runs, pr_exps = probe_lines()
    prdir, ppub, pbase, pstatus, pchk, pstates = C3.run_info(PROBE_NN, pr_runs, pr_exps)
    plog = os.path.join(pbase, '_log')
    units = collections.OrderedDict()
    for j, (un, key) in enumerate(UNITS):
        cu = CU[un]
        k = n + 2 * j
        u = collections.OrderedDict(index=[k, k + 1])
        p = os.path.join(rdir, 'out', OUTNAME[un])
        dd = open(p, 'rb').read()
        u['object'] = [p, shab(dd)]
        u['probe_run_ok'] = pstates[j] == 'ok' and ppub
        u['probe_file_equal'] = u['object'][1] == PROBE_OBJ[un]
        u['logs_equal_probe'] = (u['probe_run_ok'] and VA.log(logd, k) == VA.log(plog, 2 * j) and VA.log(logd, k + 1) == VA.log(plog, 2 * j + 1)
                                 and VA.log(logd, k)[0] == b'' and VA.log(logd, k + 1)[0] == b'')
        u['cmd_status'] = [status[k][1], status[k + 1][1]] if chk['status'] else None
        ob = macho_obj.parse(dd)
        syms = obj_symbols(ob)
        gen, undef, want_relocs, pairs = C3.generated(O, cu)
        block = C3.block_syms(O, cu)
        u['sections'] = [[s['segname'], s['sectname'], s['size'], s['align']] for s in ob['sections']]
        u['undefined'] = sorted(undef)
        u['relocation_sites'] = {'%#x' % a: t for a, t in sorted(want_relocs.items())}
        u['gates'] = C3.gates(ob, syms, undef, want_relocs, block, cu)
        c = O.mod.compare(O.img, p, {'__TEXT,__text': cu['lo']}, None, {'__TEXT,__text'})
        u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'],
                       functions=[dict(names=x['names'], section=x['section'], range=x['object_range'], image_range=x['image_range'], verdict=x['verdict'],
                                       bytes=x['byte_differences'], refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified'])) for x in c['functions']])
        u.update(C3.judge(S['global_ok'], 'ok' if S['run_ok'] and u['cmd_status'] == ['0', '0'] else 'bad', u['gates'], u['l1'], block, cu))
        u['names'] = [nm for nm, a in block]
        u['ok'] = unit_ok(u)
        units[un] = u
    S['units'] = units
    S['units_ok'] = all(u['ok'] for u in units.values())
    before = json.load(open(REC959[0]))['summary']['m4_ledger']
    added = [nm for u in units.values() for nm in u['names']]
    assert len(added) == len(set(added)) == 8
    S['m4_ledger'] = dict(added=collections.OrderedDict((nm, 'OBJECT_MATCH' if S['units_ok'] else 'not accepted') for nm in added), before_accepted=before['accepted'],
                          note=before['note'] + '; plan 961: EventShmemLock 3, zsasm 5 (D274, D275)')
    S['m4_ledger']['accepted'] = (before['accepted'] + len(added)) if S['units_ok'] else None
    # documents (own rows and sentence only)
    prov = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l]
    S['provenance_ok'] = all(len([r for r in prov if r[0] == OVL[u]]) == 1 and [r for r in prov if r[0] == OVL[u]][0][1] == 'authored'
                             and len([r for r in prov if r[0] == OVL[u]][0]) == 7 and [r for r in prov if r[0] == OVL[u]][0][5].endswith('file SHA-256 ' + sha(OVL[u]))
                             and [r for r in prov if r[0] == OVL[u]][0][6].split('; ') == [REC960[0], REC] for u, k in UNITS)
    md = open('07_kernel/MODIFICATIONS.md', encoding='utf-8').read().split('\n')
    S['modifications_ok'] = all(len([l for l in md if '`v183.34/sparc/%s`' % REL[u] in l]) == 1
                                and [l for l in md if '`v183.34/sparc/%s`' % REL[u] in l][0].startswith('| 2026-12-03 | ')
                                and 'plan 961 (D274, D275)' in [l for l in md if '`v183.34/sparc/%s`' % REL[u] in l][0] for u, k in UNITS)
    S['readme_ok'] = readme_sentence_ok(open(README, encoding='utf-8').read().split('\n'), open(README_BEFORE, encoding='utf-8').read().split('\n'))
    dl = open('02_plan/DECISIONS.md', encoding='utf-8').read().split('\n')
    S['decision_ok'] = all(sum(1 for l in dl if l.startswith('| %s | 사용자 확정 |' % x)) == 1 for x in ('D274', 'D275')) and \
        any(l.startswith('| D275 | 사용자 확정 |') and '"탐침 자리 그대로 받아들임 (Recommended)"' in l for l in dl)
    S['accepted'] = accept(S)
    here = os.path.dirname(os.path.abspath(__file__))
    files = [OVL[u] for u, k in UNITS] + [C3.src(PROBE_NN, CU[u]) for u, k in UNITS] + [BASE_CMD[0], STAGE + '.manifest.json', STAGE_959 + '.manifest.json',
             GATES, GATES959, REC959[0], REC960[0], C3.cmdfile(PROBE_NN), FP_BASE] + \
        [os.path.join('08_build/runs', C3.rid(PROBE_NN), 'out', C3.out(PROBE_NN, CU[u])) for u, k in UNITS] + list(FP961) + \
        [os.path.join('08_build/runs/tools', RUN + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'input.expected'), os.path.join(rdir, 'output.manifest'), README_BEFORE]
    files = list(collections.OrderedDict.fromkeys(files))
    json.dump(dict(plan=961, decisions=['D274', 'D275'], run=RUN, stage=STAGE, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={nm: sha(os.path.join(here, nm)) for nm in ('m4_sparc_c3adopt.py', 'stage_sparc.py', 'm4_sparc_c3.py', 'm4_sparc_maadopt.py', 'm4_sparc_usadopt.py',
                                                                    'm4_sparc_midasm.py', 'm4_sparc_locore.py', 'm4_sparc_fronttail.py', 'm4_sparc_sccs.py',
                                                                    'm5_sparc_vuadopt.py', 'm5_sparc_vmimpact.py', 'm5_sparc_vmkern.py', 'm5_sparc_vmunix.py',
                                                                    'm3_sparc_wide.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); 07 main tree unchanged; the two 07 overlays are assembly generated from the original '
                          'bytes (D274, D275), not recovered source; the pieces are plan 944 M4-c3 units, not proven original object boundaries; the file names '
                          'are the project\'s choice (EventShmemLock.s follows the 07 x86 and Darwin 0.1 file name only); the link order is left to the link',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict({k: S[k] for k in ACCEPT_KEYS}, accepted=S['accepted'], cohort=S['cohort'],
                          units={k: dict(cmd_status=v['cmd_status'], status=v['status'], supported=v['supported'], probe_file_equal=v['probe_file_equal'],
                                         logs_equal_probe=v['logs_equal_probe'], gates=v['gates']) for k, v in units.items()},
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
