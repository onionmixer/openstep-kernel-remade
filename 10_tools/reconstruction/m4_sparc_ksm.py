#!/usr/bin/env python3
"""m4_sparc_ksm.py -- plan 963 (M4-SPARC-33, D277): byte probe of the kern_softint group as two units between the accepted kern_machdep
(0xf0099a24) and next_table (0xf009a098): K1 kern_softint (_softcall, _softint; __data from 0xf0117050) and K2 machdep (_halt_thread ..
_md_do_shutdown with the static prettyPrint at 0xf0099fc8; __data from 0xf01170a8; one local __bss word at 0xf0131498).
Iteration pNN: the candidates scratch/p963/iter/pNN/{kern_softint,machdep}.c added at src/machdep/sparc/ to a copy of m3p961-stage, compiled
with the plan 947 SPARC line of the x86 G1X machdep.c line with the source moved there (-M and compile), one run m4p963-sparc-pNN.  Judged
by unit: gates (sections, sizes, definitions incl. the local text/data/bss symbols), l1_sparc with the sections pinned, the data content;
K2 is 'text and data supported, bss unverified' when only its zero-fill __bss is unverified (plan 920 form, bss relocations present and
equal at the pinned place).  07 unchanged; SPARC only; nothing is accepted here.
  python3 10_tools/reconstruction/m4_sparc_ksm.py stage NN | cmd NN | collect-ok NN COLLECT_OUTPUT | compare NN RECORD.json
"""
import sys, os, json, hashlib, collections, re, shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vmunix as V
import m3_sparc_wide as W
import m4_sparc_mdc as MDC
from m5_sparc_vmkern import obj_symbols

BASE = '08_build/runs/tools/m3p961-stage'
BASE_SHA = 'c3eebf3b61432a8ebdc3abd5ac923b19846fcb4fc006b51ba382fb955ed127b5'
G1X_SHA = 'deaee38697c45688608e96d58892df83eb6420bfb74ced3c90ecffb4a7335cf5'
FP_BASE = '08_build/artifacts/m3p961/tools-post.txt'
REC961 = ('09_validation/reconstruction/m4-sparc-c3-adopt-20261203.json', '9123648b')
MAX_ITER = 8
X86_SRC = 'src/src/machdep/i386/machdep.c'
X86_OUT = 'stage/L2_342__machdep.o'
NEIGHBOURS = (('_check_cpu_subtype', 0xf0099a24), ('_machine_table_setokay', 0xf009a098))   # kern_machdep (plan 950), next_table (plan 957)

U = collections.OrderedDict()
U['kern_softint'] = dict(
    key='K1', rel='src/machdep/sparc/kern_softint.c',
    funcs=[('_softcall', 0xf0099a4c, 316), ('_softint', 0xf0099b88, 132)], local_text=[],
    data=(0xf0117050, (83, 88)), orig_data_len=88,
    data_defs=[('_sccsid', 'SECT', '__data', False, 0), ('_limes_paranoia', 'SECT', '__data', True, 56), ('_softcall_first', 'SECT', '__data', False, 60)],
    bss=None, bss_defs=[],
    content=[(0, b'@(#)kern_softint.c 1.10 91/06/28 Copyr 1985 Sun Micro\0'), (56, b'\0\0\0\1'), (60, b'\0\0\0\1'), (64, b'too many softcalls\0')])
U['machdep'] = dict(
    key='K2', rel='src/machdep/sparc/machdep.c',
    funcs=[('_halt_thread', 0xf0099c0c, 36), ('_reboot_mach', 0xf0099c30, 76), ('_mini_mon', 0xf0099c7c, 312), ('_nmi_prf', 0xf0099db4, 36),
           ('_addupc', 0xf0099dd8, 264), ('_callout_init', 0xf0099ee0, 24), ('_callout_dispatch', 0xf0099ef8, 124), ('_callout_remove', 0xf0099f74, 40),
           ('_halt_cpu', 0xf0099f9c, 44), ('_prettyPrint', 0xf0099fc8, 48), ('_md_prepare_for_shutdown', 0xf0099ff8, 36),
           ('_md_shutdown_devices', 0xf009a01c, 12), ('_system_power_down', 0xf009a028, 28), ('_md_do_shutdown', 0xf009a044, 84)],
    local_text=['_prettyPrint'],
    data=(0xf01170a8, (303, 304)), orig_data_len=304, data_defs=[],
    bss=(0xf0131498, 4), bss_defs=[('_callout_ready', 'SECT', '__bss', False, 0)],
    content=[(0, b'\0'), (8, b'\0'), (16, b'Restart or halt?  Type r to restart,\nor type h to halt.  Type n to cancel.\n\0'), (96, b'restart\0'), (104, b'panic\0'),
             (112, b'\0'), (120, b'\n\0'), (128, b'callout_dispatch\0'), (152, b"It's safe to turn off the computer.\n\0"),
             (192, b"Please wait until it's safe\n to turn off the computer.\n\0"), (248, b"System shutdown.\n It's safe to turn off the computer.\n\0")])
