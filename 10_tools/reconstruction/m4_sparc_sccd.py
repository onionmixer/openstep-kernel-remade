#!/usr/bin/env python3
"""m4_sparc_sccd.py -- plan 978 (D301): RTL diagnosis of the remaining _scsi_slave difference of the SPARC SC probe (07 unchanged, compile only).
Step 1: run m4p978-d01 compiles the plan 978 p03 scsi_config.c (stage m4p978-p03-stage, unchanged) once more with the GCC RTL dump flags inside
RUNIN stage/d01 (the S1 compile line only, chosen by its -o); the object must equal the p03 S1 object in code (sections, bytes, relocations,
non-debug symbols) and in its debug symbols with values apart from the one source path, before the dumps are read (plan 978.5/978.6).
The dumps are read only inside ';; Function scsi_slave'; records are printed whole (no truncation).
Step 2 (plan 978.7/978.8): run m4p978-v01 compiles the control v00 (p03 unchanged) and the scsi_slave variants scratch/p978/iter/vNN/scsi_config.c
(each p03 with one marker line and 1-6 changed diff lines inside scsi_slave) at src/m4probe978/vNN/scsi_config.c beside an unchanged copy of
m4p978-p03-stage, one RUNIN stage/vNN line each (with the dumps); judged with the plan 978 S1 gates, L1, data check and judge; the control must
equal the p03 S1 object in code first; a supported variant is only a text candidate.
  python3 10_tools/reconstruction/m4_sparc_sccd.py cmd d01 | equiv d01 | dumps d01 OUT | stage v01 | cmd v01 | compare v01 OUT.json
  | dumps v01 OUT | record OUT.json DUMPS_D01 DUMPS_V01 CMP_V01-1.json
"""
import sys, os, json, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_ckd as CKD          # generic parts only: DFLAGS, PASSES, parse_dump, body, obj_view
import m4_sparc_sccm as SCCM        # the plan 978 unit facts and stage check

P03_STAGE = '08_build/runs/tools/m4p978-p03-stage'
P03_STAGE_SHA = '76749cc7c647f4ac2069c40deaf015ce51937f2cecbe60d17e931ce473dcfaa1'
P03_CMD = '08_build/runs/tools/m4p978-sparc-p03.cmd'
P03_CMD_SHA = '6ecd13689885d6a0a0292c247f32653e6bc32792effae5f049928a6e9560581b'
P03_OBJ = '08_build/runs/m4p978-sparc-p03/out/P978p03__S1__scsi_config.o'
P03_OBJ_SHA = '63509d74ed10c03c161c244f86613c2d00d1a3871c13fe2baab63f57cd17678d'
P03_SRC = 'scratch/p978/iter/p03/scsi_config.c'
P03_SRC_SHA = 'bec374be9e712bd8244c318a5d46fbbee278bdace8d8ab4920993325de8c5015'
REL = 'src/bsd/dev/sparc/scsi_config.c'
P03_OUT = 'stage/P978p03__S1__scsi_config.o'
OBJ = 'scsi_config.o'
DUMP = 'scsi_config.c.'
DFLAGS = CKD.DFLAGS
PASSES = CKD.PASSES
RID = lambda d: 'm4p978-' + d
FUNC = 'scsi_slave'
P_STATE = '(const_int 41)'          # the byte offset of the packet state field (provisional struct sc_pkt, p_state at +41)
ABS_PREFIX = '/ndrv/openstep-kernel-remade/08_build/runs/'


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m4_sparc_sccd.py) ----
def dump_line_s(comp, d, src_rel=REL):
    """the p03 S1 compile RUN line -> 'RUNIN stage/<d> ...': '@R/' before the -imacros file, the 11 -I directories and the -c source, the
    dump flags before -g, output @R/stage/<d>/scsi_config.o; every other word unchanged; src_rel = the source under the run's src/src
    (default the unit path: the d01 line)."""
    w = comp.split()
    assert w[0] == 'RUN' and w[1] == '/bin/cc' and w.count('-c') == 1 and w.count('-o') == 1 and w.count('-imacros') == 1 and w.count('-g') == 1
    assert w[w.index('-c') + 1] == 'src/' + REL and w[-2:] == ['-o', P03_OUT] and '-M' not in w
    assert not any(x.startswith('-d') and x != '-dynamic' for x in w) and src_rel.startswith('src/') and '..' not in src_rel.split('/')
    out, changed = ['RUNIN', 'stage/' + d], collections.Counter()
    for i, x in enumerate(w[1:], 1):
        prev = w[i - 1]
        if prev == '-imacros':
            assert x.startswith('src/'); x = '@R/' + x; changed['imacros'] += 1
        elif prev == '-c':
            x = '@R/src/' + src_rel; changed['c'] += 1
        elif prev == '-o':
            x = '@R/stage/%s/%s' % (d, OBJ); changed['o'] += 1
        elif x.startswith('-Isrc/'):
            x = '-I@R/' + x[2:]; changed['I'] += 1
        elif x == '-g':
            out += DFLAGS
        else:
            assert not x.startswith(('src/', '-Isrc', 'stage/')), x
        out.append(x)
    assert changed == {'imacros': 1, 'c': 1, 'o': 1, 'I': 11}, changed
    assert len(out) == len(w) + 1 + len(DFLAGS) and sum(1 for x in out if '@R' in x) == 14 and all(x.count('@R') <= 1 for x in out)
    return ' '.join(out)


