#!/usr/bin/env python3
"""m3_sparc_adopt.py -- plan 815 (M3-SPARC-7): reproduction of plan 814 from the 07 SPARC overlay (SIMPLE_CLOCK 1 generated
into 07_kernel/v183.34/sparc/generated, the 64-bit deadline in 07_kernel/v183.34/sparc/src/kern/thread_call_private.h).

  python3 10_tools/reconstruction/m3_sparc_adopt.py cmd OUT.cmd
  python3 10_tools/reconstruction/m3_sparc_adopt.py compare RUN_ID GATES.json OUT.json

cmd      the m3p814-cc run.cmd with the output prefix U814__ -> V815__.
compare  the stage 08_build/runs/tools/m3p815-stage (stage_sparc.py --plan 815); the same object set; per object canon and
         obj_sig without STABS equal to the m3p814-cc object and the L1 object verdict equal to the plan 814 record; -M
         dependencies inside the stage manifest, overlay origins; -imacros audit; whole-file identity observed.
"""
import sys, os, re, json, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import l1_sparc as L
import m0_sparc_opt as P
import m3_sparc_config as C
import m3_m68k_diag as D

STAGE = '08_build/runs/tools/m3p815-stage'
REF_RUN, OLD, NEW = 'm3p814-cc', 'U814__', 'V815__'
REF_REC = '09_validation/reconstruction/m3-sparc-config-thread_call-20261113.json'
IMACROS = '-imacros src/generated/meta_features.h'
sha = P.sha


def rename(line):
    assert line.count(OLD) <= 1, line
    return line.replace(OLD, NEW)


def ref_cmd():
    return [l for l in open(os.path.join('08_build/runs', REF_RUN, 'run.cmd')).read().splitlines() if l.startswith(('RUN ', 'EXPECT '))]


def cmd_cmd(out):
    L_ = [rename(l) for l in ref_cmd()]
    assert sum(1 for l in L_ if l.startswith('RUN ')) == 442 and sum(1 for l in L_ if l.startswith('EXPECT ')) == 221
    open(out, 'w').write('\n'.join(['# plan 815: reproduction of %s from the 07 SPARC overlay on %s (m3_sparc_adopt.py cmd)' % (REF_RUN, STAGE)] + L_) + '\n')
    print('lines', len(L_))


def imports(text):
    return re.findall(r'^\s*#\s*(?:import|include)\s*[<"]([^>"]+)[>"]', text, re.M)


def cmd_compare(rid, gj, outj):
    rd = os.path.join('08_build/runs', rid)
    assert os.path.isdir(os.path.join(rd, 'out')) and os.path.normpath(json.load(open(os.path.join(rd, 'prepare.json')))['src']) == STAGE
    assert open(os.path.join(rd, 'tools.actual')).read() == open(os.path.join(rd, 'tools.expected')).read()
    want = [rename(l) for l in ref_cmd()]
    got = [l for l in open(os.path.join(rd, 'run.cmd')).read().splitlines() if l.startswith(('RUN ', 'EXPECT '))]
    assert got == want, 'run.cmd is not the renamed plan 814 command list'
    sm = json.load(open(STAGE + '.manifest.json'))
    assert sm['plan'] == 815 and all(x['ok'] for x in sm['precheck'])
    files = {e[0]: e for e in sm['files']}
    # -imacros audit
    runs = [l for l in want if l.startswith('RUN ')]
    meta = open(os.path.join(STAGE, 'generated/meta_features.h')).read()
    imp = imports(meta)
    audit = dict(commands=len(runs), with_imacros=sum(1 for l in runs if (' %s ' % IMACROS) in l), meta_imports=len(imp),
                 nested=sorted(h for h in imp if imports(open(os.path.join(STAGE, 'generated', h)).read())),
                 overlay_generated=sorted(h for h in imp if files['generated/' + h][1].startswith('07_kernel/v183.34/')))
    assert audit['with_imacros'] == audit['commands'] == 442 and audit['meta_imports'] == 50 and not audit['nested'] \
        and audit['overlay_generated'] == ['simple_clock.h'], audit
    ref = {r['output']: r for r in json.load(open(REF_REC))['rows']}
    img = P.Img()
    rows = []
    RL = [l for l in ref_cmd() if l.startswith('RUN ')]
    for i, l in enumerate(RL):
        w = l.split()
        if '-M' in w:
            continue
        o = os.path.basename(w[-1])
        a = os.path.join('08_build/runs', REF_RUN, 'out', o)
        b = os.path.join(rd, 'out', o.replace(OLD, NEW))
        deps = C.deps(rid, i + 1)
        assert all(x in files for x in deps), [x for x in deps if x not in files][:3]
        pl = L.placements_from_image(img.img, b)
        d = L.compare(img.img, b, pl, None, set(pl))
        r0 = ref[o]
        rows.append(dict(output=os.path.basename(b), canon_equal=D.canon(a) == D.canon(b), sig_equal=C.sig(a) == C.sig(b),
                         byte_identical=sha(a) == sha(b), verdict=d['object_verdict'], ref_verdict=r0['after']['verdict'],
                         overlay_deps=sorted(x for x in deps if files[x][1].startswith('07_kernel/v183.34/'))))
    G = json.load(open(gj))
    S = dict(objects=len(rows), same_object_set=len(rows) == 221 == len(ref), canon_equal=sum(r['canon_equal'] for r in rows),
             sig_equal=sum(r['sig_equal'] for r in rows), verdict_equal=sum(r['verdict'] == r['ref_verdict'] for r in rows),
             byte_identical=sum(r['byte_identical'] for r in rows), object_match=sum(r['verdict'] == 'OBJECT_MATCH' for r in rows),
             objects_reading_overlay=sum(1 for r in rows if r['overlay_deps']),
             overlay_files_read=dict(collections.Counter(x for r in rows for x in r['overlay_deps'])),
             imacros_audit=audit, gates={k: v['ok'] for k, v in G['gates'].items()}, gates_plan=G['plan'])
    here = os.path.dirname(os.path.abspath(__file__))
    tools = {os.path.relpath(os.path.join(here, x)): sha(os.path.join(here, x)) for x in
             ('m3_sparc_adopt.py', 'stage_sparc.py', 'gen_config_headers.py', 'm3_sparc_config.py', 'm0_sparc_opt.py', 'l1_sparc.py',
              'sparc_reloc.py', 'macho_obj.py', 'm3_m68k_diag.py', 'l2_prefix_diff.py')}
    json.dump(dict(plan=815, run=rid, stage=STAGE, stage_manifest_sha256=sha(STAGE + '.manifest.json'), summary=S, rows=rows, gates=G,
                   tools=tools, image=dict(path=P.IMG, sha256=P.IMG_SHA)), open(outj, 'w'), indent=1)
    print(json.dumps(S, indent=1))
    assert S['same_object_set'] and S['canon_equal'] == S['sig_equal'] == S['verdict_equal'] == 221 and all(S['gates'].values()) and G['plan'] == 815


def main():
    a = sys.argv[1:]
    if a and a[0] == 'cmd':
        cmd_cmd(a[1])
    elif a and a[0] == 'compare':
        cmd_compare(a[1], a[2], a[3])
    else:
        raise SystemExit(__doc__)


if __name__ == '__main__':
    main()
