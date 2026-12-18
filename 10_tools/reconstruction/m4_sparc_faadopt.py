#!/usr/bin/env python3
"""m4_sparc_faadopt.py -- plan 1023 (M4-SPARC-91, D361): fragment A, text [0xf009a0b0, 0xf009b9d8) 6,440 B, as five SPARC overlay files under
07_kernel/v183.34/sparc/src/machdep/sparc/: ipltospl.c, mb_machdep.c, module.c, swift.c, vik.c (form F5 of plan 1022, the user choice).
Text probe (nNN): each file = its own head (the declarations of the plan 1022 p04 shared head that the file uses) + the p04 body byte for
byte, compiled from m3p1020-stage + the five files with the p04 command lines (output renamed).  Judged with the plan 1022 gates, data checks
and judge (m4_sparc_fam.py), and against the p04 object: Mach-O header values, sections, bytes, relocations and non-debug symbols equal; the only
permitted difference is that header COMMON symbols of p04 (same record) are absent, and no relocation may use a COMMON.
Adoption: run m3p1023-cc = the m3p1020-cc2 lines (280 objects, output prefix renamed) + the ten text-probe lines (output renamed) from
m3p1023-stage.  Accepted only when the 280 objects and their logs are identical, the five units equal their text-probe objects and pass again,
the mb_machdep __bss is reference-inferred (plan 825 method, against the 36 earlier candidates), and stage, gates and document rows hold.
SPARC only, compile only (no link, no boot).
  m4_sparc_faadopt.py probe-stage NN | probe-cmd NN | probe-compare NN RECORD.json | cmd | compare RECORD.json
"""
import sys, os, re, json, hashlib, shutil, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
import m5_sparc_probe as P
import m5_sparc_vuadopt as VA
import m4_sparc_fam as X
import m4_sparc_fbm as FBM
import m4_sparc_ckd as CKD
import m4_sparc_maadopt as MAA
import m4_sparc_ntadopt as NT
import m4_sparc_ksadopt as KSA
import m4_sparc_kdpadopt as KA
import m4_sparc_ppadopt as PPA
import m4_sparc_ccadopt as CC
import m4_sparc_tradopt as TR
import sparc_reloc as SR
from m5_sparc_vmkern import obj_symbols

R = '08_build/runs/'
P04 = '04'
UNITS = ('ipltospl', 'mb_machdep', 'module', 'swift', 'vik')
BSS_UNIT = 'mb_machdep'
REL = {u: X.rel(u) for u in UNITS}
OVL = {u: '07_kernel/v183.34/sparc/' + REL[u] for u in UNITS}
MAX_NN = 3
REC1022 = ('09_validation/reconstruction/m4-sparc-fam-1022-20261218.json', 'cf689783')
RECN = '09_validation/reconstruction/m4-sparc-fan-1023-20261218.json'
REC = '09_validation/reconstruction/m4-sparc-fa-adopt-20261218.json'
NOTE = '06_reconstruction/evidence/sparc-mb_machdep_module.md'
ADOPT_NN = '01'
RUN, STAGE, PREFIX = 'm3p1023-cc', R + 'tools/m3p1023-stage', 'V1023__'
BASE_RUN, BASE_PREFIX, BASE_CMD = 'm3p1020-cc2', 'V1020__', (R + 'tools/m3p1020-cc2.cmd', '90133b75')
BASE_N, BASE_LAST = (558, 280), 'V1020__S4_048__trap.o'
OUTNAME = {u: 'V1023__S4_%03d__%s.o' % (49 + i, u) for i, u in enumerate(UNITS)}
GATES, GATES1020 = '08_build/artifacts/m3p1023/gates/gates.json', '08_build/artifacts/m3p1020/gates/gates.json'
FP = tuple('08_build/artifacts/m4p1023/%s-tools-%s.txt' % (a, b) for a in ('n01', 'full') for b in ('pre', 'post'))
README, README_BEFORE = '07_kernel/v183.34/README.md', 'scratch/p1023/README.md.before1023'
TOK = tuple(TR.TOK72) + tuple(TR.NEW2)
NEW6 = tuple('`sparc/%s`' % REL[u] for u in UNITS) + ('`--plan 1023`',)
LEDGER_BEFORE = (570, {'OBJECT_MATCH': 509, 'CODE_BSS_INFERRED': 61})
N_OTHERS = 36
ACCEPT_KEYS = ('image_ok', 'texts_ok', 'records_ok', 'fingerprints_ok', 'original_ok', 'stage_ok', 'gates_ok', 'run_ok', 'commands_ok', 'cohort_ok',
               'bss_set_ok', 'units_ok', 'provenance_ok', 'modifications_ok', 'readme_ok', 'decision_ok')
