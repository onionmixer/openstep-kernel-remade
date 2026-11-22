#!/usr/bin/env python3
"""m5_sparc_kexec.py -- plan 887 (M5-SPARC-70): SPARC probe of bsd/kern/kern_exec.c with the SPARC user stack set-up of execve
written from the original bytes (D024): the argument area rounded with SA() of the SDK header architecture/sparc/asm_linkage.h, SP
a window save area (WINDOWSIZE) below it, the dyld word inside the unixproc group, and both PC and nPC: e01.
The probe leaves 07 unchanged; SPARC only.
  python3 10_tools/reconstruction/m5_sparc_kexec.py stage          (08_build/runs/tools/m5p887-stage)
  python3 10_tools/reconstruction/m5_sparc_kexec.py cmd            (08_build/runs/tools/m5p887-sparc-1.cmd)
  python3 10_tools/reconstruction/m5_sparc_kexec.py compare RECORD.json
Plan 888 (D220): the e01 text is in 07_kernel/v183.34/sparc/src/bsd/kern/kern_exec.c (markers plan 888 (SPARC)); run m3p888-cc
compiles it once from m3p888-stage.
  python3 10_tools/reconstruction/m5_sparc_kexec.py adopt-cmd         (08_build/runs/tools/m3p888-cc.cmd)
  python3 10_tools/reconstruction/m5_sparc_kexec.py adopt-compare RECORD.json
"""
import sys, os, json, shutil, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
from m5_sparc_vmkern import strip_arms, obj_symbols, manifest_entry

BASE = '08_build/runs/tools/m3p886-stage'
STAGE = '08_build/runs/tools/m5p887-stage'
SRC = 'src/bsd/kern/kern_exec.c'
MAIN = '07_kernel/' + SRC
MAIN_SHA = 'ce1846035203799622ccbdbfa42ab1e257afcfbca0a29d7700b68c759461b210'
OUT0 = 'V815__L2_208__kern_exec.o'
CTRL = '08_build/runs/m3p832-cc/out/V832__L2_208__kern_exec.o'
CTRL_SHA_FULL = 'f84737eac487d4f4d72119661d4dc267d205e3a4249a7cada20a829da4a1c90e'
CTRL_TOOLS = '08_build/runs/m3p832-cc/tools.actual'
CTRL_ERR = '08_build/runs/m3p832-cc/out/_log/362.err'
RID, OUT = 'm5p887-sparc-1', 'P887__L2_208__kern_exec.o'
MAIN_LINES, NEW_LINES = 723, 746
TAG = 'plan 887 (SPARC)'
INC_LINE = 34
INC_ANCHOR = '#import <machine/reg.h>'
INC_GROUP = ['#if\tsparc\t/* plan 887 (SPARC): SA() and WINDOWSIZE of the SDK header */',
             '#import <architecture/sparc/asm_linkage.h>',
             '#endif\t/* plan 887 (SPARC) */']
STACK_FROM = 442                                       # 07 lines 442 .. 448 as anchors; 443 .. 447 go under #else
STACK_ANCHOR = ['\tucp = utask->uu_procp->user_stack;\t/* plan 210/291 */',
                '\tif (load_result.unixproc) {',
                '\t\tucp = ucp - nc - NBPW;',
                '\t\tap = ucp - na*NBPW - 3*NBPW;',
                '\t\tu.u_ar0[SP] = ap;',
                '\t\t(void) suword((caddr_t)ap, na-ne);',
                '\t\tnc = 0;']
STACK_ARM = ['\tif (load_result.unixproc) {',
             '\t\tif (load_result.dynlinker) {',
             '\t\t\tap = ucp - SA(nc + na*NBPW + 5*NBPW);',
             '\t\t\t(void) suword((caddr_t)ap, load_result.mach_header);',
             '\t\t\tu.u_ar0[SP] = ap - WINDOWSIZE;',
             '\t\t\tap += NBPW;',
             '\t\t} else {',
             '\t\t\tap = ucp - SA(nc + na*NBPW + 4*NBPW);',
             '\t\t\tu.u_ar0[SP] = ap - WINDOWSIZE;',
             '\t\t}',
             '\t\tucp = ap + na*NBPW + 3*NBPW;',
             '\t\t(void) suword((caddr_t)ap, na-ne);']
