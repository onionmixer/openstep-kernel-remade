#!/usr/bin/env python3
"""m4_sparc_sccs.py -- plan 934 (M4-SPARC-4, D241): probe of the Sun SCCS __data string of the SPARC _strncat.  One candidate s01 =
the 07 strncat.c with one line `static char sccsid[] = "@(#)strncat.c 1.5 88/02/08 SMI";` (the string content from the original bytes at
__DATA,__data 0xf010a7a0; name, static, place and guards are choices the bytes do not fix), in its own probe stage (m3p930-stage + that
file), compiled with the plan 932 k (D183) line.  Judged with __text pinned by symbol at 0xf0005ee8 and __data given at 0xf010a7a0, the
data inside the 32 B hole before 0xf010a7c0, and the __text equal to the plan 932 k object.  07 unchanged; nothing accepted.  Uses
m4_sparc_libc (plan 932) and m4_sparc_libc2 (plan 933) without changing them.
  python3 10_tools/reconstruction/m4_sparc_sccs.py stage | cmd | collect-ok COLLECT_OUTPUT | compare RECORD.json
"""
import sys, os, json, hashlib, collections, shutil, struct

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vmunix as V
import m3_sparc_wide as W
import m4_sparc_libc as L
import m4_sparc_libc2 as A
from m5_sparc_vmkern import obj_symbols

BASE, BASE_SHA = L.STAGE, L.STAGE_SHA                       # m3p930-stage
VID = 's01'
STAGE = '08_build/runs/tools/m4p934-s01-stage'
RID = 'm4p934-sparc-s01'
COLLECT = 'scratch/p934/collect-s01.out'
UNIT = [u for u in L.UNITS if u[0] == 'strncat'][0]
STEM, KEY, NAME, TEXT_ADDR, TEXT_SIZE, MSHA, XSHA = UNIT
OUT = 'P934s01__%s__%s.o' % (KEY, STEM)
FP_BASE = ('08_build/artifacts/m4p933/tools-post.txt', '999e65712e5d2fc67aa63da8e766b14f14df8637ee404e6e42ae4bf46995d8e7')
FP934 = ('08_build/artifacts/m4p934/tools-pre.txt', '08_build/artifacts/m4p934/tools-post.txt')
TAG = 'plan 934 (SPARC)'
SCCS = '@(#)strncat.c 1.5 88/02/08 SMI'
LINE = ('static char sccsid[] = "%s";\t/* %s: the SPARC original\'s __data string at 0xf010a7a0 (bytes, D024/D241) */' % (SCCS, TAG))
ANCHOR = ' */\n\n\nchar *\nstrncat('
DATA_ADDR, HOLE_END = 0xf010a7a0, 0xf010a7c0
DATA_SIZES = (31, 32)
NEXT_REFS = [0xf0006fb4, 0xf00070dc, 0xf00070f4, 0xf0007144, 0xf000720c]     # code referencing 0xf010a7c0 (plan 934.1)
DATA_ORDER = ('09_validation/reconstruction/m2-sparc-data-order-20261113.json', '4faa5eeaf26e29c78b264686b5a1ecc6eafad48dc57401c223a1dfeeb4dda300')
REC932 = ('09_validation/reconstruction/m4-sparc-libc-932-20261121.json', '8f7085ac4303587689a7d4bdefa14c1ae75533e843b0cc71d365f737e7cb1152')
OBJ932 = ('08_build/runs/m4p932-sparc-k/stage/P932k__L2_016__strncat.o', 'ad9b61e5b968872c38dd56e95c14758b88c7d938cf9f407a18dbcfd6d6ade1d7')
MH_OBJECT = 1


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m4_sparc_sccs.py) ----
def edit(text):
    """the s01 candidate text made from the pinned 07 strncat.c text."""
    assert hashlib.sha256(text.encode('latin1')).hexdigest() == MSHA, 'pinned 07 file'
    assert TAG not in text and 'sccsid' not in text and text.count(ANCHOR) == 1
    t = text.replace(ANCHOR, ' */\n\n' + LINE + '\n\nchar *\nstrncat(', 1)
    assert t.count(TAG) == 1 and t.count('\n') == text.count('\n') + 1
    return t


