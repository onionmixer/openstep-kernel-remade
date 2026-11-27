#!/usr/bin/env python3
"""m4_sparc_smadopt.py -- plan 957 (D270, D271): four new SPARC overlay files 07_kernel/v183.34/sparc/src/machdep/sparc/{next_table,next_exception,
APM,miniMonMachdep}.c (the plan 956 p01 texts; stage_sparc.py --plan 957).  Run m3p957-cc recompiles from m3p957-stage the 243 objects of the plan
953 run m3p953-cc (output prefix V953__ -> V957__ only) and then the four units' -M and compile lines (the plan 956 p01 lines with the source moved
to src/src/machdep/sparc/<unit>.c and the output renamed).  The 243 objects must be file-identical to m3p953-cc with equal status and logs
(commands 0-483); each new object must be supported by the plan 949 judgement (the plan 956 unit data: miniMonMachdep's __data pinned and its
string) and have the code of its plan 956 p01 probe object (D271: code equality; the ordered debug entries and the file identity are reported
apart); its -M output equals the probe's with only the source path token moved, its compile stdout equals the probe's and stderr is empty.
SPARC only, compile only; earlier tools are used, not changed.
  python3 10_tools/reconstruction/m4_sparc_smadopt.py cmd | compare RECORD.json
"""
import sys, os, json, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vuadopt as VA
import m4_sparc_sccs as SC
import m4_sparc_mdb as MDB
import m4_sparc_mdf as MDF
import m4_sparc_ckd as CKD
import m4_sparc_ckp as CKP
import m4_sparc_ckadopt as CKA
import m4_sparc_md4adopt as MD4A
from m5_sparc_vmkern import obj_symbols

RUN, STAGE = 'm3p957-cc', '08_build/runs/tools/m3p957-stage'
PREFIX = 'V957__'
BASE_RUN, BASE_PREFIX = 'm3p953-cc', 'V953__'
BASE_CMD = ('08_build/runs/tools/m3p953-cc.cmd', '31ac9bed05e7cec3f8ccc4f5e13de9b832cdb14ce23678f912b106330a9b0b6a')
BASE_N = (484, 243)
UNITS = [('next_table', 'S4_012'), ('next_exception', 'S4_013'), ('APM', 'S4_014'), ('miniMonMachdep', 'S4_015')]
OUTNAME = lambda unit, key: PREFIX + key + '__' + unit + '.o'
OLD_SRC = lambda unit: 'src/src/machdep/m68k/%s.c' % unit
NEW_SRC = lambda unit: 'src/src/machdep/sparc/%s.c' % unit
REL = lambda unit: 'src/machdep/sparc/%s.c' % unit
OVL = lambda unit: '07_kernel/v183.34/sparc/' + REL(unit)
CAND = lambda unit: 'scratch/p956/iter/p01/%s.c' % unit
CAND_SHA = {'next_table': '726ec30d', 'next_exception': '1c83509b', 'APM': 'b7ebc9b3', 'miniMonMachdep': '582e2d36'}
STAGE_953 = '08_build/runs/tools/m3p953-stage'
STAGE_953_SHA = '8e36817ad80ef0f858fdf7e33f6a26fffe2eed80d005e015ba30d099b738c8db'
STAGE_809 = '08_build/runs/tools/m3p809-stage'
STAGE_809_SHA = '59becee0e91acec5563ca4ddb682f30b220e38db2b52fb3a193c1e906814cdaa'
GATES, GATES953 = '08_build/artifacts/m3p957/gates/gates.json', '08_build/artifacts/m3p953/gates/gates.json'
FP957 = ('08_build/artifacts/m3p957/tools-pre.txt', '08_build/artifacts/m3p957/tools-post.txt')
FP_BASE = '08_build/artifacts/m4p956/p01-tools-post.txt'
REC953 = ('09_validation/reconstruction/m4-sparc-ck-adopt-20261127.json', 'c19fefeecd317122d416526094c9735cf6f7c7a6c563fb35cfa3c97fe64b16a8')
REC956 = ('09_validation/reconstruction/m4-sparc-mdf-956-20261127.json', 'dbf119589a928cbff2c64e7e10e4d4c9c3449e58c68863668ae10da72bad84a5')
PROBE_CMD = ('08_build/runs/tools/m4p956-sparc-p01.cmd', 'e1fd545fb09b8eaea4bc033121dd26cee5e0c57aebadf6fa15d4dd2e182d2a9a')
PROBE_RD = '08_build/runs/m4p956-sparc-p01'
PROBE_OBJ_SHA = {'next_table': '9e3b2f9361db7e827f163f31ff30b42f1297841de60e2a859c82cc1ecc366a58',
                 'next_exception': '0b8cf0eb5c350e8d96087a5bb92a3f5460cbc50552b19241c9b97b48ca6d2516',
                 'APM': '562d3de759026b90a099db091ab0480feadf7b1b9e637ca6f8a6e8c341600c34',
                 'miniMonMachdep': 'ae009e3026d25bcaf784f33f7d7ea1d80cedbe140fb09227833849c6429dd11d'}
