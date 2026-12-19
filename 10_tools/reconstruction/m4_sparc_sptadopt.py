#!/usr/bin/env python3
"""m4_sparc_sptadopt.py -- plan 1030 (M4-SPARC-98, D368): text [0xf00a14a8, 0xf00a32fc) 7,764 B, as two SPARC overlay files under
07_kernel/v183.34/sparc/src/machdep/sparc/: pmap_srmmu.c and simple_lock.c (form F2 of plan 1029, the user choice), and struct pmap completed in
the overlay header machdep/sparc/pmap.h that was there already.
Text probe (nNN): pmap_srmmu.c = its own head (the declarations of the plan 1029 p06 shared head that the file uses; struct pmap comes from pmap.h)
+ the p06 body byte for byte; simple_lock.c = a comment + the p06 code; pmap.h = the plan 811 text with the place-holder line replaced by the eight
fields and the three tags declared before it, and the head comment.  The run compiles ALL objects before 07 is touched: the m3p1028-cc lines (291
objects, output prefix renamed) + the four p06 lines of the two units (output renamed), from m3p1028-stage + the three texts.
Judged: the two units with the plan 1029 gates, data check and judge (m4_sparc_spt.py) and against their p06 objects; the objects that do not read
pmap.h byte for byte, all logs byte for byte; the objects that read it (known by the struct in their debug symbols) by code_view: Mach-O header
values, sections with their bytes and relocations (external targets by name) and the multiset of the symbols that are not debug symbols, COMMON
included.  Only the serial number at the end of the local name of a function's static in __data, __const or __bss is cut off (a number the compiler
gives by counting declarations, plans 1028.6 and 1030.1).  Differences in the debug symbols are counted, not judged.
Adoption: run m3p1030-cc, the same lines from m3p1030-stage (stage_sparc.py --plan 1030).  Accepted only when both stages and both runs are equal in
every file (of the runs all but run.json, which names the run), the judgement holds again, and gates, document rows and notices hold.  SPARC only, compile only (no link, no boot).
  python3 10_tools/reconstruction/m4_sparc_sptadopt.py probe-stage NN | probe-cmd NN | probe-compare NN RECORD.json | cmd | compare RECORD.json
"""
import sys, os, re, json, hashlib, collections, shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
import m5_sparc_probe as P
import m5_sparc_vuadopt as VA
import m4_sparc_spt as X
import m4_sparc_fbm as FBM
import m4_sparc_ckd as CKD
import m4_sparc_maadopt as MAA
import m4_sparc_ntadopt as NT
import m4_sparc_ccadopt as CC
import m4_sparc_ppadopt as PPA
import m4_sparc_faadopt as FA
import m4_sparc_srmadopt as G
from m5_sparc_vmkern import obj_symbols

R = '08_build/runs/'
P06 = '06'
UNITS = ('pmap_srmmu', 'simple_lock')
REL = {u: X.rel(u) for u in UNITS}
OVL = {u: '07_kernel/v183.34/sparc/' + REL[u] for u in UNITS}
PMAP = 'src/machdep/sparc/pmap.h'
PMAP_OVL = '07_kernel/v183.34/sparc/' + PMAP
PMAP_OLD_SHA = 'c93118c36b2bb1b4f1ef984a6666ce00e4e0e5b1f6798dadd48ccf04009f9bde'
LOCK_H = ('src/mach/sparc/simple_lock.h', '5e00b3d99cea98f237b3a4d6bd51eb21397fbfde1269e1cec748efd62f76c566')      # real machine SDK header, not in 07
PAD = '    char\t\t\tpmap_p810_pad[0x20];'
FIELDS = ('struct regdesc\t*pm_region;', 'struct segdesc\t*pm_seg;', 'struct segdesc\t*pm_page;', 'vm_offset_t\tpm_seg_va;', 'vm_offset_t\tpm_page_va;',
          'struct context\t*pm_context;', 'int\t\tpm_lock;', 'int\t\tpm_ref_count;')
