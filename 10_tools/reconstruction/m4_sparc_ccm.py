#!/usr/bin/env python3
"""m4_sparc_ccm.py -- plan 1002 (M4-SPARC-72, D340): byte probe of the clock and copy parts of the sparc-272-281 fragment (plan 1001):
clock = text [0xf0097744, 0xf0097cdc) 1,432 B, 15 entries (one unnamed, a file static here), __TEXT,__const [0xf00f4fc8, +48) three 16-B
records, __DATA,__bss [0xf0131468, +48) file statics, no __data; copy = text [0xf0097cdc, 0xf0098140) 1,124 B, 9 entries, no own data.
The candidate is one shared head and two bodies (scratch/p1002/iter/pNN/parts/); three units are composed from them (compose: head +
bodies, byte for byte) -- machine_clock and fault_copy (form K2) and the joined clockcopy (form K1, a diagnostic of the division) -- added
at src/machdep/sparc/ to a copy of m3p1000-stage and compiled with the plan 947 SPARC line of the x86 G1X machdep.c line with the source
moved there (-M and compile per unit), one run m4p1002-sparc-pNN.  Each unit is judged with the plan 999 checks adapted to its
specification and the plan 1002.2/1002.4 amendments: sections exactly the unit's (__text; __TEXT,__const regular and __DATA,__bss zero-fill
for the clock; never __data); text definitions = the unit's functions at their relative places (the unnamed one local); __const and __bss
definitions local only, inside their sections, not image names (the __bss local order and places are recorded, not judged); no relocation
in __const; other symbols only external undefined (value 0) or COMMON, both with a name defined in the original (aliases included; COMMON
sizes recorded, not judged); no external relocation designating a local; every local relocation target inside its section; alignment of
the pinned places; the __const bytes = the original 48 B (L1: no byte difference, no reference); empty -M and compile stderr; l1_sparc with
the text, __const and __bss pinned (only the text given by symbol, plan 958): 'supported' on OBJECT_MATCH, 'text and const supported, bss
unverified' when every text and const entry is clean, the const entries cover [0, 48) and are MATCH, exactly the unit's bss users are
MATCH_UNVERIFIED with only the zero-fill __bss unverified and the L1 reasons are exactly ['__DATA,__bss: unverified'].  A form is supported
when each of its units is one of the two.  07 unchanged; SPARC only; nothing is accepted here; file, structure, field, static and
variable names are provisional and the original file division is not decided here.
  python3 10_tools/reconstruction/m4_sparc_ccm.py stage NN | cmd NN | collect-ok NN COLLECT_OUTPUT | compare NN RECORD.json
"""
import sys, os, json, hashlib, collections, re, shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vmunix as V
import m3_sparc_wide as W
import m4_sparc_mdc as MDC
import m4_sparc_fbm as FBM
from m5_sparc_vmkern import obj_symbols

BASE = '08_build/runs/tools/m3p1000-stage'
BASE_SHA = 'fe592d4156546c6c7d266d6d5ead003c7b9005096f37f466fb2acf774d4fc0c8'   # = the plan 1000 record's pin (asserted in base_sha)
G1X_SHA = 'deaee38697c45688608e96d58892df83eb6420bfb74ced3c90ecffb4a7335cf5'
FP_BASE = '08_build/artifacts/m3p1000/tools-post.txt'
REC1000 = ('09_validation/reconstruction/m4-sparc-pp-adopt-20261208.json', '70b9a810')
MAX_ITER = 12                                       # plan 1002.2
X86_SRC = 'src/src/machdep/i386/machdep.c'
X86_OUT = 'stage/L2_342__machdep.o'
T0, T1 = 0xf0097744, 0xf0098140
LEFT = ('_checksum_16', 0xf00976e4, 96)
RIGHT = '_map_wellknown_devices'
CONST = (0xf00f4fc8, 48)
CONST_HEX = ('ffffffffffffffff0000000000989680' 'ffffffffffffffff000000003b9aca00' 'ffffffffffffffff0000000000989680')
CONST_RIGHT = '_NSPanel'
BSS = (0xf0131468, 48)
HEAD = 'head.c'
MARK = '/* end of the shared head */\n'
UNNAMED = '_system_time_stamp'                       # provisional name of the unnamed entry 0xf0097ab4 (plan 1002.1)


def _seq(a0, pairs):
    out, a = [], a0
    for n, s in pairs:
        out.append((n, a, s))
        a += s
    return out


