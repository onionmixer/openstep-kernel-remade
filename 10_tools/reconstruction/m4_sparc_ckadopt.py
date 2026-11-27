#!/usr/bin/env python3
"""m4_sparc_ckadopt.py -- plan 953 (D265, D266, D267): the same-path SPARC overlay 07_kernel/v183.34/sparc/src/machdep/i386/in_cksum.c (the plan
951 variant v10 with two comment lines changed; stage_sparc.py --plan 953).  Run m3p953-cc recompiles from m3p953-stage the 242 objects of the plan
950 run m3p950-cc (output prefix V950__ -> V953__ only) and then in_cksum's -M and compile lines (the plan 952 lines, output renamed only).  The 242
objects must be file-identical to m3p950-cc with equal status and logs (commands 0-481); the new object must be supported by the plan 949
judgement (__data pinned) and have the code of the plan 952 probe object (D267: code equality; the ordered debug entries and the file identity are
reported apart), with logs equal to plan 952 and empty stderr.  SPARC only, compile only; earlier tools are used, not changed (the plan 952 tool's
file checks are not called: they assert that no in_cksum overlay exists).
  python3 10_tools/reconstruction/m4_sparc_ckadopt.py cmd | compare RECORD.json
"""
import sys, os, json, hashlib, collections, re

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vuadopt as VA
import m5_sparc_vmimpact as VI
import m4_sparc_sccs as SC
import m4_sparc_mdb as MDB
import m4_sparc_ckd as CKD
import m4_sparc_ckp as CKP
import m4_sparc_md4adopt as MD4A
from m5_sparc_vmkern import obj_symbols

RUN, STAGE = 'm3p953-cc', '08_build/runs/tools/m3p953-stage'
PREFIX = 'V953__'
BASE_RUN, BASE_PREFIX = 'm3p950-cc', 'V950__'
BASE_CMD = ('08_build/runs/tools/m3p950-cc.cmd', 'f5a7ebe65fb0e06929f1804040c2ba410ca7cf782da56bb539aced8aa5073d52')
BASE_N = (482, 242)
UNIT, KEY = 'in_cksum', 'S4_011'
OUTNAME = PREFIX + KEY + '__' + UNIT + '.o'
STAGE_950 = '08_build/runs/tools/m3p950-stage'
STAGE_950_SHA = '0d9a72c9ec890930e18c40582d0aeec63a0a480118a0211f8f8946f7ba909925'
STAGE_809 = '08_build/runs/tools/m3p809-stage'
STAGE_809_SHA = '59becee0e91acec5563ca4ddb682f30b220e38db2b52fb3a193c1e906814cdaa'
GATES, GATES950 = '08_build/artifacts/m3p953/gates/gates.json', '08_build/artifacts/m3p950/gates/gates.json'
FP953 = ('08_build/artifacts/m3p953/tools-pre.txt', '08_build/artifacts/m3p953/tools-post.txt')
FP_BASE = '08_build/artifacts/m4p952/tools-post.txt'
REC950 = ('09_validation/reconstruction/m4-sparc-md4-adopt-20261127.json', '4f22862b7d330136561af9200b5034cba8774474ed0457aad5fb3f760b9003cd')
REC951 = ('09_validation/reconstruction/m4-sparc-ckd-951-20261127.json', '8673346ac07d6e123d68ab5b71b867de1dac2fbda6c172e3ac8191fa9432a770')
REC952 = ('09_validation/reconstruction/m4-sparc-ckp-952-20261127.json', '6670740161b5e4ce2b52e215d08151d783204e32461e57a04046e74f7321b93d')
PROBE_CMD = ('08_build/runs/tools/m4p952-sparc.cmd', '861f8d8cd5369dcfd58f57991a0b13197c777ede1c82183a3e0adf785ae42213')
PROBE_RD = '08_build/runs/m4p952-sparc'
PROBE_OBJ = ('08_build/runs/m4p952-sparc/out/P952__L2_177__in_cksum.o', '159a14479a7ac6fe7194be88d17e1b106c0e3baf691e7cc6ad2a5eded0572332')
PROBE_OUT = 'P952__L2_177__in_cksum.o'
CAND = ('scratch/p953/in_cksum.c', '5e47fd3c9d11522e736e2ca041c1eb1c99d5e0f0da48cd96a939bb24deb89182')
V10 = ('scratch/p951/iter/v10/in_cksum.c', 'f227452eb5403e0bdb9c1c3b5db9db32a4bf0bb6543def125433e8f802d229d6')
REL = 'src/machdep/i386/in_cksum.c'
OVL = '07_kernel/v183.34/sparc/' + REL
TOOLS_REF = '08_build/runs/m3p832-cc/tools.actual'
REC = '09_validation/reconstruction/m4-sparc-ck-adopt-20261127.json'
README = '07_kernel/v183.34/README.md'
README_BEFORE = 'scratch/p953/README.md.before953'
ACCEPT_KEYS = ('global_ok', 'stage_ok', 'gates_ok', 'run_ok', 'cohort_ok', 'unit_ok', 'text_ok', 'provenance_ok', 'modifications_ok', 'readme_ok', 'decision_ok')
TOK14 = tuple(MD4A.TOK9) + tuple('`sparc/%s`' % MD4A.REL(u) for u, k in MD4A.UNITS) + ('`--plan 950`',)


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def shab(b):
    return hashlib.sha256(b).hexdigest()


