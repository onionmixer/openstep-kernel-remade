#!/usr/bin/env python3
"""m4_sparc_libc.py -- plan 932 (M4-SPARC-2, D238): probe of the six SPARC kernel libc functions _index, _strcat, _strrchr, _strchr,
_memchr and _strncat with the x86 07 C sources (07_kernel/src/machdep/i386/libc/*.c, Darwin 0.1 text) compiled for SPARC from the stage
m3p930-stage with two flag sets: k = the SPARC kernel C flags (D183) and x = the x86 libc flags of the G1X lines.  A failed compile
leaves the run unpublished (kr_run), so the objects of an unpublished run are read from its stage after the full manifest check.
07 unchanged; SPARC only; nothing is accepted here.
  python3 10_tools/reconstruction/m4_sparc_libc.py cmd | collect-ok ID COLLECT_OUTPUT | compare RECORD.json
"""
import sys, os, json, hashlib, collections, re

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vmunix as V
import m3_sparc_wide as W
from m5_sparc_vmkern import obj_symbols

STAGE = '08_build/runs/tools/m3p930-stage'
STAGE_SHA = 'd8dbc661dc6a67e076683395dce0455ac61e7811ded9f753c01b61dfc56c044b'
G1X_SHA = 'deaee38697c45688608e96d58892df83eb6420bfb74ced3c90ecffb4a7335cf5'
FP_BASE = ('08_build/artifacts/m3p930/tools-post.txt', '999e65712e5d2fc67aa63da8e766b14f14df8637ee404e6e42ae4bf46995d8e7')
FP932 = ('08_build/artifacts/m4p932/tools-pre.txt', '08_build/artifacts/m4p932/tools-post.txt')
IDS = ('k', 'x')
RID = 'm4p932-sparc-%s'
COLLECT = 'scratch/p932/collect-%s.out'
KOPT = ['-g', '-O2', '-fno-omit-frame-pointer']                     # D183
XOPT = ['-g', '-O4', '-fno-omit-frame-pointer', '-funroll-all-loops']   # the x86 libc group of the G1X lines (memchr without the last)
# (source stem, x86 key, symbol, original address, original size, 07 SHA, x86 G1 object SHA); plan 932.1
UNITS = [('index', 'L2_019', '_index', 0xf0005248, 48, 'edcc1e23e58d421d3de5d60345d83f5290af16aa094356e552702441899603d2',
          'b59def0a0d5e3d82434b1dda1549ccdcf008c4c2e448e598741111639f93f4e4'),
         ('strcat', 'L2_015', '_strcat', 0xf0005278, 80, '77a7ae91d7c49858f07e716e4c4568db135fa18f9c98f246554522e8c5e7d309',
          'd40642ac1653be39f425219a799f09cc9638926805f2d51641e41de33be2fd88'),
         ('strrchr', 'L2_011', '_strrchr', 0xf00052c8, 52, '285b129f749a3f5d6e18819f1b249898951e79011fb9d3ec524411132c2a2533',
          'ff3fe1435174a1ffa69427382af963c571732364840ae7b9d05159f6af319ffc'),
         ('strchr', 'L2_010', '_strchr', 0xf00052fc, 48, 'f3b7ee0f41fd81a13b4f919eec5308a8a762baf6ae2a6d983bb0104346be05eb',
          '11b83fb7d60c7bd32d0d980b487330ed293c33aeff31f94e886167d927853a87'),
         ('memchr', 'L2_008', '_memchr', 0xf0005ea4, 68, 'c4b34403ee290a90ffa67019ec3b4e9faa0241b0a5c85bd3d9bec810b6110932',
          'c1a1bf542f798d22addc27003f4e686e9d8fc7ad213d71e23e70d4f59cad7a4e'),
         ('strncat', 'L2_016', '_strncat', 0xf0005ee8, 96, 'fca3c8b0285cd08ffb9cc35dafbb23951c00d976b5620d370d4f8a8d6af0fee5',
          '37902b5f66d0ebe2b5b68f627a93c67642a184b172f00c5a8a361e653eca15b3')]