BSS_USERS = ['_callout_init', '_callout_dispatch', '_callout_remove']
BSS_ONLY = ['__DATA,__bss: unverified']
MH_OBJECT = 1


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def vid(nn):
    assert re.match(r'^[0-9]{2}$', nn) and 1 <= int(nn) <= MAX_ITER, nn
    return 'p' + nn


stage = lambda nn: '08_build/runs/tools/m4p963-%s-stage' % vid(nn)
rid = lambda nn: 'm4p963-sparc-%s' % vid(nn)
cand = lambda nn, unit: 'scratch/p963/iter/%s/%s.c' % (vid(nn), unit)
out = lambda nn, unit: 'P963%s__%s__%s.o' % (vid(nn), U[unit]['key'], unit)
collect_path = lambda nn: 'scratch/p963/collect-%s.out' % vid(nn)
fp = lambda nn: ('08_build/artifacts/m4p963/%s-tools-pre.txt' % vid(nn), '08_build/artifacts/m4p963/%s-tools-post.txt' % vid(nn))


# ---- pure parts (tested by test_m4_sparc_ksm.py) ----
def commands_from(g1x_text, nn):
    """[dep K1, compile K1, dep K2, compile K2], [EXPECT K1, EXPECT K2]: the SPARC line of the x86 G1X machdep.c line, source moved."""
    G = [l for l in g1x_text.split('\n') if l.startswith('RUN ') and ' -c ' in l and ' -M ' not in l]
    m = [l for l in G if (' -c %s ' % X86_SRC) in l]
    assert len(m) == 1 and m[0].endswith(' -o ' + X86_OUT), m
    a = m[0].split()
    R, E = [], []
    for unit in U:
        xl = MDC.sparc_x_line(m[0], out(nn, unit))
        b = xl.split()
        assert len(a) == len(b) and [i for i in range(len(a)) if a[i] != b[i]] == [3, 35, len(a) - 1]
        w = list(b)
        w[w.index('-c') + 1] = 'src/' + U[unit]['rel']
        comp = ' '.join(w)
        assert [i for i in range(len(a)) if a[i] != w[i]] == [3, 35, a.index('-c') + 1, len(a) - 1]
        dep = W.dep_line(comp)
        assert dep.split()[-2:] == ['-M', 'src/' + U[unit]['rel']]
        R += [dep, comp]
        E.append('EXPECT ' + out(nn, unit))
    return R, E


