#!/usr/bin/env python3
"""m5_sparc_vmunix.py -- plan 926 (M5-SPARC-108): first SPARC compile of vm/vm_unix.c (an M5 residue unit, plan 919) with the 07 text
unchanged, from m3p925-stage; never compiled for SPARC because its x86 classification is split (m3_sparc_wide.targets takes contiguous
only).  The original row has the m68k function list (24, with the eight subyte..fuiword of the #else arm of line 235).  A separate
diagnostic run takes -E -dM of the same file.  07 unchanged; SPARC only.
  python3 10_tools/reconstruction/m5_sparc_vmunix.py cmd | collect-fail-ok ID COLLECT_OUTPUT | compare RECORD.json
"""
import sys, os, json, hashlib, collections, re

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m3_sparc_wide as W
from m5_sparc_vmkern import obj_symbols

BASE = '08_build/runs/tools/m3p925-stage'
BASE_SHA = '10d7eee0d84c825520af796aea8de21d27814f4487839ef9c193e120660f5053'
SRC = 'src/vm/vm_unix.c'
MAIN = '07_kernel/' + SRC
MAIN_SHA = '69ee5717ad60c57bc26fa35e8126dd289f745fc14bb4b2f47f49b0774af79594'
MAIN_LINES = 724
X86_OBJ = ('08_build/runs/s6ln-g1a/out/L2_160__vm_unix.o', '03a660ae29819432d17031e954e2be433a6e79f76d502637866e91599bbd3813')
X86_ERR = ('08_build/runs/s6ln-g1a/out/_log/319.err', '9138620e25ec7cd3d26e038d23e01a7686eedaa3f0616fe597b9d8814f0379c0')
M68K_OBJ = ('08_build/runs/m7p787-cc1/out/M4_vm_unix.o', 'e888372173b823c052f46652ef2d62093283e9c5b8b6bf73f8431cb153857624')
M68K_ERR = ('08_build/runs/m7p787-cc1/out/_log/86.err', '9138620e25ec7cd3d26e038d23e01a7686eedaa3f0616fe597b9d8814f0379c0')
CMD815 = '08_build/runs/tools/m3p815-cc.cmd'
FP_BASE = ('08_build/artifacts/m3p925/tools-post.txt', '999e65712e5d2fc67aa63da8e766b14f14df8637ee404e6e42ae4bf46995d8e7')
FP926 = ('08_build/artifacts/m5p926/tools-pre.txt', '08_build/artifacts/m5p926/tools-post.txt')
TOOLS_REF = '08_build/runs/m3p832-cc/tools.actual'
IDS = ('a00', 'dm')
RID = 'm5p926-sparc-%s'
OUT = 'P926a00__L2_160__vm_unix.o'
DM_OUT = 'P926dm__vm_unix.dm'                          # plan 926.5: kr_run needs an EXPECT, so -dM writes a file
TEXT0, TEXT_LEN = 0xf0089dc8, 2368
ORIG_FUNCS = [('_useracc', 80), ('_vslock', 64), ('_vsunlock', 204), ('_subyte', 40), ('_suibyte', 40), ('_fubyte', 44), ('_fuibyte', 44),
              ('_suword', 40), ('_fuword', 44), ('_suiword', 40), ('_fuiword', 44), ('_swapon', 12), ('_procdup', 364), ('_chgprot', 76),
              ('_unix_pid', 64), ('_task_by_unix_pid', 200), ('_task_by_pid', 96), ('_vm_object_special', 236), ('_device_pagein', 24),
              ('_device_pageout', 24), ('_device_dealloc', 56), ('_fake_u', 244), ('_gc_init', 28), ('_gc_control', 260)]
