#!/usr/bin/env python3
"""m4_sparc_dihadopt.py -- plan 939 (D247, D249, D250, D251): the new SPARC-only overlay 07_kernel/v183.34/sparc/src/machdep/i386/libc/dihelp.c
(the fourteen 64-bit helpers, plan 938 p06; stage_sparc.py --plan 939).  Run m3p939-cc recompiles from m3p939-stage the 232 objects of the plan
935 run m3p935-cc (output prefix V935__ -> V939__ only) with the dihelp -M and compile lines (the plan 938 p06 lines, output P938p06__dihelp.o ->
V939__S4_001__dihelp.o only) inserted after the strchr compile line.  The 232 objects must be file-identical to m3p935-cc with equal status and
logs (commands 0-457 at the same number, old 458-461 at 460-463); the dihelp object must be file-identical to the p06 probe object with equal
logs and supported by the plan 938 judgement.  SPARC only, compile only; earlier tools are used, not changed.
  python3 10_tools/reconstruction/m4_sparc_dihadopt.py cmd | compare RECORD.json
"""
import sys, os, json, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vuadopt as VA
import m5_sparc_vmimpact as VI
import m4_sparc_sccs as SC
import m4_sparc_dihelp as D
from m5_sparc_vmkern import obj_symbols

RUN, STAGE = 'm3p939-cc', '08_build/runs/tools/m3p939-stage'
PREFIX = 'V939__'
BASE_RUN, BASE_PREFIX = 'm3p935-cc', 'V935__'
BASE_CMD = '08_build/runs/tools/m3p935-cc.cmd'
BASE_N = (462, 232)
STRCHR_RUN, STRCHR_EXP = 457, 229                            # the strchr compile line and EXPECT in m3p935-cc (plan 939.1)
KEY = 'S4_001'                                               # plan 939: the first SPARC-only M4 unit
OUTNAME = PREFIX + KEY + '__dihelp.o'
STAGE_935 = '08_build/runs/tools/m3p935-stage'
STAGE_935_SHA = 'f90f31b1bc09aa83fc79d5c5256bd916dd4abb071a53eb100b4ac37dce2cf238'
STAGE_809 = '08_build/runs/tools/m3p809-stage'
STAGE_809_SHA = '59becee0e91acec5563ca4ddb682f30b220e38db2b52fb3a193c1e906814cdaa'
GATES, GATES935 = '08_build/artifacts/m3p939/gates/gates.json', '08_build/artifacts/m3p935/gates/gates.json'
FP939 = ('08_build/artifacts/m3p939/tools-pre.txt', '08_build/artifacts/m3p939/tools-post.txt')
FP_BASE = '08_build/artifacts/m4p938/p06-tools-post.txt'
REC935 = ('09_validation/reconstruction/m4-sparc-libc-adopt-20261122.json', '9f8aec40760127b9')
REC938 = ('09_validation/reconstruction/m4-sparc-dihelp-938-20261122.json', '21f03d30dbe76ec0fc4839da048d6340f9d02f57959a9ca65ccabbad3848b512')
PROBE_NN = '06'
PROBE_OBJ = ('08_build/runs/m4p938-sparc-p06/out/P938p06__dihelp.o', 'cef567dc4590e184b2b26c1551927ad15ef8e24fe3792803159363ee4af08036')
OVL = '07_kernel/v183.34/sparc/src/machdep/i386/libc/dihelp.c'
REL = 'src/machdep/i386/libc/dihelp.c'
OVL_SHA = '776a1bcd88beda99588dbd4b218520cfc562bb5d98114d5a0d985923764ca8bd'
TOOLS_REF = '08_build/runs/m3p832-cc/tools.actual'
REC = '09_validation/reconstruction/m4-sparc-dihelp-adopt-20261123.json'
README = '07_kernel/v183.34/README.md'
README_BEFORE = 'scratch/p939/README.md.before939'
ACCEPT_KEYS = ('global_ok', 'stage_ok', 'gates_ok', 'run_ok', 'cohort_ok', 'dihelp_ok', 'provenance_ok', 'modifications_ok', 'readme_ok', 'decision_ok')
FUNCS14 = [n for n, a, s in D.FUNCS]


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def shab(b):
    return hashlib.sha256(b).hexdigest()