def function_text(dump, name):
    """the part of an RTL dump from ';; Function <name>' up to the next ';; Function' (plan 970.2)."""
    L = dump.split('\n')
    s = [i for i, l in enumerate(L) if l.strip() == ';; Function ' + name]
    assert len(s) == 1, (name, len(s))
    e = [i for i in range(s[0] + 1, len(L)) if L[i].startswith(';; Function ')]
    return '\n'.join(L[s[0]:e[0] if e else len(L)])


def site_s(recs):
    """plan 978.5 (1): from three records before the first record reading the packet state (offset 41) to the end of the function, whole;
    [(uid, kind, text)]; None if no record holds the offset (the boundary is then reported as not found)."""
    a = [i for i, (u, k, x) in enumerate(recs) if P_STATE in x]
    if not a:
        return None
    return [(u, k, CKD.body(x)) for u, k, x in recs[max(0, a[0] - 3):]]


def shape(w):
    """plan 978.5 (1): per record of the window, 'branch' for a jump on a comparison (if_then_else), 'value' for a comparison set as a value
    into a register (the store-flag form), else ''; returned as the list of (uid, shape) with a non-empty shape."""
    cmp_ops = ('(ltu:', '(geu:', '(gtu:', '(leu:', '(lt:', '(ge:', '(gt:', '(le:', '(eq:', '(ne:')
    out = []
    for u, k, x in w:
        if 'if_then_else' in x:
            out.append((u, 'branch'))
        elif x.startswith('(set (reg') and any(c in x for c in cmp_ops):
            out.append((u, 'value'))
    return out


def anchors(recs):
    """plan 978.5 (2): records for identifying the pseudos of rval and rqpkt: a set of a register to (const_int 3), the scsi_resalloc call and the
    three records after it, and every record naming the return register %i0; [(uid, kind, text)] whole."""
    keep = set()
    for i, (u, k, x) in enumerate(recs):
        if k == 'insn' and '(set (reg' in x and ' (const_int 3))' in x:
            keep.add(i)
        if 'scsi_resalloc' in x:
            keep.update(range(i, min(len(recs), i + 4)))
        if '%i0' in x:
            keep.add(i)
    return [(recs[i][0], recs[i][1], CKD.body(recs[i][2])) for i in sorted(keep)]


def stab_tuples(ob):
    return sorted((y['name'], y['type'], y['sect'], y['desc'], y['value']) for y in ob['symbols'] if y['stab'])


def stabs_compare(sa, sb, rid):
    """debug symbols with values: equal after renaming the d01 absolute source path to the p03 relative one (plan 978.6 rows 42-43)."""
    here = ABS_PREFIX + rid + '/' + os.path.join('src', REL)
    there = os.path.join('src', REL)
    norm = sorted((there if t[0] == here else t[0],) + tuple(t[1:]) for t in sa)
    return dict(only_here=[t for t in sa if t not in sb], only_p03=[t for t in sb if t not in sa], equal_after_path=norm == sorted(sb))


# ---- file parts ----
def p03_check():
    assert sha(P03_STAGE + '.manifest.json') == P03_STAGE_SHA and sha(P03_CMD) == P03_CMD_SHA and sha(P03_OBJ) == P03_OBJ_SHA
    assert sha(P03_SRC) == P03_SRC_SHA == sha(os.path.join(P03_STAGE, REL))
    import m5_sparc_probe as P
    assert SCCM.stage_check('03') == P.walk(P03_STAGE)


