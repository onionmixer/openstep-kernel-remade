#!/usr/bin/env python3
"""m4_sparc_dihelp.py -- plan 938 (M4-SPARC-8, D247, D249, D250): probe of the fourteen SPARC 64-bit helpers as one project-authored C file
(src/machdep/i386/libc/dihelp.c, written from the original bytes), compiled with the kernel libc command line (m3p935-cc) inside a copy of
m3p935-stage, one object compared with the original: __TEXT,__text 2936 B pinned at 0xf000532c, __TEXT,__const 256 B at 0xf00f4a98.
Iterations pNN (at most 8): stage 08_build/runs/tools/m4p938-pNN-stage, run m4p938-sparc-pNN.  07 unchanged; nothing accepted here.
  python3 10_tools/reconstruction/m4_sparc_dihelp.py stage NN SOURCE | cmd NN | compare NN RECORD.json | diff NN
"""
import sys, os, json, hashlib, collections, shutil, struct, re

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vmunix as V
import m3_sparc_wide as W
from m5_sparc_vmkern import obj_symbols

BASE = '08_build/runs/tools/m3p935-stage'
BASE_RUN = '08_build/runs/m3p935-cc'
REL = 'src/machdep/i386/libc/dihelp.c'
KLINE = 459                                                  # the strchr compile line of m3p935-cc/run.cmd (plan 938.1)
KSRC, KOUT = 'src/src/machdep/i386/libc/strchr.c', 'stage/V935__L2_010__strchr.o'
FP_BASE = '08_build/artifacts/m4p937/tools-post.txt'
REC937 = '09_validation/reconstruction/m4-sparc-libgcc-937-20261122.json'
TEXT, CONST = 0xf000532c, 0xf00f4a98
FUNCS = [('__negdi2', 0xf000532c, 40), ('__lshldi3', 0xf0005354, 76), ('__lshrdi3', 0xf00053a0, 76), ('__ashldi3', 0xf00053ec, 76),
         ('__ashrdi3', 0xf0005438, 76), ('__ffsdi2', 0xf0005484, 64), ('__muldi3', 0xf00054c4, 212), ('__udivmoddi4', 0xf0005598, 1824),
         ('__divdi3', 0xf0005cb8, 136), ('__moddi3', 0xf0005d40, 136), ('__umoddi3', 0xf0005dc8, 40), ('__udivdi3', 0xf0005df0, 44),
         ('__cmpdi2', 0xf0005e1c, 68), ('__ucmpdi2', 0xf0005e60, 68)]
TEXT_SIZE, CONST_SIZE = 2936, 256
UNDEF = ['.udiv', '.umul', '.urem', '_ffs']
CPU_SPARC = 14
CLZ_BYTES = bytes([0, 1] + [2] * 2 + [3] * 4 + [4] * 8 + [5] * 16 + [6] * 32 + [7] * 64 + [8] * 128)
MAX_ITER = 8


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def vid(nn):
    assert re.match(r'^[0-9]{2}$', nn) and 1 <= int(nn) <= MAX_ITER, nn
    return 'p' + nn


def stage(nn):
    return '08_build/runs/tools/m4p938-%s-stage' % vid(nn)


def rid(nn):
    return 'm4p938-sparc-%s' % vid(nn)


def out(nn):
    return 'P938%s__dihelp.o' % vid(nn)


def cmdfile(nn):
    return '08_build/runs/tools/%s.cmd' % rid(nn)


def collect(nn):
    return 'scratch/p938/collect-%s.out' % vid(nn)


def fp(nn):
    return ('08_build/artifacts/m4p938/%s-tools-pre.txt' % vid(nn), '08_build/artifacts/m4p938/%s-tools-post.txt' % vid(nn))


# ---- pure parts (tested by test_m4_sparc_dihelp.py) ----
def kernel_line(run_cmd_lines, nn):
    """the compile line: the m3p935-cc strchr line with the source and the output name changed (each once)."""
    k = run_cmd_lines[KLINE - 1]
    assert k.startswith('RUN /bin/cc -arch sparc ') and k.count(KSRC) == 1 and k.count(KOUT) == 1 and k.endswith(' -o ' + KOUT)
    c = k.replace(KSRC, 'src/' + REL).replace(KOUT, 'stage/' + out(nn))
    assert run_cmd_lines[KLINE - 2] == W.dep_line(k)
    return c


