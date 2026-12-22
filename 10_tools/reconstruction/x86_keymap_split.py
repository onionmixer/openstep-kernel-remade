#!/usr/bin/env python3
"""x86_keymap_split.py -- plan 1080 (D410): trial link of the x86 kernel with bsd/dev/i386/PCKeymap.c as an object of its own.  07 is not changed, nothing is booted.

  python3 10_tools/reconstruction/x86_keymap_split.py compile        stage and commands of run m6p1080-x86-a
  python3 10_tools/reconstruction/x86_keymap_split.py link           objects and commands of run m6p1080-x86-ln1 (after the first run is collected)
  python3 10_tools/reconstruction/x86_keymap_split.py compare RECORD

compile: the stage of s6ln-g1a with PCinit.c as Darwin 0.1 has it (without the #import of PCKeymap.c of plan 398); PCKeymap.c with the line of FBConsole.c.
link: the commands of s6p559-ln1 with the s6ln objects, for three kernels: split (the new PCinit.o, and PCKeymap.o right after EventSrcPCPointer.o, Darwin 0.1
conf/files.i386:67), base (the 402 objects as they are) and none (the new PCinit.o, no PCKeymap.o).
"""
import collections, hashlib, json, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import macho_obj

ROOT = os.path.dirname(os.path.dirname(HERE))
B, T = '08_build/runs/', '08_build/runs/tools/'
ORIG = '03_original/x86/binaries/mach_kernel'
DARWIN = '01_resources/upstream/darwin01/kernel/machdep/i386/pc_support/PCinit.c'
PCINIT, KEYMAP, LIKE = 'src/machdep/i386/pc_support/PCinit.c', 'src/bsd/dev/i386/PCKeymap.c', 'src/bsd/dev/i386/FBConsole.c'
RC, RL, OLD, G1 = 'm6p1080-x86-a', 'm6p1080-x86-ln1', 's6p559-ln1', 's6ln-g1a'
OUT = {'PCinit': 'P1080__PCinit.o', 'PCKeymap': 'P1080__PCKeymap.o'}
KINDS = ('split', 'base', 'none')
SECOND = 0x1d58e4                                                                # place of the second copy in the original


def rb(p):
    with open(p, 'rb') as f:
        return f.read()


sha = lambda p: hashlib.sha256(rb(p)).hexdigest()


def compile_lines(cmd):
    """the four commands, from the lines of s6ln-g1a.cmd"""
    L = [l for l in cmd.split('\n') if l.startswith('RUN ')]
    r = []
    for unit, own, like in (('PCinit', PCINIT, PCINIT), ('PCKeymap', KEYMAP, LIKE)):
        m = [l for l in L if l.endswith(' -M src/' + like)]
        c = [l for l in L if ' -c src/' + like + ' -o stage/' in l]
        assert len(m) == len(c) == 1, unit
        r += [m[0].replace('src/' + like, 'src/' + own), c[0].split(' -c src/')[0] + ' -c src/' + own + ' -o stage/' + OUT[unit]]
    return r


def link_lines(cmd, kinds=KINDS):
    """(commands, expected files) of the three kernels, from the lines of s6p559-ln1.cmd"""
    L = [l for l in cmd.split('\n') if l.startswith('RUN ')]
    assert len(L) == 4 and ' -r -o stage/libDriver_kern.o ' in L[0] and ' -r -o stage/libkobjc.o ' in L[1] and L[3] == 'RUN /bin/strip -x -o stage/mach_kernel stage/mach_kernel.sys', 'commands'
    old, ptr = 'src/objs/297__PCinit.o', 'src/objs/293__EventSrcPCPointer.o'
    w = L[2].split()
    assert w.count(old) == w.count(ptr) == w.count('stage/mach_kernel.sys') == 1 and old not in L[0] + L[1], 'objects'
    r, e = L[:2], ['libDriver_kern.o', 'libkobjc.o']
    for k in kinds:
        v = ['stage/%s.sys' % k if x == 'stage/mach_kernel.sys' else x if k == 'base' or x != old else 'src/new/' + OUT['PCinit'] for x in w]
        if k == 'split':
            v.insert(v.index(ptr) + 1, 'src/new/' + OUT['PCKeymap'])
        r += [' '.join(v), 'RUN /bin/strip -x -o stage/%s stage/%s.sys' % (k, k)]
        e += [k + '.sys', k]
    return r, e


def write_new(p, text):
    with open(p, 'x') as f:
        f.write(text)


def cmd_compile():
    st, base = T + RC + '-stage', T + G1 + '-stage'
    assert not os.path.exists(st)
    m = json.load(open(base + '.manifest.json'))
    want = {e[0]: e[2] for e in m['files']}
    assert all(sha(base + '/' + k) == h for k, h in want.items())
    shutil.copytree(base, st, symlinks=True)
    os.remove(st + '/' + PCINIT)
    shutil.copyfile(DARWIN, st + '/' + PCINIT)
    write_new(T + RC + '.cmd', '# %s: plan 1080, PCinit.c of Darwin 0.1 and PCKeymap.c on its own (not 07)\n' % RC + '\n'.join(compile_lines(open(T + G1 + '.cmd').read()) + ['EXPECT ' + x for x in OUT.values()]) + '\n')
    print('stage', len(want), sha(st + '/' + PCINIT)[:8])


