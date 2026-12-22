#!/usr/bin/env python3
"""m6_sparc_g2p.py -- plan 1054 (SPARC-M6-4, D392): SPARC probe of the five libDriver rows after the lock classes (sparc-417..421).
The 07 texts Kernel/{generalFuncsPrivate,IOBufDevice,IONetwork,IONetbufQueue,devswAndVfssw}.m and the five driverkit headers they need
(the 07 files the x86 run s6l4-g2ba used, byte for byte) are staged on a copy of m3p1052-stage and compiled with the x86 form of each
(-arch sparc; level by iteration: 01 -O2 as D390, 02 the x86 level -O3; 03 and 04 -O3 with the
returns of the four IONetwork callbacks written as if/else and as ?:; 05 -O3 with the test inverted, `if (!device) return -1;` first; probe texts made
here), each with a -M line.  x86-* compiles the 07 text and the form of 05 for x86 and compares the objects with the accepted one of s6l4-g2ba.  Nothing in 07 is changed.  SPARC only, compile only.
  python3 10_tools/reconstruction/m6_sparc_g2p.py stage NN | cmd NN | compare NN RECORD.json | x86-stage | x86-cmd | x86-compare RECORD.json
"""
import sys, os, json, collections, shutil, csv, hashlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m6_sparc_lkp as K

ROOT, R, sha, rb, it, run_lines = K.ROOT, K.R, K.sha, K.rb, K.it, K.run_lines
BASE = R + 'tools/m3p1052-stage'
BASE_SHA = '112116c64e42fb1db48326eda47c8ea7db7efcba9d7a9d7ce633270e9dfe2849'
X86_IN = (R + 's6l4-g2ba/input.expected', '801efe8fe1ddefaadb4681d1075d5a288f3e2fb81f00b50194dc141400f5ee1c')
ROWS = ('06_reconstruction/sparc-objects.tsv', '7aa8214b7a0a25bf64b5b9932215566210ef8dac76b04fc206b6dfc94703ed61')
TSV, RUNIN = K.TSV, K.RUNIN
LEVEL = {'01': '-O2', '02': '-O3', '03': '-O3', '04': '-O3', '05': '-O3'}
FORM = {'03': 'else', '04': 'cond', '05': 'neg'}
X86_FORMS = ('neg',)
NET = 'src/driverkit/libDriver/Kernel/IONetwork.m'
CALLS = (('[device finishInitialization]', '-1'), ('[device outputPacket:pkt address:addr]', '-1'), ('[device allocateNetbuf]', 'NULL'),
         ('[device performCommand:command data:data]', '-1'))
X86_STAGE = R + 'tools/s6l4-g2ba-stage'
X86_REF = (R + 's6l4-g2ba/out/L2_241__IONetwork.o', 'IONetwork')
X86_RID, X86_ST = 'm6p1054-x86-net03', R + 'tools/m6p1054-x86-net03-stage'
# unit: (row, kind); kind objc = module with methods, objc0 = module without classes and methods, plain = no module in the original
UNITS = collections.OrderedDict((('generalFuncsPrivate', ('sparc-417', 'objc0')), ('IOBufDevice', ('sparc-418', 'objc')), ('IONetwork', ('sparc-419', 'objc')),
                                 ('IONetbufQueue', ('sparc-420', 'objc')), ('devswAndVfssw', ('sparc-421', 'plain'))))
REL = {u: 'src/driverkit/libDriver/Kernel/%s.m' % u for u in UNITS}
HDR = 'components/driverkit-1/driverkit/'
ADDED = {REL[u]: '07_kernel/' + REL[u] for u in UNITS}
ADDED.update({HDR + h: '07_kernel/nextdev/driverkit/' + h for h in ('kernelDriver.h', 'IODirectDevice.h', 'IONetwork.h', 'IONetbufQueue.h')})
ADDED[HDR + 'IOBufDevice.h'] = '07_kernel/nextdev_private/driverkit/IOBufDevice.h'


def stage_dir(nn):
    return R + 'tools/m6p1054-%s-stage' % it(nn)


def rid(nn):
    return 'm6p1054-sparc-%s' % it(nn)