def gates(ob, syms):
    """MH_OBJECT; the set of sections = {__TEXT,__text 96, __DATA,__data N (31 or 32)} (order recorded, not gated);
    non-STABS symbols = {(_strncat, SECT, __text, external, 0), (_sccsid, SECT, __data, local, 0)}."""
    secs = [(s['segname'], s['sectname'], s['size']) for s in ob['sections']]
    names = sorted((a, b) for a, b, c in secs)
    size = dict(((a, b), c) for a, b, c in secs)
    ok = (len(secs) == 2 and names == [('__DATA', '__data'), ('__TEXT', '__text')]
          and size[('__TEXT', '__text')] == TEXT_SIZE and size[('__DATA', '__data')] in DATA_SIZES)
    return dict(mh_object=ob['filetype'] == MH_OBJECT, sections_ok=ok,
                data_size=size.get(('__DATA', '__data')) if names.count(('__DATA', '__data')) == 1 else None,
                symbols_ok=sorted(syms) == [('_sccsid', 'SECT', '__data', False, 0), (NAME, 'SECT', '__text', True, 0)])


def l1_ok(l1):
    """the L1 conditions of plan 934.3 on the summary made by l1_summary."""
    f = l1['functions']
    d = l1['sections'].get('__DATA,__data', {})
    return (l1['verdict'] == 'OBJECT_MATCH' and l1['reasons'] == []
            and l1['placements'] == {'__TEXT,__text': hex(TEXT_ADDR), '__DATA,__data': hex(DATA_ADDR)}
            and len(f) == 1 and f[0]['names'] == [NAME] and f[0]['range'] == [0, TEXT_SIZE]
            and f[0]['image_range'] == [TEXT_ADDR, TEXT_ADDR + TEXT_SIZE] and f[0]['verdict'] == 'MATCH' and f[0]['bytes'] == 0
            and f[0]['refs_differ'] == 0 and f[0]['refs_unverified'] == 0
            and d.get('placement') == 'given by user' and d.get('byte_differences') == 0 and d.get('references') == 0
            and d.get('refs_differ') == 0 and d.get('refs_unverified') == 0)


def judge(run_state, global_ok, g, l1, text_equal, name_pl):
    """run_state: 'ok' (published, all checks), 'compile failed' (unpublished, only the compile line failed, the plan 933 exception),
    'bad' (anything else)."""
    assert run_state in ('ok', 'compile failed', 'bad')
    if not global_ok or run_state == 'bad':
        return dict(status='invalid', supported=False)
    if run_state == 'compile failed':
        return dict(status='compile failed', supported=False)
    if not (g['mh_object'] and g['sections_ok'] and g['symbols_ok']):
        return dict(status='invalid', supported=False)
    hole = DATA_ADDR + g['data_size'] <= HOLE_END
    sup = l1_ok(l1) and hole and text_equal is True and name_pl == {'__TEXT,__text': hex(TEXT_ADDR)}
    return dict(status='supported (text and __data)' if sup else 'not supported', supported=sup, hole_ok=hole)


def src_entries(expected_text):
    """{path under src/: (sha, size)} from the kr_run input.expected text."""
    out = {}
    for l in expected_text.split('\n'):
        if not l:
            continue
        h, sz, rel = l.split(' ')
        if rel.startswith('src/'):
            assert rel[4:] not in out
            out[rel[4:]] = (h, int(sz))
    return out


