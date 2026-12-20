#!/usr/bin/env python3
"""m4_sparc_fpadopt.py -- plan 1041 (M4-SPARC-109, D379): text [0xf00aaf0c, 0xf00aed50) 15,940 B, 43 functions, and one SCCS text in __data, as two
SPARC overlay files under 07_kernel/v183.34/sparc/src/machdep/sparc/: map_alloc.c (2 functions) and fpu_sim.c (41 functions; one file is the user choice).
Text probe (nNN): map_alloc.c = the notice of NeXTMach vm/vm_kern.c (1-64) + the Modified line + an own head comment + the plan 1039 p02 body A from
its first import; fpu_sim.c = an own head comment + the plan 1040 p02 head from its first import + the bodies B1 and B2, every part byte for byte.
Compiled from m3p1037-stage + the two files with the p02 command lines (output renamed), before 07 is touched.
Each unit is judged with the gates, data check and judge of its own probe (MOD: m4_sparc_fpum.py, plan 1039; m4_sparc_fpar.py, plan 1040): only
'supported' (OBJECT_MATCH) passes; and against its p02 object: everything outside the debug symbols equal, the symbol order too
(m4_sparc_sptadopt.same_code, no serial number cut off), exactly the expected sections, no COMMON symbol.
Adoption: run m3p1041-cc = the m3p1037-cc lines (297 objects, output prefix renamed) + the four text-probe lines (output renamed) from m3p1041-stage.
Accepted only when the 297 objects and their logs are identical, the units equal their text-probe objects and pass again, the set of objects with a
__bss is the same, no name is defined twice and the new names resolve as expected, and stage, gates, notice and document rows hold.  SPARC only,
compile only (no link, no boot).
  python3 10_tools/reconstruction/m4_sparc_fpadopt.py probe-stage NN | probe-cmd NN | probe-compare NN RECORD.json | cmd | compare RECORD.json
"""
import sys, os, re, json, collections, shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
import m5_sparc_probe as P
import m5_sparc_vuadopt as VA
import m4_sparc_fpum as XA
import m4_sparc_fpar as XF
import m4_sparc_fbm as FBM
import m4_sparc_maadopt as MAA
import m4_sparc_ntadopt as NT
import m4_sparc_ccadopt as CC
import m4_sparc_ppadopt as PPA
import m4_sparc_faadopt as FA
import m4_sparc_sptadopt as SA
import m4_sparc_pmadopt as PA
import m4_sparc_pradopt as PR
import m4_sparc_acadopt as AC
from m5_sparc_vmkern import obj_symbols