def cmd_link():
    s = T + RL + '-src'
    assert not os.path.exists(s)
    j = json.load(open(T + OLD + '.link.json'))
    os.makedirs(s + '/objs')
    os.makedirs(s + '/new')
    for x in j['rows']:
        assert sha(x['obj']) == x['sha256']
        shutil.copyfile(x['obj'], s + x['copy'][3:])
    for x in OUT.values():
        shutil.copyfile(B + RC + '/out/' + x, s + '/new/' + x)
    r, e = link_lines(open(T + OLD + '.cmd').read())
    write_new(T + RL + '.cmd', '# %s: plan 1080, trial link of three kernels (not 07)\n' % RL + '\n'.join(r + ['EXPECT ' + x for x in e]) + '\n')
    print('objects', len(j['rows']), 'commands', len(r), 'longest', max(map(len, r)))


def secs(b, o, skip=()):
    """{section: (address, size, flags, bytes)}"""
    return {s['segname'] + ',' + s['sectname']: (s['addr'], s['size'], s['flags'], None if s['flags'] & 255 == 1 else b[s['offset']:s['offset'] + s['size']]) for s in o['sections'] if s['size'] and s['sectname'] not in skip}


def names(o, ext):
    return collections.Counter((y['name'], y['type'], y['value']) for y in o['symbols'] if not y['stab'] and bool(y['ext']) == ext)


def relocs(o):
    """the relocations, a symbol or a section by its name"""
    Y, Z = o['symbols'], {s['index']: s['sectname'] for s in o['sections']}
    who = lambda r: Y[r['symbolnum']]['name'] if r['extern'] else Z.get(r['symbolnum'])
    return {s['sectname']: [sorted((k, who(r) if k == 'symbolnum' and not r['scattered'] else v) for k, v in r.items()) for r in s['relocs']] for s in o['sections'] if s['relocs']}


def object_checks(new, old, key, orig):
    """the two objects against the accepted PCinit.o and the original"""
    bn, bo, bk = rb(new), rb(old), rb(key)
    n, o, k = map(macho_obj.parse, (bn, bo, bk))
    text = lambda b, x: {q: v[1:] for q, v in secs(b, x).items()}
    a, c, s = text(bn, n), text(bo, o), text(bk, k)
    table = c.pop('__TEXT,__const', (0, 0, None))[2]
    q = [x for x in k['sections'] if x['size']]
    base = {x['sectname']: x['addr'] for x in macho_obj.parse(orig)['sections']}['__const']
    oc = [x for x in macho_obj.parse(orig)['sections'] if x['sectname'] == '__const'][0]
    ob = orig[oc['offset']:oc['offset'] + oc['size']]
    return collections.OrderedDict(
        pcinit_sections_equal=a == c, pcinit_relocations_equal=relocs(n) == relocs(o), pcinit_external_names_equal={(x, t) for x, t, _ in names(n, True)} == {(x, t) for x, t, _ in names(o, True)},
        keymap_only_const=list(s) == ['__TEXT,__const'], keymap_size=s['__TEXT,__const'][0], keymap_align=1 << q[0]['align'], keymap_relocations=len(q[0]['relocs']), keymap_external_names=sum(names(k, True).values()),
        keymap_equals_table=s['__TEXT,__const'][2] == table, places=['%#x' % (base + m.start()) for m in re.finditer(b'(?=' + re.escape(s['__TEXT,__const'][2]) + b')', ob)], local_names=sorted(x for x, _, _ in names(k, False)))


def kernel_checks(split, base, none, orig, old, old_sys, table):
    """split, base, none: (stripped, not stripped) bytes; old, old_sys: those of the earlier link; table: the keymap"""
    p = lambda b: macho_obj.parse(b)
    S, Z = p(split[1]), p(base[1])
    dl, dz = names(S, False), names(Z, False)
    const = lambda b: [x for x in secs(b, p(b)).items() if x[0] == '__TEXT,__const'][0][1]
    count = lambda b: len(re.findall(b'(?=' + re.escape(table) + b')', const(b)[3]))
    return collections.OrderedDict(
        split_equals_original=split[0] == orig, base_equals_earlier_link=base[0] == old and base[1] == old_sys, base_equals_original=base[0] == orig, none_differs=none[0] != orig,
        tables=[count(split[0]), count(base[0]), count(none[0])], const_size=[const(split[0])[1], const(base[0])[1], const(none[0])[1]],
        sys_sections_equal=secs(split[1], S) == secs(base[1], Z), sys_external_names_equal=names(S, True) == names(Z, True),
        sys_local_names_added=sorted((dl - dz).elements()), sys_local_names_gone=sorted((dz - dl).elements()), sys_debug_records=[sum(1 for y in x['symbols'] if y['stab']) for x in (S, Z)], sys_size=[len(split[1]), len(base[1])])


