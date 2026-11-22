#!/usr/bin/env python3
"""m5_sparc_ufsdir.py -- plan 858 (M5-SPARC-41): SPARC probe of bsd/ufs/ufs_dir.c without the i386 directory byte swap of
plans 355/370 (the plan 451 m68k form for sparc: the brelse_and_swap helper, lines 78-91, under #ifndef sparc; after it
an #if sparc block with brelse_and_swap(bp) -> brelse(bp) and empty byte_swap_dir_block_in/out macros).  The SPARC original
image has none of _brelse_and_swap and _byte_swap_dir_block_in/out.  The probe (plan 858) leaves 07 unchanged; SPARC only.
Plan 859 (D206): the d01 text is in 07_kernel/v183.34/sparc/src/bsd/ufs/ufs_dir.c (markers plan 859 (SPARC)); run m3p859-cc
compiles it once from m3p859-stage.
  python3 10_tools/reconstruction/m5_sparc_ufsdir.py adopt-cmd         (08_build/runs/tools/m3p859-cc.cmd)
  python3 10_tools/reconstruction/m5_sparc_ufsdir.py adopt-compare RECORD.json

  python3 10_tools/reconstruction/m5_sparc_ufsdir.py stage          (08_build/runs/tools/m5p858-stage)
  python3 10_tools/reconstruction/m5_sparc_ufsdir.py cmd            (08_build/runs/tools/m5p858-sparc-1.cmd)
  python3 10_tools/reconstruction/m5_sparc_ufsdir.py compare RECORD.json
"""
import sys, os, re, json, shutil, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P

BASE = '08_build/runs/tools/m3p857-stage'
STAGE = '08_build/runs/tools/m5p858-stage'
SRC = 'src/bsd/ufs/ufs_dir.c'
MAIN = '07_kernel/' + SRC
OUT0 = 'V815__L2_308__ufs_dir.o'
CTRL = '08_build/runs/m3p832-cc/out/V832__L2_308__ufs_dir.o'
CTRL_SHA = '392892ae22429eae41543b5b3b4b58e0528723d3fc7cba38d649b5b92ddaed93'
CTRL_TOOLS = '08_build/runs/m3p832-cc/tools.actual'
CTRL_ERR = '08_build/runs/m3p815-cc/out/_log/132.err'
RID, OUT = 'm5p858-sparc-1', 'P858__L2_308__ufs_dir.o'
M = '\t/* plan 858 (SPARC) */'
INS_A = ['#ifndef\tsparc\t/* plan 858 (SPARC): i386 directory byte swap helper (plan 355) not in the SPARC original */']
INS_B = ['#endif' + M,
         '#if\tsparc\t/* plan 858 (SPARC): no directory byte swap; NeXTMach brelse() at the plan 355 call sites */',
         '#define\tbrelse_and_swap(bp)\t\tbrelse(bp)' + M,
         '#define\tbyte_swap_dir_block_out(bp)' + M,
         '#define\tbyte_swap_dir_block_in(addr, n)' + M,
         '#endif' + M]
TEXT0, TEXT_LEN, DATA0, DATA_LEN = 0xf004b108, 8212, 0xf010e9f0, 449
GONE_TEXT = ['_brelse_and_swap']
GONE_UNDEF = ['_byte_swap_dir_block_in', '_byte_swap_dir_block_out']
LOCAL_RE = re.compile(r'^_serialize_flag\.\d+$')


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m5_sparc_ufsdir.py) ----
def edit(text):
    """INS_A after line 77 and INS_B after line 91 (1-based lines of the 07 file); every anchor is checked."""
    L = text.split('\n')
    assert (L[73], L[74], L[75], L[76], L[77], L[82], L[83], L[90], L[91]) == (
        '/* plan 370: these return no value (original keeps bp in %eax across the call 0x13f7a3) */',
        'void byte_swap_dir_block_in();', 'void byte_swap_dir_block_out();', '', '/*', 'void', 'brelse_and_swap(bp)', '}', ''), 'anchors'
    assert [i + 1 for i, l in enumerate(L) if l.startswith('brelse_and_swap(')] == [84]
    return '\n'.join(L[:77] + INS_A + L[77:91] + INS_B + L[91:])