R = '08_build/runs/'
P02 = '02'
UNITS = ('map_alloc', 'fpu_sim')
MOD = {'map_alloc': XA, 'fpu_sim': XF}                                   # every unit with the module of its own probe
X = XF                                                                  # for what both have in common only (checked by modules_ok)
REL = {u: MOD[u].rel(u) for u in UNITS}
SECTS = {'map_alloc': ['__text'], 'fpu_sim': ['__text', '__data']}       # exactly these sections
OVL = {u: '07_kernel/v183.34/sparc/' + REL[u] for u in UNITS}
MAX_NN = 3
MACH = '01_resources/upstream/nextmach/mk-108.1/'
NOTICE = ('vm/vm_kern.c', 1, 64)
MODIFIED = '/* Modified 2026-12-20: see 07_kernel/MODIFICATIONS.md */'
COMMIT = 'f6bdb9c3268f0eadc545d41bcc0564453b17001e'
LINES = {'map_alloc': 'mk-108.1/vm/vm_kern.c:1-64 (notice, HISTORY), 115-153 (kmem_alloc through vm_map_unlock), 214-225 (kmem_free)', 'fpu_sim': '-'}
REC1039 = ('09_validation/reconstruction/m4-sparc-fpunpack-1039-20261220.json', '66245537')
REC1040 = ('09_validation/reconstruction/m4-sparc-fparith-1040-20261220.json', '6fb9be7e')
PROBE = {'map_alloc': (1039, REC1039, 'AF2'), 'fpu_sim': (1040, REC1040, 'F')}
REC1037 = (AC.REC, '084ec59e')
RECN = '09_validation/reconstruction/m4-sparc-fpsimn-1041-20261220.json'
REC = '09_validation/reconstruction/m4-sparc-fpsim-adopt-20261220.json'
NOTE = '06_reconstruction/evidence/sparc-fpu_sim-map_alloc.md'
ADOPT_NN = '01'
RUN, STAGE, PREFIX = 'm3p1041-cc', R + 'tools/m3p1041-stage', 'V1041__'
BASE_RUN, BASE_PREFIX, BASE_CMD = 'm3p1037-cc', 'V1037__', (R + 'tools/m3p1037-cc.cmd', 'cc9988fa')
BASE_N, BASE_LAST = (592, 297), 'V1037__S4_065__autoconf.o'
OUTNAME = {'map_alloc': 'V1041__S4_066__map_alloc.o', 'fpu_sim': 'V1041__S4_067__fpu_sim.o'}
GATES, GATES1037 = '08_build/artifacts/m3p1041/gates/gates.json', '08_build/artifacts/m3p1037/gates/gates.json'
FP = tuple('08_build/artifacts/m4p1041/%s-tools-%s.txt' % (a, b) for a in ('n01', 'full') for b in ('pre', 'post'))
README, README_BEFORE = '07_kernel/v183.34/README.md', 'scratch/p1041/README.before1041'
TOK = tuple(AC.TOK) + tuple(AC.NEW4)
NEW5 = ('`sparc/%s`' % REL['map_alloc'], '`sparc/%s`' % REL['fpu_sim'], '`--plan 1041`')
LEDGER_BEFORE = (835, {'OBJECT_MATCH': 699, 'CODE_BSS_INFERRED': 136})
RESOLVED = ['_fp_emulator', '_fpu_simulator', '_map_alloc']            # names of the 297 objects that had no definition before
N_BSS = 39                                          # before and after this plan
SOURCE = {'map_alloc': 'authored+nextmach', 'fpu_sim': 'authored'}
TAG = 'plan 1041 (D379)'
ACCEPT_KEYS = ('image_ok', 'modules_ok', 'texts_ok', 'records_ok', 'fingerprints_ok', 'original_ok', 'stage_ok', 'gates_ok', 'run_ok', 'commands_ok', 'cohort_ok', 'bss_set_ok', 'symbols_ok', 'units_ok',
               'provenance_ok', 'modifications_ok', 'readme_ok', 'decision_ok')
sha, shab, rb, rt = X.sha, SA.shab, SA.rb, SA.rt
vid = lambda nn: 'n' + nn
src = lambda nn, u: 'scratch/p1041/iter/%s/%s.c' % (vid(nn), u)
pstage = lambda nn: R + 'tools/m4p1041-%s-stage' % vid(nn)
prid = lambda nn: 'm4p1041-sparc-%s' % vid(nn)
pout = lambda nn, u: 'N1041%s__%s__%s.o' % (vid(nn), MOD[u].UNITS[u][0], u)
p02obj = lambda u: R + MOD[u].rid(P02) + '/out/' + MOD[u].out(P02, u)


# ---- pure parts (tested by test_m4_sparc_fpadopt.py) ----
def check_nn(nn):
    assert re.match(r'^\d\d$', nn) and 1 <= int(nn) <= MAX_NN, nn
    return nn


def notice():
    """the notice and HISTORY of NeXTMach vm/vm_kern.c, byte for byte."""
    f, a, b = NOTICE
    t = '\n'.join(rt(MACH + f).split('\n')[a - 1:b])
    assert t.startswith('/* \n * Mach Operating System\n * Copyright (c) 1987 Carnegie-Mellon University') and t.endswith('\n *\n */') and t.count('*/') == 2
    return t


