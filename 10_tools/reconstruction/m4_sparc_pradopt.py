#!/usr/bin/env python3
"""m4_sparc_pradopt.py -- plan 1035 (M4-SPARC-103, D373): text [0xf00aed50, 0xf00b060c) 6,332 B, 66 functions, as two SPARC overlay files
under 07_kernel/v183.34/sparc/src/machdep/sparc/: prom.c (65 functions) and atou.c (form F2 of plan 1034, the user choice).
Text probe (nNN): prom.c = the notices of NeXTMach stand/prf.c (CMU, BSD) and stand/sys.c (BSD, HISTORY) + its own head (the declarations of the plan
1034 p02 shared head that the file needs) + the p02 R body byte for byte; atou.c = its own head + the p02 U body.  Compiled from m3p1032-stage + the
two files with the p02 command lines (output renamed), before 07 is touched.
Judged with the plan 1034 gates, data check and judge (m4_sparc_promm.py), and against the p02 objects: everything outside the debug symbols equal
(m4_sparc_sptadopt.same_code; the serial numbers of the five static names in __bss are cut off).
The __bss of prom.o (552 B, five statics): zerofill_sparc.py solves the 17 instruction references without any exception; the overlap with the 38
earlier places is checked here, because that tool does not do it for SPARC (plan 1035.5).
Adoption: run m3p1035-cc = the m3p1032-cc lines (294 objects, output prefix renamed) + the four text-probe lines (output renamed) from m3p1035-stage.
Accepted only when the 294 objects and their logs are identical, the two units equal their text-probe objects and pass again, the set of objects with
a __bss grows by prom only, and stage, gates, notices and document rows hold.  SPARC only, compile only (no link, no boot).
  python3 10_tools/reconstruction/m4_sparc_pradopt.py probe-stage NN | probe-cmd NN | probe-compare NN RECORD.json | cmd | compare RECORD.json
"""
import sys, os, re, json, collections, shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
import m5_sparc_probe as P
import m5_sparc_vuadopt as VA
import m5_sparc_minimon as MM
import m4_sparc_promm as X
import m4_sparc_fbm as FBM
import m4_sparc_maadopt as MAA
import m4_sparc_ntadopt as NT
import m4_sparc_ksadopt as KSA
import m4_sparc_ccadopt as CC
import m4_sparc_ppadopt as PPA
import m4_sparc_faadopt as FA
import m4_sparc_srmadopt as G
import m4_sparc_sptadopt as SA
import m4_sparc_pmadopt as PA
import zerofill_sparc as Z
from m5_sparc_vmkern import obj_symbols

R = '08_build/runs/'
P02 = '02'
UNITS = ('prom', 'atou')
BSS_UNIT = 'prom'
REL = {u: X.rel(u) for u in UNITS}
OVL = {u: '07_kernel/v183.34/sparc/' + REL[u] for u in UNITS}
MAX_NN = 3
N_STATIC = {'prom': 5, 'atou': 0}                   # names whose serial number is cut off in the comparison with p02
NEED = ('romp', 'obp_romvec_version', 'strcmp', 'strncpy', 'strrchr', 'bcopy', 'montrap', 'flush_windows', 'panic', 'path_to_devi', 'get_part_from_path',
        'prom_getproplen', 'prom_getprop', 'prom_nextnode', 'prom_getnode_byname', 'prom_strcmp', 'prom_getphandle', 'prom_mayget', 'prom_printf', 'prom_printn',
        'prom_putchar', 'prom_panic')               # what prom.c declares: outside names, and functions used before their definition (plan 1035.5)