TAGS = ('struct regdesc;', 'struct segdesc;', 'struct context;')
LOCK_CODE = '#define\tDEFINE_SIMPLE_LOCK_PRIMS\n'
MAX_NN = 3
NO_USER = {'pmap_srmmu': {'_kernel_seg_tables_end'}, 'simple_lock': set()}
REC1029 = ('09_validation/reconstruction/m4-sparc-spt-1029-20261219.json', '92054100')
RECG = (G.REC, '8a488db5')
RECN = '09_validation/reconstruction/m4-sparc-sptn-1030-20261219.json'
REC = '09_validation/reconstruction/m4-sparc-spt-adopt-20261219.json'
NOTE = '06_reconstruction/evidence/sparc-pmap_srmmu_simple_lock.md'
ADOPT_NN = '01'
RUN, STAGE, PREFIX = 'm3p1030-cc', R + 'tools/m3p1030-stage', 'V1030__'
BASE_RUN, BASE_PREFIX, BASE_CMD = 'm3p1028-cc', 'V1028__', (R + 'tools/m3p1028-cc.cmd', 'b94a039d')
BASE_N, BASE_LAST = (580, 291), 'V1028__S4_059__rmap.o'
OUTNAME = {u: 'V1030__S4_%03d__%s.o' % (60 + i, u) for i, u in enumerate(UNITS)}
N_READ, N_READ_M = 138, 136                         # plan 1030.1: objects that read pmap.h; those seen in the -M outputs
NO_M = ('L2_324__kalloc.o', 'L2_338__ns_timer.o')   # no -M line in the base run (plan 1030.5)
GATES, GATES1028 = '08_build/artifacts/m3p1030/gates/gates.json', '08_build/artifacts/m3p1028/gates/gates.json'
FP = tuple('08_build/artifacts/m4p1030/%s-tools-%s.txt' % (a, b) for a in ('n01', 'full') for b in ('pre', 'post'))
README, README_BEFORE = '07_kernel/v183.34/README.md', 'scratch/p1030/README.before1030'
TOK = tuple(G.TOK) + tuple(G.NEW4)
NEW3 = tuple('`sparc/%s`' % REL[u] for u in UNITS) + ('`--plan 1030`',)
LEDGER_BEFORE = (652, {'OBJECT_MATCH': 580, 'CODE_BSS_INFERRED': 72})
N_BSS = 38
SERIAL_SECTS = ('__data', '__const', '__bss')
ACCEPT_KEYS = ('image_ok', 'texts_ok', 'records_ok', 'fingerprints_ok', 'original_ok', 'stage_ok', 'stages_equal', 'gates_ok', 'run_ok', 'commands_ok', 'runs_equal', 'cohort_ok',
               'bss_set_ok', 'units_ok', 'provenance_ok', 'modifications_ok', 'readme_ok', 'decision_ok')
sha = X.sha
shab = lambda b: hashlib.sha256(b).hexdigest()
rb = NT.rb
vid = lambda nn: 'n' + nn
src = lambda nn, f: 'scratch/p1030/iter/%s/%s' % (vid(nn), f)
pstage = lambda nn: R + 'tools/m4p1030-%s-stage' % vid(nn)
prid = lambda nn: 'm4p1030-sparc-%s' % vid(nn)
p06obj = lambda u: R + X.rid(P06) + '/out/' + X.out(P06, u)
rt = lambda p: open(p, encoding='latin1', newline='').read()


# ---- pure parts (tested by test_m4_sparc_sptadopt.py) ----
def check_nn(nn):
    assert re.match(r'^\d\d$', nn) and 1 <= int(nn) <= MAX_NN, nn
    return nn


def code_lines(t):
    """the lines without comments, trailing blanks and empty lines."""
    return [l.rstrip() for l in re.sub(r'/\*.*?\*/', '', t, flags=re.S).split('\n') if l.strip()]


def pmap_ok(new, old):
    """pmap.h: the code lines of new are those of old with the place-holder replaced by the eight fields and the three tags put before the struct;
    the notices and every line marked (Darwin) are kept as they were."""
    a, b = code_lines(new), code_lines(old)
    k = [i for i, l in enumerate(b) if l == PAD]
    s = [i for i, l in enumerate(b) if l == 'typedef struct pmap {']
    if len(k) != 1 or len(s) != 1 or k[0] != s[0] + 1:
        return False
    want = b[:s[0]] + list(TAGS) + [b[s[0]]] + ['    ' + f for f in FIELDS] + b[k[0] + 1:]
    cut = lambda t: t[t.index('/*\n * The lines marked "(Darwin)"'):t.index('#ifndef\t_MACHDEP_SPARC_PMAP_H_')]
    dar = lambda t: [l for l in t.split('\n') if l.endswith('/* (Darwin) */')]
    return a == want and cut(new) == cut(old) and dar(new) == dar(old) and 'pmap_p810_pad' not in new and 'is unknown' not in new


