#!/usr/bin/env python3
"""m5_sparc_tty2.py -- plan 914 (M5-SPARC-97): SPARC probe of bsd/kern/tty.c on top of plan 913 c01 (CCEQ unsigned, lines 1068/1121):
N  ttcooked line 1194 with the notspecial lines written in place and no notspecial: label (line 1282),
R  ttread lines 1689-1735 with the remaining time in a separate variable slp and line 1707 as c_cc > lastcc (R2: the old order),
W  ttwrite line 1962 as the NeXTMach mk-108.1 while ((c = ttyoutput(c, tp)) >= 0) (W2: if ((c = ttyoutput(c, tp)) >= 0)).
Seven variants e01-e07, all under #if sparc arms with marker plan 914 (SPARC).  The acceptance rule, symbol gate and constants are
those of m5_sparc_tty.py (imported, not changed).  07 and the common overlay unchanged; SPARC only.
  python3 10_tools/reconstruction/m5_sparc_tty2.py stage | cmd | collect-fail-ok COLLECT_OUTPUT | compare RECORD.json
Plan 915 (D230): adopt-cmd | adopt-compare RECORD.json for the SPARC overlay of the e01 text (run m3p915-cc), __bss by the plan 825 method.
"""
import sys, os, json, shutil, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_tty as T913
from m5_sparc_vmkern import strip_arms, obj_symbols
from m5_sparc_kfork import collect_fail_ok, manifest_entry

BASE, SRC, MAIN, MAIN_SHA, MAIN_LINES, OUT0 = T913.BASE, T913.SRC, T913.MAIN, T913.MAIN_SHA, T913.MAIN_LINES, T913.OUT0
CTRL, CTRL_SHA, CTRL_TOOLS, CTRL_ERR = T913.CTRL, T913.CTRL_SHA, T913.CTRL_TOOLS, T913.CTRL_ERR
FP_BASE = '08_build/artifacts/m5p913/tools-post.txt'
FP914 = ('08_build/artifacts/m5p914/tools-pre.txt', '08_build/artifacts/m5p914/tools-post.txt')
VIDS = ('e01', 'e02', 'e03', 'e04', 'e05', 'e06', 'e07')
CHOICE = ('e01', 'e06', 'e07', 'e05')
PARTS = {'e01': 'CNRW', 'e02': 'CN', 'e03': 'CR', 'e04': 'CW', 'e05': 'CN2W', 'e06': 'CNrW', 'e07': 'CNRw'}   # 2 = R2, r = R with register slp, w = W2
STAGE = '08_build/runs/tools/m5p914-%s-stage'
RID = 'm5p914-sparc-%s'
OUT = 'P914%s__L2_345__tty.o'
TAG = 'plan 914 (SPARC)'
ELSE, ENDIF = '#else\t/* %s */' % TAG, '#endif\t/* %s */' % TAG
IF = {'C': '#if\tsparc\t/* %s: the SPARC original compares the special characters as unsigned bytes */' % TAG,
      'S': '#if\tsparc\t/* %s: the SPARC original tests t_stopc first, unsigned */' % TAG,
      'N': '#if\tsparc\t/* %s: the SPARC original has the notspecial lines here */' % TAG,
      'L': '#if\tsparc\t/* %s: no notspecial label in the SPARC original */' % TAG,
      'R': '#if\tsparc\t/* %s: the SPARC original keeps the remaining time in its own variable */' % TAG,
      'W': '#if\tsparc\t/* %s: the SPARC original assigns the ttyoutput result to c */' % TAG}