MACH = '01_resources/upstream/nextmach/mk-108.1/stand/'
NOTICE = (('prf.c', 2, 37), ('prf.c', 40, 46), ('sys.c', 1, 7), ('sys.c', 9, 16))
MODIFIED = '/* Modified 2026-12-20: see 07_kernel/MODIFICATIONS.md */'
COMMIT = 'f6bdb9c3268f0eadc545d41bcc0564453b17001e'
LINES = ('mk-108.1/stand/prf.c:2-37, 40-46 (notices), 74-236 (prf: prom_printf), 251-269 (printn: prom_printn)', 'mk-108.1/stand/sys.c:1-7, 9-16 (notice, HISTORY), 721-730 (strcmp: prom_strcmp)')
REC1034 = ('09_validation/reconstruction/m4-sparc-prom-1034-20261220.json', '9aa002b0')
REC1032 = (PA.REC, 'da431b17')
RECN = '09_validation/reconstruction/m4-sparc-promn-1035-20261220.json'
REC = '09_validation/reconstruction/m4-sparc-prom-adopt-20261220.json'
NOTE = '06_reconstruction/evidence/sparc-prom_atou.md'
ADOPT_NN = '01'
RUN, STAGE, PREFIX = 'm3p1035-cc', R + 'tools/m3p1035-stage', 'V1035__'
BASE_RUN, BASE_PREFIX, BASE_CMD = 'm3p1032-cc', 'V1032__', (R + 'tools/m3p1032-cc.cmd', '6128e96a')
BASE_N, BASE_LAST = (586, 294), 'V1032__S4_062__pmap.o'
OUTNAME = {u: 'V1035__S4_%03d__%s.o' % (63 + i, u) for i, u in enumerate(UNITS)}
GATES, GATES1032 = '08_build/artifacts/m3p1035/gates/gates.json', '08_build/artifacts/m3p1032/gates/gates.json'
FP = tuple('08_build/artifacts/m4p1035/%s-tools-%s.txt' % (a, b) for a in ('n01', 'full') for b in ('pre', 'post'))
README, README_BEFORE = '07_kernel/v183.34/README.md', 'scratch/p1035/README.before1035'
TOK = tuple(PA.TOK) + tuple(PA.NEW2)
NEW3 = tuple('`sparc/%s`' % REL[u] for u in UNITS) + ('`--plan 1035`',)
LEDGER_BEFORE = (734, {'OBJECT_MATCH': 662, 'CODE_BSS_INFERRED': 72})
N_BSS = 38                                          # before this plan; prom is the 39th
SOURCE = {'prom': 'authored+nextmach', 'atou': 'authored'}
TAG = 'plan 1035 (D373)'
ACCEPT_KEYS = ('image_ok', 'texts_ok', 'records_ok', 'fingerprints_ok', 'original_ok', 'stage_ok', 'gates_ok', 'run_ok', 'commands_ok', 'cohort_ok', 'bss_set_ok', 'units_ok',
               'provenance_ok', 'modifications_ok', 'readme_ok', 'decision_ok')
sha, shab, rb, rt = X.sha, SA.shab, SA.rb, SA.rt
vid = lambda nn: 'n' + nn
src = lambda nn, u: 'scratch/p1035/iter/%s/%s.c' % (vid(nn), u)
pstage = lambda nn: R + 'tools/m4p1035-%s-stage' % vid(nn)
prid = lambda nn: 'm4p1035-sparc-%s' % vid(nn)
pout = lambda nn, u: 'N1035%s__%s__%s.o' % (vid(nn), X.UNITS[u][0], u)
p02obj = lambda u: R + X.rid(P02) + '/out/' + X.out(P02, u)


# ---- pure parts (tested by test_m4_sparc_pradopt.py) ----
def check_nn(nn):
    assert re.match(r'^\d\d$', nn) and 1 <= int(nn) <= MAX_NN, nn
    return nn


def notices():
    """the four comment blocks of the two NeXTMach files, byte for byte."""
    out = []
    for f, a, b in NOTICE:
        t = '\n'.join(rt(MACH + f).split('\n')[a - 1:b])
        assert t.startswith('/*') and t.endswith('\n */') and t.count('*/') == 1
        out.append(t)
    return out


def declared(head):
    """the names that the extern lines of a head declare."""
    t = re.sub(r'/\*.*?\*/', ' ', head, flags=re.S).replace('(char *, ...)', '()')
    return [re.findall(r'\w+', q.replace('()', ''))[-1] for st in re.findall(r'(?m)^extern[^;]*;', t) for q in st[:-1].split(',')]


