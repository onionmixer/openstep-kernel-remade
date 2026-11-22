#!/usr/bin/env python3
"""m4_sparc_libgcc.py -- plan 936 (M4-SPARC-6, D243-D245): probe of the fourteen SPARC kernel 64-bit helpers (__negdi2 ... __ucmpdi2,
__ffsdi2 included) with two candidates compiled for SPARC in one run m4p936-sparc from the probe stage m4p936-stage:
  G = the NeXT GCC 2.7.2 libgcc2.c sections (01_resources/upstream/next-gcc-2.7.2, D050; GPL + libgcc exception), one compile per
      L_ section, flag sets g (as is) and n (+ -DNO_ASM, the C forms of longlong.h);
  M = the 07 m68k C files of D145 (07_kernel/src/machdep/m68k/*.c).
The probe stage holds the acquired GCC files, two generated probe headers (tconfig.h, tm.h; project text, not 07), five SDK headers
and the 07 m68k files.  A failed compile leaves the run unpublished (kr_run); its objects are then read from the stage after the full
manifest check.  07 unchanged; SPARC only; nothing is accepted here.
  python3 10_tools/reconstruction/m4_sparc_libgcc.py stage | cmd | collect-ok COLLECT_OUTPUT | compare RECORD.json
"""
import sys, os, json, hashlib, collections, re, shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vmunix as V
import m3_sparc_wide as W
import m4_sparc_libc as L
from m5_sparc_vmkern import obj_symbols

STAGE = '08_build/runs/tools/m4p936-stage'
RID = 'm4p936-sparc'
CMDFILE = '08_build/runs/tools/%s.cmd' % RID
COLLECT = 'scratch/p936/collect.out'
FP_BASE = ('08_build/artifacts/m3p935/tools-post.txt', '999e65712e5d2fc67aa63da8e766b14f14df8637ee404e6e42ae4bf46995d8e7')
FP936 = ('08_build/artifacts/m4p936/tools-pre.txt', '08_build/artifacts/m4p936/tools-post.txt')
UP = '01_resources/upstream/next-gcc-2.7.2/'
GMAN = '01_resources/manifests/next-gcc-2.7.2.json'
GCC = ['libgcc2.c', 'longlong.h', 'defaults.h', 'machmode.h', 'machmode.def', 'config/next/nextstep.def']
MIRROR = '01_resources/local_mirrors/headers/NextDeveloper/Headers/'
MIRROR_LIST = '09_validation/reconstruction/s4c-nextdev-headers-20261002.json'
SDK_GENERIC = ['ansi/stddef.h', 'ansi/machine/stddef.h', 'architecture/ARCH_INCLUDE.h']
SPARC_SDK = '08_build/artifacts/m0p792/sdk-sparc/'
SPARC_SDK_LIST = '08_build/artifacts/m0p792/sdk-sparc.target-sha.txt'
SDK_SPARC = ['ansi/sparc/stddef.h', 'ansi/sparc/stdtypes.h']
M68 = collections.OrderedDict([('ashldi3.c', '52fe9026b01069cd'), ('lshldi3.c', '150d45305ef68e76'), ('lshrdi3.c', 'a4fe679dff8b4787'),
                               ('udivdi3.c', '35dde8b0119d1136'), ('umoddi3.c', '78019ed14f242bf8'), ('dword.h', '91db533a1efc99de')])
GEN = collections.OrderedDict([
    ('tconfig.h', '/* plan 936 probe header (project text, not 07): host sizes for machmode.h (the values of the x86 xm-i386.h; SPARC\n'
                  '   sizes from the plan 792 ABI probe), then the target header.  A reproduction choice, not evidence of the original build. */\n'
                  '#define HOST_BITS_PER_CHAR 8\n#define HOST_BITS_PER_SHORT 16\n#define HOST_BITS_PER_INT 32\n#define HOST_BITS_PER_LONG 32\n'
                  '#define HOST_BITS_PER_LONGLONG 64\n#include "tm.h"\n'),
    ('tm.h', '/* plan 936 probe header (project text, not 07): the two target macros libgcc2.c needs for its DI sections on SPARC\n'
             '   (big-endian words: the original __negdi2 uses %i0 as the high word), and the NeXT libgcc names that NeXT\n'
             '   config/next/nextstep.h:814-815 includes under NEXT_LIBGCC_NAMES.  No NeXT SPARC config header is used. */\n'
             '#define BITS_PER_UNIT 8\n#define WORDS_BIG_ENDIAN 1\n#include "next/nextstep.def"\n')])
