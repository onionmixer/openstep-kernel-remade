#!/usr/bin/env python3
"""m4_sparc_srmadopt.py -- plan 1028 (M4-SPARC-96, D366): text [0xf00a32fc, 0xf00a5308) 8,204 B, as three SPARC overlay files under
07_kernel/v183.34/sparc/src/machdep/sparc/: sparc_init.c, srmmu_init.c, rmap.c (form F3 of plan 1027, the user choice).
Text probe (nNN): each file = its own head (the declarations of the plan 1027 p07 shared head that the file uses; sparc_init.c also has the Darwin
0.1 and NeXTMach notices) + the p07 body byte for byte; compiled from m3p1026-stage + the three files with the p07 command lines (output renamed).
Judged with the plan 1027 gates, data checks and judge (m4_sparc_srm.py), and against the p07 object: Mach-O header values, sections, bytes,
relocations (by symbol name, pairs included) and non-debug symbols equal (the serial number in the local name of a function's static aside, 1028.6).  COMMON: the own tentative definitions must stay with their sizes, only the
unused header one (_master_cpu) may be absent, and relocations use exactly the own ones except the seven without a user (NO_USER).
The __bss of sparc_init (the static maxmem, 4 B): zerofill_sparc.py solves the five instruction references; it has no rule for a data pointer and
rejects the object for the one word of _kernargs at data offset 20.  Here that one problem, and no other, is let through, the same solver and checks
are applied, and the pointer is checked by itself (one local 4-byte relocation against __bss; the original word is the solved place) (plan 1028.2).
Adoption: run m3p1028-cc = the m3p1026-cc2 lines (288 objects, output prefix renamed) + the six text-probe lines (output renamed) from
m3p1028-stage.  Accepted only when the 288 objects and their logs are identical, the three units equal their text-probe objects and pass again, the
set of objects with a __bss grows by sparc_init only, and stage, gates, notices and document rows hold.  SPARC only, compile only (no link, no boot).
  m4_sparc_srmadopt.py probe-stage NN | probe-cmd NN | probe-compare NN RECORD.json | cmd | compare RECORD.json
"""
import sys, os, re, json, hashlib, shutil, collections, struct

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
import m5_sparc_probe as P
import m5_sparc_vuadopt as VA
import m4_sparc_srm as X
import m4_sparc_fbm as FBM
import m4_sparc_maadopt as MAA
import m4_sparc_ntadopt as NT
import m4_sparc_ksadopt as KSA
import m4_sparc_ppadopt as PPA
import m4_sparc_ccadopt as CC
import m4_sparc_faadopt as FA
import m4_sparc_clmadopt as CL
import m5_sparc_minimon as MM
import sparc_reloc as RL
import zerofill_sparc as Z
from m5_sparc_vmkern import obj_symbols