def texts_right(t, head, bodies):
    """t = {unit: text}.  prom.c: the notices first (with the Modified line after the CMU one), each once, the R body at the end, once; before the body
    only lines of the p02 head outside the extern lines, and the extern declarations exactly NEED, with their p02 types; atou.c: no notice, the one
    import, the U body.  LF, ASCII."""
    n = notices()
    p, a = t['prom'], t['atou']
    for x, b in ((p, bodies['R']), (a, bodies['U'])):
        if not (x.endswith('\n\n' + b) and x.count(b) == 1 and x.isascii() and '\r' not in x and 'probe' not in x and 'shared head' not in x):
            return False
    if not (p.startswith('\n\n'.join([n[0], MODIFIED] + n[1:]) + '\n\n/*\n * prom.c -- ') and all(p.count(x) == 1 for x in n) and p.count('Copyright') == 3 and 'Copyright' not in a):
        return False
    com = p[p.index(' * prom.c -- '):p.index('#import')]
    if not all(x in com for x in ('prom_printf() and prom_printn() follow prf() and printn()', 'prom_strcmp() is close to strcmp()')):
        return False
    hp, plain = p[:len(p) - len(bodies['R'])], lambda h: [l for l in SA.code_lines(h) if not l.startswith('extern')]
    typ = lambda h: {q: re.match(r'extern (struct \w+|\w+)\s', l).group(1) + ('*' if re.search(r'\*%s\b' % q, l) else '') + ('...' if '%s(char *, ...)' % q in l else '')
                     for l in SA.code_lines(h) if l.startswith('extern') for q in declared(l)}
    th, tp = typ(head), typ(hp)
    return (plain(hp) == plain(head) and sorted(declared(hp)) == sorted(NEED) and all(th[q] == tp[q] for q in NEED)
            and SA.code_lines(a[:len(a) - len(bodies['U'])]) == ['#import <sys/types.h>'])


def same_as_p02(u, new, nd, old, od):
    """(everything outside the debug symbols equal, with the serial numbers of exactly the five statics cut off; symbol order equal)."""
    ok, order = SA.same_code((new, nd), (old, od))
    return ok and SA.code_view(new, nd)[1] == SA.code_view(old, od)[1] == N_STATIC[u], order


def probe_lines_from(runs, exps, nn):
    """the first four p02 lines (-M and compile of the two single units) with the output names changed only."""
    n = len(UNITS)
    r, e = list(runs[:2 * n]), list(exps[:n])
    for j, u in enumerate(UNITS):
        o, w = X.out(P02, u), pout(nn, u)
        assert r[2 * j].split()[-2:] == ['-M', 'src/' + REL[u]] and r[2 * j + 1].split()[-2:] == ['-o', 'stage/' + o] and e[j] == 'EXPECT ' + o
        assert 'src/' + REL[u] in r[2 * j + 1].split()
        r[2 * j + 1] = r[2 * j + 1][:-len(o)] + w
        e[j] = 'EXPECT ' + w
    assert not any('P1034' in l for l in r + e)
    return r, e


def adopt_lines(base_text, p_runs, p_exps, nn):
    """the m3p1035-cc lines: the m3p1032-cc lines (prefix renamed) and then the four text-probe lines (output renamed only)."""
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
    assert not any(x in l for l in r + e for x in (BASE_PREFIX, 'N1035', 'P1034'))
    return r, e


def want_status(u):
    return X.BSS_STATUS if u == BSS_UNIT else 'supported'


def bss_judge(z, l1_place, others):
    """plan 1035.2: the zerofill_sparc analysis z must have no problem, a unique solution and all its checks; the place is the plan 1034 one and the L1
    one; no overlap with the earlier places; the negative check detects the change."""
    c = collections.OrderedDict()
    c['no_problem'] = z['problems'] == [] and z['solve'] == 'unique'
    c['tool_checks'] = len(z.get('checks') or {}) == 7 and all(z['checks'].values())
    c['references'] = (z['references'], dict(z['kinds'])) == (17, {'LO10 local': 10, 'HI22 local': 7})
    c['section'] = (z['section']['size'], z['section']['align']) == (X.B1 - X.B0, 4)
    c['expected_place'] = list(z.get('candidate') or []) == [X.B0, X.B1] and l1_place == X.B0
    ov = MM.overlaps((X.B0, X.B1), others)
    c['no_overlap'] = ov == [] and len(others) == N_BSS
    con = Z.conclude(all(c.values()), (z.get('negative_check') or {}).get('detected') is True)
    return dict(candidate=[hex(X.B0), hex(X.B1)] if c['expected_place'] else None, checks=c, analysis={k: v for k, v in z.items() if k != 'records'}, overlapping=ov, against=len(others),
                neighbours=KSA.neighbours((X.B0, X.B1), others), conclusion=con, ok=con == 'reference-inferred', classification='CODE+BSS_INFERRED' if con == 'reference-inferred' else None)


def unit_ok(un, u):
    c = u.get('status') == want_status(un) and u.get('same_as_p02') is True and u.get('stderr_empty') is True and u.get('dep_ok') is True and u.get('cmd_status') == ['0', '0'] \
        and (u.get('data') or {}).get('ok') is True
    if un == BSS_UNIT:
        return bool(c and u.get('bss_only_unverified') is True and (u.get('bss') or {}).get('ok') is True and u['bss'].get('classification') == 'CODE+BSS_INFERRED')
    return bool(c and u.get('supported') is True and u.get('bss') is None)


