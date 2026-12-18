#!/usr/bin/env python3
"""m4_sparc_clmadopt.py -- plan 1026 (M4-SPARC-94, D364): text [0xf00a5308, 0xf00a6e5c) 6,996 B, as three SPARC overlay files under
07_kernel/v183.34/sparc/src/machdep/sparc/: clock.c, async_fault.c, p4m35_memerr.c (form F3 of plan 1025, the user choice).
Text probe (nNN): each file = its own head (the declarations of the plan 1025 p05 shared head that the file uses) + the p05 body, in which one
comment line of async_fault.c is corrected (COMMENT_FIX) and every other byte is kept; compiled from m3p1023-stage + the three files with the p05
command lines (output renamed).  Judged with the plan 1025 gates, data checks and judge (m4_sparc_clm.py), and against the p05 object: Mach-O
header values, sections, bytes, relocations (by symbol name, pairs included) and non-debug symbols equal.  COMMON: the unit's own tentative
definitions must stay with their sizes, only the unused header one (_master_cpu) may be absent, and relocations may use only the own ones.
Adoption: run m3p1026-cc2 = the m3p1023-cc lines (285 objects, output prefix renamed) + the six text-probe lines (output renamed) from
m3p1026-stage.  Accepted only when the 285 objects and their logs are identical, the three units equal their text-probe objects and pass again,
the set of objects with a __bss is unchanged, and stage, gates and document rows hold.  SPARC only, compile only (no link, no boot).
  m4_sparc_clmadopt.py probe-stage NN | probe-cmd NN | probe-compare NN RECORD.json | cmd | compare RECORD.json
"""
import sys, os, re, json, hashlib, shutil, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
import m5_sparc_probe as P
import m5_sparc_vuadopt as VA
import m4_sparc_clm as X
import m4_sparc_fbm as FBM
import m4_sparc_maadopt as MAA
import m4_sparc_ntadopt as NT
import m4_sparc_ksadopt as KSA
import m4_sparc_ppadopt as PPA
import m4_sparc_ccadopt as CC
import m4_sparc_faadopt as FA
from m5_sparc_vmkern import obj_symbols

R = '08_build/runs/'
P05 = '05'
UNITS = ('clock', 'async_fault', 'p4m35_memerr')
REL = {u: X.rel(u) for u in UNITS}
OVL = {u: '07_kernel/v183.34/sparc/' + REL[u] for u in UNITS}
MAX_NN = 3
COMMENT_FIX = (" * Keep the kernel's level 14 vector and start the level 14 clock's stop.\n", " * Keep the kernel's level 14 vector and turn the level 14 clock off.\n")
REC1025 = ('09_validation/reconstruction/m4-sparc-clm-1025-20261218.json', '3afe60cb')
RECFA = (FA.REC, 'b2bde6d4')
RECN = '09_validation/reconstruction/m4-sparc-clmn-1026-20261219.json'
REC = '09_validation/reconstruction/m4-sparc-clm-adopt-20261219.json'
NOTE = '06_reconstruction/evidence/sparc-clock_async_fault.md'
ADOPT_NN = '01'
RUN, STAGE, PREFIX = 'm3p1026-cc2', R + 'tools/m3p1026-stage', 'V1026__'                       # the ID m3p1026-cc was used up by a prepare without a stage
BASE_RUN, BASE_PREFIX, BASE_CMD = 'm3p1023-cc', 'V1023__', (R + 'tools/m3p1023-cc.cmd', '561f14b2')
BASE_N, BASE_LAST = (568, 285), 'V1023__S4_053__vik.o'
OUTNAME = {u: 'V1026__S4_%03d__%s.o' % (54 + i, u) for i, u in enumerate(UNITS)}
GATES, GATES1023 = '08_build/artifacts/m3p1026/gates/gates.json', '08_build/artifacts/m3p1023/gates/gates.json'
FP = tuple('08_build/artifacts/m4p1026/%s-tools-%s.txt' % (a, b) for a in ('n01', 'full') for b in ('pre', 'post'))
README, README_BEFORE = '07_kernel/v183.34/README.md', 'scratch/p1026/README.md.before1026'
TOK = tuple(FA.TOK) + tuple(FA.NEW6)
NEW4 = tuple('`sparc/%s`' % REL[u] for u in UNITS) + ('`--plan 1026`',)
LEDGER_BEFORE = (596, {'OBJECT_MATCH': 531, 'CODE_BSS_INFERRED': 65})
N_BSS = 37
ACCEPT_KEYS = ('image_ok', 'texts_ok', 'records_ok', 'fingerprints_ok', 'original_ok', 'stage_ok', 'gates_ok', 'run_ok', 'commands_ok', 'cohort_ok',
               'bss_set_ok', 'units_ok', 'provenance_ok', 'modifications_ok', 'readme_ok', 'decision_ok')