def symbol_gate(ctrl, new):
    """ctrl, new: [(name, kind, section or None, ext, value relative to its section or the COMMON size)] of the non-STABS
    symbols.  Text definitions = the control's less GONE_TEXT; the external data definitions as in the control (offsets);
    one local data definition matching LOCAL_RE, non-external, at the control's offset (its number may change); COMMON
    names and sizes as in the control; undefined = the control's less GONE_UNDEF; no other kinds."""
    def pick(s, kind, sec=None, ext=None):
        return sorted((n, v) for n, k, ss, e, v in s if k == kind and (sec is None or ss == sec) and (ext is None or e == ext))
    R = dict(text=[n for n, _ in pick(new, 'SECT', '__text')], data_ext=pick(new, 'SECT', '__data', True), data_local=pick(new, 'SECT', '__data', False),
             common=pick(new, 'COMMON'), undefined=[n for n, _ in pick(new, 'UNDF')],
             other=sorted({(k, ss) for n, k, ss, e, v in new if k not in ('SECT', 'COMMON', 'UNDF') or (k == 'SECT' and ss not in ('__text', '__data'))}))
    ct, cl = [n for n, _ in pick(ctrl, 'SECT', '__text')], pick(ctrl, 'SECT', '__data', False)
    R['ok'] = (set(GONE_TEXT) <= set(ct) and R['text'] == sorted(set(ct) - set(GONE_TEXT))
               and R['data_ext'] == pick(ctrl, 'SECT', '__data', True) and len(cl) == 1 and len(R['data_local']) == 1
               and LOCAL_RE.match(R['data_local'][0][0]) is not None and LOCAL_RE.match(cl[0][0]) is not None and R['data_local'][0][1] == cl[0][1]
               and R['common'] == pick(ctrl, 'COMMON')
               and set(GONE_UNDEF) <= set(n for n, _ in pick(ctrl, 'UNDF')) and R['undefined'] == sorted(set(n for n, _ in pick(ctrl, 'UNDF')) - set(GONE_UNDEF))
               and not R['other'])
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


# ---- file parts ----
def cmd_stage():
    assert not os.path.exists(STAGE)
    bw = P.walk(BASE)
    assert bw[SRC] == sha(MAIN)
    shutil.copytree(BASE, STAGE, symlinks=False)
    p = os.path.join(STAGE, SRC)
    n = edit(open(p, encoding='latin1').read())
    with open(p, 'w', encoding='latin1', newline='') as f:
        f.write(n)
    vw = P.walk(STAGE)
    assert set(vw) == set(bw) and sorted(k for k in vw if vw[k] != bw[k]) == [SRC]
    json.dump(dict(plan=858, base=BASE, stage=STAGE, changed={SRC: [bw[SRC], vw[SRC]]}), open(STAGE + '.manifest.json', 'w'), indent=1)
    print('stage', STAGE)


def cmd_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/' + OUT0
    u[u.index('-o') + 1] = 'stage/' + OUT
    p = os.path.join('08_build/runs/tools', RID + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 858: the ufs_dir.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), OUT))
    print(p)