# ---- pure parts (tested by test_m4_sparc_dihadopt.py) ----
def rename(lines, old, new, n_out, n_exp):
    """lines with the output prefix old -> new only (every RUN -o and EXPECT name, nothing else; word by word)."""
    out, n_o, n_e = VI.rename_cmd(lines, new, old)
    assert (n_o, n_e) == (n_out, n_exp), (n_o, n_e)
    for a, b in zip(lines, out):
        wa, wb = a.split(), b.split()
        assert len(wa) == len(wb) and [i for i, (x, y) in enumerate(zip(wa, wb)) if x != y] == \
            ([wa.index('-o') + 1] if wa[0] == 'RUN' and '-o' in wa else [1] if wa[0] == 'EXPECT' else []), a[:80]
    return out


def adopt_lines(base_text, p_runs, p_exps):
    """the m3p939-cc RUN and EXPECT lines: the m3p935-cc lines (V935__ -> V939__) with the p06 -M and compile lines (P938p06__dihelp.o ->
    V939__S4_001__dihelp.o) after the strchr compile line and its EXPECT after the strchr EXPECT."""
    Ls = base_text.split('\n')
    assert Ls[0].startswith('# ') and sum(1 for l in Ls if l.startswith('#')) == 1 and all(l.startswith(('RUN ', 'EXPECT ', '# ')) or l == '' for l in Ls)
    br, be = [l for l in Ls if l.startswith('RUN ')], [l for l in Ls if l.startswith('EXPECT ')]
    assert (len(br), len(be)) == BASE_N
    assert br[STRCHR_RUN].endswith(' -o stage/V935__L2_010__strchr.o') and ' -M ' in br[STRCHR_RUN + 1] and br[STRCHR_RUN + 1].endswith('libc/memchr.c')
    assert be[STRCHR_EXP] == 'EXPECT V935__L2_010__strchr.o' and be[STRCHR_EXP + 1] == 'EXPECT V935__L2_008__memchr.o'
    assert len(p_runs) == 2 and ' -M ' in p_runs[0] and p_runs[1].endswith(' -o stage/P938p06__dihelp.o') and p_exps == ['EXPECT P938p06__dihelp.o']
    r = rename(br, BASE_PREFIX, PREFIX, sum(1 for l in br if '-o' in l.split()), 0)
    e = rename(be, BASE_PREFIX, PREFIX, 0, len(be))
    pr = [p_runs[0], p_runs[1].replace(' -o stage/P938p06__dihelp.o', ' -o stage/' + OUTNAME)]
    assert pr[1].count(OUTNAME) == 1 and pr[1].split()[:-1] == p_runs[1].split()[:-1]
    runs = r[:STRCHR_RUN + 1] + pr + r[STRCHR_RUN + 1:]
    exps = e[:STRCHR_EXP + 1] + ['EXPECT ' + OUTNAME] + e[STRCHR_EXP + 1:]
    assert len(runs) == 464 and len(exps) == 233 and len(set(exps)) == 233
    assert sum(l.count(BASE_PREFIX) for l in runs + exps) == 0 and sum(l.count('P938p06__') for l in runs + exps) == 0
    return runs, exps


def old_index(k):
    """the m3p935-cc command number of new command k (None for the two dihelp commands)."""
    assert 0 <= k < 464
    return k if k <= STRCHR_RUN else None if k in (STRCHR_RUN + 1, STRCHR_RUN + 2) else k - 2


def accept(S):
    return bool(all(S.get(k) is True for k in ACCEPT_KEYS))


def readme_sentence_ok(lines, before):
    """61 split lines; line 46 = its plan 939 backup line followed by the plan 939 sentence; the other lines unchanged; the libc directory
    path once in the file (plan 935 readme_ok); dihelp.c named once."""
    if len(lines) != 61 or len(before) != 61 or lines[:45] != before[:45] or lines[46:] != before[46:] or not lines[45].startswith(before[45]):
        return False
    tail = lines[45][len(before[45]):]
    return (tail.startswith(' 64 비트 도우미 열넷') and '`--plan 939`' in tail and sum(l.count('`dihelp.c`') for l in lines) == 1
            and sum(l.count('sparc/src/machdep/i386/libc/') for l in lines) == 1)


