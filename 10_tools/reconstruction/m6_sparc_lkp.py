#!/usr/bin/env python3
"""m6_sparc_lkp.py -- plan 1051 (SPARC-M6-1, D389): the first SPARC ObjC probe.  The 07 texts of the libDriver lock classes
Kernel/NXSpinLock.m, Kernel/NXConditionLock.m and Kernel/NXLock.m (unchanged; x86 grade A) are staged on a copy of m3p1049-stage
(stage NN) and compiled for SPARC with the x86 compile form of each (06_reconstruction/l2_build_forms-s6p398.tsv: RUNIN
src/src/driverkit/libDriver, -c Kernel/<name>.m) with -arch sparc, once with -O2 (the SPARC kernel level, D183) and once with -O3
(the x86 libDriver level), each with a -M line (cmd NN).  compare NN judges each object with objc_sparc_place.compare and the checks of
plan 1051.2.  Nothing in 07 is changed.  SPARC only, compile only.
  python3 10_tools/reconstruction/m6_sparc_lkp.py stage NN | cmd NN | compare NN RECORD.json
"""
import sys, os, json, hashlib, collections, shutil, csv

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = '08_build/runs/'
BASE = R + 'tools/m3p1049-stage'
BASE_SHA = '376445e3908850561a5d35fce3f5bcfa2fc03a7d838e84bf891fe991f60b33f4'
TSV = ('06_reconstruction/l2_build_forms-s6p398.tsv', '647a1e68fb560164368c0ee562a85bb1290625cc76fb870addd4ea2e83287451')
UNITS = ('NXSpinLock', 'NXConditionLock', 'NXLock')
REL = {u: 'src/driverkit/libDriver/Kernel/%s.m' % u for u in UNITS}
FROM07 = {u: '07_kernel/' + REL[u] for u in UNITS}
SHA07 = {'NXSpinLock': '2803b299d84462cfffc37da16ecca103d93fa5a1beca762f4f9a1958748cf243',
         'NXConditionLock': '14c148b6ad45a19a59a1ecbcbc6db7bce9d0f7c5904693256a898d57e1816d56',
         'NXLock': 'cb6a86ffdb661d49cc11362a1e40fd43f6569c8065d0cff9e87576674a88aebe'}
OPTS = ('O2', 'O3')
RUNIN = 'src/src/driverkit/libDriver'
MODULE = {u: 'Kernel/%s.m' % u for u in UNITS}


