#!/usr/bin/env python3
"""m4_sparc_pmadopt.py -- plan 1032 (M4-SPARC-100, D370): text [0xf009c0a8, 0xf00a14a8) 21,504 B, 58 functions, as one SPARC overlay file
07_kernel/v183.34/sparc/src/machdep/sparc/pmap.c (form J of plan 1031, the user choice), and the four functions of pmap_srmmu.c that get a struct
tblref changed to take it by value.
Text probe (nNN): pmap.c = the two notices of Darwin 0.1 machdep/i386/pmap.c + its own head (the declarations of the plan 1031 p04 shared head that
the file needs) + the p04 bodies P and X byte for byte; pmap_srmmu.c = the plan 1030 text with the code lines of the plan 1031 diagnosis byval3.  The
run compiles ALL objects before 07 is touched: the m3p1030-cc lines (293 objects, output prefix renamed) + the two p04 lines of the joined unit
(source and output renamed), from m3p1030-stage + the two texts.
Judged: pmap.o with the plan 1031 gates, data check and judge (m4_sparc_pmap.py, unit pmap_whole) and against the p04 object; pmap_srmmu.o by
code_view (plan 1030.2: everything outside the debug symbols) against the base object and with the plan 1029 judge; the other 292 objects and the
584 earlier logs byte for byte.
Adoption: run m3p1032-cc, the same lines from m3p1032-stage (stage_sparc.py --plan 1032).  Accepted only when both stages and both runs are equal in
every file (of the runs all but run.json, which names the run), the judgement holds again, and gates, document rows and notices hold.  SPARC only, compile only (no link, no boot).
  python3 10_tools/reconstruction/m4_sparc_pmadopt.py probe-stage NN | probe-cmd NN | probe-compare NN RECORD.json | cmd | compare RECORD.json
"""
import sys, os, re, json, collections, shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
import m5_sparc_probe as P
import m5_sparc_vuadopt as VA
import m4_sparc_pmap as X
import m4_sparc_fbm as FBM
import m4_sparc_maadopt as MAA
import m4_sparc_ntadopt as NT
import m4_sparc_ccadopt as CC
import m4_sparc_ppadopt as PPA
import m4_sparc_faadopt as FA
import m4_sparc_sptadopt as SA
from m5_sparc_vmkern import obj_symbols

R = '08_build/runs/'
P04, UNIT = '04', 'pmap_whole'
NEW, OLD = 'src/machdep/sparc/pmap.c', 'src/machdep/sparc/pmap_srmmu.c'
SP = '07_kernel/v183.34/sparc/'
OVL = {k: SP + k for k in (NEW, OLD)}
OLD_SHA = '29c8ad0f'
BYVAL = (R + 'tools/m4p1031-diag-byval3-stage/src/machdep/sparc/diag_b.c', '9eef231b')
BYVAL_FUNCS = ('set_invalidpte', 'update_pte', 'set_pte', 'set_pte_modref')
DARWIN = ('01_resources/upstream/darwin01/kernel/machdep/i386/pmap.c', ((1, 23), (25, 34)))
IMPORT1, DECL1 = '#import <mach/mach_types.h>\n', '#define\tLEVEL_REGION'
DROPPED = ('struct pgdesc;', 'struct pmap;', 'extern vm_size_t\tpage_size, page_mask;', '#define\tREG_TBL_SIZE\t1024', '#define\tMIN_REG_POOLS\t10', '#define\tMIN_SEG_POOLS\t100',
           '#define\tpool_init(h) \\', '\t((h)->ph_next = (h)->ph_prev = (struct pool *)(h), (h)->ph_count = 0)',
           'extern struct pmap_info\tpmap_info;', 'extern struct pgdesc\t*pg_desc_tbl;', 'extern struct context\t*context_table;',
           'extern struct pool\t*del_first_pool();', 'extern void\t\tadd_pool(), del_any_pool();')      # plan 1032.5: not used, or declared before by a header or the file itself
CHANGED = {'extern void\t\tpmap_print_info(), pmap_vacflush(), pmap_dealloc_seg_entry(), check_pmap();': 'extern void\t\tpmap_print_info(), pmap_vacflush(), pmap_dealloc_seg_entry();'}
NAMED = ('pmap_allocate_mapping', 'pmap_destroy', 'pmap_reference', 'pmap_enter', 'pmap_enter_shared_range', 'pmap_page_protect', 'pmap_extract', 'pmap_clear_modify',
         'pmap_clear_reference', 'pmap_enter_range', 'pmap_remove_all', 'pmap_check_page_attrib', 'pmap_is_modified', 'pmap_is_referenced', 'pmap_attribute')      # in the head comment