SRC = lambda stem: 'src/machdep/i386/libc/%s.c' % stem
X86_OBJ = lambda key, stem: '08_build/runs/s6ln-g1a/out/%s__%s.o' % (key, stem)
OUT = lambda vid, key, stem: 'P932%s__%s__%s.o' % (vid, key, stem)
DATA_NOTE = {'strncat': '__data SCCS "@(#)strncat.c 1.5 88/02/08 SMI" at 0xf010a7a0 not in the candidate'}
FAIL_CMD = re.compile(r'command (\d+) exit ([1-9][0-9]*)$')
FAIL_EXP = re.compile(r'EXPECT (\S+) missing, empty or not Mach-O$')
MH_OBJECT = 1


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m4_sparc_libc.py) ----
def sparc_libc_line(x86_line, vid, out):
    """the SPARC compile line for an x86 G1X libc line: -arch i386 -> sparc; the optimisation group kept (x) or the D183 group (k)."""
    w = x86_line.split()
    assert w[:4] == ['RUN', '/bin/cc', '-arch', 'i386'] and w.count('-c') == 1 and w[-2] == '-o' and w.index('-c') + 4 == len(w)
    i = w.index('-g')
    c = w.index('-c')
    group = w[i:c]
    assert w.count('-g') == 1 and group in (XOPT, XOPT[:3]), group
    n = w[:3] + ['sparc'] + w[4:i] + (KOPT if vid == 'k' else group) + w[c:-1] + ['stage/' + out]
    assert vid in IDS
    return ' '.join(n)


def collect_ok(text, compile_failed):
    """the kr_run collect output of a run whose failures are exactly the compile commands {index: output} given (none: success text);
    -M commands (even indices) must not fail."""
    L = [l.strip() for l in text.split('\n') if l.strip()]
    if not compile_failed:
        return not L or L[0] != 'COLLECT FAILED'
    if not L or L[0] != 'COLLECT FAILED':
        return False
    cmds, exps, other = {}, [], []
    for l in L[1:]:
        a, b = FAIL_CMD.match(l), FAIL_EXP.match(l)
        if a:
            cmds[int(a.group(1))] = a.group(2)
        elif b:
            exps.append(b.group(1))
        else:
            other.append(l)
    return (not other and sorted(cmds) == sorted(compile_failed) and all(k % 2 == 1 for k in cmds)
            and sorted(exps) == sorted(compile_failed.values()) and len(exps) == len(set(exps)))


def gates(ob, syms, name, size):
    """MH_OBJECT; sections exactly one __TEXT,__text of size; non-STABS symbols exactly (name, SECT, __text, external, 0)."""
    return dict(mh_object=ob['filetype'] == MH_OBJECT,
                sections_ok=[(s['segname'], s['sectname'], s['size']) for s in ob['sections']] == [('__TEXT', '__text', size)],
                size_only=(len(ob['sections']) == 1 and (ob['sections'][0]['segname'], ob['sections'][0]['sectname']) == ('__TEXT', '__text')
                           and ob['sections'][0]['size'] not in (0, size)),
                symbols_ok=sorted(syms) == [(name, 'SECT', '__text', True, 0)])


def judge(run_ok, compiled, g, l1, placements, functions, addr, size, global_ok):
    if not run_ok or not global_ok:
        return dict(status='invalid', supported=False)
    if not compiled:
        return dict(status='compile failed', supported=False)
    if not (g['mh_object'] and g['symbols_ok']) or not (g['sections_ok'] or g['size_only']):
        return dict(status='invalid', supported=False)
    if g['size_only']:
        return dict(status='not supported', supported=False)
    f = functions
    sup = (placements == {'__TEXT,__text': hex(addr)} and len(f) == 1 and f[0]['range'] == [0, size] and f[0]['image_range'] == [addr, addr + size]
           and f[0]['verdict'] == 'MATCH' and not f[0]['bytes'] and not f[0]['refs_differ'] and not f[0]['refs_unverified']
           and l1['verdict'] == 'OBJECT_MATCH' and l1['reasons'] == [])
    return dict(status='supported' if sup else 'not supported', supported=sup)