def parts(u):
    """what follows the head comment: the p02 parts from the first import on, byte for byte."""
    if u == 'map_alloc':
        a = rt(XA.part(P02, 'A'))
        return a[a.index('#import <mach/vm_param.h>'):]
    h = rt(XF.part(P02, 'H'))
    return h[h.index('#import <sys/types.h>'):] + rt(XF.part(P02, 'B1')) + rt(XF.part(P02, 'B2'))


SAY = {'map_alloc': ('has the steps of', 'through the insertion of kernel_object', 'not\n * looked at', 'are provisional', 'The notice above is that'),
       'fpu_sim': ('no function was found to\n * follow a reference text', 'inference from the order of the data', 'One file is a choice', 'are provisional', 'no symbol in the original',
                   'fs_addr there is fs_w7 here')}


def text_right(u, t, body):
    """map_alloc: the notice and the Modified line first; then one head comment with the statements of SAY, then the p02 parts.  LF, ASCII."""
    if not (t.endswith('\n */\n\n' + body) and t.count(body) == 1 and t.isascii() and '\r' not in t and 'probe' not in t):
        return False
    top = (notice() + '\n\n' + MODIFIED + '\n\n' if u == 'map_alloc' else '') + '/*\n * %s.c -- ' % u
    com = t[len(top):len(t) - len(body)]
    return (t.startswith(top) and t.count('Copyright') == (2 if u == 'map_alloc' else 0) and com.count('*/') == 1 and '/*' not in com and all(x in com for x in SAY[u]))


def same_as_p02(new, nd, old, od):
    """(everything outside the debug symbols equal and no serial number cut off in either, symbol order equal)."""
    ok, order = SA.same_code((new, nd), (old, od))
    return ok and SA.code_view(new, nd)[1] == SA.code_view(old, od)[1] == 0, order


def shape_right(un, ob):
    """exactly the expected sections, each once and not empty, and no COMMON symbol."""
    return ([x['sectname'] for x in ob['sections']] == SECTS[un] and all(x['size'] for x in ob['sections'])
            and not any(y['kind'] == 'COMMON' and not y['stab'] for y in ob['symbols']) and not MOD[un].own_commons(un))


def symbol_tables(objs):
    """(name: objects with a section or absolute definition, name: objects with a COMMON symbol, name: objects that only ask for it) of external symbols."""
    D, C, N = (collections.defaultdict(list) for _ in range(3))
    for n, ob in objs:
        for y in ob['symbols']:
            if y['stab'] or not y['ext']:
                continue
            assert y['kind'] in ('SECT', 'ABS', 'COMMON', 'UNDF'), (n, y['name'], y['kind'])
            (C if y['kind'] == 'COMMON' else N if y['kind'] == 'UNDF' else D)[y['name']].append(n)
    return D, C, N


def symbols_right(old, new, names, undefined):
    """old, new = (name, object) lists: the new objects define exactly names, no old object defines or has one of them as COMMON, exactly RESOLVED of
    them are asked for by the old objects, and every name the new objects ask for has a definition or a COMMON symbol."""
    D0, C0, N0 = symbol_tables(old)
    D1, C1, N1 = symbol_tables(new)
    out = dict(defined=len(D1), twice=sorted(n for n in D1 if len(D1[n]) != 1 or n in D0 or n in C0), resolved=sorted(n for n in D1 if n in N0), asked=sorted(N1),
               open=sorted(n for n in N1 if n not in D0 and n not in C0 and n not in D1), common=sorted(n for n in N1 if n not in D0 and n not in D1 and n in C0))
    out['ok'] = (sorted(D1) == sorted(names) and not C1 and out['twice'] == [] and out['resolved'] == RESOLVED and out['asked'] == sorted(undefined) and out['open'] == [])
    return out


def bss_set_right(was, now):
    """the normalised names of the objects with a __bss before and after: the same, 39."""
    return was == now and len(was) == len(set(was)) == N_BSS


