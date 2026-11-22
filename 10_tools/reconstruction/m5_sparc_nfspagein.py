#!/usr/bin/env python3
"""m5_sparc_nfspagein.py -- plan 851 (M5-SPARC-34): SPARC probe of nfs_pagein (bsd/nfs/nfs_vnodeops.c) without the
breadDirect direct-read branch and the incore() call (lines 2227-2284 of the 07 file reduced to the buffer-cache body),
as the SPARC original has it; n02 keeps the empty incore block (negative control); n03 adds the _rwvp comparison order
of line 486.  The probe (plan 851) leaves 07 unchanged; SPARC only.  Plan 853 (D203): the n03 text is in
07_kernel/v183.34/sparc/src/bsd/nfs/nfs_vnodeops.c (markers plan 853 (SPARC); m5_sparc_nfsvn.py).

  python3 10_tools/reconstruction/m5_sparc_nfspagein.py stage          (08_build/runs/tools/m5p851-nNN)
  python3 10_tools/reconstruction/m5_sparc_nfspagein.py cmd            (08_build/runs/tools/m5p851-sparc-nNN.cmd)
  python3 10_tools/reconstruction/m5_sparc_nfspagein.py compare RECORD.json
"""
import sys, os, json, shutil, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_probe2 as Q

BASE = '08_build/runs/tools/m3p850-stage'
SRC = 'src/bsd/nfs/nfs_vnodeops.c'
OUT0 = 'V815__L2_357__nfs_vnodeops.o'
CTRL = '08_build/runs/m3p832-cc/out/V832__L2_357__nfs_vnodeops.o'
CTRL_ERR = '08_build/runs/m3p815-cc/out/_log/436.err'
M = '\t/* plan 851 (SPARC) */'
HEAD = '\t\tif (size == page_size && p_offset == 0 && on == 0) {'
ELSE = '\t\t} else {\t\t\t/* read through buffer cache */'
INCORE = '\t\t\tif (incore(mapped_vp,mapped_bn)) {'
LASTR = '\t\t\tif ((rp->r_lastr + 1) == lbn) {'
BRELSE = '\t\t\tbrelse(bp);'
RW_OLD = '\t\t\t\tif (vp->vm_info->vnode_size < rp->r_size)'
RW_NEW = '\t\t\t\tif (rp->r_size > vp->vm_info->vnode_size)' + M
VARIANTS = collections.OrderedDict([('n01', 'buffer-cache branch only, no incore'), ('n02', 'n01 with the empty incore block (negative control)'),
                                    ('n03', 'n01 and the _rwvp comparison order rp->r_size > vnode_size')])
TEXT0, TEXT_LEN, DATA0 = 0xf003ed9c, 10496, 0xf010d5c8


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def dedent(lines):
    return [l[1:] if l.startswith('\t') else l for l in lines]


def edit(text, vid):
    """lines 2227-2284 (1-based) of the 07 file replaced by the buffer-cache body, one level less indented (n02: with the
    incore block of lines 2258-2262 in front); n03 also line 486.  Every anchor is checked."""
    L = text.split('\n')
    assert (L[2226], L[2255], L[2257], L[2262], L[2282], L[2283]) == (HEAD, ELSE, INCORE, LASTR, BRELSE, '\t\t}'), 'anchors'
    assert L[2225] == '\t\terror = 0;' and L.count(HEAD) == 1 and L.count(ELSE) == 1 and L.count(INCORE) == 1
    body = dedent(L[2262:2283])                               # lines 2263-2283
    inc = dedent(L[2257:2262]) if vid == 'n02' else []        # lines 2258-2262
    new = ['\t\t/* plan 851 (SPARC): the buffer-cache read only, no breadDirect branch */'] + inc + body
    out = L[:2226] + new + L[2284:]
    if vid == 'n03':
        assert L[485] == RW_OLD and L.count(RW_OLD) == 1, L[485]
        out[485] = RW_NEW
    return '\n'.join(out)


def stage_dir(vid):
    return '08_build/runs/tools/m5p851-%s' % vid


