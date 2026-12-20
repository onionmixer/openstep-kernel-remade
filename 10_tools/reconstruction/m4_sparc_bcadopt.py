#!/usr/bin/env python3
"""m4_sparc_bcadopt.py -- plan 1044 (M4-SPARC-112, D382): text [0xf00bdce4, 0xf00bf194) 5,296 B, 39 functions, and the data [0xf0120550, 0xf0120ae8), as
three SPARC overlay files under 07_kernel/v183.34/sparc/src/: bsd/dev/sparc/BasicConsole.c (12 functions, the seven of an open owner among them, the user
choice), bsd/dev/sparc/FBConsole.c (23) and machdep/sparc/ev.c (4).
Text probe (nNN): each file = an own head comment + the plan 1043 p02 text of its unit from the first import on, byte for byte (form J; the unit of
BasicConsole.c was called BasicConsoleJ there, see PU).  Compiled from m3p1041-stage + the three files with the p02 command lines (output renamed, and
the source name of BasicConsole.c), before 07 is touched.
Each unit is judged with the gates (pointer words too), data check and judge of m4_sparc_bcm.py (plan 1043): only 'supported' (OBJECT_MATCH) passes; and
against its p02 object: everything outside the debug symbols equal, the symbol order too (m4_sparc_sptadopt.same_code, no serial number cut off), exactly
the expected sections, and no COMMON symbol but _master_cpu (8 B, not referred to) in ev.
Adoption: run m3p1044-cc = the m3p1041-cc lines (299 objects, output prefix renamed) + the six text-probe lines (output renamed) from m3p1044-stage.
Accepted only when the 299 objects and their logs are identical, the units equal their text-probe objects and pass again, the set of objects with a
__bss is the same, no name is defined twice, exactly the eleven names of OPEN have no definition yet, and stage, gates and document rows hold.  SPARC
only, compile only (no link, no boot).
  python3 10_tools/reconstruction/m4_sparc_bcadopt.py probe-stage NN | probe-cmd NN | probe-compare NN RECORD.json | cmd | compare RECORD.json
"""
import sys, os, re, json, collections, shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
import m5_sparc_probe as P
import m5_sparc_vuadopt as VA
import m4_sparc_bcm as X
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
import m4_sparc_fpadopt as FPA
from m5_sparc_vmkern import obj_symbols

R = '08_build/runs/'
P02 = '02'
UNITS = ('BasicConsole', 'FBConsole', 'ev')
PU = {'BasicConsole': 'BasicConsoleJ', 'FBConsole': 'FBConsole', 'ev': 'ev'}      # the probe's unit of each file; its unit BasicConsole has 5 functions only
REL = {'BasicConsole': 'src/bsd/dev/sparc/BasicConsole.c', 'FBConsole': 'src/bsd/dev/sparc/FBConsole.c', 'ev': 'src/machdep/sparc/ev.c'}
SECTS = {'BasicConsole': ['__text'], 'FBConsole': ['__text', '__data'], 'ev': ['__text', '__data']}       # exactly these sections
COMMONS = {'BasicConsole': {}, 'FBConsole': {}, 'ev': {'_master_cpu': 8}}         # exactly these COMMON symbols (kern/cpu_number.h)
OVL = {u: '07_kernel/v183.34/sparc/' + REL[u] for u in UNITS}
MAX_NN = 3
LINES = {'BasicConsole': '(none; written from the original bytes)',
         'FBConsole': '(none; written from the original bytes; compared with darwin01/kernel/bsd/dev/i386/FBConsole.c)',
         'ev': '(none; written from the original bytes; compared with darwin01/kernel/bsd/dev/ev.c)'}
