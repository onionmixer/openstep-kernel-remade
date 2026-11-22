#!/usr/bin/env python3
"""m5_sparc_vnpager.py -- plan 892 (M5-SPARC-75): SPARC probe of vm/vnode_pager.c (the 183.34 common overlay) where
vnode_pager_truncate has no swapfs_enabled test (the SPARC original has no swapfs symbol or object) under #if sparc: s01.
The probe leaves 07 and the common overlay unchanged; SPARC only.
  python3 10_tools/reconstruction/m5_sparc_vnpager.py stage          (08_build/runs/tools/m5p892-stage)
  python3 10_tools/reconstruction/m5_sparc_vnpager.py cmd            (08_build/runs/tools/m5p892-sparc-1.cmd)
  python3 10_tools/reconstruction/m5_sparc_vnpager.py compare RECORD.json
Plan 893 (D221): the s01 text is in 07_kernel/v183.34/sparc/src/vm/vnode_pager.c (markers plan 893 (SPARC); shadows the common
file); run m3p893-cc compiles it once from m3p893-stage; the __bss is placed by the plan 825 method (zerofill_sparc.analyse) with
an overlap check against the 25 earlier candidates, and counted CODE+BSS_INFERRED.
  python3 10_tools/reconstruction/m5_sparc_vnpager.py adopt-cmd | adopt-compare RECORD.json
"""
import sys, os, json, shutil, hashlib, collections, re

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
from m5_sparc_vmkern import strip_arms, obj_symbols

BASE = '08_build/runs/tools/m3p888-stage'
STAGE = '08_build/runs/tools/m5p892-stage'
SRC = 'src/vm/vnode_pager.c'
COMMON = '07_kernel/v183.34/common/' + SRC
COMMON_SHA = 'f803f98cedaccda0c24e49e1a4ef9a89ca80181f770d0198e10c37e515e80292'
MAIN = '07_kernel/' + SRC
OUT0 = 'V815__L2_343__vnode_pager.o'
CTRL = '08_build/runs/m3p832-cc/out/V832__L2_343__vnode_pager.o'
CTRL_SHA_FULL = '879a479788cd118d6c022ee68edc89bc0b68b6809f7e464728d9207406d3fc5a'
CTRL_TOOLS = '08_build/runs/m3p832-cc/tools.actual'
CTRL_ERR = '08_build/runs/m3p832-cc/out/_log/420.err'
RID, OUT = 'm5p892-sparc-1', 'P892__L2_343__vnode_pager.o'
COMMON_LINES, NEW_LINES = 1329, 1333
TAG = 'plan 892 (SPARC)'
ANCHOR_LINE = 1123
ANCHOR = '\tif (mapEntry.offset < pf->pf_hipage || swapfs_enabled)'
EXTERN_LINE, EXTERN = 163, 'extern int\tswapfs_enabled;\t\t/* plan 242 */'
ARCH_LINE, ARCH = 1188, '#if\t!m68k && !sparc\t/* plan 832 (183.34) */'
GROUP = ['#if\tsparc\t/* plan 892 (SPARC): the SPARC original has no swapfs_enabled test (no swapfs symbol or object in the SPARC original) */',
         '\tif (mapEntry.offset < pf->pf_hipage)', '#else\t/* plan 892 (SPARC) */', ANCHOR, '#endif\t/* plan 892 (SPARC) */']
WARN_LINES = [497, 513, 524, 542, 893, 1010, 1221, 1224, 1231]
GONE_UNDEF = ['_swapfs_enabled']
TEXT0, TEXT_LEN, DATA_LEN, BSS_LEN = 0xf008ac28, 5888, 239, 140
ORIG_FUNCS = [('_vnode_pager_vput', 76), ('_vnode_pager_vget', 80), ('_vnode_pager_allocpage', 332), ('_vnode_pager_findpage', 156),
              ('_vnode_pager_deallocpage', 176), ('_pagerfile_pager_create', 332), ('_pagerfile_lookup', 144), ('_pagerfile_bmap', 920),
              ('_vnode_pager_create', 108), ('_vnode_pager_setup', 192), ('_vnode_pagein', 212), ('_vnode_pageout', 340), ('_vnode_has_page', 100),
              ('_vnode_pager_file_init', 584), ('_vnode_pager_shutdown', 128), ('_mach_swapon', 372), ('_vswap_allocate', 216), ('_vnode_alloc', 48),
              ('_vnode_pager_truncate', 328), ('_visit_file', 180), ('_vnode_dealloc', 504), ('_vnode_uncache', 280), ('_vnode_pager_init', 80)]
