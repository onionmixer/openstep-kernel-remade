#!/usr/bin/env python3
"""m5_sparc_vfsbio.py -- plan 854 (M5-SPARC-37): SPARC probe of bsd/vfs/vfs_bio.c without the four direct-read functions
vnStartRead, vnCleanBuffer, vnReadAhead and breadDirect (lines 160-320 of the 07 file under #ifndef sparc, the plan 840
form); the SPARC original image has none of their symbols and its vfs_bio range is 668 B smaller.  07 unchanged; SPARC
only (the x86 and m68k originals have breadDirect and vnReadAhead).

  python3 10_tools/reconstruction/m5_sparc_vfsbio.py stage          (08_build/runs/tools/m5p854-stage)
  python3 10_tools/reconstruction/m5_sparc_vfsbio.py cmd            (08_build/runs/tools/m5p854-sparc-1.cmd)
  python3 10_tools/reconstruction/m5_sparc_vfsbio.py compare RECORD.json
Plan 855 (D204): the text is in 07_kernel/v183.34/sparc/src/bsd/vfs/vfs_bio.c (markers plan 855 (SPARC)); run m3p855-cc
compiles it once from m3p855-stage.
  python3 10_tools/reconstruction/m5_sparc_vfsbio.py adopt-cmd         (08_build/runs/tools/m3p855-cc.cmd)
  python3 10_tools/reconstruction/m5_sparc_vfsbio.py adopt-compare RECORD.json
"""
import sys, os, json, shutil, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P

BASE = '08_build/runs/tools/m3p853-stage'
STAGE = '08_build/runs/tools/m5p854-stage'
SRC = 'src/bsd/vfs/vfs_bio.c'
MAIN = '07_kernel/' + SRC
OUT0 = 'V815__L2_151__vfs_bio.o'
CTRL = '08_build/runs/m3p832-cc/out/V832__L2_151__vfs_bio.o'
CTRL_SHA = '4c43a26288ce3ad5fd5bd8a38f5ccedd05f4f8bd5d41babfa708dcadb41b5566'
CTRL_TOOLS = '08_build/runs/m3p832-cc/tools.actual'
CTRL_ERR = '08_build/runs/m3p815-cc/out/_log/306.err'
RID, OUT = 'm5p854-sparc-1', 'P854__L2_151__vfs_bio.o'
OPEN = '#ifndef\tsparc\t/* plan 854 (SPARC): no direct-read functions in the SPARC original */'
CLOSE = '#endif\t/* plan 854 (SPARC) */'
FUNCS = ['_vnStartRead', '_vnCleanBuffer', '_vnReadAhead', '_breadDirect']
UNDEF_GONE = ['_copy_to_phys', '_page_size']
TEXT0, TEXT_LEN, DATA0, DATA_LEN = 0xf0024520, 4500, 0xf010bed8, 254


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m5_sparc_vfsbio.py) ----
def edit(text):
    """OPEN after line 159 and CLOSE after line 320 (1-based lines of the 07 file); the boundaries and that the four
    function names occur only inside lines 160-320 are checked."""
    L = text.split('\n')
    assert (L[157], L[158], L[159], L[169], L[319], L[320], L[321], L[322]) == ('', '', '/*', 'vnStartRead(vp, page, blkno, size, bp)', '}', '', '', '/*'), 'anchors'
    assert L[326] == 'bwrite(bp)' and L[267] == 'int' and L[268].startswith('breadDirect(')
    for n in ('vnStartRead', 'vnCleanBuffer', 'vnReadAhead', 'breadDirect'):
        assert all(160 <= i + 1 <= 320 for i, l in enumerate(L) if n in l), n
    return '\n'.join(L[:159] + [OPEN] + L[159:320] + [CLOSE] + L[320:])