def out(nn, u):
    return 'P1054%s__%s.o' % (it(nn), u)


def net_text(form):
    """the 07 IONetwork.m with the four callback returns written in the given form; nothing else changes."""
    t = rb(ADDED[NET]).decode('ascii')
    for call, other in CALLS:
        a = '\tif (device)\n\t\treturn %s;\n\treturn %s;\n' % (call, other)
        b = {'else': '\tif (device)\n\t\treturn %s;\n\telse\n\t\treturn %s;\n' % (call, other), 'cond': '\treturn device ? %s : %s;\n' % (call, other),
             'neg': '\tif (!device)\n\t\treturn %s;\n\treturn %s;\n' % (other, call)}[form]
        assert t.count(a) == 1, call
        t = t.replace(a, b)
    return t.encode('ascii')


def added_sha():
    """the added files with their SHA-256 in the x86 run; the 07 files must have the same bytes."""
    assert sha(X86_IN[0]) == X86_IN[1]
    ent = {l.split(' ', 2)[2]: l.split(' ', 2)[0] for l in open(os.path.join(ROOT, X86_IN[0])).read().split('\n') if l}
    d = {k: ent['src/' + k] for k in ADDED}
    assert len(d) == 10 and all(sha(ADDED[k]) == h for k, h in d.items())
    return d


def manifest(nn):
    assert sha(BASE + '.manifest.json') == BASE_SHA
    b = json.load(open(os.path.join(ROOT, BASE + '.manifest.json')))
    f = {e[0]: list(e) for e in b['files']}
    for k, h in added_sha().items():
        assert k not in f, k
        f[k] = [k, ADDED[k], h]
    if nn in FORM:
        f[NET] = [NET, 'net_text(%r) of %s' % (FORM[nn], ADDED[NET]), hashlib.sha256(net_text(FORM[nn])).hexdigest()]
    return dict(plan=1054, iteration=it(nn), base=BASE, base_manifest_sha256=BASE_SHA, replaced=[], added=sorted(ADDED), files=[f[k] for k in sorted(f)])


def stage_check(nn):
    m = manifest(nn)
    assert json.load(open(stage_dir(nn) + '.manifest.json')) == m
    w = P.walk(stage_dir(nn))
    assert w == {e[0]: e[2] for e in m['files']}
    return w


def stage(nn):
    os.chdir(ROOT)
    st, m = stage_dir(nn), manifest(nn)
    assert not os.path.exists(st) and not os.path.exists(st + '.manifest.json')
    assert P.walk(BASE) == {e[0]: e[2] for e in json.load(open(BASE + '.manifest.json'))['files']}
    shutil.copytree(BASE, st, symlinks=False)
    for k in sorted(ADDED):
        q = os.path.join(st, k)
        assert os.path.isdir(os.path.dirname(q)) and not os.path.exists(q), q
        with open(q, 'xb') as f:
            f.write(net_text(FORM[nn]) if k == NET and nn in FORM else rb(ADDED[k]))
        os.chmod(q, 0o644)
    with open(st + '.manifest.json', 'x') as f:
        json.dump(m, f, indent=1)
    print('stage', st, len(stage_check(nn)))


def lines(nn):
    """RUNIN -M and compile lines: the x86 argv with -arch sparc, the level of the iteration and the output name changed only."""
    assert sha(TSV[0]) == TSV[1]
    rows = {r['object']: r for r in csv.DictReader(open(os.path.join(ROOT, TSV[0])), delimiter='\t')}
    runs, exps = [], []
    for u in UNITS:
        r = rows['x86-' + u]
        a, tail = r['argv'], ' -c Kernel/%s.m -o @R/stage/F__%s.o' % (u, u)
        assert r['runin_dir'] == RUNIN and r['source'] == ADDED[REL[u]], u
        assert a.startswith('/bin/cc -arch i386 ') and a.count(' -arch i386 ') == 1 and a.endswith(tail) and a.count(' -O3 ') == 1 and '-fwritable-strings' not in a, u
        c = a[:-len(tail)].replace(' -arch i386 ', ' -arch sparc ').replace(' -O3 ', ' %s ' % LEVEL[nn])
        runs.append('RUNIN %s %s -M Kernel/%s.m' % (RUNIN, c, u))
        runs.append('RUNIN %s %s -c Kernel/%s.m -o @R/stage/%s' % (RUNIN, c, u, out(nn, u)))
        exps.append('EXPECT ' + out(nn, u))
    return runs, exps