sha = X.sha
shab = lambda b: hashlib.sha256(b).hexdigest()
rb = NT.rb
vid = lambda nn: 'n' + nn
src = lambda nn, u: 'scratch/p1023/iter/%s/%s.c' % (vid(nn), u)
pstage = lambda nn: R + 'tools/m4p1023-%s-stage' % vid(nn)
prid = lambda nn: 'm4p1023-sparc-%s' % vid(nn)
pout = lambda nn, u: 'N1023%s__%s__%s.o' % (vid(nn), X.UNITS[u][0], u)
p04obj = lambda u: R + X.rid(P04) + '/out/' + X.out(P04, u)


# ---- pure parts (tested by test_m4_sparc_faadopt.py) ----
def check_nn(nn):
    assert re.match(r'^\d\d$', nn) and 1 <= int(nn) <= MAX_NN, nn
    return nn


def commons_of(ob):
    return sorted((y['name'], y['type'], y['sect'], y['value'], y['desc']) for y in ob['symbols'] if y['kind'] == 'COMMON')


def common_uses(ob):
    """the relocations (section, address) of any section that refer to a COMMON symbol."""
    com = {y['index'] for y in ob['symbols'] if y['kind'] == 'COMMON'}
    return [(s['sectname'], r['address']) for s in ob['sections'] for r in s['relocs'] if not r.get('scattered') and r.get('extern') and r['symbolnum'] in com]


def strict_view(ob, data):
    """header values, sections (name, size, address, alignment, flags, bytes, relocations in order) and the non-debug symbols without COMMON."""
    v = CKD.obj_view(ob, data)[0]
    assert all(r.get('scattered') or not r.get('extern') or [y['index'] for y in ob['symbols']].count(r['symbolnum']) == 1 for s in ob['sections'] for r in s['relocs'])
    return dict(header={k: ob[k] for k in ('endian', 'cputype', 'cpusubtype', 'filetype', 'flags')}, sections=v['sections'],
                symbols=[s for s in v['symbols'] if s[5] != 'COMMON'])


def same_but_commons(new, nd, old, od):
    """(ok, the COMMON names absent from new): everything equal, COMMON records of new a subset of those of old, no relocation uses one."""
    a, b = commons_of(new), commons_of(old)
    ok = strict_view(new, nd) == strict_view(old, od) and len(set(a)) == len(a) and set(a) <= set(b) and not common_uses(new) and not common_uses(old)
    return ok, sorted(x[0] for x in set(b) - set(a))


def probe_lines_from(runs, exps, nn):
    """the first ten p04 lines (-M and compile of the five single units) with the output names changed only."""
    r, e = list(runs[:10]), list(exps[:5])
    for j, u in enumerate(UNITS):
        o, n = X.out(P04, u), pout(nn, u)
        assert r[2 * j].split()[-2:] == ['-M', 'src/' + REL[u]] and r[2 * j + 1].split()[-2:] == ['-o', 'stage/' + o] and e[j] == 'EXPECT ' + o
        assert 'src/' + REL[u] in r[2 * j + 1].split()
        r[2 * j + 1] = r[2 * j + 1][:-len(o)] + n
        e[j] = 'EXPECT ' + n
    assert not any('P1022' in l for l in r + e)
    return r, e