def accept(S):
    return all(S.get(k) is True for k in ACCEPT_KEYS)


def readme_ok(lines, before):
    if len(lines) != 61 or len(before) != 61 or lines[:45] != before[:45] or lines[46:] != before[46:] or not lines[45].startswith(before[45]):
        return False
    tail, cnt = lines[45][len(before[45]):], lambda s: sum(l.count(s) for l in lines)
    return tail.startswith(' 텍스트 [0xf00aed50, 0xf00b060c)') and all(cnt(t) == 1 for t in TOK) and all(cnt(t) == 1 and t in tail for t in NEW3)


def provenance_ok(rows, shas):
    """shas = {unit: file SHA-256}."""
    ok = set(shas) == set(UNITS) and sum(TAG in '\t'.join(x) for x in rows) == 2
    for u, h in shas.items():
        r = [x for x in rows if x[0] == OVL[u]]
        ok = ok and len(r) == 1 and len(r[0]) == 7 and r[0][1] == SOURCE[u] and TAG in r[0][5] and r[0][5].endswith('file SHA-256 ' + h) and r[0][6].split('; ') == [REC1034[0], RECN, REC, NOTE]
        ok = ok and (u != 'prom' or (COMMIT in r[0][2] and all(x in r[0][3] for x in LINES) and 'CMU' in r[0][4] and 'D017' in r[0][4]))
    return bool(ok)


def modifications_ok(lines):
    r = [l for l in lines if TAG in l]
    return len(r) == 2 and all(sum('`v183.34/sparc/%s`' % REL[u] in l for l in r) == 1 for u in UNITS) and all(l.startswith('| 2026-12-20 | ') for l in r) \
        and all(x in l for l in r if REL['prom'] in l.split(' | ')[1] for x in (COMMIT, 'stand/prf.c', 'stand/sys.c'))


# ---- file parts ----
def bodies():
    return {b: rt(X.part(P02, b)).lstrip('\n') for b in X.PARTS}


def texts_ok(nn):
    return texts_right({u: rt(src(nn, u)) for u in UNITS}, rt(X.part(P02, X.HEAD)), bodies())


def probe_manifest(nn):
    return dict(plan=1035, iteration=vid(nn), base=X.BASE, base_manifest_sha256=X.BASE_SHA, added={REL[u]: sha(src(nn, u)) for u in UNITS})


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


def others38():
    """the 38 earlier __bss places: the 37 of plan 1028's comparison and its sparc_init one."""
    b = json.load(open(G.REC))['summary']['units'][G.BSS_UNIT]['bss']
    assert b['classification'] == 'CODE+BSS_INFERRED'
    o = G.others37() + [(int(b['candidate'][0], 16), int(b['candidate'][1], 16), G.OUTNAME[G.BSS_UNIT])]
    assert len(o) == N_BSS == len({KSA.norm(x[2]) for x in o})
    return o


def evaluate(O, p, un, names, inames, dep_ok, global_ok, stderr_empty, cmd_status):
    """the plan 1034 judgement (gates, L1, data check) of one object, the comparison with the p02 object and the __bss inference."""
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
    u['same_as_p02'], u['symbol_order_same'] = same_as_p02(un, ob, dd, macho_obj.parse(rb(p02obj(un))), rb(p02obj(un)))
    pl = u['placements'].get('__DATA,__bss')
    u['bss'] = bss_judge(Z.analyse(O, os.path.basename(p), p), int(pl, 16) if pl else None, others38()) if un == BSS_UNIT else None
    return u


def p02_ok():
    """the plan 1034 record (pinned) pins the p02 comparison, its parts, and through it the two p02 objects with their judgements."""
    r = json.load(open(REC1034[0]))
    it = r['iterations']['p02']
    c, h = it['compare']
    q = json.load(open(c))['summary']['units']
    return (sha(REC1034[0]).startswith(REC1034[1]) and r['plan'] == 1034 and sha(c) == h and it['forms']['F2'] is True
            and {os.path.basename(X.part(P02, b)): sha(X.part(P02, b)) for b in [X.HEAD] + X.PARTS} == it['parts']
            and all(q[u]['object'] == [p02obj(u), sha(p02obj(u))] and q[u]['status'] == want_status(u) for u in UNITS))