def cmd(nn):
    import kr_run
    os.chdir(ROOT)
    stage_check(nn)
    p = R + 'tools/' + rid(nn) + '.cmd'
    runs, exps = lines(nn)
    with open(p, 'x') as f:
        f.write('# plan 1054 (D392) %s: five libDriver units for SPARC at %s, from %s\n' % (it(nn), LEVEL[nn], stage_dir(nn)) + '\n'.join(runs + exps) + '\n')
    r, e = kr_run.parse_cmdfile(p)
    assert len(r) == len(runs) == 10 and len(e) == len(exps) == 5, (len(r), len(e))
    print('wrote', p, len(runs), len(exps))


def integrity(nn):
    """as m6_sparc_lkp.integrity, for this plan's run and stage."""
    import m5_sparc_vuadopt as VA
    import m4_sparc_ksadopt as KSA
    d = R + rid(nn) + '/'
    exp = open(d + 'input.expected').read()
    ent = {l.split(' ')[2]: l.split(' ')[0] for l in exp.split('\n') if l}
    names = [l.split()[1] for l in open(d + 'run.cmd').read().split('\n') if l.startswith('EXPECT ')]
    st = [l.split() for l in open(d + 'out/_log/status').read().splitlines()]
    got = run_lines(rid(nn))
    c = collections.OrderedDict()
    c['ended'] = not os.path.exists(d + 'FAILED') and open(d + 'DONE').read().split() == [rid(nn), str(len(got))]
    c['inputs'] = open(d + 'input.actual').read() == exp == open(d + 'input.actual2').read()
    c['inputs_are_stage'] = {k[4:]: h for k, h in ent.items() if k.startswith('src/')} == P.walk(stage_dir(nn))
    c['tools'] = open(d + 'tools.actual').read() == open(d + 'tools.expected').read() == open(KSA.TOOLS_REF).read()
    c['status'] = len(st) == len(got) and all(x[1] == '0' for x in st)
    c['outputs'] = VA.output_manifest_ok(R + rid(nn), names)
    runs, exps = lines(nn)
    c['commands'] = got == runs and ['EXPECT ' + x for x in names] == exps
    return c


def deps(nn, text):
    pre = '/ndrv/openstep-kernel-remade/' + R + rid(nn) + '/src/'
    w = text.replace('\\\n', ' ').split()
    return w[:1], [x[len(pre):] if x.startswith(pre) else ('?' + x if x.startswith('/') else 'src/driverkit/libDriver/' + x) for x in w[1:]]


def grade(kind, l1_reasons, image_methods, object_methods, functions, zero, commons, other):
    """(status, reasons).  Only 'methods: not placed' of a module without methods (image and object) is left out; a zero-fill section that is
    only 'unverified' gives the bss-unverified form (m4_sparc_clm.judge) when every function is otherwise clean."""
    rest = [x for x in l1_reasons if not (kind == 'objc0' and image_methods == 0 and object_methods == 0 and x.startswith('methods: not placed'))]
    unv = [k + ': unverified' for k in zero]
    bss = [x for x in rest if x in unv]
    rest = [x for x in rest if x not in unv]
    bad = []
    for f in functions:
        d = [k for k, v in f['data_sections'].items() if v == 'unverified' and k not in zero]
        ok = f['verdict'] == 'MATCH' or (f['verdict'] == 'MATCH_UNVERIFIED' and bss and not d)
        if not ok or f['byte_differences'] or f['refs_differ'] or f['refs_unverified']:
            bad.append('%s %s' % (f['names'][0], f['verdict']))
    reasons = list(other) + ['l1: ' + x for x in rest] + ['function: ' + x for x in bad]
    if reasons:
        return 'not supported', reasons
    if zero:
        return 'text+data supported, bss unverified', []
    return ('OBJECT_MATCH, COMMON allocation unverified' if commons else 'OBJECT_MATCH'), []


