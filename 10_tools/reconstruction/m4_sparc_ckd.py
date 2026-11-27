#!/usr/bin/env python3
"""m4_sparc_ckd.py -- plan 951 (D265): in_cksum diagnosis for SPARC (07 unchanged, compile only).
Step 1: run m4p951-d01 compiles the plan 949 p07 in_cksum.c (stage m4p949-p07-stage, unchanged) once more with GCC RTL dump flags, inside
RUNIN stage/d01 so that the dumps (<base>.c.<pass>) land beside the object; the object must equal the p07 object in its sections, defined
symbols and relocations (debug information reported apart) before the dumps are read.
Step 2: run m4p951-v01 compiles the variants scratch/p951/iter/vNN/in_cksum.c (each the p07 text with one marked change), staged as new
files src/m4probe951/vNN/in_cksum.c beside an unchanged copy of m4p949-p07-stage, one RUNIN stage/vNN line each (with the dumps);
each object is judged with the plan 949 gates and l1_sparc at the original places; a supported variant is only a text candidate.
  python3 10_tools/reconstruction/m4_sparc_ckd.py cmd d01 | equiv d01 | dumps d01 OUT | stage RUN | cmd RUN | compare RUN OUT.json
  | record OUT.json DUMPS_OUT CMP_V01-1.json CMP_V02-1.json
"""
import sys, os, json, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

P07_STAGE = '08_build/runs/tools/m4p949-p07-stage'
P07_STAGE_SHA = '420329647bcbb9eb6f57e5aae96723ebb198cbc2c28069816307b83dc356e88c'
P07_CMD = '08_build/runs/tools/m4p949-sparc-p07.cmd'
P07_CMD_SHA = '21ff327020eaee9e706881a61c0683c86af476277ed74f2946031deba5f6a96c'
P07_OBJ = '08_build/runs/m4p949-sparc-p07/out/P949p07__L2_177__in_cksum.o'
P07_OBJ_SHA = '4f761b322d8a8d288067586c4d25d9a0bebe5e6998da481530286ab5bd561a43'
P07_SRC = 'scratch/p949/iter/p07/in_cksum.c'
P07_SRC_SHA = 'c7507597a1bd134ba6413fcb6293988f2db8c31f1e0d5cbe62af166e17460ed4'
REL = 'src/machdep/i386/in_cksum.c'
P07_OUT = 'stage/P949p07__L2_177__in_cksum.o'
DFLAGS = ['-dr', '-dj', '-ds', '-dL', '-dt', '-df', '-dc', '-dS', '-dl', '-dg', '-dR', '-dJ', '-dd']
PASSES = ['rtl', 'jump', 'cse', 'loop', 'cse2', 'flow', 'combine', 'sched', 'lreg', 'greg', 'sched2', 'jump2', 'dbr']   # the compiler pass order
RID = lambda d: 'm4p951-' + d


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m4_sparc_ckd.py) ----
def dump_line(comp, d, src_rel):
    """the p07 compile RUN line -> 'RUNIN stage/<d> ...': '@R/' before the -imacros file, the -I directories and the -c source (src_rel, a path
    under the run's src/src), the dump flags before -g, output @R/stage/<d>/in_cksum.o; every other word unchanged."""
    w = comp.split()
    assert w[0] == 'RUN' and w[1] == '/bin/cc' and w.count('-c') == 1 and w.count('-o') == 1 and w.count('-imacros') == 1 and w.count('-g') == 1
    assert w[w.index('-c') + 1] == 'src/' + REL and w[w.index('-o') + 1] == P07_OUT and w[-2:] == ['-o', P07_OUT]
    assert not any(x.startswith('-d') for x in w) and src_rel.startswith('src/') and '..' not in src_rel.split('/')
    out, changed = ['RUNIN', 'stage/' + d], collections.Counter()
    for i, x in enumerate(w[1:], 1):
        prev = w[i - 1]
        if prev == '-imacros':
            assert x.startswith('src/'); x = '@R/' + x; changed['imacros'] += 1
        elif prev == '-c':
            x = '@R/src/' + src_rel; changed['c'] += 1
        elif prev == '-o':
            x = '@R/stage/%s/in_cksum.o' % d; changed['o'] += 1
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