def probe_lines_from(cmds, nn):
    """cmds = {unit: (RUN lines, EXPECT lines) of its probe}: of each unit the -M and compile lines with the output name changed only."""
    r, e = [], []
    for u in UNITS:
        runs, exps = cmds[u]
        o, w = MOD[u].out(P02, u), pout(nn, u)
        k = exps.index('EXPECT ' + o)
        a, b = runs[2 * k:2 * k + 2]
        assert len(runs) == 2 * len(exps) and a.split()[-2:] == ['-M', 'src/' + REL[u]] and b.split()[-2:] == ['-o', 'stage/' + o] and 'src/' + REL[u] in b.split()
        r += [a, b[:-len(o)] + w]
        e.append('EXPECT ' + w)
    assert not any('P1039' in l or 'P1040' in l for l in r + e)
    return r, e


def adopt_lines(base_text, p_runs, p_exps, nn):
    """the m3p1041-cc lines: the m3p1037-cc lines (prefix renamed) and then the two text-probe lines (output renamed only)."""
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
    assert (len(r), len(e)) == (BASE_N[0] + 2 * m, BASE_N[1] + m) and len(set(e)) == len(e)
    assert not any(x in l for l in r + e for x in (BASE_PREFIX, 'N1041', 'P1039', 'P1040'))
    return r, e


def unit_ok(u):
    return bool(u.get('status') == 'supported' and u.get('supported') is True and u.get('same_as_p02') is True and u.get('symbol_order_same') is True and u.get('shape_exact') is True and u.get('stderr_empty') is True
                and u.get('dep_ok') is True and u.get('cmd_status') == ['0', '0'] and (u.get('data') or {}).get('ok') is True)


def accept(S):
    return all(S.get(k) is True for k in ACCEPT_KEYS)


def readme_ok(lines, before):
    if len(lines) != 61 or len(before) != 61 or lines[:45] != before[:45] or lines[46:] != before[46:] or not lines[45].startswith(before[45]):
        return False
    tail, cnt = lines[45][len(before[45]):], lambda s: sum(l.count(s) for l in lines)
    return tail.startswith(' 텍스트 [0xf00aaf0c, 0xf00aed50)') and all(cnt(t) == 1 for t in TOK) and all(cnt(t) == 1 and t in tail for t in NEW5)


def provenance_ok(rows, hs):
    """hs = {unit: file SHA-256}."""
    if sum(TAG in '\t'.join(x) for x in rows) != len(UNITS):
        return False
    for u in UNITS:
        r = [x for x in rows if x[0] == OVL[u]]
        if not (len(r) == 1 and len(r[0]) == 7 and r[0][1] == SOURCE[u] and TAG in r[0][5] and r[0][5].endswith('file SHA-256 ' + hs[u])
                and r[0][6].split('; ') == [PROBE[u][1][0], RECN, REC, NOTE] and r[0][3] == LINES[u] and 'D024' in r[0][2]):
            return False
        if u == 'map_alloc' and not (COMMIT in r[0][2] and 'CMU' in r[0][4] and 'D017' in r[0][4] and 'Modified line' in r[0][4]):
            return False
    return True


def modifications_ok(lines):
    r = [l for l in lines if TAG in l]
    return (len(r) == len(UNITS) and all(sum(l.startswith('| 2026-12-20 | `v183.34/sparc/%s` | %s ' % (REL[u], SOURCE[u])) for l in r) == 1 for u in UNITS)
            and sum(COMMIT in l and 'vm/vm_kern.c' in l.split(' | ')[2] for l in r) == 1)


# ---- file parts ----
def texts_ok(nn):
    return all(text_right(u, rt(src(nn, u)), parts(u)) for u in UNITS)


def modules_ok():
    """what the two probe modules must have in common."""
    return XA.BASE == XF.BASE == R + 'tools/m3p1037-stage' and XA.BASE_SHA == XF.BASE_SHA and XA.FP_BASE == XF.FP_BASE and all(u in MOD[u].UNITS for u in UNITS)


def probe_manifest(nn):
    return dict(plan=1041, iteration=vid(nn), base=X.BASE, base_manifest_sha256=X.BASE_SHA, added={REL[u]: sha(src(nn, u)) for u in UNITS})


