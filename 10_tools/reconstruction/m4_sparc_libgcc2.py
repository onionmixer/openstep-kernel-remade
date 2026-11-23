#!/usr/bin/env python3
"""m4_sparc_libgcc2.py -- plan 937 (M4-SPARC-7, D248): SPARC probe of the four division wrappers (__divdi3, __moddi3, __umoddi3, __udivdi3)
in a non-inline form and of __lshldi3, in one run m4p937-sparc from the probe stage m4p937-stage:
  the division wrappers from a local probe variant of the NeXT GCC 2.7.2 libgcc2.c (gcc/libgcc2-v937.c, made here: __negdi2 only in
  L_negdi2, no automatic L_udivmoddi4 in the division sections, a `DItype __negdi2 ();` declaration in L_divdi3 and L_moddi3), so that
  __negdi2 and __udivmoddi4 are external calls;
  __lshldi3 from the unchanged libgcc2.c L_ashldi3 section with -D_ashldi3=_lshldi3 (nextstep.def: __ashldi3 -> _ashldi3 -> _lshldi3);
flag sets g (as is) and n (+ -DNO_ASM) as in plan 936.  The stage and the variant are local (08_build/runs is ignored), not 07.
07 unchanged; SPARC only; nothing is accepted here (D247: the adopted text will be project-authored C written from the bytes).
  python3 10_tools/reconstruction/m4_sparc_libgcc2.py stage | cmd | collect-ok COLLECT_OUTPUT | compare RECORD.json
"""
import sys, os, json, hashlib, collections, shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vmunix as V
import m3_sparc_wide as W
import m4_sparc_libc as L
import m4_sparc_libgcc as G
from m5_sparc_vmkern import obj_symbols

STAGE = '08_build/runs/tools/m4p937-stage'
RID = 'm4p937-sparc'
CMDFILE = '08_build/runs/tools/%s.cmd' % RID
COLLECT = 'scratch/p937/collect.out'
FP_BASE = ('08_build/artifacts/m4p936/tools-post.txt', None)            # SHA filled from the plan 936 record inputs (below)
FP937 = ('08_build/artifacts/m4p937/tools-pre.txt', '08_build/artifacts/m4p937/tools-post.txt')
REC936 = '09_validation/reconstruction/m4-sparc-libgcc-936-20261122.json'
VARIANT = 'gcc/libgcc2-v937.c'
MARK = ('/* plan 937 probe variant of the NeXT GCC 2.7.2 libgcc2.c (local probe stage only, not 07): __negdi2 only in L_negdi2, '
        'no automatic L_udivmoddi4 in the division sections, an external __negdi2 declaration in L_divdi3 and L_moddi3. */')
NEG_OLD = ['#if defined (L_negdi2) || defined (L_divdi3) || defined (L_moddi3)', '#if defined (L_divdi3) || defined (L_moddi3)', 'static inline', '#else',
           'PRIVATE_EXTERN', '#endif']
NEG_NEW = ['#if defined (L_negdi2)', 'PRIVATE_EXTERN']
UDM_OLD = ['#if (defined (L_udivdi3) || defined (L_divdi3) || \\', '     defined (L_umoddi3) || defined (L_moddi3))', '#define L_udivmoddi4', '#endif']
NEG_DECL = 'DItype __negdi2 ();'
# (symbol, libgcc2.c section, original address, size, undefined symbols expected); plan 937.1 / 937.2
UNITS = [('__lshldi3', 'ashldi3', 0xf0005354, 76, ()), ('__divdi3', 'divdi3', 0xf0005cb8, 136, ('__negdi2', '__udivmoddi4')),
         ('__moddi3', 'moddi3', 0xf0005d40, 136, ('__negdi2', '__udivmoddi4')), ('__umoddi3', 'umoddi3', 0xf0005dc8, 40, ('__udivmoddi4',)),
         ('__udivdi3', 'udivdi3', 0xf0005df0, 44, ('__udivmoddi4',))]
VIDS = ('g', 'n')


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m4_sparc_libgcc2.py) ----
def variant_text(src):
    """the probe variant from the libgcc2.c text (str, latin-1 decoded); every replaced line is asserted first."""
    l = src.split('\n')
    assert len(l) == 2687 and l[-1] == ''
    assert l[154:160] == NEG_OLD and l[160:162] == ['DItype', '__negdi2 (u)']
    assert l[428:432] == UDM_OLD and l[433] == '#ifdef L_udivmoddi4'
    assert l[672:674] == ['#ifdef L_divdi3', 'UDItype __udivmoddi4 ();'] and l[702:704] == ['#ifdef L_moddi3', 'UDItype __udivmoddi4 ();']
    out = [MARK] + l[:154] + NEG_NEW + l[160:428] + l[432:674] + [NEG_DECL] + l[674:704] + [NEG_DECL] + l[704:]
    return '\n'.join(out)