KINDS = {'next_table': 'authored', 'next_exception': 'nextmach', 'APM': 'darwin01', 'miniMonMachdep': 'darwin01'}
TOOLS_REF = '08_build/runs/m3p832-cc/tools.actual'
REC = '09_validation/reconstruction/m4-sparc-sm-adopt-20261127.json'
README = '07_kernel/v183.34/README.md'
README_BEFORE = 'scratch/p957/README.md.before957'
ACCEPT_KEYS = ('global_ok', 'stage_ok', 'gates_ok', 'run_ok', 'cohort_ok', 'units_ok', 'text_ok', 'provenance_ok', 'modifications_ok', 'readme_ok', 'decision_ok')
TOK16 = tuple(CKA.TOK14) + ('`sparc/%s`' % CKA.REL, '`--plan 953`')


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def shab(b):
    return hashlib.sha256(b).hexdigest()


# ---- pure parts (tested by test_m4_sparc_smadopt.py) ----
def move_pair(dep, comp, unit, key, probe_out):
    """a plan 956 p01 -M/compile pair with the source moved to src/src/machdep/sparc/<unit>.c (both lines) and the output renamed."""
    a, b = dep.split(), comp.split()
    assert a[-2:] == ['-M', OLD_SRC(unit)] and b[b.index('-c') + 1] == OLD_SRC(unit) and b[-2:] == ['-o', 'stage/' + probe_out] and probe_out.startswith('P956p01__')
    na = a[:-1] + [NEW_SRC(unit)]
    nb = list(b)
    nb[nb.index('-c') + 1] = NEW_SRC(unit)
    nb[-1] = 'stage/' + OUTNAME(unit, key)
    assert [i for i in range(len(a)) if a[i] != na[i]] == [len(a) - 1]
    assert [i for i in range(len(b)) if b[i] != nb[i]] == [b.index('-c') + 1, len(b) - 1]
    return ' '.join(na), ' '.join(nb)


def adopt_lines(base_text, probe):
    """the m3p957-cc RUN and EXPECT lines: the m3p953-cc lines (V953__ -> V957__) and then per unit the moved plan 956 p01 pair.
    probe: {unit: (dep line, compile line, probe output name)}."""
    Ls = base_text.split('\n')
    assert Ls[0].startswith('# ') and sum(1 for l in Ls if l.startswith('#')) == 1 and all(l.startswith(('RUN ', 'EXPECT ', '# ')) or l == '' for l in Ls)
    br, be = [l for l in Ls if l.startswith('RUN ')], [l for l in Ls if l.startswith('EXPECT ')]
    assert (len(br), len(be)) == BASE_N
    assert br[-1].endswith(' -o stage/V953__S4_011__in_cksum.o') and be[-1] == 'EXPECT V953__S4_011__in_cksum.o'
    r = MD4A.rename(br, BASE_PREFIX, PREFIX, sum(1 for l in br if '-o' in l.split()), 0)
    e = MD4A.rename(be, BASE_PREFIX, PREFIX, 0, len(be))
    for unit, key in UNITS:
        dep, comp, pout = probe[unit]
        d2, c2 = move_pair(dep, comp, unit, key, pout)
        r += [d2, c2]
        e.append('EXPECT ' + OUTNAME(unit, key))
    assert len(r) == 492 and len(e) == 247 and len(set(e)) == 247
    assert sum(l.count(BASE_PREFIX) for l in r + e) == 0 and sum(l.count('P956') for l in r + e) == 0 and sum(l.count('machdep/m68k/') for l in r[-8:]) == 0
    return r, e