BODY = collections.OrderedDict([
    ('clock', dict(funcs=_seq(0xf0097744, [('_sparc_hardclock', 248), ('_hardclock_init', 24), ('_statclock_init', 12), ('_us_spin', 20),
                                           ('_us_spin_calibrate', 20), ('_clock_timer_init', 128), ('_clock_value', 156), ('_set_clock', 100),
                                           ('_clock_attributes', 52), ('_timer_attributes', 32), ('_set_timer_expire_func', 32),
                                           ('_set_timer', 56), (UNNAMED, 176), ('_event_set_ts', 196), ('_event_get', 180)]),
                   local_text=[UNNAMED], const=True,
                   bss=dict(addr=BSS[0], size=BSS[1],
                            users=['_sparc_hardclock', '_hardclock_init', '_clock_timer_init', '_clock_value', '_set_clock',
                                   '_set_timer_expire_func', '_set_timer', UNNAMED, '_event_set_ts', '_event_get']))),
    ('copy', dict(funcs=_seq(0xf0097cdc, [('_lbcopytoz', 72), ('_copyinstr', 312), ('_copywithin', 104), ('_copystr', 108), ('_copyoutstr', 296),
                                          ('_copyin', 88), ('_copyinmsg', 28), ('_copyout', 88), ('_copyoutmsg', 28)]),
                  local_text=[], const=False, bss=None)),
])
UNITS = collections.OrderedDict([                   # name: (key, bodies)
    ('machine_clock', ('C', ['clock'])),
    ('fault_copy', ('F', ['copy'])),
    ('clockcopy', ('CF', ['clock', 'copy'])),
])
FORMS = collections.OrderedDict([('K2', ['machine_clock', 'fault_copy']), ('K1', ['clockcopy'])])
STATUS_BSS = 'text and const supported, bss unverified'
OK_STATUS = ('supported', STATUS_BSS)
MH_OBJECT = 1
LIST_KEYS = ('commons', 'undefined', 'bss_local_order', 'const_local_order')    # diagnostics, not gates
BSS_ONLY = ['__DATA,__bss: unverified']


def spec(unit):
    """the unit's specification from its bodies: funcs, local_text, const (bool), bss (addr, size, users)."""
    key, bodies = UNITS[unit]
    B = [BODY[b] for b in bodies]
    funcs = [f for b in B for f in b['funcs']]
    assert MDC.contiguous(funcs)
    bs = [b['bss'] for b in B if b['bss']]
    assert len(bs) <= 1
    bss = dict(addr=bs[0]['addr'], size=bs[0]['size'], users=sorted(bs[0]['users'])) if bs else None
    return dict(key=key, bodies=bodies, funcs=funcs, local_text=[n for b in B for n in b['local_text']], const=any(b['const'] for b in B), bss=bss)


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def vid(nn):
    assert re.match(r'^[0-9]{2}$', nn) and 1 <= int(nn) <= MAX_ITER, nn
    return 'p' + nn


stage = lambda nn: '08_build/runs/tools/m4p1002-%s-stage' % vid(nn)
rid = lambda nn: 'm4p1002-sparc-%s' % vid(nn)
rel = lambda u: 'src/machdep/sparc/%s.c' % u
part = lambda nn, b: 'scratch/p1002/iter/%s/parts/%s' % (vid(nn), HEAD if b == HEAD else b + '.body')
cand = lambda nn, u: 'scratch/p1002/iter/%s/%s.c' % (vid(nn), u)
out = lambda nn, u: 'P1002%s__%s__%s.o' % (vid(nn), UNITS[u][0], u)
collect_path = lambda nn: 'scratch/p1002/collect-%s.out' % vid(nn)
fp = lambda nn: ('08_build/artifacts/m4p1002/%s-tools-pre.txt' % vid(nn), '08_build/artifacts/m4p1002/%s-tools-post.txt' % vid(nn))


# ---- pure parts (tested by test_m4_sparc_ccm.py) ----
def compose(head, bodies):
    """head + bodies, byte for byte; the head ends with MARK and occurs once."""
    assert head.endswith(MARK) and head.count(MARK) == 1 and not any(MARK in b for b in bodies)
    return head + ''.join(bodies)


def commands_from(g1x_text, nn):
    """[dep, compile] per unit, [EXPECT] per unit: the SPARC line of the x86 G1X machdep.c line, source moved (the plan 980 loop)."""
    G = [l for l in g1x_text.split('\n') if l.startswith('RUN ') and ' -c ' in l and ' -M ' not in l]
    m = [l for l in G if (' -c %s ' % X86_SRC) in l]
    assert len(m) == 1 and m[0].endswith(' -o ' + X86_OUT), m
    a = m[0].split()
    R, E = [], []
    for u in UNITS:
        xl = MDC.sparc_x_line(m[0], out(nn, u))
        b = xl.split()
        assert len(a) == len(b) and [i for i in range(len(a)) if a[i] != b[i]] == [3, 35, len(a) - 1]
        w = list(b)
        w[w.index('-c') + 1] = 'src/' + rel(u)
        comp = ' '.join(w)
        assert [i for i in range(len(a)) if a[i] != w[i]] == [3, 35, a.index('-c') + 1, len(a) - 1]
        dep = W.dep_line(comp)
        assert dep.split()[-2:] == ['-M', 'src/' + rel(u)]
        R += [dep, comp]
        E.append('EXPECT ' + out(nn, u))
    return R, E


