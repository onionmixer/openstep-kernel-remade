#!/usr/bin/env python3
"""m4_sparc_lcadopt.py -- plan 943 (D255, D256): the new SPARC-only overlay 07_kernel/v183.34/sparc/src/machdep/sparc/locore.s (the kernel
front [0xf0002000, 0xf0005248): trap table, start, trap and window handling; plan 942 p02; stage_sparc.py --plan 943).  Run m3p943-cc
recompiles from m3p943-stage the 234 objects of the plan 941 run m3p941-cc (output prefix V941__ -> V943__ only) and then the locore -M and
compile lines (the plan 942 p02 lines, output P942p02__locore.o -> V943__S4_003__locore.o only) at the end (the command order is not the
image order; the link order is left to the link).  The 234 objects must be file-identical to m3p941-cc with equal status and logs (commands
0-465); the locore object must be file-identical to the p02 probe object with equal logs and supported by the plan 942 judgement (gates with
the generator's undefined set).  SPARC only, compile only; earlier tools are used, not changed.
  python3 10_tools/reconstruction/m4_sparc_lcadopt.py cmd | compare RECORD.json
"""
import sys, os, json, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vuadopt as VA
import m5_sparc_vmimpact as VI
import m4_sparc_sccs as SC
import m4_sparc_locore as LC
from m5_sparc_vmkern import obj_symbols

RUN, STAGE = 'm3p943-cc', '08_build/runs/tools/m3p943-stage'
PREFIX = 'V943__'
BASE_RUN, BASE_PREFIX = 'm3p941-cc', 'V941__'
BASE_CMD = '08_build/runs/tools/m3p941-cc.cmd'
BASE_N = (466, 234)
KEY = 'S4_003'                                               # plan 943: the third SPARC-only M4 unit
OUTNAME = PREFIX + KEY + '__locore.o'
STAGE_941 = '08_build/runs/tools/m3p941-stage'
STAGE_941_SHA = 'ea4401a9bb88fc4b03ed4ac4005913bdb4583f0af087ee2c3d854d74237f68e3'
STAGE_809 = '08_build/runs/tools/m3p809-stage'
STAGE_809_SHA = '59becee0e91acec5563ca4ddb682f30b220e38db2b52fb3a193c1e906814cdaa'
GATES, GATES941 = '08_build/artifacts/m3p943/gates/gates.json', '08_build/artifacts/m3p941/gates/gates.json'
FP943 = ('08_build/artifacts/m3p943/tools-pre.txt', '08_build/artifacts/m3p943/tools-post.txt')
FP_BASE = '08_build/artifacts/m4p942/p02-tools-post.txt'
REC941 = ('09_validation/reconstruction/m4-sparc-fronttail-adopt-20261123.json', '67a446e8')
REC942 = ('09_validation/reconstruction/m4-sparc-locore-942-20261123.json', '75f3bef9')
PROBE_NN = '02'
PROBE_OBJ = ('08_build/runs/m4p942-sparc-p02/out/P942p02__locore.o', 'fb9dec354e1e4893e29df4c9274520a30af79cd75a3cf1024efed49fa2c81dd4')
PROBE_PINS = {'08_build/runs/tools/m4p942-p02-stage.manifest.json': '7a47e343', '08_build/runs/tools/m4p942-sparc-p02.cmd': '341c58d9',
              '08_build/runs/m4p942-sparc-p02/output.manifest': '22031926', FP_BASE: '999e6571', STAGE_941 + '.manifest.json': 'ea4401a9'}
OVL = '07_kernel/v183.34/sparc/src/machdep/sparc/locore.s'
REL = 'src/machdep/sparc/locore.s'
OVL_SHA = '66a7728c06779a8909872f85cd6118ad57d0ebd830c8c0e25ff3d054148276a1'
TOOLS_REF = '08_build/runs/m3p832-cc/tools.actual'
REC = '09_validation/reconstruction/m4-sparc-locore-adopt-20261123.json'
README = '07_kernel/v183.34/README.md'
README_BEFORE = 'scratch/p943/README.md.before943'
ACCEPT_KEYS = ('global_ok', 'stage_ok', 'gates_ok', 'run_ok', 'cohort_ok', 'locore_ok', 'provenance_ok', 'modifications_ok', 'readme_ok', 'decision_ok')
NAMES32 = [n for n, a in LC.SYMS]


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def shab(b):
    return hashlib.sha256(b).hexdigest()


