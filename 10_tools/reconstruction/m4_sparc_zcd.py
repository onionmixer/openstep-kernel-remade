#!/usr/bin/env python3
"""m4_sparc_zcd.py -- plan 970 (D288): RTL diagnosis of the three differing _zslevel6intr words of the SPARC ZC probe (07 unchanged, compile only).
Step 1: run m4p970-d01 compiles the plan 969 p06 zs_common.c (stage m4p969-p06-stage, unchanged) once more with the GCC RTL dump flags inside
RUNIN stage/d01; the object must equal the p06 object in code (sections, bytes, relocations, defined symbols; debug information reported apart)
before the dumps are read; the dumps are read only inside ';; Function zslevel6intr' (plan 970.2).
Step 2: run m4p970-v01 compiles the control v00 (the p06 text unchanged) and the variants scratch/p970/iter/vNN/zs_common.c (each the p06 text
with one marker and at most 6 changed diff lines, all inside _zslevel6intr), staged at src/m4probe970/vNN/zs_common.c beside an unchanged copy
of m4p969-p06-stage, one RUNIN stage/vNN line each (with the dumps); judged with the plan 969 gates, data check and judge (L1 at the original
places, stderr 0 B); a supported variant is only a text candidate.
  python3 10_tools/reconstruction/m4_sparc_zcd.py cmd d01 | equiv d01 | dumps d01 OUT | stage v01 | cmd v01 | compare v01 OUT.json
  | dumps v01 OUT | compare v01 OUT.json | record OUT.json DUMPS_D01 DUMPS_V01 CMP_V01-1.json
"""
import sys, os, json, hashlib, collections, difflib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_ckd as CKD          # generic parts only: parse_dump, body, obj_view
import m4_sparc_zcm as ZCM          # the plan 969 unit facts, gates, data check, judge

P06_STAGE = '08_build/runs/tools/m4p969-p06-stage'
P06_STAGE_SHA = 'c393ccf884846bbd0b479a0f518953973fbb4ecc08c90d4e4cdeb0f560db358f'
P06_CMD = '08_build/runs/tools/m4p969-sparc-p06.cmd'
P06_CMD_SHA = '5d501a29fc5fb6f92e271c8d3d856a3cd293642693a09f70cd1ac082c40c50f7'
P06_OBJ = '08_build/runs/m4p969-sparc-p06/out/P969p06__Z1__zs_common.o'
P06_OBJ_SHA = 'cf04dcb92f725817580028c720593dd5017af16bd8305216ac077cb326c90132'
P06_SRC = 'scratch/p969/iter/p06/zs_common.c'
P06_SRC_SHA = '15c366ac62c9a8496d3479d1be745bed042f441f3e58f1e3451c4a516d009da2'
REL = 'src/bsd/dev/sparc/zs_common.c'
P06_OUT = 'stage/P969p06__Z1__zs_common.o'
DFLAGS = CKD.DFLAGS
PASSES = CKD.PASSES
RID = lambda d: 'm4p970-' + d
FUNC = 'zslevel6intr'
F_START, F_END = 'zslevel6intr()\n{\n', '\nvoid\nzsopinit(zs, ops)\n'    # the function's text in the p06 file: [F_START, F_END)


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m4_sparc_zcd.py) ----
def dump_line_z(comp, d, src_rel):
    """the p06 compile RUN line -> 'RUNIN stage/<d> ...': '@R/' before the -imacros file, the 11 -I directories and the -c source (src_rel, a
    path under the run's src/src), the dump flags before -g, output @R/stage/<d>/zs_common.o; every other word unchanged."""
    w = comp.split()
    assert w[0] == 'RUN' and w[1] == '/bin/cc' and w.count('-c') == 1 and w.count('-o') == 1 and w.count('-imacros') == 1 and w.count('-g') == 1
    assert w[w.index('-c') + 1] == 'src/' + REL and w[-2:] == ['-o', P06_OUT] and '-M' not in w
    assert not any(x.startswith('-d') and x != '-dynamic' for x in w) and src_rel.startswith('src/') and '..' not in src_rel.split('/')
    out, changed = ['RUNIN', 'stage/' + d], collections.Counter()
    for i, x in enumerate(w[1:], 1):
        prev = w[i - 1]
        if prev == '-imacros':
            assert x.startswith('src/'); x = '@R/' + x; changed['imacros'] += 1
        elif prev == '-c':
            x = '@R/src/' + src_rel; changed['c'] += 1
        elif prev == '-o':
            x = '@R/stage/%s/zs_common.o' % d; changed['o'] += 1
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