def dep_tokens(text, old, new):
    """a -M output as tokens (continuations removed) with the one source token old replaced by new."""
    t = [x for x in text.split() if x != '\\']
    assert t.count(old) == 1, (old, t[:3])
    return [new if x == old else x for x in t]


def accept(S):
    return bool(all(S.get(k) is True for k in ACCEPT_KEYS))


def readme_sentence_ok(lines, before):
    if len(lines) != 61 or len(before) != 61 or lines[:45] != before[:45] or lines[46:] != before[46:] or not lines[45].startswith(before[45]):
        return False
    tail = lines[45][len(before[45]):]
    cnt = lambda s: sum(l.count(s) for l in lines)
    return (tail.startswith(' 가운데 구간의 작은 넷 `next_table`') and '`--plan 957`' in tail and cnt('`--plan 957`') == 1
            and all(cnt('`sparc/%s`' % REL(u)) == 1 for u, k in UNITS) and all(cnt(t) == 1 for t in TOK16))


# ---- file parts ----
def probe_lines():
    assert sha(PROBE_CMD[0]) == PROBE_CMD[1]
    L = open(PROBE_CMD[0]).read().split('\n')
    runs, exps = [l for l in L if l.startswith('RUN ')], [l for l in L if l.startswith('EXPECT ')]
    assert (runs, exps) == MDF.commands('01')
    order = [u for u, s, x, h, f in MDF.UNITS]
    assert order == [u for u, k in UNITS]
    return {u: (runs[2 * j], runs[2 * j + 1], exps[j].split()[1], 2 * j) for j, u in enumerate(order)}


def lines_now():
    assert sha(BASE_CMD[0]) == BASE_CMD[1]
    pr = probe_lines()
    return adopt_lines(open(BASE_CMD[0]).read(), {u: v[:3] for u, v in pr.items()})


