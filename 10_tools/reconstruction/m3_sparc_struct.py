#!/usr/bin/env python3
"""m3_sparc_struct.py -- plan 814 (M3-SPARC-6): test a SPARC structure layout candidate (struct _thread_call with a
64-bit deadline, 8-byte aligned on SPARC) in a test stage by recompiling the 221 compiled common objects; 07 unchanged.

  python3 10_tools/reconstruction/m3_sparc_struct.py stage
  python3 10_tools/reconstruction/m3_sparc_struct.py cmd OUT.cmd
  python3 10_tools/reconstruction/m3_sparc_struct.py compare RUN_ID OUT.json

stage    08_build/runs/tools/m3p813-stage copied to m3p814-stage with the one line 'tvalspec_t deadline;' of
         src/kern/thread_call_private.h made 'unsigned long long deadline;' (only that file differs).
cmd      the m3p813-cc run.cmd with the output prefix T813__ -> U814__.
compare  per object against the m3p813-cc object: objects not reading thread_call_private.h must keep canon and obj_sig
         (no STABS); for the changed objects every function with an original symbol gets a status before and after
         (same = original size and MATCH of L1 with __text placed at the function's original address; size-equal-DIFF;
         size-differs; unknown); the evidence sites; object verdicts and __text placement availability.
"""
import sys, os, re, json, shutil, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
import l1_sparc as L
import m0_sparc_opt as P
import m3_sparc_machdep as M
import m3_sparc_config as C
import m3_m68k_diag as D

BASE = '08_build/runs/tools/m3p813-stage'
STAGE = '08_build/runs/tools/m3p814-stage'
REF_RUN, OLD, NEW = 'm3p813-cc', 'T813__', 'U814__'
HDR = 'src/kern/thread_call_private.h'
OLDL, NEWL = '    tvalspec_t\t\tdeadline;\n', '    unsigned long long\tdeadline;\n'
DEP = 'kern/thread_call_private.h'
SITES = ['_sched_init', '_init_timeout_element', '_set_timeout', '_reset_timeout', '_thread_set_timeout', '_thread_timeout_setup',
         '_thread_depress_priority', '_thread_depress_abort', '_swtch_pri', '_thread_bind', '_thread_get_assignment', '_thread_init',
         '_thread_create', '_thread_terminate', '_thread_handoff', '_thread_invoke']
sha = P.sha


# ---- pure parts (tested by test_m3_sparc_struct.py) ----
def edit_line(text):
    assert text.count(OLDL) == 1, 'deadline line not found once'
    return text.replace(OLDL, NEWL)


def status(size, original, verdict):
    if verdict is None:
        return 'unknown'
    if size != original:
        return 'size-differs'
    return 'same' if verdict == 'MATCH' else 'size-equal-' + verdict


def worse(before, after):
    return before == 'same' and after != 'same'


# ---- file parts ----
def cmd_stage():
    bm = json.load(open(BASE + '.manifest.json'))
    for e in bm['files']:
        assert sha(os.path.join(BASE, e[0])) == e[2], e[0]
    assert not os.path.exists(STAGE)
    shutil.copytree(BASE, STAGE, symlinks=True)
    p = os.path.join(STAGE, HDR)
    t = edit_line(open(p).read())
    os.chmod(p, 0o644)
    open(p, 'w').write(t)
    files = [list(e[:3]) for e in bm['files']]
    for e in files:
        if e[0] == HDR:
            e[1], e[2] = 'plan 814 test edit of %s (m3_sparc_struct.py): deadline unsigned long long' % e[1], sha(p)
    on_disk = sorted(os.path.relpath(os.path.join(a, f), STAGE) for a, _, fs in os.walk(STAGE) for f in fs)
    assert on_disk == sorted(e[0] for e in files)
    new, old = {e[0]: e[2] for e in files}, {e[0]: e[2] for e in bm['files']}
    assert all(sha(os.path.join(STAGE, k)) == v for k, v in new.items())
    changed = sorted(k for k in new if new[k] != old[k])
    assert changed == [HDR], changed
    json.dump(dict(plan=814, base=BASE, base_manifest_sha256=sha(BASE + '.manifest.json'), changed=changed, files=files),
              open(STAGE + '.manifest.json', 'w'), indent=1)
    print('stage', STAGE, 'files', len(files), 'changed', changed)


def ref_cmd():
    return [l for l in open(os.path.join('08_build/runs', REF_RUN, 'run.cmd')).read().splitlines() if l.startswith(('RUN ', 'EXPECT '))]


def renamed():
    out = []
    for l in ref_cmd():
        assert l.count(OLD) <= 1
        out.append(l.replace(OLD, NEW))
    return out


def cmd_cmd(out):
    L_ = renamed()
    assert sum(1 for l in L_ if l.startswith('RUN ')) == 442
    open(out, 'w').write('\n'.join(['# plan 814: struct _thread_call deadline test on %s (m3_sparc_struct.py cmd)' % STAGE] + L_) + '\n')
    print('lines', len(L_))


def functions(img, p):
    """[(name, lo, hi)] of the object's __text functions whose first name with an original symbol is given."""
    ob = macho_obj.parse(open(p, 'rb').read())
    ts = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__TEXT', '__text')]
    if not ts:
        return ob, None, []
    out = []
    for nms, lo, hi in M.obj_functions(ob, ts[0]):
        nm = [x for x in nms if img.img.symbol(x) is not None]
        out.append((nm[0] if nm else None, lo, hi))
    return ob, ts[0], out


