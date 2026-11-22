#!/usr/bin/env python3
"""m5_sparc_kprot.py -- plan 877 (M5-SPARC-60): SPARC probe of bsd/kern/kern_prot.c where _setuid and _setgid test
suser() true first (the SPARC original branches to the checks when suser() is false, 0xf000f390 / 0xf000f4ac) instead of
the 07 if (!suser()) {checks} else assignment order (x86 and m68k): r01 = 07 lines 278-284 and 311-317 under
#else of an #if sparc arm (plan 877 (SPARC)).  The probe leaves 07 unchanged; SPARC only.
  python3 10_tools/reconstruction/m5_sparc_kprot.py stage          (08_build/runs/tools/m5p877-stage)
  python3 10_tools/reconstruction/m5_sparc_kprot.py cmd            (08_build/runs/tools/m5p877-sparc-1.cmd)
  python3 10_tools/reconstruction/m5_sparc_kprot.py compare RECORD.json
Plan 878 (M5-SPARC-61): s01 = the r01 arm with the permission check as if (uid == ruid || uid == svuid) ; else EPERM (the
original's second comparison branches to the error block, plan 877.6); markers plan 878 (SPARC).
  python3 10_tools/reconstruction/m5_sparc_kprot.py stage878       (08_build/runs/tools/m5p878-stage)
  python3 10_tools/reconstruction/m5_sparc_kprot.py cmd878         (08_build/runs/tools/m5p878-sparc-s01.cmd)
  python3 10_tools/reconstruction/m5_sparc_kprot.py compare878 RECORD.json
"""
import sys, os, json, shutil, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P

BASE = '08_build/runs/tools/m3p876-stage'
STAGE = '08_build/runs/tools/m5p877-stage'
SRC = 'src/bsd/kern/kern_prot.c'
MAIN = '07_kernel/' + SRC
OUT0 = 'V815__L2_153__kern_prot.o'
CTRL = '08_build/runs/m3p832-cc/out/V832__L2_153__kern_prot.o'
CTRL_SHA_FULL = '9e76c64e6f6de89c1577820c775c566cb6eb123c98a6c5ccaa24305dfd451c94'
CTRL_TOOLS = '08_build/runs/m3p832-cc/tools.actual'
CTRL_ERR = '08_build/runs/m3p832-cc/out/_log/310.err'
RID, OUT = 'm5p877-sparc-1', 'P877__L2_153__kern_prot.o'
MAIN_LINES, NEW_LINES = 613, 631
WARN_LINE, WARN_LINE_NEW = 511, 529                   # the crfree kfree warning line before / after the edit
NAMES = {262: '_setuid()', 295: '_setgid()'}
# (first 07 line of the 7-line group, the 7 07 lines, the 6 SPARC lines) per function
GROUPS = [(278, ['\tif (!suser()) {', '\t\tif (uid != ruid && uid != svuid) {', '\t\t\tu.u_error = EPERM;', '\t\t\treturn;', '\t\t}', '\t} else',
                 '\t\truid = svuid = uid;'],
           ['\tif (suser())', '\t\truid = svuid = uid;', '\telse if (uid != ruid && uid != svuid) {', '\t\tu.u_error = EPERM;', '\t\treturn;', '\t}']),
          (311, ['\tif (!suser()) {', '\t\tif (gid != rgid && gid != svgid) {', '\t\t\tu.u_error = EPERM;', '\t\t\treturn;', '\t\t}', '\t} else',
                 '\t\trgid = svgid = gid;'],
           ['\tif (suser())', '\t\trgid = svgid = gid;', '\telse if (gid != rgid && gid != svgid) {', '\t\tu.u_error = EPERM;', '\t\treturn;', '\t}'])]
MARK = ('#if\tsparc\t/* plan 877 (SPARC): the SPARC original tests suser() true first (D024) */', '#else\t/* plan 877 (SPARC) */',
        '#endif\t/* plan 877 (SPARC) */')
