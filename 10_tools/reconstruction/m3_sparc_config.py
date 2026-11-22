#!/usr/bin/env python3
"""m3_sparc_config.py -- plan 813 (M3-SPARC-5): test a SPARC configuration value (SIMPLE_CLOCK 1) in a test stage by
recompiling the 221 compiled common objects; 07 unchanged.  Measurement only.

  python3 10_tools/reconstruction/m3_sparc_config.py stage
  python3 10_tools/reconstruction/m3_sparc_config.py cmd OUT.cmd
  python3 10_tools/reconstruction/m3_sparc_config.py compare RUN_ID WORKDIR OUT.json

stage    08_build/runs/tools/m3p811-stage copied to m3p813-stage with generated/simple_clock.h made '#define SIMPLE_CLOCK 1'
         (only that file differs); -imacros audit (every command takes meta_features.h; its 50 imports have no nested
         includes; simple_clock.h is the only changed one); input equivalence of the 73 (m3p809-cc2) and 148 (m3p811-cc)
         recorded dependencies.
cmd      the compile and -M lines of m3p809-cc2 and m3p811-cc with the output prefixes W809__/S811__ -> T813__.
compare  controls (all but thread.o and sched_prim.o): canon and obj_sig without STABS equal to the reference objects; the
         two targets: per function (_thread_info, _sched_init, _recompute_priorities), before and after: size, L1 with
         __text placed so that the function starts at its original address, masked external span, full call sequence,
         _sched_usec references; _sched_usec COMMON.
"""
import sys, os, re, json, shutil, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
import l1_sparc as L
import m0_sparc_opt as P
import m3_sparc_machdep as M
import m3_m68k_diag as D
import l2_prefix_diff as PD
import sparc_reloc as R

BASE = '08_build/runs/tools/m3p811-stage'
STAGE = '08_build/runs/tools/m3p813-stage'
REFS = [('m3p809-cc2', 'W809__', '08_build/runs/tools/m3p809-stage'), ('m3p811-cc', 'S811__', BASE)]
PFX = 'T813__'
HDR, OLDV, NEWV = 'generated/simple_clock.h', '#define SIMPLE_CLOCK 0\n', '#define SIMPLE_CLOCK 1\n'
IMACROS = '-imacros src/generated/meta_features.h'
TARGETS = {'thread': ['_thread_info'], 'sched_prim': ['_sched_init', '_recompute_priorities']}
sha = P.sha


# ---- pure parts (tested by test_m3_sparc_config.py) ----
def rename(line, old):
    assert line.count(old) <= 1, line
    return line.replace(old, PFX)


def target_of(out):
    """thread / sched_prim / None from an output name like stage/T813__L2_073__thread.o."""
    b = os.path.basename(out)[:-2].split('__')[-1]
    return b if b in TARGETS else None


def imports(text):
    return re.findall(r'^\s*#\s*(?:import|include)\s*[<"]([^>"]+)[>"]', text, re.M)


# ---- file parts ----
def ref_lines():
    out = []
    for rid, old, st in REFS:
        for l in open(os.path.join('08_build/runs', rid, 'run.cmd')).read().splitlines():
            if l.startswith(('RUN ', 'EXPECT ')):
                out.append((rid, old, st, l))
    return out


def deps(rid, i):
    t = open(os.path.join('08_build/runs', rid, 'out', '_log', '%02d.out' % i)).read().replace('\\\n', ' ')
    return [d[len('src/'):] for d in t.split(':', 1)[1].split()]


