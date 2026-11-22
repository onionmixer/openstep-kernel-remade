#!/usr/bin/env python3
"""m4_sparc_libc2.py -- plan 933 (M4-SPARC-3): probe of SPARC forms of _index, _strchr, _strrchr (the original narrows ch to char:
sll/sra 24) and _memchr (the x86 body is i386 asm; the SPARC body authored from the original bytes, D024/D237).  Three forms, each in its
own probe stage (m3p930-stage + the four 07 libc files changed): v1 char parameter, v2 int parameter + local char, v3 int parameter +
ch = (char) ch.  Compiled with the SPARC kernel flags (plan 932 'k').  07 unchanged; nothing accepted.  Uses m4_sparc_libc (plan 932)
without changing it.
  python3 10_tools/reconstruction/m4_sparc_libc2.py stage | cmd | collect-ok ID COLLECT_OUTPUT | compare RECORD.json
"""
import sys, os, json, hashlib, collections, shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vmunix as V
import m3_sparc_wide as W
import m4_sparc_libc as L
from m5_sparc_vmkern import obj_symbols

BASE, BASE_SHA = L.STAGE, L.STAGE_SHA                       # m3p930-stage
VIDS = ('v1', 'v2', 'v3')
STAGE = '08_build/runs/tools/m4p933-%s-stage'
RID = 'm4p933-sparc-%s'
COLLECT = 'scratch/p933/collect-%s.out'
OUT = lambda vid, key, stem: 'P933%s__%s__%s.o' % (vid, key, stem)
STEMS = ('index', 'strchr', 'strrchr', 'memchr')
UNITS = [u for u in L.UNITS if u[0] in STEMS]
assert [u[0] for u in UNITS] == ['index', 'strrchr', 'strchr', 'memchr']
FP_BASE = ('08_build/artifacts/m4p932/tools-post.txt', '999e65712e5d2fc67aa63da8e766b14f14df8637ee404e6e42ae4bf46995d8e7')
FP933 = ('08_build/artifacts/m4p933/tools-pre.txt', '08_build/artifacts/m4p933/tools-post.txt')
TAG = 'plan 933 (SPARC)'
NARROW = '\t/* %s: the SPARC original narrows ch to char (sll/sra 24); authored from the bytes (D024) */' % TAG
MEMCHR_SIG = 'void *memchr(const void *str, int sm, unsigned long n)'


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m4_sparc_libc2.py) ----
def edit(stem, vid, text):
    """the candidate text of form vid made from the pinned 07 file text."""
    assert vid in VIDS and stem in STEMS
    msha = [u[5] for u in UNITS if u[0] == stem][0]
    assert hashlib.sha256(text.encode('latin1')).hexdigest() == msha, ('pinned 07 file', stem)
    assert TAG not in text
    if stem in ('index', 'strchr', 'strrchr'):
        sig = ('char *%s(char *str, int ch)\n{\n' % stem) if stem != 'strrchr' else 'char *\nstrrchr(const char *str, int ch)\n{\n'
        assert text.count(sig) == 1
        assert text.count('if (str[0] == ch)') == 1
        if vid == 'v1':
            t = text.replace(sig, sig.replace('int ch)', 'char ch)' + NARROW), 1)
        elif vid == 'v2':
            t = text.replace(sig, sig + '    char c = ch;' + NARROW + '\n' + ('\n' if stem != 'strrchr' else ''), 1).replace('if (str[0] == ch)', 'if (str[0] == c)', 1)
        elif stem != 'strrchr':
            t = text.replace(sig, sig + '    ch = (char) ch;' + NARROW + '\n', 1)
        else:                                               # C89: the statement after the declaration of save
            d = sig + '    char *save = (char *) 0;\n'
            assert text.count(d) == 1
            t = text.replace(d, d + '    ch = (char) ch;' + NARROW + '\n', 1)
    else:
        assert text.count(MEMCHR_SIG) == 1 and text.rstrip().endswith('return res;\n}')
        a = text.index(MEMCHR_SIG)
        head = MEMCHR_SIG.replace('int sm', 'char c') if vid == 'v1' else MEMCHR_SIG
        body = ['{', '    const char *p = str;']
        if vid == 'v2':
            body.append('    char c = sm;')
        body.append('    int i = n;')
        body.append('')
        if vid == 'v3':
            body.append('    sm = (char) sm;')
        cmp_ = 'sm' if vid == 'v3' else 'c'
        body += ['    while (--i >= 0)', '\tif (*p++ == %s)' % cmp_, '\t    return (void *) (p - 1);', '    return (void *) 0;', '}', '']
        t = text[:a] + head + '\t/* %s: the x86 asm body replaced; authored from the SPARC original bytes (D024) */\n' % TAG + '\n'.join(body)
    assert t.count(TAG) == 1
    return t


