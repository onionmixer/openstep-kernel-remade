#!/usr/bin/env python3
"""m3_sparc_wide.py -- plan 809 (M3-SPARC-1): compile the name-matched common C objects with the current 07 and the
SPARC configuration (D183) on the real machine, and compare them with the SPARC original.  Measurement only.

  python3 10_tools/reconstruction/m3_sparc_wide.py stage
  python3 10_tools/reconstruction/m3_sparc_wide.py cmd1 OUT.cmd
  python3 10_tools/reconstruction/m3_sparc_wide.py diag RUN_ID OUT.json
  python3 10_tools/reconstruction/m3_sparc_wide.py cmd2 DIAG.json OUT.cmd
  python3 10_tools/reconstruction/m3_sparc_wide.py compare RUN_ID DIAG.json WORKDIR OUT.json

stage    08_build/runs/tools/m3p809-g1x-stage (current 07, made by `l2_rebuild.py prepare G1 m3p809-g1x`) copied to
         m3p809-stage; all 45 SDK SPARC headers added next to their i386 counterparts; no file replaced.
cmd1     one compile command per target (227) plus the diagnostic driverServerServer.c with -fwritable-strings.
diag     reads an unpublished run: every consumed log must be in its output.manifest with the same hash and size.
cmd2     the compiled targets again, each followed by its -M command (SPARC dependency list).
compare  strict L1 and masked external spans, symbol checks, plan 793 controls.  Read-only apart from the outputs.
"""
import sys, os, re, json, csv, shutil, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
import l1_sparc as L
import m0_sparc_opt as P

G1X = '08_build/runs/tools/m3p809-g1x-stage'
G1X_CMD = '08_build/runs/tools/m3p809-g1x.cmd'
OLD_STAGE = '08_build/runs/tools/s6l4-g1a-stage'
STAGE = '08_build/runs/tools/m3p809-stage'
OBJS = '06_reconstruction/sparc-text-objects.tsv'
OPT = '09_validation/reconstruction/m0-sparc-opt-20261112.json'
SDK_MAP = dict(P.SDK_MAP, **{'driverkit': 'components/driverkit-1/driverkit', 'bsd/dev': 'src/bsd/dev'})
TRIPLE, WS = P.TRIPLE, P.WS
KERNEL_OPT = '-g -O2 -fno-omit-frame-pointer'
PFX, PFX_WS = 'W809__', 'W809ws__'
DIAG_WS = 'src/src/driverkit/driverServerServer.c'
sha = P.sha


def kr_line_hash(p):
    return sha(p), os.path.getsize(p)


# ---- pure parts (tested by test_m3_sparc_wide.py) ----
def sparc_line(line, driverkit, out, keep_ws=False):
    """the SPARC compile command for an x86 G1 compile command (list of words)."""
    w = list(line)
    assert w[:4] == ['RUN', '/bin/cc', '-arch', 'i386'] and w.count('-c') == 1 and w[-2] == '-o'
    w[3] = 'sparc'
    s = ' '.join(w)
    assert s.count(' %s ' % TRIPLE) == 1, s
    if driverkit:
        if WS in w and not keep_ws:
            assert w.count(WS) == 1
            s = s.replace(' %s ' % WS, ' ', 1)
    else:
        assert w.count(WS) == 1, s
        s = s.replace(' %s ' % TRIPLE, ' %s ' % KERNEL_OPT)
    return s[:s.rindex(' stage/')] + ' ' + out


def dep_line(compile_line):
    """-M command with the same flags as a compile command: '-c SRC -o OUT' becomes '-M SRC'."""
    w = compile_line.split()
    i = w.index('-c')
    assert w[i + 2] == '-o' and i + 4 == len(w)
    return ' '.join(w[:i] + ['-M', w[i + 1]])