MAX_NN = 3
REC1031 = ('09_validation/reconstruction/m4-sparc-pmap-1031-20261219.json', '3e6003a8')
REC1030 = (SA.REC, '199518ff')
RECN = '09_validation/reconstruction/m4-sparc-pman-1032-20261219.json'
REC = '09_validation/reconstruction/m4-sparc-pmap-adopt-20261219.json'
NOTE = '06_reconstruction/evidence/sparc-pmap.md'
NOTE1030 = SA.NOTE
ADOPT_NN = '01'
RUN, STAGE, PREFIX = 'm3p1032-cc', R + 'tools/m3p1032-stage', 'V1032__'
BASE_RUN, BASE_PREFIX, BASE_CMD = 'm3p1030-cc', 'V1030__', (R + 'tools/m3p1030-cc.cmd', 'd71e6fe2')
BASE_N, BASE_LAST = (584, 293), 'V1030__S4_061__simple_lock.o'
SRMMU_KEY = 'S4_060__pmap_srmmu.o'
OUTNAME = 'V1032__S4_062__pmap.o'
GATES, GATES1030 = '08_build/artifacts/m3p1032/gates/gates.json', '08_build/artifacts/m3p1030/gates/gates.json'
FP = tuple('08_build/artifacts/m4p1032/%s-tools-%s.txt' % (a, b) for a in ('n01', 'full') for b in ('pre', 'post'))
README, README_BEFORE = '07_kernel/v183.34/README.md', 'scratch/p1032/README.before1032'
TOK = tuple(SA.TOK) + tuple(SA.NEW3)
NEW2 = ('`sparc/%s`' % NEW, '`--plan 1032`')
LEDGER_BEFORE = (676, {'OBJECT_MATCH': 604, 'CODE_BSS_INFERRED': 72})
N_BSS = 38
TAG = 'plan 1032 (D370)'
ACCEPT_KEYS = ('image_ok', 'texts_ok', 'records_ok', 'fingerprints_ok', 'original_ok', 'stage_ok', 'stages_equal', 'gates_ok', 'run_ok', 'commands_ok', 'runs_equal', 'cohort_ok',
               'bss_set_ok', 'units_ok', 'provenance_ok', 'modifications_ok', 'readme_ok', 'decision_ok')
sha, shab, rb, rt = X.sha, SA.shab, SA.rb, SA.rt
vid = lambda nn: 'n' + nn
src = lambda nn, k: 'scratch/p1032/iter/%s/%s' % (vid(nn), os.path.basename(k))
pstage = lambda nn: R + 'tools/m4p1032-%s-stage' % vid(nn)
prid = lambda nn: 'm4p1032-sparc-%s' % vid(nn)
P04OBJ = R + X.rid(P04) + '/out/' + X.out(P04, UNIT)


# ---- pure parts (tested by test_m4_sparc_pmadopt.py) ----
def check_nn(nn):
    assert re.match(r'^\d\d$', nn) and 1 <= int(nn) <= MAX_NN, nn
    return nn


def notices(darwin):
    """the two notices of the Darwin file, byte for byte."""
    L = darwin.split('\n')
    return tuple('\n'.join(L[a - 1:b]) for a, b in DARWIN[1])


def pmap_text_ok(t, head, bodies, darwin):
    """pmap.c: the two Darwin notices first, each once, with the Modified line between them; the imports of the p04 head; its declarations without the
    DROPPED lines and with the CHANGED one; the bodies at the end, once; the head comment names the functions of NAMED; LF, ASCII."""
    n1, n2 = notices(darwin)
    if not (t.startswith(n1 + '\n\n/* Modified 2026-12-19: see 07_kernel/MODIFICATIONS.md */\n\n' + n2 + '\n\n/*\n * pmap.c -- ') and t.count(n1) == 1 and t.count(n2) == 1):
        return False
    if not (t.endswith(bodies) and t.count(bodies) == 1 and t.isascii() and '\r' not in t and t.count('Copyright') == 3 and 'probe' not in t and 'shared head' not in t):
        return False
    mine = SA.code_lines(t[:len(t) - len(bodies)])
    want = SA.code_lines(head[head.index(IMPORT1):])
    if any(want.count(x) != 1 for x in DROPPED + tuple(CHANGED)):
        return False
    com = t[t.index(' * pmap.c -- '):t.index(IMPORT1)]
    return mine == [CHANGED.get(x, x) for x in want if x not in DROPPED] and all(com.count('%s()' % f) >= 1 for f in NAMED)