def text_ok(u, t, part):
    """a unit's text: LF only, no notice, and the p06 part at its end, once (simple_lock: the part from its first code line on)."""
    if u == 'simple_lock':
        part = part[part.index(LOCK_CODE):]
        if re.sub(r'/\*.*?\*/\n+', '', t, count=1, flags=re.S) != part:
            return False
    return t.endswith(part) and t.count(part) == 1 and '\r' not in t and not any(w in t for w in ('Copyright', 'APPLE_LICENSE', 'hdr_simple_lock', '_MACHDEP_SPARC_PMAP_H_', 'probe text'))


def code_view(ob, data):
    """plan 1030.2: header values, sections in order (name, size, address, alignment, flags, bytes, relocations in order with external targets by name)
    and the sorted multiset of all symbols that are not debug symbols, COMMON included; (view, number of serial numbers cut off)."""
    v = CKD.obj_view(ob, data)[0]
    out, cut = [], 0
    for y in ob['symbols']:
        if y['stab']:
            continue
        n = y['name']
        if y['kind'] == 'SECT' and not y['ext'] and ob['sections'][y['sect'] - 1]['sectname'] in SERIAL_SECTS and re.match(r'^_\w+\.\d+$', n):
            n, cut = re.sub(r'\.\d+$', '.#', n), cut + 1
        out.append((n, y['type'], y['sect'], y['value'], y['desc'], y['kind']))
    return dict(header={k: ob[k] for k in ('endian', 'cputype', 'cpusubtype', 'filetype', 'ncmds', 'flags')}, sections=v['sections'], symbols=sorted(out), order=out), cut


def same_code(a, b):
    """(equal outside the debug symbols, equal symbol order) of two (object, bytes) pairs."""
    x, y = code_view(*a)[0], code_view(*b)[0]
    ox, oy = x.pop('order'), y.pop('order')
    return x == y, ox == oy


def pmap_stab(ob):
    """which struct pmap the debug symbols describe: 'old' (place-holder), 'new' (the fields), None."""
    t = [y['name'] for y in ob['symbols'] if y['stab'] and re.search(r'\bpmap:T\d+=s', y['name'])]
    o = any(re.search(r'\bpmap:T\d+=s40pmap_p810_pad:', x) for x in t)
    n = any(re.search(r'\bpmap:T\d+=s40pm_region:', x) for x in t)
    assert o + n <= 1 and bool(t) == (o or n)
    return 'old' if o else 'new' if n else None


def stab_note(a, b):
    """(numbers of debug symbols, how many strings differ when the digits are ignored) -- recorded, not judged."""
    f = lambda ob: collections.Counter(re.sub(r'\d+', '#', y['name']) for y in ob['symbols'] if y['stab'])
    x, y = f(a), f(b)
    return [sum(x.values()), sum(y.values()), sum(((x - y) + (y - x)).values())]


def same_as_p06(u, new, nd, old, od):
    """(ok, the COMMON names absent from new): code_view equal but for COMMON; the COMMON records of new are records of old, only header ones may be
    missing, the own ones are there with their sizes; relocations use exactly the own ones that have a user, in both."""
    a, b, own = FA.commons_of(new), FA.commons_of(old), X.own_commons(u)
    f = lambda o, d: {k: ([s for s in v if s[5] != 'COMMON'] if k == 'symbols' else v) for k, v in code_view(o, d)[0].items() if k != 'order'}
    gone = sorted(x[0] for x in set(b) - set(a))
    ok = (f(new, nd) == f(old, od) and len({x[0] for x in a}) == len(a) and len({x[0] for x in b}) == len(b) and set(a) <= set(b) and set(gone) <= set(X.HEADER_COMMONS)
          and {x[0]: x[3] for x in a if x[0] not in X.HEADER_COMMONS} == own and G.used_commons(new) == G.used_commons(old) == set(own) - NO_USER[u] and NO_USER[u] <= set(own))
    return ok, gone