def classify_error(line):
    """kind of one compiler diagnostic line."""
    if re.search(r'#error|architecture not supported', line):
        return 'error directive'
    if re.search(r'No such file or directory|cannot find|can.t open', line, re.I):
        return 'missing file'
    if re.search(r'asm|invalid operand|unknown register|unrecognized', line, re.I):
        return 'assembly or target syntax'
    if re.search(r'\berror\b', line, re.I) or re.search(r'^\S+:\d+: (?!warning)', line):
        return 'other error'
    return None


def targets():
    rows = [r for r in csv.DictReader((l for l in open(OBJS) if not l.startswith('#')), delimiter='\t')]
    cand = [r for r in rows if r['cohort'] == 'x86' and r['classification'] == 'contiguous'
            and r['source'].endswith('.c') and '/i386/' not in r['source']]
    runs = [l.split() for l in open(G1X_CMD).read().splitlines() if l.startswith('RUN ')]
    by_src = collections.defaultdict(list)
    for i, w in enumerate(runs):
        if '-M' not in w and '-c' in w:
            by_src[w[w.index('-c') + 1]].append(i)
    T, missing = [], []
    for r in cand:
        src = 'src/src/' + r['source'][len('07_kernel/src/'):]
        if src not in by_src:
            missing.append(r['source'])
            continue
        assert len(by_src[src]) == 1, src
        line = runs[by_src[src][0]]
        base = os.path.basename(line[-1])[:-2]
        T.append(dict(source=r['source'], src=src, base=base, line=line,
                      driverkit=r['source'].startswith('07_kernel/src/driverkit/'), x86_id=r['id']))
    assert len(T) == 227 and len(missing) == 2, (len(T), missing)
    assert len({t['base'].lower() for t in T}) == len(T)
    return T, missing


def cmd_stage():
    m = json.load(open(G1X + '.manifest.json'))
    for e in m['files']:
        assert sha(os.path.join(G1X, e[0])) == e[2], e[0]
    assert not os.path.exists(STAGE), STAGE
    files = []
    for l in open(P.SDK_SHA):
        if not l.strip():
            continue
        h, sz, p = l.split()
        rel = p[len(P.SDK_ROOT):]
        area, arch, name = rel.rsplit('/', 2)
        assert arch == 'sparc' and area in SDK_MAP, rel
        loc = os.path.join(P.SDK, rel)
        assert sha(loc) == h and os.path.getsize(loc) == int(sz), loc
        files.append((rel, h, os.path.join(SDK_MAP[area], 'sparc', name)))
    assert len(files) == 45
    shutil.copytree(G1X, STAGE, symlinks=True)
    added = []
    for rel, h, dst in files:
        assert os.path.isdir(os.path.join(STAGE, os.path.dirname(dst).rsplit('/', 1)[0], 'i386')), dst
        p = os.path.join(STAGE, dst)
        assert not os.path.exists(p), 'file already at ' + dst
        os.makedirs(os.path.dirname(p), exist_ok=True)
        shutil.copyfile(os.path.join(P.SDK, rel), p)
        assert sha(p) == h
        added.append([dst, 'real machine ' + P.SDK_ROOT + rel, h])
    old = {e[0]: e[2] for e in json.load(open(OLD_STAGE + '.manifest.json'))['files']}
    new = {e[0]: e[2] for e in m['files']}
    drift = dict(only_old=sorted(set(old) - set(new)), only_new=sorted(set(new) - set(old)),
                 changed=sorted(k for k in old if k in new and old[k] != new[k]))
    man = dict(plan=809, base=G1X, base_manifest_sha256=sha(G1X + '.manifest.json'), sdk_list=P.SDK_SHA,
               sdk_list_sha256=sha(P.SDK_SHA), added=added, drift_vs_s6l4_g1a=drift,
               files=[e[:3] for e in m['files']] + added)
    on_disk = sorted(os.path.relpath(os.path.join(r, f), STAGE) for r, _, fs in os.walk(STAGE) for f in fs)
    assert on_disk == sorted(e[0] for e in man['files']), 'stage content differs from manifest'
    for e in man['files']:
        assert sha(os.path.join(STAGE, e[0])) == e[2], e[0]
    json.dump(man, open(STAGE + '.manifest.json', 'w'), indent=1)
    print('stage', STAGE, 'files', len(man['files']), 'added', len(added), 'drift', {k: len(v) for k, v in drift.items()})


