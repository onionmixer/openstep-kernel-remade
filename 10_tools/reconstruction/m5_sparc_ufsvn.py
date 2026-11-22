#!/usr/bin/env python3
"""m5_sparc_ufsvn.py -- plan 856 (M5-SPARC-39): SPARC probe of bsd/ufs/ufs_vnodeops.c without the i386 directory byte swap
in rwip (lines 399-400 and 402-403 under #ifndef sparc, the plan 449 m68k form; u01) and, in u02, also without the
breadDirect direct-read branch of ufs_pagein (lines 1640-1690 reduced to the buffer-cache body, the plan 851 form).  The
SPARC original image has none of _byte_swap_dir_block_in/out and _breadDirect.  The probe (plan 856) leaves 07 unchanged;
SPARC only.
Plan 857 (D205): the u02 text is in 07_kernel/v183.34/sparc/src/bsd/ufs/ufs_vnodeops.c (markers plan 857 (SPARC)); run
m3p857-cc compiles it once from m3p857-stage.
  python3 10_tools/reconstruction/m5_sparc_ufsvn.py adopt-cmd         (08_build/runs/tools/m3p857-cc.cmd)
  python3 10_tools/reconstruction/m5_sparc_ufsvn.py adopt-compare RECORD.json

  python3 10_tools/reconstruction/m5_sparc_ufsvn.py stage          (08_build/runs/tools/m5p856-uNN)
  python3 10_tools/reconstruction/m5_sparc_ufsvn.py cmd            (08_build/runs/tools/m5p856-sparc-uNN.cmd)
  python3 10_tools/reconstruction/m5_sparc_ufsvn.py compare RECORD.json
"""
import sys, os, json, shutil, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P

BASE = '08_build/runs/tools/m3p855-stage'
SRC = 'src/bsd/ufs/ufs_vnodeops.c'
MAIN = '07_kernel/' + SRC
OUT0 = 'V815__L2_158__ufs_vnodeops.o'
CTRL = '08_build/runs/m3p832-cc/out/V832__L2_158__ufs_vnodeops.o'
CTRL_SHA = '0d040fb4eee92192c73234eb48f362460f8b8051e1c504c29888d5d1c3b64bca'
CTRL_TOOLS = '08_build/runs/m3p832-cc/tools.actual'
CTRL_ERR = '08_build/runs/m3p815-cc/out/_log/318.err'
M = '\t/* plan 856 (SPARC) */'
IF_IN = '\t\tif ((ip->i_mode & IFMT) == IFDIR)\t/* plan 217 (original 0x144138) */'
SW_IN = '\t\t\tbyte_swap_dir_block_in(bp->b_un.b_addr, bp->b_bcount);'
UIO = '\t\tu.u_error = uiomove(bp->b_un.b_addr+on, n, rw, uio);'
IF_OUT = '\t\tif ((ip->i_mode & IFMT) == IFDIR)\t/* plan 217 (original 0x144173) */'
SW_OUT = '\t\t\tbyte_swap_dir_block_out(bp);'
GUARD = '#ifndef\tsparc\t/* plan 856 (SPARC): i386 directory byte swap (plan 217) not in the SPARC original */'
ENDG = '#endif' + M
HEAD = '\t\tif (size == page_size && p_offset == 0 && on == 0) {'
ELSE = '\t\t} else {'
LASTR = '\t\t\tif ((ip->i_lastr + 1) == lbn)'
BRELSE = '\t\t\tbrelse(bp);'
NOTE = '\t\t/* plan 856 (SPARC): the buffer-cache read only, no breadDirect branch */'
VARIANTS = collections.OrderedDict([('u01', 'rwip without the i386 directory byte swap'),
                                    ('u02', 'u01 and ufs_pagein without the breadDirect branch')])
