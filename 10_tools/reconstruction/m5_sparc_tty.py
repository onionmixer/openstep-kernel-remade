#!/usr/bin/env python3
"""m5_sparc_tty.py -- plan 913 (M5-SPARC-96): SPARC probe of bsd/kern/tty.c (the 183.34 common overlay text): the special-character
comparison CCEQ (line 975) on unsigned bytes and lines 1068 / 1121 (ttyinput / ttyblkin) as CCEQ(tp->t_startc, tp->t_stopc), in four
forms (c01-c04), all under #if sparc arms.  One stage and one run per variant.  07 and the common overlay unchanged; SPARC only.
  python3 10_tools/reconstruction/m5_sparc_tty.py stage | cmd | collect-fail-ok COLLECT_OUTPUT | compare RECORD.json
"""
import sys, os, json, shutil, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
from m5_sparc_vmkern import strip_arms, obj_symbols
from m5_sparc_kfork import collect_fail_ok, manifest_entry

BASE = '08_build/runs/tools/m3p912-stage'
SRC = 'src/bsd/kern/tty.c'
MAIN = '07_kernel/v183.34/common/' + SRC            # the text SPARC compiles (D187)
MAIN_SHA = 'e4c9199d865b3f72c2a64744cca4df991aed8693d895a85802794a4163ce79c3'
MAIN_LINES = 2762
OUT0 = 'V815__L2_345__tty.o'
CTRL = '08_build/runs/m3p832-cc/out/V832__L2_345__tty.o'
CTRL_SHA = '19917f2d8909a0d9ca91c7a08bf8bda374a43244a40eb5d6059fbc6080d31685'
CTRL_TOOLS = '08_build/runs/m3p832-cc/tools.actual'
CTRL_ERR = '08_build/runs/m3p832-cc/out/_log/422.err'
FP_BASE = '08_build/artifacts/m3p912/tools-post-m3p912-cc.txt'
FP913 = ('08_build/artifacts/m5p913/tools-pre.txt', '08_build/artifacts/m5p913/tools-post.txt')
VIDS = ('c01', 'c02', 'c03', 'c04')
CHOICE = ('c01', 'c04', 'c03', 'c02')
STAGE = '08_build/runs/tools/m5p913-%s-stage'
RID = 'm5p913-sparc-%s'
OUT = 'P913%s__L2_345__tty.o'
TAG = 'plan 913 (SPARC)'
IF_CCEQ = '#if\tsparc\t/* %s: the SPARC original compares the special characters as unsigned bytes */' % TAG
IF_STOP = '#if\tsparc\t/* %s: the SPARC original tests t_stopc first, unsigned */' % TAG
ELSE, ENDIF = '#else\t/* %s */' % TAG, '#endif\t/* %s */' % TAG
CCEQ_OLD = '#define\tCCEQ(v, c)\t((u_char)(c) != 0377 && (char)(c) == (char)(v))'
CCEQ_NEW = {'c01': '#define\tCCEQ(v, c)\t((u_char)(c) != 0377 && (u_char)(c) == (u_char)(v))',
            'c04': '#define\tCCEQ(v, c)\t((u_char)(c) == (u_char)(v) && (u_char)(c) != 0377)'}
CCEQ_NEW['c02'] = CCEQ_NEW['c03'] = CCEQ_NEW['c01']
STOP_OLD = '\t\t     ((u_char)tp->t_stopc != 0377 && tp->t_startc == tp->t_stopc)))\t/* plan 488 (D101): unsigned test */'
STOP_NEW = {'c01': '\t\t     CCEQ(tp->t_startc, tp->t_stopc)))', 'c04': '\t\t     CCEQ(tp->t_startc, tp->t_stopc)))', 'c02': None,
            'c03': '\t\t     ((u_char)tp->t_stopc != 0377 && (u_char)tp->t_startc == (u_char)tp->t_stopc)))'}
SECTIONS = [['__TEXT', '__text', 19528], ['__DATA', '__data', 810], ['__DATA', '__bss', 4]]
BSS_ONLY = ['__DATA,__bss: unverified']
TEXT0 = 0xf0016578
ORIG_FUNCS = [('_ttysetspec', 852), ('_ttychars', 164), ('_ttywflush', 32), ('_ttywait', 160), ('_ttyflush', 224), ('_ttrstrt', 104), ('_ttstart', 76),
              ('_ttioctl', 3732), ('_ttnread', 88), ('_ttselect', 236), ('_ttyopen', 488), ('_ttylclose', 24), ('_ttyclose', 264), ('_ttymodem', 308),
              ('_nullmodem', 88), ('_ttypend', 124), ('_ttyinput', 472), ('_ttyblkin', 528), ('_ttcooked', 2812), ('_ttyoutput', 1160), ('_ttread', 1528),
              ('_ttycheckoutq', 156), ('_ttwrite', 1500), ('_ttyrub', 592), ('_ttyrubo', 80), ('_ttyretype', 204), ('_ttyecho', 312), ('_ttyoutstr', 52),
              ('_ttcheckwakeup', 68), ('_ttwakeup', 120), ('_tty_ld_install', 324), ('_tty_ld_remove', 124), ('_ttydevstart', 40), ('_ttydevstop', 68),
              ('_ttyselwait', 120), ('_ttselwakeup', 80), ('_ttsettermios', 1032), ('_ttgettermios', 976), ('_ttynty', 204), ('_nullioctl', 12)]