# ---- file parts ----
def stage_check():
    bw = A.base_check()
    sm = json.load(open(STAGE + '.manifest.json'))
    vw = P.walk(STAGE)
    want = {L.SRC(STEM): hashlib.sha256(edit(open('07_kernel/' + L.SRC(STEM), encoding='latin1').read()).encode('latin1')).hexdigest()}
    assert set(vw) == set(bw) and sorted(k for k in vw if vw[k] != bw[k]) == sorted(want) and all(vw[k] == h for k, h in want.items())
    assert sm == dict(plan=934, vid=VID, base=BASE, stage=STAGE, changed={k: [bw[k], want[k]] for k in sorted(want)})
    return vw


def cmd_stage():
    bw = A.base_check()
    assert not os.path.exists(STAGE) and not os.path.exists(STAGE + '.manifest.json')
    shutil.copytree(BASE, STAGE, symlinks=False)
    p = os.path.join(STAGE, L.SRC(STEM))
    n = edit(open(p, encoding='latin1').read())
    os.chmod(p, 0o644)
    with open(p, 'w', encoding='latin1', newline='') as f:
        f.write(n)
    vw = P.walk(STAGE)
    ch = sorted(k for k in vw if vw[k] != bw[k])
    json.dump(dict(plan=934, vid=VID, base=BASE, stage=STAGE, changed={k: [bw[k], vw[k]] for k in ch}), open(STAGE + '.manifest.json', 'w'), indent=1)
    stage_check()
    print('stage', STAGE, ch)


def commands():
    X = L.x86_lines()
    kr, ke = L.commands('k')
    c = L.sparc_libc_line(X[STEM], 'k', OUT)
    assert c.replace(OUT, L.OUT('k', KEY, STEM)) in kr and c.count(OUT) == 1
    return [W.dep_line(c), c], ['EXPECT ' + OUT]