CLZ = 0xf00f4a98
CLZ_BYTES = bytes([0, 1] + [2] * 2 + [3] * 4 + [4] * 8 + [5] * 16 + [6] * 32 + [7] * 64 + [8] * 128)
# (symbol, libgcc2.c section or None, original address, size, __TEXT,__const allowed); plan 936.1, original order
UNITS = [('__negdi2', 'negdi2', 0xf000532c, 40, False), ('__lshldi3', None, 0xf0005354, 76, False), ('__lshrdi3', 'lshrdi3', 0xf00053a0, 76, False),
         ('__ashldi3', 'ashldi3', 0xf00053ec, 76, False), ('__ashrdi3', 'ashrdi3', 0xf0005438, 76, False), ('__ffsdi2', 'ffsdi2', 0xf0005484, 64, False),
         ('__muldi3', 'muldi3', 0xf00054c4, 212, False), ('__udivmoddi4', 'udivmoddi4', 0xf0005598, 1824, True),
         ('__divdi3', 'divdi3', 0xf0005cb8, 136, True), ('__moddi3', 'moddi3', 0xf0005d40, 136, True), ('__umoddi3', 'umoddi3', 0xf0005dc8, 40, True),
         ('__udivdi3', 'udivdi3', 0xf0005df0, 44, True), ('__cmpdi2', 'cmpdi2', 0xf0005e1c, 68, False), ('__ucmpdi2', 'ucmpdi2', 0xf0005e60, 68, False)]
M_UNITS = [('ashldi3', '__ashldi3'), ('lshldi3', '__lshldi3'), ('lshrdi3', '__lshrdi3'), ('udivdi3', '__udivdi3'), ('umoddi3', '__umoddi3')]
HEAD = ['/bin/cc', '-arch', 'sparc', '-static', '-fwritable-strings', '-traditional-cpp', '-nostdinc', '-g', '-O2', '-fno-omit-frame-pointer']
GDEF = ['-DIN_GCC', '-DIN_LIBGCC2', '-D__GCC_FLOAT_NOT_NEEDED']
GINC = ['-Isrc/gen', '-Isrc/gcc', '-Isrc/gcc/config', '-Isrc/nextdev', '-Isrc/nextdev/ansi']
VIDS = ('g', 'n', 'm')
MH_OBJECT = 1


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m4_sparc_libgcc.py) ----
def out_name(vid, sym):
    assert vid in VIDS and sym.startswith('__')
    return 'P936%s__%s.o' % (vid, sym[2:])


def g_line(vid, section, sym):
    """the compile line of one libgcc2.c section: g as is, n with -DNO_ASM."""
    assert vid in ('g', 'n') and re.match(r'^[a-z0-9]+$', section)
    return ' '.join(['RUN'] + HEAD + GDEF + (['-DNO_ASM'] if vid == 'n' else []) + ['-DL_' + section] + GINC
                    + ['-c', 'src/gcc/libgcc2.c', '-o', 'stage/' + out_name(vid, sym)])


def m_line(stem, sym):
    return ' '.join(['RUN'] + HEAD + ['-Isrc', '-c', 'src/machdep/m68k/%s.c' % stem, '-o', 'stage/' + out_name('m', sym)])


def plan_units():
    """[(vid, symbol, compile line)] in run order: g sections, n sections, m files."""
    out = [(v, sym, g_line(v, sec, sym)) for v in ('g', 'n') for sym, sec, *_ in UNITS if sec]
    return out + [('m', sym, m_line(stem, sym)) for stem, sym in M_UNITS]