def sha(p):
    with open(os.path.join(ROOT, p), 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def rb(p):
    with open(os.path.join(ROOT, p), 'rb') as f:
        return f.read()


def it(nn):
    assert len(nn) == 2 and nn.isdigit(), nn
    return 'p' + nn


def stage_dir(nn):
    return R + 'tools/m6p1051-%s-stage' % it(nn)


def rid(nn):
    return 'm6p1051-sparc-%s' % it(nn)


def out(nn, u, opt):
    assert opt in OPTS
    return 'P1051%s__%s_%s.o' % (it(nn), u, opt)


def texts_ok():
    return all(sha(FROM07[u]) == SHA07[u] for u in UNITS)


def manifest(nn):
    b = json.load(open(BASE + '.manifest.json'))
    f = {e[0]: list(e) for e in b['files']}
    assert not any(REL[u] in f for u in UNITS)
    for u in UNITS:
        f[REL[u]] = [REL[u], FROM07[u], SHA07[u]]
    return dict(plan=1051, iteration=it(nn), base=BASE, base_manifest_sha256=BASE_SHA, replaced=[], added=sorted(REL.values()), files=[f[k] for k in sorted(f)])


def stage_check(nn):
    assert sha(BASE + '.manifest.json') == BASE_SHA and texts_ok()
    m = manifest(nn)
    assert json.load(open(stage_dir(nn) + '.manifest.json')) == m
    w = P.walk(stage_dir(nn))
    assert w == {e[0]: e[2] for e in m['files']}
    return w


def stage(nn):
    os.chdir(ROOT)
    st = stage_dir(nn)
    assert sha(BASE + '.manifest.json') == BASE_SHA and texts_ok() and not os.path.exists(st) and not os.path.exists(st + '.manifest.json')
    assert P.walk(BASE) == {e[0]: e[2] for e in json.load(open(BASE + '.manifest.json'))['files']}
    shutil.copytree(BASE, st, symlinks=False)
    for u in UNITS:
        q = os.path.join(st, REL[u])
        assert os.path.isdir(os.path.dirname(os.path.dirname(q))) and not os.path.exists(q)
        os.makedirs(os.path.dirname(q), exist_ok=True)
        shutil.copyfile(FROM07[u], q)
        os.chmod(q, 0o644)
    with open(st + '.manifest.json', 'x') as f:
        json.dump(manifest(nn), f, indent=1)
    print('stage', st, len(stage_check(nn)))


def x86_rows():
    assert sha(TSV[0]) == TSV[1]
    rows = {r['object']: r for r in csv.DictReader(open(os.path.join(ROOT, TSV[0])), delimiter='\t')}
    out_ = {}
    for u in UNITS:
        r = rows['x86-' + u]
        assert r['grade'] == 'A' and r['runin_dir'] == RUNIN and r['source'] == FROM07[u], u
        out_[u] = r['argv']
    return out_


def lines(nn):
    """RUNIN -M and compile lines per unit and level: the x86 argv with -arch sparc, the level and the output name changed only."""
    X = x86_rows()
    runs, exps = [], []
    for u in UNITS:
        a = X[u]
        tail = ' -c Kernel/%s.m -o @R/stage/F__%s.o' % (u, u)
        assert a.startswith('/bin/cc -arch i386 ') and a.count(' -arch i386 ') == 1 and a.endswith(tail) and a.count(' -O3 ') == 1 and '-fwritable-strings' not in a, u
        b = a.replace(' -arch i386 ', ' -arch sparc ')
        for opt in OPTS:
            c = b.replace(' -O3 ', ' -%s ' % opt)
            runs.append('RUNIN %s %s -M Kernel/%s.m' % (RUNIN, c[:-len(tail)], u))
            runs.append('RUNIN %s %s -c Kernel/%s.m -o @R/stage/%s' % (RUNIN, c[:-len(tail)], u, out(nn, u, opt)))
            exps.append('EXPECT ' + out(nn, u, opt))
    return runs, exps


def cmd(nn):
    import kr_run
    os.chdir(ROOT)
    stage_check(nn)
    p = R + 'tools/' + rid(nn) + '.cmd'
    assert not os.path.exists(p), p
    runs, exps = lines(nn)
    with open(p, 'x') as f:
        f.write('# plan 1051 (D389) %s: the libDriver lock classes for SPARC at -O2 and -O3, from %s\n' % (it(nn), stage_dir(nn)) + '\n'.join(runs + exps) + '\n')
    r, e = kr_run.parse_cmdfile(p)
    assert len(r) == len(runs) == 12 and len(e) == len(exps) == 6, (len(r), len(e))
    print('wrote', p, len(runs), len(exps))


def run_lines(rid_):
    return [l for l in open(R + rid_ + '/run.cmd').read().split('\n') if l.startswith('RUN ') or l.startswith('RUNIN ')]


def integrity(nn):
    """as m4_sparc_ntadopt.integrity, with RUNIN lines counted as commands (that function counts RUN lines only)."""
    import m5_sparc_vuadopt as VA
    import m4_sparc_ksadopt as KSA
    d = R + rid(nn) + '/'
    exp = open(d + 'input.expected').read()
    ent = {l.split(' ')[2]: l.split(' ')[0] for l in exp.split('\n') if l}
    names = [l.split()[1] for l in open(d + 'run.cmd').read().split('\n') if l.startswith('EXPECT ')]
    st = [l.split() for l in open(d + 'out/_log/status').read().splitlines()]
    n = len(run_lines(rid(nn)))
    c = collections.OrderedDict()
    c['ended'] = not os.path.exists(d + 'FAILED') and open(d + 'DONE').read().split() == [rid(nn), str(n)]
    c['inputs'] = open(d + 'input.actual').read() == exp == open(d + 'input.actual2').read()
    c['inputs_are_stage'] = {k[4:]: h for k, h in ent.items() if k.startswith('src/')} == P.walk(stage_dir(nn))
    c['tools'] = open(d + 'tools.actual').read() == open(d + 'tools.expected').read() == open(KSA.TOOLS_REF).read()
    c['status'] = len(st) == n and all(x[1] == '0' for x in st)
    c['outputs'] = VA.output_manifest_ok(R + rid(nn), names)
    c['commands'] = [l for l in open(R + 'tools/' + rid(nn) + '.cmd').read().split('\n') if l.startswith('RUN ') or l.startswith('RUNIN ')] == run_lines(rid(nn))
    return c, names


def log(nn, k):
    d = R + rid(nn) + '/out/_log/'
    return open(d + '%02d.err' % k, 'rb').read(), open(d + '%02d.out' % k, 'rb').read()


def deps(nn, text):
    """the -M output as stage paths (RUNIN-relative names are under src/driverkit/libDriver/)."""
    pre = '/ndrv/openstep-kernel-remade/' + R + rid(nn) + '/src/'
    w = text.replace('\\\n', ' ').split()
    out = []
    for x in w[1:]:
        out.append(x[len(pre):] if x.startswith(pre) else ('?' + x if x.startswith('/') else 'src/driverkit/libDriver/' + x))
    return w[0], out


def judge(img, o, g, man, nn, u, lv, recs):
    import macho_obj
    import objc_sparc_place as Q
    p = R + rid(nn) + '/out/' + out(nn, u, lv)
    ob = macho_obj.parse(rb(p))
    j = 2 * (2 * UNITS.index(u) + OPTS.index(lv))
    la, lb = log(nn, j), log(nn, j + 1)
    v = collections.OrderedDict()
    reasons = []
    v['object_sha256'] = sha(p)
    v['header_ok'] = (ob['cputype'], ob['endian'], ob['filetype']) == (14, 'big', 1)
    v['stderr_empty'] = la[0] == lb[0] == b''
    tgt, dp = deps(nn, la[1].decode('latin1'))
    v['deps'] = dp
    v['deps_in_stage'] = tgt == u + '.o:' and dp[0] == REL[u] and all(x in man for x in dp)
    r = Q.compare(img, p, recs)
    v['l1'] = dict(verdict=r['object_verdict'], reasons=r['object_reasons'], functions=[(f['names'][0], f['verdict'], f['image_range'][0]) for f in r['functions']],
                   module=r['objc']['module'], record_pairs=r['objc']['records']['pairs'], record_sections=r['objc']['records']['sections'],
                   methods=r['objc']['methods']['methods'], by_symbol=r['objc']['by_symbol'], placements={k: ('%#010x' % x if x is not None else None) for k, x in r['placements'].items()})
    v['module_ok'] = r['objc']['module'] == MODULE[u]
    secs = {s['index']: s for s in o['sections']}
    inside = {}
    for s in ob['sections']:
        k = '%s,%s' % (s['segname'], s['sectname'])
        x = r['placements'].get(k)
        if not s['size'] or x is None:
            continue
        t = [q for q in o['sections'] if (q['segname'], q['sectname']) == (s['segname'], s['sectname'])]
        inside[k] = len(t) == 1 and t[0]['addr'] <= x and x + s['size'] <= t[0]['addr'] + t[0]['size']
    v['placed_inside_same_section'] = inside
    v['zero_fill_or_common'] = sorted(['%s,%s' % (s['segname'], s['sectname']) for s in ob['sections'] if s['size'] and (s['flags'] & 0xff) == 1]
                                      + [y['name'] for y in ob['symbols'] if not y['stab'] and y['ext'] and y['kind'] == 'COMMON'])
    sdef = [y for y in ob['symbols'] if not y['stab'] and y['ext'] and y['kind'] == 'SECT']
    v['section_externals'] = {y['name']: (len(g.get(y['name'], [])) == 1 and g[y['name']][0]['kind'] == 'SECT'
                                          and g[y['name']][0]['value'] == r['placements'].get('%s,%s' % (ob['sections'][y['sect'] - 1]['segname'], ob['sections'][y['sect'] - 1]['sectname']), -1)
                                          + y['value'] - ob['sections'][y['sect'] - 1]['addr']) for y in sdef}
    ab = [y for y in ob['symbols'] if not y['stab'] and y['ext'] and y['kind'] == 'ABS']
    v['abs_externals'] = {y['name']: [y['value'], [(z['kind'], z['value'], z['ext']) for z in g.get(y['name'], [])]] for y in ab}
    v['abs_ok'] = [y['name'] for y in ab] == ['.objc_class_name_' + u] and v['abs_externals'][ab[0]['name']] == [0, [('ABS', 0, True)]]
    und = sorted(y['name'] for y in ob['symbols'] if not y['stab'] and y['ext'] and y['kind'] == 'UNDF')
    ext_t = sorted(set(ob['symbols'][x['symbolnum']]['name'] for s in ob['sections'] for x in s['relocs'] if not x['scattered'] and x['extern']))
    v['undefined'] = und
    v['extern_reloc_targets'] = ext_t
    v['names_ok'] = all(len(g.get(n, [])) == 1 for n in und) and set(ext_t) <= set(und)
    if not v['header_ok']:
        reasons.append('header')
    if not v['stderr_empty']:
        reasons.append('stderr')
    if not v['deps_in_stage']:
        reasons.append('deps')
    if r['object_verdict'] != 'OBJECT_MATCH':
        reasons.append('l1: ' + '; '.join(r['object_reasons'][:6]))
    if not v['module_ok']:
        reasons.append('module')
    if not all(inside.values()) or not inside:
        reasons.append('placement outside the original section')
    if v['zero_fill_or_common']:
        reasons.append('zero-fill or COMMON: ' + ','.join(v['zero_fill_or_common']))
    if not all(v['section_externals'].values()):
        reasons.append('section externals')
    if not v['abs_ok']:
        reasons.append('class-name marker')
    if not v['names_ok']:
        reasons.append('names')
    v['reasons'] = reasons
    v['supported'] = not reasons
    return v


def compare(nn, outp):
    import macho_obj
    import l1_sparc as L
    import objc_sparc_place as Q
    import m5_sparc_dfp as DF
    os.chdir(ROOT)
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    man = {e[0] for e in json.load(open(stage_dir(nn) + '.manifest.json'))['files']}
    stage_check(nn)
    S = collections.OrderedDict()
    S['image_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    S['run'], names = integrity(nn)
    runs, exps = lines(nn)
    S['run_ok'] = all(S['run'].values()) and run_lines(rid(nn)) == runs and ['EXPECT ' + x for x in names] == exps
    img = L.Image(P.IMG['sparc'])
    o = macho_obj.parse(rb(P.IMG['sparc']))
    g = DF.orig_symbols(o)
    recs = Q.image_records(img)
    S['units'] = collections.OrderedDict()
    for u in UNITS:
        S['units'][u] = collections.OrderedDict((lv, judge(img, o, g, man, nn, u, lv, recs)) for lv in OPTS)
        a, b = (macho_obj.parse(rb(R + rid(nn) + '/out/' + out(nn, u, lv))) for lv in OPTS)
        ra, rb_ = rb(R + rid(nn) + '/out/' + out(nn, u, 'O2')), rb(R + rid(nn) + '/out/' + out(nn, u, 'O3'))
        S['units'][u]['O2_O3_section_bytes_equal'] = [(x['segname'], x['sectname'], x['size']) for x in a['sections']] == [(y['segname'], y['sectname'], y['size']) for y in b['sections']] \
            and all(ra[x['offset']:x['offset'] + x['size']] == rb_[y['offset']:y['offset'] + y['size']] for x, y in zip(a['sections'], b['sections']))
    S['supported'] = {u: {lv: S['run_ok'] and S['image_ok'] and S['units'][u][lv]['supported'] for lv in OPTS} for u in UNITS}
    here = os.path.dirname(os.path.abspath(__file__))
    d = R + rid(nn) + '/out/'
    files = [P.IMG['sparc'], BASE + '.manifest.json', stage_dir(nn) + '.manifest.json', R + 'tools/' + rid(nn) + '.cmd', d + '../run.cmd', d + '../output.manifest', TSV[0]] + list(FROM07.values())
    rec = dict(plan=1051, decision='D389', iteration=it(nn), run=rid(nn), stage=stage_dir(nn), inputs={x: sha(x) for x in files},
               tools={t: sha(os.path.join(here, t)) for t in ('m6_sparc_lkp.py', 'objc_sparc_place.py', 'objc_meta_sparc.py', 'l1_sparc.py', 'l1_compare.py', 'macho_obj.py',
                                                             'sparc_reloc.py', 'm5_sparc_probe.py', 'm5_sparc_dfp.py', 'm5_sparc_vuadopt.py', 'm4_sparc_ksadopt.py')},
               limits='a probe stage only, nothing in 07 is changed or accepted; the 07 texts are compiled unchanged with the x86 form made SPARC; '
                      'literal sections (__message_refs, __cls_refs, __class_names, __meth_var_names, __meth_var_types) are checked through the references to them, '
                      'not byte for byte; the -O2 and -O3 objects differ only outside the sections (debug symbol order), so the bytes do not decide the level',
               summary=S)
    with open(outp, 'x') as f:
        f.write(json.dumps(rec, indent=1, sort_keys=True) + '\n')
    for u in UNITS:
        for lv in OPTS:
            v = S['units'][u][lv]
            print('%-16s %s %s supported %s reasons %s' % (u, lv, v['l1']['verdict'], v['supported'], v['reasons']))
        print('%-16s O2/O3 section bytes equal %s' % (u, S['units'][u]['O2_O3_section_bytes_equal']))
    print('run_ok', S['run_ok'], S['run'], 'supported', S['supported'])
    return all(all(x.values()) for x in S['supported'].values())


def main():
    a = sys.argv[1:]
    if len(a) == 2 and a[0] in ('stage', 'cmd'):
        {'stage': stage, 'cmd': cmd}[a[0]](a[1])
    elif len(a) == 3 and a[0] == 'compare':
        sys.exit(0 if compare(a[1], a[2]) else 1)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