def cmd_compare(out):
    import macho_obj
    O = P.OrigImg('sparc')
    rdir = os.path.join('08_build/runs', RID)
    for f in ('DONE', 'output.manifest', 'input.actual', 'input.expected', 'tools.actual', 'tools.expected', 'prepare.json'):
        assert os.path.exists(os.path.join(rdir, f)), f
    assert not os.path.exists(os.path.join(rdir, 'FAILED'))
    assert open(os.path.join(rdir, 'input.actual')).read() == open(os.path.join(rdir, 'input.expected')).read()
    assert open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read()
    assert os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == STAGE
    assert open(os.path.join(rdir, 'out', '_log', 'status')).read().split() == ['00', '0']
    p = os.path.join(rdir, 'out', OUT)
    S = collections.OrderedDict()
    S['control_sha_ok'] = sha(CTRL) == CTRL_SHA
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    S['tools_equal_to_control_run'] = open(os.path.join(rdir, 'tools.actual')).read() == open(CTRL_TOOLS).read()
    S['stderr'] = open(os.path.join(rdir, 'out', '_log', '00.err')).read()
    S['stderr_equal_to_control'] = S['stderr'] == open(CTRL_ERR).read() == ''
    ob, cb = macho_obj.parse(open(p, 'rb').read()), macho_obj.parse(open(CTRL, 'rb').read())
    S['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
    S['symbols'] = symbol_gate(obj_symbols(cb), obj_symbols(ob))
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    S['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    S['placements'] = {k: (hex(v) if v is not None else None) for k, v in c['placements'].items()}
    S['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], verdict=f['verdict'], bytes=f['byte_differences'],
                           refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified'])) for f in c['functions']]
    S['supported'] = (S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons']
                      and S['placements'] == {'__TEXT,__text': hex(TEXT0), '__DATA,__data': hex(DATA0)}
                      and S['sections'] == [['__TEXT', '__text', TEXT_LEN], ['__DATA', '__data', DATA_LEN]])
    S['gates_ok'] = (S['control_sha_ok'] and S['image_sha_ok'] and S['tools_equal_to_control_run'] and S['stderr_equal_to_control']
                     and S['symbols']['ok'] and len(S['symbols']['text']) == 16 and len(S['symbols']['common']) == 12 and len(S['symbols']['undefined']) == 30)
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=858, run=RID, stage=dict(path=STAGE, manifest_sha256=sha(STAGE + '.manifest.json')),
                   edit=dict(after_line_77=INS_A, after_line_91=INS_B),
                   objects=dict(probe=[p, sha(p)], control=[CTRL, sha(CTRL)]), control_stderr=[CTRL_ERR, sha(CTRL_ERR)],
                   image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_ufsdir.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'macho_obj.py')},
                   limits='SPARC only (the x86 original has the byte swap; m68k uses its plan 451 overlay); the control is not recompiled '
                          '(plan 858.1: same 54 dependencies in m3p832-stage and m3p857-stage, same tools); STABS not judged; symbol absence '
                          'alone does not prove the absence of equivalent code; byte agreement is not proof of the original source',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps({k: v for k, v in S.items() if k != 'functions'}, indent=1))


ADOPT_RUN, ADOPT_STAGE, ADOPT_OUT = 'm3p859-cc', '08_build/runs/tools/m3p859-stage', 'V859__L2_308__ufs_dir.o'
ADOPT_GATES = '08_build/artifacts/m3p859/gates/gates.json'
OVL_FILE = '07_kernel/v183.34/sparc/' + SRC
KEY = OUT0
PROBE_REC = '09_validation/reconstruction/m5-sparc-ufsdir-20261115.json'
UFSVN_ADOPT = '09_validation/reconstruction/m5-sparc-ufsvn-adopt-20261115.json'


def changes_859():
    """the recorded OBJECT_MATCH changes after plan 841, in order: plans 848, 850, 855 and 857."""
    import m5_sparc_ufsvn as UV
    return UV.changes_857() + [json.load(open(UFSVN_ADOPT))['summary']['object_match']['changed']]


def manifest_entry(rdir, rel):
    """(sha256, size) of rel in the run's output.manifest (lines 'sha size path')."""
    for l in open(os.path.join(rdir, 'output.manifest')).read().split('\n'):
        f = l.split()
        if len(f) == 3 and f[2] == rel:
            return f[0], int(f[1])
    return None