STACK_IF = ('#if\tsparc\t/* plan 887 (SPARC): the SPARC original rounds the argument area with SA(), puts SP a window save area '
            'below it and writes the dyld word inside the unixproc group */')
PC_FROM = 474                                          # 07 lines 474 .. 482 as anchors; 475 .. 482 go under #else
PC_ANCHOR = ['\t}',
             '\tif (load_result.dynlinker) {\t\t/* plan 291 (0x1055e3-0x105609) */',
             '\t\tint\tsp;',
             '',
             '\t\tsp = u.u_ar0[SP] - NBPW;',
             '\t\tu.u_ar0[SP] = sp;',
             '\t\t(void) suword((caddr_t)sp, load_result.mach_header);',
             '\t}',
             '\tu.u_ar0[PC] = load_result.entry_point;\t/* plan 291 */']
PC_ARM = ['\tu.u_ar0[PC] = load_result.entry_point;',
          '\tu.u_ar0[nPC] = load_result.entry_point + 4;']
PC_IF = '#if\tsparc\t/* plan 887 (SPARC): the SPARC original sets PC and nPC; the dyld word is written above */'
ELSE, ENDIF = '#else\t/* plan 887 (SPARC) */', '#endif\t/* plan 887 (SPARC) */'
TEXT0, TEXT_LEN, DATA_LEN = 0xf000b848, 3752, 477
ORIG_FUNCS = [('_execv', 40), ('_execve', 2852), ('_create_unix_stack', 92), ('_load_init_program', 444), ('_check_exec_access', 196),
              ('_load_return_to_errno', 128)]
LOCAL = [('_load_return_to_errno', 'SECT', '__text', 3624), ('_other_init.88', 'SECT', '__data', 392)]


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m5_sparc_kexec.py) ----
def edit(main_text):
    """e01: the 07 text with INC_GROUP after line 34, the STACK_ARM over 07 lines 443-447 and the PC_ARM over 07 lines 475-482
    (each under #if sparc, the 07 lines under #else). Returns (text, {07 line: new line})."""
    L = main_text.split('\n')
    assert len(L) == MAIN_LINES + 1 and L[-1] == '', 'lines'
    assert 'sparc' not in main_text and 'm68k' not in main_text and 'plan 88' not in main_text
    assert L[INC_LINE - 1] == INC_ANCHOR and L.count(INC_ANCHOR) == 1, 'include anchor'
    assert L[STACK_FROM - 1:STACK_FROM - 1 + len(STACK_ANCHOR)] == STACK_ANCHOR, 'stack anchor'
    assert L[PC_FROM - 1:PC_FROM - 1 + len(PC_ANCHOR)] == PC_ANCHOR, 'pc anchor'
    assert sum(l == STACK_ANCHOR[1] for l in L) == 1 and sum(l == PC_ANCHOR[-1] for l in L) == 1
    N = (L[:INC_LINE] + INC_GROUP + L[INC_LINE:STACK_FROM]
         + [STACK_IF] + STACK_ARM + [ELSE] + L[STACK_FROM:STACK_FROM + 5] + [ENDIF]
         + L[STACK_FROM + 5:PC_FROM] + [PC_IF] + PC_ARM + [ELSE] + L[PC_FROM:PC_FROM + 8] + [ENDIF] + L[PC_FROM + 8:])
    t = '\n'.join(N)
    assert len(N) == NEW_LINES + 1 and 'm68k' not in t
    assert [i for i, l in enumerate(N) if TAG in l] == [i for i, l in enumerate(N) if l.startswith('#if\tsparc') or l in (ELSE, ENDIF)]
    back, src = strip_arms(t, 'sparc', TAG)
    assert back == main_text
    return t, {k + 1: src[k] for k in range(len(src))}


def unedit(text):
    """inverse of edit: drop the #if sparc arms and the plan 887 marker lines."""
    t, _ = strip_arms(text, 'sparc', TAG)
    assert TAG not in t and 'sparc' not in t
    return t