TEXT0, TEXT_LEN, DATA0, DATA_LEN = 0xf000ed4c, 3944, 0xf010b1c8, 4
ORIG_FUNCS = [('_proc_from_thread', 40), ('_utask_from_thread', 36), ('_uthread_from_thread', 28), ('_setprivexec', 116), ('_getpid', 52),
              ('_getpgrp', 96), ('_getuid', 60), ('_getgid', 60), ('_getposix', 48), ('_setposix', 136), ('_getgroups', 344), ('_setpgrp', 176),
              ('_setreuid', 316), ('__setuid', 284), ('__setgid', 272), ('_setregid', 352), ('_setgroups', 308), ('_leavegroup', 140),
              ('_entergroup', 124), ('_groupmember', 116), ('_suser', 112), ('_crget', 60), ('_crfree', 88), ('_crcopy', 52), ('_crdup', 44),
              ('_setsid', 120), ('_setpgid', 364)]


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# plan 878: s01 arms (the r01 arm with the check as an || and an empty then)
GROUPS878 = [(278, GROUPS[0][1], ['\tif (suser())', '\t\truid = svuid = uid;', '\telse if (uid == ruid || uid == svuid)', '\t\t;', '\telse {',
                                  '\t\tu.u_error = EPERM;', '\t\treturn;', '\t}']),
             (311, GROUPS[1][1], ['\tif (suser())', '\t\trgid = svgid = gid;', '\telse if (gid == rgid || gid == svgid)', '\t\t;', '\telse {',
                                  '\t\tu.u_error = EPERM;', '\t\treturn;', '\t}'])]
MARK878 = ('#if\tsparc\t/* plan 878 (SPARC): the SPARC original tests suser() true first and the permission as an || (D024) */',
           '#else\t/* plan 878 (SPARC) */', '#endif\t/* plan 878 (SPARC) */')
NEW_LINES_878, WARN_LINE_878 = 635, 533
STAGE878 = '08_build/runs/tools/m5p878-stage'
RID878, OUT878 = 'm5p878-sparc-s01', 'P878__L2_153__kern_prot.o'


# ---- pure parts (tested by test_m5_sparc_kprot.py) ----
def _edit(main_text, groups, mark, tag, new_lines):
    L = main_text.split('\n')
    assert len(L) == MAIN_LINES + 1 and L[-1] == '', 'lines'
    assert 'sparc' not in main_text and 'm68k' not in main_text and 'plan 87' not in main_text
    assert all(L[k - 1] == v for k, v in NAMES.items()), 'anchors'
    for k, old, new in groups:
        assert L[k - 1:k + 6] == old, ('anchors', k)
    assert sum(l == '\tif (!suser()) {' for l in L) == 2
    for k, old, new in reversed(groups):
        L = L[:k - 1] + [mark[0]] + new + [mark[1]] + old + [mark[2]] + L[k + 6:]
    t = '\n'.join(L)
    assert len(L) == new_lines + 1 and t.count(tag) == 6 and sum(tag in l for l in L) == 6
    return t


def _unedit(text, groups, mark, tag):
    out, mode, arm, arms = [], None, [], []
    for l in text.split('\n'):
        if l == mark[0]:
            assert mode is None
            mode, arm = 'arm', []
        elif l == mark[1]:
            assert mode == 'arm'
            arms.append(arm)
            mode = 'keep'
        elif l == mark[2]:
            assert mode == 'keep'
            mode = None
        else:
            assert tag not in l
            if mode == 'arm':
                arm.append(l)
            else:
                out.append(l)
    assert mode is None and arms == [g[2] for g in groups], 'arms'
    return '\n'.join(out)


def edit(main_text):
    """r01: each 7-line 07 group under #else of an #if sparc arm holding the suser()-true-first form."""
    return _edit(main_text, GROUPS, MARK, 'plan 877', NEW_LINES)


def unedit(text):
    """inverse of edit: drop each #if sparc arm (it must be one of the GROUPS forms, in order) and the marker lines."""
    return _unedit(text, GROUPS, MARK, 'plan 877')


def edit878(main_text):
    """s01 (plan 878): as edit with the GROUPS878 arms and the plan 878 markers."""
    return _edit(main_text, GROUPS878, MARK878, 'plan 878', NEW_LINES_878)


def unedit878(text):
    return _unedit(text, GROUPS878, MARK878, 'plan 878')