def src_entries(expected_text):
    """{path under src/: (sha, size)} from a kr_run input.expected text."""
    o = {}
    for l in expected_text.split('\n'):
        if l:
            h, sz, rel = l.split(' ')
            if rel.startswith('src/'):
                assert rel[4:] not in o
                o[rel[4:]] = (h, int(sz))
    return o


def gates(ob, syms):
    """plan 938.2 step 4: MH_OBJECT, SPARC, big-endian; exactly __TEXT,__text 2936 (align <= 2) and __TEXT,__const 256 (align <= 3);
    non-STABS symbols exactly: the fourteen external definitions at their original offsets, one local at __const 0, the four undefined."""
    secs = [(s['segname'], s['sectname'], s['size'], s['align']) for s in ob['sections']]
    g = collections.OrderedDict()
    g['mh_object'] = ob['filetype'] == 1
    g['sparc_big_endian'] = ob['cputype'] == CPU_SPARC and ob['endian'] in ('big', '>')
    g['sections_ok'] = (len(secs) == 2 and secs[0][:3] == ('__TEXT', '__text', TEXT_SIZE) and secs[0][3] <= 2
                        and secs[1][:3] == ('__TEXT', '__const', CONST_SIZE) and secs[1][3] <= 3)
    want = sorted([(n, 'SECT', '__text', True, a - TEXT) for n, a, s in FUNCS] + [(u, 'UNDF', None, True, 0) for u in UNDEF])
    loc = [y for y in syms if y[1] == 'SECT' and y[2] == '__const']
    g['symbols_ok'] = (sorted(y for y in syms if not (y[1] == 'SECT' and y[2] == '__const')) == want
                       and len(loc) == 1 and loc[0][3] is False and loc[0][4] == 0)
    return g


def func_sizes(syms):
    """object offsets and sizes (to the next definition or the section end) of the text definitions."""
    t = sorted((y[4], y[0]) for y in syms if y[1] == 'SECT' and y[2] == '__text')
    res = {}
    for i, (o, n) in enumerate(t):
        res[n] = (o, t[i + 1][0] - o if i + 1 < len(t) else None)
    return res


def judge(global_ok, run_state, g, l1, const_equal):
    if not global_ok or run_state == 'bad':
        return dict(status='invalid', supported=False)
    if run_state == 'compile failed':
        return dict(status='compile failed', supported=False)
    if not all(g.values()):
        return dict(status='not supported (gate)', supported=False)
    f = l1['functions']
    tf = [x for x in f if x['section'] == '__TEXT,__text']
    sup = (l1['verdict'] == 'OBJECT_MATCH' and l1['reasons'] == [] and len(tf) == 14 and const_equal
           and [x['names'] for x in tf] == [[n] for n, a, s in FUNCS]
           and all(x['image_range'] == [a, a + s] and x['verdict'] == 'MATCH' and not x['bytes'] and not x['refs_differ'] and not x['refs_unverified']
                   for x, (n, a, s) in zip(tf, FUNCS)))
    return dict(status='supported' if sup else 'not supported', supported=sup)


# ---- file parts ----
def base_check():
    """m3p935-stage = the source tree the m3p935-cc run copied (its input.expected)."""
    w = P.walk(BASE)
    want = src_entries(open(os.path.join(BASE_RUN, 'input.expected')).read())
    assert {k: (h, os.path.getsize(os.path.join(BASE, k))) for k, h in w.items()} == want, 'base stage differs from the m3p935-cc input'
    assert REL not in w
    return w


def stage_check(nn):
    bw = base_check()
    m = json.load(open(stage(nn) + '.manifest.json'))
    w = P.walk(stage(nn))
    assert set(w) == set(bw) | {REL} and all(w[k] == bw[k] for k in bw), 'probe stage differs from the base'
    assert m == dict(plan=938, iteration=vid(nn), base=BASE, base_run=BASE_RUN, stage=stage(nn), added={REL: w[REL]}, source=m['source'])
    assert m['source'][1] == w[REL] and sha(m['source'][0]) == w[REL]
    return w