assert sum(s for _, s in ORIG_FUNCS) == 19528 and len(ORIG_FUNCS) == 40
TEXT_PLACES = sorted((n, sum(s for _, s in ORIG_FUNCS[:i])) for i, (n, _) in enumerate(ORIG_FUNCS))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m5_sparc_tty.py) ----
def edit(main_text, vid):
    """the arm groups over the pinned common overlay text. Returns (text, {common line: new line})."""
    assert vid in VIDS, vid
    assert hashlib.sha256(main_text.encode('latin1')).hexdigest() == MAIN_SHA, 'pinned common overlay file'
    L = main_text.split('\n')
    assert len(L) == MAIN_LINES + 1 and L[-1] == '', 'lines'
    assert 'plan 91' not in main_text, 'already edited'
    assert L[974] == CCEQ_OLD and L.count(CCEQ_OLD) == 1, 'anchors'
    assert [i + 1 for i, l in enumerate(L) if l == STOP_OLD] == [1068, 1121], 'anchors'
    for k in (1068, 1121):                       # the two identical lines told apart by their neighbours
        assert L[k - 3] == '\t\tif ((np->t_pflags & TP_IEXTEN) &&\t/* plan 245 */' and L[k - 2] == '\t\t    ((tp->t_flags & DECCTQ) == 0 ||', ('anchors', k)
    assert L[1068].strip() == 'tp->t_state &= ~TS_TTSTOP;' and L[1121].strip() == 'tp->t_state &= ~TS_TTSTOP;', 'anchors'
    groups = [(975, [IF_CCEQ, CCEQ_NEW[vid], ELSE, CCEQ_OLD, ENDIF])]
    if STOP_NEW[vid]:
        groups += [(k, [IF_STOP, STOP_NEW[vid], ELSE, STOP_OLD, ENDIF]) for k in (1068, 1121)]
    N = list(L)
    for k, new in sorted(groups, reverse=True):
        N = N[:k - 1] + new + N[k:]
    t = '\n'.join(N)
    back, src = strip_arms(t, 'sparc', TAG)
    assert back == main_text
    return t, {k + 1: src[k] for k in range(len(src))}


def sparc_view(text):
    """the SPARC side: arms kept, #else sides and the marker lines of this plan dropped (plan 824 lines kept as they are)."""
    out, mode = [], None
    for l in text.split('\n'):
        if TAG in l:
            mode = {'#if': 'arm', '#el': 'else', '#en': None}[l[:3]]
            continue
        if mode != 'else':
            out.append(l)
    return out


def symbol_gate(ctrl, new):
    """the same non-STABS symbols as the control (name, kind, section, binding; no duplicate); the __data / __bss offsets and the
    COMMON sizes as in the control; __text offsets are left to the support judgment."""
    key = lambda s: sorted((n, k, ss, e) for n, k, ss, e, v in s)
    fixed = lambda s: sorted((n, k, ss, e, v) for n, k, ss, e, v in s if not (k == 'SECT' and ss == '__text') and k != 'UNDF')
    names = [n for n, *_ in new]
    R = dict(names_kinds=key(new) == key(ctrl), fixed=fixed(new) == fixed(ctrl), unique=len(names) == len(set(names)), count=len(new))
    R['ok'] = R['names_kinds'] and R['fixed'] and R['unique'] and len(ctrl) == 102
    return R