assert sum(s for _, s in ORIG_FUNCS) == TEXT_LEN and len(ORIG_FUNCS) == 24
TEXT_PLACES = sorted((n, sum(s for _, s in ORIG_FUNCS[:i])) for i, (n, _) in enumerate(ORIG_FUNCS))
RANGES = [[sum(s for _, s in ORIG_FUNCS[:i]), sum(s for _, s in ORIG_FUNCS[:i + 1])] for i in range(len(ORIG_FUNCS))]
ADD_UNDF = ('_copyin', '_copyout', '_splsched', '_splx')    # plan 926.1: called by the eight accessors and by fake_u (both one-reference names)
ADD_COMMON = ('_gc_lock',)                                  # plan 926.1: decl_simple_lock_data with DRIVERKIT 1 (MACH_SLOCKS)
REJECT = ('_pv_head_table', '_pv_list_zone')                # plan 926.1: from the m68k pmap.h overlay only
MILLI = ('.div', '.rem', '.udiv', '.umul', '.urem')         # plan 920.6
BSS_ONLY = ['__DATA,__bss: unverified']
DM_NAMES = ('sun', 'sparc', '__sparc__', 'i386', 'BALANCE', 'NeXT', '__ARCHITECTURE__', 'MACH_XP', 'lint', 'MACH_SLOCKS', 'NCPUS', 'MACH_LDEBUG', 'DRIVERKIT')
FAIL_RE = (re.compile(r'command (\d+) exit [1-9][0-9]*$'), re.compile(r'EXPECT (\S+) missing, empty or not Mach-O$'))   # plan 926.7: kr_run.py:345 form
DM_COLLECT = 'scratch/p926/collect-dm.out'                   # plan 926.7: the saved collect output of the dm run
DM_FAIL = ['COLLECT FAILED', 'EXPECT %s missing, empty or not Mach-O' % 'P926dm__vm_unix.dm']   # plan 926.7: the only accepted dm failure


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def up8(n):
    return (n + 7) // 8 * 8


# ---- pure parts (tested by test_m5_sparc_vmunix.py) ----
def expected_symbols(x86, m68k):
    """the exact SPARC expectation from the two reference objects: undefined = the shared ones + ADD_UNDF; COMMON = the shared ones +
    ADD_COMMON, size = the x86 size rounded up to 8 (plan 920.6); the reference counts pinned by plan 926.1."""
    ux = {n for n, k, ss, e, v in x86 if k == 'UNDF' and e and v == 0}
    um = {n for n, k, ss, e, v in m68k if k == 'UNDF' and e and v == 0}
    cx = {n: v for n, k, ss, e, v in x86 if k == 'COMMON' and e}
    cm = {n: v for n, k, ss, e, v in m68k if k == 'COMMON' and e}
    assert (len(ux), len(um), len(ux & um), len(cx), len(cm), len(set(cx) & set(cm))) == (42, 42, 40, 14, 15, 13), 'reference counts'
    assert sorted(um - ux) == ['_copyin', '_copyout'] and sorted(ux - um) == ['_splsched', '_splx'], 'reference differences'
    assert sorted(set(cx) - set(cm)) == list(ADD_COMMON) and sorted(set(cm) - set(cx)) == list(REJECT), 'reference differences'
    assert all(cx[n] == cm[n] for n in set(cx) & set(cm))
    undf = sorted((ux & um) | set(ADD_UNDF))
    common = {n: up8(cx[n]) for n in sorted((set(cx) & set(cm)) | set(ADD_COMMON))}
    return undf, common