def func_statuses(img, p):
    ob, ts, fs = functions(img, p)
    res = {}
    base = L.placements_from_image(img.img, p)
    for name, lo, hi in fs:
        if name is None:
            continue
        a = img.img.symbol(name)
        try:
            ext = img.extent(a)
        except ValueError:
            res[name] = dict(status='unknown', size=hi - lo, original=None)
            continue
        pl = dict(base)
        pl['__TEXT,__text'] = ts['addr'] + (a - (ts['addr'] + lo))
        d = L.compare(img.img, p, pl, None, set(pl))
        v = [f for f in d['functions'] if f['section'] == P.TEXT and f['object_range'] == [lo, hi]]
        verdict = v[0]['verdict'] if len(v) == 1 else None
        res[name] = dict(status=status(hi - lo, ext, verdict), size=hi - lo, original=ext, verdict=verdict)
    return res


def cmd_compare(rid, outj):
    rd = os.path.join('08_build/runs', rid)
    assert os.path.isdir(os.path.join(rd, 'out')) and os.path.normpath(json.load(open(os.path.join(rd, 'prepare.json')))['src']) == STAGE
    assert open(os.path.join(rd, 'tools.actual')).read() == open(os.path.join(rd, 'tools.expected')).read()
    want = renamed()
    assert [l for l in open(os.path.join(rd, 'run.cmd')).read().splitlines() if l.startswith(('RUN ', 'EXPECT '))] == want
    img = P.Img()
    RL = [l for l in ref_cmd() if l.startswith('RUN ')]
    rows = []
    for i, l in enumerate(RL):
        w = l.split()
        if '-M' in w:
            continue
        ref = os.path.join('08_build/runs', REF_RUN, 'out', os.path.basename(w[-1]))
        new = os.path.join(rd, 'out', os.path.basename(w[-1]).replace(OLD, NEW))
        dep = DEP in ' '.join(C.deps(REF_RUN, i + 1))
        r = dict(output=os.path.basename(new), dependent=dep, canon_equal=D.canon(ref) == D.canon(new), sig_equal=C.sig(ref) == C.sig(new),
                 byte_identical=sha(ref) == sha(new), deps_equal=C.deps(REF_RUN, i + 1) == C.deps(rid, i + 1))
        for tag, p in (('before', ref), ('after', new)):
            pl = L.placements_from_image(img.img, p)
            d = L.compare(img.img, p, pl, None, set(pl))
            r[tag] = dict(verdict=d['object_verdict'], text_placed='__TEXT,__text' in pl)
        if not (r['canon_equal'] and r['sig_equal']):
            fb, fa = func_statuses(img, ref), func_statuses(img, new)
            r['functions'] = {n: dict(before=fb.get(n, {}).get('status', 'absent'), after=fa.get(n, {}).get('status', 'absent'),
                                      size_before=fb.get(n, {}).get('size'), size_after=fa.get(n, {}).get('size'),
                                      original=(fa.get(n) or fb.get(n) or {}).get('original'))
                              for n in sorted(set(fb) | set(fa))}
        rows.append(r)
    ctl = [r for r in rows if not r['dependent']]
    chg = [r for r in rows if 'functions' in r]
    allf = [(r['output'], n, v) for r in chg for n, v in r['functions'].items()]
    trans = collections.Counter((v['before'], v['after']) for _, _, v in allf)
    sites = {n: [dict(object=o, **v) for o, nn, v in allf if nn == n] for n in SITES}
    S = dict(objects=len(rows), controls=len(ctl), controls_equal=sum(1 for r in ctl if r['canon_equal'] and r['sig_equal']),
             dependents=len(rows) - len(ctl), dependents_changed=sum(1 for r in rows if r['dependent'] and 'functions' in r),
             nondependent_changed=[r['output'] for r in ctl if 'functions' in r],
             functions_compared=len(allf), transitions={'%s -> %s' % k: v for k, v in sorted(trans.items())},
             worse=[(o, n, v['before'], v['after']) for o, n, v in allf if worse(v['before'], v['after'])],
             became_same=sorted(n for _, n, v in allf if v['after'] == 'same' and v['before'] != 'same'),
             object_match_before=sum(r['before']['verdict'] == 'OBJECT_MATCH' for r in rows),
             object_match_after=sum(r['after']['verdict'] == 'OBJECT_MATCH' for r in rows),
             text_placed_before=sum(r['before']['text_placed'] for r in rows), text_placed_after=sum(r['after']['text_placed'] for r in rows),
             sites={n: [(x['object'], x['before'], x['after']) for x in v] for n, v in sites.items()})
    here = os.path.dirname(os.path.abspath(__file__))
    tools = {os.path.relpath(os.path.join(here, x)): sha(os.path.join(here, x)) for x in
             ('m3_sparc_struct.py', 'm3_sparc_config.py', 'm3_sparc_machdep.py', 'm0_sparc_opt.py', 'l1_sparc.py', 'sparc_reloc.py', 'macho_obj.py',
              'm3_m68k_diag.py', 'l2_prefix_diff.py')}
    json.dump(dict(plan=814, run=rid, stage=STAGE, stage_manifest_sha256=sha(STAGE + '.manifest.json'), summary=S, rows=rows, tools=tools,
                   image=dict(path=P.IMG, sha256=P.IMG_SHA)), open(outj, 'w'), indent=1)
    print(json.dumps({k: v for k, v in S.items() if k != 'sites'}, indent=1))
    for n, v in S['sites'].items():
        print('site', n, v)


def main():
    a = sys.argv[1:]
    if a and a[0] == 'stage':
        cmd_stage()
    elif a and a[0] == 'cmd':
        cmd_cmd(a[1])
    elif a and a[0] == 'compare':
        cmd_compare(a[1], a[2])
    else:
        raise SystemExit(__doc__)


if __name__ == '__main__':
    main()