def lines_from(base_text, p_runs, p_exps):
    """the m3p1028-cc lines (prefix renamed), then the -M and the compile line of each unit from the p06 lines (output renamed only)."""
    Ls = base_text.split('\n')
    br, be = [l for l in Ls if l.startswith('RUN ')], [l for l in Ls if l.startswith('EXPECT ')]
    assert (len(br), len(be)) == BASE_N and br[-1].endswith(' -o stage/' + BASE_LAST) and be[-1] == 'EXPECT ' + BASE_LAST
    assert all(l.startswith(('RUN ', 'EXPECT ', '# ')) or l == '' for l in Ls)
    r = MAA.rename(br, BASE_PREFIX, PREFIX, sum(1 for l in br if '-o' in l.split()), 0)
    e = MAA.rename(be, BASE_PREFIX, PREFIX, 0, len(be))
    order = list(X.UNITS)
    assert len(p_runs) == 2 * len(order) and len(p_exps) == len(order)
    for u in UNITS:
        j, o = order.index(u), X.out(P06, u)
        m, c = p_runs[2 * j], p_runs[2 * j + 1]
        assert m.split()[-2:] == ['-M', 'src/' + REL[u]] and c.split()[-2:] == ['-o', 'stage/' + o] and 'src/' + REL[u] in c.split() and p_exps[j] == 'EXPECT ' + o
        r += [m, c[:-len(o)] + OUTNAME[u]]
        e.append('EXPECT ' + OUTNAME[u])
    assert len(r) == BASE_N[0] + 2 * len(UNITS) and len(e) == BASE_N[1] + len(UNITS) and len(set(e)) == len(e)
    assert not any(x in l for l in r + e for x in (BASE_PREFIX, 'P1029'))
    return r, e


def cohort_judge(rows, logs_differ):
    """rows = [(key, read_old, read_new, file_equal, code_equal)] of the 291 earlier objects."""
    rd = [x for x in rows if x[1] == 'old']
    c = collections.OrderedDict()
    c['objects'] = len(rows) == BASE_N[1] == len({x[0] for x in rows})
    c['readers'] = len(rd) == N_READ and {x[0] for x in rd} == {x[0] for x in rows if x[2] == 'new'} and not any(x[1] == 'new' or x[2] == 'old' for x in rows)
    c['others_identical'] = all(x[3] for x in rows if x[1] is None)
    c['readers_same_code'] = all(x[4] for x in rd)
    c['logs_identical'] = logs_differ == []
    return c


def unit_ok(u):
    return bool(u.get('status') == 'supported' and u.get('supported') is True and u.get('equal_p06') is True and u.get('stderr_empty') is True and u.get('dep_ok') is True
                and u.get('cmd_status') == ['0', '0'] and (u.get('data') or {}).get('ok') is True)


def accept(S):
    return all(S.get(k) is True for k in ACCEPT_KEYS)


def readme_ok(lines, before):
    if len(lines) != 61 or len(before) != 61 or lines[:45] != before[:45] or lines[46:] != before[46:] or not lines[45].startswith(before[45]):
        return False
    tail, cnt = lines[45][len(before[45]):], lambda s: sum(l.count(s) for l in lines)
    return tail.startswith(' 텍스트 [0xf00a14a8, 0xf00a32fc)') and all(cnt(t) == 1 for t in TOK) and all(cnt(t) == 1 and t in tail for t in NEW3)


def provenance_ok(rows, shas):
    """shas = {07 path: file SHA-256} of the two new files and of pmap.h."""
    ok = True
    for p, h in shas.items():
        r = [x for x in rows if x[0] == p]
        new = p != PMAP_OVL
        ok = ok and len(r) == 1 and len(r[0]) == 7 and r[0][1] == ('authored' if new else 'authored+darwin01') and 'plan 1030 (D368)' in r[0][5] \
            and r[0][5].endswith('file SHA-256 ' + h) and r[0][6].split('; ') == ([] if new else ['06_reconstruction/evidence/sparc-overlay.md']) + [REC1029[0], RECN, REC, NOTE]
    return bool(ok and len(shas) == 3 and sum('plan 1030 (D368)' in '\t'.join(x) for x in rows) == 3)


def modifications_ok(lines):
    r = [l for l in lines if 'plan 1030 (D368)' in l]
    return len(r) == 3 and all(sum('`v183.34/sparc/%s`' % p in l for l in r) == 1 for p in list(REL.values()) + [PMAP]) and all(l.startswith('| 2026-12-19 | ') for l in r)


# ---- file parts ----
def files_of(nn):
    """{stage path: text of the iteration}"""
    return dict({REL[u]: src(nn, u + '.c') for u in UNITS}, **{PMAP: src(nn, 'pmap.h')})