def srmmu_text_ok(t, old, byval):
    """pmap_srmmu.c: the code lines of the byval3 text; against the plan 1030 text only the four functions and comments differ."""
    if SA.code_lines(t) != SA.code_lines(byval) or not t.isascii() or '\r' in t or 'Copyright' in t:
        return False

    def cut(x):
        s = re.sub(r'/\*.*?\*/', '', x, flags=re.S)
        got = []
        for f in BYVAL_FUNCS:
            a = re.search(r'(?m)^%s\(' % f, s)
            if not a:
                return None, None
            b = s.index('\n}\n', a.start()) + 3
            got.append(s[a.start():b])
            s = s[:a.start()] + s[b:]
        return [l.rstrip() for l in s.split('\n') if l.strip()], got
    (a, fa), (b, fb) = cut(t), cut(old)
    return a is not None and a == b and all('\tstruct tblref\tentry;' in x and '*e = ' not in x for x in fa) and all('\tstruct tblref\t*entryp;' in x for x in fb)


def same_as_p04(new, nd, old, od):
    """(everything outside the debug symbols equal, COMMON included; symbol order equal)."""
    return SA.same_code((new, nd), (old, od))


def lines_from(base_text, p_runs, p_exps):
    """the m3p1030-cc lines (prefix renamed), then the -M and the compile line of the p04 joined unit with source and output renamed."""
    Ls = base_text.split('\n')
    br, be = [l for l in Ls if l.startswith('RUN ')], [l for l in Ls if l.startswith('EXPECT ')]
    assert (len(br), len(be)) == BASE_N and br[-1].endswith(' -o stage/' + BASE_LAST) and be[-1] == 'EXPECT ' + BASE_LAST
    assert all(l.startswith(('RUN ', 'EXPECT ', '# ')) or l == '' for l in Ls)
    r = MAA.rename(br, BASE_PREFIX, PREFIX, sum(1 for l in br if '-o' in l.split()), 0)
    e = MAA.rename(be, BASE_PREFIX, PREFIX, 0, len(be))
    order = list(X.UNITS)
    assert len(p_runs) == 2 * len(order) and len(p_exps) == len(order)

    def two(u, j):
        a, b = 'src/' + X.rel(u), 'stage/' + X.out(P04, u)
        q = []
        for l, m in zip(p_runs[2 * j:2 * j + 2], ([a], [a, b])):
            w = l.split()
            assert sorted(x for x in w if x in (a, b)) == sorted(m) and (w[-2:] == ['-M', a] or w[-2:] == ['-o', b]), l
            q.append(' '.join('src/' + NEW if x == a else 'stage/' + OUTNAME if x == b else x for x in w))
        assert p_exps[j] == 'EXPECT ' + X.out(P04, u)
        return q
    q = two(UNIT, order.index(UNIT))
    assert X.rel('pmap') == NEW and q == two('pmap', order.index('pmap'))              # the P unit of the probe had this path already
    r += q
    e.append('EXPECT ' + OUTNAME)
    assert (len(r), len(e)) == (BASE_N[0] + 2, BASE_N[1] + 1) and len(set(e)) == len(e) and not any(x in l for l in r + e for x in (BASE_PREFIX, 'P1031'))
    return r, e


def cohort_judge(rows, logs_differ):
    """rows = [(key, file_equal, code_equal, order_equal)] of the 293 earlier objects."""
    k = [x for x in rows if x[0] == SRMMU_KEY]
    c = collections.OrderedDict()
    c['objects'] = len(rows) == BASE_N[1] == len({x[0] for x in rows})
    c['others_identical'] = all(x[1] for x in rows if x[0] != SRMMU_KEY)
    c['srmmu_same_code'] = len(k) == 1 and k[0][2] is True and k[0][3] is True
    c['logs_identical'] = logs_differ == []
    return c


