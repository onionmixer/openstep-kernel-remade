#!/usr/bin/env python3
"""m4_sparc_usadopt.py -- plan 959 (D272, D273): the new SPARC overlay file 07_kernel/v183.34/sparc/src/machdep/sparc/unix_startup.c (the plan 958
p01 text; stage_sparc.py --plan 959).  Run m3p959-cc recompiles from m3p959-stage the 247 objects of the plan 957 run m3p957-cc (output prefix
V957__ -> V959__ only) and then the unit's -M and compile lines (the plan 958 p01 lines: the source already is src/src/machdep/sparc/unix_startup.c,
so the -M line is unchanged and the compile line differs only in its output).  The 247 objects must be file-identical to m3p957-cc with equal
status and logs (commands 0-491); the new object must be supported by the plan 949 judgement (the plan 958 FUNCS, DATA, LOCAL) and by the plan 958
data content check, and have the code of the plan 958 p01 probe object (D273: code equality; the ordered debug entries and the file identity are
reported apart); its -M output and compile stdout equal the probe's byte for byte and its stderr is empty.
SPARC only, compile only; earlier tools are used, not changed.
  python3 10_tools/reconstruction/m4_sparc_usadopt.py cmd | compare RECORD.json
"""
import sys, os, json, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vuadopt as VA
import m4_sparc_sccs as SC
import m4_sparc_mdb as MDB
import m4_sparc_mdg as MDG
import m4_sparc_ckd as CKD
import m4_sparc_ckp as CKP
import m4_sparc_md4adopt as MD4A
import m4_sparc_smadopt as SMA
from m5_sparc_vmkern import obj_symbols

RUN, STAGE = 'm3p959-cc', '08_build/runs/tools/m3p959-stage'
PREFIX = 'V959__'
BASE_RUN, BASE_PREFIX = 'm3p957-cc', 'V957__'
BASE_CMD = ('08_build/runs/tools/m3p957-cc.cmd', '2d0af7b2c34baf77da3c716a8ad303ce06e3e08688afdfd2289b40b04ddc8273')
BASE_N = (492, 247)
BASE_LAST = 'V957__S4_015__miniMonMachdep.o'
UNIT, KEY = 'unix_startup', 'S4_016'
OUTNAME = PREFIX + KEY + '__' + UNIT + '.o'
SRC = 'src/src/machdep/sparc/unix_startup.c'
REL = 'src/machdep/sparc/unix_startup.c'
OVL = '07_kernel/v183.34/sparc/' + REL
CAND = ('scratch/p958/iter/p01/unix_startup.c', 'dfb6cea48b10b6719dcf3ff5437c0e60eb476c75b7aa167fe56ade2d6be9c2de')
STAGE_957 = '08_build/runs/tools/m3p957-stage'
STAGE_957_SHA = '77051edf3d63276904d03f8e49b0ac55f1854564d6e76ee26d3d5b6efb16c0da'
STAGE_809 = '08_build/runs/tools/m3p809-stage'
STAGE_809_SHA = '59becee0e91acec5563ca4ddb682f30b220e38db2b52fb3a193c1e906814cdaa'
GATES, GATES957 = '08_build/artifacts/m3p959/gates/gates.json', '08_build/artifacts/m3p957/gates/gates.json'
FP959 = ('08_build/artifacts/m3p959/tools-pre.txt', '08_build/artifacts/m3p959/tools-post.txt')
FP_BASE = '08_build/artifacts/m4p958/p01-tools-post.txt'
REC957 = ('09_validation/reconstruction/m4-sparc-sm-adopt-20261127.json', 'b5cb01b49d4c838cd12a86800b2190905350f7c166e0ebf4236b4f2ae6f2a0c0')
REC958 = ('09_validation/reconstruction/m4-sparc-mdg-958-20261127.json', '158c68258a5732b9b00f64217fd2bf57798ecb4dca2d77b02d940181c9b65132')
PROBE_CMD = ('08_build/runs/tools/m4p958-sparc-p01.cmd', '0497946754d1c02ed545f024c51550304de382be4ff7b58451c95a393bb61240')
PROBE_RD = '08_build/runs/m4p958-sparc-p01'
PROBE_OUT = 'P958p01__L2_183__unix_startup.o'
PROBE_OBJ_SHA = 'e4ec9ea466e0029e8af87e167c8febe9d9cb3d39fe5471c9db1802810baf3f15'
KIND = 'authored'
TOOLS_REF = '08_build/runs/m3p832-cc/tools.actual'
REC = '09_validation/reconstruction/m4-sparc-us-adopt-20261203.json'
README = '07_kernel/v183.34/README.md'
README_BEFORE = 'scratch/p959/README.md.before959'
ACCEPT_KEYS = ('global_ok', 'stage_ok', 'gates_ok', 'run_ok', 'cohort_ok', 'unit_ok', 'text_ok', 'provenance_ok', 'modifications_ok', 'readme_ok', 'decision_ok')
TOK21 = tuple(SMA.TOK16) + tuple('`sparc/%s`' % SMA.REL(u) for u, k in SMA.UNITS) + ('`--plan 957`',)


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def shab(b):
    return hashlib.sha256(b).hexdigest()