LOCAL = [('_vnode_pager_deallocpage', 'SECT', '__text', 644), ('_pagerfile_lookup', 'SECT', '__text', 1152), ('_pagerfile_bmap', 'SECT', '__text', 1296),
         ('_visit_file', 'SECT', '__text', 4844), ('_seen_files_max', 'SECT', '__data', 0), ('_pager_files', 'SECT', '__bss', 0),
         ('_pager_file_count', 'SECT', '__bss', 8), ('_pager_file_list', 'SECT', '__bss', 12), ('_seen_files', 'SECT', '__bss', 76)]
BSS_ONLY = ['__DATA,__bss: unverified']


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m5_sparc_vnpager.py) ----
def edit(common_text):
    """s01: the common overlay text with line 1123 under #else of an #if sparc arm without the swapfs_enabled test.
    Returns (text, {common line: new line})."""
    assert hashlib.sha256(common_text.encode('latin1')).hexdigest() == COMMON_SHA, 'pinned common overlay'
    L = common_text.split('\n')
    assert len(L) == COMMON_LINES + 1 and L[-1] == '', 'lines'
    assert L[ANCHOR_LINE - 1] == ANCHOR and L.count(ANCHOR) == 1 and L[EXTERN_LINE - 1] == EXTERN, 'anchors'
    assert [i + 1 for i, l in enumerate(L) if 'sparc' in l or 'm68k' in l] == [ARCH_LINE] and L[ARCH_LINE - 1] == ARCH, 'arch words'
    assert 'plan 88' not in common_text and [i + 1 for i, l in enumerate(L) if 'swapfs' in l] == [EXTERN_LINE, ANCHOR_LINE]
    N = L[:ANCHOR_LINE - 1] + GROUP + L[ANCHOR_LINE:]
    t = '\n'.join(N)
    assert len(N) == NEW_LINES + 1 and [i + 1 for i, l in enumerate(N) if TAG in l] == [1123, 1125, 1127]
    back, src = strip_arms(t, 'sparc', TAG)
    assert back == common_text
    return t, {k + 1: src[k] for k in range(len(src))}


def unedit(text):
    t, _ = strip_arms(text, 'sparc', TAG)
    assert TAG not in t and [l for l in t.split('\n') if 'sparc' in l] == [ARCH]
    return t


def expected_stderr(ctrl_err, lmap):
    s = ctrl_err.decode('latin1')
    found = [int(x) for x in re.findall(r'vnode_pager\.c:(\d+):', s)]
    assert found == WARN_LINES and s.count('warning:') == 9 and 'error' not in s, found
    return re.sub(r'vnode_pager\.c:(\d+):', lambda m: 'vnode_pager.c:%d:' % lmap[int(m.group(1))], s).encode('latin1')


def symbol_gate(ctrl, new):
    """external text names and binding as in the control; the non-external symbols exactly LOCAL (name, kind, section,
    section offset); no external data symbol; COMMON names, binding and sizes as in the control; undefined = the control's
    without GONE_UNDEF; exactly the sections __text, __data and __bss; no duplicate names."""
    def pick(s):
        return dict(text_ext=sorted(n for n, k, ss, e, v in s if k == 'SECT' and ss == '__text' and e),
                    local=sorted((n, k, ss, v) for n, k, ss, e, v in s if not e),
                    data_ext=sorted((n, v) for n, k, ss, e, v in s if k == 'SECT' and ss in ('__data', '__bss') and e),
                    common=sorted((n, e, v) for n, k, ss, e, v in s if k == 'COMMON'),
                    undefined=sorted((n, e) for n, k, ss, e, v in s if k == 'UNDF'),
                    other=sorted({(k, ss) for n, k, ss, e, v in s if k not in ('SECT', 'COMMON', 'UNDF') or (k == 'SECT' and ss not in ('__text', '__data', '__bss'))}))
    R, C = pick(new), pick(ctrl)
    names = [n for n, *_ in new]
    R['ok'] = (R['text_ext'] == C['text_ext'] and R['local'] == sorted(LOCAL) and R['data_ext'] == [] and C['data_ext'] == []
               and R['common'] == C['common'] and all(g in [x[0] for x in C['undefined']] for g in GONE_UNDEF)
               and R['undefined'] == sorted(x for x in C['undefined'] if x[0] not in GONE_UNDEF) and not R['other'] and len(names) == len(set(names)))
    return R


