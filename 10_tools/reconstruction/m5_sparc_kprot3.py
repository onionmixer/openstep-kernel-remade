#!/usr/bin/env python3
"""m5_sparc_kprot3.py -- plan 916 (M5-SPARC-99): fourth SPARC probe of bsd/kern/kern_prot.c _setuid/_setgid: the value stored is
made after the permission check (the plan 877 r01 branch order kept).  s01 (an int request variable, checks on its cast, uid = nuid
after the check), s02 (no uid, the stores take nuid), s03 (a checked copy cuid and uid = (uid_t)nuid after the check), s04 (diagnostic:
uid read again from uap after the check).  Each function body (07 lines 267-291 and 300-324) is one #if sparc arm, marker plan 916
(SPARC).  The judgment, symbol gate and constants are those of m5_sparc_kprot2.py (imported, not changed).  07 unchanged; SPARC only.
  python3 10_tools/reconstruction/m5_sparc_kprot3.py stage | cmd | collect-fail-ok COLLECT_OUTPUT | compare RECORD.json
"""
import sys, os, json, shutil, hashlib, collections, re

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_kprot2 as K2
from m5_sparc_vmkern import strip_arms, obj_symbols
from m5_sparc_kfork import collect_fail_ok, manifest_entry

SRC, MAIN, MAIN_SHA, MAIN_LINES, OUT0 = K2.SRC, K2.MAIN, K2.MAIN_SHA, K2.MAIN_LINES, K2.OUT0
CTRL, CTRL_SHA_FULL, CTRL_TOOLS, CTRL_ERR, WARN_LINE = K2.CTRL, K2.CTRL_SHA_FULL, K2.CTRL_TOOLS, K2.CTRL_ERR, K2.WARN_LINE
BASE = '08_build/runs/tools/m3p915-stage'
FP_BASE = '08_build/artifacts/m3p915/tools-post-m3p915-cc.txt'
FP916 = ('08_build/artifacts/m5p916/tools-pre.txt', '08_build/artifacts/m5p916/tools-post.txt')
VIDS = ('s01', 's02', 's03', 's04')
CHOICE = ('s01', 's03', 's02')
STAGE = '08_build/runs/tools/m5p916-%s-stage'
RID = 'm5p916-sparc-%s'
OUT = 'P916%s__L2_153__kern_prot.o'
TAG = 'plan 916 (SPARC)'
IF = '#if\tsparc\t/* %s: the SPARC original makes the stored id after the check (r01 branch order) */' % TAG
ELSE, ENDIF = '#else\t/* %s */' % TAG, '#endif\t/* %s */' % TAG
NAMES = {'u': dict(T='uid_t', x='uid', r='ruid', s='svuid', ur='u_ruid', decl='\tregister uid_t uid, svuid, ruid;'),
         'g': dict(T='gid_t', x='gid', r='rgid', s='svgid', ur='u_rgid', decl='\tregister gid_t gid, rgid, svgid;')}
BODY = {'u': (267, 25), 'g': (300, 25)}


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def body(k, v, old):
    """the SPARC text of one function body (07 lines 267-291 or 300-324, given as old) for variant v."""
    N = NAMES[k]
    T, x, r, s = N['T'], N['x'], N['r'], N['s']
    n, c = 'n' + x, 'c' + x
    assert old[0] == N['decl'] and old[1] == '\tstruct posix_proc *px;' and old[2] == '' and old[3] == '\t%s = u.%s;' % (r, N['ur'])
    assert old[4] == '\t%s = (%s)uap->%s;' % (x, T, x) and old[5] == '\tpx = get_posix_proc(u.u_procp->p_pid);' and old[6] == '\tif (%s < 0) {' % x
    assert old[10] == '\t%s = px->p_sv%s;' % (s, x) and old[18] == '\tu.u_error = 0;'
    decl = {'s01': [N['decl'], '\tregister int %s;' % n], 's02': [N['decl'].replace('%s, ' % x, '', 1), '\tregister int %s;' % n],
            's03': [N['decl'][:-1] + ', %s;' % c, '\tregister int %s;' % n], 's04': [N['decl']]}[v]
    if v == 's04':
        get, chk, src = ['\t%s = (%s)uap->%s;' % (x, T, x)], x, x
    elif v == 's03':
        get, chk, src = ['\t%s = uap->%s;' % (n, x), '\t%s = (%s)%s;' % (c, T, n)], c, n
    else:
        get, chk, src = ['\t%s = uap->%s;' % (n, x)], '(%s)%s' % (T, n), n
    late = {'s01': ['\t%s = %s;' % (x, n)], 's02': [], 's03': ['\t%s = (%s)%s;' % (x, T, n)], 's04': ['\t%s = (%s)uap->%s;' % (x, T, x)]}[v]
    tail = list(old[18:])
    if v == 's02':
        sl = [i for i, l in enumerate(tail) if l.endswith(' = %s;' % x) and ('u_uid' in l or 'u_gid' in l)]
        assert len(sl) == 1, sl
        tail[sl[0]] = tail[sl[0]][:-len('%s;' % x)] + '%s;' % n
    out = (decl + old[1:4] + get + [old[5], '\tif (%s < 0) {' % chk] + old[7:11]
           + ['\tif (suser())', '\t\t%s = %s = %s;' % (r, s, src), '\telse if (%s != %s && %s != %s) {' % (chk, r, chk, s), '\t\tu.u_error = EPERM;', '\t\treturn;', '\t}']
           + late + tail)
    return out


