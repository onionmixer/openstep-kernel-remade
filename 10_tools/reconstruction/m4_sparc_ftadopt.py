#!/usr/bin/env python3
"""m4_sparc_ftadopt.py -- plan 941 (D252, D253, D254): the new SPARC-only overlay 07_kernel/v183.34/sparc/src/machdep/i386/libc/sparclib.s
(the front-range tail and its 16-byte __data item, plan 940 p01; stage_sparc.py --plan 941).  Run m3p941-cc recompiles from m3p941-stage the
233 objects of the plan 939 run m3p939-cc (output prefix V939__ -> V941__ only) and then the sparclib -M and compile lines (the plan 940 p01
lines, output P940p01__sparclib.o -> V941__S4_002__sparclib.o only) at the end, after strncat (the original order).  The 233 objects must be
file-identical to m3p939-cc with equal status and logs (commands 0-463); the sparclib object must be file-identical to the p01 probe object
with equal logs and supported by the plan 940 judgement.  SPARC only, compile only; earlier tools are used, not changed.
  python3 10_tools/reconstruction/m4_sparc_ftadopt.py cmd | compare RECORD.json
"""
import sys, os, json, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vuadopt as VA
import m5_sparc_vmimpact as VI
import m4_sparc_sccs as SC
import m4_sparc_fronttail as F
from m5_sparc_vmkern import obj_symbols

RUN, STAGE = 'm3p941-cc', '08_build/runs/tools/m3p941-stage'
PREFIX = 'V941__'
BASE_RUN, BASE_PREFIX = 'm3p939-cc', 'V939__'
BASE_CMD = '08_build/runs/tools/m3p939-cc.cmd'
BASE_N = (464, 233)
KEY = 'S4_002'                                               # plan 941: the second SPARC-only M4 unit
OUTNAME = PREFIX + KEY + '__sparclib.o'
STAGE_939 = '08_build/runs/tools/m3p939-stage'
STAGE_939_SHA = '481d925b518ac8b611ed60008a4ecebce30490922feb4f21c62649acb9bf10b0'
STAGE_809 = '08_build/runs/tools/m3p809-stage'
STAGE_809_SHA = '59becee0e91acec5563ca4ddb682f30b220e38db2b52fb3a193c1e906814cdaa'
GATES, GATES939 = '08_build/artifacts/m3p941/gates/gates.json', '08_build/artifacts/m3p939/gates/gates.json'
FP941 = ('08_build/artifacts/m3p941/tools-pre.txt', '08_build/artifacts/m3p941/tools-post.txt')
FP_BASE = '08_build/artifacts/m4p940/p01-tools-post.txt'
REC939 = ('09_validation/reconstruction/m4-sparc-dihelp-adopt-20261123.json', '83d83238569b8a5c9306bad162705153c2626273af8dd1921fca6eb2c684f1e1')
REC940 = ('09_validation/reconstruction/m4-sparc-fronttail-940-20261123.json', 'a66295c959cf372e1cea3dda5f692a4d0bf8fe142bd8935799c6ecb250b4d7b3')
PROBE_NN = '01'
PROBE_OBJ = ('08_build/runs/m4p940-sparc-p01/out/P940p01__sparclib.o', '22a68dba1ccdd62ed27521da8ffd6cee09618d789a324c308a9788a58dc88b07')
OVL = '07_kernel/v183.34/sparc/src/machdep/i386/libc/sparclib.s'
REL = 'src/machdep/i386/libc/sparclib.s'
OVL_SHA = 'cb7adc150a5d04088b03e11fab6527f6a92db70e2de66ef843b62cf72ca1da2e'
TOOLS_REF = '08_build/runs/m3p832-cc/tools.actual'
REC = '09_validation/reconstruction/m4-sparc-fronttail-adopt-20261123.json'
README = '07_kernel/v183.34/README.md'
README_BEFORE = 'scratch/p941/README.md.before941'
ACCEPT_KEYS = ('global_ok', 'stage_ok', 'gates_ok', 'run_ok', 'cohort_ok', 'sparclib_ok', 'provenance_ok', 'modifications_ok', 'readme_ok', 'decision_ok')
NAMES30 = [n for n, a in F.SYMS]


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def shab(b):
    return hashlib.sha256(b).hexdigest()