def p03_compile_line():
    L = [l for l in open(P03_CMD).read().split('\n') if l.startswith('RUN ') and l.endswith(' -o ' + P03_OUT)]
    assert len(L) == 1 and ' -M ' not in L[0]
    return L[0]


def cmd_cmd(d):
    assert d == 'd01'
    p03_check()
    line = dump_line_s(p03_compile_line(), d)
    p = os.path.join('08_build/runs/tools', RID(d) + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 978 (D301): diagnosis (not 07): the plan 978 p03 scsi_config.c (S1) compiled once more with RTL dump flags in stage/%s, from %s\n'
                % (d, P03_STAGE))
        f.write(line + '\nEXPECT %s/%s\n' % (d, OBJ))
    print(p, 1, 1)


def equiv_data(d):
    import macho_obj
    p03_check()
    rdir = os.path.join('08_build/runs', RID(d))
    o = os.path.join(rdir, 'out', d, OBJ)
    a, b = open(o, 'rb').read(), open(P03_OBJ, 'rb').read()
    oa, ob = macho_obj.parse(a), macho_obj.parse(b)
    va = CKD.obj_view(oa, a)[0]
    vb = CKD.obj_view(ob, b)[0]
    st = stabs_compare(stab_tuples(oa), stab_tuples(ob), RID(d))
    log = os.path.join(rdir, 'out', '_log')
    files = sorted(os.path.relpath(os.path.join(x, f), os.path.join(rdir, 'out')) for x, _, fs in os.walk(os.path.join(rdir, 'out')) for f in fs)
    dumps = [f for f in files if f.startswith(d + '/' + DUMP)]
    e = collections.OrderedDict(
        object=[o, sha(o)], header_equal=(oa['filetype'], oa['cputype']) == (ob['filetype'], ob['cputype']) == (1, 14), code_equal=va == vb,
        sections=[(s['name'], s['size'], len(s['relocs'])) for s in va['sections']], file_equal=a == b,
        stabs_only_here=st['only_here'], stabs_only_p03=st['only_p03'], stabs_equal_after_path=st['equal_after_path'],
        status=open(os.path.join(log, 'status')).read().split('\n'), stderr=open(os.path.join(log, '00.err'), 'rb').read().decode('latin-1'),
        stdout_size=os.path.getsize(os.path.join(log, '00.out')),
        dumps={f[len(d + '/' + DUMP):]: [os.path.getsize(os.path.join(rdir, 'out', f)), sha(os.path.join(rdir, 'out', f))] for f in dumps},
        passes_present=[x for x in PASSES if d + '/' + DUMP + x in dumps],
        passes_missing=[x for x in PASSES if d + '/' + DUMP + x not in dumps],
        other_files=[f for f in files if f not in dumps and f != d + '/' + OBJ and not f.startswith('_log/') and f != 'run.json'])
    e['d01_ok'] = (e['header_equal'] is True and e['code_equal'] is True and e['passes_missing'] == [] and e['status'] == ['00 0', '']
                   and e['stderr'] == '' and e['other_files'] == [] and e['stabs_equal_after_path'] is True
                   and [t[0] for t in e['stabs_only_here']] == [ABS_PREFIX + RID(d) + '/' + os.path.join('src', REL)]
                   and [t[0] for t in e['stabs_only_p03']] == [os.path.join('src', REL)])
    return e


def cmd_equiv(d):
    print(json.dumps(equiv_data(d), indent=1))


def dumps_text(base):
    out = []
    for ps in PASSES:
        f = base + ps
        if not os.path.exists(f):
            out.append('== %s: missing' % ps); continue
        recs = CKD.parse_dump(function_text(open(f, encoding='latin-1').read(), FUNC))
        w = site_s(recs)
        if w is None:
            out.append('== %s: site not found (%d records)' % (ps, len(recs)))
        else:
            out.append('== %s site: %d records, uids %s; shapes %s' % (ps, len(w), [u for u, k, x in w], shape(w)))
            out += ['   %4s %-9s %s' % (u, k, x) for u, k, x in w]
        an = anchors(recs)
        out.append('== %s anchors: %d records' % (ps, len(an)))
        out += ['   %4s %-9s %s' % (u, k, x) for u, k, x in an]
    for ps in ('lreg', 'greg'):
        f = base + ps
        if not os.path.exists(f):
            continue
        L = function_text(open(f, encoding='latin-1').read(), FUNC).split('\n')
        out.append('== %s register lines (%s)' % (ps, FUNC))
        out += ['   ' + l for l in L if l.startswith('Register ') or l.startswith(';; Register dispositions') or (l[:1].isdigit() and ' in ' in l)]
    return out