def gates(ob, syms, unit, original_names, image_names, targets):
    s = spec(unit)
    funcs, a0 = s['funcs'], s['funcs'][0][1]
    secs = [(x['segname'], x['sectname']) for x in ob['sections']]
    size = {(x['segname'], x['sectname']): x['size'] for x in ob['sections']}
    stype = {(x['segname'], x['sectname']): x.get('flags', 0) & 0xff for x in ob['sections']}
    want = [('__TEXT', '__text')] + ([('__TEXT', '__const')] if s['const'] else []) + ([('__DATA', '__bss')] if s['bss'] else [])
    sec_ok = (sorted(secs) == sorted(want) and len(secs) == len(want) and size[('__TEXT', '__text')] == MDC.size_of(funcs)
              and stype[('__TEXT', '__text')] == 0
              and (not s['const'] or (size[('__TEXT', '__const')] == CONST[1] and stype[('__TEXT', '__const')] == 0))
              and (not s['bss'] or (size[('__DATA', '__bss')] == s['bss']['size'] and stype[('__DATA', '__bss')] == 1)))
    tdefs = sorted(x for x in syms if x[1] == 'SECT' and x[2] == '__text')
    cdefs = [x for x in syms if x[1] == 'SECT' and x[2] == '__const']
    bdefs = [x for x in syms if x[1] == 'SECT' and x[2] == '__bss']
    other_sect = [x for x in syms if x[1] == 'SECT' and x[2] not in ('__text', '__const', '__bss')]
    rest = [x for x in syms if x[1] != 'SECT']
    names = [x[0] for x in syms]
    lidx = [i for i, y in enumerate(ob.get('symbols', [])) if not y['stab'] and y['kind'] == 'SECT' and not y['ext']]
    lnames = [x[0] for x in syms if x[1] == 'SECT' and not x[3]]
    ext_to_local = [(x['sectname'], r['address']) for x in ob['sections'] for r in x.get('relocs', [])
                    if not r.get('scattered') and r.get('extern') and r['symbolnum'] in lidx]
    cs = [x for x in ob['sections'] if (x['segname'], x['sectname']) == ('__TEXT', '__const')]
    pins = {('__TEXT', '__text'): a0}
    if s['const']:
        pins[('__TEXT', '__const')] = CONST[0]
    if s['bss']:
        pins[('__DATA', '__bss')] = s['bss']['addr']
    align_ok = all(k in pins and pins[k] % (1 << x['align']) == 0
                   for x in ob['sections'] for k in [(x['segname'], x['sectname'])]) if all('align' in x for x in ob['sections']) else False
    const_ok = (not s['const'] and not cdefs) or (s['const'] and all(not x[3] and 0 <= x[4] < CONST[1] for x in cdefs))
    bss_ok = (not s['bss'] and not bdefs) or (s['bss'] and all(not x[3] and 0 <= x[4] < s['bss']['size'] for x in bdefs))
    return collections.OrderedDict(
        mh_object=ob['filetype'] == MH_OBJECT,
        sparc_big_endian=ob['cputype'] == 14 and ob['endian'] in ('big', '>'),
        sections_ok=sec_ok,
        definitions_ok=(tdefs == sorted((n, 'SECT', '__text', n not in s['local_text'], a - a0) for n, a, z in funcs)
                        and const_ok and bss_ok and not other_sect),
        const_local_order=sorted((x[4], x[0]) for x in cdefs),
        bss_local_order=sorted((x[4], x[0]) for x in bdefs),
        const_no_relocs=(not s['const'] and not cs) or (len(cs) == 1 and not cs[0].get('relocs') and not cs[0].get('nreloc')),
        local_names_ok=not any(n in image_names for n in lnames),
        no_extern_to_local=len(lidx) == len(lnames) and not ext_to_local,
        targets_inside=all(t[5] for t in targets),
        align_ok=align_ok,
        others_ok=all(e and n in original_names and ((k == 'UNDF' and v == 0) or k == 'COMMON') for n, k, ss, e, v in rest),
        unique_ok=len(names) == len(set(names)),
        commons=sorted((x[0], x[4]) for x in rest if x[1] == 'COMMON'),
        undefined=sorted(x[0] for x in rest if x[1] == 'UNDF'))