def manifest_entry(rdir, rel):
    hits = []
    with open(os.path.join(rdir, 'output.manifest')) as f:
        for l in f.read().split('\n'):
            x = l.split()
            if len(x) == 3 and x[2] == rel:
                hits.append((x[0], int(x[1])))
    assert len(hits) <= 1, ('duplicate manifest entries', rel)
    return hits[0] if hits else None


def judge(gates_ok, l1, placements, sections, function_sizes, functions):
    """plan 892.2: text_data_supported / bss_only_unverified / supported."""
    td = (gates_ok and l1['reasons'] in ([], BSS_ONLY) and placements.get('__TEXT,__text') == hex(TEXT0) and placements.get('__DATA,__data') is not None
          and sections == [['__TEXT', '__text', TEXT_LEN], ['__DATA', '__data', DATA_LEN], ['__DATA', '__bss', BSS_LEN]]
          and function_sizes == [list(x) for x in ORIG_FUNCS] and all(not f['bytes'] and not f['refs_differ'] for f in functions))
    return dict(text_data_supported=td, bss_only_unverified=td and l1['reasons'] == BSS_ONLY,
                supported=td and l1['verdict'] == 'OBJECT_MATCH' and not l1['reasons'])


# ---- file parts ----
def cmd_stage():
    assert not os.path.exists(STAGE)
    bw = P.walk(BASE)
    assert bw[SRC] == COMMON_SHA
    shutil.copytree(BASE, STAGE, symlinks=False)
    p = os.path.join(STAGE, SRC)
    n, _ = edit(open(p, encoding='latin1').read())
    with open(p, 'w', encoding='latin1', newline='') as f:
        f.write(n)
    vw = P.walk(STAGE)
    assert set(vw) == set(bw) and sorted(k for k in vw if vw[k] != bw[k]) == [SRC]
    json.dump(dict(plan=892, base=BASE, stage=STAGE, common_overlay=[COMMON, sha(COMMON)], changed={SRC: [bw[SRC], vw[SRC]]}),
              open(STAGE + '.manifest.json', 'w'), indent=1)
    print('stage', STAGE)


def cmd_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/' + OUT0
    u[u.index('-o') + 1] = 'stage/' + OUT
    p = os.path.join('08_build/runs/tools', RID + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 892: the vnode_pager.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), OUT))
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
    _, lmap = edit(open(COMMON, encoding='latin1').read())
    S = collections.OrderedDict()
    S['control_sha_ok'] = sha(CTRL) == CTRL_SHA_FULL
    S['common_sha_ok'] = sha(COMMON) == COMMON_SHA
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    S['output_manifest_ok'] = manifest_entry(rdir, 'stage/' + OUT) == (sha(p), os.path.getsize(p))
    S['tools_equal_to_control_run'] = open(os.path.join(rdir, 'tools.actual')).read() == open(CTRL_TOOLS).read()
    err = open(os.path.join(rdir, 'out', '_log', '00.err'), 'rb').read()
    S['stderr'] = err.decode('latin1')
    S['stderr_as_expected'] = err == expected_stderr(open(CTRL_ERR, 'rb').read(), lmap)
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
    S['gates_ok'] = (S['control_sha_ok'] and S['common_sha_ok'] and S['image_sha_ok'] and S['output_manifest_ok'] and S['tools_equal_to_control_run']
                     and S['stderr_as_expected'] and S['symbols']['ok'] and len(S['symbols']['text_ext']) == 19 and len(S['symbols']['common']) == 16
                     and len(S['symbols']['undefined']) == 32)
    S.update(judge(S['gates_ok'], S['l1'], S['placements'], S['sections'], S['function_sizes'], S['functions']))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=892, run=RID, stage=dict(path=STAGE, manifest_sha256=sha(STAGE + '.manifest.json')),
                   common_overlay=[COMMON, sha(COMMON)], main_file=[MAIN, sha(MAIN)], tag=TAG, group=GROUP,
                   command=[os.path.join('08_build/runs/tools', RID + '.cmd'), sha(os.path.join('08_build/runs/tools', RID + '.cmd'))],
                   objects=dict(probe=[p, sha(p)], control=[CTRL, sha(CTRL)]), control_stderr=[CTRL_ERR, sha(CTRL_ERR)],
                   image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_vnpager.py', 'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py',
                                                                  'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only (m68k uses the common overlay with the swapfs test, x86 the 07 main file); the control is not recompiled (same '
                          'stage file, same tools); STABS not judged; the #if sparc arm is inferred from the bytes and the absence of swapfs in the '
                          'SPARC original; __bss placement is not judged here; byte agreement is not proof of the original source',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps({k: v for k, v in S.items() if k not in ('functions', 'symbols')}, indent=1))