def judge(run_ok, compiled, stderr_ok, symbols_ok, sections, l1, placements, text_places, functions, global_ok):
    """plan 913.3: 'invalid' (a validity gate false), 'compile failed', else 'supported', 'text and data supported, bss unverified'
    or 'not supported' (the vfs plan 900 form)."""
    none = dict(text_data_supported=False, bss_only_unverified=False, supported=False)
    if not run_ok or not global_ok:
        return dict(status='invalid', gates_ok=False, **none)
    if not compiled:
        return dict(status='compile failed', gates_ok=False, **none)
    if not (stderr_ok and symbols_ok):
        return dict(status='invalid', gates_ok=False, **none)
    td = (l1['reasons'] in ([], BSS_ONLY) and placements.get('__TEXT,__text') == hex(TEXT0) and placements.get('__DATA,__data') is not None
          and sections == SECTIONS and text_places == TEXT_PLACES and len(functions) == len(ORIG_FUNCS)
          and [f['names'][0] for f in functions] == [n for n, _ in ORIG_FUNCS]
          and [f['range'][1] - f['range'][0] for f in functions] == [s for _, s in ORIG_FUNCS]
          and all(f['section'] == '__TEXT,__text' and not f['bytes'] and not f['refs_differ'] for f in functions))
    sup = td and l1['verdict'] == 'OBJECT_MATCH' and not l1['reasons']
    bss = td and not sup and l1['verdict'] == 'NOT_MATCH' and l1['reasons'] == BSS_ONLY
    return dict(status='supported' if sup else 'text and data supported, bss unverified' if bss else 'not supported', gates_ok=True,
                text_data_supported=td, bss_only_unverified=bss, supported=sup)


def choose(rows, global_ok):
    """the variants whose text and data are supported, in CHOICE order; [] when the global gate is false."""
    if not global_ok:
        return []
    return [v for v in CHOICE if rows.get(v, {}).get('text_data_supported')]


# ---- file parts ----
def cmd_stage():
    assert sha(MAIN) == MAIN_SHA
    bw = P.walk(BASE)
    assert bw[SRC] == MAIN_SHA
    for v in VIDS:
        assert not os.path.exists(STAGE % v), STAGE % v
    for v in VIDS:
        st = STAGE % v
        shutil.copytree(BASE, st, symlinks=False)
        p = os.path.join(st, SRC)
        n, _ = edit(open(p, encoding='latin1').read(), v)
        with open(p, 'w', encoding='latin1', newline='') as f:
            f.write(n)
        vw = P.walk(st)
        assert set(vw) == set(bw) and sorted(k for k in vw if vw[k] != bw[k]) == [SRC]
        json.dump(dict(plan=913, vid=v, base=BASE, stage=st, changed={SRC: [bw[SRC], vw[SRC]]}), open(st + '.manifest.json', 'w'), indent=1)
        print('stage', st)