CCEQ_OLD, CCEQ_NEW = T913.CCEQ_OLD, T913.CCEQ_NEW['c01']
STOP_OLD, STOP_NEW = T913.STOP_OLD, T913.STOP_NEW['c01']
N_OLD = '\t\tgoto notspecial;'
N_NEW = ['\t{', '\t\tif (t_flags&(RAW|CBREAK))', '\t\t\tgoto cbreak;', '\t\tgoto putit;', '\t}']
L_OLD = 'notspecial:'
W_OLD = '\t\t\t\tif (ttyoutput(c, tp) >= 0) {\t/* plan 245 */'
W_NEW = {'W': '\t\t\t\twhile ((c = ttyoutput(c, tp)) >= 0) {', 'w': '\t\t\t\tif ((c = ttyoutput(c, tp)) >= 0) {\t/* plan 245 */'}


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def read_arm(blk, kind):
    """the SPARC text of 07 lines 1689-1735 (blk, 47 lines): kind 'R', '2' (old comparison order) or 'r' (register slp)."""
    assert len(blk) == 47 and blk[0] == '\t\tregister int min = np->t_min;' and blk[1] == '\t\tregister int time = np->t_time;'
    assert blk[-1] == '\t\ttimeout(wakeup, (caddr_t)qp, time);' and blk[1706 - 1689] == '\t\t\t\tgetthetime(&start);'
    assert blk[1707 - 1689] == '\t\t\t} else if (lastcc < tp->t_rawq.c_cc)' and blk[1722 - 1689] == '\t\t\t\tgetthetime(&start);'
    assert blk[1713 - 1689] == blk[1727 - 1689] == '\t\t\t\ttime -= (now.tv_sec - start.tv_sec) * 1000000 +'
    assert blk[1714 - 1689] == blk[1728 - 1689] == '\t\t\t\t    (now.tv_usec - start.tv_usec);'
    assert blk[1731 - 1689] == '\t\tif (time <= 0)' and blk[1733 - 1689] == '\t\ttime = (time * hz + 999999) / 1000000;'
    out = []
    for i, l in enumerate(blk, 1689):
        if i == 1690:
            out += [l, '\t\tregister int slp;' if kind == 'r' else '\t\tint slp;']
        elif i in (1706, 1722):
            out += [l, '\t\t\t\tslp = time;']
        elif i == 1707:
            out += ['\t\t\t} else if (lastcc < tp->t_rawq.c_cc) {' if kind == '2' else '\t\t\t} else if (tp->t_rawq.c_cc > lastcc) {',
                    '\t\t\t\tgetthetime(&start);', '\t\t\t\tslp = time;', '\t\t\t} else {']
        elif i in (1708, 1709):
            continue
        elif i in (1713, 1727):
            out.append('\t\t\t\tslp = time - ((now.tv_sec - start.tv_sec) * 1000000 +')
        elif i in (1714, 1728):
            out.append('\t\t\t\t    (now.tv_usec - start.tv_usec));')
        elif i == 1731:
            out.append('\t\tif (slp <= 0)')
        elif i == 1733:
            out.append('\t\tslp = (slp * hz + 999999) / 1000000;')
        elif i == 1735:
            out.append('\t\ttimeout(wakeup, (caddr_t)qp, slp);')
        else:
            out.append(l)
    assert len(out) == 51
    return out


def edit(main_text, vid):
    """the arm groups over the pinned common overlay text. Returns (text, {common line: new line})."""
    assert vid in VIDS, vid
    assert hashlib.sha256(main_text.encode('latin1')).hexdigest() == MAIN_SHA, 'pinned common overlay file'
    L = main_text.split('\n')
    assert len(L) == MAIN_LINES + 1 and L[-1] == '' and 'plan 91' not in main_text, 'lines'
    assert L[974] == CCEQ_OLD and L.count(CCEQ_OLD) == 1 and [i + 1 for i, l in enumerate(L) if l == STOP_OLD] == [1068, 1121], 'anchors'
    for k in (1068, 1121):
        assert L[k - 3] == '\t\tif ((np->t_pflags & TP_IEXTEN) &&\t/* plan 245 */' and L[k - 2] == '\t\t    ((tp->t_flags & DECCTQ) == 0 ||', ('anchors', k)
    assert L[1193] == N_OLD and L.count(N_OLD) == 1 and L[1191] == '\tif ((c & TTY_QUOTE) || (tp->t_state & TS_EXTPROC) ||' and L[1192] == '\t    !ttyspec(tp, c))', 'anchors'
    assert L[1281] == L_OLD and L.count(L_OLD) == 1 and L[1282] == '\t\t\tif (t_flags&(RAW|CBREAK))' and L[1284] == '\t\t\tgoto putit;', 'anchors'
    assert L[1961] == W_OLD and L.count(W_OLD) == 1 and L[1959] == '\t\t\t\tc = *cp++;' and L[1960] == '\t\t\t\ttp->t_rocount = 0;', 'anchors'
    assert L[1687] == '\tif (t_flags&(RAW|CBREAK)) {' and L[1735] == '\t} else {' and not any(l.startswith('#') for l in L[1688:1735]), 'anchors'
    parts = PARTS[vid]
    g = [(975, 1, [IF['C'], CCEQ_NEW, ELSE, CCEQ_OLD, ENDIF])] + [(k, 1, [IF['S'], STOP_NEW, ELSE, STOP_OLD, ENDIF]) for k in (1068, 1121)]
    if 'N' in parts:
        g += [(1194, 1, [IF['N']] + N_NEW + [ELSE, N_OLD, ENDIF]), (1282, 1, [IF['L'], ELSE, L_OLD, ENDIF])]
    rk = [x for x in parts if x in 'R2r']
    if rk:
        g.append((1689, 47, [IF['R']] + read_arm(L[1688:1735], rk[0]) + [ELSE] + L[1688:1735] + [ENDIF]))
    wk = [x for x in parts if x in 'Ww']
    if wk:
        g.append((1962, 1, [IF['W'], W_NEW[wk[0]], ELSE, W_OLD, ENDIF]))
    N = list(L)
    for k, n, new in sorted(g, reverse=True):
        N = N[:k - 1] + new + N[k - 1 + n:]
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