def out_name(vid, sym):
    assert vid in VIDS and sym.startswith('__')
    return 'P937%s__%s.o' % (vid, sym[2:])


def line(vid, sym):
    sec = {u[0]: u[1] for u in UNITS}[sym]
    src, extra = ('libgcc2.c', ['-D_ashldi3=_lshldi3']) if sym == '__lshldi3' else ('libgcc2-v937.c', [])
    return ' '.join(['RUN'] + G.HEAD + G.GDEF + (['-DNO_ASM'] if vid == 'n' else []) + extra + ['-DL_' + sec] + G.GINC
                    + ['-c', 'src/gcc/' + src, '-o', 'stage/' + out_name(vid, sym)])


def plan_units():
    return [(v, u[0], line(v, u[0])) for v in VIDS for u in UNITS]


def commands():
    runs, exps = [], []
    for vid, sym, c in plan_units():
        runs += [W.dep_line(c), c]
        exps.append('EXPECT ' + out_name(vid, sym))
    return runs, exps


def want_symbols(sym, undef):
    return sorted([(sym, 'SECT', '__text', True, 0)] + [(u, 'UNDF', None, True, 0) for u in undef])


# ---- file parts ----
def stage_rows():
    """[(stage path, source, sha)]: the plan 936 GCC six and SDK five (pinned lists checked by plan 936's stage_sources)."""
    return [r for r in G.stage_sources() if not r[0].startswith('machdep/')]


def expected_stage():
    w = {d: h for d, s, h in stage_rows()}
    w.update({'gen/' + n: hashlib.sha256(t.encode()).hexdigest() for n, t in G.GEN.items()})
    v = variant_text(open(G.UP + 'libgcc2.c', 'rb').read().decode('latin1')).encode('latin1')
    w[VARIANT] = hashlib.sha256(v).hexdigest()
    return w, v


def cmd_stage():
    assert not os.path.exists(STAGE) and not os.path.exists(STAGE + '.manifest.json'), STAGE
    rows = stage_rows()
    want, vtext = expected_stage()
    os.makedirs(STAGE)
    files = []
    for dst, src, h in rows:
        d = os.path.join(STAGE, dst)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copyfile(src, d)
        assert sha(d) == h
        files.append([dst, src, h])
    for n, t in G.GEN.items():
        d = os.path.join(STAGE, 'gen', n)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        open(d, 'w').write(t)
        files.append(['gen/' + n, 'generated by m4_sparc_libgcc.py (the plan 936 probe header text)', sha(d)])
    d = os.path.join(STAGE, VARIANT)
    open(d, 'wb').write(vtext)
    files.append([VARIANT, 'generated by m4_sparc_libgcc2.py from ' + G.UP + 'libgcc2.c (plan 937 probe variant)', sha(d)])
    assert P.walk(STAGE) == {f[0]: f[2] for f in files} == want
    json.dump(dict(plan=937, script='10_tools/reconstruction/m4_sparc_libgcc2.py', files=files,
                   license='GCC files and the variant: GPL v2+ with the libgcc2.c exception (D050), local probe only; SDK files: license TBD (D017); gen: project'),
              open(STAGE + '.manifest.json', 'w'), indent=1)
    print('staged', len(files), 'files', sha(STAGE + '.manifest.json'))


def stage_check():
    m = json.load(open(STAGE + '.manifest.json'))
    w = P.walk(STAGE)
    want, _ = expected_stage()
    assert w == {e[0]: e[2] for e in m['files']} == want and m['plan'] == 937, 'stage differs from its manifest or its sources'
    return w


def cmd_cmd():
    stage_check()
    runs, exps = commands()
    assert len(runs) == 20 and len(exps) == 10 and not os.path.exists(CMDFILE), CMDFILE
    with open(CMDFILE, 'w') as f:
        f.write('# plan 937 (D248): the division wrappers from the probe variant (non-inline) and __lshldi3 (L_ashldi3 renamed) for SPARC, g and n, '
                '-M then compile per unit, from %s\n' % STAGE)
        f.write('\n'.join(runs + exps) + '\n')
    print(CMDFILE, len(runs), len(exps))