def judge_units(O, S, rid, st, k0, outs, G_):
    """the two units of the run rid (its lines from k0 on) from the stage st."""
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
        sp = X.spec(un)
        u['names'] = [x for x, y, z in sp['funcs'] if x not in sp['local_text']]
        u['unnamed'] = [dict(address=hex(y), size=z, provisional_name=x) for x, y, z in sp['funcs'] if x in sp['local_text']]
        u['ok'] = unit_ok(un, u)
        S['units'][un] = u
    S['units_ok'] = all(v['ok'] for v in S['units'].values())


TOOLS = ('m4_sparc_pradopt.py', 'm4_sparc_promm.py', 'm4_sparc_sptadopt.py', 'm4_sparc_pmadopt.py', 'm4_sparc_srmadopt.py', 'm4_sparc_faadopt.py', 'm4_sparc_ckd.py', 'm4_sparc_ntadopt.py',
         'm5_sparc_minimon.py', 'zerofill_sparc.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')


def tool_hashes(more=()):
    here = os.path.dirname(os.path.abspath(__file__))
    return {x: sha(os.path.join(here, x)) for x in TOOLS + tuple(more)}


def show(S):
    print(json.dumps({k: S[k] for k in S if k.endswith('_ok') or k in ('run', 'stage', 'cohort', 'bss_set', 'supported', 'accepted')}, indent=1))
    for u, v in S['units'].items():
        print(u, v['status'], 'functions', dict(collections.Counter(f['verdict'] for f in v['functions'])), 'same as p02', v['same_as_p02'], v['symbol_order_same'], 'data', v['data'].get('length'),
              'deps', v['dependencies'], 'bss', (v['bss'] or {}).get('classification'), 'ok', v['ok'])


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
    files = [src(nn, u) for u in UNITS] + [p02obj(u) for u in UNITS] + [MACH + 'prf.c', MACH + 'sys.c', X.BASE + '.manifest.json', pstage(nn) + '.manifest.json', REC1034[0], G.REC,
                                                                      R + 'tools/' + prid(nn) + '.cmd', R + prid(nn) + '/output.manifest'] + list(f)
    json.dump(dict(plan=1035, part='text probe', decisions=['D373'], iteration=vid(nn), run=prid(nn), inputs={x: sha(x) for x in files}, tools=tool_hashes(),
                   limits='SPARC only, compile only; a probe stage, nothing is accepted here; the heads differ from p02 by the notices, comments and declarations that are not needed; debug '
                          'symbols are not compared', summary=S), open(outp, 'w'), indent=1)
    show(S)
    return S['supported']