def cmd_dumps(d, outp):
    assert not os.path.exists(outp), outp
    e = equiv_data(d)
    assert e['d01_ok'] is True, 'd01 not equivalent: the dumps are not read (plan 978.5)'
    out = dumps_text(os.path.join('08_build/runs', RID(d), 'out', d, DUMP))
    open(outp, 'w').write('\n'.join(out) + '\n')
    print(outp, len(out))


# ---- step 2: the variant run v01 (plan 978.7/978.8) ----
BATCH = {'v01': ['v00', 'v01', 'v02', 'v03', 'v04', 'v05', 'v06', 'v07', 'v08']}
VSRC = lambda v: 'scratch/p978/iter/%s/scsi_config.c' % v
VREL = lambda v: 'src/m4probe978/%s/scsi_config.c' % v
VSTAGE = lambda r: '08_build/runs/tools/m4p978-%s-stage' % r
FP = lambda r: ('08_build/artifacts/m4p978/%s-tools-pre.txt' % r, '08_build/artifacts/m4p978/%s-tools-post.txt' % r)
FP_REF = '08_build/artifacts/m3p977/tools-post.txt'
SLAVE, SLAVE_ADDR, SLAVE_SIZE, SLAVE_OFF = '_scsi_slave', 0xf00b8454, 588, 1016     # plan 978.8 row 37
SLAVE_HEAD = '\nint\nscsi_slave(devp, canwait)\n'


def split_slave(text):
    """(before, the scsi_slave definition from 'int' through its column-0 closing brace and newline, after) (plan 978.8 row 32)."""
    assert text.count(SLAVE_HEAD) == 1
    i = text.index(SLAVE_HEAD) + 1
    j = text.index('\n}\n', i) + 3
    return text[:i], text[i:j], text[j:]


def variant_ok_s(base, text, v):
    """plan 978.8: v00 = the p03 text unchanged; otherwise exactly one marker line '\\t/* plan 978 vNN */' inside scsi_slave, 1-6 changed
    diff lines (+ and -, the marker line not counted), and the text before and after scsi_slave byte-identical to p03."""
    import difflib
    if v == 'v00':
        return text == base
    mk = '\t/* plan 978 %s */' % v
    if text.count('/* plan 978 ') != 1 or text.split('\n').count(mk) != 1:
        return False
    try:
        b0, b1, b2 = split_slave(base)
        t0, t1, t2 = split_slave(text)
    except (AssertionError, ValueError):
        return False
    if (b0, b2) != (t0, t2) or mk not in t1.split('\n'):
        return False
    tl = [l for l in t1.split('\n') if l != mk]
    d = [l for l in difflib.unified_diff(b1.split('\n'), tl, lineterm='', n=0) if l[:1] in '+-' and l[:3] not in ('+++', '---')]
    return 1 <= len(d) <= 6


def batch_lines(comp, r):
    runs = [dump_line_s(comp, v, VREL(v)) for v in BATCH[r]]
    exps = ['EXPECT %s/%s' % (v, OBJ) for v in BATCH[r]]
    assert len(set(runs)) == len(runs) == len(exps) == len(BATCH[r])
    return runs, exps


def vstage_check(r):
    import m5_sparc_probe as P
    p03_check()
    bw = P.walk(P03_STAGE)
    w = P.walk(VSTAGE(r))
    m = json.load(open(VSTAGE(r) + '.manifest.json'))
    add = {VREL(v): sha(VSRC(v)) for v in BATCH[r]}
    assert {k: h for k, h in w.items() if k not in add} == bw and all(w[k] == h for k, h in add.items()) and len(w) == len(bw) + len(add)
    assert m == dict(plan=978, run=RID(r), base=P03_STAGE, base_manifest_sha256=P03_STAGE_SHA, stage=VSTAGE(r), added=add,
                     sources={VREL(v): VSRC(v) for v in BATCH[r]})
    base = open(P03_SRC).read()
    assert all(variant_ok_s(base, open(VSRC(v)).read(), v) for v in BATCH[r])
    return w