def gate_ok(g):
    return all(v for k, v in g.items() if k not in LIST_KEYS)


def const_check(unit, cb, relocs, orig, l1_const):
    """__TEXT,__const: no relocation, exactly CONST[1] bytes, equal to the original interval; L1: no byte difference, no reference."""
    if not spec(unit)['const']:
        return dict(ok=cb is None and not relocs, none=True)
    if cb is None:
        return dict(ok=False, length=None)
    l1 = (l1_const is not None and l1_const.get('byte_differences') == 0 and l1_const.get('references') == 0
          and l1_const.get('refs_differ') == 0 and l1_const.get('refs_unverified') == 0)
    r = dict(length=len(cb), relocs=len(relocs), equal=cb == orig, orig_hex_ok=orig.hex() == CONST_HEX, l1_const=l1)
    r['ok'] = bool(not relocs and len(cb) == CONST[1] and r['equal'] and r['orig_hex_ok'] and l1)
    return r


def want_places(unit):
    s = spec(unit)
    w = {'__TEXT,__text': hex(s['funcs'][0][1])}
    if s['const']:
        w['__TEXT,__const'] = hex(CONST[0])
    if s['bss']:
        w['__DATA,__bss'] = hex(s['bss']['addr'])
    return w


def const_cover(cf):
    """the __TEXT,__const entries of L1 cover [0, CONST[1]) without gap, in order, at the original places."""
    if not cf:
        return False
    r = sorted((f['range'][0], f['range'][1], f['image_range'][0], f['image_range'][1]) for f in cf)
    return (r[0][0] == 0 and r[-1][1] == CONST[1] and all(r[k][1] == r[k + 1][0] for k in range(len(r) - 1))
            and all(x[2] == CONST[0] + x[0] and x[3] == CONST[0] + x[1] for x in r))


def judge(unit, run_ok, dep_ok, compiled, g, l1, placements, functions, global_ok, const_ok, stderr_empty, bss_relocs):
    """the plan 999 judge with the __const entries of plan 1002.4 ('text and const supported, bss unverified' only for a unit with a __bss)."""
    none = dict(text_const_supported=False, bss_only_unverified=False, supported=False)
    if not run_ok or not global_ok:
        return dict(status='invalid', **none)
    if not dep_ok:
        return dict(status='preprocess failed', **none)
    if not compiled:
        return dict(status='compile failed', **none)
    if not gate_ok(g):
        return dict(status='gate', **none)
    s = spec(unit)
    a0 = s['funcs'][0][1]
    want = [(n, [a - a0, a - a0 + z], [a, a + z]) for n, a, z in s['funcs']]
    tf = [f for f in functions if f['section'] == '__TEXT,__text']
    cf = [f for f in functions if f['section'] == '__TEXT,__const']
    of = [f for f in functions if f['section'] not in ('__TEXT,__text', '__TEXT,__const')]
    shape = (placements == want_places(unit) and len(tf) == len(s['funcs']) and not of
             and all(n in f['names'] and f['range'] == wr and f['image_range'] == wi for f, (n, wr, wi) in zip(tf, want))
             and ((not s['const'] and not cf) or (s['const'] and const_cover(cf) and all(f['verdict'] == 'MATCH' for f in cf))))
    clean = all(not f['bytes'] and not f['refs_differ'] and not f['refs_unverified'] for f in functions)
    sup = (shape and clean and const_ok and all(f['verdict'] == 'MATCH' for f in functions) and l1['verdict'] == 'OBJECT_MATCH'
           and l1['reasons'] == [] and stderr_empty is True)
    bss = False
    if not sup and s['bss']:
        def unv_ok(f):
            ds = f['data_sections']
            if f['verdict'] == 'MATCH':
                return all(v == 'ok' for v in ds.values()) and '__DATA,__bss' not in ds
            return (f['verdict'] == 'MATCH_UNVERIFIED' and f['section'] == '__TEXT,__text' and ds.get('__DATA,__bss') == 'unverified'
                    and all(v == 'ok' for k, v in ds.items() if k != '__DATA,__bss'))
        users = sorted(f['names'][0] for f in tf if '__DATA,__bss' in f['data_sections'])
        unv = sorted(f['names'][0] for f in functions if f['verdict'] == 'MATCH_UNVERIFIED')
        bss = (shape and clean and const_ok and all(unv_ok(f) for f in functions) and users == s['bss']['users'] and unv == s['bss']['users']
               and bss_relocs >= len(s['bss']['users']) and l1['verdict'] == 'NOT_MATCH' and l1['reasons'] == BSS_ONLY and stderr_empty is True)
    return dict(status='supported' if sup else STATUS_BSS if bss else 'not supported',
                text_const_supported=sup or bss, bss_only_unverified=bss, supported=sup)