def cmd_compare(outp):
    import stage_sparc as SS
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    rn, rf = json.load(open(RECN)), json.load(open(REC1032[0]))
    S['image_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    S['texts_ok'] = texts_ok(ADOPT_NN) and all(rb(OVL[u]) == rb(src(ADOPT_NN, u)) and [src(ADOPT_NN, u), sha(OVL[u])] == rn['summary']['texts'][u] and SS.PS1035[REL[u]] == sha(OVL[u])
                                               and os.stat(OVL[u]).st_mode & 0o777 == 0o644 and not any(os.path.exists(a + REL[u]) for a in ('07_kernel/', '07_kernel/v183.34/common/')) for u in UNITS)
    S['records_ok'] = (p02_ok() and rn['plan'] == 1035 and rn['summary']['supported'] is True and rn['iteration'] == vid(ADOPT_NN)
                       and sha(REC1032[0]).startswith(REC1032[1]) and rf['summary']['accepted'] is True)
    S['fingerprints_ok'] = {rb(p) for p in FP} == {rb(X.FP_BASE)}
    S['original_ok'] = X.original_ok(O)
    m, b = json.load(open(STAGE + '.manifest.json')), {e[0]: e for e in json.load(open(X.BASE + '.manifest.json'))['files']}
    f = {e[0]: e for e in m['files']}
    S['stage'] = dict(files=len(f), replaced=len(m['replaced']), added=len(m['added']), precheck=len(m['precheck']), manifest_sha256=sha(STAGE + '.manifest.json'))
    S['stage_ok'] = (m['plan'] == 1035 and m['test_stage'] == X.BASE and m['test_stage_manifest_sha256'] == X.BASE_SHA == sha(X.BASE + '.manifest.json')
                     and (len(f), len(m['replaced']), len(m['added'])) == (948, 73, 66) and len(m['precheck']) == 6 and all(x['ok'] for x in m['precheck'])
                     and set(f) == set(b) | set(REL.values()) and all(f[k] == b[k] for k in b) and all(f[REL[u]] == [REL[u], OVL[u], sha(OVL[u])] for u in UNITS)
                     and P.walk(STAGE) == {k: e[2] for k, e in f.items()} == probe_stage_check(ADOPT_NN))
    g, g0 = json.load(open(GATES)), json.load(open(GATES1032))
    S['gates_ok'] = g['plan'] == 1035 and set(g['gates']) == set(g0['gates']) | {'sparc1032'} and len(g['gates']) == 95 and all(v['ok'] for v in g['gates'].values())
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
    S['bss_set_ok'] = was == sorted(KSA.norm(x[2]) for x in others38()) and len(was) == N_BSS and S['bss_set']['new'] == [KSA.norm(OUTNAME[BSS_UNIT])] and len(now) == N_BSS + 1
    judge_units(O, S, RUN, STAGE, n, OUTNAME, all(S[k] for k in S if k.endswith('_ok') and k not in ('cohort_ok', 'bss_set_ok', 'gates_ok')))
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
    dl = [l for l in open('02_plan/DECISIONS.md', encoding='utf-8') if l.startswith('| D373 | 사용자 확정 |')]
    S['decision_ok'] = len(dl) == 1 and '사용자 답 "네"' in dl[0] and '두 파일(F2) `prom.c`·`atou.c`' in dl[0] and '`stand/prf.c` 의 CMU·BSD 고지' in dl[0]
    S['accepted'] = accept(S)
    om, cb = S['units']['atou']['names'], S['units'][BSS_UNIT]['names']
    L0 = rf['summary']['m4_ledger']
    assert (L0['accepted'], L0['by_grade']) == LEDGER_BEFORE
    acc, bg = PPA.ledger(LEDGER_BEFORE, om, cb, S['accepted'])
    S['m4_ledger'] = dict(accepted=acc, by_grade=bg, before_accepted=LEDGER_BEFORE[0], added_object_match=om, added_cbi=cb, unnamed=S['units'][BSS_UNIT]['unnamed'])
    files = [OVL[u] for u in UNITS] + [src(ADOPT_NN, u) for u in UNITS] + [RECN, REC1034[0], REC1032[0], G.REC, NOTE, MACH + 'prf.c', MACH + 'sys.c', STAGE + '.manifest.json',
                                                                        X.BASE + '.manifest.json', GATES, GATES1032, BASE_CMD[0], R + 'tools/' + RUN + '.cmd', rd + '/output.manifest',
                                                                        R + prid(ADOPT_NN) + '/output.manifest', README_BEFORE] + list(FP)
    json.dump(dict(plan=1035, part='adoption', decisions=['D372', 'D373'], run=RUN, stage=STAGE, inputs={x: sha(x) for x in files}, tools=tool_hashes(('stage_sparc.py', 'pre1035_tree.py')),
                   limits='SPARC only, compile only (no link, no boot); two files are the user choice (D373): plan 1034 found the same text as one file matching too, and finer cuts of prom.c were '
                          'not tested; the texts are written to the original bytes (D024); prom_printf and prom_printn follow NeXTMach stand/prf.c and prom_strcmp is close to stand/sys.c '
                          '(notices in the file; the license judgement is the user choice, D017); the __bss of prom.o is reference-inferred (CODE+BSS_INFERRED): its contents cannot be compared; '
                          'prom_findparent has no symbol in the original; file, structure, field, macro, static and variable names are provisional', summary=S), open(outp, 'w'), indent=1)
    show(S)
    print('ledger', acc, bg)
    return S['accepted']


def main():
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == 'probe-stage':
        cmd_probe_stage(check_nn(a[1]))
    elif len(a) == 2 and a[0] == 'probe-cmd':
        probe_stage_check(check_nn(a[1]))
        FA.write_cmd(prid(a[1]), 'plan 1035 (D373) %s: the prom and atou lines of the plan 1034 p02 run (output renamed), from %s' % (vid(a[1]), pstage(a[1])), *probe_lines(a[1]))
    elif len(a) == 3 and a[0] == 'probe-compare':
        sys.exit(0 if cmd_probe_compare(check_nn(a[1]), a[2]) else 1)
    elif a == ['cmd']:
        FA.write_cmd(RUN, 'plan 1035 (D373): the m3p1032-cc lines (294 objects, prefix renamed) and the four lines of %s (output renamed), from %s' % (prid(ADOPT_NN), STAGE), *lines_now())
    elif len(a) == 2 and a[0] == 'compare':
        sys.exit(0 if cmd_compare(a[1]) else 1)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