def commands():
    runs, exps = [], []
    for vid, sym, c in plan_units():
        runs += [W.dep_line(c), c]
        exps.append('EXPECT ' + out_name(vid, sym))
    return runs, exps


def dep_paths(text):
    """the file names of a cc -M output (targets and continuation marks dropped)."""
    toks = text.replace('\\\n', ' ').split()
    return [t for t in toks if not t.endswith(':') and t != '\\']


def deps_in_stage(text, stage_files):
    p = dep_paths(text)
    return bool(p) and all(x.startswith('src/') and x[4:] in stage_files for x in p)


def integrity(ob, syms, name, const_allowed):
    """MH_OBJECT; sections: __TEXT,__text first, otherwise only __TEXT,__const (and that only where allowed), no repeats;
    exactly one external definition of the name, in __text.  syms = non-STABS symbols (obj_symbols)."""
    secs = [(s['segname'], s['sectname']) for s in ob['sections']]
    sec_ok = (bool(secs) and secs[0] == ('__TEXT', '__text') and len(secs) == len(set(secs))
              and set(secs) <= {('__TEXT', '__text'), ('__TEXT', '__const')} and (const_allowed or ('__TEXT', '__const') not in secs))
    ext = [y for y in syms if y[1] == 'SECT' and y[3] and y[0] == name]
    return dict(mh_object=ob['filetype'] == MH_OBJECT, sections_ok=sec_ok, name_once=len(ext) == 1 and ext[0][2] == '__text')


def exact_shape(ob, syms, name, size):
    """the object holds only the function (and, with __const, the 256 B table with one local symbol at its start)."""
    secs = {(s['segname'], s['sectname']): s['size'] for s in ob['sections']}
    defined = sorted(y for y in syms if y[1] == 'SECT')
    want = [(name, 'SECT', '__text', True, 0)]
    if ('__TEXT', '__const') in secs:
        loc = [y for y in defined if y[2] == '__const']
        return (secs == {('__TEXT', '__text'): size, ('__TEXT', '__const'): 256} and len(loc) == 1 and loc[0][3] is False and loc[0][4] == 0
                and sorted(y for y in defined if y[2] != '__const') == want)
    return secs == {('__TEXT', '__text'): size} and defined == want


def judge(run_ok, global_ok, compiled, gate, shape, placements, pin, functions, l1, addr, size, const_ok):
    if not run_ok or not global_ok:
        return dict(status='invalid', supported=False)
    if not compiled:
        return dict(status='compile failed', supported=False)
    if not all(gate.values()):
        return dict(status='invalid', supported=False)
    tf = [f for f in functions if f['section'] == '__TEXT,__text']
    sup = (shape and placements == pin and len(tf) == 1 and tf[0]['range'] == [0, size] and tf[0]['image_range'] == [addr, addr + size]
           and tf[0]['verdict'] == 'MATCH' and not tf[0]['bytes'] and not tf[0]['refs_differ'] and not tf[0]['refs_unverified']
           and const_ok and l1['verdict'] == 'OBJECT_MATCH' and l1['reasons'] == [])
    return dict(status='supported' if sup else 'not supported', supported=sup)


# ---- file parts ----
def stage_sources():
    """[(stage path, source path, sha)] with every source checked against its pinned list."""
    gm = {f['path']: f['sha256'] for f in json.load(open(GMAN))['files']}
    ml = {x['path']: x['sha256'] for x in json.load(open(MIRROR_LIST))['target_files']}
    sl = {}
    for l in open(SPARC_SDK_LIST).read().split('\n'):
        if l.strip():
            h, sz, p_ = l.split(' ', 2)
            sl[p_] = h
    rows = []
    for r in GCC:
        s = UP + r
        assert not os.path.islink(s) and gm['next-gcc-2.7.2/' + r] == sha(s), r
        rows.append(('gcc/' + r, s, sha(s)))
    for r in SDK_GENERIC:
        s = MIRROR + r
        assert not os.path.islink(s) and ml['/NextDeveloper/Headers/' + r] == sha(s), r
        rows.append(('nextdev/' + r, s, sha(s)))
    for r in SDK_SPARC:
        s = SPARC_SDK + r
        assert not os.path.islink(s) and sl['/NextDeveloper/Headers/' + r] == sha(s), r
        rows.append(('nextdev/' + r, s, sha(s)))
    for f, h16 in M68.items():
        s = '07_kernel/src/machdep/m68k/' + f
        assert not os.path.islink(s) and sha(s).startswith(h16), f
        rows.append(('machdep/m68k/' + f, s, sha(s)))
    return rows