def cmd_stage(nn, src):
    base_check()
    st = stage(nn)
    assert not os.path.exists(st) and not os.path.exists(st + '.manifest.json'), st
    assert src.startswith('scratch/p938/iter/%s/' % vid(nn)) and src.endswith('/dihelp.c'), src
    shutil.copytree(BASE, st, symlinks=False)
    d = os.path.join(st, REL)
    shutil.copyfile(src, d)
    os.chmod(d, 0o644)
    json.dump(dict(plan=938, iteration=vid(nn), base=BASE, base_run=BASE_RUN, stage=st, added={REL: sha(d)}, source=[src, sha(src)]),
              open(st + '.manifest.json', 'w'), indent=1)
    stage_check(nn)
    print('stage', st, sha(d))


def commands(nn):
    c = kernel_line(open(os.path.join(BASE_RUN, 'run.cmd')).read().split('\n'), nn)
    return [W.dep_line(c), c], ['EXPECT ' + out(nn)]


def cmd_cmd(nn):
    stage_check(nn)
    runs, exps = commands(nn)
    p = cmdfile(nn)
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 938 (%s): the project-authored dihelp.c of %s, -M then compile with the kernel libc line of %s\n' % (vid(nn), stage(nn), BASE_RUN))
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def run_info(nn, runs, exps):
    rdir = os.path.join('08_build/runs', rid(nn))
    chk = collections.OrderedDict()
    chk['no_FAILED'] = not os.path.exists(os.path.join(rdir, 'FAILED'))
    chk['DONE_id'] = open(os.path.join(rdir, 'DONE')).read().split() == [rid(nn), str(len(runs))]
    exp = open(os.path.join(rdir, 'input.expected')).read()
    chk['inputs'] = open(os.path.join(rdir, 'input.actual')).read() == exp == open(os.path.join(rdir, 'input.actual2')).read()
    chk['input_files_now'] = all(sha(os.path.join(rdir, rel)) == h and os.path.getsize(os.path.join(rdir, rel)) == int(sz)
                                 for h, sz, rel in (l.split(' ') for l in exp.split('\n') if l))
    chk['src_is_stage'] = src_entries(exp) == {k: (h, os.path.getsize(os.path.join(stage(nn), k))) for k, h in P.walk(stage(nn)).items()}
    chk['tools'] = open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read() == open(V.TOOLS_REF).read()
    chk['prepare_src'] = os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == stage(nn)
    chk['regular_only'] = open(os.path.join(rdir, 'nonregular')).read() == '' and open(os.path.join(rdir, 'hardlinks')).read() == ''
    rc = open(os.path.join(rdir, 'run.cmd')).read().split('\n')
    chk['run_line'] = [l for l in rc if l.startswith('RUN ')] == runs and [l for l in rc if l.startswith('EXPECT ')] == exps
    chk['cmd_file'] = open(cmdfile(nn)).read().split('\n')[1:-1] == runs + exps
    pub = os.path.isdir(os.path.join(rdir, 'out'))
    base = os.path.join(rdir, 'out' if pub else 'stage')
    status = [l.split() for l in open(os.path.join(base, '_log', 'status')).read().splitlines()]
    chk['status_lines'] = V.status_ok(status, len(runs))
    chk['dep_line_ok'] = chk['status_lines'] and status[0][1] == '0'
    failed = chk['status_lines'] and status[1][1] != '0'
    if pub:
        man = {}
        for l in open(os.path.join(rdir, 'output.manifest')).read().split('\n'):
            if l.strip():
                h, sz, rel = l.split(' ')
                assert rel not in man
                man[rel] = (h, int(sz))
        outset = sorted(os.path.relpath(os.path.join(dp, f), os.path.join(rdir, 'out')) for dp, ds, fs in os.walk(os.path.join(rdir, 'out')) for f in fs)
        chk['output_manifest'] = (not failed and sorted(x[len('stage/'):] for x in man) == [x for x in outset if x != 'run.json']
                                  and all((sha(os.path.join(rdir, 'out', x[len('stage/'):])), os.path.getsize(os.path.join(rdir, 'out', x[len('stage/'):]))) == man[x] for x in man)
                                  and 'stage/' + out(nn) in man)
    state = 'bad' if not all(chk.values()) else ('compile failed' if failed else ('ok' if pub else 'bad'))
    if failed and not pub and chk['status_lines'] and chk['dep_line_ok']:
        state = 'compile failed'
    return rdir, pub, base, status, chk, state