# ---- pure parts (tested by test_m4_sparc_lcadopt.py) ----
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
    """the m3p943-cc RUN and EXPECT lines: the m3p941-cc lines (V941__ -> V943__) and then the p02 -M and compile lines (P942p02__locore.o ->
    V943__S4_003__locore.o) and its EXPECT at the end, after sparclib."""
    Ls = base_text.split('\n')
    assert Ls[0].startswith('# ') and sum(1 for l in Ls if l.startswith('#')) == 1 and all(l.startswith(('RUN ', 'EXPECT ', '# ')) or l == '' for l in Ls)
    br, be = [l for l in Ls if l.startswith('RUN ')], [l for l in Ls if l.startswith('EXPECT ')]
    assert (len(br), len(be)) == BASE_N
    assert br[-1].endswith(' -o stage/V941__S4_002__sparclib.o') and be[-1] == 'EXPECT V941__S4_002__sparclib.o'
    assert len(p_runs) == 2 and ' -M ' in p_runs[0] and p_runs[1].endswith(' -o stage/P942p02__locore.o') and p_exps == ['EXPECT P942p02__locore.o']
    r = rename(br, BASE_PREFIX, PREFIX, sum(1 for l in br if '-o' in l.split()), 0)
    e = rename(be, BASE_PREFIX, PREFIX, 0, len(be))
    pr = [p_runs[0], p_runs[1].replace(' -o stage/P942p02__locore.o', ' -o stage/' + OUTNAME)]
    assert pr[1].count(OUTNAME) == 1 and pr[1].split()[:-1] == p_runs[1].split()[:-1]
    runs, exps = r + pr, e + ['EXPECT ' + OUTNAME]
    assert len(runs) == 468 and len(exps) == 235 and len(set(exps)) == 235
    assert sum(l.count(BASE_PREFIX) for l in runs + exps) == 0 and sum(l.count('P942p02__') for l in runs + exps) == 0
    return runs, exps


def accept(S):
    return bool(all(S.get(k) is True for k in ACCEPT_KEYS))


def readme_sentence_ok(lines, before):
    """61 split lines; line 46 = its plan 943 backup line followed by the plan 943 sentence; the other lines unchanged; the libc directory path,
    `dihelp.c` and `sparclib.s` still once in the file (plans 935, 939, 941); the locore path named once."""
    if len(lines) != 61 or len(before) != 61 or lines[:45] != before[:45] or lines[46:] != before[46:] or not lines[45].startswith(before[45]):
        return False
    tail = lines[45][len(before[45]):]
    cnt = lambda s: sum(l.count(s) for l in lines)
    return (tail.startswith(' 커널 앞 구간 머리') and '`--plan 943`' in tail and cnt('`sparc/src/machdep/sparc/locore.s`') == 1 and cnt('`--plan 943`') == 1
            and cnt('sparc/src/machdep/i386/libc/') == 1 and cnt('`dihelp.c`') == 1 and cnt('`sparclib.s`') == 1)


