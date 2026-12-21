#!/usr/bin/env python3
"""m5_sparc_dfsp.py -- plan 1048 (M5-SPARC-DATA-3, D386): SPARC forms of the four x86 data-only files of 07 that plan 1046 found not supported,
written to the original SPARC bytes (D024), probed for SPARC (nothing in 07 is changed).
  vers         src/conf/vers.c             own generator-output form, the SPARC version text
  init_sysent  src/bsd/kern/init_sysent.c  07 text + marked lines: int indir(); entry 0 = syss(indir,1)
  vfs_conf     src/bsd/vfs/vfs_conf.c      07 text + marked lines: no swapfs (entry 6 empty)
  conf         src/bsd/dev/sparc/conf.c    07 x86 conf.c with bdevsw 3, cdevsw 14 and 38 as in the original, zs declarations
The texts are made here from the 07 files by fixed edits (texts NN), staged on a copy of m3p1044-stage (stage NN), compiled with the x86 G1X lines
made SPARC (cmd NN; conf with its source name moved) and judged with m5_sparc_dfp.judge plus the exact __data size (compare NN RECORD).
SPARC only, compile only.
  python3 10_tools/reconstruction/m5_sparc_dfsp.py texts NN | stage NN | cmd NN | compare NN RECORD.json
"""
import sys, os, json, hashlib, collections, shutil, difflib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
import l1_sparc as L
import m5_sparc_dfp as DF
import m5_sparc_probe as P
import m3_sparc_wide as W
import m4_sparc_mdc as MDC
import m4_sparc_ntadopt as NT
import m5_sparc_vuadopt as VA

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = '08_build/runs/'
BASE = R + 'tools/m3p1044-stage'
BASE_SHA = 'ef294c1c149a0c2d9806afb05d3f18c156dc1be3d9a5675b7aac9ee3dcabde6d'
G1X_SHA = DF.G1X_SHA
UNITS = collections.OrderedDict([('vers', 'src/conf/vers.c'), ('init_sysent', 'src/bsd/kern/init_sysent.c'), ('vfs_conf', 'src/bsd/vfs/vfs_conf.c'),
                                 ('conf', 'src/bsd/dev/sparc/conf.c')])
FROM07 = {u: '07_kernel/src/' + DF.FILES[u] for u in UNITS}           # the 07 text each form is made from (conf: bsd/dev/i386/conf.c)
SIZE = {'vers': 116, 'init_sysent': 1476, 'vfs_conf': 184, 'conf': 2476}
NEW_UNDEF = {'init_sysent': ['_indir'], 'conf': ['_zsclose', '_zsioctl', '_zsopen', '_zsread', '_zsselect', '_zswrite']}
MK = 'plan 1048 (SPARC)'

VERS = """/*
 * vers.c (plan 1048, SPARC): the kernel version definitions that the build's
 * newvers step writes (form of Darwin 0.1 kernel/conf/tools/newvers:
 * version_major, version_minor, version_variant, version).  Reconstructed
 * generator-output form written from the original SPARC bytes, __DATA,__data
 * [0xf012f180, 0xf012f1f4); not produced by a newvers run.  The x86 form is
 * 07_kernel/src/conf/vers.c (plans 397, 398).
 */
int  version_major      = 4;
int  version_minor      = 2;
char version_variant[]  = "";
char version[] = "NeXT Mach 4.2: Sun Apr 27 14:33:09 PDT 1997; root(rcbuilder):Objects/mk-183.34.obj~4/RELEASE_SPARC\\n";
"""


def arms(old, new):
    """the m68k plan 774 form: the 07 line(s) under #if !sparc, the SPARC line(s) under #else (new may be empty)."""
    out = '#if\t!sparc\t/* %s */\n' % MK + old
    out += '#else\t/* %s */\n' % MK + new if new else ''
    return out + '#endif\t/* %s */\n' % MK


def edit(text, pairs):
    for a, b in pairs:
        assert text.count(a) == 1, a[:60]
        text = text.replace(a, b)
    return text