def cmd_stage():
    assert not os.path.exists(STAGE) and not os.path.exists(STAGE + '.manifest.json'), STAGE
    rows = stage_sources()
    os.makedirs(STAGE)
    files = []
    for dst, src, h in rows:
        d = os.path.join(STAGE, dst)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copyfile(src, d)
        assert sha(d) == h
        files.append([dst, src, h])
    for n, t in GEN.items():
        d = os.path.join(STAGE, 'gen', n)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        open(d, 'w').write(t)
        files.append(['gen/' + n, 'generated by m4_sparc_libgcc.py (plan 936 probe header)', sha(d)])
    assert P.walk(STAGE) == {f[0]: f[2] for f in files}
    json.dump(dict(plan=936, script='10_tools/reconstruction/m4_sparc_libgcc.py', files=files,
                   license='GCC files: GPL v2+ with the libgcc2.c exception (D050); SDK files: license TBD (D017); 07 m68k files: project (D145); '
                           'gen: project'), open(STAGE + '.manifest.json', 'w'), indent=1)
    print('staged', len(files), 'files', sha(STAGE + '.manifest.json'))


def stage_check():
    m = json.load(open(STAGE + '.manifest.json'))
    w = P.walk(STAGE)
    want = {d: h for d, s, h in stage_sources()}
    want.update({'gen/' + n: hashlib.sha256(t.encode()).hexdigest() for n, t in GEN.items()})
    assert w == {e[0]: e[2] for e in m['files']} == want and m['plan'] == 936, 'stage differs from its manifest or its sources'
    return w


def cmd_cmd():
    stage_check()
    runs, exps = commands()
    assert len(runs) == 62 and len(exps) == 31 and not os.path.exists(CMDFILE), CMDFILE
    with open(CMDFILE, 'w') as f:
        f.write('# plan 936 (D243-D245): the libgcc2.c sections (g as is, n with -DNO_ASM) and the 07 m68k C files (m) for SPARC, -M then compile per unit, from %s\n'
                % STAGE)
        f.write('\n'.join(runs + exps) + '\n')
    print(CMDFILE, len(runs), len(exps))