def rid(vid):
    return 'm5p851-sparc-%s' % vid


def outname(vid):
    return 'P851_%s__%s' % (vid, OUT0)


def cmd_stage():
    bw = P.walk(BASE)
    assert bw[SRC] == sha('07_kernel/' + SRC)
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
    json.dump(dict(plan=851, base=BASE, variants=man), open('08_build/runs/tools/m5p851-stage.manifest.json', 'w'), indent=1)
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
            f.write('# plan 851: SPARC %s (%s); the nfs_vnodeops.c line of %s with only -o changed\n%s\nEXPECT %s\n'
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
    res = collections.OrderedDict()
    for vid, name in VARIANTS.items():
        rdir = run_ok(vid)
        p = os.path.join(rdir, 'out', outname(vid))
        ob = macho_obj.parse(open(p, 'rb').read())
        sec = {s['sectname']: s['size'] for s in ob['sections']}
        l1 = Q.l1(O, p)
        pl = O.mod.placements_from_image(O.img, p)
        fr = P.func_report(O, p, None)
        r = collections.OrderedDict(variant=name, object=p, sha256=sha(p), stderr_equal_to_control=open(os.path.join(rdir, 'out', '_log', '00.err'), 'rb').read() == open(CTRL_ERR, 'rb').read(),
                                    tools_equal_to_control=open(os.path.join(rdir, 'tools.actual')).read() == open('08_build/runs/m3p815-cc/tools.actual').read(),
                                    sections=sec, placement={k: hex(v) for k, v in pl.items()}, l1=l1,
                                    functions={n: dict(status=v['status'], bytes=v['byte_differences'], refs=v['refs_differ']) for n, v in fr.items()})
        dsec = [s for s in l1['reasons'] if s.startswith('__DATA,__data')]
        r['pagein_same'] = (sec.get('__text') == TEXT_LEN and pl.get('__TEXT,__text') == TEXT0 and
                            not [f for f in l1['not_match_functions'] if f[0] == ['_nfs_pagein']] and not dsec)
        r['other_not_match'] = [f for f in l1['not_match_functions'] if f[0] != ['_nfs_pagein']]
        r['object_match'] = l1['verdict'] == 'OBJECT_MATCH' and not l1['reasons']
        r['text_data_ok'] = l1['reasons'] == ['__DATA,__bss: unverified'] and all(f[1] != 'DIFF' for f in l1['not_match_functions'])
        r['supported'] = r['stderr_equal_to_control'] and (r['pagein_same'] if vid != 'n03' else
                                                           (r['pagein_same'] and (r['object_match'] or r['text_data_ok'])))
        res[vid] = r
    S = collections.OrderedDict((vid, dict(supported=r['supported'], pagein_same=r['pagein_same'], l1=r['l1']['verdict'], reasons=r['l1']['reasons'],
                                           sections=r['sections'], placement=r['placement'], other_not_match=r['other_not_match'],
                                           object_match=r['object_match'], text_data_ok=r['text_data_ok'],
                                           stderr_equal_to_control=r['stderr_equal_to_control'], tools_equal_to_control=r['tools_equal_to_control']))
                                for vid, r in res.items())
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=851, base=BASE, stage_manifest_sha256=sha('08_build/runs/tools/m5p851-stage.manifest.json'), control=[CTRL, sha(CTRL)],
                   runs={v: rid(v) for v in VARIANTS}, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_nfspagein.py', 'm5_sparc_probe.py', 'm5_sparc_probe2.py', 'l1_sparc.py', 'macho_obj.py')},
                   limits='SPARC only (the m68k and x86 originals have the direct-read branch); n01/n02 judged on nfs_pagein, n03 on the whole '
                          'object; text_data_ok is not OBJECT_MATCH; byte agreement is not proof of the original source',
                   summary=S, variants=res), open(out, 'w'), indent=1)
    print(json.dumps(S, indent=1))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['stage']:
        cmd_stage()
    elif a == ['cmd']:
        cmd_cmd()
    elif len(a) == 2 and a[0] == 'compare':
        cmd_compare(a[1])
    else:
        sys.exit(__doc__)