def function_text(dump, name=FUNC):
    """the part of an RTL dump from ';; Function <name>' up to the next ';; Function' (plan 970.2)."""
    L = dump.split('\n')
    s = [i for i, l in enumerate(L) if l.strip() == ';; Function ' + name]
    assert len(s) == 1, (name, len(s))
    e = [i for i in range(s[0] + 1, len(L)) if L[i].startswith(';; Function ')]
    return '\n'.join(L[s[0]:e[0] if e else len(L)])


def site(recs):
    """the records from the second call of zszread in the function (the IIR read) up to the first later record holding both (and:SI and
    (const_int 6) (the switch mask, plan 970.4), with the three records before the call; [(uid, kind, text)]; None if either is missing."""
    calls = [i for i, (u, k, x) in enumerate(recs) if 'zszread' in x and 'call' in x and k in ('call_insn', 'insn')]
    if len(calls) < 2:
        return None
    a = calls[1]
    ends = [i for i in range(a, len(recs)) if '(and:SI' in recs[i][2] and '(const_int 6)' in recs[i][2]]
    if not ends:
        return None
    return [(u, k, CKD.body(x)) for u, k, x in recs[max(0, a - 3):ends[0] + 1]]


def split_function(text):
    i = text.index(F_START)
    j = text.index(F_END, i)
    return text[:i], text[i:j], text[j:]


def variant_ok_z(base, text, v):
    """plan 970.2: v00 = the p06 text unchanged; otherwise exactly one marker line '/* plan 970 vNN */', 1-6 changed diff lines (+ and -,
    the marker not counted), and the text outside _zslevel6intr byte-identical to p06."""
    if v == 'v00':
        return text == base
    mk = '/* plan 970 %s */' % v
    if text.count(mk) != 1 or text.count('/* plan 970 ') != 1:
        return False
    try:
        b0, b1, b2 = split_function(base)
        t0, t1, t2 = split_function(text)
    except ValueError:
        return False
    if (b0, b2) != (t0, t2) or mk not in t1:
        return False
    tl = []
    for l in t1.split('\n'):                    # the marker and the blanks before it removed; a line holding only the marker dropped
        if mk in l:
            l = l.replace(mk, '').rstrip()
            if not l.strip():
                continue
        tl.append(l)
    d = [l for l in difflib.unified_diff(b1.split('\n'), tl, lineterm='', n=0) if l[:1] in '+-' and l[:3] not in ('+++', '---')]
    return 1 <= len(d) <= 6


# ---- file parts ----
def p06_check():
    assert sha(P06_STAGE + '.manifest.json') == P06_STAGE_SHA and sha(P06_CMD) == P06_CMD_SHA and sha(P06_OBJ) == P06_OBJ_SHA
    assert sha(P06_SRC) == P06_SRC_SHA == sha(os.path.join(P06_STAGE, REL))
    import m5_sparc_probe as P
    assert ZCM.stage_check('06') == P.walk(P06_STAGE)


def p06_compile_line():
    L = [l for l in open(P06_CMD).read().split('\n') if l.startswith('RUN ') and ' -M ' not in l]
    assert len(L) == 1 and L[0].endswith(' -o ' + P06_OUT)
    return L[0]


def cmd_cmd(d):
    assert d == 'd01'
    p06_check()
    line = dump_line_z(p06_compile_line(), d, REL)
    p = os.path.join('08_build/runs/tools', RID(d) + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 970 (D288): diagnosis (not 07): the plan 969 p06 zs_common.c compiled once more with RTL dump flags in stage/%s, from %s\n'
                % (d, P06_STAGE))
        f.write(line + '\nEXPECT %s/zs_common.o\n' % d)
    print(p, 1, 1)