def expected_stderr(ctrl_err, new_line=WARN_LINE_NEW):
    """the control stderr with the one warning location moved by the edit (WARN_LINE -> new_line); asserts the control
    holds exactly that one diagnostic location."""
    a, b = ('kern_prot.c:%d:' % WARN_LINE).encode(), ('kern_prot.c:%d:' % new_line).encode()
    assert ctrl_err.count(b'kern_prot.c:') == 2 and ctrl_err.count(a) == 1 and b'warning:' in ctrl_err, 'control stderr'
    assert ctrl_err.count(b'warning:') == 1 and b'error' not in ctrl_err
    return ctrl_err.replace(a, b)


def symbol_gate(ctrl, new):
    """external text names and binding as in the control (offsets are judged by the original function sizes); external data
    names and offsets, COMMON names and sizes, undefined names and binding as in the control; no local symbols; sections
    only __text/__data; no duplicate names."""
    def pick(s):
        return dict(text_ext=sorted(n for n, k, ss, e, v in s if k == 'SECT' and ss == '__text' and e),
                    local=sorted((n, k, ss, v) for n, k, ss, e, v in s if not e),
                    data_ext=sorted((n, v) for n, k, ss, e, v in s if k == 'SECT' and ss == '__data' and e),
                    common=sorted((n, e, v) for n, k, ss, e, v in s if k == 'COMMON'),
                    undefined=sorted((n, e) for n, k, ss, e, v in s if k == 'UNDF'),
                    other=sorted({(k, ss) for n, k, ss, e, v in s if k not in ('SECT', 'COMMON', 'UNDF') or (k == 'SECT' and ss not in ('__text', '__data'))}))
    R, C = pick(new), pick(ctrl)
    names = [n for n, *_ in new]
    R['ok'] = (R['text_ext'] == C['text_ext'] and not R['local'] and not C['local'] and R['data_ext'] == C['data_ext']
               and R['common'] == C['common'] and R['undefined'] == C['undefined'] and not R['other'] and len(names) == len(set(names)))
    return R


def obj_symbols(ob):
    secs = {s['index']: s for s in ob['sections']}
    out = []
    for y in ob['symbols']:
        if y['stab']:
            continue
        s = secs.get(y['sect']) if y['kind'] == 'SECT' else None
        out.append((y['name'], y['kind'], s['sectname'] if s else None, bool(y['ext']), y['value'] - s['addr'] if s else y['value']))
    return out


def manifest_entry(rdir, rel):
    with open(os.path.join(rdir, 'output.manifest')) as f:
        for l in f.read().split('\n'):
            x = l.split()
            if len(x) == 3 and x[2] == rel:
                return x[0], int(x[1])
    return None


# ---- file parts ----
def cmd_stage(plan=877, stage=STAGE, fn=edit):
    assert not os.path.exists(stage)
    bw = P.walk(BASE)
    assert bw[SRC] == sha(MAIN)
    shutil.copytree(BASE, stage, symlinks=False)
    p = os.path.join(stage, SRC)
    n = fn(open(p, encoding='latin1').read())
    with open(p, 'w', encoding='latin1', newline='') as f:
        f.write(n)
    vw = P.walk(stage)
    assert set(vw) == set(bw) and sorted(k for k in vw if vw[k] != bw[k]) == [SRC]
    json.dump(dict(plan=plan, base=BASE, stage=stage, changed={SRC: [bw[SRC], vw[SRC]]}), open(stage + '.manifest.json', 'w'), indent=1)
    print('stage', stage)


def cmd_cmd(plan=877, rid=RID, out=OUT):
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/' + OUT0
    u[u.index('-o') + 1] = 'stage/' + out
    p = os.path.join('08_build/runs/tools', rid + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan %d: the kern_prot.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (plan, P.CMDS['sparc'], ' '.join(u), out))
    print(p)