def texts_ok(nn):
    old = rt(os.path.join(X.BASE, PMAP))
    return (shab(old.encode('latin1')) == PMAP_OLD_SHA and pmap_ok(rt(src(nn, 'pmap.h')), old)
            and all(text_ok(u, rt(src(nn, u + '.c')), rt(X.part(P06, 'H' if u == 'simple_lock' else 'S'))) for u in UNITS))


def probe_manifest(nn):
    f = {k: sha(p) for k, p in files_of(nn).items()}
    return dict(plan=1030, iteration=vid(nn), base=X.BASE, base_manifest_sha256=X.BASE_SHA, changed={PMAP: f[PMAP]}, added={REL[u]: f[REL[u]] for u in UNITS})


def probe_stage_check(nn):
    b, f = X.base_check(), {k: sha(p) for k, p in files_of(nn).items()}
    w = P.walk(pstage(nn))
    assert texts_ok(nn) and w == dict(b, **f) and set(f) - set(b) == set(REL.values()) and b[PMAP] == PMAP_OLD_SHA != f[PMAP] and b[LOCK_H[0]] == LOCK_H[1]
    assert json.load(open(pstage(nn) + '.manifest.json')) == probe_manifest(nn)
    return w


def cmd_probe_stage(nn):
    X.base_check()
    st = pstage(nn)
    assert texts_ok(nn) and not os.path.exists(st) and not os.path.exists(st + '.manifest.json')
    shutil.copytree(X.BASE, st, symlinks=False)
    for k, p in files_of(nn).items():
        q = os.path.join(st, k)
        assert os.path.exists(q) == (k == PMAP)
        if k == PMAP:
            os.remove(q)
        shutil.copyfile(p, q)
        os.chmod(q, 0o644)
    json.dump(probe_manifest(nn), open(st + '.manifest.json', 'w'), indent=1)
    print('stage', st, len(probe_stage_check(nn)))


def lines_now():
    assert sha(BASE_CMD[0]).startswith(BASE_CMD[1])
    return lines_from(open(BASE_CMD[0]).read(), *X.commands(P06))


def evaluate(O, p, un, names, inames, dep_ok, global_ok, stderr_empty):
    """the plan 1029 judgement (gates, L1, data check) of one object, and the comparison with its p06 object."""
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
                             O.img.read(s['data']['addr'], s['data']['orig']) if s['data'] is not None else None, (c.get('sections') or {}).get('__DATA,__data'))
    u['stderr_empty'], u['dep_ok'] = stderr_empty, dep_ok
    u.update(X.judge(un, True, dep_ok, True, u['gates'], u['l1'], u['placements'], u['functions'], global_ok, u['data']['ok'], stderr_empty, CC.bss_relocs(ob, [x for x in ob['sections'] if x['sectname'] == '__text'][0])))
    q = p06obj(un)
    u['equal_p06'], u['commons_absent'] = same_as_p06(un, ob, dd, macho_obj.parse(rb(q)), rb(q))
    return u


def p06_ok():
    """the plan 1029 record (pinned) pins the p06 comparison, and that one the p06 objects with their judgements; the parts are unchanged."""
    r = json.load(open(REC1029[0]))
    c, h = r['iterations']['p06']['compare']
    q = json.load(open(c))['summary']['units']
    return (sha(REC1029[0]).startswith(REC1029[1]) and r['plan'] == 1029 and sha(c) == h and r['iterations']['p06']['forms']['F2'] is True
            and all(sha(X.part(P06, os.path.splitext(b)[0] if b != X.HEAD else b)) == v for b, v in r['iterations']['p06']['parts'].items())
            and all(q[u]['object'] == [p06obj(u), sha(p06obj(u))] and q[u]['status'] == 'supported' for u in UNITS))