def cmd1(out):
    T, missing = targets()
    Ls, E = [], []
    for t in T:
        o = 'stage/%s%s.o' % (PFX, t['base'])
        Ls.append(sparc_line(t['line'], t['driverkit'], o))
        E.append('EXPECT %s%s.o' % (PFX, t['base']))
    ws = [t for t in T if t['src'] == DIAG_WS]
    assert len(ws) == 1 and WS in ws[0]['line']
    Ls.append(sparc_line(ws[0]['line'], True, 'stage/%s%s.o' % (PFX_WS, ws[0]['base']), keep_ws=True))
    E.append('EXPECT %s%s.o' % (PFX_WS, ws[0]['base']))
    head = '# m3p809-cc1: plan 809 SPARC compile of %d targets + 1 diagnostic (m3_sparc_wide.py cmd1); kernel C %s %s, DriverKit %s without %s' % (
        len(T), KERNEL_OPT, WS, TRIPLE, WS)
    open(out, 'w').write('\n'.join([head] + Ls + E) + '\n')
    print('commands', len(Ls), 'targets', len(T), 'not in G1', missing)


def read_manifest(rdir):
    man = {}
    for l in open(os.path.join(rdir, 'output.manifest')).read().splitlines():
        h, size, rel = l.split(' ')
        man[rel] = (h, int(size))
    return man


def checked_log(rdir, man, name):
    rel = 'stage/_log/' + name
    p = os.path.join(rdir, rel)
    assert rel in man, 'log not in output.manifest: ' + rel
    assert kr_line_hash(p) == man[rel], 'log differs from output.manifest: ' + rel
    return open(p, errors='replace').read()


def cmd_diag(rid, outj):
    rdir = os.path.join('08_build/runs', rid)
    assert not os.path.exists(os.path.join(rdir, 'out')), 'run was published'
    for f in ('DONE', 'output.manifest', 'input.expected', 'input.actual', 'tools.expected', 'tools.actual'):
        assert os.path.exists(os.path.join(rdir, f)), f
    assert not os.path.exists(os.path.join(rdir, 'FAILED')), 'infrastructure failure: FAILED'
    exp = open(os.path.join(rdir, 'input.expected')).read()
    assert open(os.path.join(rdir, 'input.actual')).read() == exp, 'inputs differ'
    assert open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read(), 'tools differ'
    man = read_manifest(rdir)
    runs = [l for l in open(os.path.join(rdir, 'run.cmd')).read().splitlines() if l.startswith('RUN ')]
    status = [l.split() for l in checked_log(rdir, man, 'status').splitlines()]
    assert len(status) == len(runs) and [int(n) for n, _ in status] == list(range(len(runs)))
    rows = []
    for (n, rc), l in zip(status, runs):
        out = l.split()[-1]
        err = checked_log(rdir, man, '%s.err' % n)
        kinds = [(classify_error(e), e) for e in err.splitlines()]
        errs = [(k, e) for k, e in kinds if k]
        rows.append(dict(cmd=int(n), output=out, rc=int(rc), first_error=errs[0][1] if errs else None,
                         first_kind=errs[0][0] if errs else None, kinds=dict(collections.Counter(k for k, _ in errs)),
                         error_lines=[e for _, e in errs][:40], warnings=sum(1 for e in err.splitlines() if 'warning' in e)))
        if int(rc) and not errs:
            rows[-1]['first_kind'] = 'failed without a classified error line'
    fail = [r for r in rows if r['rc']]
    first_file = collections.Counter()
    for r in fail:
        m = re.match(r'^(\S+?):(\d+): (.*)$', r['first_error'] or '')
        first_file[m.group(1) if m else None] += 1
    S = dict(commands=len(rows), failed=len(fail), compiled=len(rows) - len(fail),
             first_kind=dict(collections.Counter(r['first_kind'] for r in fail)), first_error_file=dict(first_file.most_common()))
    json.dump(dict(plan=809, run=rid, note='diagnostic read of an unpublished run; every log hash-checked against its output.manifest',
                   manifest_sha256=sha(os.path.join(rdir, 'output.manifest')), summary=S, rows=rows), open(outj, 'w'), indent=1)
    print(json.dumps(S, indent=1))