def reloc_key(r, names, sect_names):
    if r['scattered']:
        return ('S', r['address'], r['type'], r['pcrel'], r['length'], r.get('value'))
    tgt = names[r['symbolnum']] if r['extern'] else ('sect', sect_names.get(r['symbolnum'], r['symbolnum']))
    return ('N', r['address'], r['type'], r['pcrel'], r['length'], r['extern'], tgt)


def obj_view(ob, data):
    """code-relevant view of an object: sections (name, size, align, flags, bytes, relocations) and defined/undefined non-debug symbols."""
    names = {y['index']: y['name'] for y in ob['symbols']}
    sect_names = {i + 1: (s['segname'], s['sectname']) for i, s in enumerate(ob['sections'])}
    secs = []
    for s in ob['sections']:
        b = data[s['offset']:s['offset'] + s['size']] if s.get('offset') else b''
        secs.append(dict(name=(s['segname'], s['sectname']), size=s['size'], addr=s['addr'], align=s.get('align'), flags=s.get('flags'),
                         bytes=hashlib.sha256(b).hexdigest(), relocs=[reloc_key(r, names, sect_names) for r in s['relocs']]))
    syms = sorted((y['name'], y['type'], y['sect'], y['value'], y['desc'], y['kind']) for y in ob['symbols'] if not y['stab'])
    stabs = sorted((y['name'], y['type'], y['sect'], y['desc']) for y in ob['symbols'] if y['stab'])
    return dict(sections=secs, symbols=syms), stabs


def parse_dump(text):
    """an RTL dump -> [(uid, kind, one-line text)] for every top-level insn record (lines starting with '(' at column 0), in file order."""
    recs, cur = [], None
    for line in text.split('\n'):
        if line.startswith('(') and not line.startswith('(nil'):
            if cur:
                recs.append(cur)
            head = line[1:].split()
            cur = [int(head[1]) if len(head) > 1 and head[1].isdigit() else None, head[0], [line.strip()]]
        elif cur is not None and line.strip() and not line.startswith(';'):
            cur[2].append(line.strip())
        elif not line.strip() and cur is not None:
            recs.append(cur); cur = None
    if cur:
        recs.append(cur)
    return [(u, k, ' '.join(x)) for u, k, x in recs]


def body(rec_text):
    """the pattern part of a one-line insn record: from the third number on, without the trailing notes."""
    w = rec_text.split(' ', 4)
    return w[4] if len(w) > 4 else rec_text


def window(recs, uids):
    """the records of the given uids in file order (insn, call_insn, jump_insn only)."""
    return [(u, k, body(x)) for u, k, x in recs if u in uids and k in ('insn', 'call_insn', 'jump_insn')]


# ---- file parts ----
def p07_check():
    assert sha(P07_STAGE + '.manifest.json') == P07_STAGE_SHA and sha(P07_CMD) == P07_CMD_SHA and sha(P07_OBJ) == P07_OBJ_SHA
    assert sha(P07_SRC) == P07_SRC_SHA == sha(os.path.join(P07_STAGE, REL))
    import m5_sparc_probe as P
    import m4_sparc_mdb as MDB
    assert MDB.stage_check('07') == P.walk(P07_STAGE)


def p07_compile_line():
    L = [l for l in open(P07_CMD).read().split('\n') if l.startswith('RUN ')]
    assert len(L) == 10 and L[5].endswith(' -o ' + P07_OUT)
    return L[5]