# ---- pure parts (tested by test_m4_sparc_ftadopt.py) ----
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
    """the m3p941-cc RUN and EXPECT lines: the m3p939-cc lines (V939__ -> V941__) and then the p01 -M and compile lines (P940p01__sparclib.o ->
    V941__S4_002__sparclib.o) and its EXPECT at the end, after strncat."""
    Ls = base_text.split('\n')
    assert Ls[0].startswith('# ') and sum(1 for l in Ls if l.startswith('#')) == 1 and all(l.startswith(('RUN ', 'EXPECT ', '# ')) or l == '' for l in Ls)
    br, be = [l for l in Ls if l.startswith('RUN ')], [l for l in Ls if l.startswith('EXPECT ')]
    assert (len(br), len(be)) == BASE_N
    assert br[-1].endswith(' -o stage/V939__L2_016__strncat.o') and be[-1] == 'EXPECT V939__L2_016__strncat.o'
    assert len(p_runs) == 2 and ' -M ' in p_runs[0] and p_runs[1].endswith(' -o stage/P940p01__sparclib.o') and p_exps == ['EXPECT P940p01__sparclib.o']
    r = rename(br, BASE_PREFIX, PREFIX, sum(1 for l in br if '-o' in l.split()), 0)
    e = rename(be, BASE_PREFIX, PREFIX, 0, len(be))
    pr = [p_runs[0], p_runs[1].replace(' -o stage/P940p01__sparclib.o', ' -o stage/' + OUTNAME)]
    assert pr[1].count(OUTNAME) == 1 and pr[1].split()[:-1] == p_runs[1].split()[:-1]
    runs, exps = r + pr, e + ['EXPECT ' + OUTNAME]
    assert len(runs) == 466 and len(exps) == 234 and len(set(exps)) == 234
    assert sum(l.count(BASE_PREFIX) for l in runs + exps) == 0 and sum(l.count('P940p01__') for l in runs + exps) == 0
    return runs, exps


def accept(S):
    return bool(all(S.get(k) is True for k in ACCEPT_KEYS))


def readme_sentence_ok(lines, before):
    """61 split lines; line 46 = its plan 941 backup line followed by the plan 941 sentence; the other lines unchanged; the libc directory path
    and `dihelp.c` still once in the file (plans 935 and 939); `sparclib.s` named once."""
    if len(lines) != 61 or len(before) != 61 or lines[:45] != before[:45] or lines[46:] != before[46:] or not lines[45].startswith(before[45]):
        return False
    tail = lines[45][len(before[45]):]
    return (tail.startswith(' 앞 구간 꼬리') and '`--plan 941`' in tail and sum(l.count('`sparclib.s`') for l in lines) == 1
            and sum(l.count('sparc/src/machdep/i386/libc/') for l in lines) == 1 and sum(l.count('`dihelp.c`') for l in lines) == 1)


