#!/usr/bin/env python3
"""m5_sparc_dfp.py -- plan 1046 (M5-SPARC-DATA-1, D384): the first SPARC compile of eleven x86 data-only C files of 07 (unchanged), already in
the stage 08_build/runs/tools/m3p1044-stage, and the comparison of each object's __data with the original SPARC kernel at the place its
symbols give.  Commands: the x86 G1X line of each file made a SPARC line (m4_sparc_mdc.sparc_x_line) and its -M line (m3_sparc_wide.dep_line);
one run m5p1046-sparc-d01.  A unit is 'supported' only if: both commands status 0 with empty stderr; no text and no __const; __data placed by
symbol and inside the original __DATA,__data; l1_sparc OBJECT_MATCH; the original external names inside the placed range are exactly the
external names the object defines there; every undefined and COMMON name is once in the original.  The bytes after the range up to the next
original symbol, the COMMON places and the byte differences are diagnostics, not gates (plan 1046.5).  07 unchanged; nothing is accepted.
  python3 10_tools/reconstruction/m5_sparc_dfp.py cmd | compare RECORD.json
"""
import sys, os, json, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
import l1_sparc as L
import m3_sparc_wide as W
import m4_sparc_mdc as MDC

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
IMG = '03_original/sparc/binaries/mach_kernel'
STAGE = '08_build/runs/tools/m3p1044-stage'
RUN = 'm5p1046-sparc-d01'
CMD = '08_build/runs/tools/%s.cmd' % RUN
G1X_SHA = 'deaee38697c45688608e96d58892df83eb6420bfb74ced3c90ecffb4a7335cf5'
FILES = collections.OrderedDict([                     # unit: path under the stage src/ (= 07_kernel/src/), x86 L2 order
    ('init_sysent', 'bsd/kern/init_sysent.c'), ('tty_conf', 'bsd/kern/tty_conf.c'), ('uipc_proto', 'bsd/kern/uipc_proto.c'),
    ('vfs_conf', 'bsd/vfs/vfs_conf.c'), ('in_proto', 'bsd/netinet/in_proto.c'), ('ufs_tables', 'bsd/ufs/ufs_tables.c'),
    ('param', 'conf/param.c'), ('counters', 'kern/counters.c'), ('conf', 'bsd/dev/i386/conf.c'), ('ioconf', 'conf/ioconf.c'),
    ('vers', 'conf/vers.c')])
TAIL_MAX = 64


def sha(p):
    return hashlib.sha256(open(os.path.join(ROOT, p), 'rb').read()).hexdigest()


def out(unit):
    return 'D1046d01__%s.o' % unit


def commands(g1x_text):
    """[dep, compile] per unit and EXPECT per unit, from the x86 G1X line of each file."""
    G = [l for l in g1x_text.split('\n') if l.startswith('RUN ') and ' -c ' in l and ' -M ' not in l]
    R, E = [], []
    for u, p in FILES.items():
        m = [l for l in G if (' -c src/src/%s ' % p) in l]
        assert len(m) == 1, (u, len(m))
        comp = MDC.sparc_x_line(m[0], out(u))
        a, b = m[0].split(), comp.split()
        assert len(a) == len(b) and [(a[i], b[i]) for i in range(len(a)) if a[i] != b[i]] == [('i386', 'sparc'), ('-O3', '-O2'), (a[-1], 'stage/' + out(u))], comp
        dep = W.dep_line(comp)
        assert dep.split()[-2:] == ['-M', 'src/src/' + p]
        R += [dep, comp]
        E.append('EXPECT ' + out(u))
    return R, E


def cmd():
    p = os.path.join(ROOT, CMD)
    if os.path.exists(p):
        raise SystemExit('exists: ' + CMD)
    assert sha(W.G1X_CMD) == G1X_SHA
    R, E = commands(open(os.path.join(ROOT, W.G1X_CMD)).read())
    with open(p, 'x') as f:
        f.write('# plan 1046 (D384): the eleven x86 data-only files of 07 unchanged, compiled for SPARC from %s\n' % STAGE)
        assert all(l.startswith('RUN /bin/cc -arch sparc ') for l in R)
        f.write('\n'.join(R + E) + '\n')
    print('wrote', CMD, len(R), 'RUN', len(E), 'EXPECT')


def status_of(text):
    """{command index: exit status} from out/_log/status ('NN code' per line)."""
    s = {}
    for l in text.split('\n'):
        if l.strip():
            k, v = l.split()
            assert int(k) not in s
            s[int(k)] = int(v)
    return s


def orig_symbols(o):
    g = collections.defaultdict(list)
    for y in o['symbols']:
        if not y['stab']:
            g[y['name']].append(y)
    return g


