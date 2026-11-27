#!/usr/bin/env python3
"""m4_sparc_mdc.py -- plan 947 (M4-SPARC-17, D260): probe of seven small machine-dependent C units of the SPARC middle range
(checksum_16, kern_machdep, vm_machdep, in_cksum, ufs_machdep, mem, cons) with the 07 x86 files (07_kernel/src/machdep/i386/<unit>.c, variant
x) and the 07 m68k files (07_kernel/src/machdep/m68k/<unit>.c, variant m) compiled unchanged for SPARC with the kernel C flags (D183) in the
probe stage m4p947-stage (= m3p946-stage + the seven m68k files).  One run m4p947-sparc (28 RUN: -M + compile per file).  A failed command
leaves the run unpublished (kr_run); its objects are then read from its stage after the full manifest check; a -M failure is allowed only
when the same file's compile fails too.  07 unchanged; SPARC only; nothing is accepted here.
  python3 10_tools/reconstruction/m4_sparc_mdc.py stage | cmd | collect-ok COLLECT_OUTPUT | compare RECORD.json
"""
import sys, os, json, hashlib, collections, re, shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vmunix as V
import m3_sparc_wide as W
from m5_sparc_vmkern import obj_symbols

BASE = '08_build/runs/tools/m3p946-stage'
BASE_SHA = '48e79644fa66fb5faba0082b87c21aac896a0306fd3b49186d898f9d7262c197'    # plan 946 stage manifest
STAGE = '08_build/runs/tools/m4p947-stage'
G1X_SHA = 'deaee38697c45688608e96d58892df83eb6420bfb74ced3c90ecffb4a7335cf5'
FP_BASE = '08_build/artifacts/m3p946/tools-post.txt'
FP947 = ('08_build/artifacts/m4p947/tools-pre.txt', '08_build/artifacts/m4p947/tools-post.txt')
RID = 'm4p947-sparc'
COLLECT = 'scratch/p947/collect.out'
VARS = ('x', 'm')
KOPT = W.KERNEL_OPT.split()                                              # D183
# (unit, x86 G1X key, [(name, original address, original size)]); plan 947.1
UNITS = [('checksum_16', 'L2_026', [('_checksum_16', 0xf00976e4, 96)]),
         ('kern_machdep', 'L2_002', [('_check_cpu_subtype', 0xf0099a24, 20), ('_grade_cpu_subtype', 0xf0099a38, 20)]),
         ('vm_machdep', 'L2_321', [('_pagemove', 0xf00aa288, 28)]),
         ('in_cksum', 'L2_177', [('_in_cksum', 0xf0098e88, 408)]),
         ('ufs_machdep', 'L2_165', [('_allocbuf', 0xf00aa2a4, 464), ('_bfree', 0xf00aa474, 16)]),
         ('mem', 'L2_176', [('_mmread', 0xf00b2388, 32), ('_mmwrite', 0xf00b23a8, 32), ('_mmrw', 0xf00b23c8, 520)]),
         ('cons', 'L2_197', [('_cnopen', 0xf00b1870, 428), ('_cnread', 0xf00b1a1c, 80), ('_cnwrite', 0xf00b1a6c, 80), ('_cnioctl', 0xf00b1abc, 208),
                             ('_cnselect', 0xf00b1b8c, 80), ('_cngetc', 0xf00b1bdc, 20), ('_cnputc', 0xf00b1bf0, 28)])]
ARCH = {'x': 'i386', 'm': 'm68k'}
SRC = lambda var, unit: 'src/machdep/%s/%s.c' % (ARCH[var], unit)
OUT = lambda var, key, unit: 'P947%s__%s__%s.o' % (var, key, unit)
FAIL_CMD = re.compile(r'command (\d+) exit ([1-9][0-9]*)$')
FAIL_EXP = re.compile(r'EXPECT (\S+) missing, empty or not Mach-O$')
MH_OBJECT = 1


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m4_sparc_mdc.py) ----
def size_of(funcs):
    return sum(s for n, a, s in funcs)


def contiguous(funcs):
    return all(funcs[k][1] + funcs[k][2] == funcs[k + 1][1] for k in range(len(funcs) - 1))