def cmd_vstage(r):
    import shutil
    p03_check()
    st = VSTAGE(r)
    assert not os.path.exists(st) and not os.path.exists(st + '.manifest.json'), st
    base = open(P03_SRC).read()
    for v in BATCH[r]:
        assert variant_ok_s(base, open(VSRC(v)).read(), v), v
    shutil.copytree(P03_STAGE, st, symlinks=False)
    for v in BATCH[r]:
        d = os.path.join(st, VREL(v))
        assert not os.path.exists(d)
        os.makedirs(os.path.dirname(d))
        shutil.copyfile(VSRC(v), d)
        os.chmod(d, 0o644)
    json.dump(dict(plan=978, run=RID(r), base=P03_STAGE, base_manifest_sha256=P03_STAGE_SHA, stage=st, added={VREL(v): sha(VSRC(v)) for v in BATCH[r]},
                   sources={VREL(v): VSRC(v) for v in BATCH[r]}), open(st + '.manifest.json', 'w'), indent=1)
    w = vstage_check(r)
    print('stage', st, len(w), 'added', len(BATCH[r]))


def cmd_vcmd(r):
    vstage_check(r)
    runs, exps = batch_lines(p03_compile_line(), r)
    p = os.path.join('08_build/runs/tools', RID(r) + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 978 (D301): diagnosis (not 07): the control v00 (p03 unchanged) and the scsi_slave variants %s (scratch/p978/iter), '
                'each with RTL dump flags in stage/<variant>, from %s\n' % (','.join(BATCH[r][1:]), VSTAGE(r)))
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def word_diffs_s(O, d, ob):
    """the _scsi_slave word offsets (function-relative) that differ from the original and are not relocation sites; None when the text size
    is not the unit's 1,604 bytes (the ranges would not line up)."""
    s = [x for x in ob['sections'] if x['sectname'] == '__text'][0]
    if s['size'] != SLAVE_OFF + SLAVE_SIZE:
        return None
    rel = {r['address'] for r in s['relocs']}
    return [k - SLAVE_OFF for k in range(SLAVE_OFF, SLAVE_OFF + SLAVE_SIZE, 4)
            if k not in rel and d[s['offset'] + k:s['offset'] + k + 4] != O.img.read(SLAVE_ADDR + k - SLAVE_OFF, 4)]


def run_checks(r, runs, exps):
    import m5_sparc_probe as P
    import m5_sparc_vmunix as V
    rdir = os.path.join('08_build/runs', RID(r))
    chk = collections.OrderedDict()
    chk['no_FAILED'] = not os.path.exists(os.path.join(rdir, 'FAILED'))
    chk['DONE_id'] = open(os.path.join(rdir, 'DONE')).read().split() == [RID(r), str(len(runs))]
    exp = open(os.path.join(rdir, 'input.expected')).read()
    chk['inputs'] = open(os.path.join(rdir, 'input.actual')).read() == exp == open(os.path.join(rdir, 'input.actual2')).read()
    chk['src_is_stage'] = {l.split(' ')[2][4:]: l.split(' ')[0] for l in exp.split('\n') if l and l.split(' ')[2].startswith('src/')} == P.walk(VSTAGE(r))
    chk['tools'] = open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read() == open(V.TOOLS_REF).read()
    chk['prepare_src'] = os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == VSTAGE(r)
    rc = open(os.path.join(rdir, 'run.cmd')).read().split('\n')
    chk['run_line'] = [l for l in rc if l.startswith('RUNIN ')] == runs and [l for l in rc if l.startswith('EXPECT ')] == exps
    chk['cmd_file'] = open(os.path.join('08_build/runs/tools', RID(r) + '.cmd')).read().split('\n')[1:-1] == runs + exps
    pub = os.path.isdir(os.path.join(rdir, 'out'))
    chk['published'] = pub
    base = os.path.join(rdir, 'out' if pub else 'stage')
    status = [l.split() for l in open(os.path.join(base, '_log', 'status')).read().splitlines()]
    chk['status'] = [x[0] for x in status] == ['%02d' % i for i in range(len(runs))] and all(x[1] == '0' for x in status)
    return rdir, base, status, chk