def original_ok(O):
    raw = O.img.d
    cs = [s for s in O.img.o['sections'] if (s['segname'], s['sectname']) == ('__TEXT', '__const')][0]
    return (all(O.single(n) == a and O.extent(a) == s for n, a, s in FUNCS) and sum(s for n, a, s in FUNCS) == TEXT_SIZE
            and cs['addr'] == CONST and raw[cs['offset']:cs['offset'] + 256] == CLZ_BYTES and raw.count(CLZ_BYTES) == 1
            and all(O.single(u) is not None for u in UNDEF))


def word_diffs(O, d, ob, syms):
    """per function: object size and the word offsets that differ from the original at the same function offset (relocation sites masked)."""
    t = ob['sections'][0]
    rs = set(r['address'] for r in t['relocs'] if 'address' in r)
    fs = func_sizes(syms)
    res = collections.OrderedDict()
    for n, a, s in FUNCS:
        if n not in fs:
            res[n] = dict(missing=True)
            continue
        o, z = fs[n]
        z = z if z is not None else t['size'] - o
        ow = [struct.unpack('>I', d[t['offset'] + o + k:t['offset'] + o + k + 4])[0] for k in range(0, z, 4)]
        iw = [struct.unpack('>I', O.img.read(a + k, 4))[0] for k in range(0, s, 4)]
        diff = [k * 4 for k in range(min(len(ow), len(iw))) if ow[k] != iw[k] and (o + 4 * k) not in rs]
        res[n] = dict(offset=o, size=z, size_ok=z == s, first_diffs=diff[:12], n_diffs=len(diff))
    return res