def text_words(ob, data):
    """the __TEXT,__text bytes of a parsed object (the instructions, apart from the debug data)."""
    s = [x for x in ob['sections'] if (x['segname'], x['sectname']) == ('__TEXT', '__text')]
    return data[s[0]['offset']:s[0]['offset'] + s[0]['size']] if len(s) == 1 else None


# ---- file parts ----
def base_check():
    m = json.load(open(BASE + '.manifest.json'))
    assert sha(BASE + '.manifest.json') == BASE_SHA
    w = P.walk(BASE)
    assert w == {e[0]: e[2] for e in m['files']}, 'base stage differs from its manifest'
    for stem, key, name, addr, size, msha, xsha in UNITS:
        assert w[L.SRC(stem)] == msha == sha('07_kernel/' + L.SRC(stem)), stem
    return w


def stage_check(vid):
    bw = base_check()
    st = STAGE % vid
    sm = json.load(open(st + '.manifest.json'))
    vw = P.walk(st)
    want = {L.SRC(u[0]): hashlib.sha256(edit(u[0], vid, open('07_kernel/' + L.SRC(u[0]), encoding='latin1').read()).encode('latin1')).hexdigest() for u in UNITS}
    assert set(vw) == set(bw) and sorted(k for k in vw if vw[k] != bw[k]) == sorted(want) and all(vw[k] == h for k, h in want.items())
    assert sm == dict(plan=933, vid=vid, base=BASE, stage=st, changed={k: [bw[k], want[k]] for k in sorted(want)})
    return vw


def cmd_stage():
    bw = base_check()
    for vid in VIDS:
        assert not os.path.exists(STAGE % vid) and not os.path.exists(STAGE % vid + '.manifest.json'), vid
    for vid in VIDS:
        st = STAGE % vid
        shutil.copytree(BASE, st, symlinks=False)
        for u in UNITS:
            p = os.path.join(st, L.SRC(u[0]))
            n = edit(u[0], vid, open(p, encoding='latin1').read())
            os.chmod(p, 0o644)
            with open(p, 'w', encoding='latin1', newline='') as f:
                f.write(n)
        vw = P.walk(st)
        ch = sorted(k for k in vw if vw[k] != bw[k])
        json.dump(dict(plan=933, vid=vid, base=BASE, stage=st, changed={k: [bw[k], vw[k]] for k in ch}), open(st + '.manifest.json', 'w'), indent=1)
        stage_check(vid)
        print('stage', st, ch)


def commands(vid):
    X = L.x86_lines()
    kr, ke = L.commands('k')
    runs, exps = [], []
    for stem, key, *_ in UNITS:
        c = L.sparc_libc_line(X[stem], 'k', OUT(vid, key, stem))
        assert c.replace(OUT(vid, key, stem), L.OUT('k', key, stem)) in kr and c.count(OUT(vid, key, stem)) == 1
        runs += [W.dep_line(c), c]
        exps.append('EXPECT ' + OUT(vid, key, stem))
    return runs, exps


def cmd_cmd():
    for vid in VIDS:
        stage_check(vid)
    for vid in VIDS:
        runs, exps = commands(vid)
        p = os.path.join('08_build/runs/tools', RID % vid + '.cmd')
        assert not os.path.exists(p), p
        with open(p, 'w') as f:
            f.write('# plan 933 (%s): the four libc files of the %s probe stage %s, -M then compile per file with the plan 932 k (D183) flags\n' % (vid, vid, STAGE % vid))
            f.write('\n'.join(runs + exps) + '\n')
        print(p, len(runs), len(exps))