def symbol_gate(ctrl, new):
    """external text names and binding as in the control; the non-external symbols exactly LOCAL; external data names and
    offsets, COMMON names and sizes, undefined names and binding as in the control; sections __text/__data only; no duplicate names."""
    def pick(s):
        return dict(text_ext=sorted(n for n, k, ss, e, v in s if k == 'SECT' and ss == '__text' and e),
                    local=sorted((n, k, ss, v) for n, k, ss, e, v in s if not e),
                    data_ext=sorted((n, v) for n, k, ss, e, v in s if k == 'SECT' and ss == '__data' and e),
                    common=sorted((n, e, v) for n, k, ss, e, v in s if k == 'COMMON'),
                    undefined=sorted((n, e) for n, k, ss, e, v in s if k == 'UNDF'),
                    other=sorted({(k, ss) for n, k, ss, e, v in s if k not in ('SECT', 'COMMON', 'UNDF') or (k == 'SECT' and ss not in ('__text', '__data'))}))
    R, C = pick(new), pick(ctrl)
    names = [n for n, *_ in new]
    R['ok'] = (R['text_ext'] == C['text_ext'] and R['local'] == sorted(LOCAL) and R['data_ext'] == C['data_ext'] and R['common'] == C['common']
               and R['undefined'] == C['undefined'] and not R['other'] and len(names) == len(set(names)))
    return R


# ---- file parts ----
def cmd_stage():
    assert not os.path.exists(STAGE)
    assert sha(MAIN) == MAIN_SHA
    bw = P.walk(BASE)
    assert bw[SRC] == MAIN_SHA
    shutil.copytree(BASE, STAGE, symlinks=False)
    p = os.path.join(STAGE, SRC)
    n, _ = edit(open(p, encoding='latin1').read())
    with open(p, 'w', encoding='latin1', newline='') as f:
        f.write(n)
    vw = P.walk(STAGE)
    assert set(vw) == set(bw) and sorted(k for k in vw if vw[k] != bw[k]) == [SRC]
    json.dump(dict(plan=887, base=BASE, stage=STAGE, changed={SRC: [bw[SRC], vw[SRC]]}), open(STAGE + '.manifest.json', 'w'), indent=1)
    print('stage', STAGE)


def cmd_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/' + OUT0
    u[u.index('-o') + 1] = 'stage/' + OUT
    p = os.path.join('08_build/runs/tools', RID + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 887: the kern_exec.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), OUT))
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
    d = open(p, 'rb').read()
    S = collections.OrderedDict()
    S['control_sha_ok'] = sha(CTRL) == CTRL_SHA_FULL
    S['main_sha_ok'] = sha(MAIN) == MAIN_SHA
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    S['output_manifest_ok'] = manifest_entry(rdir, 'stage/' + OUT) == (sha(p), os.path.getsize(p))
    S['tools_equal_to_control_run'] = open(os.path.join(rdir, 'tools.actual')).read() == open(CTRL_TOOLS).read()
    err = open(os.path.join(rdir, 'out', '_log', '00.err'), 'rb').read()
    S['stderr'] = err.decode('latin1')
    S['stderr_empty_as_control'] = err == b'' and open(CTRL_ERR, 'rb').read() == b''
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
    S['gates_ok'] = (S['control_sha_ok'] and S['main_sha_ok'] and S['image_sha_ok'] and S['output_manifest_ok'] and S['tools_equal_to_control_run']
                     and S['stderr_empty_as_control'] and S['symbols']['ok'] and len(S['symbols']['text_ext']) == 5 and len(S['symbols']['data_ext']) == 3
                     and len(S['symbols']['common']) == 14 and len(S['symbols']['undefined']) == 38)
    S['supported'] = (S['gates_ok'] and S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons']
                      and S['placements'].get('__TEXT,__text') == hex(TEXT0) and S['placements'].get('__DATA,__data') is not None
                      and S['sections'] == [['__TEXT', '__text', TEXT_LEN], ['__DATA', '__data', DATA_LEN]]
                      and S['function_sizes'] == [list(x) for x in ORIG_FUNCS])
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=887, run=RID, stage=dict(path=STAGE, manifest_sha256=sha(STAGE + '.manifest.json')),
                   main_file=[MAIN, sha(MAIN)], tag=TAG, include_group=INC_GROUP, stack_arm=STACK_ARM, pc_arm=PC_ARM,
                   objects=dict(probe=[p, sha(p)], control=[CTRL, sha(CTRL)]), control_stderr=[CTRL_ERR, sha(CTRL_ERR)],
                   image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_kexec.py', 'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py',
                                                                  'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only (m68k uses its own overlay, x86 the 07 main file); the control is not recompiled (same stage file, same '
                          'tools); STABS not judged; the text is written from the original bytes (D024): the use of SA() and WINDOWSIZE and the '
                          'statement order are not proven; byte agreement is not proof of the original source',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps({k: v for k, v in S.items() if k not in ('functions', 'symbols')}, indent=1))