# ---- file parts ----
def x86_lines():
    assert sha(W.G1X_CMD) == G1X_SHA
    g = [l for l in open(W.G1X_CMD).read().split('\n') if l.startswith('RUN ') and ' -c ' in l and ' -M ' not in l]
    out = {}
    for stem, key, *_ in UNITS:
        m = [l for l in g if ' -c src/%s ' % SRC(stem) in l]
        assert len(m) == 1 and m[0].endswith(' -o stage/%s__%s.o' % (key, stem)), stem
        out[stem] = m[0]
    return out


def commands(vid):
    X = x86_lines()
    runs, exps = [], []
    for stem, key, *_ in UNITS:
        c = sparc_libc_line(X[stem], vid, OUT(vid, key, stem))
        a, b = X[stem].split(), c.split()
        diff = [i for i in range(min(len(a), len(b))) if a[i] != b[i]]
        if vid == 'x':
            assert len(a) == len(b) and diff == [3, len(a) - 1], (stem, diff)
        runs += [W.dep_line(c), c]
        exps.append('EXPECT ' + OUT(vid, key, stem))
    return runs, exps


def stage_check():
    m = json.load(open(STAGE + '.manifest.json'))
    assert sha(STAGE + '.manifest.json') == STAGE_SHA
    w = P.walk(STAGE)
    assert w == {e[0]: e[2] for e in m['files']}, 'stage differs from its manifest'
    for stem, key, name, addr, size, msha, xsha in UNITS:
        assert w[SRC(stem)] == msha == sha('07_kernel/' + SRC(stem)), stem
    return w


def cmd_cmd():
    stage_check()
    for vid in IDS:
        runs, exps = commands(vid)
        p = os.path.join('08_build/runs/tools', RID % vid + '.cmd')
        assert not os.path.exists(p), p
        with open(p, 'w') as f:
            f.write('# plan 932 (%s): the six x86 07 libc C files compiled for SPARC (%s), -M then compile per file, from %s\n'
                    % (vid, 'D183 kernel flags' if vid == 'k' else 'the x86 libc flags of the G1X lines', STAGE))
            f.write('\n'.join(runs + exps) + '\n')
        print(p, len(runs), len(exps))