# ---- plan 893 ----
ADOPT_RUN, ADOPT_STAGE, ADOPT_OUT = 'm3p893-cc', '08_build/runs/tools/m3p893-stage', 'V893__L2_343__vnode_pager.o'
ADOPT_GATES = '08_build/artifacts/m3p893/gates/gates.json'
OVL_FILE = '07_kernel/v183.34/sparc/' + SRC
KEY = OUT0
PROBE_REC = '09_validation/reconstruction/m5-sparc-vnpager-20261116.json'
KEXEC_ADOPT = '09_validation/reconstruction/m5-sparc-kexec-adopt-20261116.json'
MCLOCK_ADOPT = '09_validation/reconstruction/m5-sparc-mclock-adopt-20261116.json'
KPROC_ADOPT = '09_validation/reconstruction/m5-sparc-kproc-adopt-20261116.json'
DATA0, BSS0 = 0xf0111ea8, 0xf0130f64                    # plan 893: the places found by the plan 892 probe (record m5-sparc-vnpager-20261116)


def changes_893():
    """the recorded OBJECT_MATCH changes after plan 841, in order: plans 848 ... 880, 886 and 888 (882, 884 add none)."""
    import m5_sparc_kexec as KE
    return KE.changes_888() + [json.load(open(KEXEC_ADOPT))['summary']['object_match']['changed']]


def cbi_893(cbi_884_set, vnpager_summary, vnpager_key):
    """plan 893: the CODE+BSS_INFERRED set after plan 893: the plan 884 set and vnode_pager when the plan 893 record classifies it
    so (and its L1 verdict stays NOT_MATCH)."""
    assert vnpager_key not in cbi_884_set
    if vnpager_summary['classification'] != 'CODE+BSS_INFERRED':
        return set(cbi_884_set)
    assert vnpager_summary['l1']['verdict'] == 'NOT_MATCH'
    return set(cbi_884_set) | {vnpager_key}


def bss_classify(l1_bss_only, checks, problems, overlap, negative_detected, records):
    """plan 893.2: the plan 825 checks plus no_candidate_overlap (analyse() fixes no_known_overlap to true), then split_single /
    conclude; CODE+BSS_INFERRED for a reference-inferred conclusion."""
    import zerofill_sparc as Z
    ch = collections.OrderedDict(checks)
    ch['no_candidate_overlap'] = overlap == []
    ok = bool(l1_bss_only and all(ch.values()) and not problems)
    single = Z.split_single(ok, negative_detected, records)
    concl = Z.conclude(ok, negative_detected, single)
    return dict(checks=ch, checks_ok=ok, split_single=single, conclusion=concl,
                classification='CODE+BSS_INFERRED' if concl in ('reference-inferred', 'reference-inferred-single') else None)


def cmd_adopt_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/' + OUT0
    u[u.index('-o') + 1] = 'stage/' + ADOPT_OUT
    p = os.path.join('08_build/runs/tools', ADOPT_RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 893 (D221): the vnode_pager.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), ADOPT_OUT))
    print(p)