def cmd2(dj, out):
    D = json.load(open(dj))
    ok = {r['output'] for r in D['rows'] if r['rc'] == 0}
    lines = [l for l in open(os.path.join('08_build/runs', D['run'], 'run.cmd')).read().splitlines() if l.startswith('RUN ')]
    L2, E = [], []
    for l in lines:
        o = l.split()[-1]
        if o in ok:
            L2 += [l, dep_line(l)]
            E.append('EXPECT ' + o[len('stage/'):])
    head = '# m3p809-cc2: plan 809 compiled targets of %s (%d) with -M (m3_sparc_wide.py cmd2)' % (D['run'], len(E))
    open(out, 'w').write('\n'.join([head] + L2 + E) + '\n')
    print('compile', len(E), 'commands', len(L2))


def cmd_compare(rid, dj, workdir, outj):
    rdir = os.path.join('08_build/runs', rid, 'out')
    assert os.path.isdir(rdir), 'run not published'
    T, _ = targets()
    by_base = {t['base']: t for t in T}
    lines = [l for l in open(os.path.join('08_build/runs', rid, 'run.cmd')).read().splitlines() if l.startswith('RUN ')]
    img = P.Img()
    spc = {r['name'] for r in csv.DictReader(open(P.SYMS), delimiter='\t') if r['defined_external'] == '1'}
    os.makedirs(workdir, exist_ok=True)
    opt = json.load(open(OPT))
    ctl = {}
    for o in opt['objects']:
        if o['variant'] in ('V2', 'V0'):
            ctl.setdefault(os.path.basename(o['obj']).split('__', 1)[1][:-2], {})[o['variant']] = o
    old_stage = {e[0]: e[2] for e in json.load(open(P.STAGE + '.manifest.json'))['files']}
    new_stage = {e[0]: e[2] for e in json.load(open(STAGE + '.manifest.json'))['files']}
    rows = []
    for i, l in enumerate(lines):
        w = l.split()
        if '-M' in w:
            continue
        out = w[-1][len('stage/'):]
        pre = PFX_WS if out.startswith(PFX_WS) else PFX
        base = out[len(pre):-2]
        t = by_base[base]
        p = os.path.join(rdir, out)
        mi = i + 1
        assert '-M' in lines[mi].split()
        txt = open(os.path.join(rdir, '_log', '%02d.out' % mi)).read().replace('\\\n', ' ')
        deps = txt.split(':', 1)[1].split()
        assert deps[0] == t['src']
        rel = [d[len('src/'):] for d in deps]
        assert all(r in new_stage for r in rel), [r for r in rel if r not in new_stage][:3]
        pl = L.placements_from_image(img.img, p)
        d = L.compare(img.img, p, pl, None, set(pl))
        json.dump(d, open(os.path.join(workdir, 'l1-%s.json' % out[:-2]), 'w'), indent=1)
        ob = macho_obj.parse(open(p, 'rb').read())
        ts = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__TEXT', '__text')]
        tidx = {s['index'] for s in ts}
        ext = [y['name'] for y in ob['symbols'] if y['kind'] == 'SECT' and not y['stab'] and y['ext'] and y['sect'] in tidx]
        und = sorted({y['name'] for y in ob['symbols'] if y['kind'] == 'UNDF' and not y['stab']})
        spans = P.compare_object(img, p, ext)[2] if ts else []
        funcs = collections.Counter(f['verdict'] for f in d['functions'] if f['section'] == P.TEXT)
        c = ctl.get(base, {})
        cv = c.get('V0' if t['driverkit'] else 'V2') if pre == PFX else None
        control = None
        if cv:
            same_inputs = all(old_stage.get(r) == new_stage.get(r) for r in rel)
            control = dict(variant='V0' if t['driverkit'] else 'V2', same_inputs=same_inputs, same_sha=sha(p) == cv['obj_sha256'],
                           changed_inputs=[r for r in rel if old_stage.get(r) != new_stage.get(r)])
        rows.append(dict(source=t['source'], base=base, output=out, diagnostic=(pre == PFX_WS), driverkit=t['driverkit'],
                         obj_sha256=sha(p), verdict=d['object_verdict'], reasons=d['object_reasons'][:6], functions=dict(funcs),
                         spans_equal=sum(1 for s in spans if s.get('equal')), spans=len(spans),
                         undefined_not_in_original=[n for n in und if n not in spc], defined_text_not_in_original=[n for n in ext if n not in spc],
                         sparc_headers=[r for r in rel if '/sparc/' in r], deps=len(rel), control=control))
    D = json.load(open(dj))
    canon = [r for r in rows if not r['diagnostic']]
    ctls = [r for r in canon if r['control']]
    dirs = collections.defaultdict(collections.Counter)
    for r in canon:
        k = os.path.dirname(r['source'][len('07_kernel/src/'):])
        dirs[k]['compiled'] += 1
        dirs[k]['OBJECT_MATCH'] += r['verdict'] == 'OBJECT_MATCH'
    hdr = collections.Counter(h for r in canon for h in r['sparc_headers'])
    S = dict(targets=227, failed_run1=sum(1 for x in D['rows'] if x['rc'] and not x['output'].startswith('stage/' + PFX_WS)),
             compiled=len(canon), object_match=sum(1 for r in canon if r['verdict'] == 'OBJECT_MATCH'),
             functions=dict(sum((collections.Counter(r['functions']) for r in canon), collections.Counter())),
             spans_equal=sum(r['spans_equal'] for r in canon), spans=sum(r['spans'] for r in canon),
             undefined_not_in_original=sum(1 for r in canon if r['undefined_not_in_original']),
             defined_text_not_in_original=sum(1 for r in canon if r['defined_text_not_in_original']),
             controls=len(ctls), controls_same_inputs=sum(1 for r in ctls if r['control']['same_inputs']),
             controls_same_inputs_same_sha=sum(1 for r in ctls if r['control']['same_inputs'] and r['control']['same_sha']),
             controls_changed_inputs_same_sha=sum(1 for r in ctls if not r['control']['same_inputs'] and r['control']['same_sha']),
             by_directory={k: dict(v) for k, v in sorted(dirs.items())}, sparc_headers=dict(hdr.most_common()),
             diagnostic=[dict(output=r['output'], verdict=r['verdict'], functions=r['functions']) for r in rows if r['diagnostic']])
    assert S['controls_same_inputs_same_sha'] == S['controls_same_inputs'], 'a plan 793 control with the same inputs differs'
    tools = {os.path.relpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), x)): sha(os.path.join(os.path.dirname(os.path.abspath(__file__)), x))
             for x in ('m3_sparc_wide.py', 'm0_sparc_opt.py', 'l1_sparc.py', 'sparc_reloc.py', 'macho_obj.py')}
    json.dump(dict(plan=809, run=rid, diag=D['run'], diag_summary=D['summary'], summary=S, rows=rows,
                   stage_manifest_sha256=sha(STAGE + '.manifest.json'), tools=tools,
                   image=dict(path=P.IMG, sha256=P.IMG_SHA)), open(outj, 'w'), indent=1)
    print(json.dumps(S, indent=1))


def main():
    a = sys.argv[1:]
    if a[0] == 'stage':
        cmd_stage()
    elif a[0] == 'cmd1':
        cmd1(a[1])
    elif a[0] == 'diag':
        cmd_diag(a[1], a[2])
    elif a[0] == 'cmd2':
        cmd2(a[1], a[2])
    elif a[0] == 'compare':
        cmd_compare(a[1], a[2], a[3], a[4])
    else:
        raise SystemExit(__doc__)


if __name__ == '__main__':
    main()