def cmd_cmd(d):
    assert d == 'd01'
    p07_check()
    line = dump_line(p07_compile_line(), d, REL)
    p = os.path.join('08_build/runs/tools', RID(d) + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 951 (D265): diagnosis (not 07): the plan 949 p07 in_cksum.c compiled once more with RTL dump flags in stage/%s, from %s\n' % (d, P07_STAGE))
        f.write(line + '\nEXPECT %s/in_cksum.o\n' % d)
    print(p, 1, 1)


def cmd_equiv(d):
    print(json.dumps(equiv_data(d), indent=1))


def equiv_data(d):
    import macho_obj
    p07_check()
    rdir = os.path.join('08_build/runs', RID(d))
    o = os.path.join(rdir, 'out', d, 'in_cksum.o')
    a, b = open(o, 'rb').read(), open(P07_OBJ, 'rb').read()
    va, sa = obj_view(macho_obj.parse(a), a)
    vb, sb = obj_view(macho_obj.parse(b), b)
    log = os.path.join(rdir, 'out', '_log')
    files = sorted(os.path.relpath(os.path.join(x, f), os.path.join(rdir, 'out')) for x, _, fs in os.walk(os.path.join(rdir, 'out')) for f in fs)
    dumps = [f for f in files if f.startswith(d + '/in_cksum.c.')]
    S = collections.OrderedDict(object=[o, sha(o)], code_equal=va == vb, sections=[(s['name'], s['size'], len(s['relocs'])) for s in va['sections']],
                                file_equal=a == b, stabs_equal=sa == sb, stabs_only_here=[x for x in sa if x not in sb][:20], stabs_only_p07=[x for x in sb if x not in sa][:20],
                                status=open(os.path.join(log, 'status')).read().split('\n'), stderr=open(os.path.join(log, '00.err'), 'rb').read().decode('latin-1'),
                                stdout_size=os.path.getsize(os.path.join(log, '00.out')),
                                dumps={f[len(d + '/in_cksum.c.'):]: [os.path.getsize(os.path.join(rdir, 'out', f)), sha(os.path.join(rdir, 'out', f))] for f in dumps},
                                passes_present=[x for x in PASSES if d + '/in_cksum.c.' + x in dumps],
                                passes_missing=[x for x in PASSES if d + '/in_cksum.c.' + x not in dumps],
                                other_files=[f for f in files if f not in dumps and f != d + '/in_cksum.o' and not f.startswith('_log/') and f != 'run.json'])
    return S


SITE_A = (108, 125)        # aligned branch: from its test jump to w += n (the plan 951 d01 .rtl insn numbers)
SITE_B = (148, 195)        # odd branch: from mlen-- to the mlen & 1 test


def cmd_dumps(d, outp):
    assert not os.path.exists(outp), outp
    base = os.path.join('08_build/runs', RID(d), 'out', d, 'in_cksum.c.')
    out = []
    for ps in PASSES:
        f = base + ps
        if not os.path.exists(f):
            out.append('== %s: missing' % ps); continue
        recs = parse_dump(open(f, encoding='latin-1').read())
        for name, (lo, hi) in (('A', SITE_A), ('B', SITE_B)):
            w = window(recs, set(range(lo, hi + 1)))
            out.append('== %s site %s: %d insns, order %s' % (ps, name, len(w), [u for u, k, x in w]))
            for u, k, x in w:
                out.append('   %4d %-9s %s' % (u, k, x[:220]))
    for ps in ('lreg', 'greg'):
        f = base + ps
        L = open(f, encoding='latin-1').read().split('\n')
        out.append('== %s register lines' % ps)
        out += ['   ' + l for l in L if l.startswith('Register ') or l.startswith(';; Register dispositions') or (l[:1].isdigit() and ' in ' in l)]
    open(outp, 'w').write('\n'.join(out) + '\n')
    print(outp, len(out))


# ---- step 2: the variant runs ----
BATCH = {'v01': ['v01', 'v02', 'v03', 'v04', 'v05', 'v06', 'v07', 'v08'], 'v02': ['v09', 'v10', 'v11', 'v12']}
LIMIT = {'v01': 9, 'v02': 16}     # changed diff lines allowed: one site (v01), the two sites paired after the v01 results (v02)
VSRC = lambda v: 'scratch/p951/iter/%s/in_cksum.c' % v
VREL = lambda v: 'src/m4probe951/%s/in_cksum.c' % v
VSTAGE = lambda r: '08_build/runs/tools/m4p951-%s-stage' % r
FP_REF = '08_build/artifacts/m3p950/tools-post.txt'
FP = lambda r: ('08_build/artifacts/m4p951/%s-tools-pre.txt' % r, '08_build/artifacts/m4p951/%s-tools-post.txt' % r)
MARK = lambda v: '/* plan 951 %s */' % v


def variant_ok(base, text, v, limit=9):
    """a variant = the p07 text with its marker once and at most `limit` changed diff lines."""
    import difflib
    d = [l for l in difflib.unified_diff(base.split('\n'), text.split('\n'), lineterm='', n=0) if l[:1] in '+-' and l[:3] not in ('+++', '---')]
    return text.count(MARK(v)) == 1 and text.count('/* plan 951 ') == 1 and 0 < len(d) <= limit and text != base


def batch_lines(comp, r):
    runs = [dump_line(comp, v, VREL(v)) for v in BATCH[r]]
    exps = ['EXPECT %s/in_cksum.o' % v for v in BATCH[r]]
    assert len(set(runs)) == len(runs) == len(exps)
    return runs, exps


def vstage_check(r):
    import m5_sparc_probe as P
    p07_check()
    bw = P.walk(P07_STAGE)
    w = P.walk(VSTAGE(r))
    m = json.load(open(VSTAGE(r) + '.manifest.json'))
    add = {VREL(v): sha(VSRC(v)) for v in BATCH[r]}
    assert {k: h for k, h in w.items() if k not in add} == bw and all(w[k] == h for k, h in add.items()) and len(w) == len(bw) + len(add)
    assert m == dict(plan=951, run=RID(r), base=P07_STAGE, base_manifest_sha256=P07_STAGE_SHA, stage=VSTAGE(r), added=add, sources={VREL(v): VSRC(v) for v in BATCH[r]})
    base = open(P07_SRC).read()
    assert all(variant_ok(base, open(VSRC(v)).read(), v, LIMIT[r]) for v in BATCH[r])
    return w


def cmd_vstage(r):
    import shutil
    p07_check()
    st = VSTAGE(r)
    assert not os.path.exists(st), st
    base = open(P07_SRC).read()
    for v in BATCH[r]:
        assert variant_ok(base, open(VSRC(v)).read(), v, LIMIT[r]), v
    shutil.copytree(P07_STAGE, st, symlinks=False)
    for v in BATCH[r]:
        d = os.path.join(st, VREL(v))
        assert not os.path.exists(d)
        os.makedirs(os.path.dirname(d))
        shutil.copyfile(VSRC(v), d)
        os.chmod(d, 0o644)
    json.dump(dict(plan=951, run=RID(r), base=P07_STAGE, base_manifest_sha256=P07_STAGE_SHA, stage=st, added={VREL(v): sha(VSRC(v)) for v in BATCH[r]},
                   sources={VREL(v): VSRC(v) for v in BATCH[r]}), open(st + '.manifest.json', 'w'), indent=1)
    w = vstage_check(r)
    print('stage', st, len(w), 'added', len(BATCH[r]))


def cmd_vcmd(r):
    vstage_check(r)
    runs, exps = batch_lines(p07_compile_line(), r)
    p = os.path.join('08_build/runs/tools', RID(r) + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 951 (D265): diagnosis (not 07): in_cksum variants %s (scratch/p951/iter), each with RTL dump flags in stage/<variant>, from %s\n'
                % (','.join(BATCH[r]), VSTAGE(r)))
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def word_diffs(O, obj_path, a0):
    """diagnostic: indices of __text words that differ from the original and are not relocation sites."""
    import struct, macho_obj
    d = open(obj_path, 'rb').read()
    ob = macho_obj.parse(d)
    s = [x for x in ob['sections'] if x['sectname'] == '__text'][0]
    rel = {r['address'] for r in s['relocs']}
    out = []
    for k in range(0, s['size'], 4):
        if k not in rel and d[s['offset'] + k:s['offset'] + k + 4] != O.img.read(a0 + k, 4):
            out.append(k // 4)
    return out


def cmd_compare(r, outp):
    import macho_obj
    import m5_sparc_probe as P
    import m5_sparc_vmunix as V
    import m4_sparc_mdb as MDB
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
    funcs = [f for u, k, f in MDB.UNITS if u == 'in_cksum'][0]
    S['original_ok'] = all(O.single(nm) == a and O.extent(a) == s for nm, a, s in funcs)
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'stage_ok', 'fingerprints_ok', 'original_ok'))
    runs, exps = batch_lines(p07_compile_line(), r)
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
    S['run_checks'] = chk
    run_ok = all(chk.values())
    orig_names = {y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT'}
    U = collections.OrderedDict()
    for j, v in enumerate(BATCH[r]):
        u = collections.OrderedDict(source=VSRC(v), source_sha256=sha(VSRC(v)), index=j, status_line=status[j] if j < len(status) else None)
        p = os.path.join(base, v, 'in_cksum.o')
        u['stderr'] = open(os.path.join(base, '_log', '%02d.err' % j), 'rb').read().decode('latin1')[:2000]
        compiled = j < len(status) and status[j][1] == '0' and os.path.isfile(p)
        if compiled:
            ob = macho_obj.parse(open(p, 'rb').read())
            u['object'] = [p, sha(p)]
            syms = obj_symbols(ob)
            g = MDB.gates(ob, syms, funcs, MDB.DATA['in_cksum'], MDB.LOCAL['in_cksum'], orig_names)
            u['gates'] = g
            c = O.mod.compare(O.img, p, {'__TEXT,__text': funcs[0][1], '__DATA,__data': MDB.DATA['in_cksum'][0]}, None, {'__TEXT,__text'})
            u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
            u['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
            u['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], image_range=f['image_range'], verdict=f['verdict'],
                                   bytes=f['byte_differences'], refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified'])) for f in c['functions']]
            u['text_size'] = [s['size'] for s in ob['sections'] if s['sectname'] == '__text']
            u['word_diffs'] = word_diffs(O, p, funcs[0][1]) if u['text_size'] == [408] else None
            u.update(MDB.judge(run_ok, True, True, g, u['l1'], u['placements'], u['functions'], funcs, MDB.DATA['in_cksum'], S['global_ok']))
        else:
            u.update(MDB.judge(run_ok, True, False, None, None, None, None, funcs, MDB.DATA['in_cksum'], S['global_ok']))
        U[v] = u
    S['variants'] = U
    S['statuses'] = {v: x['status'] for v, x in U.items()}
    S['supported'] = [v for v, x in U.items() if x['supported']]
    here = os.path.dirname(os.path.abspath(__file__))
    files = [P07_STAGE + '.manifest.json', VSTAGE(r) + '.manifest.json', FP_REF, P07_SRC] + list(FP(r)) + [VSRC(v) for v in BATCH[r]] + \
        [os.path.join('08_build/runs/tools', RID(r) + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'output.manifest')]
    json.dump(dict(plan=951, decision='D265', run=RID(r), stage=VSTAGE(r), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={nm: sha(os.path.join(here, nm)) for nm in ('m4_sparc_ckd.py', 'm4_sparc_mdb.py', 'm4_sparc_mdc.py', 'm5_sparc_vmunix.py', 'm5_sparc_vmkern.py',
                                                                    'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only; diagnosis: variants at probe paths (not the unit path), 07 unchanged; a supported variant is only a text candidate',
                   summary=S), open(outp, 'w'), indent=1)
    print(json.dumps(dict(global_ok=S['global_ok'], run_ok=run_ok, statuses=S['statuses'], supported=S['supported'],
                          diffs={v: (x.get('word_diffs'), [f['bytes'] for f in x.get('functions', [])], x.get('text_size')) for v, x in U.items()}), indent=1))


REC = '09_validation/reconstruction/m4-sparc-ckd-951-20261127.json'


def cmd_record(outp, dumps_out, cmp1, cmp2):
    """the plan 951 record: the d01 equivalence and dump files, the dump-reading output, and the two variant comparisons (each = its second run)."""
    import macho_obj
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    S = collections.OrderedDict()
    e = equiv_data('d01')
    S['d01'] = e
    S['d01_ok'] = (e['code_equal'] is True and e['passes_missing'] == [] and e['status'] == ['00 0', ''] and e['stderr'] == '' and e['other_files'] == []
                   and [x[0] for x in e['stabs_only_here']] == ['/ndrv/openstep-kernel-remade/08_build/runs/m4p951-d01/' + os.path.join('src', REL)]
                   and [x[0] for x in e['stabs_only_p07']] == [os.path.join('src', REL)])
    S['dumps_read'] = [dumps_out, sha(dumps_out), open(dumps_out).read().count('\n')]
    for r, (c1, c2) in (('v01', cmp1), ('v02', cmp2)):
        assert open(c1, 'rb').read() != b'' and json.load(open(c1))['run'] == RID(r) and open(c2, 'rb').read() == open(c1, 'rb').read(), (c1, c2)
        cs = json.load(open(c1))['summary']
        S[r] = collections.OrderedDict(compare=[c1, sha(c1)], second=[c2, sha(c2)], global_ok=cs['global_ok'], run_ok=all(cs['run_checks'].values()),
                                       variants={v: dict(source=[u['source'], u['source_sha256']], status=u['status'], word_diffs=u.get('word_diffs'),
                                                         bytes=[f['bytes'] for f in u.get('functions', [])], object=u.get('object')) for v, u in cs['variants'].items()})
    sup = [v for r in ('v01', 'v02') for v, u in S[r]['variants'].items() if u['status'] == 'supported']
    S['supported'] = sup
    texts = {}
    for r in ('v01', 'v02'):
        for v, u in S[r]['variants'].items():
            if v in sup:
                d = open(u['object'][0], 'rb').read()
                ob = macho_obj.parse(d)
                texts[v] = obj_view(ob, d)[0]
    S['supported_same_code'] = len(set(json.dumps(x, sort_keys=True) for x in texts.values())) == 1 if texts else None
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=951, decision='D265', runs=[RID('d01'), RID('v01'), RID('v02')], summary=S,
                   tools={nm: sha(os.path.join(here, nm)) for nm in ('m4_sparc_ckd.py', 'm4_sparc_mdb.py', 'm4_sparc_mdc.py', 'm5_sparc_vmunix.py', 'm5_sparc_vmkern.py',
                                                                    'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py', 'kr_run.py')},
                   limits='SPARC only, compile only; diagnosis: the variants are at probe paths (src/m4probe951/vNN), not the unit path; 07 unchanged; '
                          'a supported variant is a text candidate, not an acceptance; compiler-internal reasons are not established (no sched.c/reorg.c read)'),
              open(outp, 'w'), indent=1)
    print(json.dumps(dict(d01_ok=S['d01_ok'], supported=sup, supported_same_code=S['supported_same_code']), indent=1))


def main():
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == 'cmd' and a[1] == 'd01':
        cmd_cmd(a[1])
    elif len(a) == 2 and a[0] == 'equiv':
        cmd_equiv(a[1])
    elif len(a) == 5 and a[0] == 'record':
        cmd_record(a[1], a[2], (a[3], a[3].replace('-1.json', '-2.json')), (a[4], a[4].replace('-1.json', '-2.json')))
    elif len(a) == 3 and a[0] == 'dumps':
        cmd_dumps(a[1], a[2])
    elif len(a) == 2 and a[0] == 'stage' and a[1] in BATCH:
        cmd_vstage(a[1])
    elif len(a) == 2 and a[0] == 'cmd' and a[1] in BATCH:
        cmd_vcmd(a[1])
    elif len(a) == 3 and a[0] == 'compare' and a[1] in BATCH:
        cmd_compare(a[1], a[2])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