def judge(img, o, g, man, nn, n, u, recs, rows):
    import macho_obj
    import l1_sparc as L
    import objc_sparc_place as Q
    row, kind = UNITS[u]
    p = R + rid(nn) + '/out/' + out(nn, u)
    ob = macho_obj.parse(rb(p))
    key = lambda s: '%s,%s' % (s['segname'], s['sectname'])
    la, lb = [[rb(R + rid(nn) + '/out/_log/%02d.%s' % (k, e)) for e in ('err', 'out')] for k in (2 * n, 2 * n + 1)]
    v, bad = collections.OrderedDict(kind=kind, row=row, object_sha256=sha(p)), []
    if (ob['cputype'], ob['endian'], ob['filetype']) != (14, 'big', 1):
        bad.append('header')
    if la[0] or lb[0]:
        bad.append('stderr')
    tgt, dp = deps(nn, la[1].decode('latin1'))
    v['deps'], v['added_headers_used'] = dp, sorted(x for x in dp if x in ADDED and x.startswith(HDR))
    if tgt != [u + '.o:'] or dp[0] != REL[u] or not all(x in man for x in dp):
        bad.append('deps')
    if kind == 'plain':
        sp = L.placements_from_image(img, p)
        r = L.compare(img, p, sp, by_symbol=set(sp))
        v['module'] = None
        if 'Kernel/%s.m' % u in recs['modules'] or any(s['segname'] == '__OBJC' and s['size'] for s in ob['sections']):
            bad.append('unexpected ObjC module or section')
    else:
        r = Q.compare(img, p, recs)
        v['module'], v['objc'] = r['objc']['module'], dict(pairs=r['objc']['records']['pairs'], sections=r['objc']['records']['sections'], methods=r['objc']['methods']['methods'],
                                                         by_symbol=r['objc']['by_symbol'])
        if v['module'] != 'Kernel/%s.m' % u:
            bad.append('module')
    pl = r['placements']
    v['placements'] = {k: ('%#010x' % x if x is not None else None) for k, x in pl.items()}
    v['sizes'] = {key(s): s['size'] for s in ob['sections'] if s['size']}
    v['l1'] = dict(verdict=r['object_verdict'], reasons=r['object_reasons'])
    names = {s['index']: key(s) for s in ob['sections']}
    fs = [dict(f, data_sections={names.get(k, str(k)): x for k, x in f['data_sections'].items()}) for f in r['functions']]
    v['functions'] = [dict((k, f[k]) for k in ('names', 'verdict', 'image_range', 'byte_differences', 'diff_offsets', 'refs_differ', 'refs_unverified', 'data_sections')) for f in fs]
    start, end = rows[row]
    v['row'] = [row, '%#010x' % start, '%#010x' % end]
    if pl.get('__TEXT,__text') != start or start + v['sizes'].get('__TEXT,__text', 0) > end:
        bad.append('text not at the row')
    for s in ob['sections']:
        x = pl.get(key(s))
        if s['size'] and x is not None:
            t = [q for q in o['sections'] if key(q) == key(s)]
            if len(t) != 1 or not (t[0]['addr'] <= x and x + s['size'] <= t[0]['addr'] + t[0]['size']):
                bad.append('outside the original section: ' + key(s))
    ys = [y for y in ob['symbols'] if not y['stab'] and y['ext']]
    for y in ys:
        q = g.get(y['name'], [])
        if len(q) != 1:
            bad.append('name not once in the original: ' + y['name'])
        elif y['kind'] == 'SECT':
            s = ob['sections'][y['sect'] - 1]
            x = pl.get(key(s))
            if q[0]['kind'] != 'SECT' or (x is not None and q[0]['value'] != x + y['value'] - s['addr']):
                bad.append('external at another place: ' + y['name'])
        elif y['kind'] == 'ABS' and (y['value'], q[0]['kind'], q[0]['value'], q[0]['ext']) != (0, 'ABS', 0, True):
            bad.append('absolute symbol: ' + y['name'])
    if kind == 'objc' and '.objc_class_name_' + u not in [y['name'] for y in ys if y['kind'] == 'ABS']:
        bad.append('class-name marker')
    v['undefined'] = sorted(y['name'] for y in ys if y['kind'] == 'UNDF')
    v['commons'] = {y['name']: y['value'] for y in ys if y['kind'] == 'COMMON'}
    zero = [key(s) for s in ob['sections'] if s['size'] and (s['flags'] & 0xff) == 1]
    v['zero_fill'] = zero
    om = sum(1 for y in ob['symbols'] if not y['stab'] and Q.C.METH_RE.match(y['name']) and y['kind'] == 'SECT')
    im = len(recs['modules'][v['module']]['methods']) if v['module'] in recs['modules'] else None
    v['status'], v['reasons'] = grade(kind, r['object_reasons'], im, om, fs, zero, v['commons'], bad)
    return v