def cmd_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    for v in VIDS:
        u = list(t)
        assert u[u.index('-o') + 1] == 'stage/' + OUT0
        u[u.index('-o') + 1] = 'stage/' + OUT % v
        p = os.path.join('08_build/runs/tools', RID % v + '.cmd')
        assert not os.path.exists(p), p
        with open(p, 'w') as f:
            f.write('# plan 913 (%s): the tty.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (v, P.CMDS['sparc'], ' '.join(u), OUT % v))
        print(p)


def run_row(O, v, global_ok):
    import macho_obj
    rdir = os.path.join('08_build/runs', RID % v)
    st = STAGE % v
    r = collections.OrderedDict(vid=v, run=RID % v)
    stm = json.load(open(st + '.manifest.json'))
    chk = collections.OrderedDict()
    chk['no_FAILED'] = not os.path.exists(os.path.join(rdir, 'FAILED'))
    chk['DONE_id'] = os.path.exists(os.path.join(rdir, 'DONE')) and open(os.path.join(rdir, 'DONE')).read().split()[:1] == [RID % v]
    exp = open(os.path.join(rdir, 'input.expected')).read()
    chk['inputs'] = open(os.path.join(rdir, 'input.actual')).read() == exp == open(os.path.join(rdir, 'input.actual2')).read()
    chk['input_files_now'] = all(sha(os.path.join(rdir, rel)) == h and os.path.getsize(os.path.join(rdir, rel)) == int(sz)
                                 for h, sz, rel in (l.split(' ') for l in exp.split('\n') if l))
    chk['tools'] = open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read() == open(CTRL_TOOLS).read()
    chk['prepare_src'] = os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == st
    chk['regular_only'] = open(os.path.join(rdir, 'nonregular')).read() == '' and open(os.path.join(rdir, 'hardlinks')).read() == ''
    chk['stage_file'] = stm['plan'] == 913 and stm['vid'] == v and stm['changed'][SRC][1] == sha(os.path.join(st, SRC))
    pub = os.path.isdir(os.path.join(rdir, 'out'))
    logd = os.path.join(rdir, 'out' if pub else 'stage', '_log')
    status = open(os.path.join(logd, 'status')).read().split()
    r['status_line'] = status
    err = open(os.path.join(logd, '00.err'), 'rb').read()
    r['stderr'] = err.decode('latin1')
    compiled = pub and status == ['00', '0']
    if not compiled:
        chk['compile_failure_shape'] = (not pub and len(status) == 2 and status[0] == '00' and status[1] != '0')
    r['stage'] = dict(path=st, manifest_sha256=sha(st + '.manifest.json'), file_sha256=sha(os.path.join(st, SRC)))
    cmdp = os.path.join('08_build/runs/tools', RID % v + '.cmd')
    r['command'] = [cmdp, sha(cmdp)]
    if not compiled:
        r['run_checks'] = chk
        r.update(judge(all(chk.values()), False, False, False, None, None, None, None, None, global_ok))
        return r
    p = os.path.join(rdir, 'out', OUT % v)
    r['object'] = [p, sha(p)]
    man = {}
    for l in open(os.path.join(rdir, 'output.manifest')).read().split('\n'):
        if l.strip():
            h, sz, rel = l.split(' ')
            assert rel not in man, ('duplicate manifest entries', rel)
            man[rel] = (h, int(sz))
    outset = sorted(os.path.relpath(os.path.join(dp, f), os.path.join(rdir, 'out')) for dp, ds, fs in os.walk(os.path.join(rdir, 'out')) for f in fs)
    chk['output_manifest'] = (manifest_entry(rdir, 'stage/' + OUT % v) == (sha(p), os.path.getsize(p))
                              and sorted(x[len('stage/'):] for x in man) == [x for x in outset if x != 'run.json']
                              and all((sha(os.path.join(rdir, 'out', x[len('stage/'):])), os.path.getsize(os.path.join(rdir, 'out', x[len('stage/'):]))) == man[x] for x in man))
    r['run_checks'] = chk
    run_ok = all(chk.values())
    r['stderr_as_expected'] = err == open(CTRL_ERR, 'rb').read() == b''
    ob, cb = macho_obj.parse(open(p, 'rb').read()), macho_obj.parse(open(CTRL, 'rb').read())
    r['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
    sy = obj_symbols(ob)
    r['symbols'] = symbol_gate(obj_symbols(cb), sy)
    r['text_places'] = sorted((n, v_) for n, k, ss, e, v_ in sy if k == 'SECT' and ss == '__text')
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    r['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    r['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
    r['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], verdict=f['verdict'], bytes=f['byte_differences'],
                           refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified']), data_sections=f['data_sections']) for f in c['functions']]
    r.update(judge(run_ok, True, r['stderr_as_expected'], r['symbols']['ok'], r['sections'], r['l1'], r['placements'], r['text_places'], r['functions'], global_ok))
    if not r['text_data_supported']:                   # diagnostics for the next probe: each function placed at its original address
        fr = P.func_report(O, p, None)
        r['func_report_not_same'] = {n: dict(size=x['size'], extent=x['extent'], verdict=x['verdict'], status=x['status'], bytes=x['byte_differences'],
                                             refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified']))
                                     for n, x in sorted(fr.items()) if x['verdict'] not in ('MATCH', 'MATCH_UNVERIFIED') or x['size'] != x['extent']}
    return r


def cmd_compare(out):
    assert out.endswith('.json') and not os.path.exists(out), out
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['control_sha_ok'] = sha(CTRL) == CTRL_SHA and len(open(CTRL_ERR, 'rb').read()) == 0
    S['main_sha_ok'] = sha(MAIN) == MAIN_SHA
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    fp = [open(x).read() for x in FP913]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP_BASE).read()
    S['global_ok'] = S['control_sha_ok'] and S['main_sha_ok'] and S['image_sha_ok'] and S['fingerprints_ok']
    S['rows'] = [run_row(O, v, S['global_ok']) for v in VIDS]
    S['statuses'] = {r['vid']: r['status'] for r in S['rows']}
    S['supported'] = choose({r['vid']: r for r in S['rows']}, S['global_ok'])
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=913, base=BASE, main_file=[MAIN, sha(MAIN)], control=[CTRL, sha(CTRL)], control_stderr=[CTRL_ERR, sha(CTRL_ERR)],
                   image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']), fingerprints={x: sha(x) for x in FP913 + (FP_BASE,)}, tag=TAG,
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_tty.py', 'm5_sparc_kfork.py', 'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py',
                                                                  'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only (m68k compiles the same common overlay text, x86 the 07 main file; neither compiled here); probe stages only, 07 and the '
                          'common overlay unchanged; the control is not recompiled; STABS not judged; the forms are probes: byte agreement does not fix the '
                          'original spelling; __bss is judged only by references here',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict(global_ok=S['global_ok'], statuses=S['statuses'], supported=S['supported'],
                          rows=[{k: r.get(k) for k in ('vid', 'status_line', 'stderr_as_expected', 'l1', 'placements', 'sections', 'func_report_not_same')}
                                for r in S['rows']]), indent=1))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['stage']:
        cmd_stage()
    elif a == ['cmd']:
        cmd_cmd()
    elif len(a) == 2 and a[0] == 'collect-fail-ok':
        sys.exit(0 if collect_fail_ok(open(a[1]).read()) else 1)
    elif len(a) == 2 and a[0] == 'compare':
        cmd_compare(a[1])
    else:
        sys.exit(__doc__)