# ---- file parts ----
def probe_lines():
    runs, exps = F.commands(PROBE_NN)
    frozen = open(F.cmdfile(PROBE_NN)).read().split('\n')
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
        f.write('# plan 941 (D252, D253, D254): the plan 939 m3p939-cc lines (233 objects; output prefix renamed only) and then the plan 940 p01 '
                'sparclib -M and compile lines (output renamed only), from m3p941-stage\n')
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def cmd_compare(out):
    import macho_obj
    assert out.endswith('.json') and not os.path.exists(out), out
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    ovl = open(OVL, 'rb').read()
    S['overlay_ok'] = (shab(ovl) == OVL_SHA and ovl == open(os.path.join(F.stage(PROBE_NN), REL), 'rb').read()
                       and not os.path.exists('07_kernel/' + REL) and not os.path.exists('07_kernel/v183.34/common/' + REL))
    fp = [open(x).read() for x in FP941]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP_BASE).read() and sha(FP_BASE) == json.load(open(REC940[0]))['inputs'][FP_BASE]
    r940 = json.load(open(REC940[0]))
    S['records_ok'] = sha(REC939[0]) == REC939[1] and sha(REC940[0]) == REC940[1] and r940['summary']['supported'] is True
    S['probe_object_ok'] = sha(PROBE_OBJ[0]) == PROBE_OBJ[1] == r940['summary']['p' + PROBE_NN]['unit']['object'][1]
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'overlay_ok', 'fingerprints_ok', 'records_ok', 'probe_object_ok'))
    # stage and gates
    m = json.load(open(STAGE + '.manifest.json'))
    b = {e[0]: e for e in json.load(open(STAGE_939 + '.manifest.json'))['files']}
    f = {e[0]: e for e in m['files']}
    S['stage'] = dict(plan=m['plan'], base=m['base'], test_stage=m['test_stage'], files=len(m['files']), replaced=len(m['replaced']), added=len(m['added']),
                      added_count=m['added'].count(REL), precheck=[x['check'] for x in m['precheck']],
                      precheck_ok=len(m['precheck']) == 3 and all(x['ok'] for x in m['precheck']),
                      differ_from_939=sorted(k for k in f if k in b and f[k][2] != b[k][2]), new_paths=sorted(set(f) - set(b)), gone=sorted(set(b) - set(f)),
                      manifest_sha256=sha(STAGE + '.manifest.json'))
    S['stage_ok'] = (m['plan'] == 941 and m['base'] == STAGE_809 and m['base_manifest_sha256'] == STAGE_809_SHA == sha(STAGE_809 + '.manifest.json')
                     and m['overlays'] == ['07_kernel/v183.34/common', '07_kernel/v183.34/sparc'] and m['test_stage'] == STAGE_939
                     and m['test_stage_manifest_sha256'] == STAGE_939_SHA == sha(STAGE_939 + '.manifest.json')
                     and (len(m['replaced']), len(m['added'])) == (67, 11) and S['stage']['added_count'] == 1 and S['stage']['precheck_ok']
                     and f[REL] == [REL, OVL, OVL_SHA] and S['stage']['differ_from_939'] == [] and S['stage']['new_paths'] == [REL] and S['stage']['gone'] == []
                     and P.walk(STAGE) == {e[0]: e[2] for e in m['files']})
    g = json.load(open(GATES))
    g939 = json.load(open(GATES939))['gates']
    S['gates'] = {k: v['ok'] for k, v in g['gates'].items()}
    S['gates_ok'] = (g['plan'] == 941 and set(g['gates']) == set(g939) | {'sparc939'} and 'sparc939' not in g939 and all(v['ok'] for v in g['gates'].values()))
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
    # the 233 objects and commands 0-463 against m3p939-cc
    bdir = os.path.join('08_build/runs', BASE_RUN)
    bnames = [l.split()[1] for l in open(BASE_CMD).read().split('\n') if l.startswith('EXPECT ')]
    keys = [n[len(PREFIX):] for n in names[:-1]]
    S['cohort_keys_ok'] = keys == [n[len(BASE_PREFIX):] for n in bnames] and len(keys) == 233 and names[-1] == OUTNAME
    rows = [dict(key=k, base_equal=sha(os.path.join(rdir, 'out', PREFIX + k)) == sha(os.path.join(bdir, 'out', bn))) for k, bn in zip(keys, bnames)]
    bst = [l.split() for l in open(os.path.join(bdir, 'out', '_log', 'status')).read().splitlines()]
    n = BASE_N[0]
    S['cohort'] = dict(objects=len(rows), file_identical=sum(r['base_equal'] for r in rows), not_identical=sorted(r['key'] for r in rows if not r['base_equal']),
                       logs_differ=[k for k in range(n) if VA.log(os.path.join(bdir, 'out', '_log'), k) != VA.log(logd, k)],
                       shared_status_equal=len(bst) == n and status[:n] == bst)
    S['cohort_ok'] = (S['cohort_keys_ok'] and S['run_ok'] and S['cohort']['objects'] == 233 and not S['cohort']['not_identical']
                      and not S['cohort']['logs_differ'] and S['cohort']['shared_status_equal'])
    # the sparclib unit
    pr_runs, pr_exps = probe_lines()
    prdir, ppub, pbase, pstatus, pchk, pstate = F.run_info(PROBE_NN, pr_runs, pr_exps)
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
    u['gates'] = F.gates(ob, syms)
    ds = [s for s in ob['sections'] if s['sectname'] == '__data']
    u['data_equal'] = len(ds) == 1 and dd[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] == O.img.read(F.DATA, F.DATA_SIZE)
    c = O.mod.compare(O.img, p, {'__TEXT,__text': F.A, '__DATA,__data': F.DATA}, None, {'__TEXT,__text'})
    u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'],
                   functions=[dict(names=x['names'], section=x['section'], range=x['object_range'], image_range=x['image_range'], verdict=x['verdict'],
                                   bytes=x['byte_differences'], refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified'])) for x in c['functions']])
    u.update(F.judge(S['global_ok'] and F.original_ok(O), 'ok' if S['run_ok'] and u['cmd_status'] == ['0', '0'] else 'bad', u['gates'], u['l1'], u['data_equal']))
    S['sparclib'] = u
    S['sparclib_ok'] = u['supported'] is True and u['probe_file_equal'] and u['logs_equal_probe']
    before = json.load(open(REC939[0]))['summary']['m4_ledger']
    S['m4_ledger'] = dict(added=collections.OrderedDict((nm, 'OBJECT_MATCH' if S['sparclib_ok'] else 'not accepted') for nm in NAMES30), before_accepted=before['accepted'],
                          note='plan 935: libc 6; plan 939: the 64-bit helpers 14; plan 941: the front-range tail 30 (one object, D253)')
    S['m4_ledger']['accepted'] = (before['accepted'] + len(NAMES30)) if S['sparclib_ok'] else None
    # documents (own row and sentence only)
    prov = [l for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l]
    pr_rows = [l for l in prov if l.split('\t')[0] == OVL]
    S['provenance_ok'] = (len(pr_rows) == 1 and len(pr_rows[0].split('\t')) == 7 and pr_rows[0].split('\t')[1] == 'authored'
                          and pr_rows[0].split('\t')[5].endswith('file SHA-256 ' + OVL_SHA) and REC in pr_rows[0].split('\t')[6])
    md = open('07_kernel/MODIFICATIONS.md', encoding='utf-8').read().split('\n')
    mr = [l for l in md if '`v183.34/sparc/%s`' % REL in l]
    S['modifications_ok'] = len(mr) == 1 and mr[0].startswith('| 2026-11-23 | ') and 'plan 941 (D252, D253, D254)' in mr[0]
    S['readme_ok'] = readme_sentence_ok(open(README, encoding='utf-8').read().split('\n'), open(README_BEFORE, encoding='utf-8').read().split('\n'))
    dl = open('02_plan/DECISIONS.md', encoding='utf-8').read().split('\n')
    S['decision_ok'] = all(sum(1 for l in dl if l.startswith('| %s | 사용자 확정 |' % d)) == 1 for d in ('D252', 'D253', 'D254')) and \
        any(l.startswith('| D254 | 사용자 확정 |') and '"받아들임 진행 (Recommended)"' in l for l in dl)
    S['accepted'] = accept(S)
    here = os.path.dirname(os.path.abspath(__file__))
    files = [OVL, BASE_CMD, STAGE + '.manifest.json', STAGE_939 + '.manifest.json', GATES, GATES939, FP_BASE, REC939[0], REC940[0], PROBE_OBJ[0],
             F.cmdfile(PROBE_NN)] + list(FP941) + [os.path.join('08_build/runs/tools', RUN + '.cmd'), os.path.join(rdir, 'run.cmd'),
                                                     os.path.join(rdir, 'input.expected'), os.path.join(rdir, 'output.manifest'), README_BEFORE]
    json.dump(dict(plan=941, decisions=['D252', 'D253', 'D254'], run=RUN, stage=STAGE, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={nm: sha(os.path.join(here, nm)) for nm in ('m4_sparc_ftadopt.py', 'stage_sparc.py', 'm4_sparc_fronttail.py', 'm4_sparc_sccs.py', 'm5_sparc_vuadopt.py',
                                                                    'm5_sparc_vmimpact.py', 'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py',
                                                                    'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); 07 main tree unchanged; the 07 overlay is assembly generated from the original bytes '
                          '(D253), not recovered source; the 16-byte __data size is this file\'s choice; the link order (after strncat) is the command order only',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict({k: S[k] for k in ACCEPT_KEYS}, accepted=S['accepted'], cohort=S['cohort'],
                          sparclib=dict(cmd_status=u['cmd_status'], status=u['status'], supported=u['supported'], probe_file_equal=u['probe_file_equal'],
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