def symbol_gate(x86, m68k, new):
    """external text = the 24 original names at the original offsets; external undefined (value 0) = exactly the expectation, extra
    only MILLI; external COMMON = exactly the expectation with those sizes; nothing else (no REJECT names, data, ABS, local text,
    local undefined, local COMMON); no duplicate."""
    undf, common = expected_symbols(x86, m68k)
    names = [n for n, *_ in new]
    text = sorted((n, v) for n, k, ss, e, v in new if k == 'SECT' and ss == '__text' and e)
    u = sorted(n for n, k, ss, e, v in new if k == 'UNDF' and e and v == 0)
    c = {n: v for n, k, ss, e, v in new if k == 'COMMON' and e}
    other = sorted((n, k, ss, e, v) for n, k, ss, e, v in new
                   if not ((k == 'SECT' and ss == '__text' and e) or (k == 'UNDF' and e and v == 0) or (k == 'COMMON' and e)))
    R = dict(text_ok=text == TEXT_PLACES, missing_undefined=sorted(set(undf) - set(u)), extra_undefined=sorted(set(u) - set(undf)),
             common=c, common_expected=common, other=other, rejected=sorted(n for n in names if n in REJECT), unique=len(names) == len(set(names)))
    R['ok'] = (R['text_ok'] and not R['missing_undefined'] and all(n in MILLI for n in R['extra_undefined']) and c == common
               and not other and not R['rejected'] and R['unique'])
    return R


def section_kind(sections):
    """'plain' (exactly __TEXT,__text of TEXT_LEN and a non-empty __DATA,__data), 'bss' (the same and a non-empty __DATA,__bss) or 'other'."""
    d = collections.Counter((s, n) for s, n, z in sections)
    sz = {(s, n): z for s, n, z in sections}
    if any(v > 1 for v in d.values()) or any(z == 0 for _, _, z in sections):
        return 'other'
    keys = set(sz)
    if sz.get(('__TEXT', '__text')) != TEXT_LEN:
        return 'other'
    if keys == {('__TEXT', '__text'), ('__DATA', '__data')}:
        return 'plain'
    if keys == {('__TEXT', '__text'), ('__DATA', '__data'), ('__DATA', '__bss')}:
        return 'bss'
    return 'other'


def judge(run_ok, compiled, symbols_ok, kind, l1, placements, functions, global_ok):
    none = dict(supported=False, text_data_supported=False, bss_only_unverified=False)
    if not run_ok or not global_ok:
        return dict(status='invalid', gates_ok=False, **none)
    if not compiled:
        return dict(status='compile failed', gates_ok=False, **none)
    if not symbols_ok or kind == 'other':
        return dict(status='invalid', gates_ok=False, **none)
    tf = [f for f in functions if f['section'] == '__TEXT,__text']
    shape = (placements.get('__TEXT,__text') == hex(TEXT0) and placements.get('__DATA,__data') is not None and len(tf) == len(functions) == 24
             and [f['names'] for f in tf] == [[n] for n, _ in ORIG_FUNCS] and [list(f['range']) for f in tf] == RANGES
             and all(not f['bytes'] and not f['refs_differ'] and not f['refs_unverified'] for f in tf))
    sup = (kind == 'plain' and shape and l1['verdict'] == 'OBJECT_MATCH' and l1['reasons'] == [] and all(f['verdict'] == 'MATCH' for f in tf))
    unv = all(f['verdict'] == 'MATCH' or (f['verdict'] == 'MATCH_UNVERIFIED' and f['data_sections'].get('__DATA,__bss') not in (None, 'ok')
                                          and all(v == 'ok' for s, v in f['data_sections'].items() if s != '__DATA,__bss')) for f in tf)
    bss = (kind == 'bss' and shape and unv and l1['verdict'] == 'NOT_MATCH' and l1['reasons'] == BSS_ONLY)
    return dict(status='supported' if sup else 'text and data supported, bss unverified' if bss else 'not supported', gates_ok=True,
                supported=sup, text_data_supported=sup or bss, bss_only_unverified=bss)


def collect_fail_ok(text, index, out):
    """True when the kr_run collect output reports the failure of the command index alone: its exit line, and (when out is given)
    its missing EXPECT line; nothing else."""
    L = [l.strip() for l in text.split('\n') if l.strip()]
    if not L or L[0] != 'COLLECT FAILED':
        return False
    rest = L[1:]
    a = FAIL_RE[0].match(rest[0]) if rest else None
    if not (a and a.group(1) == '%02d' % index):
        return False
    if out is None:
        return len(rest) == 1
    b = FAIL_RE[1].match(rest[1]) if len(rest) == 2 else None
    return bool(b and b.group(1) == out)