def choose(rows, global_ok):
    if not global_ok:
        return []
    return [v for v in CHOICE if rows.get(v, {}).get('text_data_supported')]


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
        json.dump(dict(plan=914, vid=v, base=BASE, stage=st, changed={SRC: [bw[SRC], vw[SRC]]}), open(st + '.manifest.json', 'w'), indent=1)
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
            f.write('# plan 914 (%s): the tty.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (v, P.CMDS['sparc'], ' '.join(u), OUT % v))
        print(p)


def run_row(O, v, global_ok):
    import macho_obj
    rdir = os.path.join('08_build/runs', RID % v)
    st = STAGE % v
    r = collections.OrderedDict(vid=v, run=RID % v, parts=PARTS[v])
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
    chk['stage_file'] = stm['plan'] == 914 and stm['vid'] == v and stm['changed'][SRC][1] == sha(os.path.join(st, SRC))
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
        r.update(T913.judge(all(chk.values()), False, False, False, None, None, None, None, None, global_ok))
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
    r['symbols'] = T913.symbol_gate(obj_symbols(cb), sy)
    r['text_places'] = sorted((n, v_) for n, k, ss, e, v_ in sy if k == 'SECT' and ss == '__text')
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    r['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    r['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
    r['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], verdict=f['verdict'], bytes=f['byte_differences'],
                           refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified']), data_sections=f['data_sections']) for f in c['functions']]
    r.update(T913.judge(run_ok, True, r['stderr_as_expected'], r['symbols']['ok'], r['sections'], r['l1'], r['placements'], r['text_places'], r['functions'], global_ok))
    if not r['text_data_supported']:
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
    fp = [open(x).read() for x in FP914]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP_BASE).read()
    S['global_ok'] = S['control_sha_ok'] and S['main_sha_ok'] and S['image_sha_ok'] and S['fingerprints_ok']
    S['rows'] = [run_row(O, v, S['global_ok']) for v in VIDS]
    S['statuses'] = {r['vid']: r['status'] for r in S['rows']}
    S['supported'] = choose({r['vid']: r for r in S['rows']}, S['global_ok'])
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=914, base=BASE, main_file=[MAIN, sha(MAIN)], control=[CTRL, sha(CTRL)], control_stderr=[CTRL_ERR, sha(CTRL_ERR)],
                   image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']), fingerprints={x: sha(x) for x in FP914 + (FP_BASE,)}, tag=TAG,
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_tty2.py', 'm5_sparc_tty.py', 'm5_sparc_kfork.py', 'm5_sparc_vmkern.py', 'm5_sparc_probe.py',
                                                                  'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only (m68k compiles the same common overlay text, x86 the 07 main file; neither compiled here); probe stages only, 07 and the '
                          'common overlay unchanged; STABS not judged; the forms are probes: byte agreement does not fix the original spelling (names, '
                          'labels); __bss is judged only by references here',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict(global_ok=S['global_ok'], statuses=S['statuses'], supported=S['supported'],
                          rows=[{k: r.get(k) for k in ('vid', 'parts', 'status_line', 'stderr_as_expected', 'l1', 'placements', 'sections', 'func_report_not_same')}
                                for r in S['rows']]), indent=1))