TEXT0, TEXT_LEN, DATA0, DATA_LEN = 0xf005138c, 9808, 0xf010f160, 341
UNDEF_GONE = {'u01': ['_byte_swap_dir_block_in', '_byte_swap_dir_block_out'],
              'u02': ['_breadDirect', '_byte_swap_dir_block_in', '_byte_swap_dir_block_out']}


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m5_sparc_ufsvn.py) ----
def edit(text, vid):
    """the edits on the 07 file text, in 07 line numbers (1-based), the later range first; every anchor is checked."""
    L = text.split('\n')
    assert (L[398], L[399], L[400], L[401], L[402]) == (IF_IN, SW_IN, UIO, IF_OUT, SW_OUT), 'rwip anchors'
    assert sum('byte_swap_dir_block' in l for l in L) == 2
    assert (L[1639], L[1662], L[1664], L[1688], L[1689]) == (HEAD, ELSE, LASTR, BRELSE, '\t\t}'), 'pagein anchors'
    assert L.count(HEAD) == 1 and sum('breadDirect' in l for l in L) == 2 and all(1640 <= i + 1 <= 1663 for i, l in enumerate(L) if 'breadDirect' in l)
    if vid == 'u02':
        body = [l[1:] if l.startswith('\t') else l for l in L[1664:1689]]      # lines 1665-1689
        L = L[:1639] + [NOTE] + body + L[1690:]                                  # lines 1640-1690 replaced
    else:
        assert vid == 'u01', vid
    return '\n'.join(L[:398] + [GUARD] + L[398:400] + [ENDG] + [L[400]] + [GUARD] + L[401:403] + [ENDG] + L[403:])


def symbol_gate(ctrl, new, vid):
    """ctrl, new: [(name, kind, section name or None)] of the non-STABS symbols.  The probe keeps the control's text, data
    and COMMON definitions and has the control's undefined names less UNDEF_GONE[vid]."""
    def of(s, k, sec=None):
        return sorted(n for n, kk, ss in s if kk == k and (sec is None or ss == sec))
    gone = UNDEF_GONE[vid]
    R = dict(text=of(new, 'SECT', '__text'), data=of(new, 'SECT', '__data'), common=of(new, 'COMMON'), undefined=of(new, 'UNDF'),
             other_kinds=sorted({k for _, k, _ in new} - {'SECT', 'COMMON', 'UNDF'}))
    R['ok'] = (R['text'] == of(ctrl, 'SECT', '__text') and R['data'] == of(ctrl, 'SECT', '__data') and R['common'] == of(ctrl, 'COMMON')
               and set(gone) <= set(of(ctrl, 'UNDF')) and R['undefined'] == sorted(set(of(ctrl, 'UNDF')) - set(gone))
               and not R['other_kinds'] and of(new, 'SECT') == sorted(R['text'] + R['data']))
    return R


# ---- file parts ----
def stage_dir(vid):
    return '08_build/runs/tools/m5p856-%s' % vid


def rid(vid):
    return 'm5p856-sparc-%s' % vid


def outname(vid):
    return 'P856_%s__%s' % (vid, OUT0)


def cmd_stage():
    bw = P.walk(BASE)
    assert bw[SRC] == sha(MAIN)
    man = {}
    for vid in VARIANTS:
        st = stage_dir(vid)
        assert not os.path.exists(st), st
        shutil.copytree(BASE, st, symlinks=False)
        p = os.path.join(st, SRC)
        n = edit(open(p, encoding='latin1').read(), vid)
        with open(p, 'w', encoding='latin1', newline='') as f:
            f.write(n)
        vw = P.walk(st)
        assert set(vw) == set(bw) and sorted(k for k in vw if vw[k] != bw[k]) == [SRC]
        man[vid] = dict(stage=st, changed={SRC: [bw[SRC], vw[SRC]]})
    json.dump(dict(plan=856, base=BASE, variants=man), open('08_build/runs/tools/m5p856-stage.manifest.json', 'w'), indent=1)
    print(json.dumps(man, indent=1))


def cmd_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    for vid, name in VARIANTS.items():
        u = list(t)
        assert u[u.index('-o') + 1] == 'stage/' + OUT0
        u[u.index('-o') + 1] = 'stage/' + outname(vid)
        p = os.path.join('08_build/runs/tools', rid(vid) + '.cmd')
        assert not os.path.exists(p), p
        with open(p, 'w') as f:
            f.write('# plan 856: SPARC %s (%s); the ufs_vnodeops.c line of %s with only -o changed\n%s\nEXPECT %s\n'
                    % (vid, name, P.CMDS['sparc'], ' '.join(u), outname(vid)))
        print(p)