def forms_of(statuses):
    return collections.OrderedDict((f, all(statuses.get(u) in OK_STATUS for u in us)) for f, us in FORMS.items())


# ---- file parts ----
def commands(nn):
    assert sha(W.G1X_CMD) == G1X_SHA
    return commands_from(open(W.G1X_CMD).read(), nn)


def base_sha():
    r = json.load(open(REC1000[0]))
    assert sha(REC1000[0]).startswith(REC1000[1])
    assert r['inputs'][BASE + '.manifest.json'] == BASE_SHA
    return BASE_SHA


def base_check():
    m = json.load(open(BASE + '.manifest.json'))
    assert sha(BASE + '.manifest.json') == base_sha() and m['plan'] == 1000
    w = P.walk(BASE)
    assert w == {e[0]: e[2] for e in m['files']} and all(rel(u) not in w for u in UNITS)
    return w


def unit_text(nn, u):
    return compose(open(part(nn, HEAD), encoding='latin1').read(), [open(part(nn, b), encoding='latin1').read() for b in UNITS[u][1]])


def cand_texts_ok(nn):
    return all(open(cand(nn, u), encoding='latin1').read() == unit_text(nn, u) for u in UNITS)


def stage_check(nn):
    bw = base_check()
    assert cand_texts_ok(nn)
    m = json.load(open(stage(nn) + '.manifest.json'))
    w = P.walk(stage(nn))
    added = {rel(u): sha(cand(nn, u)) for u in UNITS}
    assert set(w) == set(bw) | set(added) and len(set(w)) == len(bw) + len(UNITS) and all(w[k] == bw[k] for k in bw)
    assert all(w[k] == h for k, h in added.items())
    assert m == dict(plan=1002, iteration=vid(nn), base=BASE, base_manifest_sha256=BASE_SHA, stage=stage(nn), added=added,
                     sources={rel(u): cand(nn, u) for u in UNITS}, parts={b: sha(part(nn, b)) for b in [HEAD] + list(BODY)})
    return w


def cmd_stage(nn):
    base_check()
    st = stage(nn)
    assert not os.path.exists(st), st
    for u in UNITS:                                                    # the three units, composed (plan 1002.2)
        c = cand(nn, u)
        assert not os.path.exists(c), c
        with open(c, 'w', encoding='latin1', newline='') as f:
            f.write(unit_text(nn, u))
    assert cand_texts_ok(nn)
    shutil.copytree(BASE, st, symlinks=False)
    for u in UNITS:
        d = os.path.join(st, rel(u))
        assert not os.path.exists(d)
        shutil.copyfile(cand(nn, u), d)
        os.chmod(d, 0o644)
    json.dump(dict(plan=1002, iteration=vid(nn), base=BASE, base_manifest_sha256=BASE_SHA, stage=st, added={rel(u): sha(cand(nn, u)) for u in UNITS},
                   sources={rel(u): cand(nn, u) for u in UNITS}, parts={b: sha(part(nn, b)) for b in [HEAD] + list(BODY)}),
              open(st + '.manifest.json', 'w'), indent=1)
    w = stage_check(nn)
    print('stage', st, len(w), 'added', len(UNITS))


def cmd_cmd(nn):
    stage_check(nn)
    runs, exps = commands(nn)
    p = os.path.join('08_build/runs/tools', rid(nn) + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 1002 (%s): the clock/copy byte-probe units (machine_clock, fault_copy and the joined clockcopy) compiled for SPARC '
                '(the x86 G1X machdep.c line, source moved), from %s\n' % (vid(nn), stage(nn)))
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def outputs_map(exps):
    return {2 * j + 1: e.split()[1] for j, e in enumerate(exps)}


def cmd_collect_ok(nn, path):
    runs, exps = commands(nn)
    rdir = os.path.join('08_build/runs', rid(nn))
    status = [l.split() for l in open(os.path.join(rdir, 'stage', '_log', 'status')).read().splitlines()]
    assert V.status_ok(status, len(runs))
    failed = {i: int(status[i][1]) for i in range(len(status)) if status[i][1] != '0'}
    ok = MDC.collect_ok(open(path).read(), failed, outputs_map(exps))
    print('collect-ok', ok, 'failed', failed)
    sys.exit(0 if ok else 1)