def dm_failure_ok(collect_text, status):
    """plan 926.7: the dm run's accepted failure shape: status 00 0, and the collect failure is only the missing EXPECT line
    (NeXT cc -E wrote the macros to stdout, not to the -o file)."""
    L = [l.strip() for l in collect_text.split('\n') if l.strip()]
    return status == [['00', '0']] and L == DM_FAIL


def manifest_ok(lines, files):
    """plan 926.7: an unpublished run's target output.manifest lines against the host files {rel: (sha, size)}: the same set,
    no duplicate entry, every SHA and size equal."""
    man = {}
    for l in lines:
        if not l.strip():
            continue
        h, sz, rel = l.split(' ')
        if rel in man:
            return False
        man[rel] = (h, int(sz))
    return man == files


def dm_extract(text, names=DM_NAMES):
    """{name: the '#define name ...' line or None} from -dM output (last definition wins)."""
    out = {n: None for n in names}
    for l in text.split('\n'):
        m = re.match(r'#define\s+([A-Za-z_][A-Za-z0-9_]*)', l)
        if m and m.group(1) in out:
            out[m.group(1)] = l.rstrip()
    return out


def status_ok(status, n):
    return len(status) == n and all(len(s) == 2 and s[0] == '%02d' % i for i, s in enumerate(status))


def dm_line(compile_line):
    """the -E -dM command with the flags of a compile command: '-c SRC -o OUT' becomes '-E -dM SRC -o stage/DM_OUT' (plan 926.5)."""
    w = compile_line.split()
    i = w.index('-c')
    assert i + 4 == len(w) and w[i + 2] == '-o'
    return ' '.join(w[:i] + ['-E', '-dM', w[i + 1], '-o', 'stage/' + DM_OUT])


# ---- file parts ----
def _try(w, d, out):
    try:
        return W.sparc_line(w, d, out)
    except AssertionError:
        return None


def commands():
    """{id: (RUN lines, EXPECT lines)} after checking that sparc_line reproduces the 221 plan 815 compile lines."""
    g = [l.split() for l in open(W.G1X_CMD).read().split('\n') if l.startswith('RUN ') and ' -c ' in l and ' -M ' not in l]
    by = {w[w.index('-c') + 1]: w for w in g}
    s = [l for l in open(CMD815).read().split('\n') if l.startswith('RUN ') and ' -c ' in l and ' -M ' not in l]
    assert len(s) == 221
    for l in s:
        w = l.split()
        assert any(_try(by[w[w.index('-c') + 1]], d, w[w.index('-o') + 1]) == l for d in (False, True)), l[:80]
    assert 'vm_unix' not in open(CMD815).read()
    c = W.sparc_line(by['src/src/vm/vm_unix.c'], False, 'stage/' + OUT)
    assert c.endswith(' -c src/src/vm/vm_unix.c -o stage/' + OUT) and ' -DKERNEL_PRIVATE ' in c
    return {'a00': ([W.dep_line(c), c], ['EXPECT ' + OUT]), 'dm': ([dm_line(c)], ['EXPECT ' + DM_OUT])}


def base_check():
    bm = json.load(open(BASE + '.manifest.json'))
    assert sha(BASE + '.manifest.json') == BASE_SHA
    bw = P.walk(BASE)
    assert bw == {e[0]: e[2] for e in bm['files']}, 'base stage differs from its manifest'
    assert bw[SRC] == MAIN_SHA == sha(MAIN)
    return bw