def run_info(vid, runs, exps):
    """the plan 932 run checks with this variant's run name, probe stage and collect output."""
    rid = RID % vid
    rdir = os.path.join('08_build/runs', rid)
    chk = collections.OrderedDict()
    chk['no_FAILED'] = not os.path.exists(os.path.join(rdir, 'FAILED'))
    chk['DONE_id'] = open(os.path.join(rdir, 'DONE')).read().split() == [rid, str(len(runs))]
    exp = open(os.path.join(rdir, 'input.expected')).read()
    chk['inputs'] = open(os.path.join(rdir, 'input.actual')).read() == exp == open(os.path.join(rdir, 'input.actual2')).read()
    chk['input_files_now'] = all(sha(os.path.join(rdir, rel)) == h and os.path.getsize(os.path.join(rdir, rel)) == int(sz)
                                 for h, sz, rel in (l.split(' ') for l in exp.split('\n') if l))
    chk['tools'] = open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read() == open(V.TOOLS_REF).read()
    chk['prepare_src'] = os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == STAGE % vid
    chk['regular_only'] = open(os.path.join(rdir, 'nonregular')).read() == '' and open(os.path.join(rdir, 'hardlinks')).read() == ''
    rc = open(os.path.join(rdir, 'run.cmd')).read().split('\n')
    chk['run_line'] = [l for l in rc if l.startswith('RUN ')] == runs and [l for l in rc if l.startswith('EXPECT ')] == exps
    chk['cmd_file'] = open(os.path.join('08_build/runs/tools', rid + '.cmd')).read().split('\n')[1:-1] == runs + exps
    pub = os.path.isdir(os.path.join(rdir, 'out'))
    base = os.path.join(rdir, 'out' if pub else 'stage')
    status = [l.split() for l in open(os.path.join(base, '_log', 'status')).read().splitlines()]
    chk['status_lines'] = V.status_ok(status, len(runs))
    chk['dep_lines_ok'] = all(status[i][1] == '0' for i in range(0, len(status), 2)) if chk['status_lines'] else False
    failed = {i: exps[i // 2].split()[1] for i in range(1, len(status), 2) if status[i][1] != '0'} if chk['status_lines'] else {}
    if pub:
        man = {}
        for l in open(os.path.join(rdir, 'output.manifest')).read().split('\n'):
            if l.strip():
                h, sz, rel = l.split(' ')
                assert rel not in man, ('duplicate manifest entries', rel)
                man[rel] = (h, int(sz))
        outset = sorted(os.path.relpath(os.path.join(dp, f), os.path.join(rdir, 'out')) for dp, ds, fs in os.walk(os.path.join(rdir, 'out')) for f in fs)
        chk['output_manifest'] = (not failed and sorted(x[len('stage/'):] for x in man) == [x for x in outset if x != 'run.json']
                                  and all((sha(os.path.join(rdir, 'out', x[len('stage/'):])), os.path.getsize(os.path.join(rdir, 'out', x[len('stage/'):]))) == man[x] for x in man)
                                  and all('stage/' + e.split()[1] in man for e in exps))
    else:
        files = {os.path.relpath(os.path.join(dp_, f), rdir): (sha(os.path.join(dp_, f)), os.path.getsize(os.path.join(dp_, f)))
                 for dp_, ds, fs in os.walk(os.path.join(rdir, 'stage')) for f in fs}
        chk['stage_manifest'] = V.manifest_ok(open(os.path.join(rdir, 'output.manifest')).read().split('\n'), files)
        chk['failure_shape'] = bool(failed) and L.collect_ok(open(COLLECT % vid).read(), failed)
    return rdir, pub, base, status, chk, failed


def cmd_compare(out):
    import macho_obj
    assert out.endswith('.json') and not os.path.exists(out), out
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    try:
        for vid in VIDS:
            stage_check(vid)
        S['stages_ok'] = True
    except AssertionError:
        S['stages_ok'] = False
    S['references_ok'] = all(sha(L.X86_OBJ(key, stem)) == xsha for stem, key, name, addr, size, msha, xsha in UNITS) and sha(FP_BASE[0]) == FP_BASE[1]
    fp = [open(x).read() for x in FP933]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP_BASE[0]).read()
    S['original_ok'] = all(O.single(name) == addr and O.extent(addr) == size for stem, key, name, addr, size, msha, xsha in UNITS)
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'stages_ok', 'references_ok', 'fingerprints_ok', 'original_ok'))
    texts, objs = {}, {}
    for vid in VIDS:
        runs, exps = commands(vid)
        rdir, pub, base, status, chk, failed = run_info(vid, runs, exps)
        R = collections.OrderedDict(run=RID % vid, stage=STAGE % vid, published=pub, status=status, run_checks=chk, failed_compiles=failed)
        run_ok = all(chk.values())
        U = collections.OrderedDict()
        for i, (stem, key, name, addr, size, msha, xsha) in enumerate(UNITS):
            u = collections.OrderedDict()
            p = os.path.join(base, OUT(vid, key, stem))
            compiled = run_ok and status[2 * i + 1][1] == '0' and os.path.isfile(p)
            u['stderr'] = open(os.path.join(base, '_log', '%02d.err' % (2 * i + 1)), 'rb').read().decode('latin1')
            u['dep_stderr_empty'] = open(os.path.join(base, '_log', '%02d.err' % (2 * i)), 'rb').read() == b''
            if compiled:
                d = open(p, 'rb').read()
                ob = macho_obj.parse(d)
                u['object'] = [p, sha(p)]
                objs[(vid, stem)] = u['object'][1]
                tw = text_words(ob, d)
                texts[(vid, stem)] = hashlib.sha256(tw).hexdigest() if tw is not None else None
                u['text_sha256'] = texts[(vid, stem)]
                u['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
                syms = obj_symbols(ob)
                u['symbols'] = sorted(syms)
                g = L.gates(ob, syms, name, size)
                u['gates'] = g
                pl = O.mod.placements_from_image(O.img, p)
                pin = {'__TEXT,__text': addr}
                u['placement_from_name'] = {k: hex(v) for k, v in pl.items()}
                c = O.mod.compare(O.img, p, dict(pin), None, set(pin))
                u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
                u['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
                u['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], image_range=f['image_range'], verdict=f['verdict'],
                                       bytes=f['byte_differences'], refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified'])) for f in c['functions']]
                u.update(L.judge(run_ok, True, g, u['l1'], u['placements'], u['functions'], addr, size, S['global_ok'] and pl == pin))
                if not u['supported'] and g['mh_object']:
                    fr = P.func_report(O, p, None)
                    u['func_report'] = {n: dict(size=x['size'], extent=x['extent'], verdict=x['verdict'], status=x['status'], bytes=x['byte_differences'],
                                                refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified'])) for n, x in sorted(fr.items())}
            else:
                u.update(L.judge(run_ok, False, None, None, None, None, addr, size, S['global_ok']))
            U[stem] = u
        R['units'] = U
        S[vid] = R
    S['statuses'] = {vid: {u[0]: S[vid]['units'][u[0]]['status'] for u in UNITS} for vid in VIDS}
    S['supported'] = {vid: [u[0] for u in UNITS if S[vid]['units'][u[0]]['supported']] for vid in VIDS}
    S['text_equal_across_forms'] = {u[0]: sorted({vid for vid in VIDS if texts.get((vid, u[0])) is not None and texts.get((vid, u[0])) == texts.get(('v1', u[0]))}) for u in UNITS}
    S['text_groups'] = {u[0]: sorted(collections.Counter(texts.get((vid, u[0])) for vid in VIDS).values(), reverse=True) for u in UNITS}
    S['object_file_equal_across_forms'] = {u[0]: len({objs.get((vid, u[0])) for vid in VIDS}) == 1 and objs.get(('v1', u[0])) is not None for u in UNITS}
    here = os.path.dirname(os.path.abspath(__file__))
    files = [BASE + '.manifest.json', W.G1X_CMD, FP_BASE[0]] + list(FP933) + ['07_kernel/' + L.SRC(u[0]) for u in UNITS] + [L.X86_OBJ(u[1], u[0]) for u in UNITS]
    for vid in VIDS:
        files += [STAGE % vid + '.manifest.json'] + [os.path.join(STAGE % vid, L.SRC(u[0])) for u in UNITS]
        files += [os.path.join('08_build/runs/tools', RID % vid + '.cmd'), os.path.join('08_build/runs', RID % vid, 'run.cmd'),
                  os.path.join('08_build/runs', RID % vid, 'output.manifest')]
        if os.path.exists(COLLECT % vid):
            files.append(COLLECT % vid)
    json.dump(dict(plan=933, stage_base=BASE, stages={v: STAGE % v for v in VIDS}, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={n: sha(os.path.join(here, n)) for n in ('m4_sparc_libc2.py', 'm4_sparc_libc.py', 'm5_sparc_vmunix.py', 'm3_sparc_wide.py', 'm5_sparc_vmkern.py',
                                                                  'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); probe stages only, 07 unchanged; the char narrowing and the memchr body are authored '
                          'from the original bytes (D024, D237); forms giving the same instructions are not told apart by the bytes; the memchr body counts '
                          'n down as a signed int (byte agreement only, no claim of portable equivalence); nothing accepted',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict(global_ok=S['global_ok'], statuses=S['statuses'], supported=S['supported'], text_equal_across_forms=S['text_equal_across_forms'],
                          runs={vid: dict(published=S[vid]['published'], failed=S[vid]['failed_compiles'], checks_ok=all(S[vid]['run_checks'].values())) for vid in VIDS}),
                     indent=1))


def main():
    a = sys.argv[1:]
    if a == ['stage']:
        cmd_stage()
    elif a == ['cmd']:
        cmd_cmd()
    elif len(a) == 3 and a[0] == 'collect-ok':
        assert a[1] in VIDS
        runs, exps = commands(a[1])
        st = os.path.join('08_build/runs', RID % a[1], 'stage', '_log', 'status')
        status = [l.split() for l in open(st).read().splitlines()]
        failed = {i: exps[i // 2].split()[1] for i in range(1, len(status), 2) if status[i][1] != '0'}
        ok = V.status_ok(status, len(runs)) and all(status[i][1] == '0' for i in range(0, len(status), 2)) and L.collect_ok(open(a[2]).read(), failed)
        print('failed compiles', failed)
        sys.exit(0 if ok else 1)
    elif len(a) == 2 and a[0] == 'compare':
        cmd_compare(a[1])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