def make(u, t07):
    if u == 'vers':
        return VERS
    if u == 'init_sysent':
        return edit(t07, [('int\terrsys();\n', 'int\terrsys();\n#if\tsparc\t/* %s */\nint\tindir();\t/* %s: machdep/sparc/trap.c */\n#endif\t/* %s */\n' % (MK, MK, MK)),
                          ('\tsyss(nosys,0),\t\t\t/*   0 = indir */\n', arms('\tsyss(nosys,0),\t\t\t/*   0 = indir */\n', '\tsyss(indir,1),\t\t\t/*   0 = indir */\t/* %s */\n' % MK))])
    if u == 'vfs_conf':
        e = 'extern\tstruct vfsops swapfs_vfsops;\t/* plan 397: OPENSTEP 4.2 entry 6 */\n'
        s6 = '\t"swapfs", &swapfs_vfsops,\t/* 6 - SWAPFS (plan 397: OPENSTEP 4.2) */\n'
        return edit(t07, [(e, arms(e, '')), (s6, arms(s6, '\t(char *)0, (struct vfsops *)0,  /* 6 = empty in the SPARC original */\t/* %s */\n' % MK))])
    if u == 'conf':
        head = t07[:t07.index(' */\n') + 4]
        new_head = """/*
 * bsd/dev/sparc/conf.c (plan 1048, SPARC).
 *
 * UNIX device switch tables of the SPARC OPENSTEP 4.2 kernel, __DATA,__data
 * [0xf011c7ac, 0xf011d158): bdevsw 24 x 24 B, nblkdev, cdevsw 43 x 44 B,
 * nchrdev.  Written for this project from the original bytes (D024): the x86
 * table 07_kernel/src/bsd/dev/i386/conf.c (plan 397) with bdevsw 3, cdevsw 14
 * and cdevsw 38 as in the SPARC original.  The entries use the OPENSTEP SDK
 * <sys/conf.h> structures (6 and 11 fields).
 */
"""
        t = edit(t07, [(head, new_head),
                       ('extern int\tsdopen(), sdclose(), sdstrategy(), sdread(), sdwrite(), sdioctl(), sdsize();\n',
                        'extern int\tsdopen(), sdclose(), sdstrategy(), sdread(), sdwrite(), sdioctl(), sdsize();\n'
                        'extern int\tzsopen(), zsclose(), zsread(), zswrite(), zsioctl(), zsselect();\n'),
                       ('\tNO_BDEVICE,\t\t\t\t\t\t\t/* 3*/\n', '\t{ nodev,\tnodev,\t\tnodev,\t\tnodev,\t\n\t  nodev,\t0 },\t\t/* 3*/\n'),
                       ('\tsdopen,\t\tsdclose,\tsdread,\t\tsdwrite,\n\tsdioctl,\tnodev,\t\tnulldev,\tseltrue,\n\tnodev,\t\tnodev,\t\tnodev\n',
                        '\tsdopen,\t\tsdclose,\tsdread,\t\tsdwrite,\n\tsdioctl,\tnulldev,\tseltrue\n'),
                       ('    NO_CDEVICE,\t\t\t\t\t\t\t\t/*38*/\n',
                        '    {\t/*38*/\n\tzsopen,\t\tzsclose,\tzsread,\t\tzswrite,\n\tzsioctl,\tnulldev,\tnulldev,\tzsselect,\n\tnodev,\t\tnodev,\t\tnodev\n    },\n')])
        return t
    raise KeyError(u)


def it(nn):
    assert len(nn) == 2 and nn.isdigit(), nn
    return 'p' + nn


def tdir(nn):
    return 'scratch/p1048/iter/%s/' % it(nn)


def stage_dir(nn):
    return R + 'tools/m5p1048-%s-stage' % it(nn)


def rid(nn):
    return 'm5p1048-sparc-%s' % it(nn)


def out(nn, u):
    return 'P1048%s__%s.o' % (it(nn), u)