def gates(ob, syms, unit, original_names):
    """MH_OBJECT, SPARC big-endian; sections exactly __text (original size), one ordinary __data of an allowed size and, for K2, one zero-fill
    __bss of the original size; text definitions = the original names at their relative places (external) and the listed static ones (local);
    data/bss definitions = the listed ones; others only external undefined (value 0) or external COMMON whose name is an original defined symbol;
    no duplicate names."""
    u = U[unit]
    funcs = u['funcs']
    a0 = funcs[0][1]
    secs = [(s['segname'], s['sectname']) for s in ob['sections']]
    size = {(s['segname'], s['sectname']): s['size'] for s in ob['sections']}
    stype = {(s['segname'], s['sectname']): s.get('flags', 0) & 0xff for s in ob['sections']}
    want = [('__TEXT', '__text'), ('__DATA', '__data')] + ([('__DATA', '__bss')] if u['bss'] else [])
    sec_ok = (sorted(secs) == sorted(want) and len(secs) == len(want) and size[('__TEXT', '__text')] == MDC.size_of(funcs)
              and size[('__DATA', '__data')] in u['data'][1] and stype[('__DATA', '__data')] == 0
              and (not u['bss'] or (size[('__DATA', '__bss')] == u['bss'][1] and stype[('__DATA', '__bss')] == 1)))
    tdefs = sorted(x for x in syms if x[1] == 'SECT' and x[2] == '__text')
    ddefs = sorted(x for x in syms if x[1] == 'SECT' and x[2] in ('__data', '__bss'))
    other_sect = [x for x in syms if x[1] == 'SECT' and x[2] not in ('__text', '__data', '__bss')]
    rest = [x for x in syms if x[1] != 'SECT']
    names = [x[0] for x in syms]
    return collections.OrderedDict(
        mh_object=ob['filetype'] == MH_OBJECT,
        sparc_big_endian=ob['cputype'] == 14 and ob['endian'] in ('big', '>'),
        sections_ok=sec_ok,
        data_size=size.get(('__DATA', '__data')),
        definitions_ok=(tdefs == sorted((n, 'SECT', '__text', n not in u['local_text'], a - a0) for n, a, s in funcs)
                        and ddefs == sorted(u['data_defs'] + u['bss_defs']) and not other_sect),
        others_ok=all((k == 'UNDF' and e and v == 0) or (k == 'COMMON' and e and n in original_names) for n, k, ss, e, v in rest),
        unique_ok=len(names) == len(set(names)),
        commons=sorted(x[0] for x in rest if x[1] == 'COMMON'))


def gate_ok(g):
    return all(v for k, v in g.items() if k not in ('commons', 'data_size'))


def data_check(unit, db, orig):
    """the object's __data against the original interval: the listed contents in place, the bytes = the original's prefix."""
    if db is None:
        return dict(ok=False, length=None)
    content = all(db[k:k + len(s)] == s for k, s in U[unit]['content'])
    prefix = len(db) <= len(orig) and db == orig[:len(db)]
    return dict(ok=bool(content and prefix), length=len(db), content=content, prefix=prefix, uncovered=len(orig) - len(db) if prefix else None,
                uncovered_zero=prefix and orig[len(db):] == b'\0' * (len(orig) - len(db)))


def want_places(unit):
    u = U[unit]
    w = {'__TEXT,__text': hex(u['funcs'][0][1]), '__DATA,__data': hex(u['data'][0])}
    if u['bss']:
        w['__DATA,__bss'] = hex(u['bss'][0])
    return w


def judge(run_ok, dep_ok, compiled, g, l1, placements, functions, unit, global_ok, data_ok, bss_relocs):
    """functions: [{names, section, range, image_range, verdict, bytes, refs_differ, refs_unverified, data_sections (by section name)}]."""
    none = dict(text_data_supported=False, bss_only_unverified=False, supported=False)
    if not run_ok or not global_ok:
        return dict(status='invalid', **none)
    if not dep_ok:
        return dict(status='preprocess failed', **none)
    if not compiled:
        return dict(status='compile failed', **none)
    if not gate_ok(g):
        return dict(status='gate', **none)
    u = U[unit]
    a0 = u['funcs'][0][1]
    want = [(n, [a - a0, a - a0 + s], [a, a + s]) for n, a, s in u['funcs']]
    tf = [f for f in functions if f['section'] == '__TEXT,__text']
    shape = (placements == want_places(unit) and len(tf) == len(u['funcs'])
             and all(n in f['names'] and f['range'] == wr and f['image_range'] == wi for f, (n, wr, wi) in zip(tf, want)))
    clean = all(not f['bytes'] and not f['refs_differ'] and not f['refs_unverified'] for f in functions)
    sup = shape and clean and data_ok and all(f['verdict'] == 'MATCH' for f in functions) and l1['verdict'] == 'OBJECT_MATCH' and l1['reasons'] == []
    bss = False
    if u['bss'] and not sup:
        def unv_ok(f):
            ds = f['data_sections']
            if f['verdict'] == 'MATCH':
                return all(v == 'ok' for v in ds.values()) and '__DATA,__bss' not in ds
            return (f['verdict'] == 'MATCH_UNVERIFIED' and ds.get('__DATA,__bss') == 'unverified'
                    and all(v == 'ok' for s, v in ds.items() if s != '__DATA,__bss'))
        users = sorted(f['names'][0] for f in tf if '__DATA,__bss' in f['data_sections'])
        bss = (shape and clean and data_ok and all(unv_ok(f) for f in functions) and users == sorted(BSS_USERS)
               and bss_relocs >= len(BSS_USERS) and l1['verdict'] == 'NOT_MATCH' and l1['reasons'] == BSS_ONLY)
    td = sup or bss
    return dict(status='supported' if sup else 'text and data supported, bss unverified' if bss else 'not supported',
                text_data_supported=td, bss_only_unverified=bss, supported=sup)