def equiv_data(d):
    import macho_obj
    p06_check()
    rdir = os.path.join('08_build/runs', RID(d))
    o = os.path.join(rdir, 'out', d, 'zs_common.o')
    a, b = open(o, 'rb').read(), open(P06_OBJ, 'rb').read()
    oa, ob = macho_obj.parse(a), macho_obj.parse(b)
    va, sa = CKD.obj_view(oa, a)
    vb, sb = CKD.obj_view(ob, b)
    log = os.path.join(rdir, 'out', '_log')
    files = sorted(os.path.relpath(os.path.join(x, f), os.path.join(rdir, 'out')) for x, _, fs in os.walk(os.path.join(rdir, 'out')) for f in fs)
    dumps = [f for f in files if f.startswith(d + '/zs_common.c.')]
    return collections.OrderedDict(
        object=[o, sha(o)], header_equal=(oa['filetype'], oa['cputype']) == (ob['filetype'], ob['cputype']) == (1, 14), code_equal=va == vb,
        sections=[(s['name'], s['size'], len(s['relocs'])) for s in va['sections']], file_equal=a == b, stabs_equal=sa == sb,
        stabs_only_here=[x for x in sa if x not in sb][:20], stabs_only_p06=[x for x in sb if x not in sa][:20],
        status=open(os.path.join(log, 'status')).read().split('\n'), stderr=open(os.path.join(log, '00.err'), 'rb').read().decode('latin-1'),
        stdout_size=os.path.getsize(os.path.join(log, '00.out')),
        dumps={f[len(d + '/zs_common.c.'):]: [os.path.getsize(os.path.join(rdir, 'out', f)), sha(os.path.join(rdir, 'out', f))] for f in dumps},
        passes_present=[x for x in PASSES if d + '/zs_common.c.' + x in dumps],
        passes_missing=[x for x in PASSES if d + '/zs_common.c.' + x not in dumps],
        other_files=[f for f in files if f not in dumps and f != d + '/zs_common.o' and not f.startswith('_log/') and f != 'run.json'])


def cmd_equiv(d):
    print(json.dumps(equiv_data(d), indent=1))


def dumps_text(base):
    out = []
    for ps in PASSES:
        f = base + ps
        if not os.path.exists(f):
            out.append('== %s: missing' % ps); continue
        recs = CKD.parse_dump(function_text(open(f, encoding='latin-1').read()))
        w = site(recs)
        if w is None:
            out.append('== %s: site not found (%d records)' % (ps, len(recs))); continue
        out.append('== %s site: %d records, uids %s' % (ps, len(w), [u for u, k, x in w]))
        for u, k, x in w:
            out.append('   %4s %-9s %s' % (u, k, x[:400]))
    for ps in ('lreg', 'greg'):
        f = base + ps
        if not os.path.exists(f):
            continue
        L = function_text(open(f, encoding='latin-1').read()).split('\n')
        out.append('== %s register lines (zslevel6intr)' % ps)
        out += ['   ' + l for l in L if l.startswith('Register ') or l.startswith(';; Register dispositions') or (l[:1].isdigit() and ' in ' in l)]
    return out


def cmd_dumps(d, outp):
    assert not os.path.exists(outp), outp
    out = dumps_text(os.path.join('08_build/runs', RID(d), 'out', d, 'zs_common.c.'))
    open(outp, 'w').write('\n'.join(out) + '\n')
    print(outp, len(out))


# ---- step 2: the variant run v01 (plan 970.3/970.4) ----
BATCH = {'v01': ['v00', 'v01', 'v02', 'v03', 'v04', 'v05', 'v06', 'v07', 'v08']}
VSRC = lambda v: 'scratch/p970/iter/%s/zs_common.c' % v
VREL = lambda v: 'src/m4probe970/%s/zs_common.c' % v
VSTAGE = lambda r: '08_build/runs/tools/m4p970-%s-stage' % r
FP = lambda r: ('08_build/artifacts/m4p970/%s-tools-pre.txt' % r, '08_build/artifacts/m4p970/%s-tools-post.txt' % r)
FP_REF = '08_build/artifacts/m3p968/tools-post.txt'


def batch_lines(comp, r):
    runs = [dump_line_z(comp, v, VREL(v)) for v in BATCH[r]]
    exps = ['EXPECT %s/zs_common.o' % v for v in BATCH[r]]
    assert len(set(runs)) == len(runs) == len(exps) == len(BATCH[r])
    return runs, exps


def vstage_check(r):
    import m5_sparc_probe as P
    p06_check()
    bw = P.walk(P06_STAGE)
    w = P.walk(VSTAGE(r))
    m = json.load(open(VSTAGE(r) + '.manifest.json'))
    add = {VREL(v): sha(VSRC(v)) for v in BATCH[r]}
    assert {k: h for k, h in w.items() if k not in add} == bw and all(w[k] == h for k, h in add.items()) and len(w) == len(bw) + len(add)
    assert m == dict(plan=970, run=RID(r), base=P06_STAGE, base_manifest_sha256=P06_STAGE_SHA, stage=VSTAGE(r), added=add,
                     sources={VREL(v): VSRC(v) for v in BATCH[r]})
    base = open(P06_SRC).read()
    assert all(variant_ok_z(base, open(VSRC(v)).read(), v) for v in BATCH[r])
    return w