def run_info(vid, runs, exps):
    rid = RID % vid
    rdir = os.path.join('08_build/runs', rid)
    chk = collections.OrderedDict()
    chk['no_FAILED'] = not os.path.exists(os.path.join(rdir, 'FAILED'))
    chk['DONE_id'] = open(os.path.join(rdir, 'DONE')).read().split() == [rid, str(len(runs))]
    exp = open(os.path.join(rdir, 'input.expected')).read()
    chk['inputs'] = open(os.path.join(rdir, 'input.actual')).read() == exp == open(os.path.join(rdir, 'input.actual2')).read()
    chk['input_files_now'] = all(sha(os.path.join(rdir, rel)) == h and os.path.getsize(os.path.join(rdir, rel)) == int(sz)
                                 for h, sz, rel in (l.split(' ') for l in exp.split('\n') if l))
    chk['tools'] = open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read() == open(V.TOOLS_REF).read()
    chk['prepare_src'] = os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == STAGE
    chk['regular_only'] = open(os.path.join(rdir, 'nonregular')).read() == '' and open(os.path.join(rdir, 'hardlinks')).read() == ''
    rc = open(os.path.join(rdir, 'run.cmd')).read().split('\n')
    chk['run_line'] = [l for l in rc if l.startswith('RUN ')] == runs and [l for l in rc if l.startswith('EXPECT ')] == exps
    chk['cmd_file'] = open(os.path.join('08_build/runs/tools', rid + '.cmd')).read().split('\n')[1:-1] == runs + exps
    pub = os.path.isdir(os.path.join(rdir, 'out'))
    base = os.path.join(rdir, 'out' if pub else 'stage')
    status = [l.split() for l in open(os.path.join(base, '_log', 'status')).read().splitlines()]
    chk['status_lines'] = V.status_ok(status, len(runs))
    chk['dep_lines_ok'] = all(status[i][1] == '0' for i in range(0, len(status), 2)) if chk['status_lines'] else False
    failed = {i: exps[i // 2].split()[1] for i in range(1, len(status), 2) if status[i][1] != '0'} if chk['status_lines'] else {}
    if pub:
        man = {}
        for l in open(os.path.join(rdir, 'output.manifest')).read().split('\n'):
            if l.strip():
                h, sz, rel = l.split(' ')
                assert rel not in man, ('duplicate manifest entries', rel)
                man[rel] = (h, int(sz))
        outset = sorted(os.path.relpath(os.path.join(dp, f), os.path.join(rdir, 'out')) for dp, ds, fs in os.walk(os.path.join(rdir, 'out')) for f in fs)
        chk['output_manifest'] = (not failed and sorted(x[len('stage/'):] for x in man) == [x for x in outset if x != 'run.json']
                                  and all((sha(os.path.join(rdir, 'out', x[len('stage/'):])), os.path.getsize(os.path.join(rdir, 'out', x[len('stage/'):]))) == man[x] for x in man)
                                  and all('stage/' + e.split()[1] in man for e in exps))
    else:
        files = {os.path.relpath(os.path.join(dp_, f), rdir): (sha(os.path.join(dp_, f)), os.path.getsize(os.path.join(dp_, f)))
                 for dp_, ds, fs in os.walk(os.path.join(rdir, 'stage')) for f in fs}
        chk['stage_manifest'] = V.manifest_ok(open(os.path.join(rdir, 'output.manifest')).read().split('\n'), files)
        chk['failure_shape'] = bool(failed) and collect_ok(open(COLLECT % vid).read(), failed)
    logs = {k: dict(err=sha(os.path.join(base, '_log', '%02d.err' % k)), out=sha(os.path.join(base, '_log', '%02d.out' % k))) for k in range(len(status))}
    return rdir, pub, base, status, chk, logs, failed


def cmd_compare(out):
    import macho_obj
    assert out.endswith('.json') and not os.path.exists(out), out
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    try:
        stage_check()
        S['stage_ok'] = True
    except AssertionError:
        S['stage_ok'] = False
    S['references_ok'] = all(sha(X86_OBJ(key, stem)) == xsha for stem, key, name, addr, size, msha, xsha in UNITS) and sha(FP_BASE[0]) == FP_BASE[1]
    fp = [open(x).read() for x in FP932]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP_BASE[0]).read()
    S['original_ok'] = all(O.single(name) == addr and O.extent(addr) == size for stem, key, name, addr, size, msha, xsha in UNITS)
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'stage_ok', 'references_ok', 'fingerprints_ok', 'original_ok'))
    objs = {}
    for vid in IDS:
        runs, exps = commands(vid)
        rdir, pub, base, status, chk, logs, failed = run_info(vid, runs, exps)
        R = collections.OrderedDict(run=RID % vid, published=pub, status=status, run_checks=chk, failed_compiles=failed, logs=logs)
        run_ok = all(chk.values())
        U = collections.OrderedDict()
        for i, (stem, key, name, addr, size, msha, xsha) in enumerate(UNITS):
            u = collections.OrderedDict()
            p = os.path.join(base, OUT(vid, key, stem))
            compiled = run_ok and status[2 * i + 1][1] == '0' and os.path.isfile(p)
            u['stderr'] = open(os.path.join(base, '_log', '%02d.err' % (2 * i + 1)), 'rb').read().decode('latin1')
            u['dep_stderr_empty'] = open(os.path.join(base, '_log', '%02d.err' % (2 * i)), 'rb').read() == b''
            if compiled:
                d = open(p, 'rb').read()
                ob = macho_obj.parse(d)
                u['object'] = [p, sha(p)]
                objs[(vid, stem)] = u['object'][1]
                u['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
                syms = obj_symbols(ob)
                u['symbols'] = sorted(syms)
                g = gates(ob, syms, name, size)
                u['gates'] = g
                pl = O.mod.placements_from_image(O.img, p)
                pin = {'__TEXT,__text': addr}
                u['placement_from_name'] = {k: hex(v) for k, v in pl.items()}
                c = O.mod.compare(O.img, p, {k: v for k, v in pin.items()}, None, set(pin))
                u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
                u['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
                u['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], image_range=f['image_range'], verdict=f['verdict'],
                                       bytes=f['byte_differences'], refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified'])) for f in c['functions']]
                j = judge(run_ok, True, g, u['l1'], u['placements'], u['functions'], addr, size, S['global_ok'] and {k: v for k, v in pl.items()} == pin)
                u.update(j)
                if not u['supported'] and g['mh_object']:
                    fr = P.func_report(O, p, None)
                    u['func_report'] = {n: dict(size=x['size'], extent=x['extent'], verdict=x['verdict'], status=x['status'], bytes=x['byte_differences'],
                                                refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified'])) for n, x in sorted(fr.items())}
            else:
                u.update(judge(run_ok, False, None, None, None, None, addr, size, S['global_ok']))
            if stem in DATA_NOTE:
                u['data_note'] = DATA_NOTE[stem]
                if u['supported']:
                    u['status'] = 'text supported, __data SCCS not included'
            U[stem] = u
        R['units'] = U
        S[vid] = R
    S['same_object_k_x'] = {stem: (objs.get(('k', stem)) == objs.get(('x', stem))) if ('k', stem) in objs and ('x', stem) in objs else None for stem, *_ in UNITS}
    S['supported'] = {vid: [stem for stem, *_ in UNITS if S[vid]['units'][stem]['supported']] for vid in IDS}
    S['statuses'] = {vid: {stem: S[vid]['units'][stem]['status'] for stem, *_ in UNITS} for vid in IDS}
    here = os.path.dirname(os.path.abspath(__file__))
    files = [STAGE + '.manifest.json', W.G1X_CMD, FP_BASE[0]] + list(FP932) + ['07_kernel/' + SRC(u[0]) for u in UNITS] + [X86_OBJ(u[1], u[0]) for u in UNITS]
    for vid in IDS:
        files += [os.path.join('08_build/runs/tools', RID % vid + '.cmd'), os.path.join('08_build/runs', RID % vid, 'run.cmd'),
                  os.path.join('08_build/runs', RID % vid, 'output.manifest')]
        if os.path.exists(COLLECT % vid):
            files.append(COLLECT % vid)
    json.dump(dict(plan=932, decision='D238', stage=STAGE, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']), inputs={x: sha(x) for x in files},
                   tools={n: sha(os.path.join(here, n)) for n in ('m4_sparc_libc.py', 'm5_sparc_vmunix.py', 'm3_sparc_wide.py', 'm5_sparc_vmkern.py',
                                                                  'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); 07 unchanged; candidates are the x86 07 libc C files (Darwin 0.1 text); '
                          'a supported probe is not an acceptance; strncat\'s __data SCCS string is not covered; byte agreement does not fix the source',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict(global_ok=S['global_ok'], statuses=S['statuses'], supported=S['supported'], same_object_k_x=S['same_object_k_x'],
                          runs={vid: dict(published=S[vid]['published'], failed=S[vid]['failed_compiles'], checks_ok=all(S[vid]['run_checks'].values())) for vid in IDS}),
                     indent=1))


def main():
    a = sys.argv[1:]
    if a == ['cmd']:
        cmd_cmd()
    elif len(a) == 3 and a[0] == 'collect-ok':
        assert a[1] in IDS
        runs, exps = commands(a[1])
        st = os.path.join('08_build/runs', RID % a[1], 'stage', '_log', 'status')
        status = [l.split() for l in open(st).read().splitlines()]
        failed = {i: exps[i // 2].split()[1] for i in range(1, len(status), 2) if status[i][1] != '0'}
        ok = V.status_ok(status, len(runs)) and all(status[i][1] == '0' for i in range(0, len(status), 2)) and collect_ok(open(a[2]).read(), failed)
        print('failed compiles', failed)
        sys.exit(0 if ok else 1)
    elif len(a) == 2 and a[0] == 'compare':
        cmd_compare(a[1])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