R = '08_build/runs/'
P07 = '07'
UNITS = ('sparc_init', 'srmmu_init', 'rmap')
BSS_UNIT = 'sparc_init'
REL = {u: X.rel(u) for u in UNITS}
OVL = {u: '07_kernel/v183.34/sparc/' + REL[u] for u in UNITS}
MAX_NN = 3
NO_USER = {'sparc_init': {'_ctxtab_align'}, 'srmmu_init': {'_Nel1ptbls', '_Nl1ptbls', '_cur_l2p', '_el2ptbls', '_l2ptbl_addr', '_l2ptbls'}, 'rmap': set()}
PTR_PROBLEM = 'unsupported VANILLA length 2 pcrel 0 at __DATA,__data+0x14'     # the one reference zerofill_sparc.py has no rule for
DARWIN = '01_resources/upstream/darwin01/kernel/machdep/i386/i386_init.c'
MACHARGS = '01_resources/upstream/nextmach/mk-108.1/next/machargs.c'
REC1027 = ('09_validation/reconstruction/m4-sparc-srm-1027-20261219.json', 'f500f365')
RECCL = (CL.REC, '2f9863a7')
RECN = '09_validation/reconstruction/m4-sparc-srmn-1028-20261219.json'
REC = '09_validation/reconstruction/m4-sparc-srm-adopt-20261219.json'
NOTE = '06_reconstruction/evidence/sparc-sparc_init_srmmu_rmap.md'
ADOPT_NN = '01'
RUN, STAGE, PREFIX = 'm3p1028-cc', R + 'tools/m3p1028-stage', 'V1028__'
BASE_RUN, BASE_PREFIX, BASE_CMD = 'm3p1026-cc2', 'V1026__', (R + 'tools/m3p1026-cc2.cmd', 'fda03037')
BASE_N, BASE_LAST = (574, 288), 'V1026__S4_056__p4m35_memerr.o'
OUTNAME = {u: 'V1028__S4_%03d__%s.o' % (57 + i, u) for i, u in enumerate(UNITS)}
GATES, GATES1026 = '08_build/artifacts/m3p1028/gates/gates.json', '08_build/artifacts/m3p1026/gates/gates.json'
FP = tuple('08_build/artifacts/m4p1028/%s-tools-%s.txt' % (a, b) for a in ('n01', 'full') for b in ('pre', 'post'))
README, README_BEFORE = '07_kernel/v183.34/README.md', 'scratch/p1028/README.md.before1028'
TOK = tuple(CL.TOK) + tuple(CL.NEW4)
NEW4 = tuple('`sparc/%s`' % REL[u] for u in UNITS) + ('`--plan 1028`',)
LEDGER_BEFORE = (624, {'OBJECT_MATCH': 559, 'CODE_BSS_INFERRED': 65})
N_BSS = 37                                          # before this plan; sparc_init is the 38th
SOURCE = {'sparc_init': 'authored+nextmach+darwin01', 'srmmu_init': 'authored', 'rmap': 'authored'}
ACCEPT_KEYS = ('image_ok', 'texts_ok', 'records_ok', 'fingerprints_ok', 'original_ok', 'stage_ok', 'gates_ok', 'run_ok', 'commands_ok', 'cohort_ok',
               'bss_set_ok', 'notices_ok', 'units_ok', 'provenance_ok', 'modifications_ok', 'readme_ok', 'decision_ok')
sha = X.sha
shab = lambda b: hashlib.sha256(b).hexdigest()
rb = NT.rb
vid = lambda nn: 'n' + nn
src = lambda nn, u: 'scratch/p1028/iter/%s/%s.c' % (vid(nn), u)
pstage = lambda nn: R + 'tools/m4p1028-%s-stage' % vid(nn)
prid = lambda nn: 'm4p1028-sparc-%s' % vid(nn)
pout = lambda nn, u: 'N1028%s__%s__%s.o' % (vid(nn), X.UNITS[u][0], u)
p07obj = lambda u: R + X.rid(P07) + '/out/' + X.out(P07, u)


# ---- pure parts (tested by test_m4_sparc_srmadopt.py) ----
def check_nn(nn):
    assert re.match(r'^\d\d$', nn) and 1 <= int(nn) <= MAX_NN, nn
    return nn


def used_commons(ob):
    """the names of the COMMON symbols that relocations of any section refer to."""
    com = {y['index']: y['name'] for y in ob['symbols'] if y['kind'] == 'COMMON'}
    return {com[r['symbolnum']] for s in ob['sections'] for r in s['relocs'] if not r.get('scattered') and r.get('extern') and r['symbolnum'] in com}


def view_no_serial(ob, data):
    """the strict view with the serial number of a function's own static (_next.95, a number the compiler gives by counting the declarations before
    it) cut off: only for a symbol that is not external and lies in __data (plan 1028.6, changed after the n01 result).  Returns (view, names cut)."""
    v = FA.strict_view(ob, data)
    y = [x for x in ob['symbols'] if not x['stab'] and x['kind'] != 'COMMON']
    assert sorted(x['name'] for x in y) == sorted(x[0] for x in v['symbols'])
    ser = {x['name'] for x in y if x['kind'] == 'SECT' and not x['ext'] and ob['sections'][x['sect'] - 1]['sectname'] == '__data' and re.match(r'^_\w+\.\d+$', x['name'])}
    cut = sorted(re.sub(r'\.\d+$', '', n) for n in ser)
    assert len(set(cut)) == len(cut)
    return dict(v, symbols=[(re.sub(r'\.\d+$', '', t[0]) if t[0] in ser else t[0],) + tuple(t[1:]) for t in v['symbols']]), cut