sha = X.sha
shab = lambda b: hashlib.sha256(b).hexdigest()
rb = NT.rb
vid = lambda nn: 'n' + nn
src = lambda nn, u: 'scratch/p1026/iter/%s/%s.c' % (vid(nn), u)
pstage = lambda nn: R + 'tools/m4p1026-%s-stage' % vid(nn)
RUN_SUFFIX = {'01': 'b'}                             # the ID ...-n01 was used up by a prepare without a stage; nothing was compiled under it
prid = lambda nn: 'm4p1026-sparc-%s%s' % (vid(nn), RUN_SUFFIX.get(nn, ''))
pout = lambda nn, u: 'N1026%s__%s__%s.o' % (vid(nn), X.UNITS[u][0], u)
p05obj = lambda u: R + X.rid(P05) + '/out/' + X.out(P05, u)


# ---- pure parts (tested by test_m4_sparc_clmadopt.py) ----
def check_nn(nn):
    assert re.match(r'^\d\d$', nn) and 1 <= int(nn) <= MAX_NN, nn
    return nn


def used_commons(ob):
    """the names of the COMMON symbols that relocations of any section refer to."""
    com = {y['index']: y['name'] for y in ob['symbols'] if y['kind'] == 'COMMON'}
    return {com[r['symbolnum']] for s in ob['sections'] for r in s['relocs'] if not r.get('scattered') and r.get('extern') and r['symbolnum'] in com}


def same_as_p05(u, new, nd, old, od):
    """(ok, the COMMON names absent from new): the strict views equal; no COMMON record twice; the records of new are records of old; only
    header COMMONs may be missing; the own ones are there with their sizes; relocations use exactly the own ones, in both objects."""
    a, b, own = FA.commons_of(new), FA.commons_of(old), X.own_commons(u)
    gone = sorted(x[0] for x in set(b) - set(a))
    ok = (FA.strict_view(new, nd) == FA.strict_view(old, od) and len({x[0] for x in a}) == len(a) and len({x[0] for x in b}) == len(b) and set(a) <= set(b)
          and set(gone) <= set(X.HEADER_COMMONS) and {x[0]: x[3] for x in a if x[0] not in X.HEADER_COMMONS} == own
          and used_commons(new) == used_commons(old) == set(own))
    return ok, gone


def probe_lines_from(runs, exps, nn):
    """the first six p05 lines (-M and compile of the three single units) with the output names changed only."""
    n = len(UNITS)
    r, e = list(runs[:2 * n]), list(exps[:n])
    for j, u in enumerate(UNITS):
        o, w = X.out(P05, u), pout(nn, u)
        assert r[2 * j].split()[-2:] == ['-M', 'src/' + REL[u]] and r[2 * j + 1].split()[-2:] == ['-o', 'stage/' + o] and e[j] == 'EXPECT ' + o
        assert 'src/' + REL[u] in r[2 * j + 1].split()
        r[2 * j + 1] = r[2 * j + 1][:-len(o)] + w
        e[j] = 'EXPECT ' + w
    assert not any('P1025' in l for l in r + e)
    return r, e