def cmd_cmd():
    base_check()
    C = commands()
    for i in IDS:
        runs, exps = C[i]
        p = os.path.join('08_build/runs/tools', RID % i + '.cmd')
        assert not os.path.exists(p), p
        with open(p, 'w') as f:
            f.write('# plan 926 (%s): %s\n' % (i, {'a00': 'the vm_unix.c -M and compile lines made from %s with m3_sparc_wide.sparc_line (kernel options), 07 text' % W.G1X_CMD,
                                                   'dm': 'diagnostic: -E -dM of vm_unix.c with the same flags, written to stage/%s (the macro state at the end of the file)' % DM_OUT}[i]))
            f.write('\n'.join(runs + exps) + '\n')
        print(p, len(runs), len(exps))


def run_info(i, runs, exps):
    rdir = os.path.join('08_build/runs', RID % i)
    chk = collections.OrderedDict()
    chk['no_FAILED'] = not os.path.exists(os.path.join(rdir, 'FAILED'))
    chk['DONE_id'] = open(os.path.join(rdir, 'DONE')).read().split() == [RID % i, str(len(runs))]
    exp = open(os.path.join(rdir, 'input.expected')).read()
    chk['inputs'] = open(os.path.join(rdir, 'input.actual')).read() == exp == open(os.path.join(rdir, 'input.actual2')).read()
    chk['input_files_now'] = all(sha(os.path.join(rdir, rel)) == h and os.path.getsize(os.path.join(rdir, rel)) == int(sz)
                                 for h, sz, rel in (l.split(' ') for l in exp.split('\n') if l))
    chk['tools'] = open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read() == open(TOOLS_REF).read()
    chk['prepare_src'] = os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == BASE
    chk['regular_only'] = open(os.path.join(rdir, 'nonregular')).read() == '' and open(os.path.join(rdir, 'hardlinks')).read() == ''
    rc = open(os.path.join(rdir, 'run.cmd')).read().split('\n')
    chk['run_line'] = [l for l in rc if l.startswith('RUN ')] == runs and [l for l in rc if l.startswith('EXPECT ')] == exps
    chk['cmd_file'] = open(os.path.join('08_build/runs/tools', RID % i + '.cmd')).read().split('\n')[1:-1] == runs + exps
    pub = os.path.isdir(os.path.join(rdir, 'out'))
    logd = os.path.join(rdir, 'out' if pub else 'stage', '_log')
    status = [l.split() for l in open(os.path.join(logd, 'status')).read().splitlines()]
    chk['status_lines'] = status_ok(status, len(runs))
    if pub:
        man = {}
        for l in open(os.path.join(rdir, 'output.manifest')).read().split('\n'):
            if l.strip():
                h, sz, rel = l.split(' ')
                assert rel not in man, ('duplicate manifest entries', rel)
                man[rel] = (h, int(sz))
        outset = sorted(os.path.relpath(os.path.join(dp, f), os.path.join(rdir, 'out')) for dp, ds, fs in os.walk(os.path.join(rdir, 'out')) for f in fs)
        chk['output_manifest'] = (sorted(x[len('stage/'):] for x in man) == [x for x in outset if x != 'run.json']
                                  and all((sha(os.path.join(rdir, 'out', x[len('stage/'):])), os.path.getsize(os.path.join(rdir, 'out', x[len('stage/'):]))) == man[x] for x in man)
                                  and all('stage/' + e.split()[1] in man for e in exps))
    logs = {k: dict(err=sha(os.path.join(logd, '%02d.err' % k)), out=sha(os.path.join(logd, '%02d.out' % k))) for k in range(len(status))}
    return rdir, pub, logd, status, chk, logs


def section_names(dep, sname):
    assert all(k in sname for k in dep), (dep, sname)
    return {sname[k]: v for k, v in sorted(dep.items())}