def same_as_p07(u, new, nd, old, od):
    """(ok, the COMMON names absent from new): the strict views equal but for the serial numbers of function statics; no COMMON record twice; the records of new are records of old; only
    header COMMONs may be missing; the own ones are there with their sizes; relocations use exactly the own ones that have a user, in both."""
    a, b, own = FA.commons_of(new), FA.commons_of(old), X.own_commons(u)
    gone = sorted(x[0] for x in set(b) - set(a))
    ok = (view_no_serial(new, nd) == view_no_serial(old, od) and len({x[0] for x in a}) == len(a) and len({x[0] for x in b}) == len(b) and set(a) <= set(b)
          and set(gone) <= set(X.HEADER_COMMONS) and {x[0]: x[3] for x in a if x[0] not in X.HEADER_COMMONS} == own
          and used_commons(new) == used_commons(old) == set(own) - NO_USER[u] and NO_USER[u] <= set(own))
    return ok, gone


def probe_lines_from(runs, exps, nn):
    """the first six p07 lines (-M and compile of the three single units) with the output names changed only."""
    n = len(UNITS)
    r, e = list(runs[:2 * n]), list(exps[:n])
    for j, u in enumerate(UNITS):
        o, w = X.out(P07, u), pout(nn, u)
        assert r[2 * j].split()[-2:] == ['-M', 'src/' + REL[u]] and r[2 * j + 1].split()[-2:] == ['-o', 'stage/' + o] and e[j] == 'EXPECT ' + o
        assert 'src/' + REL[u] in r[2 * j + 1].split()
        r[2 * j + 1] = r[2 * j + 1][:-len(o)] + w
        e[j] = 'EXPECT ' + w
    assert not any('P1027' in l for l in r + e)
    return r, e


def adopt_lines(base_text, p_runs, p_exps, nn):
    """the m3p1028-cc lines: the m3p1026-cc2 lines (prefix renamed) and then the six text-probe lines (output renamed only)."""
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
    assert not any(x in l for l in r + e for x in (BASE_PREFIX, 'N1028', 'P1027'))
    return r, e


def want_status(un):
    return 'text and data supported, bss unverified' if un == BSS_UNIT else 'supported'