def cmd_compare(r, outp):
    import macho_obj
    import m5_sparc_probe as P
    from m5_sparc_vmkern import obj_symbols
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    try:
        vstage_check(r)
        S['stage_ok'] = True
    except (AssertionError, KeyError):
        S['stage_ok'] = False
    f2 = [open(x).read() for x in FP(r)]
    S['fingerprints_ok'] = f2[0] == f2[1] == open(FP_REF).read()
    S['original_ok'] = SCCM.original_ok(O)
    orig_names = {y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT'}
    image_names = {y['name'] for y in O.img.o['symbols'] if not y['stab']}
    runs, exps = batch_lines(p03_compile_line(), r)
    rdir, base, status, chk = run_checks(r, runs, exps)
    S['run_checks'] = chk
    run_ok = all(chk.values())
    p03d = open(P03_OBJ, 'rb').read()
    p03v = CKD.obj_view(macho_obj.parse(p03d), p03d)[0]
    pv0 = os.path.join(base, 'v00', OBJ)
    if os.path.isfile(pv0):
        d0 = open(pv0, 'rb').read()
        S['control_ok'] = CKD.obj_view(macho_obj.parse(d0), d0)[0] == p03v       # plan 978.8 row 38: required before any support
    else:
        S['control_ok'] = False
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'stage_ok', 'fingerprints_ok', 'original_ok', 'control_ok'))
    odata = O.img.read(SCCM.DATA, SCCM.ORIG_DATA_LEN)
    U = collections.OrderedDict()
    for j, v in enumerate(BATCH[r]):
        u = collections.OrderedDict(source=VSRC(v), source_sha256=sha(VSRC(v)), index=j, status_line=status[j] if j < len(status) else None)
        p = os.path.join(base, v, OBJ)
        errb = open(os.path.join(base, '_log', '%02d.err' % j), 'rb').read()
        u['stderr'] = errb.decode('latin1')[:3000]
        u['stderr_empty'] = errb == b''
        compiled = j < len(status) and status[j][1] == '0' and os.path.isfile(p)
        if compiled:
            d = open(p, 'rb').read()
            ob = macho_obj.parse(d)
            u['object'] = [p, sha(p)]
            u['code_equal_p03'] = CKD.obj_view(ob, d)[0] == p03v
            syms = obj_symbols(ob)
            g = SCCM.gates(ob, syms, 'scsi_config', orig_names, image_names)
            u['gates'] = g
            places = {k: int(x, 16) for k, x in SCCM.want_places('scsi_config').items()}
            c = O.mod.compare(O.img, p, places, None, {'__TEXT,__text'})
            u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
            u['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
            u['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], image_range=f['image_range'], verdict=f['verdict'],
                                   bytes=f['byte_differences'], refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified']),
                                   diff_offsets=f['diff_offsets'][:16]) for f in c['functions']]
            u['text_size'] = [s['size'] for s in ob['sections'] if s['sectname'] == '__text']
            u['slave_word_diffs'] = word_diffs_s(O, d, ob)
            ds = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__DATA', '__data')]
            l1d = (c.get('sections') or {}).get('__DATA,__data')
            u['data'] = SCCM.data_check_s(d[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if len(ds) == 1 else None,
                                          ds[0]['relocs'] if len(ds) == 1 else [], odata, l1d)
            u.update(SCCM.judge(run_ok, True, True, g, u['l1'], u['placements'], u['functions'], 'scsi_config', S['global_ok'], u['data']['ok'],
                                u['stderr_empty']))
        else:
            u.update(SCCM.judge(run_ok, True, False, None, None, None, None, 'scsi_config', S['global_ok'], False, u['stderr_empty']))
        U[v] = u
    S['variants'] = U
    S['statuses'] = {v: x['status'] for v, x in U.items()}
    S['supported'] = [v for v, x in U.items() if x['supported']]
    here = os.path.dirname(os.path.abspath(__file__))
    files = [P03_STAGE + '.manifest.json', VSTAGE(r) + '.manifest.json', FP_REF, P03_SRC, P03_OBJ, P03_CMD] + list(FP(r)) + [VSRC(v) for v in BATCH[r]] + \
        [os.path.join('08_build/runs/tools', RID(r) + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'output.manifest')]
    json.dump(dict(plan=978, decision='D301', run=RID(r), stage=VSTAGE(r), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files}, tools={nm: sha(os.path.join(here, nm)) for nm in TOOLS},
                   limits='SPARC only, compile only; diagnosis: variants at probe paths (src/m4probe978/vNN), not the unit path; 07 unchanged; '
                          'a supported variant is only a text candidate; the S1 unit gates and judge of plan 978 with one compile line per variant',
                   summary=S), open(outp, 'w'), indent=1)
    print(json.dumps(dict(global_ok=S['global_ok'], control_ok=S['control_ok'], run_ok=run_ok, statuses=S['statuses'], supported=S['supported'],
                          diffs={v: (x.get('slave_word_diffs'), [(f['names'][0], f['bytes']) for f in x.get('functions', []) if f['bytes']], x.get('text_size'),
                                     (x.get('data') or {}).get('ok'), x.get('stderr_empty')) for v, x in U.items()}), indent=1))