def run_info(runs, exps):
    """the plan 936 run checks (m4_sparc_libgcc.run_info) for this run, stage, command file and collect output."""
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
    chk['deps_in_stage'] = chk['status_lines'] and all(G.deps_in_stage(open(os.path.join(base, '_log', '%02d.out' % i)).read(), stage_files)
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
    return all(O.single(sym) == addr and O.extent(addr) == size for sym, sec, addr, size, u in UNITS) and O.single('__negdi2') == 0xf000532c \
        and O.single('__udivmoddi4') == 0xf0005598


def fp_base_sha():
    return json.load(open(REC936))['inputs'][FP_BASE[0]]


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
    fp = [open(x).read() for x in FP937]
    S['fingerprints_ok'] = sha(FP_BASE[0]) == fp_base_sha() and fp[0] == fp[1] == open(FP_BASE[0]).read()
    S['original_ok'] = original_ok(O)
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'stage_ok', 'fingerprints_ok', 'original_ok'))
    runs, exps = commands()
    rdir, pub, base, status, chk, logs, failed = run_info(runs, exps)
    run_ok = all(chk.values())
    S['run'] = collections.OrderedDict(run=RID, published=pub, status=status, run_checks=chk, failed_compiles=failed, logs=logs)
    info = {u[0]: u for u in UNITS}
    U, objs = collections.OrderedDict(), {}
    for i, (vid, sym, ln) in enumerate(plan_units()):
        _, sec, addr, size, undef = info[sym]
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
            g = G.integrity(ob, syms, sym, False)
            u['integrity'] = g
            u['exact_shape'] = G.exact_shape(ob, syms, sym, size)
            u['symbols_ok'] = sorted(syms) == want_symbols(sym, undef)
            pl = O.mod.placements_from_image(O.img, p)
            u['placement_from_name'] = {k: hex(v) for k, v in pl.items()}
            c = O.mod.compare(O.img, p, {'__TEXT,__text': addr}, None, {'__TEXT,__text'})
            u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
            u['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
            u['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], image_range=f['image_range'], verdict=f['verdict'],
                                   bytes=f['byte_differences'], refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified'])) for f in c['functions']]
            j = G.judge(run_ok, S['global_ok'], True, g, u['exact_shape'] and u['symbols_ok'], {k: v for k, v in pl.items() if k == '__TEXT,__text'},
                        {'__TEXT,__text': addr}, u['functions'], u['l1'], addr, size, True)
            if j['supported'] and pl != {'__TEXT,__text': addr}:
                j = dict(status='not supported', supported=False)
            u.update(j)
            if not u['supported'] and all(g.values()):
                fr = P.func_report(O, p, None)
                u['func_report'] = {n: dict(size=x['size'], extent=x['extent'], verdict=x['verdict'], status=x['status'], bytes=x['byte_differences'],
                                            refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified'])) for n, x in sorted(fr.items())}
        else:
            u.update(G.judge(run_ok, S['global_ok'], False, None, None, None, None, None, None, addr, size, None))
        U['%s:%s' % (vid, sym)] = u
    S['units'] = U
    S['same_object_g_n'] = {u[0]: (objs.get(('g', u[0])) == objs.get(('n', u[0]))) if ('g', u[0]) in objs and ('n', u[0]) in objs else None for u in UNITS}
    S['table'] = collections.OrderedDict((u[0], collections.OrderedDict((v, U['%s:%s' % (v, u[0])]['status']) for v in VIDS)) for u in UNITS)
    here = os.path.dirname(os.path.abspath(__file__))
    files = [STAGE + '.manifest.json', FP_BASE[0], REC936] + list(FP937) + [CMDFILE] + [os.path.join(rdir, x) for x in ('run.cmd', 'output.manifest', 'input.expected')]
    files += [G.UP + r for r in G.GCC]
    if os.path.exists(COLLECT):
        files.append(COLLECT)
    json.dump(dict(plan=937, decisions=['D246', 'D247', 'D248'], stage=STAGE, run=RID, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={n: sha(os.path.join(here, n)) for n in ('m4_sparc_libgcc2.py', 'm4_sparc_libgcc.py', 'm4_sparc_libc.py', 'm5_sparc_vmunix.py',
                                                                  'm3_sparc_wide.py', 'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py',
                                                                  'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); 07 unchanged; candidates: a local probe variant of the NeXT GCC 2.7.2 libgcc2.c (D050) '
                          'for the division wrappers and the L_ashldi3 section renamed for __lshldi3; a supported probe is not an acceptance (D247); byte '
                          'agreement does not fix the source version or the original build command',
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