def cmd_adopt_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/' + OUT0
    u[u.index('-o') + 1] = 'stage/' + ADOPT_OUT
    p = os.path.join('08_build/runs/tools', ADOPT_RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 859 (D206): the ufs_dir.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), ADOPT_OUT))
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
    pdir = os.path.join('08_build/runs', RID)
    probe = os.path.join(pdir, 'out', OUT)
    S = collections.OrderedDict()
    S['output_manifest_ok'] = manifest_entry(rdir, 'stage/' + ADOPT_OUT) == (sha(p), os.path.getsize(p))
    S['stderr_equal_to_plan858_run'] = open(os.path.join(rdir, 'out', '_log', '00.err'), 'rb').read() == open(os.path.join(pdir, 'out', '_log', '00.err'), 'rb').read() == b''
    S['tools_equal_to_plan858_and_control_runs'] = (open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(pdir, 'tools.actual')).read()
                                                    == open(CTRL_TOOLS).read())
    S['file_identical_to_plan858_probe'] = sha(p) == sha(probe)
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
    # tally: verdicts up to plan 841, then the plan 848, 850, 855 and 857 changes; CBI = plan 825 + miniMon + nfs_vnodeops (plan 853)
    v = N.apply_changes(MM.verdicts_now(), changes_859())
    zf = json.load(open(MM.ZEROFILL))
    cbi = VB.cbi_now(zf['summary']['code_bss_inferred'], MM.KEY, json.load(open(VB.NFSVN_REC))['summary'], N.KEY)
    res = set(json.load(open(MM.L1RESOLVE))['summary']['l1_resolved_match'])
    before = MM.tally(v, cbi, res)
    assert v[KEY] == 'NOT_MATCH' and KEY not in cbi and KEY not in res
    v2 = dict(v)
    v2[KEY] = S['l1']['verdict']
    after = MM.tally(v2, cbi, res)
    S['object_match'] = dict(before=before, after=after, changed={KEY: ['NOT_MATCH', S['l1']['verdict']]})
    S['expected'] = (S['output_manifest_ok'] and S['stderr_equal_to_plan858_run'] and S['tools_equal_to_plan858_and_control_runs']
                     and S['file_identical_to_plan858_probe'] and S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons']
                     and S['placements'] == {'__TEXT,__text': hex(TEXT0), '__DATA,__data': hex(DATA0)}
                     and S['stage_plan'] == 859 and S['stage_precheck_ok'] and S['stage_origin'] == OVL_FILE
                     and S['gates_plan'] == 859 and sorted(S['gates']) == sorted(SV.GATE_NAMES + ['sparc848', 'sparc850', 'sparc853', 'sparc855', 'sparc857'])
                     and all(S['gates'].values()) and S['provenance_ok'] and S['modifications_rows'] == 1
                     and before == dict(OBJECT_MATCH=170, CODE_BSS_INFERRED=23, L1_RESOLVED_MATCH=2, remaining=26, total=221)
                     and after == dict(OBJECT_MATCH=171, CODE_BSS_INFERRED=23, L1_RESOLVED_MATCH=2, remaining=25, total=221))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=859, decision='D206', run=ADOPT_RUN, stage=dict(path=ADOPT_STAGE, manifest_sha256=sha(ADOPT_STAGE + '.manifest.json')),
                   overlay={OVL_FILE: sha(OVL_FILE)}, main_file={MAIN: sha(MAIN)},
                   objects=dict(adopted=[p, sha(p)], plan858_probe=[probe, sha(probe)]), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   gates=G, inputs={x: sha(x) for x in (MM.ADOPT815, MM.DSORT_ADOPT, MM.ZEROFILL, MM.L1RESOLVE, N.SPECVN, N.XDRMEM,
                                                       '09_validation/reconstruction/m5-sparc-vfsbio-adopt-20261114.json', UFSVN_ADOPT, VB.NFSVN_REC, PROBE_REC)},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_ufsdir.py', 'stage_sparc.py', 'm5_sparc_ufsvn.py', 'm5_sparc_vfsbio.py',
                                                                  'm5_sparc_nfsvn.py', 'm5_sparc_minimon.py', 'm5_sparc_specvn.py', 'm5_sparc_dsort.py',
                                                                  'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py')},
                   limits='SPARC only (the x86 original has the byte swap; m68k uses its plan 451 overlay); byte agreement is not proof of the '
                          'original source spelling; CODE+BSS_INFERRED is a diagnostic classification; m68k and x86 not compiled, their stages '
                          'are shown unchanged by the gates',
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