def adopt_lines(base_text, p_runs, p_exps, nn):
    """the m3p1023-cc lines: the m3p1020-cc2 lines (prefix renamed) and then the ten text-probe lines (output renamed only)."""
    Ls = base_text.split('\n')
    br, be = [l for l in Ls if l.startswith('RUN ')], [l for l in Ls if l.startswith('EXPECT ')]
    assert (len(br), len(be)) == BASE_N and br[-1].endswith(' -o stage/' + BASE_LAST) and be[-1] == 'EXPECT ' + BASE_LAST
    assert all(l.startswith(('RUN ', 'EXPECT ', '# ')) or l == '' for l in Ls)
    r = MAA.rename(br, BASE_PREFIX, PREFIX, sum(1 for l in br if '-o' in l.split()), 0)
    e = MAA.rename(be, BASE_PREFIX, PREFIX, 0, len(be))
    for j, u in enumerate(UNITS):
        assert p_exps[j] == 'EXPECT ' + pout(nn, u) and p_runs[2 * j + 1].endswith(' -o stage/' + pout(nn, u))
        r += [p_runs[2 * j], p_runs[2 * j + 1][:-len(pout(nn, u))] + OUTNAME[u]]
        e.append('EXPECT ' + OUTNAME[u])
    assert len(r) == BASE_N[0] + 10 and len(e) == BASE_N[1] + 5 and len(set(e)) == len(e)
    assert not any(x in l for l in r + e for x in (BASE_PREFIX, 'N1023', 'P1022'))
    return r, e


def want_status(u):
    return 'text and data supported, bss unverified' if u == BSS_UNIT else 'supported'


def bss_classify(z, overlapping, conclusion):
    """the plan 825 analysis z of the mb_machdep object: its problems, checks, candidate, the overlap list (the analysis itself does not test
    overlap), the negative check and the conclusion -> (ok, classification)."""
    ok = bool(not z.get('problems') and z.get('checks') and all(z['checks'].values()) and z.get('candidate') == [X.B0, X.B1] and overlapping == []
              and (z.get('negative_check') or {}).get('detected') is True and conclusion == 'reference-inferred')
    return ok, ('CODE+BSS_INFERRED' if ok else None)


def unit_ok(un, u):
    c = (u.get('equal_probe') is True and u.get('logs_equal_probe') is True and u.get('stderr_empty') is True and u.get('cmd_status') == ['0', '0']
         and u.get('equal_p04') is True and u.get('status') == want_status(un) and (u.get('data') or {}).get('ok') is True)
    if un == BSS_UNIT:
        return bool(c and u.get('bss_only_unverified') is True and (u.get('bss') or {}).get('classification') == 'CODE+BSS_INFERRED')
    return bool(c and u.get('supported') is True and u.get('bss') is None)


def accept(S):
    return all(S.get(k) is True for k in ACCEPT_KEYS)


def readme_ok(lines, before):
    if len(lines) != 61 or len(before) != 61 or lines[:45] != before[:45] or lines[46:] != before[46:] or not lines[45].startswith(before[45]):
        return False
    tail, cnt = lines[45][len(before[45]):], lambda s: sum(l.count(s) for l in lines)
    return tail.startswith(' 조각 A(') and all(cnt(t) == 1 for t in TOK) and all(cnt(t) == 1 and t in tail for t in NEW6)


def provenance_ok(rows, u, file_sha):
    r = [x for x in rows if x[0] == OVL[u]]
    return bool(len(r) == 1 and len(r[0]) == 7 and r[0][1] == 'authored' and 'plan 1023 (D361)' in r[0][5] and r[0][5].endswith('file SHA-256 ' + file_sha)
                and r[0][6].split('; ') == [REC1022[0], RECN, REC, NOTE])