NEAR = {'FBConsole': 'nearly the same as Darwin 0.1 bsd/dev/i386/FBConsole.c', 'ev': 'nearly the same as Darwin 0.1 bsd/dev/ev.c'}     # D030
REC1043 = ('09_validation/reconstruction/m4-sparc-fbconsole-1043-20261221.json', '638367af')
REC1041 = (FPA.REC, 'f386f5f6')
RECN = '09_validation/reconstruction/m4-sparc-bconn-1044-20261221.json'
REC = '09_validation/reconstruction/m4-sparc-bcon-adopt-20261221.json'
NOTE = '06_reconstruction/evidence/sparc-BasicConsole-FBConsole-ev.md'
ADOPT_NN = '01'
RUN, STAGE, PREFIX = 'm3p1044-cc', R + 'tools/m3p1044-stage', 'V1044__'
BASE_RUN, BASE_PREFIX, BASE_CMD = 'm3p1041-cc', 'V1041__', (R + 'tools/m3p1041-cc.cmd', '25ff4bca')
BASE_N, BASE_LAST = (596, 299), 'V1041__S4_067__fpu_sim.o'
OUTNAME = {'BasicConsole': 'V1044__S4_068__BasicConsole.o', 'FBConsole': 'V1044__S4_069__FBConsole.o', 'ev': 'V1044__S4_070__ev.o'}
GATES, GATES1041 = '08_build/artifacts/m3p1044/gates/gates.json', '08_build/artifacts/m3p1041/gates/gates.json'
FP = tuple('08_build/artifacts/m4p1044/%s-tools-%s.txt' % (a, b) for a in ('n01', 'full') for b in ('pre', 'post'))
README, README_BEFORE = '07_kernel/v183.34/README.md', 'scratch/p1044/README.before1044'
TOK = tuple(FPA.TOK) + tuple(FPA.NEW5)
NEW6 = tuple('`sparc/%s`' % REL[u] for u in UNITS) + ('`--plan 1044`',)
LEDGER_BEFORE = (865, {'OBJECT_MATCH': 729, 'CODE_BSS_INFERRED': 136})
RESOLVED = []                                       # no name of the 299 objects without a definition gets one here
OPEN = sorted(['_IOGetKernPort', '_kernel_pmap', '_sparcfbs'] + ['_sparcfb' + x for x in ('ClearDisplay', 'DrawRect', 'FillRect', 'InvertRect', 'MoveRect', 'RestoreMode', 'RestoreRect', 'SaveRect')])
ONLY_COMMON = ['_kernel_map', '_page_mask', '_page_shift']      # asked for here, COMMON symbols and no definition in the 299 objects
DATA_NAMES = ['_ohlfs12']                           # defined here and not a function (not counted in the ledger)
N_BSS = 39                                          # before and after this plan
SOURCE = {u: 'authored' for u in UNITS}
TAG = 'plan 1044 (D382)'
ACCEPT_KEYS = ('image_ok', 'texts_ok', 'records_ok', 'fingerprints_ok', 'original_ok', 'stage_ok', 'gates_ok', 'run_ok', 'commands_ok', 'cohort_ok', 'bss_set_ok', 'symbols_ok', 'units_ok',
               'provenance_ok', 'modifications_ok', 'readme_ok', 'decision_ok')
sha, shab, rb, rt = X.sha, SA.shab, SA.rb, SA.rt
vid = lambda nn: 'n' + nn
src = lambda nn, u: 'scratch/p1044/iter/%s/%s.c' % (vid(nn), u)
pstage = lambda nn: R + 'tools/m4p1044-%s-stage' % vid(nn)
prid = lambda nn: 'm4p1044-sparc-%s' % vid(nn)
pout = lambda nn, u: 'N1044%s__%s__%s.o' % (vid(nn), X.UNITS[PU[u]][0], u)
p02obj = lambda u: R + X.rid(P02) + '/out/' + X.out(P02, PU[u])
spec = lambda u: X.spec(PU[u])


# ---- pure parts (tested by test_m4_sparc_bcadopt.py) ----
def check_nn(nn):
    assert re.match(r'^\d\d$', nn) and 1 <= int(nn) <= MAX_NN, nn
    return nn


def parts(u):
    """what follows the head comment: the p02 parts from the first import on, byte for byte."""
    t = [rt(X.part(P02, b)) for b in X.TEXTS[PU[u]]]
    return t[0][t[0].index('#import <'):] + ''.join(t[1:])