ADOPT_RUN, ADOPT_STAGE, ADOPT_OUT = 'm3p888-cc', '08_build/runs/tools/m3p888-stage', 'V888__L2_208__kern_exec.o'
ADOPT_GATES = '08_build/artifacts/m3p888/gates/gates.json'
OVL_FILE = '07_kernel/v183.34/sparc/' + SRC
KEY = OUT0
PROBE_REC = '09_validation/reconstruction/m5-sparc-kexec-20261116.json'
DATA0 = 0xf010ae78                                     # plan 888: the __data place found by the plan 887 probe (record m5-sparc-kexec-20261116)
VMKERN_ADOPT = '09_validation/reconstruction/m5-sparc-vmkern-adopt-20261116.json'
KPROC_ADOPT = '09_validation/reconstruction/m5-sparc-kproc-adopt-20261116.json'
MCLOCK_ADOPT = '09_validation/reconstruction/m5-sparc-mclock-adopt-20261116.json'


def changes_888():
    """the recorded OBJECT_MATCH changes after plan 841, in order: plans 848 ... 880 and 886 (plans 882 and 884 add none)."""
    import m5_sparc_vmkern as VK
    return VK.changes_886() + [json.load(open(VMKERN_ADOPT))['summary']['object_match']['changed']]


def cmd_adopt_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/' + OUT0
    u[u.index('-o') + 1] = 'stage/' + ADOPT_OUT
    p = os.path.join('08_build/runs/tools', ADOPT_RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 888 (D220): the kern_exec.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), ADOPT_OUT))
    print(p)