def cmd_stage():
    bm = json.load(open(BASE + '.manifest.json'))
    for e in bm['files']:
        assert sha(os.path.join(BASE, e[0])) == e[2], e[0]
    assert not os.path.exists(STAGE)
    assert open(os.path.join(BASE, HDR)).read() == OLDV
    shutil.copytree(BASE, STAGE, symlinks=True)
    p = os.path.join(STAGE, HDR)
    os.chmod(p, 0o644)
    open(p, 'w').write(NEWV)
    files = [list(e[:3]) for e in bm['files']]
    for e in files:
        if e[0] == HDR:
            e[1], e[2] = 'plan 813 test value (m3_sparc_config.py): SIMPLE_CLOCK 1', sha(p)
    on_disk = sorted(os.path.relpath(os.path.join(a, f), STAGE) for a, _, fs in os.walk(STAGE) for f in fs)
    assert on_disk == sorted(e[0] for e in files)
    new = {e[0]: e[2] for e in files}
    old = {e[0]: e[2] for e in bm['files']}
    assert all(sha(os.path.join(STAGE, k)) == v for k, v in new.items())
    changed = sorted(k for k in new if new[k] != old[k])
    assert changed == [HDR], changed
    # -imacros audit
    meta = open(os.path.join(STAGE, 'generated/meta_features.h')).read()
    imp = imports(meta)
    nested = {h: imports(open(os.path.join(STAGE, 'generated', h)).read()) for h in imp}
    lines = [l for _, _, _, l in ref_lines() if l.startswith('RUN ')]
    audit = dict(commands=len(lines), with_imacros=sum(1 for l in lines if (' %s ' % IMACROS) in l), meta_imports=len(imp),
                 nested=sorted(h for h, v in nested.items() if v), changed_imports=sorted(h for h in imp if new['generated/' + h] != old['generated/' + h]))
    assert audit['with_imacros'] == audit['commands'] == 442 and audit['meta_imports'] == 50 and not audit['nested'] and audit['changed_imports'] == ['simple_clock.h'], audit
    # input equivalence of the reference runs' recorded dependencies
    eq = {}
    for rid, old_pfx, st in REFS:
        sm = {e[0]: e[2] for e in json.load(open(st + '.manifest.json'))['files']}
        L_ = [l for l in open(os.path.join('08_build/runs', rid, 'run.cmd')).read().splitlines() if l.startswith('RUN ')]
        n, bad = 0, []
        for i, l in enumerate(L_):
            if '-M' in l.split():
                for d in deps(rid, i):
                    n += 1
                    if new.get(d) != sm.get(d):
                        bad.append(d)
        eq[rid] = dict(dependency_entries=n, differ=sorted(set(bad)))
        assert not bad, (rid, bad[:5])
    json.dump(dict(plan=813, base=BASE, base_manifest_sha256=sha(BASE + '.manifest.json'), changed=changed, imacros_audit=audit,
                   input_equivalence=eq, files=files), open(STAGE + '.manifest.json', 'w'), indent=1)
    print('stage', STAGE, 'files', len(files), 'changed', changed, json.dumps(audit), json.dumps(eq))


def cmd_cmd(out):
    L_ = [rename(l, old) for _, old, _, l in ref_lines()]
    assert sum(1 for l in L_ if l.startswith('RUN ')) == 442 and sum(1 for l in L_ if l.startswith('EXPECT ')) == 221
    head = '# plan 813: SIMPLE_CLOCK 1 test, the 221 compiled SPARC objects of m3p809-cc2 and m3p811-cc on %s (m3_sparc_config.py cmd)' % STAGE
    open(out, 'w').write('\n'.join([head] + L_) + '\n')
    print('lines', len(L_))


def sig(p):
    s = PD.obj_sig(p)
    s.pop('stabs')
    return s


def func_report(img, org, p, name):
    data = open(p, 'rb').read()
    ob = macho_obj.parse(data)
    ts = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__TEXT', '__text')][0]
    fn = [(n, lo, hi) for n, lo, hi in M.obj_functions(ob, ts) if name in n]
    assert len(fn) == 1, (p, name)
    _, lo, hi = fn[0]
    a = img.img.symbol(name)
    ext = img.extent(a)
    pl = L.placements_from_image(img.img, p)
    pl['__TEXT,__text'] = ts['addr'] + (a - (ts['addr'] + lo))
    d = L.compare(img.img, p, pl, None, set(pl))
    v = [f for f in d['functions'] if f['section'] == P.TEXT and f['object_range'] == [lo, hi]]
    assert len(v) == 1
    ext_names = [y['name'] for y in ob['symbols'] if y['kind'] == 'SECT' and not y['stab'] and y['ext'] and y['sect'] == ts['index']]
    span = [s for s in P.compare_object(img, p, ext_names)[2] if s['name'] == name][0]
    words, oc = M.obj_calls(ob, ts, lo, hi, data)
    ow = org.words(a, ext)
    rc = org.calls(a, ow)
    refs = sorted({ob['symbols'][r['symbolnum']]['name'] for _, r, _ in R.entries(ts['relocs'])
                   if not r.get('scattered') and r['extern'] and lo <= r['address'] < hi and 'sched_usec' in ob['symbols'][r['symbolnum']]['name']})
    return dict(size=hi - lo, original_size=ext, same_size=(hi - lo == ext), l1_verdict=v[0]['verdict'], l1_byte_differences=v[0]['byte_differences'],
                l1_refs_differ=v[0]['refs_differ'], l1_refs_unverified=len(v[0]['refs_unverified']), masked_span_equal=span.get('equal'),
                calls=[x for _, x in oc], original_calls=[x for _, x in rc], calls_equal=M.same_calls([x for _, x in oc], [x for _, x in rc]),
                sched_usec_refs=refs, same=(hi - lo == ext and v[0]['verdict'] == 'MATCH'))