def sparc_x_line(x86_line, out):
    """the SPARC compile line for an x86 G1X line: sparc_line where the x86 kernel group is there; otherwise (kern_machdep) only -arch and
    the output, after checking that the group already is the D183 group."""
    w = x86_line.split()
    assert w[:4] == ['RUN', '/bin/cc', '-arch', 'i386'] and w.count('-c') == 1 and w[-2] == '-o' and w.index('-c') + 4 == len(w)
    if (' %s ' % W.TRIPLE) in x86_line:
        return W.sparc_line(w, False, 'stage/' + out)
    i = w.index('-g')
    assert w[i:i + 3] == KOPT and w.count('-g') == 1 and w.index('-c') == i + 3, w[i:w.index('-c')]
    return ' '.join(w[:3] + ['sparc'] + w[4:-1] + ['stage/' + out])


def m_line(x_line, unit, out):
    """the m68k file with the SPARC line of the same unit: only the -c source and the output change."""
    a = ' -c src/%s ' % SRC('x', unit)
    assert x_line.count(a) == 1 and x_line.endswith(' -o stage/' + OUT('x', UNIT_KEY[unit], unit))
    return x_line.replace(a, ' -c src/%s ' % SRC('m', unit))[:-len(OUT('x', UNIT_KEY[unit], unit))] + out


UNIT_KEY = {u: k for u, k, f in UNITS}


def collect_ok(text, failed, outputs):
    """the kr_run collect output against the failed command indices {index: rc} of the status file: success text when none failed; otherwise
    'COLLECT FAILED', one 'command N exit RC' line per failed index, one EXPECT line per failed compile (odd index) output, nothing else;
    a failed -M (even index) only with its compile (index + 1) failed too.  outputs: {compile index: EXPECT name}."""
    L = [l.strip() for l in text.split('\n') if l.strip()]
    if not failed:
        return not L or L[0] != 'COLLECT FAILED'
    if not L or L[0] != 'COLLECT FAILED':
        return False
    if any(k % 2 == 0 and k + 1 not in failed for k in failed):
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
    want_exp = sorted(outputs[k] for k in failed if k % 2 == 1)
    return not other and cmds == {k: str(v) for k, v in failed.items()} and sorted(exps) == want_exp and len(exps) == len(set(exps))


def gates(ob, syms, funcs, original_names):
    """MH_OBJECT, SPARC big-endian; exactly one section __TEXT,__text of the original size; text definitions = the original names at their
    original relative places (nothing else defined); other symbols only external undefined (value 0) or external COMMON whose name is an
    original defined symbol; no duplicate names."""
    a0 = funcs[0][1]
    want_def = sorted((n, 'SECT', '__text', True, a - a0) for n, a, s in funcs)
    defs = sorted(x for x in syms if x[1] == 'SECT')
    rest = [x for x in syms if x[1] != 'SECT']
    names = [x[0] for x in syms]
    commons = sorted(x[0] for x in rest if x[1] == 'COMMON')
    return collections.OrderedDict(
        mh_object=ob['filetype'] == MH_OBJECT,
        sparc_big_endian=ob['cputype'] == 14 and ob['endian'] in ('big', '>'),
        sections_ok=[(s['segname'], s['sectname'], s['size']) for s in ob['sections']] == [('__TEXT', '__text', size_of(funcs))],
        definitions_ok=defs == want_def,
        others_ok=all((k == 'UNDF' and e and v == 0) or (k == 'COMMON' and e and n in original_names) for n, k, ss, e, v in rest),
        unique_ok=len(names) == len(set(names)),
        commons=commons)