def run_ok(vid):
    rdir = os.path.join('08_build/runs', rid(vid))
    for f in ('DONE', 'output.manifest', 'input.actual', 'input.expected', 'tools.actual', 'tools.expected', 'prepare.json'):
        assert os.path.exists(os.path.join(rdir, f)), (vid, f)
    assert not os.path.exists(os.path.join(rdir, 'FAILED'))
    assert open(os.path.join(rdir, 'input.actual')).read() == open(os.path.join(rdir, 'input.expected')).read()
    assert open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read()
    assert os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == stage_dir(vid)
    assert open(os.path.join(rdir, 'out', '_log', 'status')).read().split() == ['00', '0'], vid
    return rdir


def cmd_compare(out):
    import macho_obj
    O = P.OrigImg('sparc')
    cb = macho_obj.parse(open(CTRL, 'rb').read())

    def syms(ob):
        names = {s['index']: s['sectname'] for s in ob['sections']}
        return [(y['name'], y['kind'], names.get(y['sect']) if y['kind'] == 'SECT' else None) for y in ob['symbols'] if not y['stab']]
    res = collections.OrderedDict()
    for vid, name in VARIANTS.items():
        rdir = run_ok(vid)
        p = os.path.join(rdir, 'out', outname(vid))
        ob = macho_obj.parse(open(p, 'rb').read())
        r = collections.OrderedDict(variant=name, object=p, sha256=sha(p))
        r['stderr'] = open(os.path.join(rdir, 'out', '_log', '00.err')).read()
        r['stderr_equal_to_control'] = r['stderr'] == open(CTRL_ERR).read() == ''
        r['tools_equal_to_control'] = open(os.path.join(rdir, 'tools.actual')).read() == open(CTRL_TOOLS).read()
        r['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
        r['symbols'] = symbol_gate(syms(cb), syms(ob), vid)
        pl = O.mod.placements_from_image(O.img, p)
        c = O.mod.compare(O.img, p, pl, None, set(pl))
        r['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
        r['placements'] = {k: (hex(v) if v is not None else None) for k, v in c['placements'].items()}
        g = O.mod.compare(O.img, p, {'__TEXT,__text': TEXT0}, None, set())          # the placement hypothesis 0xf005138c
        r['at_text0'] = dict(verdict=g['object_verdict'], reasons=g['object_reasons'],
                             placements={k: (hex(v) if v is not None else None) for k, v in g['placements'].items()},
                             functions=[dict(names=f['names'], range=f['object_range'], verdict=f['verdict'], bytes=f['byte_differences'],
                                             refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified']))
                                        for f in g['functions'] if f['section'] == '__TEXT,__text'])
        fl = r['at_text0']['functions']
        k = [i for i, f in enumerate(fl) if f['names'][0] == '_ufs_pagein']
        r['before_pagein_clean'] = bool(k) and all(f['bytes'] == 0 and f['refs_differ'] == 0 for f in fl[:k[0]])
        r['rwip'] = [f for f in fl if f['names'][0] == '_rwip']
        r['gates_ok'] = r['stderr_equal_to_control'] and r['tools_equal_to_control'] and r['symbols']['ok']
        r['supported'] = (r['gates_ok'] and (r['before_pagein_clean'] and r['rwip'] and r['rwip'][0]['range'][1] - r['rwip'][0]['range'][0] == 1424
                                             if vid == 'u01' else
                                             r['l1']['verdict'] == 'OBJECT_MATCH' and not r['l1']['reasons']
                                             and r['placements'] == {'__TEXT,__text': hex(TEXT0), '__DATA,__data': hex(DATA0)}
                                             and r['sections'] == [['__TEXT', '__text', TEXT_LEN], ['__DATA', '__data', DATA_LEN]]))
        res[vid] = r
    S = collections.OrderedDict((vid, dict(supported=r['supported'], gates_ok=r['gates_ok'], l1=r['l1'], placements=r['placements'],
                                           sections=r['sections'], before_pagein_clean=r['before_pagein_clean'], undefined=len(r['symbols']['undefined']),
                                           at_text0_not_clean=[f for f in r['at_text0']['functions'] if f['bytes'] or f['refs_differ']]))
                                for vid, r in res.items())
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=856, base=BASE, stage_manifest_sha256=sha('08_build/runs/tools/m5p856-stage.manifest.json'), control=[CTRL, sha(CTRL)],
                   control_stderr=[CTRL_ERR, sha(CTRL_ERR)], runs={v: rid(v) for v in VARIANTS},
                   image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc'], sha_ok=sha(P.IMG['sparc']) == P.IMG_SHA['sparc']),
                   control_sha_ok=sha(CTRL) == CTRL_SHA,
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_ufsvn.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'macho_obj.py')},
                   limits='SPARC only (the x86 original has the byte swap and breadDirect; m68k has its plan 449 overlay and breadDirect); '
                          '0xf005138c is the upper end of the plan 803 start candidate; u01 is a diagnostic; byte agreement is not proof of '
                          'the original source',
                   summary=S, variants=res), open(out, 'w'), indent=1)
    print(json.dumps(S, indent=1))