def probe_stage_check(nn):
    b, add = X.base_check(), {REL[u]: sha(src(nn, u)) for u in UNITS}
    w = P.walk(pstage(nn))
    assert texts_ok(nn) and w == dict(b, **add) and not set(add) & set(b) and json.load(open(pstage(nn) + '.manifest.json')) == probe_manifest(nn)
    return w


def cmd_probe_stage(nn):
    X.base_check()
    st = pstage(nn)
    assert texts_ok(nn) and not os.path.exists(st) and not os.path.exists(st + '.manifest.json')
    shutil.copytree(X.BASE, st, symlinks=False)
    for u in UNITS:
        q = os.path.join(st, REL[u])
        assert not os.path.exists(q)
        shutil.copyfile(src(nn, u), q)
        os.chmod(q, 0o644)
    json.dump(probe_manifest(nn), open(st + '.manifest.json', 'w'), indent=1)
    print('stage', st, len(probe_stage_check(nn)))


def probe_lines(nn):
    return probe_lines_from({u: MOD[u].commands(P02) for u in UNITS}, nn)


def lines_now():
    assert sha(BASE_CMD[0]).startswith(BASE_CMD[1])
    return adopt_lines(rt(BASE_CMD[0]), *probe_lines(ADOPT_NN), ADOPT_NN)


def evaluate(O, p, un, names, inames, dep_ok, global_ok, stderr_empty, cmd_status):
    """the judgement of the unit's own probe module (gates, L1, data check) of one object and the comparison with its p02 object."""
    X = MOD[un]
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
                             O.img.read(s['data']['addr'], s['data']['orig']) if s['data'] else b'', (c.get('sections') or {}).get('__DATA,__data'))
    u['stderr_empty'], u['dep_ok'], u['cmd_status'] = stderr_empty, dep_ok, cmd_status
    u.update(X.judge(un, True, dep_ok, cmd_status == ['0', '0'], u['gates'], u['l1'], u['placements'], u['functions'], global_ok, u['data']['ok'], stderr_empty,
                     CC.bss_relocs(ob, [x for x in ob['sections'] if x['sectname'] == '__text'][0])))
    u['shape_exact'] = shape_right(un, ob)
    u['same_as_p02'], u['symbol_order_same'] = same_as_p02(ob, dd, macho_obj.parse(rb(p02obj(un))), rb(p02obj(un)))
    return u


def p02_ok():
    """the records of plans 1039 and 1040 (pinned): each pins its p02 comparison, its parts, and through it the p02 object with its judgement."""
    ok = []
    for u in UNITS:
        M, (plan, rec, form) = MOD[u], PROBE[u]
        r = json.load(open(rec[0]))
        it = r['iterations']['p02']
        c, h = it['compare']
        q = json.load(open(c))['summary']['units'][u]
        ok.append(sha(rec[0]).startswith(rec[1]) and r['plan'] == plan and sha(c) == h and it['forms'][form] is True and it['status'][u] == 'supported'
                  and {os.path.basename(M.part(P02, b)): sha(M.part(P02, b)) for b in M.PARTS} == it['parts']
                  and q['object'] == [p02obj(u), sha(p02obj(u))] and q['status'] == 'supported')
    return all(ok)


def judge_units(O, S, rid, st, k0, outs, G_):
    """the units of the run rid (its lines from k0 on) from the stage st."""
    on, im = FA.orig_names(O)
    d = R + rid + '/out/'
    sl = [l.split() for l in open(d + '_log/status').read().splitlines()]
    S['units'] = collections.OrderedDict()
    for j, un in enumerate(UNITS):
        k = k0 + 2 * j
        la, lb = VA.log(d + '_log', k), VA.log(d + '_log', k + 1)
        dok, deps = PA.dep_ok_text(la[1].decode('latin1'), REL[un], st)
        u = evaluate(O, d + outs[un], un, on, im, dok, G_, la[0] == lb[0] == b'' and lb[1] == b'', [sl[k][1], sl[k + 1][1]])
        u['index'], u['dependencies'] = [k, k + 1], len(deps)
        sp = MOD[un].spec(un)
        u['names'] = [x for x, y, z in sp['funcs'] if x not in sp['local_text']]
        u['unnamed'] = [dict(address=hex(y), size=z, provisional_name=x) for x, y, z in sp['funcs'] if x in sp['local_text']]
        u['ok'] = unit_ok(u)
        S['units'][un] = u
    S['units_ok'] = all(v['ok'] for v in S['units'].values())