def run_info(nn, runs, exps):
    rdir = os.path.join('08_build/runs', rid(nn))
    chk = collections.OrderedDict()
    chk['no_FAILED'] = not os.path.exists(os.path.join(rdir, 'FAILED'))
    chk['DONE_id'] = open(os.path.join(rdir, 'DONE')).read().split() == [rid(nn), str(len(runs))]
    exp = open(os.path.join(rdir, 'input.expected')).read()
    chk['inputs'] = open(os.path.join(rdir, 'input.actual')).read() == exp == open(os.path.join(rdir, 'input.actual2')).read()
    chk['input_files_now'] = all(sha(os.path.join(rdir, r_)) == h and os.path.getsize(os.path.join(rdir, r_)) == int(sz)
                                 for h, sz, r_ in (l.split(' ') for l in exp.split('\n') if l))
    chk['src_is_stage'] = {l.split(' ')[2][4:]: (l.split(' ')[0], int(l.split(' ')[1])) for l in exp.split('\n') if l and l.split(' ')[2].startswith('src/')} == \
        {k: (h, os.path.getsize(os.path.join(stage(nn), k))) for k, h in P.walk(stage(nn)).items()}
    chk['tools'] = open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read() == open(V.TOOLS_REF).read()
    chk['prepare_src'] = os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == stage(nn)
    chk['regular_only'] = open(os.path.join(rdir, 'nonregular')).read() == '' and open(os.path.join(rdir, 'hardlinks')).read() == ''
    rc = open(os.path.join(rdir, 'run.cmd')).read().split('\n')
    chk['run_line'] = [l for l in rc if l.startswith('RUN ')] == runs and [l for l in rc if l.startswith('EXPECT ')] == exps
    chk['cmd_file'] = open(os.path.join('08_build/runs/tools', rid(nn) + '.cmd')).read().split('\n')[1:-1] == runs + exps
    pub = os.path.isdir(os.path.join(rdir, 'out'))
    base = os.path.join(rdir, 'out' if pub else 'stage')
    status = [l.split() for l in open(os.path.join(base, '_log', 'status')).read().splitlines()]
    chk['status_lines'] = V.status_ok(status, len(runs))
    failed = {i: int(status[i][1]) for i in range(len(status)) if status[i][1] != '0'} if chk['status_lines'] else {}
    if pub:
        man = {}
        for l in open(os.path.join(rdir, 'output.manifest')).read().split('\n'):
            if l.strip():
                h, sz, r_ = l.split(' ')
                assert r_ not in man
                man[r_] = (h, int(sz))
        outset = sorted(os.path.relpath(os.path.join(dp, f), os.path.join(rdir, 'out')) for dp, ds, fs in os.walk(os.path.join(rdir, 'out')) for f in fs)
        chk['output_manifest'] = (not failed and sorted(x[len('stage/'):] for x in man) == [x for x in outset if x != 'run.json']
                                  and all((sha(os.path.join(rdir, 'out', x[len('stage/'):])), os.path.getsize(os.path.join(rdir, 'out', x[len('stage/'):]))) == man[x] for x in man))
    else:
        files = {os.path.relpath(os.path.join(dp_, f), rdir): (sha(os.path.join(dp_, f)), os.path.getsize(os.path.join(dp_, f)))
                 for dp_, ds, fs in os.walk(os.path.join(rdir, 'stage')) for f in fs}
        chk['stage_manifest'] = V.manifest_ok(open(os.path.join(rdir, 'output.manifest')).read().split('\n'), files)
        chk['failure_shape'] = bool(failed) and os.path.exists(collect_path(nn)) and MDC.collect_ok(open(collect_path(nn)).read(), failed,
                                                                                                   outputs_map(exps))
    return rdir, pub, base, status, chk, failed