def cmd_vstage(r):
    import shutil
    p06_check()
    st = VSTAGE(r)
    assert not os.path.exists(st), st
    base = open(P06_SRC).read()
    for v in BATCH[r]:
        assert variant_ok_z(base, open(VSRC(v)).read(), v), v
    shutil.copytree(P06_STAGE, st, symlinks=False)
    for v in BATCH[r]:
        d = os.path.join(st, VREL(v))
        assert not os.path.exists(d)
        os.makedirs(os.path.dirname(d))
        shutil.copyfile(VSRC(v), d)
        os.chmod(d, 0o644)
    json.dump(dict(plan=970, run=RID(r), base=P06_STAGE, base_manifest_sha256=P06_STAGE_SHA, stage=st, added={VREL(v): sha(VSRC(v)) for v in BATCH[r]},
                   sources={VREL(v): VSRC(v) for v in BATCH[r]}), open(st + '.manifest.json', 'w'), indent=1)
    w = vstage_check(r)
    print('stage', st, len(w), 'added', len(BATCH[r]))


def cmd_vcmd(r):
    vstage_check(r)
    runs, exps = batch_lines(p06_compile_line(), r)
    p = os.path.join('08_build/runs/tools', RID(r) + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 970 (D288): diagnosis (not 07): the control v00 (p06 unchanged) and the zslevel6intr variants %s (scratch/p970/iter), '
                'each with RTL dump flags in stage/<variant>, from %s\n' % (','.join(BATCH[r][1:]), VSTAGE(r)))
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def word_diffs(O, d, ob):
    """the __text word offsets (bytes) that differ from the original at FUNCS[0] and are not relocation sites (diagnostic)."""
    s = [x for x in ob['sections'] if x['sectname'] == '__text'][0]
    rel = {r['address'] for r in s['relocs']}
    a0 = ZCM.FUNCS[0][1]
    return [k for k in range(0, s['size'], 4) if k not in rel and d[s['offset'] + k:s['offset'] + k + 4] != O.img.read(a0 + k, 4)]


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
    ook, data_defs, strings, orig_data = ZCM.original_facts(O)
    S['original_ok'] = ook
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'stage_ok', 'fingerprints_ok', 'original_ok'))
    orig_names = {y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT'}
    image_names = {y['name'] for y in O.img.o['symbols'] if not y['stab']}
    runs, exps = batch_lines(p06_compile_line(), r)
    rdir, base, status, chk = run_checks(r, runs, exps)
    S['run_checks'] = chk
    run_ok = all(chk.values())
    p06d = open(P06_OBJ, 'rb').read()
    p06v = CKD.obj_view(macho_obj.parse(p06d), p06d)[0]
    U = collections.OrderedDict()
    for j, v in enumerate(BATCH[r]):
        u = collections.OrderedDict(source=VSRC(v), source_sha256=sha(VSRC(v)), index=j, status_line=status[j] if j < len(status) else None)
        p = os.path.join(base, v, 'zs_common.o')
        errb = open(os.path.join(base, '_log', '%02d.err' % j), 'rb').read()
        u['stderr'] = errb.decode('latin1')[:3000]
        compiled = j < len(status) and status[j][1] == '0' and os.path.isfile(p)
        if compiled:
            d = open(p, 'rb').read()
            ob = macho_obj.parse(d)
            u['object'] = [p, sha(p)]
            u['code_equal_p06'] = CKD.obj_view(ob, d)[0] == p06v
            syms = obj_symbols(ob)
            g = ZCM.gates(ob, syms, orig_names, data_defs, image_names)
            u['gates'] = g
            places = {k: int(x, 16) for k, x in ZCM.want_places().items()}
            c = O.mod.compare(O.img, p, places, None, {'__TEXT,__text'})
            u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
            u['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
            u['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], image_range=f['image_range'], verdict=f['verdict'],
                                   bytes=f['byte_differences'], refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified']),
                                   diff_offsets=f['diff_offsets'][:16]) for f in c['functions']]
            u['text_size'] = [s['size'] for s in ob['sections'] if s['sectname'] == '__text']
            u['word_diffs'] = word_diffs(O, d, ob) if u['text_size'] == [sum(s for n, a, s in ZCM.FUNCS)] else None
            ds = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__DATA', '__data')]
            l1d = (c.get('sections') or {}).get('__DATA,__data')
            u['data'] = ZCM.data_check_z(d[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if ds else None, ds[0]['relocs'] if ds else [],
                                         orig_data, strings, l1d)
            u['stderr_empty'] = errb == b''
            u.update(ZCM.judge(run_ok, True, True, g, u['l1'], u['placements'], u['functions'], S['global_ok'], u['data']['ok'], u['stderr_empty']))
        else:
            u.update(ZCM.judge(run_ok, True, False, None, None, None, None, S['global_ok'], False, None))
        U[v] = u
    S['variants'] = U
    S['control_ok'] = U['v00'].get('code_equal_p06') is True
    S['statuses'] = {v: x['status'] for v, x in U.items()}
    S['supported'] = [v for v, x in U.items() if x['supported']]
    here = os.path.dirname(os.path.abspath(__file__))
    files = [P06_STAGE + '.manifest.json', VSTAGE(r) + '.manifest.json', FP_REF, P06_SRC, P06_OBJ, P06_CMD] + list(FP(r)) + [VSRC(v) for v in BATCH[r]] + \
        [os.path.join('08_build/runs/tools', RID(r) + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'output.manifest')]
    json.dump(dict(plan=970, decision='D288', run=RID(r), stage=VSTAGE(r), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={nm: sha(os.path.join(here, nm)) for nm in TOOLS},
                   limits='SPARC only, compile only; diagnosis: variants at probe paths (src/m4probe970/vNN), not the unit path; 07 unchanged; '
                          'a supported variant is only a text candidate',
                   summary=S), open(outp, 'w'), indent=1)
    print(json.dumps(dict(global_ok=S['global_ok'], run_ok=run_ok, control_ok=S['control_ok'], statuses=S['statuses'], supported=S['supported'],
                          diffs={v: (x.get('word_diffs'), [(f['names'][0], f['bytes']) for f in x.get('functions', []) if f['bytes']], x.get('text_size'),
                                     (x.get('data') or {}).get('ok')) for v, x in U.items()}), indent=1))


TOOLS = ('m4_sparc_zcd.py', 'm4_sparc_ckd.py', 'm4_sparc_zcm.py', 'm4_sparc_edm.py', 'm4_sparc_icm.py', 'm4_sparc_mdc.py', 'm5_sparc_vmunix.py',
         'm3_sparc_wide.py', 'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')


def cmd_vdumps(r, outp):
    assert not os.path.exists(outp), outp
    out = []
    for v in BATCH[r]:
        out.append('#### %s' % v)
        out += dumps_text(os.path.join('08_build/runs', RID(r), 'out', v, 'zs_common.c.'))
    open(outp, 'w').write('\n'.join(out) + '\n')
    print(outp, len(out))


REC = '09_validation/reconstruction/m4-sparc-zcd-970-20261204.json'


def cmd_record(outp, dumps_d01, dumps_v01, c1, c2):
    """the plan 970 record: the d01 equivalence and dump reading, the v01 dump reading and its two comparisons (the same bytes)."""
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    S = collections.OrderedDict()
    e = equiv_data('d01')
    S['d01'] = e
    S['d01_ok'] = (e['header_equal'] is True and e['code_equal'] is True and e['passes_missing'] == [] and e['status'] == ['00 0', ''] and e['stderr'] == ''
                   and e['other_files'] == []
                   and [x[0] for x in e['stabs_only_here']] == ['/ndrv/openstep-kernel-remade/08_build/runs/m4p970-d01/' + os.path.join('src', REL)]
                   and [x[0] for x in e['stabs_only_p06']] == [os.path.join('src', REL)])
    S['dumps_read'] = {k: [p, sha(p), open(p).read().count('\n')] for k, p in (('d01', dumps_d01), ('v01', dumps_v01))}
    assert open(c1, 'rb').read() != b'' and open(c2, 'rb').read() == open(c1, 'rb').read(), (c1, c2)
    cs = json.load(open(c1))
    assert cs['run'] == RID('v01')
    s = cs['summary']
    S['v01'] = collections.OrderedDict(compare=[c1, sha(c1)], second=[c2, sha(c2)], global_ok=s['global_ok'], run_ok=all(s['run_checks'].values()),
                                       control_ok=s['control_ok'], supported=s['supported'],
                                       variants={v: dict(source=[u['source'], u['source_sha256']], status=u['status'], word_diffs=u.get('word_diffs'),
                                                         code_equal_p06=u.get('code_equal_p06'), object=u.get('object')) for v, u in s['variants'].items()})
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=970, decision='D288', runs=[RID('d01'), RID('v01')], summary=S, tools={nm: sha(os.path.join(here, nm)) for nm in TOOLS + ('kr_run.py',)},
                   limits='SPARC only, compile only; diagnosis: the variants are at probe paths (src/m4probe970/vNN), not the unit path; 07 unchanged; '
                          'a supported variant is a text candidate, not an acceptance; compiler-internal reasons are read from the dumps only (no cc1 source read)'),
              open(outp, 'w'), indent=1)
    print(json.dumps(dict(d01_ok=S['d01_ok'], control_ok=S['v01']['control_ok'], supported=S['v01']['supported']), indent=1))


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