# ---- file parts ----
def probe_lines():
    runs, exps = D.commands(PROBE_NN)
    frozen = open(D.cmdfile(PROBE_NN)).read().split('\n')
    assert [l for l in frozen if l.startswith('RUN ')] == runs and [l for l in frozen if l.startswith('EXPECT ')] == exps
    return runs, exps


def lines_now():
    r, e = probe_lines()
    return adopt_lines(open(BASE_CMD).read(), r, e)


def cmd_cmd():
    runs, exps = lines_now()
    p = os.path.join('08_build/runs/tools', RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 939 (D247, D249, D250, D251): the plan 935 m3p935-cc lines (232 objects; output prefix renamed only) with the plan 938 p06 '
                'dihelp -M and compile lines (output renamed only) after the strchr compile line, from m3p939-stage\n')
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def cmd_compare(out):
    import macho_obj
    assert out.endswith('.json') and not os.path.exists(out), out
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    ovl = open(OVL, 'rb').read()
    S['overlay_ok'] = (shab(ovl) == OVL_SHA and ovl == open(os.path.join(D.stage(PROBE_NN), REL), 'rb').read()
                       and not os.path.exists('07_kernel/' + REL) and not os.path.exists('07_kernel/v183.34/common/' + REL))
    fp = [open(x).read() for x in FP939]
    r938 = json.load(open(REC938[0]))
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP_BASE).read() and sha(FP_BASE) == r938['inputs'][FP_BASE]
    S['records_ok'] = sha(REC938[0]) == REC938[1] and sha(REC935[0]).startswith(REC935[1]) and r938['summary']['supported'] is True
    S['probe_object_ok'] = sha(PROBE_OBJ[0]) == PROBE_OBJ[1] == r938['summary']['p' + PROBE_NN]['unit']['object'][1]
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'overlay_ok', 'fingerprints_ok', 'records_ok', 'probe_object_ok'))
    # stage and gates
    m = json.load(open(STAGE + '.manifest.json'))
    b = {e[0]: e for e in json.load(open(STAGE_935 + '.manifest.json'))['files']}
    f = {e[0]: e for e in m['files']}
    S['stage'] = dict(plan=m['plan'], base=m['base'], test_stage=m['test_stage'], files=len(m['files']), replaced=len(m['replaced']), added=len(m['added']),
                      added_count=m['added'].count(REL), precheck=[x['check'] for x in m['precheck']],
                      precheck_ok=len(m['precheck']) == 3 and all(x['ok'] for x in m['precheck']),
                      differ_from_935=sorted(k for k in f if k in b and f[k][2] != b[k][2]), new_paths=sorted(set(f) - set(b)), gone=sorted(set(b) - set(f)),
                      manifest_sha256=sha(STAGE + '.manifest.json'))
    S['stage_ok'] = (m['plan'] == 939 and m['base'] == STAGE_809 and m['base_manifest_sha256'] == STAGE_809_SHA == sha(STAGE_809 + '.manifest.json')
                     and m['overlays'] == ['07_kernel/v183.34/common', '07_kernel/v183.34/sparc'] and m['test_stage'] == STAGE_935
                     and m['test_stage_manifest_sha256'] == STAGE_935_SHA == sha(STAGE_935 + '.manifest.json')
                     and (len(m['replaced']), len(m['added'])) == (67, 10) and S['stage']['added_count'] == 1 and S['stage']['precheck_ok']
                     and f[REL] == [REL, OVL, OVL_SHA] and S['stage']['differ_from_935'] == [] and S['stage']['new_paths'] == [REL] and S['stage']['gone'] == []
                     and P.walk(STAGE) == {e[0]: e[2] for e in m['files']})
    g = json.load(open(GATES))
    g935 = json.load(open(GATES935))['gates']
    S['gates'] = {k: v['ok'] for k, v in g['gates'].items()}
    S['gates_ok'] = (g['plan'] == 939 and set(g['gates']) == set(g935) | {'sparc935'} and 'sparc935' not in g935 and all(v['ok'] for v in g['gates'].values()))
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
    # the 232 objects and the mapped commands against m3p935-cc
    bdir = os.path.join('08_build/runs', BASE_RUN)
    bnames = [l.split()[1] for l in open(BASE_CMD).read().split('\n') if l.startswith('EXPECT ')]
    cohort = [n for n in names if n != OUTNAME]
    keys = [n[len(PREFIX):] for n in cohort]
    S['cohort_keys_ok'] = keys == [n[len(BASE_PREFIX):] for n in bnames] and len(keys) == 232
    rows = [dict(key=k, base_equal=sha(os.path.join(rdir, 'out', PREFIX + k)) == sha(os.path.join(bdir, 'out', bn))) for k, bn in zip(keys, bnames)]
    bst = [l.split() for l in open(os.path.join(bdir, 'out', '_log', 'status')).read().splitlines()]
    mapped = [(k, old_index(k)) for k in range(len(runs)) if old_index(k) is not None]
    S['cohort'] = dict(objects=len(rows), file_identical=sum(r['base_equal'] for r in rows), not_identical=sorted(r['key'] for r in rows if not r['base_equal']),
                       mapped_commands=len(mapped),
                       logs_differ=[k for k, o in mapped if VA.log(os.path.join(bdir, 'out', '_log'), o) != VA.log(logd, k)],
                       status_differ=[k for k, o in mapped if status[k][1] != bst[o][1]], base_status_ok=VA.status_ok(bst, BASE_N[0]))
    S['cohort_ok'] = (S['cohort_keys_ok'] and S['run_ok'] and S['cohort']['objects'] == 232 and not S['cohort']['not_identical'] and len(mapped) == 462
                      and not S['cohort']['logs_differ'] and not S['cohort']['status_differ'] and S['cohort']['base_status_ok'])
    # the dihelp unit
    pr_runs, pr_exps = probe_lines()
    prdir, ppub, pbase, pstatus, pchk, pstate = D.run_info(PROBE_NN, pr_runs, pr_exps)
    plog = os.path.join(pbase, '_log')
    u = collections.OrderedDict(index=[STRCHR_RUN + 1, STRCHR_RUN + 2])
    p = os.path.join(rdir, 'out', OUTNAME)
    dd = open(p, 'rb').read()
    u['object'] = [p, shab(dd)]
    u['probe_run_ok'] = pstate == 'ok' and ppub
    u['probe_file_equal'] = u['object'][1] == PROBE_OBJ[1]
    u['logs_equal_probe'] = (u['probe_run_ok'] and VA.log(logd, STRCHR_RUN + 1) == VA.log(plog, 0) and VA.log(logd, STRCHR_RUN + 2) == VA.log(plog, 1)
                             and VA.log(logd, STRCHR_RUN + 1)[0] == b'' and VA.log(logd, STRCHR_RUN + 2)[0] == b'')
    u['cmd_status'] = [status[STRCHR_RUN + 1][1], status[STRCHR_RUN + 2][1]] if chk['status'] else None
    ob = macho_obj.parse(dd)
    syms = obj_symbols(ob)
    u['sections'] = [[s['segname'], s['sectname'], s['size'], s['align']] for s in ob['sections']]
    u['gates'] = D.gates(ob, syms)
    cs = [s for s in ob['sections'] if s['sectname'] == '__const']
    u['const_equal'] = len(cs) == 1 and dd[cs[0]['offset']:cs[0]['offset'] + cs[0]['size']] == D.CLZ_BYTES
    c = O.mod.compare(O.img, p, {'__TEXT,__text': D.TEXT, '__TEXT,__const': D.CONST}, None, {'__TEXT,__text'})
    u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'],
                   placements={k: (hex(x) if x is not None else None) for k, x in c['placements'].items()},
                   functions=[dict(names=x['names'], section=x['section'], range=x['object_range'], image_range=x['image_range'], verdict=x['verdict'],
                                   bytes=x['byte_differences'], refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified'])) for x in c['functions']])
    u.update(D.judge(S['global_ok'] and D.original_ok(O), 'ok' if S['run_ok'] and u['cmd_status'] == ['0', '0'] else 'bad', u['gates'], u['l1'], u['const_equal']))
    S['dihelp'] = u
    S['dihelp_ok'] = u['supported'] is True and u['probe_file_equal'] and u['logs_equal_probe']
    S['m4_ledger'] = dict(added=collections.OrderedDict((n, 'OBJECT_MATCH' if S['dihelp_ok'] else 'not accepted') for n in FUNCS14),
                          before=json.load(open(REC935[0]))['summary']['m4_ledger'],
                          note='plan 935: the six libc string functions; plan 939: the fourteen 64-bit helpers (one object, D249)')
    S['m4_ledger']['accepted'] = (len(S['m4_ledger']['before']['units']) + len(FUNCS14)) if S['dihelp_ok'] else None
    # documents (time-independent: own row and sentence only)
    prov = [l for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l]
    pr_rows = [l for l in prov if l.split('\t')[0] == OVL]
    S['provenance_ok'] = (len(pr_rows) == 1 and len(pr_rows[0].split('\t')) == 7 and pr_rows[0].split('\t')[1] == 'authored'
                          and pr_rows[0].split('\t')[5].endswith('file SHA-256 ' + OVL_SHA) and REC in pr_rows[0].split('\t')[6])
    md = open('07_kernel/MODIFICATIONS.md', encoding='utf-8').read().split('\n')
    mr = [l for l in md if '`v183.34/sparc/%s`' % REL in l]
    S['modifications_ok'] = len(mr) == 1 and mr[0].startswith('| 2026-11-23 | ') and 'plan 939 (D247, D249, D250, D251)' in mr[0]
    S['readme_ok'] = readme_sentence_ok(open(README, encoding='utf-8').read().split('\n'), open(README_BEFORE, encoding='utf-8').read().split('\n'))
    dl = open('02_plan/DECISIONS.md', encoding='utf-8').read().split('\n')
    S['decision_ok'] = all(sum(1 for l in dl if l.startswith('| %s | 사용자 확정 |' % d)) == 1 for d in ('D247', 'D249', 'D250', 'D251')) and \
        any(l.startswith('| D251 | 사용자 확정 |') and '"받아들임 진행 (Recommended)"' in l for l in dl)
    S['accepted'] = accept(S)
    here = os.path.dirname(os.path.abspath(__file__))
    files = [OVL, BASE_CMD, STAGE + '.manifest.json', STAGE_935 + '.manifest.json', GATES, GATES935, FP_BASE, REC935[0], REC938[0], PROBE_OBJ[0],
             D.cmdfile(PROBE_NN)] + list(FP939) + [os.path.join('08_build/runs/tools', RUN + '.cmd'), os.path.join(rdir, 'run.cmd'),
                                                     os.path.join(rdir, 'input.expected'), os.path.join(rdir, 'output.manifest'), README_BEFORE]
    json.dump(dict(plan=939, decisions=['D247', 'D249', 'D250', 'D251'], run=RUN, stage=STAGE, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={n: sha(os.path.join(here, n)) for n in ('m4_sparc_dihadopt.py', 'stage_sparc.py', 'm4_sparc_dihelp.py', 'm4_sparc_sccs.py', 'm5_sparc_vuadopt.py',
                                                                  'm5_sparc_vmimpact.py', 'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py',
                                                                  'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); 07 main tree unchanged; the 07 overlay is project text written from the original bytes '
                          '(D247), byte agreement does not fix the original source; the link order (between strchr and memchr) is the command order only, '
                          'kept for M7',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict({k: S[k] for k in ACCEPT_KEYS}, accepted=S['accepted'], cohort={k: v for k, v in S['cohort'].items() if k != 'mapped_commands'},
                          dihelp=dict(cmd_status=u['cmd_status'], status=u['status'], supported=u['supported'], probe_file_equal=u['probe_file_equal'],
                                      logs_equal_probe=u['logs_equal_probe']), m4_accepted=S['m4_ledger']['accepted']), indent=1, ensure_ascii=False))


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