def symbol_gate(ctrl, new):
    """ctrl, new: [(name, kind)] of the non-STABS symbols of the control and the probe object.  The probe must define the
    control's text symbols less FUNCS, keep the COMMON names and have the control's undefined names less UNDEF_GONE."""
    def of(s, k):
        return sorted(n for n, kk in s if kk == k)
    R = dict(text=of(new, 'SECT'), common=of(new, 'COMMON'), undefined=of(new, 'UNDF'),
             other_kinds=sorted({k for _, k in new} - {'SECT', 'COMMON', 'UNDF'}))
    R['ok'] = (set(FUNCS) <= set(of(ctrl, 'SECT')) and R['text'] == sorted(set(of(ctrl, 'SECT')) - set(FUNCS))
               and R['common'] == of(ctrl, 'COMMON') and set(UNDEF_GONE) <= set(of(ctrl, 'UNDF'))
               and R['undefined'] == sorted(set(of(ctrl, 'UNDF')) - set(UNDEF_GONE)) and not R['other_kinds']
               and len(R['text']) == len(set(R['text'])))
    return R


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
    json.dump(dict(plan=854, base=BASE, stage=STAGE, changed={SRC: [bw[SRC], vw[SRC]]}), open(STAGE + '.manifest.json', 'w'), indent=1)
    print('stage', STAGE)


def cmd_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/' + OUT0
    u[u.index('-o') + 1] = 'stage/' + OUT
    p = os.path.join('08_build/runs/tools', RID + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 854: the vfs_bio.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), OUT))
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
    S['symbols'] = symbol_gate([(y['name'], y['kind']) for y in cb['symbols'] if not y['stab']],
                               [(y['name'], y['kind']) for y in ob['symbols'] if not y['stab']])
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))          # plan 854.4: keep the inferred placements (m5_sparc_probe2.l1 drops them)
    S['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'],
                   not_match_functions=[[f['names'], f['verdict'], f.get('byte_differences'), f.get('refs_differ')] for f in c['functions'] if f['verdict'] != 'MATCH'])
    S['placements'] = {k: (hex(v) if v is not None else None) for k, v in c['placements'].items()}
    S['placement_from_symbols'] = {k: hex(v) for k, v in pl.items()}
    S['functions'] = {n: dict(status=v['status'], size=v['size'], extent=v['extent']) for n, v in P.func_report(O, p, None).items()}
    S['supported'] = (S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons']
                      and S['placements'] == {'__TEXT,__text': hex(TEXT0), '__DATA,__data': hex(DATA0)}
                      and S['sections'] == [['__TEXT', '__text', TEXT_LEN], ['__DATA', '__data', DATA_LEN]])
    S['gates_ok'] = (S['control_sha_ok'] and S['image_sha_ok'] and S['tools_equal_to_control_run'] and S['stderr_equal_to_control']
                     and S['symbols']['ok'] and len(S['symbols']['text']) == 23 and len(S['symbols']['common']) == 12
                     and len(S['symbols']['undefined']) == 13)
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=854, run=RID, stage=dict(path=STAGE, manifest_sha256=sha(STAGE + '.manifest.json')),
                   edit=dict(open_after_line=159, close_after_line=320, open=OPEN, close=CLOSE),
                   objects=dict(probe=[p, sha(p)], control=[CTRL, sha(CTRL)]), control_stderr=[CTRL_ERR, sha(CTRL_ERR)],
                   image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_vfsbio.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'macho_obj.py')},
                   limits='SPARC only (the x86 and m68k originals have breadDirect and vnReadAhead); the control is not recompiled '
                          '(plan 854.1: same 135 dependencies in m3p832-stage and m3p853-stage, same tools); STABS not judged; '
                          'byte agreement is not proof of the original source',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps({k: v for k, v in S.items() if k != 'functions'}, indent=1))


ADOPT_RUN, ADOPT_STAGE, ADOPT_OUT = 'm3p855-cc', '08_build/runs/tools/m3p855-stage', 'V855__L2_151__vfs_bio.o'
ADOPT_GATES = '08_build/artifacts/m3p855/gates/gates.json'
OVL_FILE = '07_kernel/v183.34/sparc/' + SRC
KEY = OUT0
PROBE_REC = '09_validation/reconstruction/m5-sparc-vfsbio-20261114.json'
NFSVN_REC = '09_validation/reconstruction/m5-sparc-nfsvn-adopt-20261114.json'


def cbi_now(zf_cbi, minimon_key, nfsvn_summary, nfsvn_key):
    """plan 855: the CODE+BSS_INFERRED set after plan 853: plan 825, miniMon (plan 846) and nfs_vnodeops when the plan 853
    record classifies it so."""
    assert nfsvn_summary['classification'] == 'CODE+BSS_INFERRED' and nfsvn_summary['l1']['verdict'] == 'NOT_MATCH'
    s = set(zf_cbi) | {minimon_key, nfsvn_key}
    assert len(s) == len(set(zf_cbi)) + 2
    return s