def cmd_compare(out, plan=877, stage=STAGE, rid=RID, obj=OUT, mark=MARK, groups=GROUPS, warn=WARN_LINE_NEW):
    import macho_obj
    O = P.OrigImg('sparc')
    rdir = os.path.join('08_build/runs', rid)
    for f in ('DONE', 'output.manifest', 'input.actual', 'input.expected', 'tools.actual', 'tools.expected', 'prepare.json'):
        assert os.path.exists(os.path.join(rdir, f)), f
    assert not os.path.exists(os.path.join(rdir, 'FAILED'))
    assert open(os.path.join(rdir, 'input.actual')).read() == open(os.path.join(rdir, 'input.expected')).read()
    assert open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read()
    assert os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == stage
    assert open(os.path.join(rdir, 'out', '_log', 'status')).read().split() == ['00', '0']
    p = os.path.join(rdir, 'out', obj)
    d = open(p, 'rb').read()
    S = collections.OrderedDict()
    S['control_sha_ok'] = sha(CTRL) == CTRL_SHA_FULL
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    S['output_manifest_ok'] = manifest_entry(rdir, 'stage/' + obj) == (sha(p), os.path.getsize(p))
    S['tools_equal_to_control_run'] = open(os.path.join(rdir, 'tools.actual')).read() == open(CTRL_TOOLS).read()
    err = open(os.path.join(rdir, 'out', '_log', '00.err'), 'rb').read()
    S['stderr'] = err.decode('latin1')
    S['stderr_as_expected'] = err == expected_stderr(open(CTRL_ERR, 'rb').read(), warn)
    ob, cb = macho_obj.parse(d), macho_obj.parse(open(CTRL, 'rb').read())
    S['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
    S['symbols'] = symbol_gate(obj_symbols(cb), obj_symbols(ob))
    _, _, fs = P.functions(p)
    S['function_sizes'] = [[n[0], h - l] for n, l, h in fs]
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    S['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    S['placements'] = {k: (hex(v) if v is not None else None) for k, v in c['placements'].items()}
    S['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], verdict=f['verdict'], bytes=f['byte_differences'],
                           refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified'])) for f in c['functions']]
    S['gates_ok'] = (S['control_sha_ok'] and S['image_sha_ok'] and S['output_manifest_ok'] and S['tools_equal_to_control_run'] and S['stderr_as_expected']
                     and S['symbols']['ok'] and len(S['symbols']['text_ext']) == 27 and len(S['symbols']['data_ext']) == 1
                     and len(S['symbols']['common']) == 12 and len(S['symbols']['undefined']) == 17)
    S['supported'] = (S['gates_ok'] and S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons']
                      and S['placements'] == {'__TEXT,__text': hex(TEXT0), '__DATA,__data': hex(DATA0)}
                      and S['sections'] == [['__TEXT', '__text', TEXT_LEN], ['__DATA', '__data', DATA_LEN]]
                      and S['function_sizes'] == [list(x) for x in ORIG_FUNCS])
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=plan, run=rid, stage=dict(path=stage, manifest_sha256=sha(stage + '.manifest.json')),
                   main_file=[MAIN, sha(MAIN)], markers=list(mark), groups=[dict(line=k, sparc=new) for k, old, new in groups],
                   objects=dict(probe=[p, sha(p)], control=[CTRL, sha(CTRL)]), control_stderr=[CTRL_ERR, sha(CTRL_ERR)],
                   image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_kprot.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py',
                                                                  'macho_obj.py')},
                   limits='SPARC only (x86 and m68k match the 07 if (!suser()) order); the control is not recompiled (same stage file, same tools); '
                          'STABS not judged; the #if sparc arm and the spelling are inferred from the bytes (the brace form and the plan 877.2 '
                          'later candidates not compiled); byte agreement is not proof of the original source',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps({k: v for k, v in S.items() if k not in ('functions', 'symbols')}, indent=1))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['stage']:
        cmd_stage()
    elif a == ['cmd']:
        cmd_cmd()
    elif len(a) == 2 and a[0] == 'compare':
        cmd_compare(a[1])
    elif a == ['stage878']:
        cmd_stage(878, STAGE878, edit878)
    elif a == ['cmd878']:
        cmd_cmd(878, RID878, OUT878)
    elif len(a) == 2 and a[0] == 'compare878':
        cmd_compare(a[1], 878, STAGE878, RID878, OUT878, MARK878, GROUPS878, WARN_LINE_878)
    else:
        sys.exit(__doc__)