# ---- plan 915 (D230): the e01 text in the SPARC overlay shadowing the common file, one compile from m3p915-stage; __bss by the plan 825 method ----
ADOPT_RUN, ADOPT_STAGE, ADOPT_OUT = 'm3p915-cc', '08_build/runs/tools/m3p915-stage', 'V915__L2_345__tty.o'
ADOPT_GATES = '08_build/artifacts/m3p915/gates/gates.json'
KEY = OUT0
MAIN07 = '07_kernel/' + SRC
OVL_FILE = '07_kernel/v183.34/sparc/' + SRC
OVL_SHA = 'cad2c9e18aa8a833a05fe755b3eedfd0d66890478fab37ca9b777fa6c7691d81'
PROBE_RUN = 'm5p914-sparc-e01'
PROBE_OBJ = '08_build/runs/m5p914-sparc-e01/out/P914e01__L2_345__tty.o'
PROBE913_REC = '09_validation/reconstruction/m5-sparc-tty-913-20261116.json'
PROBE914_REC = '09_validation/reconstruction/m5-sparc-tty-914-20261116.json'
VTRIP_ADOPT = '09_validation/reconstruction/m5-sparc-vtrip-adopt-20261116.json'
DLABEL_ADOPT = '09_validation/reconstruction/m5-sparc-dlabel-adopt-20261116.json'
VFS_ADOPT = '09_validation/reconstruction/m5-sparc-vfs-adopt-20261116.json'
MLOADER_ADOPT = '09_validation/reconstruction/m5-sparc-mloader-adopt-20261116.json'
KMSG_ADOPT = '09_validation/reconstruction/m5-sparc-kmsg-adopt-20261116.json'
KEXIT_ADOPT = '09_validation/reconstruction/m5-sparc-kexit-adopt-20261116.json'
NEXTMACH = 'https://github.com/johnsonjh/NeXTMach.git f6bdb9c3268f0eadc545d41bcc0564453b17001e'
PROV_ORIG = 'mk-108.1/bsd/tty.c (ttyopen :691, ttyclose :734; ttwrite :1630)'
PROV_ARM = '; the SPARC arm lines are written from the SPARC original bytes (D024), except the ttwrite line, which is mk-108.1/bsd/tty.c:1630'
PROV_EVID = (PROBE913_REC + '; ' + PROBE914_REC + '; 09_validation/reconstruction/m5-sparc-tty-adopt-20261116.json')
ADOPT_PLACES = {'__TEXT,__text': hex(T913.TEXT0), '__DATA,__data': '0xf010b5a0', '__DATA,__bss': '0xf012f200'}


def changes_915(vfs_changed, mloader_changed, kmsg_changed, kexit_changed, dlabel_changed, vtrip_changed):
    """the recorded OBJECT_MATCH changes after plan 841, in order: changes_912 and the plan 912 change (if_vtrip, the whole changed dictionary)."""
    import m5_sparc_vtrip as VT
    assert vtrip_changed == {VT.KEY: ['NOT_MATCH', 'OBJECT_MATCH']}, vtrip_changed
    return VT.changes_912(vfs_changed, mloader_changed, kmsg_changed, kexit_changed, dlabel_changed) + [vtrip_changed]


def cbi_915(cbi_901_set, tty_summary, tty_key):
    """plan 915: the CODE+BSS_INFERRED set after plan 915: the plan 901 set and tty when this record classifies it so (and its L1 verdict stays NOT_MATCH)."""
    assert tty_key not in cbi_901_set and len(cbi_901_set) == 27
    if tty_summary['classification'] != 'CODE+BSS_INFERRED':
        return set(cbi_901_set)
    assert tty_summary['l1']['verdict'] == 'NOT_MATCH'
    return set(cbi_901_set) | {tty_key}


def bss_candidates915(others901, vfs_summary, vfs_key, cbi_901_set, key):
    """the 27 earlier __bss candidates (lo, hi, object): the 26 of m5_sparc_vfs.bss_candidates901 and vfs from its record; asserted complete:
    27, no duplicate key, the keys = the CBI set after plan 901, key not among them."""
    assert len(others901) == 26 and vfs_summary['classification'] == 'CODE+BSS_INFERRED'
    others = list(others901) + [tuple(int(x, 16) for x in vfs_summary['bss']['candidate']) + (vfs_key,)]
    keys = [x[2] for x in others]
    assert len(others) == 27 and len(set(keys)) == 27 and set(keys) == set(cbi_901_set) and key not in keys, (len(others), len(set(keys)))
    return others