def bss_infer(z, pointers, bss_index, obj_word, image_word, l1_place, in_image_bss, symbols_inside, others):
    """plan 1028.2 item 3.  z = the zerofill_sparc analysis (rejected for PTR_PROBLEM only); pointers = the __data relocations of the object that are
    local to the __bss section; obj_word / image_word = the pointer word of the object and of the original; l1_place = the L1 place of __bss;
    in_image_bss(lo, hi) -> bool; symbols_inside(lo, hi) -> names; others = the earlier candidates [(lo, hi, name)]."""
    rec, sec = z['records'], z['section']
    f = lambda k: [(x['field'], x['V']) for x in rec if x['type'] == k]
    u = dict(tool_problems=list(z['problems']), tool_solve=z['solve'], references=len(rec), kinds=dict(z['kinds']), section=dict(sec), candidate=None, records=rec)
    only_pointer = z['problems'] == [PTR_PROBLEM] and z['solve'] == 'problems'
    d, why = Z.solve(f('HI22'), f('LO10'))
    u['solve'] = why
    if d is None or not only_pointer:
        return dict(u, checks=dict(only_pointer_problem=only_pointer), ok=False, conclusion='fail', classification=None)
    lo = Z.place(sec['object_addr'], d)
    hi = lo + sec['size']
    q = pointers[0] if len(pointers) == 1 else {}
    c = collections.OrderedDict()
    c['only_pointer_problem'] = only_pointer
    c['range_not_wrapping'] = hi <= Z.M
    c['aligned'] = lo % sec['align'] == 0
    c['inside_zero_fill_image_section'] = in_image_bss(lo, hi)
    c['no_image_symbol_inside'] = symbols_inside(lo, hi) == []
    c['field_targets_in_range'] = bool(rec) and all(Z.target_in_range(x, sec['object_addr'], sec['size']) for x in rec)
    c['equal_to_l1_placement'] = l1_place == lo
    c['expected_place'] = [lo, hi] == [X.B0, X.B1]
    c['pointer_relocation'] = bool(q and q.get('address') == X.BODY['P']['bss']['pointer'] and q.get('type') == 0 and q.get('length') == 2 and not q.get('pcrel')
                                   and not q.get('extern') and not q.get('scattered') and q.get('symbolnum') == bss_index)
    c['pointer_word'] = obj_word is not None and 0 <= obj_word - sec['object_addr'] < sec['size'] and image_word == Z.place(obj_word, d)
    los = sorted((x for x in rec if x['type'] == 'LO10'), key=lambda x: (x['section'], x['address']))
    d2, why2 = Z.solve(f('HI22'), [((x['field'] + 4) % Z.B if k == 0 else x['field'], x['V']) for k, x in enumerate(los)])
    ov = MM.overlaps((lo, hi), others)
    con = Z.conclude(all(c.values()) and ov == [], d2 is None)
    ok = con == 'reference-inferred'
    return dict(u, candidate=[hex(lo), hex(hi)], checks=c, negative_check=dict(detected=d2 is None, why=why2), overlapping=ov, against=len(others),
                neighbours=KSA.neighbours((lo, hi), others), conclusion=con, ok=ok, classification='CODE+BSS_INFERRED' if ok else None)


def unit_ok(un, u):
    c = (u.get('equal_probe') is True and u.get('logs_equal_probe') is True and u.get('stderr_empty') is True and u.get('cmd_status') == ['0', '0']
         and u.get('equal_p07') is True and u.get('status') == want_status(un) and (u.get('data') or {}).get('ok') is True)
    if un == BSS_UNIT:
        return bool(c and u.get('bss_only_unverified') is True and (u.get('bss') or {}).get('ok') is True and u['bss'].get('classification') == 'CODE+BSS_INFERRED')
    return bool(c and u.get('supported') is True and u.get('bss') is None)


def accept(S):
    return all(S.get(k) is True for k in ACCEPT_KEYS)


def readme_ok(lines, before):
    if len(lines) != 61 or len(before) != 61 or lines[:45] != before[:45] or lines[46:] != before[46:] or not lines[45].startswith(before[45]):
        return False
    tail, cnt = lines[45][len(before[45]):], lambda s: sum(l.count(s) for l in lines)
    return tail.startswith(' 텍스트 [0xf00a32fc, 0xf00a5308)') and all(cnt(t) == 1 for t in TOK) and all(cnt(t) == 1 and t in tail for t in NEW4)


def provenance_ok(rows, u, file_sha):
    r = [x for x in rows if x[0] == OVL[u]]
    return bool(len(r) == 1 and len(r[0]) == 7 and r[0][1] == SOURCE[u] and 'plan 1028 (D366)' in r[0][5] and r[0][5].endswith('file SHA-256 ' + file_sha)
                and r[0][6].split('; ') == [REC1027[0], RECN, REC, NOTE])


def modifications_ok(lines, u):
    r = [l for l in lines if '`v183.34/sparc/%s`' % REL[u] in l]
    s = X.spec(u)
    return len(r) == 1 and r[0].startswith('| 2026-12-19 | ') and 'plan 1028 (D366)' in r[0] and hex(s['funcs'][0][1]) in r[0]


def body_of(u):
    """the p07 body of the unit."""
    return open(X.part(P07, X.UNITS[u][1][0]), encoding='latin1', newline='').read()