def cmd_adopt_compare(out):
    import zerofill_sparc as Z
    import m5_sparc_minimon as MM
    import m5_sparc_specvn as SV
    import m5_sparc_nfsvn as N
    import m5_sparc_vfsbio as VB
    import m5_sparc_probe2 as Q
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
    _, lmap = edit(open(COMMON, encoding='latin1').read())
    err = open(os.path.join(rdir, 'out', '_log', '00.err'), 'rb').read()
    S['stderr_equal_to_plan892_run'] = err == open(os.path.join(pdir, 'out', '_log', '00.err'), 'rb').read() == expected_stderr(open(CTRL_ERR, 'rb').read(), lmap)
    S['tools_equal_to_plan892_and_control_runs'] = (open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(pdir, 'tools.actual')).read()
                                                    == open(CTRL_TOOLS).read())
    S['file_identical_to_plan892_probe'] = sha(p) == sha(probe)
    S['l1'] = Q.l1(O, p)
    S['l1_bss_only'] = S['l1']['reasons'] == BSS_ONLY and all(f[1] != 'DIFF' for f in S['l1']['not_match_functions'])
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    S['placements'] = {k: (hex(v) if v is not None else None) for k, v in c['placements'].items()}
    sm = json.load(open(ADOPT_STAGE + '.manifest.json'))
    S['stage_plan'] = sm['plan']
    S['stage_precheck'] = [x['check'] for x in sm['precheck'] if x['ok']]
    S['stage_precheck_ok'] = len(sm['precheck']) == 3 and all(x['ok'] for x in sm['precheck'])
    S['stage_origin'] = {e_[0]: e_[1] for e_ in sm['files']}[SRC]
    S['stage_replaced_count'] = sm['replaced'].count(SRC)         # common first, then the SPARC overlay (D068)
    G = json.load(open(ADOPT_GATES))
    S['gates_plan'] = G['plan']
    S['gates'] = {k: v['ok'] for k, v in G['gates'].items()}
    prov = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l.startswith(OVL_FILE + '\t')]
    S['provenance_ok'] = (len(prov) == 1 and len(prov[0]) == 7 and prov[0][1] == 'nextmach+derived' and sha(COMMON) in prov[0][2] and sha(MAIN) in prov[0][2]
                          and 'D221' in prov[0][2] and prov[0][3].startswith('mk-108.1/vm/vnode_pager.c:329-356') and ('file SHA-256 ' + sha(OVL_FILE)) in prov[0][5])
    S['modifications_rows'] = sum(1 for l in open('07_kernel/MODIFICATIONS.md', encoding='utf-8') if ('`v183.34/sparc/' + SRC + '`') in l)
    # bss: the plan 825 analysis of this one object, then the overlap with the 25 earlier candidates
    zr = Z.analyse(O, KEY, p)
    zf = json.load(open(MM.ZEROFILL))
    mrec = json.load(open(MC.MINIMON_ADOPT))['summary']
    nrec = json.load(open(VB.NFSVN_REC))['summary']
    crec = json.load(open(MCLOCK_ADOPT))['summary']
    krec = json.load(open(KPROC_ADOPT))['summary']
    assert crec['classification'] == krec['classification'] == 'CODE+BSS_INFERRED'
    others = (MC.bss_candidates(zf['objects'], mrec, MM.KEY, nrec, N.KEY) + [tuple(int(x, 16) for x in crec['bss']['candidate']) + (MC.KEY,)]
              + [tuple(int(x, 16) for x in krec['bss']['candidate']) + (KP.KEY,)])
    cbi = KP.cbi_884(MC.cbi_882(VB.cbi_now(zf['summary']['code_bss_inferred'], MM.KEY, nrec, N.KEY), crec, MC.KEY), krec, KP.KEY)
    keys = [x[2] for x in others]
    assert len(others) == 25 and len(set(keys)) == 25 and set(keys) == cbi and KEY not in keys
    over = MM.overlaps(zr['candidate'], others) if 'candidate' in zr else None
    bc = bss_classify(S['l1_bss_only'], zr['checks'], zr['problems'], over, zr['negative_check']['detected'], zr['records'])
    S['bss'] = dict(candidate=[hex(x) for x in zr.get('candidate', [])], references=zr['references'], kinds=zr['kinds'], checks=dict(bc['checks']),
                    overlapping=over, neighbours=[[hex(lo), hex(hi), n] for lo, hi, n in sorted(others)
                                                  if 'candidate' in zr and (hi == zr['candidate'][0] or lo == zr['candidate'][1])],
                    negative_check=zr['negative_check'], checks_ok=bc['checks_ok'], split_single=bc['split_single'], conclusion=bc['conclusion'])
    S['classification'] = bc['classification']
    # tally
    v = N.apply_changes(MM.verdicts_now(), changes_893())
    res = set(json.load(open(MM.L1RESOLVE))['summary']['l1_resolved_match'])
    before = MM.tally(v, cbi, res)
    assert v[KEY] == 'NOT_MATCH' and KEY not in cbi and KEY not in res
    v2 = dict(v)
    v2[KEY] = S['l1']['verdict']
    after = MM.tally(v2, cbi_893(cbi, S, KEY), res)
    S['tally'] = dict(before=before, after=after, verdict=S['l1']['verdict'], classification=S['classification'])
    S['expected'] = (S['output_manifest_ok'] and S['stderr_equal_to_plan892_run'] and S['tools_equal_to_plan892_and_control_runs']
                     and S['file_identical_to_plan892_probe'] and S['l1']['verdict'] == 'NOT_MATCH' and S['l1_bss_only']
                     and S['placements'] == {'__TEXT,__text': hex(TEXT0), '__DATA,__data': hex(DATA0), '__DATA,__bss': hex(BSS0)}
                     and S['stage_plan'] == 893 and S['stage_precheck_ok'] and S['stage_origin'] == OVL_FILE and S['stage_replaced_count'] == 2
                     and S['gates_plan'] == 893 and sorted(S['gates']) == sorted(SV.GATE_NAMES + ['sparc848', 'sparc850', 'sparc853', 'sparc855', 'sparc857', 'sparc859',
                                                                                                'sparc861', 'sparc863', 'sparc865', 'sparc867', 'sparc870', 'sparc872',
                                                                                                'sparc874', 'sparc876', 'sparc880', 'sparc882', 'sparc884', 'sparc886', 'sparc888'])
                     and all(S['gates'].values()) and S['provenance_ok'] and S['modifications_rows'] == 1
                     and S['bss']['conclusion'] == 'reference-inferred' and not S['bss']['split_single'] and S['bss']['negative_check']['detected']
                     and S['bss']['candidate'] == ['0xf0130f64', '0xf0130ff0'] and S['bss']['overlapping'] == [] and S['bss']['checks_ok']
                     and S['classification'] == 'CODE+BSS_INFERRED'
                     and before == dict(OBJECT_MATCH=182, CODE_BSS_INFERRED=25, L1_RESOLVED_MATCH=2, remaining=12, total=221)
                     and after == dict(OBJECT_MATCH=182, CODE_BSS_INFERRED=26, L1_RESOLVED_MATCH=2, remaining=11, total=221))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=893, decision='D221', run=ADOPT_RUN, stage=dict(path=ADOPT_STAGE, manifest_sha256=sha(ADOPT_STAGE + '.manifest.json')),
                   overlay={OVL_FILE: sha(OVL_FILE)}, common_overlay={COMMON: sha(COMMON)}, main_file={MAIN: sha(MAIN)},
                   objects=dict(adopted=[p, sha(p)], plan892_probe=[probe, sha(probe)]), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   gates=G, bss_records=zr['records'], bss_others=[[hex(lo), hex(hi), n] for lo, hi, n in sorted(others)],
                   inputs={x: sha(x) for x in (MM.ADOPT815, MM.DSORT_ADOPT, MM.ZEROFILL, MM.L1RESOLVE, N.SPECVN, N.XDRMEM, MC.MINIMON_ADOPT, MCLOCK_ADOPT, KPROC_ADOPT,
                                                KEXEC_ADOPT, '09_validation/reconstruction/m5-sparc-vmkern-adopt-20261116.json',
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
                                                '09_validation/reconstruction/m5-sparc-vmres-adopt-20261115.json', MC.XDRMBUF_ADOPT, VB.NFSVN_REC, PROBE_REC)},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_vnpager.py', 'stage_sparc.py', 'zerofill_sparc.py', 'm5_sparc_kexec.py', 'm5_sparc_vmkern.py',
                                                                  'm5_sparc_kproc.py', 'm5_sparc_mclock.py', 'm5_sparc_xdrmbuf.py', 'm5_sparc_vmres.py', 'm5_sparc_vfsdnlc.py',
                                                                  'm5_sparc_kclock.py', 'm5_sparc_initmain.py', 'm5_sparc_tcpin.py', 'm5_sparc_ufsvfsops.py', 'm5_sparc_ufsalloc.py',
                                                                  'm5_sparc_ufsinode.py', 'm5_sparc_ufsdir.py', 'm5_sparc_ufsvn.py', 'm5_sparc_vfsbio.py', 'm5_sparc_nfsvn.py',
                                                                  'm5_sparc_minimon.py', 'm5_sparc_specvn.py', 'm5_sparc_dsort.py', 'm5_sparc_probe.py', 'm5_sparc_probe2.py',
                                                                  'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py')},
                   limits='SPARC only (m68k uses the common overlay with the swapfs test, x86 the 07 main file); STABS not judged; the #if sparc arm '
                          'is inferred from the bytes and the absence of swapfs in the SPARC original; the __bss place is inferred from references '
                          '(plan 825 method), not read from a symbol; m68k and x86 not compiled, their stages are shown unchanged by the gates',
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