SAY = {'BasicConsole': ('do not show which file the first seven functions', 'That they are here is a choice', 'kd_atoi() of Mach4 i386at/kd.c', 'notices are not included (license judgement: D017)', 'are provisional'),
       'FBConsole': ('The text is nearly the\n * same as Darwin 0.1 bsd/dev/i386/FBConsole.c.', 'project-authored under D027/D030', '(license judgement: D017)', 'in the foreground color', 'not reconstructed\n * yet',
                     'are provisional'),
       'ev': ('The text is nearly the\n * same as Darwin 0.1 bsd/dev/ev.c.', 'D027/D030', 'judgement: D017)', 'does not give back the\n * wired kernel memory', 'are provisional')}


def text_right(u, t, body):
    """one head comment with the statements of SAY, without a copyright line, then the p02 parts.  LF, ASCII."""
    if not (t.endswith('\n */\n\n' + body) and t.count(body) == 1 and t.isascii() and '\r' not in t and 'probe' not in t):
        return False
    top = '/*\n * %s.c -- ' % u
    com = t[len(top):len(t) - len(body)]
    return t.startswith(top) and 'Copyright' not in t and com.count('*/') == 1 and '/*' not in com and all(x in com for x in SAY[u])


def same_as_p02(new, nd, old, od):
    """(everything outside the debug symbols equal and no serial number cut off in either, symbol order equal)."""
    ok, order = SA.same_code((new, nd), (old, od))
    return ok and SA.code_view(new, nd)[1] == SA.code_view(old, od)[1] == 0, order


def shape_right(un, ob):
    """exactly the expected sections, each once and not empty; exactly the expected COMMON symbols, external, and no relocation that refers to one."""
    com = [(i, y) for i, y in enumerate(ob['symbols']) if y['kind'] == 'COMMON' and not y['stab']]
    ix = {i for i, y in com}
    return ([x['sectname'] for x in ob['sections']] == SECTS[un] and all(x['size'] for x in ob['sections'])
            and sorted((y['name'], y['value'], y['ext']) for i, y in com) == sorted((n, z, True) for n, z in COMMONS[un].items())
            and not any(r.get('extern') and r.get('symbolnum') in ix for x in ob['sections'] for r in x.get('relocs', [])))


def symbol_tables(objs):
    """(name: objects with a section or absolute definition, name: (object, size) of COMMON symbols, name: objects that only ask for it) of external symbols."""
    D, C, N = (collections.defaultdict(list) for _ in range(3))
    for n, ob in objs:
        for y in ob['symbols']:
            if y['stab'] or not y['ext']:
                continue
            assert y['kind'] in ('SECT', 'ABS', 'COMMON', 'UNDF'), (n, y['name'], y['kind'])
            (C if y['kind'] == 'COMMON' else N if y['kind'] == 'UNDF' else D)[y['name']].append((n, y['value']) if y['kind'] == 'COMMON' else n)
    return D, C, N


def symbols_right(old, new, names, undefined, commons):
    """old, new = (name, object) lists: the new objects define exactly names, no old object defines, has as COMMON or asks for one of them (RESOLVED: none);
    the new COMMON symbols are exactly commons = [(name, object, size)], which the old objects have with the same size and do not define; of the names the
    new objects ask for exactly OPEN have neither a definition nor a COMMON symbol and exactly ONLY_COMMON have the latter alone."""
    D0, C0, N0 = symbol_tables(old)
    D1, C1, N1 = symbol_tables(new)
    out = dict(defined=len(D1), twice=sorted(n for n in D1 if len(D1[n]) != 1 or n in D0 or n in C0), resolved=sorted(n for n in D1 if n in N0), asked=sorted(N1),
               open=sorted(n for n in N1 if n not in D0 and n not in C0 and n not in D1), common=sorted(n for n in N1 if n not in D0 and n not in D1 and n in C0),
               new_common=sorted([n, o, z] for n, v in C1.items() for o, z in v), common_before={n: [len(C0.get(n, ())), sorted({z for o, z in C0.get(n, ())})] for n in C1})
    out['ok'] = (sorted(D1) == sorted(names) and out['twice'] == [] and out['resolved'] == RESOLVED and out['asked'] == sorted(undefined) and out['open'] == OPEN and out['common'] == ONLY_COMMON
                 and out['new_common'] == sorted(list(c) for c in commons) and all({z for o, z in C0.get(n, ())} == {z0} and n not in D0 and n not in D1 for n, o, z0 in commons))
    return out