def supported(ob, k):
    """the placement is possible: every prediction of plan 1080.2 to 1080.4"""
    return (all(ob[x] is True for x in ('pcinit_sections_equal', 'pcinit_relocations_equal', 'pcinit_external_names_equal', 'keymap_only_const', 'keymap_equals_table')) and (ob['keymap_size'], ob['keymap_relocations'], ob['keymap_external_names']) == (882, 0, 0)
            and '%#x' % SECOND in ob['places'] and len(ob['places']) == 2 and all(k[x] is True for x in ('split_equals_original', 'base_equals_earlier_link', 'base_equals_original', 'none_differs', 'sys_sections_equal', 'sys_external_names_equal'))
            and k['tables'] == [2, 2, 1] and {n for n, _, _ in k['sys_local_names_added']} <= set(ob['local_names']) and not k['sys_local_names_gone'])


def cmd_compare(out):
    assert out.endswith('.json') and not os.path.exists(out)
    integ = {}
    for r in (RC, RL):
        f = lambda n: rb(B + r + '/' + n)
        st = [l.split() for l in open(B + r + '/out/_log/status')]
        integ[r] = dict(done=os.path.exists(B + r + '/DONE') and not os.path.exists(B + r + '/FAILED'), status=len(st) == sum(l.startswith('RUN ') for l in open(B + r + '/run.cmd')) and all(x[1] == '0' for x in st), command_file=f('run.cmd') == rb(T + r + '.cmd'),
                        inputs=f('input.actual') == f('input.expected') == f('input.actual2'), tools=f('tools.actual') == f('tools.expected'), stderr=[x for x in sorted(os.listdir(B + r + '/out/_log')) if x.endswith('.err') and os.path.getsize(B + r + '/out/_log/' + x)])
    a, b = {e[0]: e[2] for e in json.load(open(T + G1 + '-stage.manifest.json'))['files']}, B + RC + '/src/'
    stage = [k for k, h in a.items() if sha(b + k) != h]
    j = json.load(open(T + OLD + '.link.json'))
    same = all(sha(B + RL + '/' + x['copy']) == x['sha256'] for x in j['rows']) and all(sha(B + RL + '/src/new/' + x) == sha(B + RC + '/out/' + x) for x in OUT.values())
    orig, o = rb(ORIG), B + RL + '/out/'
    old = [x['obj'] for x in j['rows'] if x['source'].endswith('PCinit.c')]
    key = B + RC + '/out/' + OUT['PCKeymap']
    ob = object_checks(B + RC + '/out/' + OUT['PCinit'], old[0], key, orig)
    kc = macho_obj.parse(rb(key))['sections']
    t = [rb(key)[x['offset']:x['offset'] + x['size']] for x in kc if x['size']][0]
    k = kernel_checks(*[(rb(o + n), rb(o + n + '.sys')) for n in KINDS], orig, rb(B + OLD + '/out/mach_kernel'), rb(B + OLD + '/out/mach_kernel.sys'), t)
    ok = (all(v[x] for v in integ.values() for x in ('done', 'status', 'command_file', 'inputs', 'tools')) and stage == [PCINIT] and same and sha(b + PCINIT) == sha(DARWIN))
    rec = dict(plan=1080, decision='D410', runs=[RC, RL], integrity=integ, stage_changed=stage, link_objects_as_recorded=same, objects=ob, kernels=k, placement_supported=ok and supported(ob, k),
               limits='the objects are those of the rebuild s6ln (2026-10-30) but for the two new ones: this is not a rebuild of the present 07; the bytes do not tell which object between EventSrcPCPointer.o and PCexception.o has the second table; not booted',
               inputs={p: sha(p) for p in (ORIG, DARWIN, T + G1 + '.cmd', T + G1 + '-stage.manifest.json', T + OLD + '.cmd', T + OLD + '.link.json', T + RC + '.cmd', T + RL + '.cmd', B + RC + '/output.manifest', B + RL + '/output.manifest', B + OLD + '/output.manifest')},
               tools={x: sha(HERE + '/' + x) for x in ('x86_keymap_split.py', 'macho_obj.py', 'kr_run.py')})
    write_new(out, json.dumps(rec, indent=1) + '\n')
    print(json.dumps(dict(integrity=integ, objects=ob, kernels=k), indent=0))
    print('placement supported:', rec['placement_supported'])
    return rec['placement_supported']


if __name__ == '__main__':
    os.chdir(ROOT)
    a = sys.argv[1:]
    if a in (['compile'], ['link']):
        dict(compile=cmd_compile, link=cmd_link)[a[0]]()
    elif len(a) == 2 and a[0] == 'compare':
        sys.exit(0 if cmd_compare(a[1]) else 1)
    else:
        sys.exit(__doc__)