def cmd_cmd():
    stage_check()
    runs, exps = commands()
    p = os.path.join('08_build/runs/tools', RID + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 934 (%s): strncat.c of the probe stage %s (+ the SCCS array), -M then compile with the plan 932 k (D183) flags\n' % (VID, STAGE))
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def run_info(runs, exps):
    """the plan 933 run checks with this run's name, probe stage and collect output, plus the copied source tree = the probe stage."""
    rdir = os.path.join('08_build/runs', RID)
    chk = collections.OrderedDict()
    chk['no_FAILED'] = not os.path.exists(os.path.join(rdir, 'FAILED'))
    chk['DONE_id'] = open(os.path.join(rdir, 'DONE')).read().split() == [RID, str(len(runs))]
    exp = open(os.path.join(rdir, 'input.expected')).read()
    chk['inputs'] = open(os.path.join(rdir, 'input.actual')).read() == exp == open(os.path.join(rdir, 'input.actual2')).read()
    chk['input_files_now'] = all(sha(os.path.join(rdir, rel)) == h and os.path.getsize(os.path.join(rdir, rel)) == int(sz)
                                 for h, sz, rel in (l.split(' ') for l in exp.split('\n') if l))
    chk['src_is_stage'] = src_entries(exp) == {k: (h, os.path.getsize(os.path.join(STAGE, k))) for k, h in P.walk(STAGE).items()}
    chk['tools'] = open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read() == open(V.TOOLS_REF).read()
    chk['prepare_src'] = os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == STAGE
    chk['regular_only'] = open(os.path.join(rdir, 'nonregular')).read() == '' and open(os.path.join(rdir, 'hardlinks')).read() == ''
    rc = open(os.path.join(rdir, 'run.cmd')).read().split('\n')
    chk['run_line'] = [l for l in rc if l.startswith('RUN ')] == runs and [l for l in rc if l.startswith('EXPECT ')] == exps
    chk['cmd_file'] = open(os.path.join('08_build/runs/tools', RID + '.cmd')).read().split('\n')[1:-1] == runs + exps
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
        chk['failure_shape'] = bool(failed) and L.collect_ok(open(COLLECT).read(), failed)
    state = 'bad' if not all(chk.values()) else ('compile failed' if failed else ('ok' if pub else 'bad'))
    return rdir, pub, base, status, chk, failed, state


def original_facts(O):
    """plan 934.1 facts re-read from the image and the pinned M2 record."""
    raw = open(P.IMG['sparc'], 'rb').read()
    d = [s for s in O.img.o['sections'] if (s['segname'], s['sectname']) == ('__DATA', '__data')][0]
    s = SCCS.encode() + b'\0'
    off = d['offset'] + DATA_ADDR - d['addr']
    dd = raw[d['offset']:d['offset'] + d['size']]
    F = collections.OrderedDict()
    F['strncat'] = O.single(NAME) == TEXT_ADDR and O.extent(TEXT_ADDR) == TEXT_SIZE
    F['string_once_at'] = raw.count(SCCS.encode()) == 1 and raw[off:off + len(s)] == s
    F['pad_zero'] = raw[off + len(s):off + HOLE_END - DATA_ADDR] == b'\0' * (HOLE_END - DATA_ADDR - len(s))
    F['no_pointer'] = struct.pack('>I', DATA_ADDR) not in dd
    F['data_order_record'] = sha(DATA_ORDER[0]) == DATA_ORDER[1]
    r = json.load(open(DATA_ORDER[0]))
    refs = sorted({int(x[0], 16) for x in r['references'] if int(x[2], 16) == HOLE_END})
    F['next_refs'] = refs == NEXT_REFS
    F['no_refs_into_hole'] = not any(DATA_ADDR <= int(x[2], 16) < HOLE_END for x in r['references'])
    return F


def l1_summary(c):
    sec = {}
    for k, e in c['sections'].items():
        sec[k] = {x: e.get(x) for x in ('index', 'placement', 'size', 'address', 'byte_differences', 'first_differences', 'references', 'refs_differ', 'refs_unverified')}
    return dict(verdict=c['object_verdict'], reasons=c['object_reasons'], sections=sec,
                placements={k: (hex(x) if x is not None else None) for k, x in c['placements'].items()},
                functions=[dict(names=f['names'], section=f['section'], range=f['object_range'], image_range=f['image_range'], verdict=f['verdict'],
                                bytes=f['byte_differences'], refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified'])) for f in c['functions']])


def cmd_compare(out):
    import macho_obj
    assert out.endswith('.json') and not os.path.exists(out), out
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    try:
        stage_check()
        S['stage_ok'] = True
    except AssertionError:
        S['stage_ok'] = False
    S['references_ok'] = sha(L.X86_OBJ(KEY, STEM)) == XSHA and sha(FP_BASE[0]) == FP_BASE[1] and sha(REC932[0]) == REC932[1] and sha(OBJ932[0]) == OBJ932[1]
    r932 = json.load(open(REC932[0]))
    S['record932_object'] = r932['summary']['k']['units'][STEM]['object'] == list(OBJ932)
    fp = [open(x).read() for x in FP934]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP_BASE[0]).read()
    S['original'] = original_facts(O)
    S['original_ok'] = all(S['original'].values())
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'stage_ok', 'references_ok', 'record932_object', 'fingerprints_ok', 'original_ok'))
    runs, exps = commands()
    rdir, pub, base, status, chk, failed, state = run_info(runs, exps)
    R = collections.OrderedDict(run=RID, stage=STAGE, published=pub, status=status, run_checks=chk, failed_compiles=failed, run_state=state)
    u = collections.OrderedDict()
    p = os.path.join(base, OUT)
    u['stderr'] = open(os.path.join(base, '_log', '01.err'), 'rb').read().decode('latin1')
    u['dep_stderr_empty'] = open(os.path.join(base, '_log', '00.err'), 'rb').read() == b''
    if state == 'ok' and os.path.isfile(p):
        d = open(p, 'rb').read()
        ob = macho_obj.parse(d)
        u['object'] = [p, sha(p)]
        u['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
        syms = obj_symbols(ob)
        u['symbols'] = sorted(syms)
        g = gates(ob, syms)
        u['gates'] = g
        d932 = open(OBJ932[0], 'rb').read()
        tw, tw932 = A.text_words(ob, d), A.text_words(macho_obj.parse(d932), d932)
        u['text_sha256'] = hashlib.sha256(tw).hexdigest() if tw is not None else None
        u['text_equal_932k'] = tw is not None and tw == tw932
        ds = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__DATA', '__data')]
        u['data_hex'] = d[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']].hex() if len(ds) == 1 else None
        pl = O.mod.placements_from_image(O.img, p)
        u['placement_from_name'] = {k: hex(v) for k, v in pl.items()}
        pin = {'__TEXT,__text': TEXT_ADDR, '__DATA,__data': DATA_ADDR}
        c = O.mod.compare(O.img, p, dict(pin), None, {'__TEXT,__text'})
        u['l1'] = l1_summary(c)
        u.update(judge(state, S['global_ok'], g, u['l1'], u['text_equal_932k'], u['placement_from_name']))
    else:
        u.update(judge(state if state != 'ok' else 'bad', S['global_ok'], None, None, None, None))
    R['unit'] = u
    S[VID] = R
    S['status'] = u['status']
    S['supported'] = u['supported']
    here = os.path.dirname(os.path.abspath(__file__))
    files = [BASE + '.manifest.json', W.G1X_CMD, FP_BASE[0]] + list(FP934) + ['07_kernel/' + L.SRC(STEM), L.X86_OBJ(KEY, STEM), DATA_ORDER[0], REC932[0], OBJ932[0],
                                                                            STAGE + '.manifest.json', os.path.join(STAGE, L.SRC(STEM)),
                                                                            os.path.join('08_build/runs/tools', RID + '.cmd'), os.path.join(rdir, 'run.cmd'),
                                                                            os.path.join(rdir, 'output.manifest')]
    if os.path.exists(COLLECT):
        files.append(COLLECT)
    json.dump(dict(plan=934, decision='D241', candidate=VID, stage_base=BASE, stage=STAGE, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   candidate_line=LINE, inputs={x: sha(x) for x in files},
                   tools={n: sha(os.path.join(here, n)) for n in ('m4_sparc_sccs.py', 'm4_sparc_libc2.py', 'm4_sparc_libc.py', 'm5_sparc_vmunix.py', 'm3_sparc_wide.py',
                                                                  'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); probe stage only, 07 unchanged; the __data placement is given at the string\'s own '
                          'address, so the result is byte, size and hole agreement there, not an independent proof of the placement or that the string '
                          'belongs to the strncat unit; the name sccsid, static, place and guards are not fixed by the bytes; the Sun string in source is '
                          'the user\'s licence decision (D241); nothing accepted',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict(global_ok=S['global_ok'], original=S['original'], run_state=state, run_checks_ok=all(chk.values()), published=pub,
                          status=u['status'], supported=u['supported'], gates=u.get('gates'), sections=u.get('sections'), symbols=u.get('symbols'),
                          text_equal_932k=u.get('text_equal_932k'), data_hex=u.get('data_hex'), l1=u.get('l1', {}).get('verdict'),
                          l1_reasons=u.get('l1', {}).get('reasons')), indent=1))


def main():
    a = sys.argv[1:]
    if a == ['stage']:
        cmd_stage()
    elif a == ['cmd']:
        cmd_cmd()
    elif len(a) == 2 and a[0] == 'collect-ok':
        runs, exps = commands()
        st = os.path.join('08_build/runs', RID, 'stage', '_log', 'status')
        status = [l.split() for l in open(st).read().splitlines()]
        failed = {i: exps[i // 2].split()[1] for i in range(1, len(status), 2) if status[i][1] != '0'}
        ok = V.status_ok(status, len(runs)) and all(status[i][1] == '0' for i in range(0, len(status), 2)) and L.collect_ok(open(a[1]).read(), failed)
        print('failed compiles', failed)
        sys.exit(0 if ok else 1)
    elif len(a) == 2 and a[0] == 'compare':
        cmd_compare(a[1])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