# ---- pure parts (tested by test_m4_sparc_usadopt.py) ----
def adopt_pair(dep, comp, probe_out):
    """the plan 958 p01 -M/compile pair: the -M line unchanged (its source already is the adoption path), the compile output renamed only."""
    a, b = dep.split(), comp.split()
    assert a[-2:] == ['-M', SRC] and b[b.index('-c') + 1] == SRC and b[-2:] == ['-o', 'stage/' + probe_out] and probe_out == PROBE_OUT
    nb = list(b)
    nb[-1] = 'stage/' + OUTNAME
    assert [i for i in range(len(b)) if b[i] != nb[i]] == [len(b) - 1]
    return dep, ' '.join(nb)


def adopt_lines(base_text, probe):
    """the m3p959-cc RUN and EXPECT lines: the m3p957-cc lines (V957__ -> V959__) and then the plan 958 p01 pair.
    probe: (dep line, compile line, probe output name)."""
    Ls = base_text.split('\n')
    assert Ls[0].startswith('# ') and sum(1 for l in Ls if l.startswith('#')) == 1 and all(l.startswith(('RUN ', 'EXPECT ', '# ')) or l == '' for l in Ls)
    br, be = [l for l in Ls if l.startswith('RUN ')], [l for l in Ls if l.startswith('EXPECT ')]
    assert (len(br), len(be)) == BASE_N
    assert br[-1].endswith(' -o stage/' + BASE_LAST) and be[-1] == 'EXPECT ' + BASE_LAST
    r = MD4A.rename(br, BASE_PREFIX, PREFIX, sum(1 for l in br if '-o' in l.split()), 0)
    e = MD4A.rename(be, BASE_PREFIX, PREFIX, 0, len(be))
    d2, c2 = adopt_pair(*probe)
    r += [d2, c2]
    e.append('EXPECT ' + OUTNAME)
    assert len(r) == 494 and len(e) == 248 and len(set(e)) == 248
    assert sum(l.count(BASE_PREFIX) for l in r + e) == 0 and sum(l.count('P958') for l in r + e) == 0
    return r, e


def accept(S):
    return bool(all(S.get(k) is True for k in ACCEPT_KEYS))


def readme_sentence_ok(lines, before):
    if len(lines) != 61 or len(before) != 61 or lines[:45] != before[:45] or lines[46:] != before[46:] or not lines[45].startswith(before[45]):
        return False
    tail = lines[45][len(before[45]):]
    cnt = lambda s: sum(l.count(s) for l in lines)
    return (tail.startswith(' 가운데 구간의 `unix_startup`') and '`--plan 959`' in tail and cnt('`--plan 959`') == 1
            and cnt('`sparc/%s`' % REL) == 1 and '`sparc/%s`' % REL in tail and all(cnt(t) == 1 for t in TOK21))