def cmd_adopt_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/' + OUT0
    u[u.index('-o') + 1] = 'stage/' + ADOPT_OUT
    p = os.path.join('08_build/runs/tools', ADOPT_RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 855 (D204): the vfs_bio.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), ADOPT_OUT))
    print(p)


def cmd_adopt_compare(out):
    import m5_sparc_minimon as MM
    import m5_sparc_specvn as SV
    import m5_sparc_nfsvn as N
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
    S['stderr_equal_to_plan854_run'] = open(os.path.join(rdir, 'out', '_log', '00.err'), 'rb').read() == open(os.path.join(pdir, 'out', '_log', '00.err'), 'rb').read() == b''
    S['tools_equal_to_plan854_and_control_runs'] = (open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(pdir, 'tools.actual')).read()
                                                    == open(CTRL_TOOLS).read())
    S['file_identical_to_plan854_probe'] = sha(p) == sha(probe)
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
    # tally: verdicts up to plan 841, the plan 848 and 850 changes; CBI = plan 825 + miniMon + nfs_vnodeops (plan 853)
    v = N.apply_changes(MM.verdicts_now(), [json.load(open(N.SPECVN))['summary']['object_match']['changed'],
                                            json.load(open(N.XDRMEM))['summary']['object_match']['changed']])
    zf = json.load(open(MM.ZEROFILL))
    cbi = cbi_now(zf['summary']['code_bss_inferred'], MM.KEY, json.load(open(NFSVN_REC))['summary'], N.KEY)
    res = set(json.load(open(MM.L1RESOLVE))['summary']['l1_resolved_match'])
    before = MM.tally(v, cbi, res)
    assert v[KEY] == 'NOT_MATCH' and KEY not in cbi and KEY not in res
    v2 = dict(v)
    v2[KEY] = S['l1']['verdict']
    after = MM.tally(v2, cbi, res)
    S['object_match'] = dict(before=before, after=after, changed={KEY: ['NOT_MATCH', S['l1']['verdict']]})
    S['expected'] = (S['stderr_equal_to_plan854_run'] and S['tools_equal_to_plan854_and_control_runs'] and S['file_identical_to_plan854_probe']
                     and S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons']
                     and S['placements'] == {'__TEXT,__text': hex(TEXT0), '__DATA,__data': hex(DATA0)}
                     and S['stage_plan'] == 855 and S['stage_precheck_ok'] and S['stage_origin'] == OVL_FILE
                     and S['gates_plan'] == 855 and sorted(S['gates']) == sorted(SV.GATE_NAMES + ['sparc848', 'sparc850', 'sparc853'])
                     and all(S['gates'].values()) and S['provenance_ok'] and S['modifications_rows'] == 1
                     and before == dict(OBJECT_MATCH=168, CODE_BSS_INFERRED=23, L1_RESOLVED_MATCH=2, remaining=28, total=221)
                     and after == dict(OBJECT_MATCH=169, CODE_BSS_INFERRED=23, L1_RESOLVED_MATCH=2, remaining=27, total=221))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=855, decision='D204', run=ADOPT_RUN, stage=dict(path=ADOPT_STAGE, manifest_sha256=sha(ADOPT_STAGE + '.manifest.json')),
                   overlay={OVL_FILE: sha(OVL_FILE)}, main_file={MAIN: sha(MAIN)},
                   objects=dict(adopted=[p, sha(p)], plan854_probe=[probe, sha(probe)]), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   gates=G, inputs={x: sha(x) for x in (MM.ADOPT815, MM.DSORT_ADOPT, MM.ZEROFILL, MM.L1RESOLVE, N.SPECVN, N.XDRMEM, NFSVN_REC, PROBE_REC)},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_vfsbio.py', 'stage_sparc.py', 'm5_sparc_nfsvn.py', 'm5_sparc_minimon.py',
                                                                  'm5_sparc_specvn.py', 'm5_sparc_dsort.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py')},
                   limits='SPARC only (the x86 and m68k originals have breadDirect and vnReadAhead); byte agreement is not proof of the original '
                          'source spelling; CODE+BSS_INFERRED is a diagnostic classification; ufs_pagein (07 ufs_vnodeops.c:1648) still calls '
                          'breadDirect and is resolved separately before M7; m68k and x86 not compiled, their stages are shown unchanged by the gates',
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