# ---- file parts ----
def commands(nn):
    assert sha(W.G1X_CMD) == G1X_SHA
    return commands_from(open(W.G1X_CMD).read(), nn)


def base_check():
    m = json.load(open(BASE + '.manifest.json'))
    assert sha(BASE + '.manifest.json') == BASE_SHA and m['plan'] == 961
    w = P.walk(BASE)
    assert w == {e[0]: e[2] for e in m['files']} and all(U[u]['rel'] not in w for u in U)
    return w


def stage_check(nn):
    bw = base_check()
    m = json.load(open(stage(nn) + '.manifest.json'))
    w = P.walk(stage(nn))
    added = {U[u]['rel']: sha(cand(nn, u)) for u in U}
    assert set(w) == set(bw) | set(added) and len(set(w)) == len(bw) + 2 and all(w[k] == bw[k] for k in bw) and all(w[k] == h for k, h in added.items())
    assert m == dict(plan=963, iteration=vid(nn), base=BASE, base_manifest_sha256=BASE_SHA, stage=stage(nn), added=added,
                     sources={U[u]['rel']: cand(nn, u) for u in U})
    return w


def cmd_stage(nn):
    base_check()
    st = stage(nn)
    assert not os.path.exists(st) and all(os.path.isfile(cand(nn, u)) for u in U), st
    shutil.copytree(BASE, st, symlinks=False)
    for u in U:
        d = os.path.join(st, U[u]['rel'])
        assert not os.path.exists(d)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copyfile(cand(nn, u), d)
        os.chmod(d, 0o644)
    json.dump(dict(plan=963, iteration=vid(nn), base=BASE, base_manifest_sha256=BASE_SHA, stage=st, added={U[u]['rel']: sha(cand(nn, u)) for u in U},
                   sources={U[u]['rel']: cand(nn, u) for u in U}), open(st + '.manifest.json', 'w'), indent=1)
    w = stage_check(nn)
    print('stage', st, len(w), 'added 2')