def compare(nn, outp):
    import macho_obj
    import l1_sparc as L
    import objc_sparc_place as Q
    import m5_sparc_dfp as DF
    os.chdir(ROOT)
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    assert sha(P.IMG['sparc']) == P.IMG_SHA['sparc'] and sha(ROWS[0]) == ROWS[1]
    man = stage_check(nn)
    rows = {}
    for l in open(ROWS[0]).read().split('\n'):
        w = l.split('\t')
        if w[0] in [x[0] for x in UNITS.values()]:
            rows[w[0]] = (int(w[5], 16), int(w[8], 16))
    run = integrity(nn)
    img = L.Image(P.IMG['sparc'])
    o = macho_obj.parse(rb(P.IMG['sparc']))
    g, recs = DF.orig_symbols(o), Q.image_records(img)
    units = collections.OrderedDict((u, judge(img, o, g, man, nn, n, u, recs, rows)) for n, u in enumerate(UNITS))
    here = os.path.dirname(os.path.abspath(__file__))
    d = R + rid(nn) + '/'
    files = [P.IMG['sparc'], BASE + '.manifest.json', stage_dir(nn) + '.manifest.json', R + 'tools/' + rid(nn) + '.cmd', d + 'run.cmd', d + 'output.manifest', TSV[0], ROWS[0], X86_IN[0]]
    rec = dict(plan=1054, decision='D392', iteration=it(nn), level=LEVEL[nn], run=rid(nn), stage=stage_dir(nn), inputs={x: sha(x) for x in files}, added={k: [ADDED[k], h] for k, h in added_sha().items()},
               tools={t: sha(os.path.join(here, t)) for t in ('m6_sparc_g2p.py', 'm6_sparc_lkp.py', 'objc_sparc_place.py', 'objc_meta_sparc.py', 'l1_sparc.py', 'l1_compare.py', 'macho_obj.py',
                                                             'sparc_reloc.py', 'm5_sparc_probe.py', 'm5_sparc_dfp.py', 'm5_sparc_vuadopt.py', 'm4_sparc_ksadopt.py')},
               limits='a probe stage only, nothing in 07 is changed or accepted; COMMON size, alignment and owner and the contents and owner of zero-fill sections are not verified; '
                      'literal sections are checked through the references to them, not byte for byte',
               integrity=run, units=units, status={u: x['status'] for u, x in units.items()})
    with open(outp, 'x') as f:
        f.write(json.dumps(rec, indent=1, sort_keys=True) + '\n')
    for u, x in units.items():
        print('%-20s %s | %s' % (u, x['status'], x['reasons'][:12]))
    print('integrity', all(run.values()), dict(run))
    return all(run.values()) and all(x['status'] != 'not supported' for x in units.values())


def x86_files():
    m = json.load(open(os.path.join(ROOT, X86_STAGE + '.manifest.json')))
    f = {e[0]: e[2] for e in m['files']}
    f.update({'src/driverkit/libDriver_%s/Kernel/IONetwork.m' % v: hashlib.sha256(net_text(v)).hexdigest() for v in X86_FORMS})
    return f