# ---- file parts ----
def probe_lines():
    runs, exps = LC.commands(PROBE_NN)
    frozen = open(LC.cmdfile(PROBE_NN)).read().split('\n')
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
        f.write('# plan 943 (D255, D256): the plan 941 m3p941-cc lines (234 objects; output prefix renamed only) and then the plan 942 p02 '
                'locore -M and compile lines (output renamed only), from m3p943-stage\n')
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def cmd_compare(out):
    import macho_obj
    assert out.endswith('.json') and not os.path.exists(out), out
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    ovl = open(OVL, 'rb').read()
    gen, undef, pairs = LC.generated(O)
    S['overlay_ok'] = (shab(ovl) == OVL_SHA and ovl == open(os.path.join(LC.stage(PROBE_NN), REL), 'rb').read() and ovl.decode('ascii') == gen
                       and not os.path.exists('07_kernel/' + REL) and not os.path.exists('07_kernel/v183.34/common/' + REL))
    fp = [open(x).read() for x in FP943]
    r942 = json.load(open(REC942[0]))
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP_BASE).read() and sha(FP_BASE) == r942['inputs'][FP_BASE]
    S['records_ok'] = sha(REC941[0]).startswith(REC941[1]) and sha(REC942[0]).startswith(REC942[1]) and r942['summary']['supported'] is True
    S['probe_object_ok'] = sha(PROBE_OBJ[0]) == PROBE_OBJ[1] == r942['summary']['p' + PROBE_NN]['unit']['object'][1]
    S['probe_pins_ok'] = all(sha(x).startswith(h) and r942['inputs'][x] == sha(x) for x, h in PROBE_PINS.items())
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'overlay_ok', 'fingerprints_ok', 'records_ok', 'probe_object_ok', 'probe_pins_ok'))
    # stage and gates
    m = json.load(open(STAGE + '.manifest.json'))
    b = {e[0]: e for e in json.load(open(STAGE_941 + '.manifest.json'))['files']}
    f = {e[0]: e for e in m['files']}
    S['stage'] = dict(plan=m['plan'], base=m['base'], test_stage=m['test_stage'], files=len(m['files']), replaced=len(m['replaced']), added=len(m['added']),
                      added_count=m['added'].count(REL), precheck=[x['check'] for x in m['precheck']],
                      precheck_ok=len(m['precheck']) == 3 and all(x['ok'] for x in m['precheck']),
                      differ_from_941=sorted(k for k in f if k in b and f[k][2] != b[k][2]), new_paths=sorted(set(f) - set(b)), gone=sorted(set(b) - set(f)),
                      manifest_sha256=sha(STAGE + '.manifest.json'))
    S['stage_ok'] = (m['plan'] == 943 and m['base'] == STAGE_809 and m['base_manifest_sha256'] == STAGE_809_SHA == sha(STAGE_809 + '.manifest.json')
                     and m['overlays'] == ['07_kernel/v183.34/common', '07_kernel/v183.34/sparc'] and m['test_stage'] == STAGE_941
                     and m['test_stage_manifest_sha256'] == STAGE_941_SHA == sha(STAGE_941 + '.manifest.json')
                     and (len(m['replaced']), len(m['added'])) == (67, 12) and S['stage']['added_count'] == 1 and S['stage']['precheck_ok']
                     and f[REL] == [REL, OVL, OVL_SHA] and S['stage']['differ_from_941'] == [] and S['stage']['new_paths'] == [REL] and S['stage']['gone'] == []
                     and P.walk(STAGE) == {e[0]: e[2] for e in m['files']})
    g = json.load(open(GATES))
    g941 = json.load(open(GATES941))['gates']
    S['gates'] = {k: v['ok'] for k, v in g['gates'].items()}
    S['gates_ok'] = (g['plan'] == 943 and set(g['gates']) == set(g941) | {'sparc941'} and 'sparc941' not in g941 and all(v['ok'] for v in g['gates'].values()))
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
    # the 234 objects and commands 0-465 against m3p941-cc
    bdir = os.path.join('08_build/runs', BASE_RUN)
    bnames = [l.split()[1] for l in open(BASE_CMD).read().split('\n') if l.startswith('EXPECT ')]
    keys = [n[len(PREFIX):] for n in names[:-1]]
    S['cohort_keys_ok'] = keys == [n[len(BASE_PREFIX):] for n in bnames] and len(keys) == 234 and names[-1] == OUTNAME
    rows = [dict(key=k, base_equal=sha(os.path.join(rdir, 'out', PREFIX + k)) == sha(os.path.join(bdir, 'out', bn))) for k, bn in zip(keys, bnames)]
    bst = [l.split() for l in open(os.path.join(bdir, 'out', '_log', 'status')).read().splitlines()]
    n = BASE_N[0]
    S['cohort'] = dict(objects=len(rows), file_identical=sum(r['base_equal'] for r in rows), not_identical=sorted(r['key'] for r in rows if not r['base_equal']),
                       logs_differ=[k for k in range(n) if VA.log(os.path.join(bdir, 'out', '_log'), k) != VA.log(logd, k)],
                       shared_status_equal=len(bst) == n and status[:n] == bst)
    S['cohort_ok'] = (S['cohort_keys_ok'] and S['run_ok'] and S['cohort']['objects'] == 234 and not S['cohort']['not_identical']
                      and not S['cohort']['logs_differ'] and S['cohort']['shared_status_equal'])
    # the locore unit
    pr_runs, pr_exps = probe_lines()
    prdir, ppub, pbase, pstatus, pchk, pstate = LC.run_info(PROBE_NN, pr_runs, pr_exps)
    plog = os.path.join(pbase, '_log')
    u = collections.OrderedDict(index=[n, n + 1])
    p = os.path.join(rdir, 'out', OUTNAME)
    dd = open(p, 'rb').read()
    u['object'] = [p, shab(dd)]
    u['probe_run_ok'] = pstate == 'ok' and ppub
    u['probe_file_equal'] = u['object'][1] == PROBE_OBJ[1]
    u['logs_equal_probe'] = (u['probe_run_ok'] and VA.log(logd, n) == VA.log(plog, 0) and VA.log(logd, n + 1) == VA.log(plog, 1)
                             and VA.log(logd, n)[0] == b'' and VA.log(logd, n + 1)[0] == b'')
    u['cmd_status'] = [status[n][1], status[n + 1][1]] if chk['status'] else None
    ob = macho_obj.parse(dd)
    syms = obj_symbols(ob)
    u['sections'] = [[s['segname'], s['sectname'], s['size'], s['align']] for s in ob['sections']]
    u['undefined'] = len(undef)
    u['gates'] = LC.gates(ob, syms, undef)
    c = O.mod.compare(O.img, p, {'__TEXT,__text': LC.A}, None, {'__TEXT,__text'})
    u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'],
                   functions=[dict(names=x['names'], section=x['section'], range=x['object_range'], image_range=x['image_range'], verdict=x['verdict'],
                                   bytes=x['byte_differences'], refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified'])) for x in c['functions']])
    u.update(LC.judge(S['global_ok'] and LC.original_ok(O), 'ok' if S['run_ok'] and u['cmd_status'] == ['0', '0'] else 'bad', u['gates'], u['l1']))
    S['locore'] = u
    S['locore_ok'] = u['supported'] is True and u['probe_file_equal'] and u['logs_equal_probe']
    before = json.load(open(REC941[0]))['summary']['m4_ledger']
    S['m4_ledger'] = dict(added=collections.OrderedDict((nm, 'OBJECT_MATCH' if S['locore_ok'] else 'not accepted') for nm in NAMES32), before_accepted=before['accepted'],
                          note='plan 935: libc 6; plan 939: the 64-bit helpers 14; plan 941: the front-range tail 30 (one object, D253); '
                               'plan 943: the kernel front 32 symbol names in 30 spans (one object, D256)')
    S['m4_ledger']['accepted'] = (before['accepted'] + len(NAMES32)) if S['locore_ok'] else None
    # documents (own row and sentence only)
    prov = [l for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l]
    pr_rows = [l for l in prov if l.split('\t')[0] == OVL]
    S['provenance_ok'] = (len(pr_rows) == 1 and len(pr_rows[0].split('\t')) == 7 and pr_rows[0].split('\t')[1] == 'authored'
                          and pr_rows[0].split('\t')[5].endswith('file SHA-256 ' + OVL_SHA) and REC in pr_rows[0].split('\t')[6])
    md = open('07_kernel/MODIFICATIONS.md', encoding='utf-8').read().split('\n')
    mr = [l for l in md if '`v183.34/sparc/%s`' % REL in l]
    S['modifications_ok'] = len(mr) == 1 and mr[0].startswith('| 2026-11-23 | ') and 'plan 943 (D255, D256)' in mr[0]
    S['readme_ok'] = readme_sentence_ok(open(README, encoding='utf-8').read().split('\n'), open(README_BEFORE, encoding='utf-8').read().split('\n'))
    dl = open('02_plan/DECISIONS.md', encoding='utf-8').read().split('\n')
    S['decision_ok'] = all(sum(1 for l in dl if l.startswith('| %s | 사용자 확정 |' % d)) == 1 for d in ('D255', 'D256')) and \
        any(l.startswith('| D256 | 사용자 확정 |') and '"받아들임 진행 (Recommended)"' in l and '"machdep/sparc/locore.s (Recommended)"' in l for l in dl)
    S['accepted'] = accept(S)
    here = os.path.dirname(os.path.abspath(__file__))
    files = [OVL, BASE_CMD, STAGE + '.manifest.json', STAGE_941 + '.manifest.json', GATES, GATES941, REC941[0], REC942[0], PROBE_OBJ[0],
             LC.cmdfile(PROBE_NN)] + sorted(PROBE_PINS) + list(FP943) + [os.path.join('08_build/runs/tools', RUN + '.cmd'), os.path.join(rdir, 'run.cmd'),
                                                                        os.path.join(rdir, 'input.expected'), os.path.join(rdir, 'output.manifest'), README_BEFORE]
    files = list(collections.OrderedDict.fromkeys(files))
    json.dump(dict(plan=943, decisions=['D255', 'D256'], run=RUN, stage=STAGE, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={nm: sha(os.path.join(here, nm)) for nm in ('m4_sparc_lcadopt.py', 'stage_sparc.py', 'm4_sparc_locore.py', 'm4_sparc_fronttail.py', 'm4_sparc_sccs.py',
                                                                    'm5_sparc_vuadopt.py', 'm5_sparc_vmimpact.py', 'm5_sparc_vmkern.py', 'm5_sparc_vmunix.py', 'm3_sparc_wide.py',
                                                                    'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); 07 main tree unchanged; the 07 overlay is assembly generated from the original bytes '
                          '(D255, D256), not recovered source; the initial image only (startup code rewrites trap-table entries at run time); the place first in '
                          '__text and the 4 KB trap-table alignment are left to the link order (the command order here is not the image order); the owners of '
                          'the outside data are not fixed here',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict({k: S[k] for k in ACCEPT_KEYS}, accepted=S['accepted'], cohort=S['cohort'],
                          locore=dict(cmd_status=u['cmd_status'], status=u['status'], supported=u['supported'], probe_file_equal=u['probe_file_equal'],
                                      logs_equal_probe=u['logs_equal_probe'], gates=u['gates']), m4_accepted=S['m4_ledger']['accepted']), indent=1, ensure_ascii=False))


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