def cmd_vdumps(r, outp):
    assert not os.path.exists(outp), outp
    out = []
    for v in BATCH[r]:
        out.append('#### %s' % v)
        out += dumps_text(os.path.join('08_build/runs', RID(r), 'out', v, DUMP))
    open(outp, 'w').write('\n'.join(out) + '\n')
    print(outp, len(out))


REC = '09_validation/reconstruction/m4-sparc-sccd-978-20261205.json'


def cmd_record(outp, dumps_d01, dumps_v01, c1, c2):
    """the plan 978 diagnosis record: the d01 equivalence and dump reading, the v01 dump reading and its two comparisons (the same bytes)."""
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    assert c1 != c2 and open(c1, 'rb').read() != b'' and open(c2, 'rb').read() == open(c1, 'rb').read(), (c1, c2)
    S = collections.OrderedDict()
    e = equiv_data('d01')
    S['d01'] = e
    S['d01_ok'] = e['d01_ok']
    S['dumps_read'] = {k: [p, sha(p), open(p).read().count('\n')] for k, p in (('d01', dumps_d01), ('v01', dumps_v01))}
    cs = json.load(open(c1))
    assert cs['run'] == RID('v01')
    s = cs['summary']
    S['v01'] = collections.OrderedDict(compare=[c1, sha(c1)], second=[c2, sha(c2)], global_ok=s['global_ok'], run_ok=all(s['run_checks'].values()),
                                       control_ok=s['control_ok'], supported=s['supported'],
                                       variants={v: dict(source=[u['source'], u['source_sha256']], status=u['status'], slave_word_diffs=u.get('slave_word_diffs'),
                                                         code_equal_p03=u.get('code_equal_p03'), object=u.get('object')) for v, u in s['variants'].items()})
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=978, decision='D301', runs=[RID('d01'), RID('v01')], summary=S, tools={nm: sha(os.path.join(here, nm)) for nm in TOOLS},
                   limits='SPARC only, compile only; diagnosis: the variants are at probe paths (src/m4probe978/vNN), not the unit path; 07 unchanged; '
                          'a supported variant is a text candidate, not an acceptance; compiler-internal reasons are read from the dumps only (no cc1 source read)'),
              open(outp, 'w'), indent=1)
    print(json.dumps(dict(d01_ok=S['d01_ok'], control_ok=S['v01']['control_ok'], supported=S['v01']['supported']), indent=1))


TOOLS = ('m4_sparc_sccd.py', 'm4_sparc_ckd.py', 'm4_sparc_sccm.py', 'm4_sparc_mdc.py', 'm5_sparc_vmunix.py', 'm3_sparc_wide.py', 'm5_sparc_vmkern.py',
         'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py', 'kr_run.py')


def main():
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == 'cmd' and a[1] == 'd01':
        cmd_cmd(a[1])
    elif len(a) == 2 and a[0] == 'equiv' and a[1] == 'd01':
        cmd_equiv(a[1])
    elif len(a) == 3 and a[0] == 'dumps' and a[1] == 'd01':
        cmd_dumps(a[1], a[2])
    elif len(a) == 2 and a[0] == 'stage' and a[1] in BATCH:
        cmd_vstage(a[1])
    elif len(a) == 2 and a[0] == 'cmd' and a[1] in BATCH:
        cmd_vcmd(a[1])
    elif len(a) == 3 and a[0] == 'compare' and a[1] in BATCH:
        cmd_compare(a[1], a[2])
    elif len(a) == 3 and a[0] == 'dumps' and a[1] in BATCH:
        cmd_vdumps(a[1], a[2])
    elif len(a) == 5 and a[0] == 'record':
        cmd_record(a[1], a[2], a[3], a[4], a[4].replace('-1.json', '-2.json'))
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