def bss_set_right(was, now):
    """the normalised names of the objects with a __bss before and after: the same, 39."""
    return was == now and len(was) == len(set(was)) == N_BSS


def probe_lines_from(runs, exps, nn):
    """of each unit of form J the -M and compile lines of the p02 run; the output name changed, and the source name where the unit had another one."""
    assert len(runs) == 2 * len(exps)
    r, e = [], []
    for u in UNITS:
        o, w, f, g = X.out(P02, PU[u]), pout(nn, u), 'src/' + X.rel(PU[u]), 'src/' + REL[u]
        k = exps.index('EXPECT ' + o)
        a, b = runs[2 * k].split(' '), runs[2 * k + 1].split(' ')
        assert (f == g) == (u == PU[u]) and a[-2:] == ['-M', f] and a.count(f) == 1 and b[-4:] == ['-c', f, '-o', 'stage/' + o] and b.count(f) == 1
        r += [' '.join(a[:-1] + [g]), ' '.join(b[:-3] + [g, '-o', 'stage/' + w])]
        e.append('EXPECT ' + w)
    assert not any('P1043' in l or 'BasicConsoleJ' in l for l in r + e)
    return r, e


def adopt_lines(base_text, p_runs, p_exps, nn):
    """the m3p1044-cc lines: the m3p1041-cc lines (prefix renamed) and then the six text-probe lines (output renamed only)."""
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
    assert not any(x in l for l in r + e for x in (BASE_PREFIX, 'N1044', 'P1043', 'BasicConsoleJ'))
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
    return tail.startswith(' 텍스트 [0xf00bdce4, 0xf00bf194)') and all(cnt(t) == 1 for t in TOK) and all(cnt(t) == 1 and t in tail for t in NEW6)


def provenance_ok(rows, hs):
    """hs = {unit: file SHA-256}."""
    if sum(TAG in '\t'.join(x) for x in rows) != len(UNITS):
        return False
    for u in UNITS:
        r = [x for x in rows if x[0] == OVL[u]]
        if not (len(r) == 1 and len(r[0]) == 7 and r[0][1] == SOURCE[u] and TAG in r[0][5] and r[0][5].endswith('file SHA-256 ' + hs[u])
                and r[0][6].split('; ') == [REC1043[0], RECN, REC, NOTE] and r[0][3] == LINES[u] and 'D024' in r[0][2] and 'D017' in r[0][4]):
            return False
        if not (NEAR[u] in r[0][4] and 'D030' in r[0][4] if u in NEAR else 'kd_atoi' in r[0][4]):
            return False
    return True


def modifications_ok(lines):
    r = [l for l in lines if TAG in l]
    mine = {u: [l for l in r if l.startswith('| 2026-12-21 | `v183.34/sparc/%s` | %s ' % (REL[u], SOURCE[u]))] for u in UNITS}
    return len(r) == len(UNITS) and all(len(mine[u]) == 1 and NEAR.get(u, 'kd_atoi') in mine[u][0] for u in UNITS)


# ---- file parts ----
def texts_ok(nn):
    return all(text_right(u, rt(src(nn, u)), parts(u)) for u in UNITS)


def probe_manifest(nn):
    return dict(plan=1044, iteration=vid(nn), base=X.BASE, base_manifest_sha256=X.BASE_SHA, added={REL[u]: sha(src(nn, u)) for u in UNITS})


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
    return probe_lines_from(*X.commands(P02), nn)


def lines_now():
    assert sha(BASE_CMD[0]).startswith(BASE_CMD[1])
    return adopt_lines(rt(BASE_CMD[0]), *probe_lines(ADOPT_NN), ADOPT_NN)


def dep_inside(text):
    """every path of the -M output stays in src/ when it is read as a path."""
    return all(os.path.normpath(x).startswith('src/') for x in text.replace('\\\n', ' ').split() if not x.endswith(':'))