TOOLS = ('m4_sparc_fpadopt.py', 'm4_sparc_acadopt.py', 'm4_sparc_fpum.py', 'm4_sparc_fpar.py', 'm4_sparc_sptadopt.py', 'm4_sparc_pmadopt.py', 'm4_sparc_pradopt.py', 'm4_sparc_faadopt.py', 'm4_sparc_ckd.py', 'm4_sparc_ntadopt.py',
         'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')


def tool_hashes(more=()):
    here = os.path.dirname(os.path.abspath(__file__))
    return {x: sha(os.path.join(here, x)) for x in TOOLS + tuple(more)}


def show(S):
    print(json.dumps({k: S[k] for k in S if k.endswith('_ok') or k in ('run', 'stage', 'cohort', 'bss_set', 'symbols', 'supported', 'accepted')}, indent=1))
    for u, v in S['units'].items():
        print(u, v['status'], 'functions', dict(collections.Counter(f['verdict'] for f in v['functions'])), 'same as p02', v['same_as_p02'], v['symbol_order_same'], 'data', v['data'].get('length'),
              'shape', v['shape_exact'], 'deps', v['dependencies'], 'ok', v['ok'])


def cmd_probe_compare(nn, outp):
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    S['modules_ok'] = modules_ok()
    probe_stage_check(nn)
    S['stage_ok'] = True
    f = tuple(x.replace('n01', vid(nn)) for x in FP[:2])
    S['fingerprints_ok'] = rb(f[0]) == rb(f[1]) == rb(X.FP_BASE)
    S['original_ok'] = XA.original_ok(O) and XF.original_ok(O)
    S['records_ok'] = p02_ok()
    runs, exps = probe_lines(nn)
    S['run'], names = NT.integrity(prid(nn), pstage(nn))
    S['run_ok'] = all(S['run'].values())
    S['commands_ok'] = NT.runs_of(prid(nn)) == runs and ['EXPECT ' + x for x in names] == exps
    judge_units(O, S, prid(nn), pstage(nn), 0, {u: pout(nn, u) for u in UNITS}, all(S[k] for k in S if k.endswith('_ok')))
    S['texts'] = {u: [src(nn, u), sha(src(nn, u))] for u in UNITS}
    S['supported'] = all(S[k] for k in S if k.endswith('_ok'))
    files = [src(nn, u) for u in UNITS] + [p02obj(u) for u in UNITS] + [MACH + NOTICE[0], X.BASE + '.manifest.json', pstage(nn) + '.manifest.json', REC1039[0], REC1040[0], REC1037[0],
                                                                      R + 'tools/' + prid(nn) + '.cmd', R + prid(nn) + '/output.manifest'] + list(f)
    json.dump(dict(plan=1041, part='text probe', decisions=['D379'], iteration=vid(nn), run=prid(nn), inputs={x: sha(x) for x in files}, tools=tool_hashes(),
                   limits='SPARC only, compile only; a probe stage, nothing is accepted here; the texts differ from p02 by the notice and the head comments; debug '
                          'symbols are not compared', summary=S), open(outp, 'w'), indent=1)
    show(S)
    return S['supported']