# ---- pure parts (tested by test_m4_sparc_ckadopt.py) ----
def adopt_lines(base_text, dep, comp):
    """the m3p953-cc RUN and EXPECT lines: the m3p950-cc lines (V950__ -> V953__) and then the plan 952 -M and compile lines of in_cksum (output
    renamed to V953__S4_011__in_cksum.o) and its EXPECT at the end, after cons."""
    Ls = base_text.split('\n')
    assert Ls[0].startswith('# ') and sum(1 for l in Ls if l.startswith('#')) == 1 and all(l.startswith(('RUN ', 'EXPECT ', '# ')) or l == '' for l in Ls)
    br, be = [l for l in Ls if l.startswith('RUN ')], [l for l in Ls if l.startswith('EXPECT ')]
    assert (len(br), len(be)) == BASE_N
    assert br[-1].endswith(' -o stage/V950__S4_010__cons.o') and be[-1] == 'EXPECT V950__S4_010__cons.o'
    r = MD4A.rename(br, BASE_PREFIX, PREFIX, sum(1 for l in br if '-o' in l.split()), 0)
    e = MD4A.rename(be, BASE_PREFIX, PREFIX, 0, len(be))
    assert dep.endswith(' -M src/' + REL) and comp.endswith(' -o stage/' + PROBE_OUT) and (' -c src/%s ' % REL) in comp
    c = comp[:-len(PROBE_OUT)] + OUTNAME
    assert c.split()[:-1] == comp.split()[:-1] and c.count(OUTNAME) == 1
    r += [dep, c]
    e.append('EXPECT ' + OUTNAME)
    assert len(r) == 484 and len(e) == 243 and len(set(e)) == 243
    assert sum(l.count(BASE_PREFIX) for l in r + e) == 0 and sum(l.count('P952') for l in r + e) == 0
    return r, e


def comment_only(a, b):
    """b = a with only comment text changed inside lines: the same line count; every differing line differs only inside /* */ (the part before
    '/*' equal, or the line wholly inside the file head comment block)."""
    A, B = a.split('\n'), b.split('\n')
    if len(A) != len(B):
        return None
    diff = [i for i in range(len(A)) if A[i] != B[i]]
    head_end = A.index(' */') if ' */' in A else -1
    for i in diff:
        if 0 < i < head_end and A[i].startswith(' * ') and B[i].startswith(' * '):
            continue
        if '/*' in A[i] and '/*' in B[i] and A[i].split('/*')[0] == B[i].split('/*')[0] and A[i].rstrip().endswith('*/') and B[i].rstrip().endswith('*/') \
                and A[i].count('/*') == B[i].count('/*') == 1:
            continue
        return None
    strip = lambda s: re.sub(r'/\*.*?\*/', '', s, flags=re.S)
    return diff if strip(a) == strip(b) else None


def accept(S):
    return bool(all(S.get(k) is True for k in ACCEPT_KEYS))