def judge(run_ok, dep_ok, compiled, g, l1, placements, functions, funcs, global_ok):
    if not run_ok or not global_ok:
        return dict(status='invalid', supported=False)
    if not dep_ok:
        return dict(status='preprocess failed', supported=False)
    if not compiled:
        return dict(status='compile failed', supported=False)
    if not all(v for k, v in g.items() if k != 'commons'):
        return dict(status='gate', supported=False)
    a0 = funcs[0][1]
    want = [(n, [a - a0, a - a0 + s], [a, a + s]) for n, a, s in funcs]
    got = [(f['names'], f['range'], f['image_range']) for f in functions]
    sup = (placements == {'__TEXT,__text': hex(a0)} and len(functions) == len(funcs)
           and all(n in nm and r == wr and ir == wi for (nm, r, ir), (n, wr, wi) in zip(got, want))
           and all(f['verdict'] == 'MATCH' and not f['bytes'] and not f['refs_differ'] and not f['refs_unverified'] for f in functions)
           and l1['verdict'] == 'OBJECT_MATCH' and l1['reasons'] == [])
    return dict(status='supported' if sup else 'not supported', supported=sup)


# ---- file parts ----
def x86_lines():
    assert sha(W.G1X_CMD) == G1X_SHA
    g = [l for l in open(W.G1X_CMD).read().split('\n') if l.startswith('RUN ') and ' -c ' in l and ' -M ' not in l]
    out = {}
    for unit, key, funcs in UNITS:
        m = [l for l in g if ' -c src/%s ' % SRC('x', unit) in l]
        assert len(m) == 1 and m[0].endswith(' -o stage/%s__%s.o' % (key, unit)), unit
        out[unit] = m[0]
    return out


def commands():
    X = x86_lines()
    runs, exps = [], []
    for unit, key, funcs in UNITS:
        xl = sparc_x_line(X[unit], OUT('x', key, unit))
        a, b = X[unit].split(), xl.split()
        assert len(a) == len(b) and [i for i in range(len(a)) if a[i] != b[i]][0] == 3 and a[-1] != b[-1], unit
        ml = m_line(xl, unit, OUT('m', key, unit))
        c, d = xl.split(), ml.split()
        assert len(c) == len(d) and [i for i in range(len(c)) if c[i] != d[i]] == [c.index('-c') + 1, len(c) - 1], unit
        for line, var in ((xl, 'x'), (ml, 'm')):
            runs += [W.dep_line(line), line]
            exps.append('EXPECT ' + OUT(var, key, unit))
    assert len(runs) == 28 and len(exps) == 14
    return runs, exps


def base_check():
    m = json.load(open(BASE + '.manifest.json'))
    assert sha(BASE + '.manifest.json') == BASE_SHA and m['plan'] == 946
    w = P.walk(BASE)
    assert w == {e[0]: e[2] for e in m['files']}, 'base stage differs from its manifest'
    return w


def stage_check():
    bw = base_check()
    m = json.load(open(STAGE + '.manifest.json'))
    w = P.walk(STAGE)
    added = {SRC('m', u): sha('07_kernel/' + SRC('m', u)) for u, k, f in UNITS}
    assert set(w) == set(bw) | set(added) and not (set(added) & set(bw)) and all(w[k] == bw[k] for k in bw) and all(w[k] == h for k, h in added.items())
    assert m == dict(plan=947, base=BASE, base_manifest_sha256=sha(BASE + '.manifest.json'), stage=STAGE, added=added)
    for u, k, f in UNITS:
        assert w[SRC('x', u)] == sha('07_kernel/' + SRC('x', u)), u
    return w


def cmd_stage():
    base_check()
    assert not os.path.exists(STAGE), STAGE
    shutil.copytree(BASE, STAGE, symlinks=False)
    added = {}
    for u, k, f in UNITS:
        d = os.path.join(STAGE, SRC('m', u))
        assert not os.path.exists(d)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copyfile('07_kernel/' + SRC('m', u), d)
        os.chmod(d, 0o644)
        added[SRC('m', u)] = sha(d)
    json.dump(dict(plan=947, base=BASE, base_manifest_sha256=sha(BASE + '.manifest.json'), stage=STAGE, added=added), open(STAGE + '.manifest.json', 'w'), indent=1)
    stage_check()
    print('stage', STAGE, 'added', len(added))