def unit_ok(u):
    return bool(u.get('status') == 'supported' and u.get('supported') is True and u.get('same_as_probe') is True and u.get('stderr_empty') is True and u.get('dep_ok') is True
                and u.get('cmd_status') == ['0', '0'] and (u.get('data') or {}).get('ok') is True)


def accept(S):
    return all(S.get(k) is True for k in ACCEPT_KEYS)


def readme_ok(lines, before):
    if len(lines) != 61 or len(before) != 61 or lines[:45] != before[:45] or lines[46:] != before[46:] or not lines[45].startswith(before[45]):
        return False
    tail, cnt = lines[45][len(before[45]):], lambda s: sum(l.count(s) for l in lines)
    return tail.startswith(' 텍스트 [0xf009c0a8, 0xf00a14a8)') and all(cnt(t) == 1 for t in TOK) and all(cnt(t) == 1 and t in tail for t in NEW2)


def provenance_ok(rows, shas):
    """shas = {07 path: file SHA-256} of the new file and of pmap_srmmu.c."""
    ok = True
    for p, h in shas.items():
        r = [x for x in rows if x[0] == p]
        new = p == OVL[NEW]
        ok = ok and len(r) == 1 and len(r[0]) == 7 and r[0][1] == ('authored+darwin01' if new else 'authored') and TAG in r[0][5] and r[0][5].endswith('file SHA-256 ' + h) \
            and r[0][6].split('; ') == ([] if new else [SA.REC1029[0], SA.RECN, SA.REC, NOTE1030]) + [REC1031[0], RECN, REC, NOTE]
        if new and ok:
            ok = '07_kernel/LICENSES/APSL-1.0.txt' in r[0][4] and 'kernel/machdep/i386/pmap.c:1-23 (APSL notice), 25-34 (NeXT 1992 notice' in r[0][3] and all(f in r[0][3] for f in NAMED)
    return bool(ok and set(shas) == set(OVL.values()) and sum(TAG in '\t'.join(x) for x in rows) == 2)


def modifications_ok(lines):
    r = [l for l in lines if TAG in l]
    return len(r) == 2 and all(sum('`v183.34/sparc/%s`' % k in l for l in r) == 1 for k in (NEW, OLD)) and all(l.startswith('| 2026-12-19 | ') for l in r)


# ---- file parts ----
def files_of(nn):
    """{stage path: text of the iteration}"""
    return {k: src(nn, k) for k in (NEW, OLD)}


def texts_ok(nn):
    old = rt(os.path.join(X.BASE, OLD))
    assert shab(old.encode('latin1')).startswith(OLD_SHA) and sha(BYVAL[0]).startswith(BYVAL[1])
    f = files_of(nn)
    return (pmap_text_ok(rt(f[NEW]), rt(X.part(P04, X.HEAD)), ''.join(rt(X.part(P04, b)) for b in X.UNITS[UNIT][1]), rt(DARWIN[0]))
            and srmmu_text_ok(rt(f[OLD]), old, rt(BYVAL[0])))


def probe_manifest(nn):
    f = {k: sha(p) for k, p in files_of(nn).items()}
    return dict(plan=1032, iteration=vid(nn), base=X.BASE, base_manifest_sha256=X.BASE_SHA, changed={OLD: f[OLD]}, added={NEW: f[NEW]})


def probe_stage_check(nn):
    b, f = X.base_check(), {k: sha(p) for k, p in files_of(nn).items()}
    w = P.walk(pstage(nn))
    assert texts_ok(nn) and w == dict(b, **f) and set(f) - set(b) == {NEW} and b[OLD].startswith(OLD_SHA) and b[OLD] != f[OLD]
    assert json.load(open(pstage(nn) + '.manifest.json')) == probe_manifest(nn)
    return w


def cmd_probe_stage(nn):
    X.base_check()
    st = pstage(nn)
    assert texts_ok(nn) and not os.path.exists(st) and not os.path.exists(st + '.manifest.json')
    shutil.copytree(X.BASE, st, symlinks=False)
    for k, p in files_of(nn).items():
        q = os.path.join(st, k)
        assert os.path.exists(q) == (k == OLD)
        if k == OLD:
            os.remove(q)
        shutil.copyfile(p, q)
        os.chmod(q, 0o644)
    json.dump(probe_manifest(nn), open(st + '.manifest.json', 'w'), indent=1)
    print('stage', st, len(probe_stage_check(nn)))