def readme_sentence_ok(lines, before):
    """61 split entries; line 46 = its plan 953 backup line followed by the plan 953 sentence; the other lines unchanged; the 14 earlier tokens still
    once; the new overlay path and --plan 953 once."""
    if len(lines) != 61 or len(before) != 61 or lines[:45] != before[:45] or lines[46:] != before[46:] or not lines[45].startswith(before[45]):
        return False
    tail = lines[45][len(before[45]):]
    cnt = lambda s: sum(l.count(s) for l in lines)
    return (tail.startswith(' 같은 가운데 구간의 `in_cksum`') and '`--plan 953`' in tail and cnt('`--plan 953`') == 1
            and cnt('`sparc/%s`' % REL) == 1 and all(cnt(t) == 1 for t in TOK14))


# ---- file parts ----
def probe_lines():
    assert sha(PROBE_CMD[0]) == PROBE_CMD[1]
    L = open(PROBE_CMD[0]).read().split('\n')
    runs, exps = [l for l in L if l.startswith('RUN ')], [l for l in L if l.startswith('EXPECT ')]
    assert (runs, exps) == CKP.probe_lines(open(CKP.P07_CMD[0]).read()) and len(runs) == 2
    return runs[0], runs[1]


def lines_now():
    assert sha(BASE_CMD[0]) == BASE_CMD[1]
    dep, comp = probe_lines()
    return adopt_lines(open(BASE_CMD[0]).read(), dep, comp)