def cmd_compare(rid, workdir, outj):
    rd = os.path.join('08_build/runs', rid)
    assert os.path.isdir(os.path.join(rd, 'out')) and os.path.normpath(json.load(open(os.path.join(rd, 'prepare.json')))['src']) == STAGE
    assert open(os.path.join(rd, 'tools.actual')).read() == open(os.path.join(rd, 'tools.expected')).read()
    want = [rename(l, old) for _, old, _, l in ref_lines()]
    assert [l for l in open(os.path.join(rd, 'run.cmd')).read().splitlines() if l.startswith(('RUN ', 'EXPECT '))] == want
    os.makedirs(workdir, exist_ok=True)
    img = P.Img()
    org = M.Orig(img)
    newL = [l for l in want if l.startswith('RUN ')]
    rows, k = [], 0
    for rrid, old, _ in REFS:
        refL = [l for l in open(os.path.join('08_build/runs', rrid, 'run.cmd')).read().splitlines() if l.startswith('RUN ')]
        for i, l in enumerate(refL):
            w = l.split()
            if '-M' in w:
                continue
            ref = os.path.join('08_build/runs', rrid, 'out', os.path.basename(w[-1]))
            j = newL.index(rename(l, old))
            new = os.path.join(rd, 'out', os.path.basename(newL[j].split()[-1]))
            nd, od = deps(rid, j + 1), deps(rrid, i + 1)
            r = dict(output=os.path.basename(new), ref=ref, target=target_of(new), canon_equal=D.canon(ref) == D.canon(new),
                     sig_equal=sig(ref) == sig(new), byte_identical=sha(ref) == sha(new), deps_equal=nd == od)
            nob = macho_obj.parse(open(new, 'rb').read())
            r['common'] = sorted(y['name'] for y in nob['symbols'] if y['kind'] == 'COMMON')
            r['ref_common'] = sorted(y['name'] for y in macho_obj.parse(open(ref, 'rb').read())['symbols'] if y['kind'] == 'COMMON')
            if r['target']:
                r['functions'] = {f: dict(before=func_report(img, org, ref, f), after=func_report(img, org, new, f)) for f in TARGETS[r['target']]}
            rows.append(r)
            k += 1
    ctl = [r for r in rows if not r['target']]
    tg = [r for r in rows if r['target']]
    S = dict(objects=len(rows), controls=len(ctl), controls_equal=sum(1 for r in ctl if r['canon_equal'] and r['sig_equal']),
             controls_deps_equal=sum(r['deps_equal'] for r in ctl), controls_byte_identical=sum(r['byte_identical'] for r in ctl),
             controls_common_changed=[r['output'] for r in ctl if r['common'] != r['ref_common']],
             targets={r['target']: dict(canon_equal=r['canon_equal'], common_added=sorted(set(r['common']) - set(r['ref_common'])),
                                        functions={f: dict(before_same=v['before']['same'], after_same=v['after']['same'],
                                                           after=dict((x, v['after'][x]) for x in ('size', 'original_size', 'l1_verdict', 'masked_span_equal', 'calls_equal', 'sched_usec_refs')))
                                                   for f, v in r['functions'].items()}) for r in tg})
    here = os.path.dirname(os.path.abspath(__file__))
    tools = {os.path.relpath(os.path.join(here, x)): sha(os.path.join(here, x)) for x in
             ('m3_sparc_config.py', 'm3_sparc_machdep.py', 'm0_sparc_opt.py', 'l1_sparc.py', 'sparc_reloc.py', 'macho_obj.py', 'm3_m68k_diag.py', 'l2_prefix_diff.py')}
    json.dump(dict(plan=813, run=rid, stage=STAGE, stage_manifest_sha256=sha(STAGE + '.manifest.json'), summary=S, rows=rows, tools=tools,
                   image=dict(path=P.IMG, sha256=P.IMG_SHA)), open(outj, 'w'), indent=1)
    print(json.dumps(S, indent=1))


def main():
    a = sys.argv[1:]
    if a and a[0] == 'stage':
        cmd_stage()
    elif a and a[0] == 'cmd':
        cmd_cmd(a[1])
    elif a and a[0] == 'compare':
        cmd_compare(a[1], a[2], a[3])
    else:
        raise SystemExit(__doc__)


if __name__ == '__main__':
    main()