def unit_ok(u):
    return bool(u['supported'] is True and u['data']['ok'] is True and u['code_equal_probe'] and u['dep_equal'] and u['compile_stdout_equal']
                and u['stderr_empty'])


# ---- file parts ----
def probe_lines():
    assert sha(PROBE_CMD[0]) == PROBE_CMD[1]
    L = open(PROBE_CMD[0]).read().split('\n')
    runs, exps = [l for l in L if l.startswith('RUN ')], [l for l in L if l.startswith('EXPECT ')]
    assert (runs, exps) == MDG.commands('01') and exps == ['EXPECT ' + PROBE_OUT]
    return runs[0], runs[1], PROBE_OUT


def lines_now():
    assert sha(BASE_CMD[0]) == BASE_CMD[1]
    return adopt_lines(open(BASE_CMD[0]).read(), probe_lines())


def cmd_cmd():
    runs, exps = lines_now()
    p = os.path.join('08_build/runs/tools', RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 959 (D272, D273): the plan 957 m3p957-cc lines (247 objects; output prefix renamed only) and then the plan 958 p01 lines of '
                'unix_startup (output renamed), from m3p959-stage\n')
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def cmd_compare(out):
    import macho_obj
    assert out.endswith('.json') and not os.path.exists(out), out
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    S['overlay_ok'] = sha(OVL) == sha(CAND[0]) == CAND[1] and not os.path.exists('07_kernel/v183.34/common/' + REL)
    fp = [open(x).read() for x in FP959]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP_BASE).read()
    r958 = json.load(open(REC958[0]))['summary']
    S['records_ok'] = (sha(REC957[0]) == REC957[1] and sha(REC958[0]) == REC958[1] and r958['supported'] is True
                       and r958['p01']['object'][1] == PROBE_OBJ_SHA and r958['p01']['data']['ok'] is True)
    S['probe_object_ok'] = sha(os.path.join(PROBE_RD, 'out', PROBE_OUT)) == PROBE_OBJ_SHA
    orig_data = O.img.read(MDG.DATA[0], MDG.ORIG_DATA_LEN)
    S['original_ok'] = (all(O.single(n) == a and O.extent(a) == s for n, a, s in MDG.FUNCS) and MDG.FUNCS[0][1] + MDG.FUNCS[0][2] == MDG.FUNCS[1][1]
                        and all(O.single(n) == MDG.DATA[0] + k for n, kind, sec, e, k in MDG.LOCAL)
                        and all(orig_data[k:k + len(s) + 1] == s + b'\0' for k, s in MDG.STRINGS))
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'overlay_ok', 'fingerprints_ok', 'records_ok', 'probe_object_ok', 'original_ok'))
    S['text'] = dict(overlay=[OVL, sha(OVL)], candidate=[CAND[0], sha(CAND[0])])
    S['text_ok'] = open(OVL, 'rb').read() == open(CAND[0], 'rb').read()
    # stage and gates
    m = json.load(open(STAGE + '.manifest.json'))
    b = {e[0]: e for e in json.load(open(STAGE_957 + '.manifest.json'))['files']}
    f = {e[0]: e for e in m['files']}
    S['stage'] = dict(plan=m['plan'], base=m['base'], test_stage=m['test_stage'], files=len(m['files']), replaced=len(m['replaced']), added=len(m['added']),
                      precheck=[x['check'] for x in m['precheck']], precheck_ok=len(m['precheck']) == 3 and all(x['ok'] for x in m['precheck']),
                      differ_from_957=sorted(k for k in f if k in b and f[k][2] != b[k][2]), new_paths=sorted(set(f) - set(b)), gone=sorted(set(b) - set(f)),
                      manifest_sha256=sha(STAGE + '.manifest.json'))
    S['stage_ok'] = (m['plan'] == 959 and m['base'] == STAGE_809 and m['base_manifest_sha256'] == STAGE_809_SHA == sha(STAGE_809 + '.manifest.json')
                     and m['overlays'] == ['07_kernel/v183.34/common', '07_kernel/v183.34/sparc'] and m['test_stage'] == STAGE_957
                     and m['test_stage_manifest_sha256'] == STAGE_957_SHA == sha(STAGE_957 + '.manifest.json')
                     and (len(m['replaced']), len(m['added'])) == (73, 18) and m['added'].count(REL) == 1 and S['stage']['precheck_ok']
                     and f[REL] == [REL, OVL, sha(OVL)] and S['stage']['differ_from_957'] == [] and S['stage']['new_paths'] == [REL]
                     and S['stage']['gone'] == [] and P.walk(STAGE) == {e[0]: e[2] for e in m['files']})
    g = json.load(open(GATES))
    g957 = json.load(open(GATES957))['gates']
    S['gates'] = {k: v['ok'] for k, v in g['gates'].items()}
    S['gates_ok'] = (g['plan'] == 959 and set(g['gates']) == set(g957) | {'sparc957'} and 'sparc957' not in g957 and all(v['ok'] for v in g['gates'].values()))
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
    # the 247 objects and commands 0-491 against m3p957-cc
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
    orig_names = {y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT'}
    pl = os.path.join(PROBE_RD, 'out', '_log')
    u = collections.OrderedDict(index=[n, n + 1])
    p = os.path.join(rdir, 'out', OUTNAME)
    d = open(p, 'rb').read()
    u['object'] = [p, shab(d)]
    mine_dep, mine_comp = VA.log(logd, n), VA.log(logd, n + 1)
    u['dep_equal'] = mine_dep[1] == VA.log(pl, 0)[1]
    u['compile_stdout_equal'] = mine_comp[1] == VA.log(pl, 1)[1]
    u['stderr_empty'] = mine_dep[0] == b'' and mine_comp[0] == b''
    u['cmd_status'] = [status[n][1], status[n + 1][1]] if chk['status'] else None
    ob = macho_obj.parse(d)
    u['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
    g = MDB.gates(ob, obj_symbols(ob), MDG.FUNCS, MDG.DATA, MDG.LOCAL, orig_names)
    u['gates'] = g
    ds = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__DATA', '__data')]
    u['data'] = MDG.data_check(d[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if ds else None, orig_data)
    c = O.mod.compare(O.img, p, {'__TEXT,__text': MDG.FUNCS[0][1], '__DATA,__data': MDG.DATA[0]}, None, {'__TEXT,__text'})
    u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    u['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
    u['functions'] = [dict(names=x['names'], section=x['section'], range=x['object_range'], image_range=x['image_range'], verdict=x['verdict'],
                           bytes=x['byte_differences'], refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified'])) for x in c['functions']]
    u.update(MDB.judge(S['run_ok'] and u['cmd_status'] == ['0', '0'], True, True, g, u['l1'], u['placements'], u['functions'], MDG.FUNCS, MDG.DATA, S['global_ok']))
    pd = open(os.path.join(PROBE_RD, 'out', PROBE_OUT), 'rb').read()
    pob = macho_obj.parse(pd)
    u['code_equal_probe'] = CKD.obj_view(ob, d)[0] == CKD.obj_view(pob, pd)[0]
    sa, sb = CKP.stab_list(ob), CKP.stab_list(pob)
    u['stabs'] = [len(sa), len(sb)]
    u['stab_differences'] = [[list(x), list(y)] for x, y in zip(sa, sb) if x != y][:10]
    u['file_equal_probe'] = d == pd
    u['ok'] = unit_ok(u)
    S['unit'] = u
    S['unit_ok'] = u['ok']
    before = json.load(open(REC957[0]))['summary']['m4_ledger']
    added = [nm for nm, a, s_ in MDG.FUNCS]
    S['m4_ledger'] = dict(added=collections.OrderedDict((nm, 'OBJECT_MATCH' if S['unit_ok'] else 'not accepted') for nm in added), before_accepted=before['accepted'],
                          note=before['note'] + '; plan 959: unix_startup 2 (D272, D273)')
    S['m4_ledger']['accepted'] = (before['accepted'] + len(added)) if S['unit_ok'] else None
    # documents
    prov = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l]
    pr = [r for r in prov if r[0] == OVL]
    S['provenance_ok'] = (len(pr) == 1 and len(pr[0]) == 7 and pr[0][1] == KIND and pr[0][5].endswith('file SHA-256 ' + sha(OVL))
                          and pr[0][6].split('; ') == [REC958[0], REC])
    md = [l for l in open('07_kernel/MODIFICATIONS.md', encoding='utf-8').read().split('\n') if '`v183.34/sparc/%s`' % REL in l]
    S['modifications_ok'] = len(md) == 1 and md[0].startswith('| 2026-12-03 | ') and 'plan 959 (D272, D273)' in md[0]
    S['readme_ok'] = readme_sentence_ok(open(README, encoding='utf-8').read().split('\n'), open(README_BEFORE, encoding='utf-8').read().split('\n'))
    dl = open('02_plan/DECISIONS.md', encoding='utf-8').read().split('\n')
    S['decision_ok'] = all(sum(1 for l in dl if l.startswith('| %s | 사용자 확정 |' % x)) == 1 for x in ('D272', 'D273')) and \
        any(l.startswith('| D273 | 사용자 확정 |') and '"같은 자리에 받아들임 (Recommended)"' in l for l in dl)
    S['accepted'] = accept(S)
    here = os.path.dirname(os.path.abspath(__file__))
    files = [OVL, CAND[0], BASE_CMD[0], STAGE + '.manifest.json', STAGE_957 + '.manifest.json', GATES, GATES957, REC957[0], REC958[0], PROBE_CMD[0], FP_BASE,
             os.path.join(PROBE_RD, 'out', PROBE_OUT)] + list(FP959) + \
        [os.path.join('08_build/runs/tools', RUN + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'input.expected'), os.path.join(rdir, 'output.manifest'), README_BEFORE]
    json.dump(dict(plan=959, decisions=['D272', 'D273'], run=RUN, stage=STAGE, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={nm: sha(os.path.join(here, nm)) for nm in ('m4_sparc_usadopt.py', 'stage_sparc.py', 'm4_sparc_mdg.py', 'm4_sparc_smadopt.py', 'm4_sparc_ckadopt.py',
                                                                    'm4_sparc_md4adopt.py', 'm4_sparc_ckp.py', 'm4_sparc_ckd.py', 'm4_sparc_mdb.py', 'm4_sparc_mdc.py',
                                                                    'm4_sparc_sccs.py', 'm5_sparc_vuadopt.py', 'm5_sparc_vmimpact.py', 'm5_sparc_vmkern.py', 'm5_sparc_vmunix.py',
                                                                    'm3_sparc_wide.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); 07 main tree unchanged; one new SPARC overlay file (project-authored: startup_early '
                          'written from the original bytes, startup the 07 x86 body adjusted to them); the unit boundary is the plan 944 M2 key row; the '
                          'original __data interval is 224 B and the object __data 223 B (the last original byte, zero, uncovered and reported); the link '
                          'order is left to the link',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict({k: S[k] for k in ACCEPT_KEYS}, accepted=S['accepted'], cohort=S['cohort'],
                          unit=dict(status=u['status'], ok=u['ok'], code_equal_probe=u['code_equal_probe'], file_equal_probe=u['file_equal_probe'],
                                    stabs=u['stabs'], dep_equal=u['dep_equal'], compile_stdout_equal=u['compile_stdout_equal'], data=u['data']),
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