def cmd_cmd():
    runs, exps = lines_now()
    p = os.path.join('08_build/runs/tools', RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 953 (D265-D267): the plan 950 m3p950-cc lines (242 objects; output prefix renamed only) and then the plan 952 lines of in_cksum '
                '(output renamed only), from m3p953-stage\n')
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def cmd_compare(out):
    import macho_obj
    assert out.endswith('.json') and not os.path.exists(out), out
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    S['overlay_ok'] = (sha(OVL) == CAND[1] == sha(CAND[0]) and not os.path.exists('07_kernel/v183.34/common/' + REL))
    fp = [open(x).read() for x in FP953]
    r952 = json.load(open(REC952[0]))
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP_BASE).read() and sha(FP_BASE) == r952['inputs'][FP_BASE]
    S['records_ok'] = (sha(REC950[0]) == REC950[1] and sha(REC951[0]) == REC951[1] and sha(REC952[0]) == REC952[1]
                       and r952['summary']['in_cksum']['supported_here'] is True and r952['summary']['in_cksum']['object'][1] == PROBE_OBJ[1]
                       and json.load(open(REC951[0]))['summary']['supported'] == ['v09', 'v10', 'v11', 'v12'])
    S['probe_object_ok'] = sha(PROBE_OBJ[0]) == PROBE_OBJ[1]
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'overlay_ok', 'fingerprints_ok', 'records_ok', 'probe_object_ok'))
    # the 07 text
    S['text'] = dict(candidate=list(CAND), v10=list(V10), v10_sha_ok=sha(V10[0]) == V10[1],
                     comment_only_lines=comment_only(open(V10[0]).read(), open(OVL).read()))
    S['text_ok'] = S['text']['v10_sha_ok'] and S['text']['comment_only_lines'] == [1, 43]
    # stage and gates
    m = json.load(open(STAGE + '.manifest.json'))
    b = {e[0]: e for e in json.load(open(STAGE_950 + '.manifest.json'))['files']}
    f = {e[0]: e for e in m['files']}
    S['stage'] = dict(plan=m['plan'], base=m['base'], test_stage=m['test_stage'], files=len(m['files']), replaced=len(m['replaced']), added=len(m['added']),
                      precheck=[x['check'] for x in m['precheck']], precheck_ok=len(m['precheck']) == 2 and all(x['ok'] for x in m['precheck']),
                      differ_from_950=sorted(k for k in f if k in b and f[k][2] != b[k][2]), new_paths=sorted(set(f) - set(b)), gone=sorted(set(b) - set(f)),
                      manifest_sha256=sha(STAGE + '.manifest.json'))
    S['stage_ok'] = (m['plan'] == 953 and m['base'] == STAGE_809 and m['base_manifest_sha256'] == STAGE_809_SHA == sha(STAGE_809 + '.manifest.json')
                     and m['overlays'] == ['07_kernel/v183.34/common', '07_kernel/v183.34/sparc'] and m['test_stage'] == STAGE_950
                     and m['test_stage_manifest_sha256'] == STAGE_950_SHA == sha(STAGE_950 + '.manifest.json')
                     and (len(m['replaced']), len(m['added'])) == (73, 13) and m['replaced'].count(REL) == 1 and S['stage']['precheck_ok']
                     and f[REL] == [REL, OVL, CAND[1]] and S['stage']['differ_from_950'] == [REL] and S['stage']['new_paths'] == [] and S['stage']['gone'] == []
                     and P.walk(STAGE) == {e[0]: e[2] for e in m['files']})
    g = json.load(open(GATES))
    g950 = json.load(open(GATES950))['gates']
    S['gates'] = {k: v['ok'] for k, v in g['gates'].items()}
    S['gates_ok'] = (g['plan'] == 953 and set(g['gates']) == set(g950) | {'sparc950'} and 'sparc950' not in g950 and all(v['ok'] for v in g['gates'].values()))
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
    # the 242 objects and commands 0-481 against m3p950-cc
    bdir = os.path.join('08_build/runs', BASE_RUN)
    bnames = [l.split()[1] for l in open(BASE_CMD[0]).read().split('\n') if l.startswith('EXPECT ')]
    keys = [x[len(PREFIX):] for x in names[:-1]]
    S['cohort_keys_ok'] = keys == [x[len(BASE_PREFIX):] for x in bnames] and len(keys) == 242 and names[-1] == OUTNAME
    rows = [dict(key=k, base_equal=sha(os.path.join(rdir, 'out', PREFIX + k)) == sha(os.path.join(bdir, 'out', bn))) for k, bn in zip(keys, bnames)]
    bst = [l.split() for l in open(os.path.join(bdir, 'out', '_log', 'status')).read().splitlines()]
    n = BASE_N[0]
    S['cohort'] = dict(objects=len(rows), file_identical=sum(r['base_equal'] for r in rows), not_identical=sorted(r['key'] for r in rows if not r['base_equal']),
                       logs_differ=[k for k in range(n) if VA.log(os.path.join(bdir, 'out', '_log'), k) != VA.log(logd, k)],
                       shared_status_equal=len(bst) == n and status[:n] == bst)
    S['cohort_ok'] = (S['cohort_keys_ok'] and S['run_ok'] and S['cohort']['objects'] == 242 and not S['cohort']['not_identical']
                      and not S['cohort']['logs_differ'] and S['cohort']['shared_status_equal'])
    # the unit
    orig_names = {y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT'}
    funcs = [fx for u, k, fx in MDB.UNITS if u == UNIT][0]
    u = collections.OrderedDict(index=[n, n + 1])
    p = os.path.join(rdir, 'out', OUTNAME)
    d = open(p, 'rb').read()
    u['object'] = [p, shab(d)]
    pl = os.path.join(PROBE_RD, 'out', '_log')
    u['logs_equal_probe'] = VA.log(logd, n) == VA.log(pl, 0) and VA.log(logd, n + 1) == VA.log(pl, 1)
    u['stderr_empty'] = VA.log(logd, n)[0] == b'' and VA.log(logd, n + 1)[0] == b''
    u['cmd_status'] = [status[n][1], status[n + 1][1]] if chk['status'] else None
    ob = macho_obj.parse(d)
    g = MDB.gates(ob, obj_symbols(ob), funcs, MDB.DATA[UNIT], MDB.LOCAL[UNIT], orig_names)
    u['gates'] = g
    c = O.mod.compare(O.img, p, {'__TEXT,__text': funcs[0][1], '__DATA,__data': MDB.DATA[UNIT][0]}, None, {'__TEXT,__text'})
    u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    u['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
    u['functions'] = [dict(names=x['names'], section=x['section'], range=x['object_range'], image_range=x['image_range'], verdict=x['verdict'],
                           bytes=x['byte_differences'], refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified'])) for x in c['functions']]
    u.update(MDB.judge(S['run_ok'] and u['cmd_status'] == ['0', '0'], True, True, g, u['l1'], u['placements'], u['functions'], funcs, MDB.DATA[UNIT], S['global_ok']))
    pd = open(PROBE_OBJ[0], 'rb').read()
    pob = macho_obj.parse(pd)
    u['code_equal_probe'] = CKD.obj_view(ob, d)[0] == CKD.obj_view(pob, pd)[0]
    sa, sb = CKP.stab_list(ob), CKP.stab_list(pob)
    u['stabs'] = [len(sa), len(sb)]
    u['stabs_equal_probe'] = sa == sb
    u['stab_differences'] = [[list(x), list(y)] for x, y in zip(sa, sb) if x != y][:10]
    u['file_equal_probe'] = d == pd
    u['ok'] = u['supported'] is True and u['code_equal_probe'] and u['logs_equal_probe'] and u['stderr_empty']
    S['in_cksum'] = u
    S['unit_ok'] = u['ok'] is True
    before = json.load(open(REC950[0]))['summary']['m4_ledger']
    added = [nm for nm, a, s in funcs]
    S['m4_ledger'] = dict(added=collections.OrderedDict((nm, 'OBJECT_MATCH' if S['unit_ok'] else 'not accepted') for nm in added), before_accepted=before['accepted'],
                          note=before['note'] + '; plan 953: in_cksum 1 (D265-D267)')
    S['m4_ledger']['accepted'] = (before['accepted'] + len(added)) if S['unit_ok'] else None
    # documents
    prov = [l for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l]
    pr = [l for l in prov if l.split('\t')[0] == OVL]
    S['provenance_ok'] = (len(pr) == 1 and len(pr[0].split('\t')) == 7 and pr[0].split('\t')[1] == 'authored' and pr[0].split('\t')[5].endswith('file SHA-256 ' + CAND[1])
                          and pr[0].split('\t')[6].split('; ') == [REC951[0], REC952[0], REC])
    md = [l for l in open('07_kernel/MODIFICATIONS.md', encoding='utf-8').read().split('\n') if '`v183.34/sparc/%s`' % REL in l]
    S['modifications_ok'] = len(md) == 1 and md[0].startswith('| 2026-11-27 | ') and 'plan 953 (D265, D266, D267)' in md[0]
    S['readme_ok'] = readme_sentence_ok(open(README, encoding='utf-8').read().split('\n'), open(README_BEFORE, encoding='utf-8').read().split('\n'))
    dl = open('02_plan/DECISIONS.md', encoding='utf-8').read().split('\n')
    S['decision_ok'] = all(sum(1 for l in dl if l.startswith('| %s | 사용자 확정 |' % x)) == 1 for x in ('D265', 'D266', 'D267')) and \
        any(l.startswith('| D267 | 사용자 확정 |') and '"주석을 고쳐 받아들임"' in l for l in dl)
    S['accepted'] = accept(S)
    here = os.path.dirname(os.path.abspath(__file__))
    files = [OVL, CAND[0], V10[0], BASE_CMD[0], STAGE + '.manifest.json', STAGE_950 + '.manifest.json', GATES, GATES950, REC950[0], REC951[0], REC952[0],
             PROBE_OBJ[0], PROBE_CMD[0], FP_BASE] + list(FP953) + [os.path.join('08_build/runs/tools', RUN + '.cmd'), os.path.join(rdir, 'run.cmd'),
                                                                   os.path.join(rdir, 'input.expected'), os.path.join(rdir, 'output.manifest'), README_BEFORE]
    json.dump(dict(plan=953, decisions=['D265', 'D266', 'D267'], run=RUN, stage=STAGE, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={nm: sha(os.path.join(here, nm)) for nm in ('m4_sparc_ckadopt.py', 'stage_sparc.py', 'm4_sparc_md4adopt.py', 'm4_sparc_ckp.py', 'm4_sparc_ckd.py',
                                                                    'm4_sparc_mdb.py', 'm4_sparc_mdc.py', 'm4_sparc_sccs.py', 'm5_sparc_vuadopt.py', 'm5_sparc_vmimpact.py',
                                                                    'm5_sparc_vmkern.py', 'm5_sparc_vmunix.py', 'm3_sparc_wide.py', 'm5_sparc_probe.py', 'l1_sparc.py',
                                                                    'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); 07 main tree unchanged; one same-path SPARC overlay of the x86 07 file, written from the '
                          'original bytes; the unit boundary is the plan 944 M2 key row; the link order is left to the link',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict({k: S[k] for k in ACCEPT_KEYS}, accepted=S['accepted'], cohort=S['cohort'],
                          unit=dict(status=u['status'], ok=u['ok'], code_equal_probe=u['code_equal_probe'], stabs_equal_probe=u['stabs_equal_probe'],
                                    file_equal_probe=u['file_equal_probe'], cmd_status=u['cmd_status']),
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