ADOPT_RUN, ADOPT_STAGE, ADOPT_OUT = 'm3p857-cc', '08_build/runs/tools/m3p857-stage', 'V857__L2_158__ufs_vnodeops.o'
ADOPT_GATES = '08_build/artifacts/m3p857/gates/gates.json'
OVL_FILE = '07_kernel/v183.34/sparc/' + SRC
KEY = OUT0
PROBE_REC = '09_validation/reconstruction/m5-sparc-ufsvn-20261115.json'
VFSBIO_ADOPT = '09_validation/reconstruction/m5-sparc-vfsbio-adopt-20261114.json'


def changes_857():
    """the recorded OBJECT_MATCH changes after plan 841, in order: plans 848, 850 and 855."""
    import m5_sparc_nfsvn as N
    return [json.load(open(x))['summary']['object_match']['changed'] for x in (N.SPECVN, N.XDRMEM, VFSBIO_ADOPT)]


def cmd_adopt_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/' + OUT0
    u[u.index('-o') + 1] = 'stage/' + ADOPT_OUT
    p = os.path.join('08_build/runs/tools', ADOPT_RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 857 (D205): the ufs_vnodeops.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), ADOPT_OUT))
    print(p)


def cmd_adopt_compare(out):
    import m5_sparc_minimon as MM
    import m5_sparc_specvn as SV
    import m5_sparc_nfsvn as N
    import m5_sparc_vfsbio as VB
    O = P.OrigImg('sparc')
    rdir = os.path.join('08_build/runs', ADOPT_RUN)
    for f in ('DONE', 'output.manifest', 'input.actual', 'input.expected', 'tools.actual', 'tools.expected', 'prepare.json'):
        assert os.path.exists(os.path.join(rdir, f)), f
    assert not os.path.exists(os.path.join(rdir, 'FAILED'))
    assert open(os.path.join(rdir, 'input.actual')).read() == open(os.path.join(rdir, 'input.expected')).read()
    assert open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read()
    assert os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == ADOPT_STAGE
    assert open(os.path.join(rdir, 'out', '_log', 'status')).read().split() == ['00', '0']
    p = os.path.join(rdir, 'out', ADOPT_OUT)
    pdir = os.path.join('08_build/runs', rid('u02'))
    probe = os.path.join(pdir, 'out', outname('u02'))
    S = collections.OrderedDict()
    S['stderr_equal_to_plan856_u02'] = open(os.path.join(rdir, 'out', '_log', '00.err'), 'rb').read() == open(os.path.join(pdir, 'out', '_log', '00.err'), 'rb').read() == b''
    S['tools_equal_to_plan856_u02_and_control_runs'] = (open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(pdir, 'tools.actual')).read()
                                                        == open(CTRL_TOOLS).read())
    S['file_identical_to_plan856_u02'] = sha(p) == sha(probe)
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    S['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'],
                   not_match_functions=[[f['names'], f['verdict']] for f in c['functions'] if f['verdict'] != 'MATCH'])
    S['placements'] = {k: (hex(v) if v is not None else None) for k, v in c['placements'].items()}
    sm = json.load(open(ADOPT_STAGE + '.manifest.json'))
    S['stage_plan'] = sm['plan']
    S['stage_precheck'] = [x['check'] for x in sm['precheck'] if x['ok']]
    S['stage_precheck_ok'] = len(sm['precheck']) == 3 and all(x['ok'] for x in sm['precheck'])
    S['stage_origin'] = {e[0]: e[1] for e in sm['files']}[SRC]
    G = json.load(open(ADOPT_GATES))
    S['gates_plan'] = G['plan']
    S['gates'] = {k: v['ok'] for k, v in G['gates'].items()}
    prov = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l.startswith(OVL_FILE + '\t')]
    S['provenance_ok'] = (len(prov) == 1 and len(prov[0]) == 7 and prov[0][1] == 'nextmach+derived' and sha(MAIN) in prov[0][2]
                          and ('file SHA-256 ' + sha(OVL_FILE)) in prov[0][5])
    S['modifications_rows'] = sum(1 for l in open('07_kernel/MODIFICATIONS.md', encoding='utf-8') if ('`v183.34/sparc/' + SRC + '`') in l)
    # tally: verdicts up to plan 841, then the plan 848, 850 and 855 changes; CBI = plan 825 + miniMon + nfs_vnodeops (plan 853)
    v = N.apply_changes(MM.verdicts_now(), changes_857())
    zf = json.load(open(MM.ZEROFILL))
    cbi = VB.cbi_now(zf['summary']['code_bss_inferred'], MM.KEY, json.load(open(VB.NFSVN_REC))['summary'], N.KEY)
    res = set(json.load(open(MM.L1RESOLVE))['summary']['l1_resolved_match'])
    before = MM.tally(v, cbi, res)
    assert v[KEY] == 'NOT_MATCH' and KEY not in cbi and KEY not in res
    v2 = dict(v)
    v2[KEY] = S['l1']['verdict']
    after = MM.tally(v2, cbi, res)
    S['object_match'] = dict(before=before, after=after, changed={KEY: ['NOT_MATCH', S['l1']['verdict']]})
    S['expected'] = (S['stderr_equal_to_plan856_u02'] and S['tools_equal_to_plan856_u02_and_control_runs'] and S['file_identical_to_plan856_u02']
                     and S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons']
                     and S['placements'] == {'__TEXT,__text': hex(TEXT0), '__DATA,__data': hex(DATA0)}
                     and S['stage_plan'] == 857 and S['stage_precheck_ok'] and S['stage_origin'] == OVL_FILE
                     and S['gates_plan'] == 857 and sorted(S['gates']) == sorted(SV.GATE_NAMES + ['sparc848', 'sparc850', 'sparc853', 'sparc855'])
                     and all(S['gates'].values()) and S['provenance_ok'] and S['modifications_rows'] == 1
                     and before == dict(OBJECT_MATCH=169, CODE_BSS_INFERRED=23, L1_RESOLVED_MATCH=2, remaining=27, total=221)
                     and after == dict(OBJECT_MATCH=170, CODE_BSS_INFERRED=23, L1_RESOLVED_MATCH=2, remaining=26, total=221))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=857, decision='D205', run=ADOPT_RUN, stage=dict(path=ADOPT_STAGE, manifest_sha256=sha(ADOPT_STAGE + '.manifest.json')),
                   overlay={OVL_FILE: sha(OVL_FILE)}, main_file={MAIN: sha(MAIN)},
                   objects=dict(adopted=[p, sha(p)], plan856_u02=[probe, sha(probe)]), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   gates=G, inputs={x: sha(x) for x in (MM.ADOPT815, MM.DSORT_ADOPT, MM.ZEROFILL, MM.L1RESOLVE, N.SPECVN, N.XDRMEM, VFSBIO_ADOPT,
                                                       VB.NFSVN_REC, PROBE_REC)},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_ufsvn.py', 'stage_sparc.py', 'm5_sparc_vfsbio.py', 'm5_sparc_nfsvn.py',
                                                                  'm5_sparc_minimon.py', 'm5_sparc_specvn.py', 'm5_sparc_dsort.py', 'm5_sparc_probe.py',
                                                                  'l1_sparc.py', 'l1_compare.py')},
                   limits='SPARC only (the x86 original has the 07 form; m68k uses its plan 449 overlay and keeps breadDirect); byte agreement is '
                          'not proof of the original source spelling; CODE+BSS_INFERRED is a diagnostic classification; ufs_dir.c still calls '
                          'byte_swap_dir_block_in/out (link obligation); m68k and x86 not compiled, their stages are shown unchanged by the gates',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps({k: x for k, x in S.items() if k != 'gates'}, indent=1))
    assert S['expected']


if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['stage']:
        cmd_stage()
    elif a == ['cmd']:
        cmd_cmd()
    elif len(a) == 2 and a[0] == 'compare':
        cmd_compare(a[1])
    elif a == ['adopt-cmd']:
        cmd_adopt_cmd()
    elif len(a) == 2 and a[0] == 'adopt-compare':
        cmd_adopt_compare(a[1])
    else:
        sys.exit(__doc__)