def cmd_compare(out):
    import macho_obj
    assert out.endswith('.json') and not os.path.exists(out), out
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['main_sha_ok'] = sha(MAIN) == MAIN_SHA and open(MAIN, encoding='latin1').read().count('\n') == MAIN_LINES
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    try:
        base_check()
        S['base_ok'] = True
    except AssertionError:
        S['base_ok'] = False
    S['references_ok'] = all(sha(p) == h for p, h in (X86_OBJ, X86_ERR, M68K_OBJ, M68K_ERR, FP_BASE))
    fp = [open(x).read() for x in FP926]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP_BASE[0]).read()
    S['global_ok'] = all(S[k] for k in ('main_sha_ok', 'image_sha_ok', 'base_ok', 'references_ok', 'fingerprints_ok'))
    C = commands()
    # the compile run
    rdir, pub, logd, status, chk, logs = run_info('a00', *C['a00'])
    R = collections.OrderedDict(run=RID % 'a00', published=pub, status=status, logs=logs)
    compiled = pub and status == [['00', '0'], ['01', '0']]
    if not compiled:
        chk['compile_failure_shape'] = (not pub and len(status) == 2 and status[0] == ['00', '0'] and status[1][1] != '0')
    R['run_checks'] = chk
    run_ok = all(chk.values())
    err = open(os.path.join(logd, '01.err'), 'rb').read()
    dep = open(os.path.join(logd, '00.out'), 'rb').read().decode('latin1')
    R['stderr'] = err.decode('latin1')
    R['diagnostic_expectations'] = dict(stderr_equals_x86=err == open(X86_ERR[0], 'rb').read(),
                                        dep_stderr_empty=open(os.path.join(logd, '00.err'), 'rb').read() == b'',
                                        dep_lists_source='src/src/vm/vm_unix.c' in dep.replace('\\', ' ').split())
    if compiled:
        p = os.path.join(rdir, 'out', OUT)
        R['object'] = [p, sha(p)]
        ob = macho_obj.parse(open(p, 'rb').read())
        R['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
        R['section_kind'] = section_kind(R['sections'])
        X = obj_symbols(macho_obj.parse(open(X86_OBJ[0], 'rb').read()))
        M = obj_symbols(macho_obj.parse(open(M68K_OBJ[0], 'rb').read()))
        R['symbols'] = symbol_gate(X, M, obj_symbols(ob))
        pl = O.mod.placements_from_image(O.img, p)
        c = O.mod.compare(O.img, p, pl, None, set(pl))
        R['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
        R['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
        sname = {s['index']: '%s,%s' % (s['segname'], s['sectname']) for s in ob['sections']}
        R['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], verdict=f['verdict'], bytes=f['byte_differences'],
                               refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified']), data_sections=section_names(f['data_sections'], sname))
                          for f in c['functions']]
        R.update(judge(run_ok, True, R['symbols']['ok'], R['section_kind'], R['l1'], R['placements'], R['functions'], S['global_ok']))
        if not R['supported']:
            fr = P.func_report(O, p, None)
            R['func_report'] = {n: dict(size=x['size'], extent=x['extent'], verdict=x['verdict'], status=x['status'], bytes=x['byte_differences'],
                                        refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified'])) for n, x in sorted(fr.items())}
    else:
        R.update(judge(run_ok, False, False, 'other', None, None, None, S['global_ok']))
    S['a00'] = R
    # the diagnostic run (recorded, not judged); plan 926.7: NeXT cc -E wrote the macros to stdout, so the run is unpublished and its
    # stdout is read from stage/_log after checking the stage files against the target output.manifest
    ddir, dpub, dlog, dstatus, dchk, dlogs = run_info('dm', *C['dm'])
    D = collections.OrderedDict(run=RID % 'dm', published=dpub, status=dstatus, logs=dlogs, run_checks=dchk)
    if not dpub:
        sdir = os.path.join(ddir, 'stage')
        files = {os.path.relpath(os.path.join(dp_, f), ddir): (sha(os.path.join(dp_, f)), os.path.getsize(os.path.join(dp_, f)))
                 for dp_, ds, fs in os.walk(sdir) for f in fs}
        dchk['stage_manifest'] = manifest_ok(open(os.path.join(ddir, 'output.manifest')).read().split('\n'), files)
        dchk['failure_shape'] = dm_failure_ok(open(DM_COLLECT).read(), dstatus)
        D['target_manifest_sha256'] = sha(os.path.join(ddir, 'output.manifest'))
        D['collect_output'] = [DM_COLLECT, sha(DM_COLLECT)]
    D['nohup_log_bytes'] = os.path.getsize(os.path.join(ddir, 'nohup.log'))
    D['ok'] = dstatus == [['00', '0']] and all(dchk.values())
    dp = os.path.join(dlog, '00.out')                        # plan 926.7: the macros are on stdout
    txt = open(dp, 'rb').read().decode('latin1') if D['ok'] else ''
    D['output'] = [dp, sha(dp)]
    D['define_lines'] = sum(1 for l in txt.split('\n') if l.startswith('#define'))
    D['dm_file_written'] = os.path.exists(os.path.join(ddir, 'out' if dpub else 'stage', DM_OUT))
    D['defines'] = dm_extract(txt)
    D['missing'] = sorted(n for n, v in D['defines'].items() if v is None)
    D['stderr'] = open(os.path.join(dlog, '00.err'), 'rb').read().decode('latin1')
    S['dm'] = D
    # the residue ledger (separate from the 221 tally)
    units = collections.OrderedDict([('kern_xxx', 'OBJECT_MATCH'), ('mach_process', 'not compiled'), ('kalloc', 'CODE+BSS_INFERRED'),
                                     ('ns_timer', 'CODE+BSS_INFERRED'), ('vm_unix', 'OBJECT_MATCH' if R['supported'] else R['status'])])
    S['residue'] = dict(units=units, counts=dict(collections.Counter(units.values())), total=5)
    S['expected'] = bool(S['global_ok'] and R['supported'])
    here = os.path.dirname(os.path.abspath(__file__))
    files = [BASE + '.manifest.json', W.G1X_CMD, CMD815, MAIN, X86_OBJ[0], X86_ERR[0], M68K_OBJ[0], M68K_ERR[0], FP_BASE[0]] + list(FP926)
    files += [os.path.join('08_build/runs/tools', RID % i + '.cmd') for i in IDS] + [os.path.join('08_build/runs', RID % i, 'run.cmd') for i in IDS]
    files += [os.path.join('08_build/runs', RID % i, 'output.manifest') for i in IDS if os.path.exists(os.path.join('08_build/runs', RID % i, 'output.manifest'))]
    json.dump(dict(plan=926, base=BASE, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']), inputs={x: sha(x) for x in files},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_vmunix.py', 'm3_sparc_wide.py', 'm5_sparc_vmkern.py', 'm5_sparc_probe.py',
                                                                  'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); 07 text unchanged, no overlay; never compiled for SPARC before, so the symbol '
                          'expectation comes from the x86 and m68k objects and the source (plan 926.1); the -dM output is the macro state at the end of '
                          'the file, not the compiler predefinitions alone; byte agreement does not fix the original spelling',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict(global_ok=S['global_ok'], status=R['status'], supported=R['supported'], l1=R.get('l1'), placements=R.get('placements'),
                          sections=R.get('sections'), symbols_ok=R.get('symbols', {}).get('ok'), diagnostic=R['diagnostic_expectations'],
                          dm=dict(ok=D['ok'], defines=D['defines'], missing=D['missing']), residue=S['residue']['counts'], expected=S['expected'],
                          func_report=R.get('func_report')), indent=1))


def main():
    a = sys.argv[1:]
    if a == ['cmd']:
        cmd_cmd()
    elif len(a) == 3 and a[0] == 'collect-fail-ok':
        assert a[1] in IDS
        sys.exit(0 if collect_fail_ok(open(a[2]).read(), 1 if a[1] == 'a00' else 0, OUT if a[1] == 'a00' else DM_OUT) else 1)
    elif len(a) == 2 and a[0] == 'compare':
        cmd_compare(a[1])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