def cmd_adopt_compare(out):
    import m5_sparc_minimon as MM
    import m5_sparc_specvn as SV
    import m5_sparc_nfsvn as N
    import m5_sparc_vfsbio as VB
    import m5_sparc_mclock as MC
    import m5_sparc_kproc as KP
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
    S['stderr_empty_as_plan887_run_and_control'] = (open(os.path.join(rdir, 'out', '_log', '00.err'), 'rb').read() == b''
                                                    == open(os.path.join(pdir, 'out', '_log', '00.err'), 'rb').read() == open(CTRL_ERR, 'rb').read())
    S['tools_equal_to_plan887_and_control_runs'] = (open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(pdir, 'tools.actual')).read()
                                                    == open(CTRL_TOOLS).read())
    S['file_identical_to_plan887_probe'] = sha(p) == sha(probe)
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    S['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    S['placements'] = {k: (hex(v) if v is not None else None) for k, v in c['placements'].items()}
    sm = json.load(open(ADOPT_STAGE + '.manifest.json'))
    S['stage_plan'] = sm['plan']
    S['stage_precheck'] = [x['check'] for x in sm['precheck'] if x['ok']]
    S['stage_precheck_ok'] = len(sm['precheck']) == 3 and all(x['ok'] for x in sm['precheck'])
    S['stage_origin'] = {e_[0]: e_[1] for e_ in sm['files']}[SRC]
    S['stage_replaced_count'] = sm['replaced'].count(SRC)
    G = json.load(open(ADOPT_GATES))
    S['gates_plan'] = G['plan']
    S['gates'] = {k: v['ok'] for k, v in G['gates'].items()}
    prov = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l.startswith(OVL_FILE + '\t')]
    S['provenance_ok'] = (len(prov) == 1 and len(prov[0]) == 7 and prov[0][1] == 'nextmach+derived' and sha(MAIN) in prov[0][2] and 'D220' in prov[0][2]
                          and prov[0][3] == 'mk-108.1/bsd/kern_exec.c:84 (execve)' and ('file SHA-256 ' + sha(OVL_FILE)) in prov[0][5])
    S['modifications_rows'] = sum(1 for l in open('07_kernel/MODIFICATIONS.md', encoding='utf-8') if ('`v183.34/sparc/' + SRC + '`') in l)
    v = N.apply_changes(MM.verdicts_now(), changes_888())
    zf = json.load(open(MM.ZEROFILL))
    cbi = KP.cbi_884(MC.cbi_882(VB.cbi_now(zf['summary']['code_bss_inferred'], MM.KEY, json.load(open(VB.NFSVN_REC))['summary'], N.KEY),
                                json.load(open(MCLOCK_ADOPT))['summary'], MC.KEY), json.load(open(KPROC_ADOPT))['summary'], KP.KEY)
    res = set(json.load(open(MM.L1RESOLVE))['summary']['l1_resolved_match'])
    before = MM.tally(v, cbi, res)
    assert v[KEY] == 'NOT_MATCH' and KEY not in cbi and KEY not in res
    v2 = dict(v)
    v2[KEY] = S['l1']['verdict']
    after = MM.tally(v2, cbi, res)
    S['object_match'] = dict(before=before, after=after, changed={KEY: ['NOT_MATCH', S['l1']['verdict']]})
    S['expected'] = (S['output_manifest_ok'] and S['stderr_empty_as_plan887_run_and_control'] and S['tools_equal_to_plan887_and_control_runs']
                     and S['file_identical_to_plan887_probe'] and S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons']
                     and S['placements'] == {'__TEXT,__text': hex(TEXT0), '__DATA,__data': hex(DATA0)}
                     and S['stage_plan'] == 888 and S['stage_precheck_ok'] and S['stage_origin'] == OVL_FILE and S['stage_replaced_count'] == 1
                     and S['gates_plan'] == 888 and sorted(S['gates']) == sorted(SV.GATE_NAMES + ['sparc848', 'sparc850', 'sparc853', 'sparc855', 'sparc857', 'sparc859',
                                                                                                'sparc861', 'sparc863', 'sparc865', 'sparc867', 'sparc870', 'sparc872',
                                                                                                'sparc874', 'sparc876', 'sparc880', 'sparc882', 'sparc884', 'sparc886'])
                     and all(S['gates'].values()) and S['provenance_ok'] and S['modifications_rows'] == 1
                     and before == dict(OBJECT_MATCH=181, CODE_BSS_INFERRED=25, L1_RESOLVED_MATCH=2, remaining=13, total=221)
                     and after == dict(OBJECT_MATCH=182, CODE_BSS_INFERRED=25, L1_RESOLVED_MATCH=2, remaining=12, total=221))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=888, decision='D220', run=ADOPT_RUN, stage=dict(path=ADOPT_STAGE, manifest_sha256=sha(ADOPT_STAGE + '.manifest.json')),
                   overlay={OVL_FILE: sha(OVL_FILE)}, main_file={MAIN: sha(MAIN)},
                   objects=dict(adopted=[p, sha(p)], plan887_probe=[probe, sha(probe)]), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   gates=G, inputs={x: sha(x) for x in (MM.ADOPT815, MM.DSORT_ADOPT, MM.ZEROFILL, MM.L1RESOLVE, N.SPECVN, N.XDRMEM,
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
                                                       '09_validation/reconstruction/m5-sparc-vmres-adopt-20261115.json',
                                                       '09_validation/reconstruction/m5-sparc-xdrmbuf-adopt-20261115.json', MCLOCK_ADOPT, KPROC_ADOPT,
                                                       VMKERN_ADOPT, VB.NFSVN_REC, PROBE_REC)},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_kexec.py', 'stage_sparc.py', 'm5_sparc_vmkern.py', 'm5_sparc_kproc.py', 'm5_sparc_mclock.py',
                                                                  'm5_sparc_xdrmbuf.py', 'm5_sparc_vmres.py', 'm5_sparc_vfsdnlc.py', 'm5_sparc_kclock.py',
                                                                  'm5_sparc_initmain.py', 'm5_sparc_tcpin.py', 'm5_sparc_ufsvfsops.py', 'm5_sparc_ufsalloc.py',
                                                                  'm5_sparc_ufsinode.py', 'm5_sparc_ufsdir.py', 'm5_sparc_ufsvn.py', 'm5_sparc_vfsbio.py',
                                                                  'm5_sparc_nfsvn.py', 'm5_sparc_minimon.py', 'm5_sparc_specvn.py', 'm5_sparc_dsort.py',
                                                                  'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py')},
                   limits='SPARC only (m68k uses its plan 444/445 overlay, x86 the 07 main file); STABS not judged; the SPARC user stack text is written '
                          'from the original bytes (D024): the use of SA() and WINDOWSIZE and the statement order are not proven; byte agreement is not '
                          'proof of the original source; m68k and x86 not compiled, their stages are shown unchanged by the gates',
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