def cmd_cmd(nn):
    stage_check(nn)
    runs, exps = commands(nn)
    p = os.path.join('08_build/runs/tools', rid(nn) + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 963 (%s): the kern_softint group byte-probe candidates (K1 kern_softint, K2 machdep) compiled for SPARC (the x86 G1X machdep.c line, '
                'source moved), from %s\n' % (vid(nn), stage(nn)))
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def cmd_collect_ok(nn, path):
    runs, exps = commands(nn)
    rdir = os.path.join('08_build/runs', rid(nn))
    status = [l.split() for l in open(os.path.join(rdir, 'stage', '_log', 'status')).read().splitlines()]
    assert V.status_ok(status, len(runs))
    failed = {i: int(status[i][1]) for i in range(len(status)) if status[i][1] != '0'}
    ok = MDC.collect_ok(open(path).read(), failed, {1: exps[0].split()[1], 3: exps[1].split()[1]})
    print('collect-ok', ok, 'failed', failed)
    sys.exit(0 if ok else 1)


def run_info(nn, runs, exps):
    rdir = os.path.join('08_build/runs', rid(nn))
    chk = collections.OrderedDict()
    chk['no_FAILED'] = not os.path.exists(os.path.join(rdir, 'FAILED'))
    chk['DONE_id'] = open(os.path.join(rdir, 'DONE')).read().split() == [rid(nn), str(len(runs))]
    exp = open(os.path.join(rdir, 'input.expected')).read()
    chk['inputs'] = open(os.path.join(rdir, 'input.actual')).read() == exp == open(os.path.join(rdir, 'input.actual2')).read()
    chk['input_files_now'] = all(sha(os.path.join(rdir, rel)) == h and os.path.getsize(os.path.join(rdir, rel)) == int(sz)
                                 for h, sz, rel in (l.split(' ') for l in exp.split('\n') if l))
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
                h, sz, rel = l.split(' ')
                assert rel not in man
                man[rel] = (h, int(sz))
        outset = sorted(os.path.relpath(os.path.join(dp, f), os.path.join(rdir, 'out')) for dp, ds, fs in os.walk(os.path.join(rdir, 'out')) for f in fs)
        chk['output_manifest'] = (not failed and sorted(x[len('stage/'):] for x in man) == [x for x in outset if x != 'run.json']
                                  and all((sha(os.path.join(rdir, 'out', x[len('stage/'):])), os.path.getsize(os.path.join(rdir, 'out', x[len('stage/'):]))) == man[x] for x in man))
    else:
        files = {os.path.relpath(os.path.join(dp_, f), rdir): (sha(os.path.join(dp_, f)), os.path.getsize(os.path.join(dp_, f)))
                 for dp_, ds, fs in os.walk(os.path.join(rdir, 'stage')) for f in fs}
        chk['stage_manifest'] = V.manifest_ok(open(os.path.join(rdir, 'output.manifest')).read().split('\n'), files)
        chk['failure_shape'] = bool(failed) and os.path.exists(collect_path(nn)) and MDC.collect_ok(open(collect_path(nn)).read(), failed,
                                                                                                   {1: exps[0].split()[1], 3: exps[1].split()[1]})
    return rdir, pub, base, status, chk, failed


def original_ok(O):
    """the units' functions at their original addresses (the static helper has no symbol), contiguous, between the two accepted neighbours;
    the data contents in place; the bss word only referenced by the three callout functions is not checked here (plan 963.1)."""
    ok = all(O.single(n) == a for n, a in NEIGHBOURS)
    allf = U['kern_softint']['funcs'] + U['machdep']['funcs']
    ok = ok and MDC.contiguous(allf) and allf[0][1] == NEIGHBOURS[0][1] + 40 and allf[-1][1] + allf[-1][2] == NEIGHBOURS[1][1]
    for unit in U:
        for n, a, s in U[unit]['funcs']:
            if n in U[unit]['local_text']:
                ok = ok and not any(y['value'] == a for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT')
            else:
                ok = ok and O.single(n) == a
        d = O.img.read(U[unit]['data'][0], U[unit]['orig_data_len'])
        ok = ok and all(d[k:k + len(s)] == s for k, s in U[unit]['content'])
    ok = ok and U['kern_softint']['data'][0] + U['kern_softint']['orig_data_len'] == U['machdep']['data'][0]
    return ok


def compare_unit(nn, unit, O, base, status, run_ok, global_ok, orig_names, j):
    import macho_obj
    u = collections.OrderedDict(source=cand(nn, unit), source_sha256=sha(cand(nn, unit)))
    p = os.path.join(base, out(nn, unit))
    dep_ok = run_ok and status[2 * j][1] == '0'
    compiled = run_ok and status[2 * j + 1][1] == '0' and os.path.isfile(p)
    u['dep_stderr'] = open(os.path.join(base, '_log', '%02d.err' % (2 * j)), 'rb').read().decode('latin1')[:3000]
    u['stderr'] = open(os.path.join(base, '_log', '%02d.err' % (2 * j + 1)), 'rb').read().decode('latin1')[:3000]
    if not compiled:
        u.update(judge(run_ok, dep_ok, False, None, None, None, None, unit, global_ok, False, 0))
        return u
    d = open(p, 'rb').read()
    ob = macho_obj.parse(d)
    u['object'] = [p, sha(p)]
    u['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
    syms = obj_symbols(ob)
    u['symbols'] = sorted(syms)
    g = gates(ob, syms, unit, orig_names)
    u['gates'] = g
    ds = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__DATA', '__data')]
    orig_data = O.img.read(U[unit]['data'][0], U[unit]['orig_data_len'])
    u['data'] = data_check(unit, d[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if ds else None, orig_data)
    sname = {s['index']: '%s,%s' % (s['segname'], s['sectname']) for s in ob['sections']}
    bidx = [s['index'] for s in ob['sections'] if (s['segname'], s['sectname']) == ('__DATA', '__bss')]
    places = {k: int(v, 16) for k, v in want_places(unit).items()}
    c = O.mod.compare(O.img, p, places, None, {'__TEXT,__text'})          # as plan 958: only the text counts as given by symbol
    u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    u['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
    u['sections_l1'] = c.get('sections')
    u['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], image_range=f['image_range'], verdict=f['verdict'],
                           bytes=f['byte_differences'], refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified']),
                           data_sections={sname[k]: v for k, v in sorted(f['data_sections'].items())}) for f in c['functions']]
    tsec = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__TEXT', '__text')][0]
    u['bss_relocs'] = 0
    if bidx:
        import sparc_reloc as R
        for i, r, pair in R.entries(tsec['relocs']):
            if not r.get('extern') and r.get('symbolnum') == bidx[0]:
                u['bss_relocs'] += 1
            elif r.get('scattered') and r.get('value') is not None and any(s['index'] == bidx[0] and s['addr'] <= r['value'] < s['addr'] + s['size'] for s in ob['sections']):
                u['bss_relocs'] += 1
    u.update(judge(run_ok, dep_ok, True, g, u['l1'], u['placements'], u['functions'], unit, global_ok, u['data']['ok'], u['bss_relocs']))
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
    S['previous_ok'] = sha(REC961[0]).startswith(REC961[1])
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'stage_ok', 'fingerprints_ok', 'original_ok', 'previous_ok'))
    orig_names = {y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT'}
    runs, exps = commands(nn)
    rdir, pub, base, status, chk, failed = run_info(nn, runs, exps)
    run_ok = all(chk.values())
    S['run'] = dict(status_lines=status, failed=failed, run_checks=chk, run_ok=run_ok)
    S['units'] = collections.OrderedDict((unit, compare_unit(nn, unit, O, base, status, run_ok, S['global_ok'], orig_names, j)) for j, unit in enumerate(U))
    S['status'] = {k: v['status'] for k, v in S['units'].items()}
    S['text_data_supported'] = all(v['text_data_supported'] for v in S['units'].values())
    here = os.path.dirname(os.path.abspath(__file__))
    files = [BASE + '.manifest.json', stage(nn) + '.manifest.json', FP_BASE, REC961[0], W.G1X_CMD] + [cand(nn, u) for u in U] + list(fp(nn)) + \
        [os.path.join('08_build/runs/tools', rid(nn) + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'output.manifest')] + \
        ([collect_path(nn)] if os.path.exists(collect_path(nn)) else [])
    json.dump(dict(plan=963, decision='D277', iteration=vid(nn), stage=stage(nn), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']), inputs={x: sha(x) for x in files},
                   tools={n: sha(os.path.join(here, n)) for n in ('m4_sparc_ksm.py', 'm4_sparc_mdc.py', 'm5_sparc_vmunix.py', 'm3_sparc_wide.py', 'm5_sparc_vmkern.py',
                                                                  'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); probe stage only, 07 unchanged; the candidates are written from the original bytes '
                          '(K2 on the 07 x86 machdep.c skeleton); the two-unit split is a clue from the data, commons and the accepted neighbours, not a proof '
                          'of the original files; a zero-fill __bss cannot be compared by content; a supported probe is not an acceptance',
                   summary=S), open(outp, 'w'), indent=1)
    print(json.dumps(dict(global_checks=[S[k] for k in ('image_sha_ok', 'stage_ok', 'fingerprints_ok', 'original_ok', 'previous_ok')], run_ok=run_ok, failed=failed,
                          units={k: dict(status=v['status'], sections=v.get('sections'), l1=v.get('l1'), data=v.get('data'), bss_relocs=v.get('bss_relocs'),
                                         gates={a: b for a, b in (v.get('gates') or {}).items()},
                                         functions=[(f['names'], f['verdict'], f['bytes'], f['refs_differ'], f['refs_unverified'], f['data_sections'])
                                                    for f in v.get('functions', [])], stderr=v['stderr'][:1500]) for k, v in S['units'].items()}), indent=1))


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