def judge_run(O, S, rid, st):
    """the base cohort and the two units of the run rid from the stage st; fills S."""
    runs, exps = lines_now()
    S['run'], names = NT.integrity(rid, st)
    S['run_ok'] = all(S['run'].values())
    S['commands_ok'] = NT.runs_of(rid) == runs and ['EXPECT ' + x for x in names] == exps
    bn = [l.split()[1] for l in open(BASE_CMD[0]).read().split('\n') if l.startswith('EXPECT ')]
    bd, rd, n = R + BASE_RUN + '/out/', R + rid + '/out/', BASE_N[0]
    rows, notes, order, cuts = [], {}, [], 0
    for x in bn:
        k = x[len(BASE_PREFIX):]
        a, b = rb(bd + x), rb(rd + PREFIX + k)
        oa, ob = macho_obj.parse(a), macho_obj.parse(b)
        eq, od = same_code((ob, b), (oa, a))
        rows.append((k, pmap_stab(oa), pmap_stab(ob), a == b, eq))
        if a != b:
            notes[k] = stab_note(oa, ob)
            cuts += code_view(ob, b)[1]
            if not od:
                order.append(k)
    ld = [k for k in range(n) if VA.log(bd + '_log', k) != VA.log(rd + '_log', k)]
    c = cohort_judge(rows, ld)
    m = {l.split()[-1] for i, l in enumerate(runs[:n]) if ' -M ' in l and ('src/' + PMAP) in VA.log(rd + '_log', i)[1].decode('latin1').replace('\\\n', ' ').split()}
    rk = {x[0] for x in rows if x[1] == 'old'}
    comp = {l.split()[-1][len('stage/' + PREFIX):]: l.split()[l.split().index('-c') + 1] for l in runs[:n] if '-c' in l.split()}
    c['readers_by_m'] = len(m) == N_READ_M and {k for k in rk if comp.get(k) not in m} == set(NO_M) and m <= {comp.get(k) for k in rk}
    c['names'] = [x[len(PREFIX):] for x in names[:len(bn)]] == [x[len(BASE_PREFIX):] for x in bn] and names[len(bn):] == [OUTNAME[u] for u in UNITS]
    S['cohort'] = dict(checks=c, objects=len(rows), readers=len(rk), readers_file_equal=sorted(x[0] for x in rows if x[1] and x[3]), differ=[x[0] for x in rows if not (x[4] if x[1] else x[3])],
                       logs_differ=ld, symbol_order_differs=order, serials_cut=cuts, debug_symbols={'old, new, strings that differ without digits': notes})
    S['cohort_ok'] = S['run_ok'] and all(c.values())
    was, now = FA.bss_objects(R + BASE_RUN, bn), FA.bss_objects(R + rid, names)
    S['bss_set_ok'] = was == now and len(now) == N_BSS
    on, im = FA.orig_names(O)
    G_ = all(S[k] for k in S if k.endswith('_ok') and k not in ('cohort_ok', 'bss_set_ok'))
    sl = [l.split() for l in open(rd + '_log/status').read().splitlines()]
    S['units'] = collections.OrderedDict()
    for j, un in enumerate(UNITS):
        k = n + 2 * j
        la, lb = VA.log(rd + '_log', k), VA.log(rd + '_log', k + 1)
        dok, deps = dep_ok_text(la[1].decode('latin1'), un, st)
        u = evaluate(O, rd + OUTNAME[un], un, on, im, dok and sl[k][1] == '0', G_, la[0] == lb[0] == b'' and lb[1] == b'')
        u['index'], u['cmd_status'], u['dependencies'] = [k, k + 1], [sl[k][1], sl[k + 1][1]], len(deps)
        u['pmap_struct'] = pmap_stab(macho_obj.parse(rb(rd + OUTNAME[un])))
        u['reads'] = [x in deps for x in ('src/' + PMAP, 'src/' + LOCK_H[0])]
        u['names'] = [x for x, y, z in X.spec(un)['funcs']]
        u['ok'] = unit_ok(u) and u['pmap_struct'] == ('new' if un == 'pmap_srmmu' else None) and u['reads'] == [un == 'pmap_srmmu', True]
        S['units'][un] = u
    S['units_ok'] = all(v['ok'] for v in S['units'].values())


def dep_ok_text(text, u, st):
    """the -M output: the right target and source first, and every prerequisite a file of the stage."""
    w = text.replace('\\\n', ' ').split()
    d = [x for x in w if not x.endswith(':')]
    return bool(w and w[0] == u + '.o:' and d and d[0] == 'src/' + REL[u] and all(x.startswith('src/') and os.path.isfile(os.path.join(st, os.path.normpath(x)[4:])) for x in d)), sorted(set(d))


TOOLS = ('m4_sparc_sptadopt.py', 'm4_sparc_spt.py', 'm4_sparc_srmadopt.py', 'm4_sparc_faadopt.py', 'm4_sparc_ckd.py', 'm4_sparc_ntadopt.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')


def tool_hashes(more=()):
    here = os.path.dirname(os.path.abspath(__file__))
    return {x: sha(os.path.join(here, x)) for x in TOOLS + tuple(more)}