def run_info(runs, exps):
    rdir = os.path.join('08_build/runs', RID)
    chk = collections.OrderedDict()
    chk['no_FAILED'] = not os.path.exists(os.path.join(rdir, 'FAILED'))
    chk['DONE_id'] = open(os.path.join(rdir, 'DONE')).read().split() == [RID, str(len(runs))]
    exp = open(os.path.join(rdir, 'input.expected')).read()
    chk['inputs'] = open(os.path.join(rdir, 'input.actual')).read() == exp == open(os.path.join(rdir, 'input.actual2')).read()
    chk['input_files_now'] = all(sha(os.path.join(rdir, rel)) == h and os.path.getsize(os.path.join(rdir, rel)) == int(sz)
                                 for h, sz, rel in (l.split(' ') for l in exp.split('\n') if l))
    chk['tools'] = open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read() == open(V.TOOLS_REF).read()
    chk['prepare_src'] = os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == STAGE
    chk['copied_src_is_stage'] = P.walk(os.path.join(rdir, 'src')) == P.walk(STAGE)
    chk['regular_only'] = open(os.path.join(rdir, 'nonregular')).read() == '' and open(os.path.join(rdir, 'hardlinks')).read() == ''
    rc = open(os.path.join(rdir, 'run.cmd')).read().split('\n')
    chk['run_line'] = [l for l in rc if l.startswith('RUN ')] == runs and [l for l in rc if l.startswith('EXPECT ')] == exps
    chk['cmd_file'] = open(CMDFILE).read().split('\n')[1:-1] == runs + exps
    pub = os.path.isdir(os.path.join(rdir, 'out'))
    base = os.path.join(rdir, 'out' if pub else 'stage')
    status = [l.split() for l in open(os.path.join(base, '_log', 'status')).read().splitlines()]
    chk['status_lines'] = V.status_ok(status, len(runs))
    chk['dep_lines_ok'] = all(status[i][1] == '0' for i in range(0, len(status), 2)) if chk['status_lines'] else False
    failed = {i: exps[i // 2].split()[1] for i in range(1, len(status), 2) if status[i][1] != '0'} if chk['status_lines'] else {}
    stage_files = P.walk(STAGE)
    chk['deps_in_stage'] = chk['status_lines'] and all(deps_in_stage(open(os.path.join(base, '_log', '%02d.out' % i)).read(), stage_files)
                                                       for i in range(0, len(status), 2))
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
        chk['failure_shape'] = bool(failed) and L.collect_ok(open(COLLECT).read(), failed)
    logs = {k: dict(err=sha(os.path.join(base, '_log', '%02d.err' % k)), out=sha(os.path.join(base, '_log', '%02d.out' % k))) for k in range(len(status))}
    return rdir, pub, base, status, chk, logs, failed


def original_ok(O):
    ok = all(O.single(sym) == addr and O.extent(addr) == size for sym, sec, addr, size, c in UNITS)
    hits = [m.start() for m in re.finditer(re.escape(CLZ_BYTES), O.img.d)]
    cs = [s for s in O.img.o['sections'] if (s['segname'], s['sectname']) == ('__TEXT', '__const')][0]
    return ok and len(hits) == 1 and cs['addr'] + hits[0] - cs['offset'] == CLZ and cs['addr'] == CLZ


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
    fp = [open(x).read() for x in FP936]
    S['fingerprints_ok'] = sha(FP_BASE[0]) == FP_BASE[1] and fp[0] == fp[1] == open(FP_BASE[0]).read()
    S['original_ok'] = original_ok(O)
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'stage_ok', 'fingerprints_ok', 'original_ok'))
    runs, exps = commands()
    rdir, pub, base, status, chk, logs, failed = run_info(runs, exps)
    run_ok = all(chk.values())
    S['run'] = collections.OrderedDict(run=RID, published=pub, status=status, run_checks=chk, failed_compiles=failed, logs=logs)
    info = {u[0]: u for u in UNITS}
    U = collections.OrderedDict()
    objs = {}
    for i, (vid, sym, line) in enumerate(plan_units()):
        _, sec, addr, size, const_allowed = info[sym]
        u = collections.OrderedDict(variant=vid, symbol=sym)
        p = os.path.join(base, out_name(vid, sym))
        compiled = run_ok and status[2 * i + 1][1] == '0' and os.path.isfile(p)
        u['stderr'] = open(os.path.join(base, '_log', '%02d.err' % (2 * i + 1)), 'rb').read().decode('latin1')
        u['dep_stderr_empty'] = open(os.path.join(base, '_log', '%02d.err' % (2 * i)), 'rb').read() == b''
        if compiled:
            ob = macho_obj.parse(open(p, 'rb').read())
            u['object'] = [p, sha(p)]
            objs[(vid, sym)] = u['object'][1]
            u['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
            syms = obj_symbols(ob)
            u['symbols'] = sorted(syms)
            g = integrity(ob, syms, sym, const_allowed)
            u['integrity'] = g
            shape = exact_shape(ob, syms, sym, size)
            u['exact_shape'] = shape
            pl = O.mod.placements_from_image(O.img, p)
            u['placement_from_name'] = {k: hex(v) for k, v in pl.items()}
            pin = {'__TEXT,__text': addr}
            if any(s['sectname'] == '__const' for s in ob['sections']):
                pin['__TEXT,__const'] = CLZ
            c = O.mod.compare(O.img, p, dict(pin), None, {'__TEXT,__text'})
            u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
            u['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
            u['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], image_range=f['image_range'], verdict=f['verdict'],
                                   bytes=f['byte_differences'], refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified'])) for f in c['functions']]
            cs = c['sections'].get('__TEXT,__const')
            const_ok = cs is None or (cs.get('size') == 256 and cs.get('address') == CLZ and not any(
                f['section'] == '__TEXT,__const' and (f['bytes'] or f['refs_differ'] or f['refs_unverified']) for f in u['functions']))
            u['const_ok'] = const_ok
            j = judge(run_ok, S['global_ok'], True, g, shape, {k: v for k, v in pl.items() if k == '__TEXT,__text'}, {'__TEXT,__text': addr},
                      u['functions'], u['l1'], addr, size, const_ok)
            if j['supported'] and pl != {'__TEXT,__text': addr}:
                j = dict(status='not supported', supported=False)        # a name placement beyond __text is not expected
            u.update(j)
            if not u['supported'] and all(g.values()):
                fr = P.func_report(O, p, None)
                u['func_report'] = {n: dict(size=x['size'], extent=x['extent'], verdict=x['verdict'], status=x['status'], bytes=x['byte_differences'],
                                            refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified'])) for n, x in sorted(fr.items())}
        else:
            u.update(judge(run_ok, S['global_ok'], False, None, None, None, None, None, None, addr, size, None))
        U['%s:%s' % (vid, sym)] = u
    S['units'] = U
    S['same_object_g_n'] = {sym: (objs.get(('g', sym)) == objs.get(('n', sym))) if ('g', sym) in objs and ('n', sym) in objs else None
                            for sym, sec, *_ in UNITS if sec}
    S['table'] = collections.OrderedDict()
    for sym, sec, *_ in UNITS:
        row = collections.OrderedDict()
        for vid in ('g', 'n'):
            row[vid] = U['%s:%s' % (vid, sym)]['status'] if sec else 'no candidate'
        row['m'] = U['m:%s' % sym]['status'] if 'm:%s' % sym in U else 'no candidate'
        S['table'][sym] = row
    here = os.path.dirname(os.path.abspath(__file__))
    files = [STAGE + '.manifest.json', FP_BASE[0]] + list(FP936) + [CMDFILE] + [os.path.join(rdir, x) for x in ('run.cmd', 'output.manifest', 'input.expected')]
    files += [UP + r for r in GCC] + ['07_kernel/src/machdep/m68k/' + f for f in M68]
    if os.path.exists(COLLECT):
        files.append(COLLECT)
    json.dump(dict(plan=936, decisions=['D243', 'D244', 'D245'], stage=STAGE, run=RID, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={n: sha(os.path.join(here, n)) for n in ('m4_sparc_libgcc.py', 'm4_sparc_libc.py', 'm5_sparc_vmunix.py', 'm3_sparc_wide.py',
                                                                  'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); 07 unchanged; candidates: the NeXT GCC 2.7.2 libgcc2.c sections as acquired (D050) with two '
                          'generated probe headers, and the 07 m68k C files (D145); a supported probe is not an acceptance; byte agreement does not fix the source '
                          'version or the original build command',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict(global_ok=S['global_ok'], run=dict(published=pub, failed=failed, checks_ok=run_ok), table=S['table'],
                          same_object_g_n=S['same_object_g_n']), indent=1))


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
        failed = {i: exps[i // 2].split()[1] for i in range(1, len(status), 2) if status[i][1] != '0'}
        ok = V.status_ok(status, len(runs)) and all(status[i][1] == '0' for i in range(0, len(status), 2)) and L.collect_ok(open(a[1]).read(), failed)
        print('failed compiles', failed)
        sys.exit(0 if ok else 1)
    elif len(a) == 2 and a[0] == 'compare':
        cmd_compare(a[1])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