def notice_head():
    """what sparc_init.c starts with: Darwin i386_init.c:1-23 (APSL), the Modified line, Darwin :25-34 (NeXT), the NeXTMach machargs.c notice."""
    d = open(DARWIN, encoding='latin1').read().split('\n')
    n = open(MACHARGS, encoding='latin1').read().split('\n')[1]
    assert n == ' * Copyright (c) 1987, 1988 NeXT, Inc.' and d[23] == d[34] == ''
    return '\n'.join(d[:23]) + '\n\n/* Modified 2026-12-19: see 07_kernel/MODIFICATIONS.md */\n\n' + '\n'.join(d[24:34]) + '\n\n/*\n * NeXTMach next/machargs.c:\n' + n + '\n */\n\n'


def notices_ok(t):
    """t = {unit: text}: the two notices at the head of sparc_init.c, once; no notice in the two authored files."""
    h = notice_head()
    return bool(t['sparc_init'].startswith(h) and t['sparc_init'].count('Copyright') == h.count('Copyright') and 'zero_fill_data() of the Darwin file' in t['sparc_init']
                and not any(w in t[u] for u in ('srmmu_init', 'rmap') for w in ('Copyright', 'APPLE_LICENSE')))


# ---- file parts ----
def texts_ok(nn):
    """each text ends with the body (bytes) and has LF only; the notices are right."""
    t = {u: open(src(nn, u), encoding='latin1', newline='').read() for u in UNITS}
    return notices_ok(t) and all(t[u].endswith(';\n' + body_of(u)) and t[u].count(body_of(u)) == 1 and '\r' not in t[u] for u in UNITS)


def probe_stage_check(nn):
    b, m = X.base_check(), json.load(open(pstage(nn) + '.manifest.json'))
    w = P.walk(pstage(nn))
    add = {REL[u]: sha(src(nn, u)) for u in UNITS}
    assert texts_ok(nn) and w == dict(b, **add) and not set(add) & set(b)
    assert m == dict(plan=1028, iteration=vid(nn), base=X.BASE, base_manifest_sha256=X.BASE_SHA, added=add)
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
    json.dump(dict(plan=1028, iteration=vid(nn), base=X.BASE, base_manifest_sha256=X.BASE_SHA, added={REL[u]: sha(src(nn, u)) for u in UNITS}),
              open(st + '.manifest.json', 'w'), indent=1)
    print('stage', st, len(probe_stage_check(nn)), 'base', len(b))


def probe_lines(nn):
    return probe_lines_from(*X.commands(P07), nn)


def lines_now():
    assert sha(BASE_CMD[0]).startswith(BASE_CMD[1])
    r, e = probe_lines(ADOPT_NN)
    return adopt_lines(open(BASE_CMD[0]).read(), r, e, ADOPT_NN)


def evaluate(O, p, un, names, inames, dep_ok, compiled, global_ok, stderr_empty):
    """the plan 1027 judgement (gates, L1, data check) of one object."""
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
    q = p07obj(un)
    u['equal_p07'], u['commons_absent'] = same_as_p07(un, ob, dd, macho_obj.parse(rb(q)), rb(q))
    return u


def dep_ok_text(text, u, st):
    """the -M output: the right target and source first, and every prerequisite a file of the stage."""
    w = text.replace('\\\n', ' ').split()
    d = [x for x in w if not x.endswith(':')]
    return bool(w and w[0] == u + '.o:' and d and d[0] == 'src/' + REL[u] and all(x.startswith('src/') and os.path.isfile(os.path.join(st, os.path.normpath(x)[4:])) for x in d)), sorted(set(d))


def p07_ok():
    """the plan 1027 record (pinned) pins the p07 compare output, and that output pins the three p07 objects with their judgements."""
    r = json.load(open(REC1027[0]))
    c, h = r['iterations']['p07']['compare']
    q = json.load(open(c))['summary']['units']
    return (sha(REC1027[0]).startswith(REC1027[1]) and r['plan'] == 1027 and sha(c) == h and r['iterations']['p07']['forms']['F3'] is True
            and all(sha(X.part(P07, b)) == r['iterations']['p07']['parts'][os.path.basename(X.part(P07, b))] for b in [X.HEAD] + list(X.BODY))
            and all(q[u]['object'] == [p07obj(u), sha(p07obj(u))] and q[u]['status'] == want_status(u) for u in UNITS))