def edit(main_text, vid):
    """the two body arms over the pinned 07 main file. Returns (text, {07 line: new line})."""
    assert vid in VIDS, vid
    assert hashlib.sha256(main_text.encode('latin1')).hexdigest() == MAIN_SHA, 'pinned 07 main file'
    L = main_text.split('\n')
    assert len(L) == MAIN_LINES + 1 and L[-1] == '', 'lines'
    assert 'sparc' not in main_text and 'm68k' not in main_text and 'plan 91' not in main_text, 'already edited or arch word'
    assert L[261] == '_setuid()' and L[294] == '_setgid()' and L[290] == '\tpx->p_svuid = svuid;' and L[291] == '}' and L[323] == '\tpx->p_svgid = svgid;' and L[324] == '}', 'anchors'
    assert all(L[k - 1:k + 6] == a for k, a in K2.STMT_OLD.items()), 'anchors'
    N = list(L)
    for k in ('g', 'u'):
        s0, n = BODY[k]
        old = L[s0 - 1:s0 - 1 + n]
        N = N[:s0 - 1] + [IF] + body(k, vid, old) + [ELSE] + old + [ENDIF] + N[s0 - 1 + n:]
    t = '\n'.join(N)
    back, src = strip_arms(t, 'sparc', TAG)
    assert back == main_text
    return t, {k + 1: src[k] for k in range(len(src))}


def sparc_view(text):
    out, mode = [], None
    for l in text.split('\n'):
        if TAG in l:
            mode = {'#if': 'arm', '#el': 'else', '#en': None}[l[:3]]
            continue
        if mode != 'else':
            out.append(l)
    return out


def expected_stderr(ctrl_err, lmap):
    s = ctrl_err.decode('latin1')
    assert re.findall(r'kern_prot\.c:(\d+):', s) == [str(WARN_LINE)] and s.count('warning:') == 1 and 'error' not in s, s
    return s.replace('kern_prot.c:%d:' % WARN_LINE, 'kern_prot.c:%d:' % lmap[WARN_LINE]).encode('latin1')


def choose(statuses, global_ok):
    if not global_ok:
        return []
    return [v for v in CHOICE if statuses.get(v) == 'supported']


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
        json.dump(dict(plan=916, vid=v, base=BASE, stage=st, changed={SRC: [bw[SRC], vw[SRC]]}), open(st + '.manifest.json', 'w'), indent=1)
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
            f.write('# plan 916 (%s): the kern_prot.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (v, P.CMDS['sparc'], ' '.join(u), OUT % v))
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
    chk['stage_file'] = stm['plan'] == 916 and stm['vid'] == v and stm['changed'][SRC][1] == sha(os.path.join(st, SRC))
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
        r.update(K2.judge(all(chk.values()), False, False, False, None, None, None, None, None, None, global_ok))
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
    lmap = edit(open(MAIN, encoding='latin1').read(), v)[1]
    r['warn_line'] = lmap[WARN_LINE]
    r['stderr_as_expected'] = err == expected_stderr(open(CTRL_ERR, 'rb').read(), lmap)
    ob, cb = macho_obj.parse(open(p, 'rb').read()), macho_obj.parse(open(CTRL, 'rb').read())
    r['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
    sy = obj_symbols(ob)
    r['symbols'] = K2.symbol_gate(obj_symbols(cb), sy)
    r['text_places'] = sorted((n, v_) for n, k, ss, e, v_ in sy if e and k == 'SECT' and ss == '__text')
    _, _, fs = P.functions(p)
    r['function_sizes'] = [[n[0], h - l] for n, l, h in fs]
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    r['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    r['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
    r['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], verdict=f['verdict'], bytes=f['byte_differences'],
                           refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified']), data_sections=f['data_sections']) for f in c['functions']]
    r.update(K2.judge(run_ok, True, r['stderr_as_expected'], r['symbols']['ok'], r['sections'], r['l1'], r['placements'], r['function_sizes'],
                      r['functions'], r['text_places'], global_ok))
    if not r['supported']:
        fr = P.func_report(O, p, ['__setuid', '__setgid'])
        r['func_report'] = {n: dict(size=x['size'], extent=x['extent'], verdict=x['verdict'], status=x['status'], bytes=x['byte_differences'],
                                    refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified'])) for n, x in sorted(fr.items())}
    return r


def cmd_compare(out):
    assert out.endswith('.json') and not os.path.exists(out), out
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['control_sha_ok'] = sha(CTRL) == CTRL_SHA_FULL
    S['main_sha_ok'] = sha(MAIN) == MAIN_SHA
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    fp = [open(x).read() for x in FP916]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP_BASE).read()
    S['global_ok'] = S['control_sha_ok'] and S['main_sha_ok'] and S['image_sha_ok'] and S['fingerprints_ok']
    S['rows'] = [run_row(O, v, S['global_ok']) for v in VIDS]
    S['statuses'] = {r['vid']: r['status'] for r in S['rows']}
    S['supported'] = choose(S['statuses'], S['global_ok'])
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=916, base=BASE, main_file=[MAIN, sha(MAIN)], control=[CTRL, sha(CTRL)], control_stderr=[CTRL_ERR, sha(CTRL_ERR)],
                   image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']), fingerprints={x: sha(x) for x in FP916 + (FP_BASE,)}, tag=TAG,
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_kprot3.py', 'm5_sparc_kprot2.py', 'm5_sparc_kfork.py', 'm5_sparc_vmkern.py', 'm5_sparc_probe.py',
                                                                  'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only (m68k and x86 compile the 07 main file; not compiled here); probe stages only, 07 unchanged; STABS not judged; the forms '
                          'probe the lifetime of the stored id; byte agreement is not proof of the original source (variable names, declarations)',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict(global_ok=S['global_ok'], statuses=S['statuses'], supported=S['supported'],
                          rows=[{k: r.get(k) for k in ('vid', 'status_line', 'warn_line', 'stderr_as_expected', 'l1', 'function_sizes', 'func_report')} for r in S['rows']]),
                     indent=1))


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