def adopt_lines(base_text, p_runs, p_exps, nn):
    """the m3p1026-cc2 lines: the m3p1023-cc lines (prefix renamed) and then the six text-probe lines (output renamed only)."""
    Ls, m = base_text.split('\n'), len(UNITS)
    br, be = [l for l in Ls if l.startswith('RUN ')], [l for l in Ls if l.startswith('EXPECT ')]
    assert (len(br), len(be)) == BASE_N and br[-1].endswith(' -o stage/' + BASE_LAST) and be[-1] == 'EXPECT ' + BASE_LAST
    assert all(l.startswith(('RUN ', 'EXPECT ', '# ')) or l == '' for l in Ls)
    r = MAA.rename(br, BASE_PREFIX, PREFIX, sum(1 for l in br if '-o' in l.split()), 0)
    e = MAA.rename(be, BASE_PREFIX, PREFIX, 0, len(be))
    assert len(p_runs) == 2 * m and len(p_exps) == m
    for j, u in enumerate(UNITS):
        assert p_exps[j] == 'EXPECT ' + pout(nn, u) and p_runs[2 * j + 1].endswith(' -o stage/' + pout(nn, u))
        r += [p_runs[2 * j], p_runs[2 * j + 1][:-len(pout(nn, u))] + OUTNAME[u]]
        e.append('EXPECT ' + OUTNAME[u])
    assert len(r) == BASE_N[0] + 2 * m and len(e) == BASE_N[1] + m and len(set(e)) == len(e)
    assert not any(x in l for l in r + e for x in (BASE_PREFIX, 'N1026', 'P1025'))
    return r, e


def unit_ok(u):
    return bool(u.get('equal_probe') is True and u.get('logs_equal_probe') is True and u.get('stderr_empty') is True and u.get('cmd_status') == ['0', '0']
                and u.get('equal_p05') is True and u.get('status') == 'supported' and u.get('supported') is True and (u.get('data') or {}).get('ok') is True)


def accept(S):
    return all(S.get(k) is True for k in ACCEPT_KEYS)


def readme_ok(lines, before):
    if len(lines) != 61 or len(before) != 61 or lines[:45] != before[:45] or lines[46:] != before[46:] or not lines[45].startswith(before[45]):
        return False
    tail, cnt = lines[45][len(before[45]):], lambda s: sum(l.count(s) for l in lines)
    return tail.startswith(' 텍스트 [0xf00a5308, 0xf00a6e5c)') and all(cnt(t) == 1 for t in TOK) and all(cnt(t) == 1 and t in tail for t in NEW4)


def provenance_ok(rows, u, file_sha):
    r = [x for x in rows if x[0] == OVL[u]]
    return bool(len(r) == 1 and len(r[0]) == 7 and r[0][1] == 'authored' and 'plan 1026 (D364)' in r[0][5] and r[0][5].endswith('file SHA-256 ' + file_sha)
                and r[0][6].split('; ') == [REC1025[0], RECN, REC, NOTE])


def modifications_ok(lines, u):
    r = [l for l in lines if '`v183.34/sparc/%s`' % REL[u] in l]
    s = X.spec(u)
    return len(r) == 1 and r[0].startswith('| 2026-12-19 | ') and 'plan 1026 (D364)' in r[0] and hex(s['funcs'][0][1]) in r[0]


def body_of(u):
    """the p05 body of the unit, with the one comment line of async_fault.c corrected."""
    t = open(X.part(P05, X.UNITS[u][1][0]), encoding='latin1', newline='').read()
    if u == 'async_fault':
        assert t.count(COMMENT_FIX[0]) == 1 and COMMENT_FIX[1] not in t and COMMENT_FIX[0].count('\n') == COMMENT_FIX[1].count('\n') == 1
        t = t.replace(*COMMENT_FIX)
    return t


# ---- file parts ----
def texts_ok(nn):
    """each text ends with the body (bytes), has LF only, and names no reference notice."""
    t = {u: open(src(nn, u), encoding='latin1', newline='').read() for u in UNITS}
    return all(t[u].endswith(';\n' + body_of(u)) and t[u].count(body_of(u)) == 1 and '\r' not in t[u]
               and 'Copyright' not in t[u] and 'APPLE_LICENSE' not in t[u] for u in UNITS)


def probe_stage_check(nn):
    b, m = X.base_check(), json.load(open(pstage(nn) + '.manifest.json'))
    w = P.walk(pstage(nn))
    add = {REL[u]: sha(src(nn, u)) for u in UNITS}
    assert texts_ok(nn) and w == dict(b, **add) and not set(add) & set(b)
    assert m == dict(plan=1026, iteration=vid(nn), base=X.BASE, base_manifest_sha256=X.BASE_SHA, added=add)
    return w