def others37():
    """the 37 earlier __bss candidates (36 of plan 1023's comparison and its mb_machdep one)."""
    b = json.load(open(FA.REC))['summary']['units'][FA.BSS_UNIT]['bss']
    assert b['classification'] == 'CODE+BSS_INFERRED'
    o = FA.others36() + [(int(b['candidate'][0], 16), int(b['candidate'][1], 16), FA.OUTNAME[FA.BSS_UNIT])]
    assert len(o) == N_BSS == len({KSA.norm(x[2]) for x in o})
    return o


def bss_of(O, p, l1_place):
    """the plan 1028 __bss inference of the object file p."""
    dd = rb(p)
    ob = macho_obj.parse(dd)
    sec = {(x['segname'], x['sectname']): x for x in ob['sections']}
    D, B = sec[('__DATA', '__data')], sec[('__DATA', '__bss')]
    z = Z.analyse(O, os.path.basename(p), p)
    ptr = [q for q in D['relocs'] if not q.get('extern') and (q.get('symbolnum') == B['index'] if not q.get('scattered') else B['addr'] <= q['value'] < B['addr'] + B['size'])]
    at = X.BODY['P']['bss']['pointer']
    word = struct.unpack('>I', dd[D['offset'] + at:D['offset'] + at + 4])[0]
    image = struct.unpack('>I', O.img.read(X.BODY['P']['data']['addr'] + at, 4))[0]
    isec = [x for x in O.img.o['sections'] if (x['segname'], x['sectname']) == ('__DATA', '__bss')]
    inside = lambda lo, hi: any(x['addr'] <= lo and hi <= x['addr'] + x['size'] and (x['flags'] & 0xff) == Z.S_ZEROFILL for x in isec)
    syms = lambda lo, hi: sorted(y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT' and lo <= y['value'] < hi)
    return bss_infer(z, ptr, B['index'], word, image, int(l1_place, 16) if l1_place else None, inside, syms, others37())


TOOLS = ('m4_sparc_srmadopt.py', 'm4_sparc_srm.py', 'm4_sparc_clmadopt.py', 'zerofill_sparc.py', 'm5_sparc_minimon.py', 'm4_sparc_faadopt.py', 'm4_sparc_ckd.py', 'm4_sparc_ntadopt.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')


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
    S['records_ok'] = p07_ok()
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
        e['bss'] = bss_of(O, R + prid(nn) + '/out/' + pout(nn, u), e['placements'].get('__DATA,__bss')) if u == BSS_UNIT else None
        e['source'], e['source_sha256'], e['dependencies'] = src(nn, u), sha(src(nn, u)), len(deps)
        e['ok'] = e['status'] == want_status(u) and e['equal_p07'] and dok and (u != BSS_UNIT or e['bss']['ok'])
        S['units'][u] = e
    S['supported'] = S['global_ok'] and all(v['ok'] for v in S['units'].values())
    files = [src(nn, u) for u in UNITS] + [p07obj(u) for u in UNITS] + [X.BASE + '.manifest.json', pstage(nn) + '.manifest.json', REC1027[0], DARWIN, MACHARGS, R + 'tools/' + prid(nn) + '.cmd',
                                                                      R + prid(nn) + '/output.manifest'] + list(f)
    json.dump(dict(plan=1028, part='text probe', decisions=['D366'], iteration=vid(nn), run=prid(nn), inputs={x: sha(x) for x in files}, tools=tool_hashes(),
                   limits='SPARC only, compile only; a probe stage, nothing is accepted here; the heads differ from p07 by unused declarations and imports and by the notices and '
                          'comments', summary=S), open(outp, 'w'), indent=1)
    print(json.dumps({k: S[k] for k in S if k.endswith('_ok') or k in ('run', 'supported')}, indent=1))
    for u, v in S['units'].items():
        print(u, v['status'], 'equal p07', v['equal_p07'], 'deps', v['dependencies'], 'commons absent', v['commons_absent'], 'bss', (v['bss'] or {}).get('classification'), 'ok', v['ok'])
    return S['supported']


def cmd_compare(outp):
    import stage_sparc as SS
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    rn, rf = json.load(open(RECN)), json.load(open(RECCL[0]))
    S['image_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    S['texts_ok'] = texts_ok(ADOPT_NN) and all(rb(OVL[u]) == rb(src(ADOPT_NN, u)) and sha(OVL[u]) == SS.SR1028[REL[u]] == rn['summary']['units'][u]['source_sha256']
                                               and os.stat(OVL[u]).st_mode & 0o777 == 0o644 and not os.path.exists('07_kernel/' + REL[u])
                                               and not os.path.exists('07_kernel/v183.34/common/' + REL[u]) for u in UNITS)
    S['records_ok'] = (p07_ok() and rn['plan'] == 1028 and rn['summary']['supported'] is True and rn['iteration'] == vid(ADOPT_NN)
                       and sha(RECCL[0]).startswith(RECCL[1]) and rf['summary']['accepted'] is True)
    S['fingerprints_ok'] = {rb(p) for p in FP} == {rb(X.FP_BASE)}
    S['original_ok'] = X.original_ok(O)
    m, b = json.load(open(STAGE + '.manifest.json')), {e[0]: e for e in json.load(open(X.BASE + '.manifest.json'))['files']}
    f = {e[0]: e for e in m['files']}
    S['stage'] = dict(files=len(f), replaced=len(m['replaced']), added=len(m['added']), precheck=len(m['precheck']), manifest_sha256=sha(STAGE + '.manifest.json'))
    S['stage_ok'] = (m['plan'] == 1028 and m['test_stage'] == X.BASE and m['test_stage_manifest_sha256'] == X.BASE_SHA == sha(X.BASE + '.manifest.json')
                     and (len(f), len(m['replaced']), len(m['added'])) == (943, 73, 61) and len(m['precheck']) == 9 and all(x['ok'] for x in m['precheck'])
                     and set(f) == set(b) | set(REL.values()) and all(f[k] == b[k] for k in b) and all(f[REL[u]] == [REL[u], OVL[u], sha(OVL[u])] for u in UNITS)
                     and P.walk(STAGE) == {k: e[2] for k, e in f.items()})
    g, g0 = json.load(open(GATES)), json.load(open(GATES1026))
    S['gates_ok'] = g['plan'] == 1028 and set(g['gates']) == set(g0['gates']) | {'sparc1026'} and len(g['gates']) == 92 and all(v['ok'] for v in g['gates'].values())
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
    known = sorted(KSA.norm(x[2]) for x in others37())
    S['bss_set'] = dict(before=len(was), now=len(now), new=sorted(set(now) - set(was)))
    S['bss_set_ok'] = was == known and len(was) == N_BSS and S['bss_set']['new'] == [KSA.norm(OUTNAME[BSS_UNIT])] and len(now) == N_BSS + 1
    S['notices_ok'] = notices_ok({u: rb(OVL[u]).decode('latin1') for u in UNITS})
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
        u['bss'] = bss_of(O, p, u['placements'].get('__DATA,__bss')) if un == BSS_UNIT else None
        sp = X.spec(un)
        u['names'] = [x for x, y, z in sp['funcs'] if x not in sp['local_text']]
        u['unnamed'] = [dict(address=hex(y), size=z, provisional_name=x) for x, y, z in sp['funcs'] if x in sp['local_text']]
        u['ok'] = unit_ok(un, u)
        S['units'][un] = u
    S['units_ok'] = all(v['ok'] for v in S['units'].values())
    rows = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l]
    note = open(NOTE, encoding='ascii').read()
    S['provenance_ok'] = all(provenance_ok(rows, u, sha(OVL[u])) and note.count(sha(OVL[u])) == 1 for u in UNITS) and note.count(REC) == 1
    md = open('07_kernel/MODIFICATIONS.md', encoding='utf-8').read().split('\n')
    S['modifications_ok'] = all(modifications_ok(md, u) for u in UNITS)
    S['readme_ok'] = readme_ok(open(README, encoding='utf-8').read().split('\n'), open(README_BEFORE, encoding='utf-8').read().split('\n'))
    dl = [l for l in open('02_plan/DECISIONS.md', encoding='utf-8') if l.startswith('| D366 | 사용자 확정 |')]
    S['decision_ok'] = len(dl) == 1 and '사용자 답 "신중하게 진행하세요"' in dl[0] and '세 파일(F3' in dl[0]
    S['accepted'] = accept(S)
    om = [x for u in UNITS if u != BSS_UNIT for x in S['units'][u]['names']]
    cb = S['units'][BSS_UNIT]['names']
    L0 = rf['summary']['m4_ledger']
    assert (L0['accepted'], L0['by_grade']) == LEDGER_BEFORE
    acc, bg = PPA.ledger(LEDGER_BEFORE, om, cb, S['accepted'])
    S['m4_ledger'] = dict(accepted=acc, by_grade=bg, before_accepted=LEDGER_BEFORE[0], added_object_match=om, added_cbi=cb, unnamed=S['units'][BSS_UNIT]['unnamed'])
    files = [OVL[u] for u in UNITS] + [src(ADOPT_NN, u) for u in UNITS] + [RECN, REC1027[0], RECCL[0], FA.REC, NOTE, DARWIN, MACHARGS, STAGE + '.manifest.json', X.BASE + '.manifest.json', GATES,
                                                                        GATES1026, BASE_CMD[0], R + 'tools/' + RUN + '.cmd', rd + '/output.manifest', README_BEFORE] + list(FP)
    json.dump(dict(plan=1028, part='adoption', decisions=['D365', 'D366'], run=RUN, stage=STAGE, inputs={x: sha(x) for x in files}, tools=tool_hashes(('stage_sparc.py',)),
                   limits='SPARC only, compile only (no link, no boot); the division into three files is the user choice (D366): plan 1027 found sparc_init+srmmu_init and '
                          'srmmu_init+rmap joined matching too; the texts are written to the original bytes (D024); getargs, isargsep, argstrcpy and getval follow NeXTMach, the '
                          'kernargs table, clear_bss and setup_slot are near Darwin 0.1 (notices in the file; the license judgement is the user choice, D017); the sparc_init __bss is '
                          'reference-inferred (CODE+BSS_INFERRED): its contents cannot be compared; the twenty own COMMON symbols match in name and size only, seven have no user in '
                          'these texts; the case values in setup_slot and one unused static are guesses; file names and structure, field, static and variable names are provisional', summary=S), open(outp, 'w'), indent=1)
    print(json.dumps({k: S[k] for k in list(ACCEPT_KEYS) + ['accepted', 'stage', 'run', 'cohort', 'bss_set']}, indent=1))
    for un, u in S['units'].items():
        print(un, u['status'], 'p07', u['equal_p07'], 'probe', u['equal_probe'], 'file', u['file_equal_probe'], 'bss', (u['bss'] or {}).get('classification'), 'ok', u['ok'])
    print('ledger', acc, bg)
    return S['accepted']


def main():
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == 'probe-stage':
        cmd_probe_stage(check_nn(a[1]))
    elif len(a) == 2 and a[0] == 'probe-cmd':
        probe_stage_check(check_nn(a[1]))
        FA.write_cmd(prid(a[1]), 'plan 1028 (D366) %s: the sparc_init, srmmu_init and rmap texts with the plan 1027 p07 lines (output renamed), from %s' % (vid(a[1]), pstage(a[1])),
                     *probe_lines(a[1]))
    elif len(a) == 3 and a[0] == 'probe-compare':
        sys.exit(0 if cmd_probe_compare(check_nn(a[1]), a[2]) else 1)
    elif a == ['cmd']:
        FA.write_cmd(RUN, 'plan 1028 (D366): the m3p1026-cc2 lines (288 objects, prefix renamed) and the six n%s lines (output renamed), from %s' % (ADOPT_NN, STAGE), *lines_now())
    elif len(a) == 2 and a[0] == 'compare':
        sys.exit(0 if cmd_compare(a[1]) else 1)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