def cmd_compare(nn, outp):
    import macho_obj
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
    S['fingerprints_ok'] = sha(FP_BASE) == json.load(open(REC937))['inputs'][FP_BASE] and f2[0] == f2[1] == open(FP_BASE).read()
    S['original_ok'] = original_ok(O)
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'stage_ok', 'fingerprints_ok', 'original_ok'))
    runs, exps = commands(nn)
    rdir, pub, base, status, chk, state = run_info(nn, runs, exps)
    R = collections.OrderedDict(run=rid(nn), stage=stage(nn), published=pub, status=status, run_checks=chk, run_state=state)
    u = collections.OrderedDict()
    p = os.path.join(base, out(nn))
    u['stderr'] = open(os.path.join(base, '_log', '01.err'), 'rb').read().decode('latin1')
    u['dep_stderr_empty'] = open(os.path.join(base, '_log', '00.err'), 'rb').read() == b''
    if state == 'ok' and os.path.isfile(p):
        d = open(p, 'rb').read()
        ob = macho_obj.parse(d)
        u['object'] = [p, sha(p)]
        u['sections'] = [[s['segname'], s['sectname'], s['size'], s['align']] for s in ob['sections']]
        syms = obj_symbols(ob)
        u['symbols'] = sorted(syms)
        g = gates(ob, syms)
        u['gates'] = g
        u['word_diffs'] = word_diffs(O, d, ob, syms) if len(ob['sections']) >= 1 and ob['sections'][0]['sectname'] == '__text' else None
        cs = [s for s in ob['sections'] if s['sectname'] == '__const']
        u['const_equal'] = len(cs) == 1 and d[cs[0]['offset']:cs[0]['offset'] + cs[0]['size']] == CLZ_BYTES
        c = O.mod.compare(O.img, p, {'__TEXT,__text': TEXT, '__TEXT,__const': CONST}, None, {'__TEXT,__text'})
        u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'],
                       placements={k: (hex(x) if x is not None else None) for k, x in c['placements'].items()},
                       functions=[dict(names=f['names'], section=f['section'], range=f['object_range'], image_range=f['image_range'], verdict=f['verdict'],
                                       bytes=f['byte_differences'], refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified'])) for f in c['functions']])
        u.update(judge(S['global_ok'], state, g, u['l1'], u['const_equal']))
    else:
        u.update(judge(S['global_ok'], state if state != 'ok' else 'bad', None, None, None))
    R['unit'] = u
    S[vid(nn)] = R
    S['status'], S['supported'] = u['status'], u['supported']
    here = os.path.dirname(os.path.abspath(__file__))
    files = [os.path.join(BASE_RUN, 'input.expected'), os.path.join(BASE_RUN, 'run.cmd'), FP_BASE, REC937] + list(fp(nn)) + [
        stage(nn) + '.manifest.json', os.path.join(stage(nn), REL), cmdfile(nn), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'input.expected')]
    if pub:
        files.append(os.path.join(rdir, 'output.manifest'))
    if os.path.exists(collect(nn)):
        files.append(collect(nn))
    json.dump(dict(plan=938, decisions=['D247', 'D249', 'D250'], iteration=vid(nn), stage_base=BASE, stage=stage(nn),
                   image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']), inputs={x: sha(x) for x in files},
                   tools={n: sha(os.path.join(here, n)) for n in ('m4_sparc_dihelp.py', 'm5_sparc_vmunix.py', 'm3_sparc_wide.py', 'm5_sparc_vmkern.py',
                                                                  'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); probe stage only, 07 unchanged; the authored text is project text written from the '
                          'original bytes (D247); byte agreement does not fix the original source; nothing accepted',
                   summary=S), open(outp, 'w'), indent=1)
    wd = u.get('word_diffs') or {}
    print(json.dumps(dict(global_ok=S['global_ok'], run_state=state, status=u['status'], gates=u.get('gates'), sections=u.get('sections'),
                          const_equal=u.get('const_equal'), l1=u.get('l1', {}).get('verdict'), stderr=u['stderr'][:400],
                          funcs={n: (v.get('size'), v.get('n_diffs')) for n, v in wd.items()}), indent=1))


def cmd_diff(nn):
    """side-by-side capstone disassembly of every function whose words differ (iteration aid, not evidence)."""
    import macho_obj, capstone
    O = P.OrigImg('sparc')
    p = os.path.join('08_build/runs', rid(nn), 'out', out(nn))
    d = open(p, 'rb').read()
    ob = macho_obj.parse(d)
    syms = obj_symbols(ob)
    md = capstone.Cs(capstone.CS_ARCH_SPARC, capstone.CS_MODE_BIG_ENDIAN)
    t = ob['sections'][0]
    for n, v in word_diffs(O, d, ob, syms).items():
        if v.get('n_diffs') == 0 and v.get('size_ok'):
            continue
        a = [x for x in FUNCS if x[0] == n][0]
        print('==', n, 'object size', v.get('size'), 'original', a[2], 'diffs', v.get('n_diffs'))
        oo = d[t['offset'] + v['offset']:t['offset'] + v['offset'] + v['size']]
        io = O.img.read(a[1], a[2])
        ol = ['%-8s %s' % (i.mnemonic, i.op_str) for i in md.disasm(oo, 0)]
        il = ['%-8s %s' % (i.mnemonic, i.op_str) for i in md.disasm(io, 0)]
        for k in range(max(len(ol), len(il))):
            x = ol[k] if k < len(ol) else ''
            y = il[k] if k < len(il) else ''
            print('%4x %s %-34s | %s' % (4 * k, ' ' if x == y else '*', x, y))


def main():
    a = sys.argv[1:]
    if len(a) == 3 and a[0] == 'stage':
        cmd_stage(a[1], a[2])
    elif len(a) == 2 and a[0] == 'cmd':
        cmd_cmd(a[1])
    elif len(a) == 3 and a[0] == 'compare':
        cmd_compare(a[1], a[2])
    elif len(a) == 2 and a[0] == 'diff':
        cmd_diff(a[1])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