def lines_now():
    assert sha(BASE_CMD[0]).startswith(BASE_CMD[1])
    return lines_from(open(BASE_CMD[0]).read(), *X.commands(P04))


def evaluate(O, p, names, inames, dep_ok, global_ok, stderr_empty):
    """the plan 1031 judgement (gates, L1, data check) of one object as the joined unit, and the comparison with the p04 object."""
    dd = rb(p)
    ob = macho_obj.parse(dd)
    s, syms, tg = X.spec(UNIT), obj_symbols(ob), FBM.reloc_targets(ob, dd)
    u = collections.OrderedDict(object=[p, shab(dd)], sections=[[x['segname'], x['sectname'], x['size'], x.get('nreloc')] for x in ob['sections']])
    u['gates'] = X.gates(ob, syms, UNIT, names, inames, tg, O.img.read(s['funcs'][0][1], X.MDC.size_of(s['funcs'])))
    u['targets_outside'] = [list(t) for t in tg if not t[5]][:20]
    sn = {x['index']: '%s,%s' % (x['segname'], x['sectname']) for x in ob['sections']}
    c = O.mod.compare(O.img, p, {k: int(v, 16) for k, v in X.want_places(UNIT).items()}, None, {'__TEXT,__text'})
    u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    u['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
    u['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], image_range=f['image_range'], verdict=f['verdict'], bytes=f['byte_differences'],
                           refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified']), data_sections={sn[k]: v for k, v in sorted(f['data_sections'].items())})
                      for f in c['functions']]
    ds = [x for x in ob['sections'] if (x['segname'], x['sectname']) == ('__DATA', '__data')]
    u['data'] = X.data_check(UNIT, dd[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if len(ds) == 1 else None, ds[0]['relocs'] if len(ds) == 1 else [],
                             O.img.read(s['data']['addr'], s['data']['orig']), (c.get('sections') or {}).get('__DATA,__data'))
    u['stderr_empty'], u['dep_ok'] = stderr_empty, dep_ok
    u.update(X.judge(UNIT, True, dep_ok, True, u['gates'], u['l1'], u['placements'], u['functions'], global_ok, u['data']['ok'], stderr_empty, CC.bss_relocs(ob, [x for x in ob['sections'] if x['sectname'] == '__text'][0])))
    u['same_as_probe'], u['symbol_order_same'] = same_as_p04(ob, dd, macho_obj.parse(rb(P04OBJ)), rb(P04OBJ))
    return u


def p04_ok():
    """the plan 1031 record (pinned) pins the p04 comparison, and that one the p04 object with its judgement; the parts are unchanged."""
    r = json.load(open(REC1031[0]))
    it = r['iterations']['p04']
    c, h = it['compare']
    q = json.load(open(c))['summary']['units'][UNIT]
    return (sha(REC1031[0]).startswith(REC1031[1]) and r['plan'] == 1031 and sha(c) == h and it['forms']['J'] is True
            and all(sha(X.part(P04, os.path.splitext(b)[0] if b != X.HEAD else b)) == v for b, v in it['parts'].items())
            and q['object'] == [P04OBJ, sha(P04OBJ)] and q['status'] == 'supported')


def dep_ok_text(text, k, st):
    """the -M output: the right target and source first, and every prerequisite a file of the stage."""
    w = text.replace('\\\n', ' ').split()
    d = [x for x in w if not x.endswith(':')]
    return bool(w and w[0] == os.path.basename(k)[:-2] + '.o:' and d and d[0] == 'src/' + k
                and all(x.startswith('src/') and os.path.isfile(os.path.join(st, os.path.normpath(x)[4:])) for x in d)), sorted(set(d))


def judge_run(O, S, rid, st):
    """the base cohort and the two changed objects of the run rid from the stage st; fills S."""
    runs, exps = lines_now()
    S['run'], names = NT.integrity(rid, st)
    S['run_ok'] = all(S['run'].values())
    S['commands_ok'] = NT.runs_of(rid) == runs and ['EXPECT ' + x for x in names] == exps
    bn = [l.split()[1] for l in open(BASE_CMD[0]).read().split('\n') if l.startswith('EXPECT ')]
    bd, rd, n = R + BASE_RUN + '/out/', R + rid + '/out/', BASE_N[0]
    rows, notes = [], {}
    for x in bn:
        k = x[len(BASE_PREFIX):]
        a, b = rb(bd + x), rb(rd + PREFIX + k)
        if a == b:
            rows.append((k, True, True, True))
            continue
        oa, ob = macho_obj.parse(a), macho_obj.parse(b)
        rows.append((k, False) + SA.same_code((ob, b), (oa, a)))
        notes[k] = SA.stab_note(oa, ob)
    ld = [k for k in range(n) if VA.log(bd + '_log', k) != VA.log(rd + '_log', k)]
    c = cohort_judge(rows, ld)
    c['names'] = [x[len(PREFIX):] for x in names[:len(bn)]] == [x[len(BASE_PREFIX):] for x in bn] and names[len(bn):] == [OUTNAME]
    S['cohort'] = dict(checks=c, objects=len(rows), differ_as_files=[x[0] for x in rows if not x[1]], logs_differ=ld, debug_symbols={'old, new, strings that differ without digits': notes})
    S['cohort_ok'] = S['run_ok'] and all(c.values())
    was, now = FA.bss_objects(R + BASE_RUN, bn), FA.bss_objects(R + rid, names)
    S['bss_set_ok'] = was == now and len(now) == N_BSS
    on, im = FA.orig_names(O)
    G_ = all(S[k] for k in S if k.endswith('_ok') and k not in ('cohort_ok', 'bss_set_ok'))
    sl = [l.split() for l in open(rd + '_log/status').read().splitlines()]
    ci = [i for i, l in enumerate(runs) if l.endswith(' -o stage/' + PREFIX + SRMMU_KEY)]
    assert len(ci) == 1 and runs[ci[0] - 1].split()[-2:] == ['-M', 'src/' + OLD] and runs[n].split()[-2:] == ['-M', 'src/' + NEW]
    S['units'] = collections.OrderedDict()
    for un, k, key, o in (('pmap', n, NEW, OUTNAME), ('pmap_srmmu', ci[0] - 1, OLD, PREFIX + SRMMU_KEY)):
        la, lb = VA.log(rd + '_log', k), VA.log(rd + '_log', k + 1)
        dok, deps = dep_ok_text(la[1].decode('latin1'), key, st)
        a = (on, im, dok and sl[k][1] == '0', G_, la[0] == lb[0] == b'' and lb[1] == b'')
        if un == 'pmap':
            u = evaluate(O, rd + o, *a)
        else:
            u = SA.evaluate(O, rd + o, un, *a)
            u['same_as_probe'] = u['equal_p06']
        u['index'], u['cmd_status'], u['dependencies'] = [k, k + 1], [sl[k][1], sl[k + 1][1]], len(deps)
        u['names'] = [x for x, y, z in (X.spec(UNIT) if un == 'pmap' else SA.X.spec(un))['funcs']]
        u['ok'] = unit_ok(u) and 'src/' + SA.PMAP in deps
        S['units'][un] = u
    S['units_ok'] = all(v['ok'] for v in S['units'].values())


TOOLS = ('m4_sparc_pmadopt.py', 'm4_sparc_pmap.py', 'm4_sparc_spt.py', 'm4_sparc_sptadopt.py', 'm4_sparc_faadopt.py', 'm4_sparc_ckd.py', 'm4_sparc_ntadopt.py', 'l1_sparc.py', 'l1_compare.py',
         'sparc_reloc.py', 'macho_obj.py')


def tool_hashes(more=()):
    here = os.path.dirname(os.path.abspath(__file__))
    return {x: sha(os.path.join(here, x)) for x in TOOLS + tuple(more)}


def show(S):
    print(json.dumps({k: S[k] for k in S if k.endswith(('_ok', '_equal')) or k in ('run', 'stage', 'supported', 'accepted')}, indent=1))
    c = S['cohort']
    print('cohort', dict(c['checks']), 'differ as files', c['differ_as_files'], 'debug', c['debug_symbols'])
    for u, v in S['units'].items():
        print(u, v['status'], 'functions MATCH', sum(f['verdict'] == 'MATCH' for f in v['functions']), 'same as probe', v['same_as_probe'], v.get('symbol_order_same'), 'deps', v['dependencies'], 'ok', v['ok'])


def cmd_probe_compare(nn, outp):
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    probe_stage_check(nn)
    S['stage_ok'] = True
    f = tuple(x.replace('n01', vid(nn)) for x in FP[:2])
    S['fingerprints_ok'] = rb(f[0]) == rb(f[1]) == rb(X.FP_BASE)
    S['original_ok'] = X.original_ok(O) and SA.X.original_ok(O)
    S['records_ok'] = p04_ok() and SA.p06_ok() and sha(REC1030[0]).startswith(REC1030[1])
    judge_run(O, S, prid(nn), pstage(nn))
    S['texts'] = {k: [p, sha(p)] for k, p in files_of(nn).items()}
    S['supported'] = all(S[k] for k in S if k.endswith('_ok'))
    files = list(files_of(nn).values()) + [P04OBJ, BYVAL[0], DARWIN[0], X.BASE + '.manifest.json', pstage(nn) + '.manifest.json', REC1031[0], REC1030[0], BASE_CMD[0],
                                           R + BASE_RUN + '/output.manifest', R + 'tools/' + prid(nn) + '.cmd', R + prid(nn) + '/output.manifest'] + list(f)
    json.dump(dict(plan=1032, part='text probe', decisions=['D370'], iteration=vid(nn), run=prid(nn), inputs={x: sha(x) for x in files}, tools=tool_hashes(),
                   limits='SPARC only, compile only; a probe stage, nothing is accepted here; the debug symbols of pmap_srmmu.o differ and are not judged', summary=S),
              open(outp, 'w'), indent=1)
    show(S)
    return S['supported']


def cmd_compare(outp):
    import stage_sparc as SS
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    rn, rf = json.load(open(RECN)), json.load(open(REC1030[0]))
    S['image_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    S['texts_ok'] = texts_ok(ADOPT_NN) and all(rb(OVL[k]) == rb(p) and [p, sha(OVL[k])] == rn['summary']['texts'][k] and SS.PS1032[k] == sha(OVL[k]) and os.stat(OVL[k]).st_mode & 0o777 == 0o644
                                               for k, p in files_of(ADOPT_NN).items()) and not any(os.path.exists(a + NEW) for a in ('07_kernel/', '07_kernel/v183.34/common/'))
    S['records_ok'] = (p04_ok() and SA.p06_ok() and rn['plan'] == 1032 and rn['summary']['supported'] is True and rn['iteration'] == vid(ADOPT_NN)
                       and sha(REC1030[0]).startswith(REC1030[1]) and rf['summary']['accepted'] is True)
    S['fingerprints_ok'] = {rb(p) for p in FP} == {rb(X.FP_BASE)}
    S['original_ok'] = X.original_ok(O) and SA.X.original_ok(O)
    m, b = json.load(open(STAGE + '.manifest.json')), {e[0]: e for e in json.load(open(X.BASE + '.manifest.json'))['files']}
    f = {e[0]: e for e in m['files']}
    S['stage'] = dict(files=len(f), replaced=len(m['replaced']), added=len(m['added']), precheck=len(m['precheck']), manifest_sha256=sha(STAGE + '.manifest.json'))
    S['stage_ok'] = (m['plan'] == 1032 and m['test_stage'] == X.BASE and m['test_stage_manifest_sha256'] == X.BASE_SHA == sha(X.BASE + '.manifest.json')
                     and (len(f), len(m['replaced']), len(m['added'])) == (946, 73, 64) and len(m['precheck']) == 6 and all(x['ok'] for x in m['precheck'])
                     and set(f) == set(b) | {NEW} and all(f[k] == b[k] for k in b if k != OLD) and all(f[k] == [k, p, sha(p)] for k, p in OVL.items())
                     and P.walk(STAGE) == {k: e[2] for k, e in f.items()})
    S['stages_equal'] = P.walk(STAGE) == probe_stage_check(ADOPT_NN)
    g, g0 = json.load(open(GATES)), json.load(open(GATES1030))
    S['gates_ok'] = g['plan'] == 1032 and set(g['gates']) == set(g0['gates']) | {'sparc1030'} and len(g['gates']) == 94 and all(v['ok'] for v in g['gates'].values())
    judge_run(O, S, RUN, STAGE)
    a, c = R + prid(ADOPT_NN) + '/out/', R + RUN + '/out/'
    tree = lambda d: {os.path.relpath(os.path.join(r, x), d): sha(os.path.join(r, x)) for r, _, fs in os.walk(d) for x in fs}
    ta, tc = tree(a), tree(c)
    S['runs_differ'] = sorted(x for x in set(ta) | set(tc) if ta.get(x) != tc.get(x))
    S['runs_equal'] = S['runs_differ'] in ([], ['run.json']) and set(ta) == set(tc) and len([x for x in ta if x.endswith('.o')]) == BASE_N[1] + 1
    S['published_files'] = len(tc)
    rows = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l]
    note = open(NOTE, encoding='ascii').read()
    S['provenance_ok'] = provenance_ok(rows, {p: sha(p) for p in OVL.values()}) and all(note.count(sha(p)) == 1 for p in OVL.values()) and note.count(REC) == 1 \
        and sha(NOTE1030) == rf['inputs'][NOTE1030]
    S['modifications_ok'] = modifications_ok(open('07_kernel/MODIFICATIONS.md', encoding='utf-8').read().split('\n'))
    S['readme_ok'] = readme_ok(open(README, encoding='utf-8').read().split('\n'), open(README_BEFORE, encoding='utf-8').read().split('\n'))
    dl = [l for l in open('02_plan/DECISIONS.md', encoding='utf-8') if l.startswith('| D370 | 사용자 확정 |')]
    S['decision_ok'] = len(dl) == 1 and '사용자 답 "신중하게 진행하세요"' in dl[0] and '한 파일(J) `pmap.c`' in dl[0] and '는 구조체를 값으로 받음' in dl[0]
    S['accepted'] = accept(S)
    om = S['units']['pmap']['names']
    L0 = rf['summary']['m4_ledger']
    assert (L0['accepted'], L0['by_grade']) == LEDGER_BEFORE
    acc, bg = PPA.ledger(LEDGER_BEFORE, om, [], S['accepted'])
    S['m4_ledger'] = dict(accepted=acc, by_grade=bg, before_accepted=LEDGER_BEFORE[0], added_object_match=om, added_cbi=[])
    files = list(OVL.values()) + list(files_of(ADOPT_NN).values()) + [RECN, REC1031[0], REC1030[0], NOTE, STAGE + '.manifest.json', X.BASE + '.manifest.json', GATES, GATES1030, BASE_CMD[0],
                                                                     R + 'tools/' + RUN + '.cmd', R + RUN + '/output.manifest', R + prid(ADOPT_NN) + '/output.manifest', README_BEFORE] + list(FP)
    json.dump(dict(plan=1032, part='adoption', decisions=['D369', 'D370'], run=RUN, stage=STAGE, inputs={x: sha(x) for x in files}, tools=tool_hashes(('stage_sparc.py', 'pre1032_tree.py')),
                   limits='SPARC only, compile only (no link, no boot); one file is the user choice (D370): plan 1031 found the same text in two files matching too; the bodies are written to the '
                          'original bytes (D024); the functions named in the head comment have text like that of Darwin 0.1 machdep/i386/pmap.c, whose notices are kept; the lock loops come from '
                          'the inline functions of the NeXT SDK header mach/sparc/simple_lock.h, which is not in the repository; the own COMMON symbols may have been in another file; that the four '
                          'functions of pmap_srmmu.c take the structure by value is seen from their callers, their own bytes are the same with a pointer; field, structure, file, macro and '
                          'variable names are provisional', summary=S),
              open(outp, 'w'), indent=1)
    show(S)
    print('ledger', acc, bg)
    return S['accepted']


def main():
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == 'probe-stage':
        cmd_probe_stage(check_nn(a[1]))
    elif len(a) == 2 and a[0] == 'probe-cmd':
        probe_stage_check(check_nn(a[1]))
        FA.write_cmd(prid(a[1]), 'plan 1032 (D370) %s: the m3p1030-cc lines (293 objects, prefix renamed) and the joined pmap unit of the plan 1031 p04 run (source and output renamed), from %s'
                     % (vid(a[1]), pstage(a[1])), *lines_now())
    elif len(a) == 3 and a[0] == 'probe-compare':
        sys.exit(0 if cmd_probe_compare(check_nn(a[1]), a[2]) else 1)
    elif a == ['cmd']:
        FA.write_cmd(RUN, 'plan 1032 (D370): the lines of %s, from %s' % (prid(ADOPT_NN), STAGE), *lines_now())
    elif len(a) == 2 and a[0] == 'compare':
        sys.exit(0 if cmd_compare(a[1]) else 1)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