def evaluate(O, p, un, names, inames, dep_ok, global_ok, stderr_empty, cmd_status):
    """the judgement of the probe module (gates with the pointer words, L1, data check) of one object and the comparison with its p02 object."""
    pu, dd = PU[un], rb(p)
    ob = macho_obj.parse(dd)
    s, syms, tg = X.spec(pu), obj_symbols(ob), FBM.reloc_targets(ob, dd)
    u = collections.OrderedDict(object=[p, shab(dd)], sections=[[x['segname'], x['sectname'], x['size'], x.get('nreloc')] for x in ob['sections']])
    u['gates'] = X.gates(ob, syms, pu, names, inames, tg, O.img.read(s['funcs'][0][1], X.MDC.size_of(s['funcs'])))
    u['gates']['pointer_fields_ok'] = X.pointer_fields_ok(ob, dd, pu)
    u['targets_outside'] = [list(t) for t in tg if not t[5]][:20]
    sn = {x['index']: '%s,%s' % (x['segname'], x['sectname']) for x in ob['sections']}
    c = O.mod.compare(O.img, p, {k: int(v, 16) for k, v in X.want_places(pu).items()}, None, {'__TEXT,__text'})
    u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    u['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
    u['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], image_range=f['image_range'], verdict=f['verdict'], bytes=f['byte_differences'],
                           refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified']), data_sections={sn[k]: v for k, v in sorted(f['data_sections'].items())})
                      for f in c['functions']]
    ds = [x for x in ob['sections'] if (x['segname'], x['sectname']) == ('__DATA', '__data')]
    u['data'] = X.data_check(pu, dd[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if len(ds) == 1 else None, ds[0]['relocs'] if len(ds) == 1 else [],
                             O.img.read(s['data']['addr'], s['data']['orig']) if s['data'] else b'', (c.get('sections') or {}).get('__DATA,__data'))
    u['stderr_empty'], u['dep_ok'], u['cmd_status'] = stderr_empty, dep_ok, cmd_status
    u.update(X.judge(pu, True, dep_ok, cmd_status == ['0', '0'], u['gates'], u['l1'], u['placements'], u['functions'], global_ok, u['data']['ok'], stderr_empty,
                     CC.bss_relocs(ob, [x for x in ob['sections'] if x['sectname'] == '__text'][0])))
    u['shape_exact'] = shape_right(un, ob)
    u['same_as_p02'], u['symbol_order_same'] = same_as_p02(ob, dd, macho_obj.parse(rb(p02obj(un))), rb(p02obj(un)))
    return u


def p02_ok():
    """the record of plan 1043 (pinned) pins its p02 comparison and its parts, and through it the p02 objects with their judgement."""
    r = json.load(open(REC1043[0]))
    it = r['iterations']['p02']
    c, h = it['compare']
    q = json.load(open(c))['summary']['units']
    return (sha(REC1043[0]).startswith(REC1043[1]) and r['plan'] == 1043 and sha(c) == h and it['forms']['J'] is True and sorted(PU.values()) == sorted(X.FORMS['J'])
            and {os.path.basename(X.part(P02, b)): sha(X.part(P02, b)) for b in X.PARTS} == it['parts']
            and all(it['status'][PU[u]] == 'supported' == q[PU[u]]['status'] and q[PU[u]]['object'] == [p02obj(u), sha(p02obj(u))] for u in UNITS))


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
        dok = dok and dep_inside(la[1].decode('latin1'))
        u = evaluate(O, d + outs[un], un, on, im, dok, G_, la[0] == lb[0] == b'' and lb[1] == b'', [sl[k][1], sl[k + 1][1]])
        u['index'], u['dependencies'] = [k, k + 1], len(deps)
        sp = spec(un)
        u['names'] = [x for x, y, z in sp['funcs'] if x not in sp['local_text']]
        u['unnamed'] = [dict(address=hex(y), size=z, provisional_name=x) for x, y, z in sp['funcs'] if x in sp['local_text']]
        u['ok'] = unit_ok(u)
        S['units'][un] = u
    S['units_ok'] = all(v['ok'] for v in S['units'].values())


TOOLS = ('m4_sparc_bcadopt.py', 'm4_sparc_bcm.py', 'm4_sparc_fpadopt.py', 'm4_sparc_acadopt.py', 'm4_sparc_sptadopt.py', 'm4_sparc_pmadopt.py', 'm4_sparc_pradopt.py', 'm4_sparc_faadopt.py', 'm4_sparc_ckd.py', 'm4_sparc_ntadopt.py',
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
    probe_stage_check(nn)
    S['stage_ok'] = True
    f = tuple(x.replace('n01', vid(nn)) for x in FP[:2])
    S['fingerprints_ok'] = rb(f[0]) == rb(f[1]) == rb(X.FP_BASE)
    S['original_ok'] = X.original_ok(O)
    S['records_ok'] = p02_ok()
    runs, exps = probe_lines(nn)
    S['run'], names = NT.integrity(prid(nn), pstage(nn))
    S['run_ok'] = all(S['run'].values())
    S['commands_ok'] = NT.runs_of(prid(nn)) == runs and ['EXPECT ' + x for x in names] == exps
    judge_units(O, S, prid(nn), pstage(nn), 0, {u: pout(nn, u) for u in UNITS}, all(S[k] for k in S if k.endswith('_ok')))
    S['texts'] = {u: [src(nn, u), sha(src(nn, u))] for u in UNITS}
    S['supported'] = all(S[k] for k in S if k.endswith('_ok'))
    files = [src(nn, u) for u in UNITS] + [p02obj(u) for u in UNITS] + [X.BASE + '.manifest.json', pstage(nn) + '.manifest.json', REC1043[0], REC1041[0],
                                                                      R + 'tools/' + prid(nn) + '.cmd', R + prid(nn) + '/output.manifest'] + list(f)
    json.dump(dict(plan=1044, part='text probe', decisions=['D382'], iteration=vid(nn), run=prid(nn), inputs={x: sha(x) for x in files}, tools=tool_hashes(),
                   limits='SPARC only, compile only; a probe stage, nothing is accepted here; the texts differ from p02 by the head comments and the source name of BasicConsole.c; debug '
                          'symbols are not compared', summary=S), open(outp, 'w'), indent=1)
    show(S)
    return S['supported']


def cmd_compare(outp):
    import stage_sparc as SS
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    rn, rf = json.load(open(RECN)), json.load(open(REC1041[0]))
    S['image_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    S['texts_ok'] = texts_ok(ADOPT_NN) and all(rb(OVL[u]) == rb(src(ADOPT_NN, u)) and [src(ADOPT_NN, u), sha(OVL[u])] == rn['summary']['texts'][u] and SS.PS1044[REL[u]] == sha(OVL[u])
                                               and os.stat(OVL[u]).st_mode & 0o777 == 0o644 and not any(os.path.exists(a + REL[u]) for a in ('07_kernel/', '07_kernel/v183.34/common/')) for u in UNITS)
    S['records_ok'] = (p02_ok() and rn['plan'] == 1044 and rn['summary']['supported'] is True and rn['iteration'] == vid(ADOPT_NN)
                       and sha(REC1041[0]).startswith(REC1041[1]) and rf['summary']['accepted'] is True)
    S['fingerprints_ok'] = {rb(p) for p in FP} == {rb(X.FP_BASE)}
    S['original_ok'] = X.original_ok(O)
    m, b = json.load(open(STAGE + '.manifest.json')), {e[0]: e for e in json.load(open(X.BASE + '.manifest.json'))['files']}
    f = {e[0]: e for e in m['files']}
    S['stage'] = dict(files=len(f), replaced=len(m['replaced']), added=len(m['added']), precheck=len(m['precheck']), manifest_sha256=sha(STAGE + '.manifest.json'))
    S['stage_ok'] = (m['plan'] == 1044 and m['test_stage'] == X.BASE and m['test_stage_manifest_sha256'] == X.BASE_SHA == sha(X.BASE + '.manifest.json')
                     and (len(f), len(m['replaced']), len(m['added'])) == (954, 73, 72) and len(m['precheck']) == 9 and all(x['ok'] for x in m['precheck'])
                     and set(f) == set(b) | set(REL.values()) and all(f[k] == b[k] for k in b) and all(f[REL[u]] == [REL[u], OVL[u], sha(OVL[u])] for u in UNITS)
                     and P.walk(STAGE) == {k: e[2] for k, e in f.items()} == probe_stage_check(ADOPT_NN))
    g, g0 = json.load(open(GATES)), json.load(open(GATES1041))
    S['gates_ok'] = g['plan'] == 1044 and set(g['gates']) == set(g0['gates']) | {'sparc1041'} and len(g['gates']) == 98 and all(v['ok'] for v in g['gates'].values())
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
    named = [x for u in UNITS for x, y, z in spec(u)['funcs'] if x not in spec(u)['local_text']] + DATA_NAMES
    S['symbols'] = symbols_right([(x, pr(x)) for x in names[:len(bn)]], [(OUTNAME[u], pr(OUTNAME[u])) for u in UNITS], named, {x for u in UNITS for x in X.UNDEFINED[PU[u]]},
                                 [(n, OUTNAME[u], z) for u in UNITS for n, z in COMMONS[u].items()])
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
    dl = [l for l in open('02_plan/DECISIONS.md', encoding='utf-8') if l.startswith('| D382 | 사용자 확정 |')]
    S['decision_ok'] = len(dl) == 1 and '사용자 답 "신중하게 진행하세요"' in dl[0] and '`BasicConsole.c`(소속을 모르는 7개 포함)' in dl[0] and 'p02 의 꼴 J' in dl[0] and all('`%s`' % REL[u][4:] in dl[0] for u in UNITS)
    S['accepted'] = accept(S)
    om, cb = [x for u in UNITS for x in S['units'][u]['names']], []
    L0 = rf['summary']['m4_ledger']
    assert (L0['accepted'], L0['by_grade']) == LEDGER_BEFORE
    acc, bg = PPA.ledger(LEDGER_BEFORE, om, cb, S['accepted'])
    S['m4_ledger'] = dict(accepted=acc, by_grade=bg, before_accepted=LEDGER_BEFORE[0], added_object_match=om, added_cbi=cb, unnamed=[x for u in UNITS for x in S['units'][u]['unnamed']])
    files = [OVL[u] for u in UNITS] + [src(ADOPT_NN, u) for u in UNITS] + [RECN, REC1043[0], REC1041[0], NOTE, STAGE + '.manifest.json',
                                                                        X.BASE + '.manifest.json', GATES, GATES1041, BASE_CMD[0], R + 'tools/' + RUN + '.cmd', rd + '/output.manifest',
                                                                        R + prid(ADOPT_NN) + '/output.manifest', README_BEFORE] + list(FP)
    json.dump(dict(plan=1044, part='adoption', decisions=['D381', 'D382'], run=RUN, stage=STAGE, inputs={x: sha(x) for x in files}, tools=tool_hashes(('stage_sparc.py', 'pre1044_tree.py')),
                   limits='SPARC only, compile only (no link, no boot); that the seven functions con_null0 to con_null2 are in BasicConsole.c is the user choice (D382), the bytes do '
                          'not decide it; the texts are written to the original bytes (D024); FBConsole.c and ev.c are nearly the same as the Darwin 0.1 files and have no notice '
                          '(D030); is_upper, is_lower and get_number do the same as three functions of Mach4 i386at/kd.c, without its notices (the license judgement is the user '
                          'choice, D017); eleven names have no definition in the objects so far; 33 functions have no symbol in the original; file, structure, field, macro, static '
                          'and variable names are provisional', summary=S), open(outp, 'w'), indent=1)
    show(S)
    print('ledger', acc, bg)
    return S['accepted']


def main():
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == 'probe-stage':
        cmd_probe_stage(check_nn(a[1]))
    elif len(a) == 2 and a[0] == 'probe-cmd':
        probe_stage_check(check_nn(a[1]))
        FA.write_cmd(prid(a[1]), 'plan 1044 (D382) %s: the lines of form J of the plan 1043 p02 run (output and one source name renamed), from %s' % (vid(a[1]), pstage(a[1])), *probe_lines(a[1]))
    elif len(a) == 3 and a[0] == 'probe-compare':
        sys.exit(0 if cmd_probe_compare(check_nn(a[1]), a[2]) else 1)
    elif a == ['cmd']:
        FA.write_cmd(RUN, 'plan 1044 (D382): the m3p1041-cc lines (299 objects, prefix renamed) and the six lines of %s (output renamed), from %s' % (prid(ADOPT_NN), STAGE), *lines_now())
    elif len(a) == 2 and a[0] == 'compare':
        sys.exit(0 if cmd_compare(a[1]) else 1)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