def cmd_cmd():
    stage_check()
    runs, exps = commands()
    p = os.path.join('08_build/runs/tools', RID + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 947: the seven x86 and the seven m68k 07 machine-dependent C files compiled unchanged for SPARC (D183 kernel flags), -M then '
                'compile per file, from %s\n' % STAGE)
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def run_info(runs, exps):
    rdir = os.path.join('08_build/runs', RID)
    chk = collections.OrderedDict()
    chk['no_FAILED'] = not os.path.exists(os.path.join(rdir, 'FAILED'))
    chk['DONE_id'] = open(os.path.join(rdir, 'DONE')).read().split() == [RID, str(len(runs))]
    exp = open(os.path.join(rdir, 'input.expected')).read()
    chk['inputs'] = open(os.path.join(rdir, 'input.actual')).read() == exp == open(os.path.join(rdir, 'input.actual2')).read()
    chk['input_files_now'] = all(sha(os.path.join(rdir, rel)) == h and os.path.getsize(os.path.join(rdir, rel)) == int(sz)
                                 for h, sz, rel in (l.split(' ') for l in exp.split('\n') if l))
    chk['src_is_stage'] = {l.split(' ')[2][4:]: (l.split(' ')[0], int(l.split(' ')[1])) for l in exp.split('\n') if l and l.split(' ')[2].startswith('src/')} == \
        {k: (h, os.path.getsize(os.path.join(STAGE, k))) for k, h in P.walk(STAGE).items()}
    chk['tools'] = open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read() == open(V.TOOLS_REF).read()
    chk['prepare_src'] = os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == STAGE
    chk['regular_only'] = open(os.path.join(rdir, 'nonregular')).read() == '' and open(os.path.join(rdir, 'hardlinks')).read() == ''
    rc = open(os.path.join(rdir, 'run.cmd')).read().split('\n')
    chk['run_line'] = [l for l in rc if l.startswith('RUN ')] == runs and [l for l in rc if l.startswith('EXPECT ')] == exps
    chk['cmd_file'] = open(os.path.join('08_build/runs/tools', RID + '.cmd')).read().split('\n')[1:-1] == runs + exps
    pub = os.path.isdir(os.path.join(rdir, 'out'))
    base = os.path.join(rdir, 'out' if pub else 'stage')
    status = [l.split() for l in open(os.path.join(base, '_log', 'status')).read().splitlines()]
    chk['status_lines'] = V.status_ok(status, len(runs))
    failed = {i: int(status[i][1]) for i in range(len(status)) if status[i][1] != '0'} if chk['status_lines'] else {}
    outputs = {2 * k + 1: exps[k].split()[1] for k in range(len(exps))}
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
        chk['failure_shape'] = bool(failed) and os.path.exists(COLLECT) and collect_ok(open(COLLECT).read(), failed, outputs)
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
    except (AssertionError, KeyError):
        S['stage_ok'] = False
    fp = [open(x).read() for x in FP947]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP_BASE).read()
    S['original_ok'] = all(contiguous(f) and all(O.single(n) == a and O.extent(a) == s for n, a, s in f) for u, k, f in UNITS)
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'stage_ok', 'fingerprints_ok', 'original_ok'))
    orig_names = {y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT'}
    runs, exps = commands()
    rdir, pub, base, status, chk, logs, failed = run_info(runs, exps)
    run_ok = all(chk.values())
    R = collections.OrderedDict(run=RID, published=pub, status=status, run_checks=chk, failed_commands={str(k): v for k, v in sorted(failed.items())}, logs=logs)
    U = collections.OrderedDict()
    objs = {}
    j = 0
    for unit, key, funcs in UNITS:
        for var in VARS:
            u = collections.OrderedDict(source='07_kernel/' + SRC(var, unit), source_sha256=sha('07_kernel/' + SRC(var, unit)), index=[2 * j, 2 * j + 1])
            p = os.path.join(base, OUT(var, key, unit))
            dep_ok = run_ok and status[2 * j][1] == '0'
            compiled = dep_ok and status[2 * j + 1][1] == '0' and os.path.isfile(p)
            u['dep_stderr'] = open(os.path.join(base, '_log', '%02d.err' % (2 * j)), 'rb').read().decode('latin1')[:2000]
            u['stderr'] = open(os.path.join(base, '_log', '%02d.err' % (2 * j + 1)), 'rb').read().decode('latin1')[:2000]
            if compiled:
                d = open(p, 'rb').read()
                ob = macho_obj.parse(d)
                u['object'] = [p, sha(p)]
                objs[(var, unit)] = u['object'][1]
                u['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
                syms = obj_symbols(ob)
                u['symbols'] = sorted(syms)
                g = gates(ob, syms, funcs, orig_names)
                u['gates'] = g
                pin = {'__TEXT,__text': funcs[0][1]}
                has_text = any(s['sectname'] == '__text' and s['size'] for s in ob['sections'])
                if has_text:
                    c = O.mod.compare(O.img, p, dict(pin), None, set(pin))
                    u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
                    u['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
                    u['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], image_range=f['image_range'], verdict=f['verdict'],
                                           bytes=f['byte_differences'], refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified'])) for f in c['functions']]
                else:
                    u['l1'], u['placements'], u['functions'] = dict(verdict=None, reasons=['no __text']), {}, []
                u.update(judge(run_ok, True, True, g, u['l1'], u['placements'], u['functions'], funcs, S['global_ok']))
                if not u['supported'] and g['mh_object'] and g['sparc_big_endian'] and has_text:
                    fr = P.func_report(O, p, None)
                    u['func_report'] = {n: dict(size=x['size'], extent=x['extent'], verdict=x['verdict'], status=x['status'], bytes=x['byte_differences'],
                                                refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified'])) for n, x in sorted(fr.items())}
            else:
                u.update(judge(run_ok, dep_ok, False, None, None, None, None, funcs, S['global_ok']))
            U['%s:%s' % (var, unit)] = u
            j += 1
    R['units'] = U
    S['run'] = R
    S['same_object_x_m'] = {unit: (objs.get(('x', unit)) == objs.get(('m', unit))) if ('x', unit) in objs and ('m', unit) in objs else None for unit, k, f in UNITS}
    S['statuses'] = {k: v['status'] for k, v in U.items()}
    S['supported'] = [k for k, v in U.items() if v['supported']]
    here = os.path.dirname(os.path.abspath(__file__))
    files = [BASE + '.manifest.json', STAGE + '.manifest.json', W.G1X_CMD, FP_BASE] + list(FP947) + \
        ['07_kernel/' + SRC(v, u) for u, k, f in UNITS for v in VARS] + \
        [os.path.join('08_build/runs/tools', RID + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'output.manifest')] + \
        ([COLLECT] if os.path.exists(COLLECT) else [])
    json.dump(dict(plan=947, decision='D260', stage=STAGE, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']), inputs={x: sha(x) for x in files},
                   tools={n: sha(os.path.join(here, n)) for n in ('m4_sparc_mdc.py', 'm5_sparc_vmunix.py', 'm3_sparc_wide.py', 'm5_sparc_vmkern.py',
                                                                  'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); 07 unchanged; the candidates are the 07 x86 and m68k files unchanged; the unit '
                          'boundaries are the plan 944 M2 key rows, not proven original objects; a supported probe is not an acceptance; objects that keep '
                          'string or data sections fail the section gate even when their text matches',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict(global_ok=S['global_ok'], run=dict(published=pub, failed=R['failed_commands'], checks_ok=run_ok, checks=chk), statuses=S['statuses'],
                          supported=S['supported'], same_object_x_m=S['same_object_x_m']), indent=1))


def main():
    a = sys.argv[1:]
    if a == ['stage']:
        cmd_stage()
    elif a == ['cmd']:
        cmd_cmd()
    elif len(a) == 2 and a[0] == 'collect-ok':
        runs, exps = commands()
        st = os.path.join('08_build/runs', RID, 'stage', '_log', 'status')
        status = [l.split() for l in open(st).read().splitlines()]
        failed = {i: int(status[i][1]) for i in range(len(status)) if status[i][1] != '0'}
        outputs = {2 * k + 1: exps[k].split()[1] for k in range(len(exps))}
        ok = V.status_ok(status, len(runs)) and collect_ok(open(a[1]).read(), failed, outputs)
        print('failed commands', failed)
        sys.exit(0 if ok else 1)
    elif len(a) == 2 and a[0] == 'compare':
        cmd_compare(a[1])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