def modifications_ok(lines, u):
    r = [l for l in lines if '`v183.34/sparc/%s`' % REL[u] in l]
    s = X.spec(u)
    return len(r) == 1 and r[0].startswith('| 2026-12-18 | ') and 'plan 1023 (D361)' in r[0] and hex(s['funcs'][0][1]) in r[0]


# ---- file parts ----
def body_of(u):
    return open(X.part(P04, X.UNITS[u][1][0]), encoding='latin1', newline='').read()


def texts_ok(nn):
    """each text ends with the p04 body (bytes), has LF only, and names no reference notice."""
    t = {u: open(src(nn, u), encoding='latin1', newline='').read() for u in UNITS}
    return all(t[u].endswith(' */\n' + body_of(u) if u == 'ipltospl' else '\n' + body_of(u)) and t[u].count(body_of(u)) == 1 and '\r' not in t[u]
               and 'Copyright' not in t[u] and 'APPLE_LICENSE' not in t[u] for u in UNITS)


def probe_stage_check(nn):
    b, m = X.base_check(), json.load(open(pstage(nn) + '.manifest.json'))
    w = P.walk(pstage(nn))
    add = {REL[u]: sha(src(nn, u)) for u in UNITS}
    assert texts_ok(nn) and w == dict(b, **add) and not set(add) & set(b)
    assert m == dict(plan=1023, iteration=vid(nn), base=X.BASE, base_manifest_sha256=X.BASE_SHA, added=add)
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
    json.dump(dict(plan=1023, iteration=vid(nn), base=X.BASE, base_manifest_sha256=X.BASE_SHA, added={REL[u]: sha(src(nn, u)) for u in UNITS}),
              open(st + '.manifest.json', 'w'), indent=1)
    print('stage', st, len(probe_stage_check(nn)), 'base', len(b))


def probe_lines(nn):
    return probe_lines_from(*X.commands(P04), nn)