def cmd_compare(outp):
    import stage_sparc as SS
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    rn, rf = json.load(open(RECN)), json.load(open(REC1037[0]))
    S['image_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    S['modules_ok'] = modules_ok()
    S['texts_ok'] = texts_ok(ADOPT_NN) and all(rb(OVL[u]) == rb(src(ADOPT_NN, u)) and [src(ADOPT_NN, u), sha(OVL[u])] == rn['summary']['texts'][u] and SS.PS1041[REL[u]] == sha(OVL[u])
                                               and os.stat(OVL[u]).st_mode & 0o777 == 0o644 and not any(os.path.exists(a + REL[u]) for a in ('07_kernel/', '07_kernel/v183.34/common/')) for u in UNITS)
    S['records_ok'] = (p02_ok() and rn['plan'] == 1041 and rn['summary']['supported'] is True and rn['iteration'] == vid(ADOPT_NN)
                       and sha(REC1037[0]).startswith(REC1037[1]) and rf['summary']['accepted'] is True)
    S['fingerprints_ok'] = {rb(p) for p in FP} == {rb(X.FP_BASE)}
    S['original_ok'] = XA.original_ok(O) and XF.original_ok(O)
    m, b = json.load(open(STAGE + '.manifest.json')), {e[0]: e for e in json.load(open(X.BASE + '.manifest.json'))['files']}
    f = {e[0]: e for e in m['files']}
    S['stage'] = dict(files=len(f), replaced=len(m['replaced']), added=len(m['added']), precheck=len(m['precheck']), manifest_sha256=sha(STAGE + '.manifest.json'))
    S['stage_ok'] = (m['plan'] == 1041 and m['test_stage'] == X.BASE and m['test_stage_manifest_sha256'] == X.BASE_SHA == sha(X.BASE + '.manifest.json')
                     and (len(f), len(m['replaced']), len(m['added'])) == (951, 73, 69) and len(m['precheck']) == 6 and all(x['ok'] for x in m['precheck'])
                     and set(f) == set(b) | set(REL.values()) and all(f[k] == b[k] for k in b) and all(f[REL[u]] == [REL[u], OVL[u], sha(OVL[u])] for u in UNITS)
                     and P.walk(STAGE) == {k: e[2] for k, e in f.items()} == probe_stage_check(ADOPT_NN))
    g, g0 = json.load(open(GATES)), json.load(open(GATES1037))
    S['gates_ok'] = g['plan'] == 1041 and set(g['gates']) == set(g0['gates']) | {'sparc1037'} and len(g['gates']) == 97 and all(v['ok'] for v in g['gates'].values())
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
    S['bss_set'] = dict(before=len(was), now=len(now), new=sorted(set(now) - set(was)))
    S['bss_set_ok'] = bss_set_right(was, now) and rf['summary']['bss_set']['now'] == N_BSS
    pr = lambda q: macho_obj.parse(rb(rd + '/out/' + q))
    named = [x for u in UNITS for x, y, z in MOD[u].spec(u)['funcs'] if x not in MOD[u].spec(u)['local_text']]
    S['symbols'] = symbols_right([(x, pr(x)) for x in names[:len(bn)]], [(OUTNAME[u], pr(OUTNAME[u])) for u in UNITS], named, [x for u in UNITS for x in MOD[u].UNDEFINED[u]])
    S['symbols_ok'] = S['symbols']['ok']
    judge_units(O, S, RUN, STAGE, n, OUTNAME, all(S[k] for k in S if k.endswith('_ok') and k not in ('cohort_ok', 'bss_set_ok', 'symbols_ok', 'gates_ok')))
    pl = R + prid(ADOPT_NN) + '/out/'
    for j, un in enumerate(UNITS):
        u = S['units'][un]
        u['file_equal_probe'] = rb(rd + '/out/' + OUTNAME[un]) == rb(pl + pout(ADOPT_NN, un))
        u['logs_equal_probe'] = all(VA.log(rd + '/out/_log', n + 2 * j + i) == VA.log(pl + '_log', 2 * j + i) for i in (0, 1))
    S['units_ok'] = S['units_ok'] and all(v['file_equal_probe'] and v['logs_equal_probe'] for v in S['units'].values())
    rows = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l]
    note = open(NOTE, encoding='ascii').read()
    S['provenance_ok'] = provenance_ok(rows, {u: sha(OVL[u]) for u in UNITS}) and all(note.count(sha(OVL[u])) == 1 for u in UNITS) and note.count(REC) == 1
    S['modifications_ok'] = modifications_ok(open('07_kernel/MODIFICATIONS.md', encoding='utf-8').read().split('\n'))
    S['readme_ok'] = readme_ok(open(README, encoding='utf-8').read().split('\n'), open(README_BEFORE, encoding='utf-8').read().split('\n'))
    dl = [l for l in open('02_plan/DECISIONS.md', encoding='utf-8') if l.startswith('| D379 | 사용자 확정 |')]
    S['decision_ok'] = len(dl) == 1 and '사용자 답 "네"' in dl[0] and '에뮬레이터는 한 파일로' in dl[0] and '새 파일 `map_alloc.c`' in dl[0] and '새 파일 하나 `fpu_sim.c`' in dl[0] and '`vm/vm_kern.c` 의 CMU 고지' in dl[0]
    S['accepted'] = accept(S)
    om, cb = [x for u in UNITS for x in S['units'][u]['names']], []
    L0 = rf['summary']['m4_ledger']
    assert (L0['accepted'], L0['by_grade']) == LEDGER_BEFORE
    acc, bg = PPA.ledger(LEDGER_BEFORE, om, cb, S['accepted'])
    S['m4_ledger'] = dict(accepted=acc, by_grade=bg, before_accepted=LEDGER_BEFORE[0], added_object_match=om, added_cbi=cb, unnamed=[x for u in UNITS for x in S['units'][u]['unnamed']])
    files = [OVL[u] for u in UNITS] + [src(ADOPT_NN, u) for u in UNITS] + [RECN, REC1039[0], REC1040[0], REC1037[0], NOTE, MACH + NOTICE[0], STAGE + '.manifest.json',
                                                                        X.BASE + '.manifest.json', GATES, GATES1037, BASE_CMD[0], R + 'tools/' + RUN + '.cmd', rd + '/output.manifest',
                                                                        R + prid(ADOPT_NN) + '/output.manifest', README_BEFORE] + list(FP)
    json.dump(dict(plan=1041, part='adoption', decisions=['D377', 'D378', 'D379'], run=RUN, stage=STAGE, inputs={x: sha(x) for x in files}, tools=tool_hashes(('stage_sparc.py', 'pre1041_tree.py')),
                   limits='SPARC only, compile only (no link, no boot); one simulator file is the user choice (D379), other divisions than the two forms of plan 1040 were not tested; '
                          'the texts are written to the original bytes (D024); map_alloc follows the steps of NeXTMach vm/vm_kern.c kmem_alloc and map_free is the statement of '
                          'kmem_free (notice in the file; the license judgement is the user choice, D017); that the SCCS text belongs to fpu_sim is an inference; thirteen functions '
                          'have no symbol in the original; file, structure, field, macro, static and variable names are provisional', summary=S), open(outp, 'w'), indent=1)
    show(S)
    print('ledger', acc, bg)
    return S['accepted']


def main():
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == 'probe-stage':
        cmd_probe_stage(check_nn(a[1]))
    elif len(a) == 2 and a[0] == 'probe-cmd':
        probe_stage_check(check_nn(a[1]))
        FA.write_cmd(prid(a[1]), 'plan 1041 (D379) %s: the lines of the plan 1039 and plan 1040 p02 runs (output renamed), from %s' % (vid(a[1]), pstage(a[1])), *probe_lines(a[1]))
    elif len(a) == 3 and a[0] == 'probe-compare':
        sys.exit(0 if cmd_probe_compare(check_nn(a[1]), a[2]) else 1)
    elif a == ['cmd']:
        FA.write_cmd(RUN, 'plan 1041 (D379): the m3p1037-cc lines (297 objects, prefix renamed) and the four lines of %s (output renamed), from %s' % (prid(ADOPT_NN), STAGE), *lines_now())
    elif len(a) == 2 and a[0] == 'compare':
        sys.exit(0 if cmd_compare(a[1]) else 1)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