def provenance_ok915(rows, common_sha, main_sha, ovl_sha, common_row):
    """plan 915.2: exactly one row of the overlay with seven fields, kind nextmach+derived as the common overlay row; the NeXTMach URL and
    commit, the common and 07 main SHAs and D013, D024, D187, D230 in the revision field; the citation; the common row's notice followed by
    the SPARC arm sentence; plan 915 (D230), the diff and the overlay SHA in the changes field; the three records in the evidence field."""
    return (len(rows) == 1 and len(rows[0]) == 7 and len(common_row) == 7 and common_row[1] == rows[0][1] == 'nextmach+derived'
            and rows[0][2] == '%s, through %s (SHA-256 %s) and %s (SHA-256 %s); D013, D024, D187, D230' % (NEXTMACH, MAIN, common_sha, MAIN07, main_sha)
            and rows[0][3] == PROV_ORIG and rows[0][4] == common_row[4] + PROV_ARM
            and rows[0][5].startswith('2026-11-16 plan 915 (D230): ') and ('diff 06_reconstruction/evidence/sparc-tty.diff; file SHA-256 ' + ovl_sha) in rows[0][5]
            and rows[0][5].endswith(ovl_sha) and rows[0][6] == PROV_EVID)


def cmd_adopt_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/' + OUT0
    u[u.index('-o') + 1] = 'stage/' + ADOPT_OUT
    p = os.path.join('08_build/runs/tools', ADOPT_RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 915 (D230): the tty.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), ADOPT_OUT))
    print(p)