def cmd_probe_stage(nn):
    b = X.base_check()
    st = pstage(nn)
    assert texts_ok(nn) and not os.path.exists(st) and not os.path.exists(st + '.manifest.json')
    shutil.copytree(X.BASE, st, symlinks=False)
    for u in UNITS:
        q = os.path.join(st, REL[u])
        assert not os.path.exists(q)
        shutil.copyfile(src(nn, u), q)
        os.chmod(q, 0o644)
    json.dump(dict(plan=1026, iteration=vid(nn), base=X.BASE, base_manifest_sha256=X.BASE_SHA, added={REL[u]: sha(src(nn, u)) for u in UNITS}),
              open(st + '.manifest.json', 'w'), indent=1)
    print('stage', st, len(probe_stage_check(nn)), 'base', len(b))


def probe_lines(nn):
    return probe_lines_from(*X.commands(P05), nn)


def lines_now():
    assert sha(BASE_CMD[0]).startswith(BASE_CMD[1])
    r, e = probe_lines(ADOPT_NN)
    return adopt_lines(open(BASE_CMD[0]).read(), r, e, ADOPT_NN)


def evaluate(O, p, un, names, inames, dep_ok, compiled, global_ok, stderr_empty):
    """the plan 1025 judgement (gates, L1, data check) of one object."""
    dd = rb(p)
    ob = macho_obj.parse(dd)
    s, syms, tg = X.spec(un), obj_symbols(ob), FBM.reloc_targets(ob, dd)
    u = collections.OrderedDict(object=[p, shab(dd)], sections=[[x['segname'], x['sectname'], x['size'], x.get('nreloc')] for x in ob['sections']])
    u['gates'] = X.gates(ob, syms, un, names, inames, tg, O.img.read(s['funcs'][0][1], X.MDC.size_of(s['funcs'])))
    u['targets_outside'] = [list(t) for t in tg if not t[5]][:20]
    sn = {x['index']: '%s,%s' % (x['segname'], x['sectname']) for x in ob['sections']}
    c = O.mod.compare(O.img, p, {k: int(v, 16) for k, v in X.want_places(un).items()}, None, {'__TEXT,__text'})
    u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    u['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
    u['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], image_range=f['image_range'], verdict=f['verdict'], bytes=f['byte_differences'],
                           refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified']), data_sections={sn[k]: v for k, v in sorted(f['data_sections'].items())})
                      for f in c['functions']]
    ds = [x for x in ob['sections'] if (x['segname'], x['sectname']) == ('__DATA', '__data')]
    u['data'] = X.data_check(un, dd[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if len(ds) == 1 else None, ds[0]['relocs'] if len(ds) == 1 else [],
                             O.img.read(s['data']['addr'], s['data']['orig']), (c.get('sections') or {}).get('__DATA,__data'))
    u['bss_relocs'] = CC.bss_relocs(ob, [x for x in ob['sections'] if x['sectname'] == '__text'][0])
    u['stderr_empty'] = stderr_empty
    u.update(X.judge(un, True, dep_ok, compiled, u['gates'], u['l1'], u['placements'], u['functions'], global_ok, u['data']['ok'], stderr_empty, u['bss_relocs']))
    q = p05obj(un)
    u['equal_p05'], u['commons_absent'] = same_as_p05(un, ob, dd, macho_obj.parse(rb(q)), rb(q))
    return u


def dep_ok_text(text, u, st):
    """the -M output: the right target and source first, and every prerequisite a file of the stage."""
    w = text.replace('\\\n', ' ').split()
    d = [x for x in w if not x.endswith(':')]
    return bool(w and w[0] == u + '.o:' and d and d[0] == 'src/' + REL[u] and all(x.startswith('src/') and os.path.isfile(os.path.join(st, os.path.normpath(x)[4:])) for x in d)), sorted(set(d))


def p05_ok():
    """the plan 1025 record (pinned) pins the p05 compare output, and that output pins the three p05 objects with their judgements."""
    r = json.load(open(REC1025[0]))
    c, h = r['iterations']['p05']['compare']
    q = json.load(open(c))['summary']['units']
    return (sha(REC1025[0]).startswith(REC1025[1]) and r['plan'] == 1025 and sha(c) == h and r['iterations']['p05']['forms']['F3'] is True
            and all(sha(X.part(P05, b)) == r['iterations']['p05']['parts'][os.path.basename(X.part(P05, b))] for b in [X.HEAD] + list(X.BODY))
            and all(q[u]['object'] == [p05obj(u), sha(p05obj(u))] and q[u]['status'] == 'supported' for u in UNITS))


TOOLS = ('m4_sparc_clmadopt.py', 'm4_sparc_clm.py', 'm4_sparc_faadopt.py', 'm4_sparc_ckd.py', 'm4_sparc_ntadopt.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')


def tool_hashes(more=()):
    here = os.path.dirname(os.path.abspath(__file__))
    return {x: sha(os.path.join(here, x)) for x in TOOLS + tuple(more)}


def cmd_probe_compare(nn, outp):
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    probe_stage_check(nn)
    S['stage_ok'] = True
    f = tuple(x.replace('n01', vid(nn)) for x in FP[:2])
    S['fingerprints_ok'] = rb(f[0]) == rb(f[1]) == rb(X.FP_BASE)
    S['original_ok'] = X.original_ok(O)
    S['records_ok'] = p05_ok()
    runs, exps = probe_lines(nn)
    S['run'], names = NT.integrity(prid(nn), pstage(nn))
    S['commands_ok'] = NT.runs_of(prid(nn)) == runs and ['EXPECT ' + x for x in names] == exps
    S['global_ok'] = all(S[k] for k in S if k.endswith('_ok')) and all(S['run'].values())
    on, im = FA.orig_names(O)
    ld = R + prid(nn) + '/out/_log'
    S['units'] = collections.OrderedDict()
    for j, u in enumerate(UNITS):
        a, b = VA.log(ld, 2 * j), VA.log(ld, 2 * j + 1)
        dok, deps = dep_ok_text(a[1].decode('latin1'), u, pstage(nn))
        e = evaluate(O, R + prid(nn) + '/out/' + pout(nn, u), u, on, im, dok, True, S['global_ok'], a[0] == b[0] == b'' and b[1] == b'')
        e['source'], e['source_sha256'], e['dependencies'] = src(nn, u), sha(src(nn, u)), len(deps)
        e['ok'] = e['status'] == 'supported' and e['equal_p05'] and dok
        S['units'][u] = e
    S['supported'] = S['global_ok'] and all(v['ok'] for v in S['units'].values())
    files = [src(nn, u) for u in UNITS] + [p05obj(u) for u in UNITS] + [X.BASE + '.manifest.json', pstage(nn) + '.manifest.json', REC1025[0], R + 'tools/' + prid(nn) + '.cmd',
                                                                      R + prid(nn) + '/output.manifest'] + list(f)
    json.dump(dict(plan=1026, part='text probe', decisions=['D364'], iteration=vid(nn), run=prid(nn), inputs={x: sha(x) for x in files}, tools=tool_hashes(),
                   limits='SPARC only, compile only; a probe stage, nothing is accepted here; the heads differ from p05 by unused declarations and imports, and one comment line of '
                          'async_fault.c is corrected', summary=S), open(outp, 'w'), indent=1)
    print(json.dumps({k: S[k] for k in S if k.endswith('_ok') or k in ('run', 'supported')}, indent=1))
    for u, v in S['units'].items():
        print(u, v['status'], 'equal p05', v['equal_p05'], 'deps', v['dependencies'], 'commons absent', v['commons_absent'], 'ok', v['ok'])
    return S['supported']


def cmd_compare(outp):
    import stage_sparc as SS
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    rn, rf = json.load(open(RECN)), json.load(open(RECFA[0]))
    S['image_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    S['texts_ok'] = texts_ok(ADOPT_NN) and all(rb(OVL[u]) == rb(src(ADOPT_NN, u)) and sha(OVL[u]) == SS.CL1026[REL[u]] == rn['summary']['units'][u]['source_sha256']
                                               and os.stat(OVL[u]).st_mode & 0o777 == 0o644 and not os.path.exists('07_kernel/' + REL[u])
                                               and not os.path.exists('07_kernel/v183.34/common/' + REL[u]) for u in UNITS)
    S['records_ok'] = (p05_ok() and rn['plan'] == 1026 and rn['summary']['supported'] is True and rn['iteration'] == vid(ADOPT_NN)
                       and sha(RECFA[0]).startswith(RECFA[1]) and rf['summary']['accepted'] is True)
    S['fingerprints_ok'] = {rb(p) for p in FP} == {rb(X.FP_BASE)}
    S['original_ok'] = X.original_ok(O)
    m, b = json.load(open(STAGE + '.manifest.json')), {e[0]: e for e in json.load(open(X.BASE + '.manifest.json'))['files']}
    f = {e[0]: e for e in m['files']}
    S['stage'] = dict(files=len(f), replaced=len(m['replaced']), added=len(m['added']), precheck=len(m['precheck']), manifest_sha256=sha(STAGE + '.manifest.json'))
    S['stage_ok'] = (m['plan'] == 1026 and m['test_stage'] == X.BASE and m['test_stage_manifest_sha256'] == X.BASE_SHA == sha(X.BASE + '.manifest.json')
                     and (len(f), len(m['replaced']), len(m['added'])) == (940, 73, 58) and len(m['precheck']) == 9 and all(x['ok'] for x in m['precheck'])
                     and set(f) == set(b) | set(REL.values()) and all(f[k] == b[k] for k in b) and all(f[REL[u]] == [REL[u], OVL[u], sha(OVL[u])] for u in UNITS)
                     and P.walk(STAGE) == {k: e[2] for k, e in f.items()})
    g, g0 = json.load(open(GATES)), json.load(open(GATES1023))
    S['gates_ok'] = g['plan'] == 1026 and set(g['gates']) == set(g0['gates']) | {'sparc1023'} and len(g['gates']) == 91 and all(v['ok'] for v in g['gates'].values())
    runs, exps = lines_now()
    S['run'], names = NT.integrity(RUN, STAGE)
    S['run_ok'] = all(S['run'].values())
    S['commands_ok'] = NT.runs_of(RUN) == runs and ['EXPECT ' + x for x in names] == exps
    bn = [l.split()[1] for l in open(BASE_CMD[0]).read().split('\n') if l.startswith('EXPECT ')]
    bd, rd, n = R + BASE_RUN, R + RUN, BASE_N[0]
    S['cohort'] = dict(objects=len(bn), keys=[x[len(PREFIX):] for x in names[:len(bn)]] == [x[len(BASE_PREFIX):] for x in bn] and names[len(bn):] == [OUTNAME[u] for u in UNITS],
                       differ=[x for x in bn if rb(bd + '/out/' + x) != rb(rd + '/out/' + PREFIX + x[len(BASE_PREFIX):])],
                       logs_differ=[k for k in range(n) if VA.log(bd + '/out/_log', k) != VA.log(rd + '/out/_log', k)])
    S['cohort_ok'] = S['run_ok'] and S['cohort']['objects'] == BASE_N[1] and S['cohort']['keys'] and not S['cohort']['differ'] and not S['cohort']['logs_differ']
    was, now = FA.bss_objects(bd, bn), FA.bss_objects(rd, names)
    known = sorted([KSA.norm(x[2]) for x in FA.others36()] + [KSA.norm(FA.OUTNAME[FA.BSS_UNIT])])
    S['bss_set'] = dict(before=len(was), now=len(now), new=sorted(set(now) - set(was)))
    S['bss_set_ok'] = was == now == known and len(known) == N_BSS
    on, im = FA.orig_names(O)
    G = all(S[k] for k in ('image_ok', 'texts_ok', 'records_ok', 'fingerprints_ok', 'original_ok', 'stage_ok', 'run_ok', 'commands_ok'))
    st = [l.split() for l in open(rd + '/out/_log/status').read().splitlines()]
    S['units'] = collections.OrderedDict()
    for j, un in enumerate(UNITS):
        k = n + 2 * j
        pl = R + prid(ADOPT_NN) + '/out/'
        la, lb = VA.log(rd + '/out/_log', k), VA.log(rd + '/out/_log', k + 1)
        p, q = rd + '/out/' + OUTNAME[un], pl + pout(ADOPT_NN, un)
        u = evaluate(O, p, un, on, im, st[k][1] == '0', st[k + 1][1] == '0', G, la[0] == lb[0] == b'')
        u['index'], u['cmd_status'] = [k, k + 1], [st[k][1], st[k + 1][1]]
        a, c = macho_obj.parse(rb(p)), macho_obj.parse(rb(q))
        u['equal_probe'] = FA.strict_view(a, rb(p)) == FA.strict_view(c, rb(q)) and FA.commons_of(a) == FA.commons_of(c)
        u['file_equal_probe'] = rb(p) == rb(q)
        u['logs_equal_probe'] = la == VA.log(pl + '_log', 2 * j) and lb == VA.log(pl + '_log', 2 * j + 1)
        u['names'] = [x for x, y, z in X.spec(un)['funcs']]
        u['ok'] = unit_ok(u)
        S['units'][un] = u
    S['units_ok'] = all(v['ok'] for v in S['units'].values())
    rows = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l]
    note = open(NOTE, encoding='ascii').read()
    S['provenance_ok'] = all(provenance_ok(rows, u, sha(OVL[u])) and note.count(sha(OVL[u])) == 1 for u in UNITS) and note.count(REC) == 1
    md = open('07_kernel/MODIFICATIONS.md', encoding='utf-8').read().split('\n')
    S['modifications_ok'] = all(modifications_ok(md, u) for u in UNITS)
    S['readme_ok'] = readme_ok(open(README, encoding='utf-8').read().split('\n'), open(README_BEFORE, encoding='utf-8').read().split('\n'))
    dl = [l for l in open('02_plan/DECISIONS.md', encoding='utf-8') if l.startswith('| D364 | 사용자 확정 |')]
    S['decision_ok'] = len(dl) == 1 and '사용자 답 "네"' in dl[0] and '세 파일(F3' in dl[0]
    S['accepted'] = accept(S)
    om = [x for u in UNITS for x in S['units'][u]['names']]
    L0 = rf['summary']['m4_ledger']
    assert (L0['accepted'], L0['by_grade']) == LEDGER_BEFORE
    acc, bg = PPA.ledger(LEDGER_BEFORE, om, [], S['accepted'])
    S['m4_ledger'] = dict(accepted=acc, by_grade=bg, before_accepted=LEDGER_BEFORE[0], added_object_match=om, added_cbi=[], unnamed=[])
    files = [OVL[u] for u in UNITS] + [src(ADOPT_NN, u) for u in UNITS] + [RECN, REC1025[0], RECFA[0], NOTE, STAGE + '.manifest.json', X.BASE + '.manifest.json', GATES,
                                                                        GATES1023, BASE_CMD[0], R + 'tools/' + RUN + '.cmd', rd + '/output.manifest', README_BEFORE] + list(FP)
    json.dump(dict(plan=1026, part='adoption', decisions=['D363', 'D364'], run=RUN, stage=STAGE, inputs={x: sha(x) for x in files}, tools=tool_hashes(('stage_sparc.py',)),
                   limits='SPARC only, compile only (no link, no boot); the division into three files is the user choice (D364): plan 1025 found async_fault+p4m35_memerr joined '
                          'matching too; the texts are written from the original bytes (D024); no common run of text was found in the 6,001 reference files measured by plan 1025, '
                          'which is not a proof about other texts; the COMMON symbols _clk14_lim, _a_flts and _sys_fatal_flt match in name and size only; file names other than clock.c '
                          'and structure, field, static and variable names are provisional', summary=S), open(outp, 'w'), indent=1)
    print(json.dumps({k: S[k] for k in list(ACCEPT_KEYS) + ['accepted', 'stage', 'run', 'cohort', 'bss_set']}, indent=1))
    for un, u in S['units'].items():
        print(un, u['status'], 'p05', u['equal_p05'], 'probe', u['equal_probe'], 'file', u['file_equal_probe'], 'ok', u['ok'])
    print('ledger', acc, bg)
    return S['accepted']


def main():
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == 'probe-stage':
        cmd_probe_stage(check_nn(a[1]))
    elif len(a) == 2 and a[0] == 'probe-cmd':
        probe_stage_check(check_nn(a[1]))
        FA.write_cmd(prid(a[1]), 'plan 1026 (D364) %s: the clock, async_fault and p4m35_memerr texts with the plan 1025 p05 lines (output renamed), from %s' % (vid(a[1]), pstage(a[1])),
                     *probe_lines(a[1]))
    elif len(a) == 3 and a[0] == 'probe-compare':
        sys.exit(0 if cmd_probe_compare(check_nn(a[1]), a[2]) else 1)
    elif a == ['cmd']:
        FA.write_cmd(RUN, 'plan 1026 (D364): the m3p1023-cc lines (285 objects, prefix renamed) and the six n%s lines (output renamed), from %s' % (ADOPT_NN, STAGE), *lines_now())
    elif len(a) == 2 and a[0] == 'compare':
        sys.exit(0 if cmd_compare(a[1]) else 1)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