def show(S):
    print(json.dumps({k: S[k] for k in S if k.endswith(('_ok', '_equal')) or k in ('run', 'stage', 'supported', 'accepted')}, indent=1))
    c = S['cohort']
    print('cohort', dict(c['checks']), 'readers', c['readers'], 'of them equal as files', len(c['readers_file_equal']), 'differ', c['differ'], 'order', c['symbol_order_differs'], 'serials', c['serials_cut'])
    for u, v in S['units'].items():
        print(u, v['status'], 'p06', v['equal_p06'], 'commons absent', v['commons_absent'], 'deps', v['dependencies'], 'ok', v['ok'])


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
    S['records_ok'] = p06_ok() and sha(RECG[0]).startswith(RECG[1])
    judge_run(O, S, prid(nn), pstage(nn))
    S['texts'] = {k: [p, sha(p)] for k, p in files_of(nn).items()}
    S['supported'] = all(S[k] for k in S if k.endswith('_ok'))
    files = [p for p in files_of(nn).values()] + [p06obj(u) for u in UNITS] + [X.BASE + '.manifest.json', pstage(nn) + '.manifest.json', REC1029[0], RECG[0], BASE_CMD[0], R + BASE_RUN + '/output.manifest',
                                                                           R + 'tools/' + prid(nn) + '.cmd', R + prid(nn) + '/output.manifest'] + list(f)
    json.dump(dict(plan=1030, part='text probe', decisions=['D368'], iteration=vid(nn), run=prid(nn), inputs={x: sha(x) for x in files}, tools=tool_hashes(),
                   limits='SPARC only, compile only; a probe stage, nothing is accepted here; the debug symbols of the objects that read pmap.h differ and are not judged', summary=S),
              open(outp, 'w'), indent=1)
    show(S)
    return S['supported']