def write_cmd(rid, head, runs, exps):
    p = R + 'tools/' + rid + '.cmd'
    assert not os.path.exists(p), p
    open(p, 'w').write('# ' + head + '\n' + '\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def lines_now():
    assert sha(BASE_CMD[0]).startswith(BASE_CMD[1])
    r, e = probe_lines(ADOPT_NN)
    return adopt_lines(open(BASE_CMD[0]).read(), r, e, ADOPT_NN)


def evaluate(O, p, un, names, inames, dep_ok, compiled, global_ok, stderr_empty):
    """the plan 1022 judgement (gates, L1, data check) of one object."""
    dd = rb(p)
    ob = macho_obj.parse(dd)
    s, syms, tg = X.spec(un), obj_symbols(ob), FBM.reloc_targets(ob, dd)
    u = collections.OrderedDict(object=[p, shab(dd)], sections=[[x['segname'], x['sectname'], x['size'], x.get('nreloc')] for x in ob['sections']])
    u['gates'] = X.gates(ob, syms, un, names, inames, tg)
    u['targets_outside'] = [list(t) for t in tg if not t[5]][:20]
    sn = {x['index']: '%s,%s' % (x['segname'], x['sectname']) for x in ob['sections']}
    c = O.mod.compare(O.img, p, {k: int(v, 16) for k, v in X.want_places(un).items()}, None, {'__TEXT,__text'})
    u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    u['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
    u['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], image_range=f['image_range'], verdict=f['verdict'], bytes=f['byte_differences'],
                           refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified']), data_sections={sn[k]: v for k, v in sorted(f['data_sections'].items())})
                      for f in c['functions']]
    ds = [x for x in ob['sections'] if (x['segname'], x['sectname']) == ('__DATA', '__data')]
    orig = O.img.read(s['data']['addr'], s['data']['orig']) if s['data'] is not None else None
    u['data'] = X.data_check(un, dd[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if len(ds) == 1 else None, ds[0]['relocs'] if len(ds) == 1 else [], orig,
                             (c.get('sections') or {}).get('__DATA,__data'))
    u['bss_relocs'] = CC.bss_relocs(ob, [x for x in ob['sections'] if x['sectname'] == '__text'][0])
    u['stderr_empty'] = stderr_empty
    u.update(X.judge(un, True, dep_ok, compiled, u['gates'], u['l1'], u['placements'], u['functions'], global_ok, u['data']['ok'], stderr_empty, u['bss_relocs']))
    q = p04obj(un)
    u['equal_p04'], u['commons_absent'] = same_but_commons(ob, dd, macho_obj.parse(rb(q)), rb(q))
    return u


def orig_names(O):
    return ({y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT'}, {y['name'] for y in O.img.o['symbols'] if not y['stab']})


def dep_ok_text(text, u, st):
    """the -M output: the right target and source first, and every prerequisite a file of the stage."""
    w = text.replace('\\\n', ' ').split()
    d = [x for x in w if not x.endswith(':')]
    return bool(w and w[0] == u + '.o:' and d[0] == 'src/' + REL[u] and all(os.path.isfile(os.path.join(st, os.path.normpath(x)[4:])) and x.startswith('src/') for x in d)), sorted(set(d))


def p04_ok():
    """the plan 1022 record (pinned) pins the p04 compare output, and that output pins the five p04 objects with their judgements."""
    r = json.load(open(REC1022[0]))
    c, h = r['iterations']['p04']['compare']
    q = json.load(open(c))['summary']['units']
    return (sha(REC1022[0]).startswith(REC1022[1]) and r['plan'] == 1022 and sha(c) == h
            and all(q[u]['object'] == [p04obj(u), sha(p04obj(u))] and q[u]['status'] == want_status(u) for u in UNITS))


def cmd_probe_compare(nn, outp):
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    probe_stage_check(nn)
    S['stage_ok'] = True
    f = FP[:2] if nn == '01' else tuple(x.replace('n01', vid(nn)) for x in FP[:2])
    S['fingerprints_ok'] = rb(f[0]) == rb(f[1]) == rb(X.FP_BASE)
    S['original_ok'] = X.original_ok(O)
    S['records_ok'] = p04_ok()
    runs, exps = probe_lines(nn)
    S['run'], names = NT.integrity(prid(nn), pstage(nn))
    S['commands_ok'] = NT.runs_of(prid(nn)) == runs and ['EXPECT ' + x for x in names] == exps
    S['global_ok'] = all(S[k] for k in S if k.endswith('_ok')) and all(S['run'].values())
    on, im = orig_names(O)
    ld = R + prid(nn) + '/out/_log'
    S['units'] = collections.OrderedDict()
    for j, u in enumerate(UNITS):
        a, b = VA.log(ld, 2 * j), VA.log(ld, 2 * j + 1)
        dok, deps = dep_ok_text(a[1].decode('latin1'), u, pstage(nn))
        e = evaluate(O, R + prid(nn) + '/out/' + pout(nn, u), u, on, im, dok, True, S['global_ok'], a[0] == b[0] == b'' and b[1] == b'')
        e['source'], e['source_sha256'], e['dependencies'] = src(nn, u), sha(src(nn, u)), len(deps)
        e['ok'] = e['status'] == want_status(u) and e['equal_p04'] and dok
        S['units'][u] = e
    S['supported'] = S['global_ok'] and all(v['ok'] for v in S['units'].values())
    here = os.path.dirname(os.path.abspath(__file__))
    files = [src(nn, u) for u in UNITS] + [p04obj(u) for u in UNITS] + [X.BASE + '.manifest.json', pstage(nn) + '.manifest.json', REC1022[0], R + 'tools/' + prid(nn) + '.cmd',
                                                                      R + prid(nn) + '/output.manifest'] + list(f)
    json.dump(dict(plan=1023, part='text probe', decisions=['D361'], iteration=vid(nn), run=prid(nn), inputs={x: sha(x) for x in files},
                   tools={x: sha(os.path.join(here, x)) for x in ('m4_sparc_faadopt.py', 'm4_sparc_fam.py', 'm4_sparc_ckd.py', 'l1_sparc.py', 'l1_compare.py', 'macho_obj.py')},
                   limits='SPARC only, compile only; a probe stage, nothing is accepted here; the heads differ from p04 by unused declarations and imports', summary=S),
              open(outp, 'w'), indent=1)
    print(json.dumps({k: S[k] for k in S if k.endswith('_ok') or k in ('run', 'supported')}, indent=1))
    for u, v in S['units'].items():
        print(u, v['status'], 'equal p04', v['equal_p04'], 'deps', v['dependencies'], 'commons absent', len(v['commons_absent']), 'ok', v['ok'])
    return S['supported']


def others36():
    J = lambda p: json.load(open(p))
    o = CC.others35(J(KA.REC923[0]), J(KA.REC964[0]), J(KA.REC981[0]), J(PPA.REC994[0]), J(CC.REC1000[0]))
    c = J(CC.REC)['summary']['units']['machine_clock']['bss']
    assert c['classification'] == 'CODE+BSS_INFERRED'
    o = o + [(int(c['candidate'][0], 16), int(c['candidate'][1], 16), CC.OUTNAME['machine_clock'])]
    assert len(o) == N_OTHERS and len({KSA.norm(x[2]) for x in o}) == N_OTHERS
    return o


def bss_objects(rdir, names):
    """the normalised names of the objects with a non-empty __DATA,__bss."""
    return sorted(KSA.norm(n) for n in names if any((s['segname'], s['sectname']) == ('__DATA', '__bss') and s['size'] for s in macho_obj.parse(rb(rdir + '/out/' + n))['sections']))


def cmd_compare(outp):
    import zerofill_sparc as Z
    import m5_sparc_minimon as MM
    import stage_sparc as SS
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    rn = json.load(open(RECN))
    S['image_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    S['texts_ok'] = texts_ok(ADOPT_NN) and all(rb(OVL[u]) == rb(src(ADOPT_NN, u)) and sha(OVL[u]) == SS.FA1023[REL[u]] == rn['summary']['units'][u]['source_sha256']
                                               and os.stat(OVL[u]).st_mode & 0o777 == 0o644 and not os.path.exists('07_kernel/' + REL[u])
                                               and not os.path.exists('07_kernel/v183.34/common/' + REL[u]) for u in UNITS)
    S['records_ok'] = p04_ok() and rn['plan'] == 1023 and rn['summary']['supported'] is True and rn['iteration'] == vid(ADOPT_NN) and sha(NT.REC).startswith('1d44ae49')
    S['fingerprints_ok'] = {rb(p) for p in FP} == {rb(X.FP_BASE)}
    S['original_ok'] = X.original_ok(O)
    m, b = json.load(open(STAGE + '.manifest.json')), {e[0]: e for e in json.load(open(X.BASE + '.manifest.json'))['files']}
    f = {e[0]: e for e in m['files']}
    S['stage'] = dict(files=len(f), replaced=len(m['replaced']), added=len(m['added']), precheck=len(m['precheck']), manifest_sha256=sha(STAGE + '.manifest.json'))
    S['stage_ok'] = (m['plan'] == 1023 and m['test_stage'] == X.BASE and m['test_stage_manifest_sha256'] == X.BASE_SHA == sha(X.BASE + '.manifest.json')
                     and (len(f), len(m['replaced']), len(m['added'])) == (937, 73, 55) and len(m['precheck']) == 15 and all(x['ok'] for x in m['precheck'])
                     and set(f) == set(b) | set(REL.values()) and all(f[k] == b[k] for k in b) and all(f[REL[u]] == [REL[u], OVL[u], sha(OVL[u])] for u in UNITS)
                     and P.walk(STAGE) == {k: e[2] for k, e in f.items()})
    g, g0 = json.load(open(GATES)), json.load(open(GATES1020))
    S['gates_ok'] = g['plan'] == 1023 and set(g['gates']) == set(g0['gates']) | {'sparc1020'} and len(g['gates']) == 90 and all(v['ok'] for v in g['gates'].values())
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
    oth = others36()
    was, now = bss_objects(bd, bn), bss_objects(rd, names)
    S['bss_set'] = dict(before=len(was), now=len(now), new=sorted(set(now) - set(was)))
    S['bss_set_ok'] = was == sorted(KSA.norm(x[2]) for x in oth) and S['bss_set']['new'] == [KSA.norm(OUTNAME[BSS_UNIT])] and len(now) == len(was) + 1
    on, im = orig_names(O)
    G = all(S[k] for k in ('image_ok', 'texts_ok', 'records_ok', 'fingerprints_ok', 'original_ok', 'stage_ok', 'run_ok', 'commands_ok'))
    st = [l.split() for l in open(rd + '/out/_log/status').read().splitlines()]
    S['units'] = collections.OrderedDict()
    for j, un in enumerate(UNITS):
        k = n + 2 * j
        pl = R + prid(ADOPT_NN) + '/out/'
        la, lb = VA.log(rd + '/out/_log', k), VA.log(rd + '/out/_log', k + 1)
        p = rd + '/out/' + OUTNAME[un]
        u = evaluate(O, p, un, on, im, st[k][1] == '0', st[k + 1][1] == '0', G, la[0] == lb[0] == b'')
        u['index'], u['cmd_status'] = [k, k + 1], [st[k][1], st[k + 1][1]]
        q = pl + pout(ADOPT_NN, un)
        u['equal_probe'] = strict_view(macho_obj.parse(rb(p)), rb(p)) == strict_view(macho_obj.parse(rb(q)), rb(q)) and commons_of(macho_obj.parse(rb(p))) == commons_of(macho_obj.parse(rb(q)))
        u['file_equal_probe'] = rb(p) == rb(q)
        u['logs_equal_probe'] = la == VA.log(pl + '_log', 2 * j) and lb == VA.log(pl + '_log', 2 * j + 1)
        u['bss'] = None
        if un == BSS_UNIT:
            z = Z.analyse(O, OUTNAME[un], p)
            ov = MM.overlaps(z['candidate'], oth)
            ck = bool(not z['problems'] and z['checks'] and all(z['checks'].values()) and ov == [])
            nd = bool(z['negative_check']['detected'])
            con = Z.conclude(ck, nd, Z.split_single(ck, nd, z['records']))
            okb, cls = bss_classify(z, ov, con)
            u['bss'] = dict(candidate=[hex(x) for x in z['candidate']], against=len(oth), references=z['references'], kinds=z['kinds'], problems=z['problems'], checks=dict(z['checks']),
                            overlapping=ov, neighbours=KSA.neighbours(z['candidate'], oth), negative_check=z['negative_check'], conclusion=con, ok=okb, classification=cls,
                            records=z['records'])
        sp = X.spec(un)
        u['names'] = [a for a, b_, c in sp['funcs'] if a not in sp['local_text']]
        u['unnamed'] = [dict(address=hex(b_), size=c, provisional_name=a) for a, b_, c in sp['funcs'] if a in sp['local_text']]
        u['ok'] = unit_ok(un, u)
        S['units'][un] = u
    S['units_ok'] = all(v['ok'] for v in S['units'].values())
    rows = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l]
    note = open(NOTE, encoding='ascii').read()
    S['provenance_ok'] = all(provenance_ok(rows, u, sha(OVL[u])) and note.count(sha(OVL[u])) == 1 for u in UNITS) and note.count(REC) == 1
    md = open('07_kernel/MODIFICATIONS.md', encoding='utf-8').read().split('\n')
    S['modifications_ok'] = all(modifications_ok(md, u) for u in UNITS)
    S['readme_ok'] = readme_ok(open(README, encoding='utf-8').read().split('\n'), open(README_BEFORE, encoding='utf-8').read().split('\n'))
    dl = [l for l in open('02_plan/DECISIONS.md', encoding='utf-8') if l.startswith('| D361 | 사용자 확정 |')]
    S['decision_ok'] = len(dl) == 1 and '사용자 답 "네"' in dl[0] and '다섯 파일(F5' in dl[0]
    S['accepted'] = accept(S)
    om = [x for u in UNITS if u != BSS_UNIT for x in S['units'][u]['names']]
    cb = S['units'][BSS_UNIT]['names']
    L0 = json.load(open(NT.REC))['summary']['m4_ledger']
    assert (L0['accepted'], L0['by_grade']) == LEDGER_BEFORE
    acc, bg = PPA.ledger(LEDGER_BEFORE, om, cb, S['accepted'])
    S['m4_ledger'] = dict(accepted=acc, by_grade=bg, before_accepted=570, added_object_match=om, added_cbi=cb, unnamed=S['units'][BSS_UNIT]['unnamed'])
    here = os.path.dirname(os.path.abspath(__file__))
    files = [OVL[u] for u in UNITS] + [src(ADOPT_NN, u) for u in UNITS] + [RECN, REC1022[0], NT.REC, CC.REC, CC.REC1000[0], NOTE, STAGE + '.manifest.json', X.BASE + '.manifest.json', GATES,
                                                                        GATES1020, BASE_CMD[0], R + 'tools/' + RUN + '.cmd', rd + '/output.manifest', README_BEFORE] + list(FP)
    json.dump(dict(plan=1023, part='adoption', decisions=['D360', 'D361'], run=RUN, stage=STAGE, inputs={x: sha(x) for x in files},
                   tools={x: sha(os.path.join(here, x)) for x in ('m4_sparc_faadopt.py', 'm4_sparc_fam.py', 'm4_sparc_ntadopt.py', 'm4_sparc_ckd.py', 'm4_sparc_ccadopt.py', 'zerofill_sparc.py',
                                                                  'stage_sparc.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); the division into five files is the user choice (D361): plan 1022 found ipltospl+mb_machdep and module+swift joined '
                          'matching too; the texts are written from the original bytes (D024); no common run of text was found in the 6,001 reference files measured by plan 1022, which is '
                          'not a proof about other texts; the mb_machdep __bss is reference-inferred (CODE+BSS_INFERRED): its contents cannot be compared; file names other than '
                          'mb_machdep.c and structure, field, static and variable names are provisional', summary=S), open(outp, 'w'), indent=1)
    print(json.dumps({k: S[k] for k in list(ACCEPT_KEYS) + ['accepted', 'stage', 'run', 'cohort', 'bss_set']}, indent=1))
    for un, u in S['units'].items():
        print(un, u['status'], 'p04', u['equal_p04'], 'probe', u['equal_probe'], 'file', u['file_equal_probe'], 'bss', (u['bss'] or {}).get('classification'), 'ok', u['ok'])
    print('ledger', acc, bg)
    return S['accepted']


def main():
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == 'probe-stage':
        cmd_probe_stage(check_nn(a[1]))
    elif len(a) == 2 and a[0] == 'probe-cmd':
        probe_stage_check(check_nn(a[1]))
        write_cmd(prid(a[1]), 'plan 1023 (D361) %s: the five fragment A texts with the plan 1022 p04 lines (output renamed), from %s' % (vid(a[1]), pstage(a[1])), *probe_lines(a[1]))
    elif len(a) == 3 and a[0] == 'probe-compare':
        sys.exit(0 if cmd_probe_compare(check_nn(a[1]), a[2]) else 1)
    elif a == ['cmd']:
        write_cmd(RUN, 'plan 1023 (D361): the m3p1020-cc2 lines (280 objects, prefix renamed) and the ten n%s lines (output renamed), from %s' % (ADOPT_NN, STAGE), *lines_now())
    elif len(a) == 2 and a[0] == 'compare':
        sys.exit(0 if cmd_compare(a[1]) else 1)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