def judge(img, o, g, path, unit, st_ok):
    """the result of one unit (see the module text)."""
    ob = macho_obj.parse(open(path, 'rb').read())
    secs = {(s['segname'], s['sectname']): s for s in ob['sections']}
    D = secs.get(('__DATA', '__data'))
    OD = next(s for s in o['sections'] if (s['segname'], s['sectname']) == ('__DATA', '__data'))
    pl = L.placements_from_image(img, path)
    r = L.compare(img, path, pl, None, set(pl))
    reasons, diag = [], {}
    if not st_ok:
        reasons.append('commands')
    other = sorted('%s,%s' % k for k, s in secs.items() if s['size'] and k != ('__DATA', '__data'))
    if other:
        reasons.append('sections ' + ','.join(other))
    p = r['placements'].get('__DATA,__data') if D else None
    defs = sorted(y['name'] for y in ob['symbols'] if not y['stab'] and y['ext'] and y['kind'] == 'SECT' and D and y['sect'] == D['index'])
    if not D or not D['size']:
        reasons.append('no __data')
    elif p is None or r['sections']['__DATA,__data']['placement'] != 'given by symbol':
        reasons.append('__data not placed by symbol')
    else:
        if not (OD['addr'] <= p and p + D['size'] <= OD['addr'] + OD['size']):
            reasons.append('__data outside the original __data')
        inside = sorted(n for n, v in g.items() if v[0]['ext'] and v[0]['kind'] == 'SECT' and p <= v[0]['value'] < p + D['size'])
        if inside != defs:
            reasons.append('external names in the range differ')
        diag['inside'] = inside
        nxt = min((v[0]['value'] for v in g.values() if v[0]['kind'] == 'SECT' and v[0]['value'] >= p + D['size']), default=None)
        end = min(nxt, OD['addr'] + OD['size']) if nxt is not None else OD['addr'] + OD['size']
        tail = img.read(p + D['size'], min(end - p - D['size'], TAIL_MAX)) if end > p + D['size'] else b''
        diag.update(place='%#010x' % p, size=D['size'], to_next_symbol=end - p, tail_hex=tail.hex(), tail_zero=not any(tail))
    if r['object_verdict'] != 'OBJECT_MATCH':
        reasons.append('l1: ' + '; '.join(r['object_reasons']))
    und = sorted(y['name'] for y in ob['symbols'] if not y['stab'] and y['ext'] and y['kind'] == 'UNDF')
    com = {y['name']: y['value'] for y in ob['symbols'] if not y['stab'] and y['ext'] and y['kind'] == 'COMMON'}
    missing = sorted(n for n in und + sorted(com) if len(g.get(n, [])) != 1)
    if missing:
        reasons.append('names not once in the original: ' + ','.join(missing))
    secname = {s['index']: s['sectname'] for s in o['sections']}
    diag['commons'] = {n: dict(size=v, original=(secname.get(g[n][0]['sect']) if g.get(n) and g[n][0]['kind'] == 'SECT' else None),
                               address=('%#010x' % g[n][0]['value']) if g.get(n) else None) for n, v in sorted(com.items())}
    ds = r['sections'].get('__DATA,__data', {})                 # l1_sparc lists no functions for a data-only object: the section entry counts
    diag.update(byte_differences=ds.get('byte_differences'), first_differences=ds.get('first_differences'), refs_differ=ds.get('refs_differ'),
                refs_unverified=ds.get('refs_unverified'))
    return dict(status='supported' if not reasons else 'not supported', reasons=reasons, defined=defs, undefined=und, l1=r['object_verdict'],
                l1_reasons=r['object_reasons'], sections={'%s,%s' % k: s['size'] for k, s in sorted(secs.items())}, diagnostics=diag)


def compare(rec_path):
    if os.path.exists(os.path.join(ROOT, rec_path)):
        raise SystemExit('exists: ' + rec_path)
    os.chdir(ROOT)
    rd = '08_build/runs/%s/' % RUN
    E = [l.split()[1] for l in open(rd + 'run.cmd') if l.startswith('EXPECT ')]
    assert E == [out(u) for u in FILES], E
    st = status_of(open(rd + 'out/_log/status').read())
    assert sorted(st) == list(range(2 * len(FILES)))
    img = L.Image(IMG)
    o = macho_obj.parse(open(IMG, 'rb').read())
    g = orig_symbols(o)
    res = collections.OrderedDict()
    for i, u in enumerate(FILES):
        ok = all(st[k] == 0 and os.path.getsize(rd + 'out/_log/%02d.err' % k) == 0 for k in (2 * i, 2 * i + 1))
        res[u] = judge(img, o, g, rd + 'out/' + out(u), u, ok)
        res[u]['object_sha256'] = sha(rd + 'out/' + out(u))
        res[u]['source'] = ['src/' + FILES[u], sha(STAGE + '/src/' + FILES[u]), sha('07_kernel/src/' + FILES[u])]
    tools = {t: sha('10_tools/reconstruction/' + t) for t in ('m5_sparc_dfp.py', 'l1_sparc.py', 'l1_compare.py', 'macho_obj.py', 'sparc_reloc.py', 'm4_sparc_mdc.py', 'm3_sparc_wide.py')}
    rec = dict(plan=1046, decision='D384', run=RUN, stage=STAGE, stage_manifest=sha(STAGE + '.manifest.json'),
               inputs={p: sha(p) for p in (IMG, CMD, rd + 'run.cmd', W.G1X_CMD)}, tools=tools,
               limits='a first compile of the 07 x86 texts unchanged: supported means the object __data equals the original at the place its symbols give; COMMON sizes, alignment and owners, and the bytes after each range, are not verified; nothing is accepted',
               units=res, summary=dict(status={u: v['status'] for u, v in res.items()}, supported=sum(v['status'] == 'supported' for v in res.values())))
    with open(rec_path, 'x') as f:
        f.write(json.dumps(rec, indent=1, sort_keys=True) + '\n')
    for u, v in res.items():
        print('%-12s %-14s %s %s' % (u, v['status'], v['reasons'], {k: v['diagnostics'].get(k) for k in ('size', 'to_next_symbol', 'byte_differences', 'first_differences', 'refs_differ', 'tail_zero')}))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['cmd']:
        cmd()
    elif len(a) == 2 and a[0] == 'compare':
        compare(a[1])
    else:
        raise SystemExit(__doc__)