def x86_stage():
    os.chdir(ROOT)
    assert not os.path.exists(X86_ST)
    shutil.copytree(X86_STAGE, X86_ST, symlinks=False)
    for v in X86_FORMS:
        d = X86_ST + '/src/driverkit/libDriver_%s/Kernel' % v
        os.makedirs(d)
        with open(d + '/IONetwork.m', 'xb') as f:
            f.write(net_text(v))
    w, m = P.walk(X86_ST), x86_files()
    assert {k: h for k, h in w.items() if k in m} == m, 'stage'
    extra = sorted(set(w) - set(m))
    assert {k: w[k] for k in extra} == {k: h for k, h in P.walk(X86_STAGE).items() if k in extra}
    print('stage', X86_ST, len(w), 'outside the manifest', extra)


def x86_lines():
    a = {r['object']: r for r in csv.DictReader(open(os.path.join(ROOT, TSV[0])), delimiter='\t')}['x86-IONetwork']['argv']
    tail = ' -c Kernel/IONetwork.m -o @R/stage/F__IONetwork.o'
    assert sha(TSV[0]) == TSV[1] and a.endswith(tail)
    runs, exps = [], []
    for d, n in (('libDriver', 'base'),) + tuple(('libDriver_' + v, v) for v in X86_FORMS):
        runs.append('RUNIN src/src/driverkit/%s %s -c Kernel/IONetwork.m -o @R/stage/X1054__%s.o' % (d, a[:-len(tail)], n))
        exps.append('EXPECT X1054__%s.o' % n)
    return runs, exps


def x86_cmd():
    os.chdir(ROOT)
    runs, exps = x86_lines()
    with open(R + 'tools/' + X86_RID + '.cmd', 'x') as f:
        f.write('# plan 1054 (D392): the IONetwork probe texts for x86, from %s\n' % X86_ST + '\n'.join(runs + exps) + '\n')
    print('wrote', len(runs), len(exps))


def content(p):
    """sections (sizes, bytes, relocations) and the symbols other than stabs."""
    import macho_obj
    raw = rb(p)
    ob = macho_obj.parse(raw)
    name = lambda x: ob['symbols'][x['symbolnum']]['name'] if not x['scattered'] and x['extern'] else None
    secs = [(s['segname'], s['sectname'], s['addr'], s['size'], b'' if (s['flags'] & 0xff) == 1 else raw[s['offset']:s['offset'] + s['size']],
             [(name(x), sorted((k, str(v)) for k, v in x.items() if not (k == 'symbolnum' and name(x)))) for x in s['relocs']]) for s in ob['sections']]
    return secs, sorted((y['name'], y['kind'], y['sect'], y['value'], y['ext']) for y in ob['symbols'] if not y['stab'])


def x86_compare(outp):
    os.chdir(ROOT)
    d = R + X86_RID + '/'
    st = [l.split() for l in open(d + 'out/_log/status').read().splitlines()]
    ok = len(st) == 1 + len(X86_FORMS) and all(x[1] == '0' for x in st) and run_lines(X86_RID) == x86_lines()[0] and open(d + 'input.actual').read() == open(d + 'input.expected').read()
    ref = content(X86_REF[0])
    res = {n: content(d + 'out/X1054__%s.o' % n) == ref for n in ('base',) + X86_FORMS}
    rec = dict(plan=1054, decision='D392', run=X86_RID, run_ok=ok, reference={X86_REF[0]: sha(X86_REF[0])}, objects={n: sha(d + 'out/X1054__%s.o' % n) for n in res},
               equal_to_reference=res, compared='section headers, bytes and relocations and the symbols other than stabs', tool=sha('10_tools/reconstruction/m6_sparc_g2p.py'))
    with open(outp, 'x') as f:
        f.write(json.dumps(rec, indent=1, sort_keys=True) + '\n')
    print('run_ok', ok, 'equal to the accepted x86 object', res)
    return ok and all(res.values())


def main():
    a = sys.argv[1:]
    if len(a) == 2 and a[0] in ('stage', 'cmd'):
        {'stage': stage, 'cmd': cmd}[a[0]](a[1])
    elif len(a) == 3 and a[0] == 'compare':
        sys.exit(0 if compare(a[1], a[2]) else 1)
    elif a in (['x86-stage'], ['x86-cmd']):
        {'x86-stage': x86_stage, 'x86-cmd': x86_cmd}[a[0]]()
    elif len(a) == 2 and a[0] == 'x86-compare':
        sys.exit(0 if x86_compare(a[1]) else 1)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