def cmd_adopt_compare(out):
    import macho_obj
    import zerofill_sparc as Z
    import m5_sparc_probe2 as Q
    import m5_sparc_minimon as MM
    import m5_sparc_specvn as SV
    import m5_sparc_nfsvn as N
    import m5_sparc_vfsbio as VB
    import m5_sparc_mclock as MC
    import m5_sparc_kproc as KP
    import m5_sparc_vnpager as VN
    import m5_sparc_kfork as KF
    import m5_sparc_vfs as VF
    import m5_sparc_vtrip as VT
    assert not os.path.exists(out), out
    O = P.OrigImg('sparc')
    rdir = os.path.join('08_build/runs', ADOPT_RUN)
    pdir = os.path.join('08_build/runs', PROBE_RUN)
    S = collections.OrderedDict()
    chk = collections.OrderedDict()
    chk['no_FAILED'] = not os.path.exists(os.path.join(rdir, 'FAILED'))
    chk['DONE_id'] = os.path.exists(os.path.join(rdir, 'DONE')) and open(os.path.join(rdir, 'DONE')).read().split()[:1] == [ADOPT_RUN]
    exp = open(os.path.join(rdir, 'input.expected')).read()
    chk['inputs'] = open(os.path.join(rdir, 'input.actual')).read() == exp == open(os.path.join(rdir, 'input.actual2')).read()
    chk['input_files_now'] = all(sha(os.path.join(rdir, rel)) == h and os.path.getsize(os.path.join(rdir, rel)) == int(sz)
                                 for h, sz, rel in (l.split(' ') for l in exp.split('\n') if l))
    chk['tools'] = (open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read()
                    == open(os.path.join(pdir, 'tools.actual')).read() == open(CTRL_TOOLS).read())
    chk['prepare_src'] = os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == ADOPT_STAGE
    chk['regular_only'] = open(os.path.join(rdir, 'nonregular')).read() == '' and open(os.path.join(rdir, 'hardlinks')).read() == ''
    chk['status'] = os.path.isdir(os.path.join(rdir, 'out')) and open(os.path.join(rdir, 'out', '_log', 'status')).read().split() == ['00', '0']
    p = os.path.join(rdir, 'out', ADOPT_OUT)
    man = {}
    for l in open(os.path.join(rdir, 'output.manifest')).read().split('\n'):
        if l.strip():
            h, sz, rel = l.split(' ')
            assert rel not in man, ('duplicate manifest entries', rel)
            man[rel] = (h, int(sz))
    outset = sorted(os.path.relpath(os.path.join(dp, f), os.path.join(rdir, 'out')) for dp, ds, fs in os.walk(os.path.join(rdir, 'out')) for f in fs)
    chk['output_manifest'] = (man.get('stage/' + ADOPT_OUT) == (sha(p), os.path.getsize(p))
                              and sorted(r[len('stage/'):] for r in man) == [x for x in outset if x != 'run.json']
                              and all((sha(os.path.join(rdir, 'out', r[len('stage/'):])), os.path.getsize(os.path.join(rdir, 'out', r[len('stage/'):]))) == man[r] for r in man))
    S['run_checks'] = chk
    S['run_ok'] = all(chk.values())
    err = open(os.path.join(rdir, 'out', '_log', '00.err'), 'rb').read()
    S['stderr_as_expected'] = err == open(os.path.join(pdir, 'out', '_log', '00.err'), 'rb').read() == open(CTRL_ERR, 'rb').read() == b''
    S['file_identical_to_plan914_e01_probe'] = sha(p) == sha(PROBE_OBJ)          # recorded, not required
    S['canon_sig_equal_to_plan914_e01_probe'] = P.canon(p) == P.canon(PROBE_OBJ) and P.obj_sig(p) == P.obj_sig(PROBE_OBJ)
    S['l1'] = Q.l1(O, p)
    S['l1_bss_only'] = S['l1']['reasons'] == T913.BSS_ONLY and all(f[1] != 'DIFF' for f in S['l1']['not_match_functions'])
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    S['placements'] = {k: (hex(v) if v is not None else None) for k, v in c['placements'].items()}
    S['functions'] = [[f['names'][0], f['section'], f['verdict'], f['byte_differences'], f['refs_differ']] for f in c['functions']]
    sy = obj_symbols(macho_obj.parse(open(p, 'rb').read()))
    S['text_places'] = sorted((n, v_) for n, k, ss, e, v_ in sy if k == 'SECT' and ss == '__text')
    sm = json.load(open(ADOPT_STAGE + '.manifest.json'))
    S['stage_plan'] = sm['plan']
    S['stage_precheck'] = [x['check'] for x in sm['precheck'] if x['ok']]
    S['stage_precheck_ok'] = len(sm['precheck']) == 3 and all(x['ok'] for x in sm['precheck'])
    S['stage_origin'] = {e_[0]: e_[1] for e_ in sm['files']}[SRC]
    S['stage_replaced_count'] = sm['replaced'].count(SRC)
    S['overlay_sha_ok'] = sha(OVL_FILE) == OVL_SHA
    G = json.load(open(ADOPT_GATES))
    S['gates_plan'] = G['plan']
    S['gates'] = {k: v['ok'] for k, v in G['gates'].items()}
    pvl = open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n')
    prov = [l.split('\t') for l in pvl if l.startswith(OVL_FILE + '\t')]
    crow = [l.split('\t') for l in pvl if l.startswith(MAIN + '\t')]
    S['provenance_ok'] = provenance_ok915(prov, sha(MAIN), sha(MAIN07), sha(OVL_FILE), crow[0] if len(crow) == 1 else [])
    S['modifications_rows'] = sum(1 for l in open('07_kernel/MODIFICATIONS.md', encoding='utf-8') if ('`v183.34/sparc/' + SRC + '`') in l)
    # bss: the plan 825 analysis of this object, then the overlap with the 27 earlier candidates
    zr = Z.analyse(O, KEY, p)
    zf = json.load(open(MM.ZEROFILL))
    mrec = json.load(open(MC.MINIMON_ADOPT))['summary']
    nrec = json.load(open(VB.NFSVN_REC))['summary']
    crec = json.load(open(VN.MCLOCK_ADOPT))['summary']
    krec = json.load(open(VN.KPROC_ADOPT))['summary']
    vrec = json.load(open(VF.VNPAGER_ADOPT))['summary']
    frec = json.load(open(VFS_ADOPT))['summary']
    assert crec['classification'] == krec['classification'] == vrec['classification'] == frec['classification'] == 'CODE+BSS_INFERRED'
    cbi893 = VN.cbi_893(KP.cbi_884(MC.cbi_882(VB.cbi_now(zf['summary']['code_bss_inferred'], MM.KEY, nrec, N.KEY), crec, MC.KEY), krec, KP.KEY), vrec, VN.KEY)
    cbi = VF.cbi_901(cbi893, frec, VF.KEY)
    others = bss_candidates915(VF.bss_candidates901(zf['objects'], mrec, MM.KEY, nrec, N.KEY, crec, MC.KEY, krec, KP.KEY, vrec, VN.KEY, cbi893, VF.KEY),
                               frec, VF.KEY, cbi, KEY)
    over = MM.overlaps(zr['candidate'], others) if 'candidate' in zr else None
    bc = VF.bss_classify901(S['l1_bss_only'], zr['checks'], zr['problems'], over, zr['negative_check']['detected'], zr['records'])
    S['bss'] = dict(candidate=[hex(x) for x in zr.get('candidate', [])], references=zr['references'], kinds=zr['kinds'], checks=dict(bc['checks']),
                    overlapping=over, neighbours=[[hex(lo), hex(hi), n] for lo, hi, n in sorted(others)
                                                  if 'candidate' in zr and (hi == zr['candidate'][0] or lo == zr['candidate'][1])],
                    negative_check=zr['negative_check'], checks_ok=bc['checks_ok'], split_single=bc['split_single'], conclusion=bc['conclusion'])
    S['classification'] = bc['classification']
    ch = changes_915(frec['object_match']['changed'], json.load(open(MLOADER_ADOPT))['summary']['object_match']['changed'],
                     json.load(open(KMSG_ADOPT))['summary']['object_match']['changed'], json.load(open(KEXIT_ADOPT))['summary']['object_match']['changed'],
                     json.load(open(DLABEL_ADOPT))['summary']['object_match']['changed'], json.load(open(VTRIP_ADOPT))['summary']['object_match']['changed'])
    S['changes_count'] = len(ch)
    v = N.apply_changes(MM.verdicts_now(), ch)
    res = set(json.load(open(MM.L1RESOLVE))['summary']['l1_resolved_match'])
    before = MM.tally(v, cbi, res)
    assert v[KEY] == 'NOT_MATCH' and KEY not in cbi and KEY not in res and len(cbi) == 27
    v2 = dict(v)
    v2[KEY] = S['l1']['verdict']
    after = MM.tally(v2, cbi_915(cbi, S, KEY), res)
    S['object_match'] = dict(before=before, after=after, changed={})
    S['tally'] = dict(before=before, after=after, verdict=S['l1']['verdict'], classification=S['classification'])
    S['expected'] = (S['run_ok'] and S['stderr_as_expected'] and S['canon_sig_equal_to_plan914_e01_probe']
                     and S['l1']['verdict'] == 'NOT_MATCH' and S['l1_bss_only'] and S['placements'] == ADOPT_PLACES and S['text_places'] == T913.TEXT_PLACES
                     and len(S['functions']) == 40 and all(f[1] == '__TEXT,__text' and f[2] in ('MATCH', 'MATCH_UNVERIFIED') and not f[3] and not f[4] for f in S['functions'])
                     and [f[0] for f in S['functions']] == [n for n, _ in T913.ORIG_FUNCS]
                     and S['stage_plan'] == 915 and S['stage_precheck_ok'] and S['stage_origin'] == OVL_FILE and S['stage_replaced_count'] == 2
                     and S['overlay_sha_ok'] and S['gates_plan'] == 915
                     and sorted(S['gates']) == sorted(SV.GATE_NAMES + VT.GATES912 + ['sparc912']) and len(S['gates']) == 54 and all(S['gates'].values())
                     and S['provenance_ok'] and S['modifications_rows'] == 1 and S['changes_count'] == 23
                     and S['bss']['conclusion'] == 'reference-inferred' and not S['bss']['split_single'] and S['bss']['negative_check']['detected']
                     and S['bss']['candidate'] == ['0xf012f200', '0xf012f204'] and S['bss']['overlapping'] == [] and S['bss']['checks_ok']
                     and S['classification'] == 'CODE+BSS_INFERRED'
                     and before == dict(OBJECT_MATCH=189, CODE_BSS_INFERRED=27, L1_RESOLVED_MATCH=2, remaining=3, total=221)
                     and after == dict(OBJECT_MATCH=189, CODE_BSS_INFERRED=28, L1_RESOLVED_MATCH=2, remaining=2, total=221))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=915, decision='D230', run=ADOPT_RUN, stage=dict(path=ADOPT_STAGE, manifest_sha256=sha(ADOPT_STAGE + '.manifest.json')),
                   overlay={OVL_FILE: sha(OVL_FILE)}, common_file={MAIN: sha(MAIN)}, main_file={MAIN07: sha(MAIN07)},
                   objects=dict(adopted=[p, sha(p)], plan914_probe=[PROBE_OBJ, sha(PROBE_OBJ)]), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   gates=G, bss_records=zr['records'], bss_others=[[hex(lo), hex(hi), n] for lo, hi, n in sorted(others)],
                   inputs={x: sha(x) for x in (MM.ADOPT815, MM.DSORT_ADOPT, MM.ZEROFILL, MM.L1RESOLVE, N.SPECVN, N.XDRMEM, MC.MINIMON_ADOPT, VN.MCLOCK_ADOPT,
                                                VN.KPROC_ADOPT, VN.KEXEC_ADOPT, VF.VNPAGER_ADOPT, KF.VNPAGER_ADOPT, '09_validation/reconstruction/m5-sparc-kfork-adopt-20261116.json',
                                                VF.LOCKF_ADOPT, VFS_ADOPT, MLOADER_ADOPT, KMSG_ADOPT, KEXIT_ADOPT, DLABEL_ADOPT, VTRIP_ADOPT, VB.NFSVN_REC,
                                                PROBE913_REC, PROBE914_REC, '09_validation/reconstruction/m5-sparc-vtrip-911-20261116.json',
                                                '09_validation/reconstruction/m5-sparc-dlabel-909-20261116.json',
                                                '09_validation/reconstruction/m5-sparc-kexit-907-20261116.json', '09_validation/reconstruction/m5-sparc-mloader-903-20261116.json',
                                                '09_validation/reconstruction/m5-sparc-kmsg-905-20261116.json',
                                                '09_validation/reconstruction/m5-sparc-vmkern-adopt-20261116.json',
                                                '09_validation/reconstruction/m5-sparc-vfsbio-adopt-20261114.json',
                                                '09_validation/reconstruction/m5-sparc-ufsvn-adopt-20261115.json',
                                                '09_validation/reconstruction/m5-sparc-ufsdir-adopt-20261115.json',
                                                '09_validation/reconstruction/m5-sparc-ufsinode-adopt-20261115.json',
                                                '09_validation/reconstruction/m5-sparc-ufsalloc-adopt-20261115.json',
                                                '09_validation/reconstruction/m5-sparc-ufsvfsops-adopt-20261115.json',
                                                '09_validation/reconstruction/m5-sparc-tcpin-adopt-20261115.json',
                                                '09_validation/reconstruction/m5-sparc-initmain-adopt-20261115.json',
                                                '09_validation/reconstruction/m5-sparc-kclock-adopt-20261115.json',
                                                '09_validation/reconstruction/m5-sparc-vfsdnlc-adopt-20261115.json',
                                                '09_validation/reconstruction/m5-sparc-vmres-adopt-20261115.json', MC.XDRMBUF_ADOPT)},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_tty2.py', 'm5_sparc_tty.py', 'm5_sparc_vtrip.py', 'm5_sparc_dlabel.py', 'm5_sparc_kexit.py',
                                                                  'm5_sparc_kmsg.py', 'm5_sparc_mloader.py', 'stage_sparc.py', 'zerofill_sparc.py', 'm5_sparc_vfs.py',
                                                                  'm5_sparc_lockf.py', 'm5_sparc_kfork.py', 'm5_sparc_vnpager.py', 'm5_sparc_kexec.py', 'm5_sparc_vmkern.py',
                                                                  'm5_sparc_kproc.py', 'm5_sparc_mclock.py', 'm5_sparc_xdrmbuf.py', 'm5_sparc_vmres.py', 'm5_sparc_vfsdnlc.py',
                                                                  'm5_sparc_kclock.py', 'm5_sparc_initmain.py', 'm5_sparc_tcpin.py', 'm5_sparc_ufsvfsops.py', 'm5_sparc_ufsalloc.py',
                                                                  'm5_sparc_ufsinode.py', 'm5_sparc_ufsdir.py', 'm5_sparc_ufsvn.py', 'm5_sparc_vfsbio.py', 'm5_sparc_nfsvn.py',
                                                                  'm5_sparc_minimon.py', 'm5_sparc_specvn.py', 'm5_sparc_dsort.py', 'm5_sparc_probe.py', 'm5_sparc_probe2.py',
                                                                  'm5_sparc_probe3.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only (m68k compiles the common file, x86 the 07 main file; their stages are shown unchanged by the gates, not compiled); STABS not '
                          'judged (canon and obj_sig equal to the plan 914 e01 object are required); byte agreement is not proof of the original source (names, '
                          'the label, register); the __bss place is inferred from references (plan 825 method), not read from a symbol',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps({k: x for k, x in S.items() if k != 'gates'}, indent=1))
    assert S['expected']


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
    elif a == ['adopt-cmd']:
        cmd_adopt_cmd()
    elif len(a) == 2 and a[0] == 'adopt-compare':
        cmd_adopt_compare(a[1])
    else:
        sys.exit(__doc__)