def cmd_cmd():
    runs, exps = lines_now()
    p = os.path.join('08_build/runs/tools', RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 957 (D270, D271): the plan 953 m3p953-cc lines (243 objects; output prefix renamed only) and then the plan 956 p01 lines of next_table, '
                'next_exception, APM and miniMonMachdep (source moved to src/machdep/sparc, output renamed), from m3p957-stage\n')
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def cmd_compare(out):
    import macho_obj
    assert out.endswith('.json') and not os.path.exists(out), out
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    S['overlay_ok'] = all(sha(OVL(u)) == sha(CAND(u)) and sha(CAND(u)).startswith(CAND_SHA[u]) and not os.path.exists('07_kernel/v183.34/common/' + REL(u)) for u, k in UNITS)
    fp = [open(x).read() for x in FP957]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP_BASE).read()
    r956 = json.load(open(REC956[0]))
    S['records_ok'] = (sha(REC953[0]) == REC953[1] and sha(REC956[0]) == REC956[1] and r956['summary']['supported'] == [u for u, k in UNITS]
                       and all(r956['summary']['p01']['units'][u]['object'][1] == PROBE_OBJ_SHA[u] for u, k in UNITS))
    pr = probe_lines()
    S['probe_objects_ok'] = all(sha(os.path.join(PROBE_RD, 'out', pr[u][2])) == PROBE_OBJ_SHA[u] for u, k in UNITS)
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'overlay_ok', 'fingerprints_ok', 'records_ok', 'probe_objects_ok'))
    S['text'] = {u: dict(overlay=[OVL(u), sha(OVL(u))], candidate=[CAND(u), sha(CAND(u))]) for u, k in UNITS}
    S['text_ok'] = all(open(OVL(u), 'rb').read() == open(CAND(u), 'rb').read() for u, k in UNITS)
    # stage and gates
    m = json.load(open(STAGE + '.manifest.json'))
    b = {e[0]: e for e in json.load(open(STAGE_953 + '.manifest.json'))['files']}
    f = {e[0]: e for e in m['files']}
    want_new = sorted(REL(u) for u, k in UNITS)
    S['stage'] = dict(plan=m['plan'], base=m['base'], test_stage=m['test_stage'], files=len(m['files']), replaced=len(m['replaced']), added=len(m['added']),
                      precheck=[x['check'] for x in m['precheck']], precheck_ok=len(m['precheck']) == 12 and all(x['ok'] for x in m['precheck']),
                      differ_from_953=sorted(k for k in f if k in b and f[k][2] != b[k][2]), new_paths=sorted(set(f) - set(b)), gone=sorted(set(b) - set(f)),
                      manifest_sha256=sha(STAGE + '.manifest.json'))
    S['stage_ok'] = (m['plan'] == 957 and m['base'] == STAGE_809 and m['base_manifest_sha256'] == STAGE_809_SHA == sha(STAGE_809 + '.manifest.json')
                     and m['overlays'] == ['07_kernel/v183.34/common', '07_kernel/v183.34/sparc'] and m['test_stage'] == STAGE_953
                     and m['test_stage_manifest_sha256'] == STAGE_953_SHA == sha(STAGE_953 + '.manifest.json')
                     and (len(m['replaced']), len(m['added'])) == (73, 17) and all(m['added'].count(x) == 1 for x in want_new) and S['stage']['precheck_ok']
                     and all(f[REL(u)] == [REL(u), OVL(u), sha(OVL(u))] for u, k in UNITS)
                     and S['stage']['differ_from_953'] == [] and S['stage']['new_paths'] == want_new and S['stage']['gone'] == []
                     and P.walk(STAGE) == {e[0]: e[2] for e in m['files']})
    g = json.load(open(GATES))
    g953 = json.load(open(GATES953))['gates']
    S['gates'] = {k: v['ok'] for k, v in g['gates'].items()}
    S['gates_ok'] = (g['plan'] == 957 and set(g['gates']) == set(g953) | {'sparc953'} and 'sparc953' not in g953 and all(v['ok'] for v in g['gates'].values()))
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
    # the 243 objects and commands 0-483 against m3p953-cc
    bdir = os.path.join('08_build/runs', BASE_RUN)
    bnames = [l.split()[1] for l in open(BASE_CMD[0]).read().split('\n') if l.startswith('EXPECT ')]
    nb = len(bnames)
    keys = [x[len(PREFIX):] for x in names[:nb]]
    S['cohort_keys_ok'] = keys == [x[len(BASE_PREFIX):] for x in bnames] and nb == BASE_N[1] and names[nb:] == [OUTNAME(u, k) for u, k in UNITS]
    rows = [dict(key=k, base_equal=sha(os.path.join(rdir, 'out', PREFIX + k)) == sha(os.path.join(bdir, 'out', bn))) for k, bn in zip(keys, bnames)]
    bst = [l.split() for l in open(os.path.join(bdir, 'out', '_log', 'status')).read().splitlines()]
    n = BASE_N[0]
    S['cohort'] = dict(objects=len(rows), file_identical=sum(r['base_equal'] for r in rows), not_identical=sorted(r['key'] for r in rows if not r['base_equal']),
                       logs_differ=[k for k in range(n) if VA.log(os.path.join(bdir, 'out', '_log'), k) != VA.log(logd, k)],
                       shared_status_equal=len(bst) == n and status[:n] == bst)
    S['cohort_ok'] = (S['cohort_keys_ok'] and S['run_ok'] and S['cohort']['objects'] == nb and not S['cohort']['not_identical']
                      and not S['cohort']['logs_differ'] and S['cohort']['shared_status_equal'])
    # the four units
    orig_names = {y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT'}
    funcs_of = {u: fx for u, s_, x_, h_, fx in MDF.UNITS}
    pl = os.path.join(PROBE_RD, 'out', '_log')
    UU = collections.OrderedDict()
    for j, (unit, key) in enumerate(UNITS):
        u = collections.OrderedDict(index=[n + 2 * j, n + 2 * j + 1])
        p = os.path.join(rdir, 'out', OUTNAME(unit, key))
        d = open(p, 'rb').read()
        u['object'] = [p, shab(d)]
        pi = pr[unit][3]
        mine_dep, probe_dep = VA.log(logd, n + 2 * j), VA.log(pl, pi)
        u['dep_equal_moved'] = dep_tokens(probe_dep[1].decode('latin1'), OLD_SRC(unit), NEW_SRC(unit)) == dep_tokens(mine_dep[1].decode('latin1'), NEW_SRC(unit), NEW_SRC(unit))
        u['compile_stdout_equal'] = VA.log(logd, n + 2 * j + 1)[1] == VA.log(pl, pi + 1)[1]
        u['stderr_empty'] = mine_dep[0] == b'' and VA.log(logd, n + 2 * j + 1)[0] == b''
        u['cmd_status'] = [status[n + 2 * j][1], status[n + 2 * j + 1][1]] if chk['status'] else None
        ob = macho_obj.parse(d)
        funcs = funcs_of[unit]
        data = MDF.DATA.get(unit)
        g = MDB.gates(ob, obj_symbols(ob), funcs, data, MDF.LOCAL.get(unit), orig_names)
        u['gates'] = g
        ds = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__DATA', '__data')]
        u['string_ok'] = MDF.string_ok(unit, d[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if ds else None)
        pin = {'__TEXT,__text': funcs[0][1]}
        if data:
            pin['__DATA,__data'] = data[0]
        c = O.mod.compare(O.img, p, pin, None, {'__TEXT,__text'})
        u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
        u['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
        u['functions'] = [dict(names=x['names'], section=x['section'], range=x['object_range'], image_range=x['image_range'], verdict=x['verdict'],
                               bytes=x['byte_differences'], refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified'])) for x in c['functions']]
        u.update(MDB.judge(S['run_ok'] and u['cmd_status'] == ['0', '0'], True, True, g, u['l1'], u['placements'], u['functions'], funcs, data, S['global_ok']))
        pd = open(os.path.join(PROBE_RD, 'out', pr[unit][2]), 'rb').read()
        pob = macho_obj.parse(pd)
        u['code_equal_probe'] = CKD.obj_view(ob, d)[0] == CKD.obj_view(pob, pd)[0]
        sa, sb = CKP.stab_list(ob), CKP.stab_list(pob)
        u['stabs'] = [len(sa), len(sb)]
        u['stab_differences'] = [[list(x), list(y)] for x, y in zip(sa, sb) if x != y][:10]
        u['file_equal_probe'] = d == pd
        u['ok'] = (u['supported'] is True and u['string_ok'] and u['code_equal_probe'] and u['dep_equal_moved'] and u['compile_stdout_equal'] and u['stderr_empty'])
        UU[unit] = u
    S['units'] = UU
    S['units_ok'] = all(u['ok'] for u in UU.values())
    before = json.load(open(REC953[0]))['summary']['m4_ledger']
    added = [nm for u, k in UNITS for nm, a, s in funcs_of[u]]
    S['m4_ledger'] = dict(added=collections.OrderedDict((nm, 'OBJECT_MATCH' if S['units_ok'] else 'not accepted') for nm in added), before_accepted=before['accepted'],
                          note=before['note'] + '; plan 957: next_table 2, next_exception 1, APM 9, miniMonMachdep 6 (D270, D271)')
    S['m4_ledger']['accepted'] = (before['accepted'] + len(added)) if S['units_ok'] else None
    # documents
    prov = [l for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l]
    S['provenance_ok'] = all(len([l for l in prov if l.split('\t')[0] == OVL(u)]) == 1 and
                             [l.split('\t') for l in prov if l.split('\t')[0] == OVL(u)][0][1] == KINDS[u] and
                             [l.split('\t') for l in prov if l.split('\t')[0] == OVL(u)][0][5].endswith('file SHA-256 ' + sha(OVL(u))) and
                             [l.split('\t') for l in prov if l.split('\t')[0] == OVL(u)][0][6].split('; ') == [REC956[0], REC] for u, k in UNITS)
    md = open('07_kernel/MODIFICATIONS.md', encoding='utf-8').read().split('\n')
    S['modifications_ok'] = all(len([l for l in md if '`v183.34/sparc/%s`' % REL(u) in l]) == 1 and
                                [l for l in md if '`v183.34/sparc/%s`' % REL(u) in l][0].startswith('| 2026-11-27 | ') and
                                'plan 957 (D270, D271)' in [l for l in md if '`v183.34/sparc/%s`' % REL(u) in l][0] for u, k in UNITS)
    S['readme_ok'] = readme_sentence_ok(open(README, encoding='utf-8').read().split('\n'), open(README_BEFORE, encoding='utf-8').read().split('\n'))
    dl = open('02_plan/DECISIONS.md', encoding='utf-8').read().split('\n')
    S['decision_ok'] = all(sum(1 for l in dl if l.startswith('| %s | 사용자 확정 |' % x)) == 1 for x in ('D270', 'D271')) and \
        any(l.startswith('| D271 | 사용자 확정 |') and '"machdep/sparc 에 받아들임 (Recommended)"' in l for l in dl)
    S['accepted'] = accept(S)
    here = os.path.dirname(os.path.abspath(__file__))
    files = [OVL(u) for u, k in UNITS] + [CAND(u) for u, k in UNITS] + [BASE_CMD[0], STAGE + '.manifest.json', STAGE_953 + '.manifest.json', GATES, GATES953,
                                                                     REC953[0], REC956[0], PROBE_CMD[0], FP_BASE] + \
        [os.path.join(PROBE_RD, 'out', pr[u][2]) for u, k in UNITS] + list(FP957) + \
        [os.path.join('08_build/runs/tools', RUN + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'input.expected'), os.path.join(rdir, 'output.manifest'), README_BEFORE]
    json.dump(dict(plan=957, decisions=['D270', 'D271'], run=RUN, stage=STAGE, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={nm: sha(os.path.join(here, nm)) for nm in ('m4_sparc_smadopt.py', 'stage_sparc.py', 'm4_sparc_mdf.py', 'm4_sparc_mde.py', 'm4_sparc_ckadopt.py',
                                                                    'm4_sparc_md4adopt.py', 'm4_sparc_ckp.py', 'm4_sparc_ckd.py', 'm4_sparc_mdb.py', 'm4_sparc_mdc.py',
                                                                    'm4_sparc_sccs.py', 'm5_sparc_vuadopt.py', 'm5_sparc_vmimpact.py', 'm5_sparc_vmkern.py', 'm5_sparc_vmunix.py',
                                                                    'm3_sparc_wide.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); 07 main tree unchanged; four new SPARC overlay files (07 x86 and m68k text adjusted to the '
                          'original bytes, notices kept); the unit boundaries are the plan 944 M2 key rows; the link order is left to the link',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict({k: S[k] for k in ACCEPT_KEYS}, accepted=S['accepted'], cohort=S['cohort'],
                          units={u: dict(status=v['status'], ok=v['ok'], code_equal_probe=v['code_equal_probe'], file_equal_probe=v['file_equal_probe'],
                                         dep_equal_moved=v['dep_equal_moved'], string_ok=v['string_ok']) for u, v in UU.items()},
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