def original_ok(O):
    """the original (plan 1002.1): the 24 functions at their addresses, contiguous, the unnamed one with no section symbol at its address,
    exactly the 23 external names as section symbols inside [T0, T1); _checksum_16 ends at T0, _map_wellknown_devices at T1; the __const
    interval inside __TEXT,__const with no section symbol inside, its 48 bytes = CONST_HEX, _NSPanel at its end; the __bss interval inside
    the zero-fill __DATA,__bss with no section symbol inside."""
    syms = [y for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT']
    allf = [f for b in BODY.values() for f in b['funcs']]
    loc = [n for b in BODY.values() for n in b['local_text']]
    ok = MDC.contiguous(allf) and allf[0][1] == T0 and allf[-1][1] + allf[-1][2] == T1 and len(allf) == 24 and loc == [UNNAMED]
    for n, a, z in allf:
        ok = ok and ((not any(y['value'] == a for y in syms)) if n in loc else O.single(n) == a)
    ok = ok and sorted(y['name'] for y in syms if T0 <= y['value'] < T1) == sorted(n for n, a, z in allf if n not in loc)
    ok = ok and len([y for y in syms if T0 <= y['value'] < T1]) == 23
    ok = ok and O.single(LEFT[0]) == LEFT[1] and LEFT[1] + LEFT[2] == T0 and O.single(RIGHT) == T1
    ok = ok and not any(LEFT[1] < y['value'] < T0 for y in syms)
    secs = {(s_['segname'], s_['sectname']): s_ for s_ in O.img.o['sections']}
    c = secs[('__TEXT', '__const')]
    ok = ok and c['addr'] <= CONST[0] and CONST[0] + CONST[1] <= c['addr'] + c['size']
    ok = ok and O.img.read(CONST[0], CONST[1]).hex() == CONST_HEX and O.single(CONST_RIGHT) == CONST[0] + CONST[1]
    ok = ok and not any(CONST[0] <= y['value'] < CONST[0] + CONST[1] for y in syms)
    b = secs[('__DATA', '__bss')]
    ok = ok and (b['flags'] & 0xff) == 1 and b['addr'] <= BSS[0] and BSS[0] + BSS[1] <= b['addr'] + b['size']
    ok = ok and not any(BSS[0] <= y['value'] < BSS[0] + BSS[1] for y in syms)
    return bool(ok)


def compare_unit(nn, unit, O, base, status, run_ok, global_ok, original_names, image_names, j):
    import macho_obj
    s = spec(unit)
    u = collections.OrderedDict(source=cand(nn, unit), source_sha256=sha(cand(nn, unit)))
    p = os.path.join(base, out(nn, unit))
    dep_ok = run_ok and status[2 * j][1] == '0'
    compiled = run_ok and status[2 * j + 1][1] == '0' and os.path.isfile(p)
    de = open(os.path.join(base, '_log', '%02d.err' % (2 * j)), 'rb').read()
    ce = open(os.path.join(base, '_log', '%02d.err' % (2 * j + 1)), 'rb').read()
    u['dep_stderr'] = de.decode('latin1')[:3000]
    u['stderr'] = ce.decode('latin1')[:6000]
    u['stderr_empty'] = de == b'' and ce == b''
    if not compiled:
        u.update(judge(unit, run_ok, dep_ok, False, None, None, None, None, global_ok, False, u['stderr_empty'], 0))
        return u
    d = open(p, 'rb').read()
    ob = macho_obj.parse(d)
    u['object'] = [p, sha(p)]
    u['sections'] = [[x['segname'], x['sectname'], x['size'], x.get('nreloc')] for x in ob['sections']]
    syms = obj_symbols(ob)
    u['symbols'] = sorted(syms)
    tg = FBM.reloc_targets(ob, d)
    u['targets_outside'] = [list(t) for t in tg if not t[5]][:20]
    g = gates(ob, syms, unit, original_names, image_names, tg)
    u['gates'] = g
    places = {k: int(v, 16) for k, v in want_places(unit).items()}
    sname = {x['index']: '%s,%s' % (x['segname'], x['sectname']) for x in ob['sections']}
    c = O.mod.compare(O.img, p, places, None, {'__TEXT,__text'})          # as plan 958: only the text counts as given by symbol
    u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    u['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
    u['sections_l1'] = {k: {a: b for a, b in v.items() if not a.startswith('_')} for k, v in (c.get('sections') or {}).items()}
    u['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], image_range=f['image_range'], verdict=f['verdict'],
                           bytes=f['byte_differences'], refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified']),
                           diff_offsets=f['diff_offsets'][:16], ref_diff_offsets=f['ref_diff_offsets'][:16],
                           data_sections={sname[k]: v for k, v in sorted(f['data_sections'].items())}) for f in c['functions']]
    cs = [x for x in ob['sections'] if (x['segname'], x['sectname']) == ('__TEXT', '__const')]
    l1c = (c.get('sections') or {}).get('__TEXT,__const')
    u['const'] = const_check(unit, d[cs[0]['offset']:cs[0]['offset'] + cs[0]['size']] if len(cs) == 1 else None,
                             cs[0]['relocs'] if len(cs) == 1 else [], O.img.read(CONST[0], CONST[1]), l1c)
    tsec = [x for x in ob['sections'] if (x['segname'], x['sectname']) == ('__TEXT', '__text')][0]
    bidx = [x['index'] for x in ob['sections'] if (x['segname'], x['sectname']) == ('__DATA', '__bss')]
    u['bss_relocs'] = 0
    if bidx:                                                              # plan 963 form
        import sparc_reloc as R
        for i, r, pair in R.entries(tsec['relocs']):
            if not r.get('extern') and r.get('symbolnum') == bidx[0]:
                u['bss_relocs'] += 1
            elif r.get('scattered') and r.get('value') is not None and any(x['index'] == bidx[0] and x['addr'] <= r['value'] < x['addr'] + x['size'] for x in ob['sections']):
                u['bss_relocs'] += 1
    u.update(judge(unit, run_ok, dep_ok, True, g, u['l1'], u['placements'], u['functions'], global_ok, u['const']['ok'], u['stderr_empty'],
                   u['bss_relocs']))
    return u


def cmd_compare(nn, outp):
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    try:
        stage_check(nn)
        S['stage_ok'] = True
    except (AssertionError, KeyError):
        S['stage_ok'] = False
    f2 = [open(x).read() for x in fp(nn)]
    S['fingerprints_ok'] = f2[0] == f2[1] == open(FP_BASE).read()
    S['original_ok'] = original_ok(O)
    S['previous_ok'] = sha(REC1000[0]).startswith(REC1000[1])
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'stage_ok', 'fingerprints_ok', 'original_ok', 'previous_ok'))
    original_names = {y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT'}
    image_names = {y['name'] for y in O.img.o['symbols'] if not y['stab']}
    runs, exps = commands(nn)
    rdir, pub, base, status, chk, failed = run_info(nn, runs, exps)
    run_ok = all(chk.values())
    S['run'] = dict(status_lines=status, failed=failed, run_checks=chk, run_ok=run_ok)
    S['units'] = collections.OrderedDict((u, compare_unit(nn, u, O, base, status, run_ok, S['global_ok'], original_names, image_names, j))
                                         for j, u in enumerate(UNITS))
    S['status'] = {k: v['status'] for k, v in S['units'].items()}
    S['forms'] = forms_of(S['status'])
    S['supported_K2'] = S['forms']['K2']
    here = os.path.dirname(os.path.abspath(__file__))
    files = [BASE + '.manifest.json', stage(nn) + '.manifest.json', FP_BASE, REC1000[0], W.G1X_CMD] + [part(nn, b) for b in [HEAD] + list(BODY)] + \
        [cand(nn, u) for u in UNITS] + list(fp(nn)) + \
        [os.path.join('08_build/runs/tools', rid(nn) + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'output.manifest')] + \
        ([collect_path(nn)] if os.path.exists(collect_path(nn)) else [])
    json.dump(dict(plan=1002, decision=['D340'], iteration=vid(nn), stage=stage(nn), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={n: sha(os.path.join(here, n)) for n in ('m4_sparc_ccm.py', 'm4_sparc_fbm.py', 'm4_sparc_mdc.py', 'm5_sparc_vmunix.py',
                                                                  'm3_sparc_wide.py', 'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py',
                                                                  'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); probe stage only, 07 unchanged; the candidate is written from the original bytes '
                          '(the x86 07 machine_clock.c and the Darwin 0.1 ppc fault_copy.c compared for shape only); the two bodies are clues from the '
                          'name groups and the layout, not a proof of the original files; the joined form tests whether the bytes can decide the '
                          'division; a zero-fill __bss cannot be compared by content: the referenced offsets are checked through the text references, '
                          'its unreferenced bytes, the order and names of its locals are not judged; COMMON sizes are recorded, not judged; the file, '
                          'structure, field, static and variable names are provisional; a supported probe is not an acceptance',
                   summary=S), open(outp, 'w'), indent=1)
    print(json.dumps(dict(global_checks=[S[k] for k in ('image_sha_ok', 'stage_ok', 'fingerprints_ok', 'original_ok', 'previous_ok')], run_ok=run_ok,
                          failed=failed, forms=S['forms'],
                          units={k: dict(status=v['status'], sections=v.get('sections'), l1=v.get('l1'), const=v.get('const'), stderr_empty=v['stderr_empty'],
                                         bss_relocs=v.get('bss_relocs'), gates={a: b for a, b in (v.get('gates') or {}).items()},
                                         targets_outside=v.get('targets_outside'),
                                         functions=[(f['names'], f['verdict'], f['bytes'], f['refs_differ'], f['refs_unverified'], f['diff_offsets'],
                                                     f['ref_diff_offsets']) for f in v.get('functions', [])],
                                         stderr=v['stderr'][:1500]) for k, v in S['units'].items()}), indent=1))


def main():
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == 'stage':
        cmd_stage(a[1])
    elif len(a) == 2 and a[0] == 'cmd':
        cmd_cmd(a[1])
    elif len(a) == 3 and a[0] == 'collect-ok':
        cmd_collect_ok(a[1], a[2])
    elif len(a) == 3 and a[0] == 'compare':
        cmd_compare(a[1], a[2])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