def cmd_compare(outp):
    import stage_sparc as SS
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    rn, rf = json.load(open(RECN)), json.load(open(RECG[0]))
    F = dict({REL[u]: OVL[u] for u in UNITS}, **{PMAP: PMAP_OVL})
    S['image_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    S['texts_ok'] = texts_ok(ADOPT_NN) and all(rb(F[k]) == rb(p) and [p, sha(F[k])] == rn['summary']['texts'][k] and dict(SS.PS1030, **SS.PMAP1030)[k] == sha(F[k]) and (k == PMAP or os.stat(F[k]).st_mode & 0o777 == 0o644)
                                               for k, p in files_of(ADOPT_NN).items()) and not any(os.path.exists(a + REL[u]) for a in ('07_kernel/', '07_kernel/v183.34/common/') for u in UNITS)
    S['records_ok'] = (p06_ok() and rn['plan'] == 1030 and rn['summary']['supported'] is True and rn['iteration'] == vid(ADOPT_NN)
                       and sha(RECG[0]).startswith(RECG[1]) and rf['summary']['accepted'] is True)
    S['fingerprints_ok'] = {rb(p) for p in FP} == {rb(X.FP_BASE)}
    S['original_ok'] = X.original_ok(O)
    m, b = json.load(open(STAGE + '.manifest.json')), {e[0]: e for e in json.load(open(X.BASE + '.manifest.json'))['files']}
    f = {e[0]: e for e in m['files']}
    S['stage'] = dict(files=len(f), replaced=len(m['replaced']), added=len(m['added']), precheck=len(m['precheck']), manifest_sha256=sha(STAGE + '.manifest.json'))
    S['stage_ok'] = (m['plan'] == 1030 and m['test_stage'] == X.BASE and m['test_stage_manifest_sha256'] == X.BASE_SHA == sha(X.BASE + '.manifest.json')
                     and (len(f), len(m['replaced']), len(m['added'])) == (945, 73, 63) and len(m['precheck']) == 9 and all(x['ok'] for x in m['precheck'])
                     and set(f) == set(b) | set(REL.values()) and all(f[k] == b[k] for k in b if k != PMAP) and all(f[k] == [k, p, sha(p)] for k, p in F.items())
                     and P.walk(STAGE) == {k: e[2] for k, e in f.items()})
    S['stages_equal'] = P.walk(STAGE) == probe_stage_check(ADOPT_NN)
    g, g0 = json.load(open(GATES)), json.load(open(GATES1028))
    S['gates_ok'] = g['plan'] == 1030 and set(g['gates']) == set(g0['gates']) | {'sparc1028'} and len(g['gates']) == 93 and all(v['ok'] for v in g['gates'].values())
    judge_run(O, S, RUN, STAGE)
    a, c = R + prid(ADOPT_NN) + '/out/', R + RUN + '/out/'
    tree = lambda d: {os.path.relpath(os.path.join(r, x), d): sha(os.path.join(r, x)) for r, _, fs in os.walk(d) for x in fs}
    ta, tc = tree(a), tree(c)
    S['runs_differ'] = sorted(x for x in set(ta) | set(tc) if ta.get(x) != tc.get(x))
    S['runs_equal'] = S['runs_differ'] in ([], ['run.json']) and set(ta) == set(tc) and len([x for x in ta if x.endswith('.o')]) == BASE_N[1] + len(UNITS)
    S['published_files'] = len(tc)
    rows = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l]
    note = open(NOTE, encoding='ascii').read()
    S['provenance_ok'] = provenance_ok(rows, {p: sha(p) for p in F.values()}) and all(note.count(sha(p)) == 1 for p in F.values()) and note.count(REC) == 1
    S['modifications_ok'] = modifications_ok(open('07_kernel/MODIFICATIONS.md', encoding='utf-8').read().split('\n'))
    S['readme_ok'] = readme_ok(open(README, encoding='utf-8').read().split('\n'), open(README_BEFORE, encoding='utf-8').read().split('\n'))
    dl = [l for l in open('02_plan/DECISIONS.md', encoding='utf-8') if l.startswith('| D368 | 사용자 확정 |')]
    S['decision_ok'] = len(dl) == 1 and '사용자 답 "신중하게 진행하세요"' in dl[0] and '두 파일(F2' in dl[0] and '`struct pmap` 을 함께 온전히 함' in dl[0]
    S['accepted'] = accept(S)
    om = [x for u in UNITS for x in S['units'][u]['names']]
    L0 = rf['summary']['m4_ledger']
    assert (L0['accepted'], L0['by_grade']) == LEDGER_BEFORE
    acc, bg = PPA.ledger(LEDGER_BEFORE, om, [], S['accepted'])
    S['m4_ledger'] = dict(accepted=acc, by_grade=bg, before_accepted=LEDGER_BEFORE[0], added_object_match=om, added_cbi=[])
    files = list(F.values()) + list(files_of(ADOPT_NN).values()) + [RECN, REC1029[0], RECG[0], NOTE, STAGE + '.manifest.json', X.BASE + '.manifest.json', GATES, GATES1028, BASE_CMD[0],
                                                                   R + 'tools/' + RUN + '.cmd', R + RUN + '/output.manifest', R + prid(ADOPT_NN) + '/output.manifest', README_BEFORE] + list(FP)
    json.dump(dict(plan=1030, part='adoption', decisions=['D367', 'D368'], run=RUN, stage=STAGE, inputs={x: sha(x) for x in files}, tools=tool_hashes(('stage_sparc.py', 'pre1030_tree.py')),
                   limits='SPARC only, compile only (no link, no boot); the division into two files is the user choice (D368): plan 1029 found one file with the lock functions written out matching '
                          'too; the texts are written to the original bytes (D024); the code of simple_lock_init, simple_lock and simple_unlock comes from the NeXT SDK header '
                          'mach/sparc/simple_lock.h, which is not in the repository; the bytes do not decide in which file print_debug_msg and the own COMMON symbols were; the debug symbols of the '
                          '138 objects that read pmap.h changed with struct pmap and were counted, not judged; field, structure, tag, file, macro and variable names are provisional', summary=S),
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
        FA.write_cmd(prid(a[1]), 'plan 1030 (D368) %s: the m3p1028-cc lines (291 objects, prefix renamed) and the pmap_srmmu and simple_lock lines of the plan 1029 p06 run (output renamed), from %s'
                     % (vid(a[1]), pstage(a[1])), *lines_now())
    elif len(a) == 3 and a[0] == 'probe-compare':
        sys.exit(0 if cmd_probe_compare(check_nn(a[1]), a[2]) else 1)
    elif a == ['cmd']:
        FA.write_cmd(RUN, 'plan 1030 (D368): the lines of %s, from %s' % (prid(ADOPT_NN), STAGE), *lines_now())
    elif len(a) == 2 and a[0] == 'compare':
        sys.exit(0 if cmd_compare(a[1]) else 1)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