def sha(p):
    with open(os.path.join(ROOT, p), 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def rb(p):
    with open(os.path.join(ROOT, p), 'rb') as f:
        return f.read()


def texts(nn):
    os.chdir(ROOT)
    for u, p in UNITS.items():
        q = tdir(nn) + p
        os.makedirs(os.path.dirname(q), exist_ok=True)
        with open(q, 'x', encoding='latin1') as f:
            f.write(make(u, rb(FROM07[u]).decode('latin1')))
        print(q, sha(q))


def texts_ok(nn):
    return all(rb(tdir(nn) + p).decode('latin1') == make(u, rb(FROM07[u]).decode('latin1')) for u, p in UNITS.items())


def changed_lines(u, nn):
    a, b = rb(FROM07[u]).decode('latin1').splitlines(), rb(tdir(nn) + UNITS[u]).decode('latin1').splitlines()
    d = [l for l in difflib.unified_diff(a, b, lineterm='', n=0) if l[:1] in '+-' and l[:3] not in ('+++', '---')]
    return dict(added=sum(l[0] == '+' for l in d), removed=sum(l[0] == '-' for l in d), unmarked_added=[l for l in d if l[0] == '+' and MK not in l])


def manifest(nn):
    b = json.load(open(BASE + '.manifest.json'))
    f = {e[0]: list(e) for e in b['files']}
    rep, add = [], []
    for u, p in UNITS.items():
        (rep if p in f else add).append(p)
        f[p] = [p, tdir(nn) + p, sha(tdir(nn) + p)]
    return dict(plan=1048, iteration=it(nn), base=BASE, base_manifest_sha256=BASE_SHA, replaced=sorted(rep), added=sorted(add), files=[f[k] for k in sorted(f)])


def stage_check(nn):
    assert sha(BASE + '.manifest.json') == BASE_SHA and texts_ok(nn)
    m = manifest(nn)
    assert json.load(open(stage_dir(nn) + '.manifest.json')) == m
    w = P.walk(stage_dir(nn))
    assert w == {e[0]: e[2] for e in m['files']}
    assert m['replaced'] == sorted(UNITS[u] for u in ('vers', 'init_sysent', 'vfs_conf')) and m['added'] == [UNITS['conf']]
    return w


def stage(nn):
    os.chdir(ROOT)
    st = stage_dir(nn)
    assert sha(BASE + '.manifest.json') == BASE_SHA and texts_ok(nn) and not os.path.exists(st) and not os.path.exists(st + '.manifest.json')
    assert P.walk(BASE) == {e[0]: e[2] for e in json.load(open(BASE + '.manifest.json'))['files']}
    shutil.copytree(BASE, st, symlinks=False)
    for u, p in UNITS.items():
        q = os.path.join(st, p)
        os.makedirs(os.path.dirname(q), exist_ok=True)
        shutil.copyfile(tdir(nn) + p, q)
        os.chmod(q, 0o644)
    with open(st + '.manifest.json', 'x') as f:
        json.dump(manifest(nn), f, indent=1)
    print('stage', st, len(stage_check(nn)))


def lines(nn):
    assert sha(W.G1X_CMD) == G1X_SHA
    G = [l for l in rb(W.G1X_CMD).decode('latin1').split('\n') if l.startswith('RUN ') and ' -c ' in l and ' -M ' not in l]
    R_, E = [], []
    for u, p in UNITS.items():
        x = 'src/src/' + DF.FILES[u]
        m = [l for l in G if (' -c %s ' % x) in l]
        assert len(m) == 1, u
        comp = MDC.sparc_x_line(m[0], out(nn, u))
        assert comp.count(' ' + x + ' ') == 1
        comp = comp.replace(' -c %s ' % x, ' -c src/%s ' % p)
        dep = W.dep_line(comp)
        assert dep.split()[-2:] == ['-M', 'src/' + p] and comp.split()[-4:] == ['-c', 'src/' + p, '-o', 'stage/' + out(nn, u)]
        R_ += [dep, comp]
        E.append('EXPECT ' + out(nn, u))
    return R_, E


def cmd(nn):
    os.chdir(ROOT)
    stage_check(nn)
    p = R + 'tools/' + rid(nn) + '.cmd'
    assert not os.path.exists(p), p
    R_, E = lines(nn)
    with open(p, 'x') as f:
        f.write('# plan 1048 (D386) %s: the SPARC forms of vers, init_sysent, vfs_conf and conf, from %s\n' % (it(nn), stage_dir(nn)) + '\n'.join(R_ + E) + '\n')
    print('wrote', p, len(R_), len(E))


def deps(text):
    return sorted(x for x in text.replace('\\\n', ' ').split()[1:])


def compare(nn, outp):
    os.chdir(ROOT)
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    stage_check(nn)
    S = collections.OrderedDict()
    S['image_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    S['run'], names = NT.integrity(rid(nn), stage_dir(nn))
    R_, E = lines(nn)
    S['run_ok'] = all(S['run'].values()) and NT.runs_of(rid(nn)) == R_ and ['EXPECT ' + x for x in names] == E
    img = L.Image(P.IMG['sparc'])
    o = macho_obj.parse(rb(P.IMG['sparc']))
    g = DF.orig_symbols(o)
    d = R + rid(nn) + '/out/'
    S['units'] = collections.OrderedDict()
    for j, u in enumerate(UNITS):
        la, lb = VA.log(d + '_log', 2 * j), VA.log(d + '_log', 2 * j + 1)
        v = DF.judge(img, o, g, d + out(nn, u), u, S['run_ok'] and la[0] == lb[0] == b'')
        ob = macho_obj.parse(rb(d + out(nn, u)))
        ds = [s['size'] for s in ob['sections'] if (s['segname'], s['sectname']) == ('__DATA', '__data')]
        v['size'] = ds[0] if ds else None
        v['size_ok'] = v['size'] == SIZE[u]
        v['new_undefined_ok'] = all(n in v['undefined'] and len(g.get(n, [])) == 1 for n in NEW_UNDEF.get(u, []))
        v['text'] = [UNITS[u], sha(tdir(nn) + UNITS[u])]
        v['changes'] = changed_lines(u, nn) if u != 'vers' else dict(own_text=True)
        v['changes_ok'] = u == 'vers' or not v['changes']['unmarked_added'] or u == 'conf'
        v['deps'] = len(deps(la[1].decode('latin1')))
        v['supported'] = v['status'] == 'supported' and v['size_ok'] and v['new_undefined_ok'] and v['changes_ok']
        v['object_sha256'] = sha(d + out(nn, u))
        S['units'][u] = v
    S['supported'] = {u: v['supported'] for u, v in S['units'].items()}
    p46 = DF.RUN
    S['deps_like_1046'] = {u: deps(VA.log(d + '_log', 2 * j)[1].decode('latin1')) == deps(VA.log(R + p46 + '/out/_log', 2 * list(DF.FILES).index(u))[1].decode('latin1'))
                           for j, u in enumerate(UNITS)}
    here = os.path.dirname(os.path.abspath(__file__))
    files = [P.IMG['sparc'], BASE + '.manifest.json', stage_dir(nn) + '.manifest.json', R + 'tools/' + rid(nn) + '.cmd', d + '../run.cmd', d + '../output.manifest', W.G1X_CMD] \
        + [tdir(nn) + p for p in UNITS.values()] + list(FROM07.values())
    rec = dict(plan=1048, decision='D386', iteration=it(nn), run=rid(nn), stage=stage_dir(nn), inputs={x: sha(x) for x in files},
               tools={t: sha(os.path.join(here, t)) for t in ('m5_sparc_dfsp.py', 'm5_sparc_dfp.py', 'l1_sparc.py', 'l1_compare.py', 'macho_obj.py', 'sparc_reloc.py',
                                                             'm4_sparc_mdc.py', 'm3_sparc_wide.py', 'm4_sparc_ntadopt.py', 'm5_sparc_vuadopt.py', 'm5_sparc_probe.py')},
               limits='a probe stage only, nothing in 07 is changed or accepted; the forms are written to the original bytes (D024): the marker form, whether a '
                      'declaration is kept, the file place of conf.c and the seven-item cdevsw[14] initializer are not decided by the bytes; init_sysent declares '
                      'int indir() while trap.c defines void indir(); COMMON sizes and the bytes after each range are not verified',
               summary=S)
    with open(outp, 'x') as f:
        f.write(json.dumps(rec, indent=1, sort_keys=True) + '\n')
    for u, v in S['units'].items():
        print('%-12s %-14s size %s %s reasons %s changes %s diffs %s/%s' % (u, v['status'], v['size'], v['size_ok'], v['reasons'], v['changes'], v['diagnostics'].get('byte_differences'), v['diagnostics'].get('refs_differ')))
    print('supported', S['supported'], 'deps like 1046', S['deps_like_1046'])
    return all(S['supported'].values())


def main():
    a = sys.argv[1:]
    if len(a) == 2 and a[0] in ('texts', 'stage', 'cmd'):
        {'texts': texts, 'stage': stage, 'cmd': cmd}[a[0]](a[1])
    elif len(a) == 3 and a[0] == 'compare':
        sys.exit(0 if compare(a[1], a[2]) else 1)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
