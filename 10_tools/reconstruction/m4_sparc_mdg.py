#!/usr/bin/env python3
"""m4_sparc_mdg.py -- plan 958 (M4-SPARC-28, D272): byte probe of unix_startup (_startup_early, _startup; __data [0xf011c058, 0xf011c138)).
Iteration pNN: the candidate scratch/p958/iter/pNN/unix_startup.c added at src/machdep/sparc/unix_startup.c to a copy of m3p957-stage, compiled
with the plan 947 SPARC line of the x86 G1X unix_startup.c line with the source moved there (-M and compile), one run m4p958-sparc-pNN.  Judged
with the plan 949 gates and judge (a data unit: __data pinned at 0xf011c058, 1-224 B, the five external variables at 0-16) and l1_sparc; the data
is also checked by content (the four strings at 24/56/96/160, the bytes = the original's prefix; the original's last padding byte reported apart).
07 unchanged; SPARC only; nothing is accepted here.
  python3 10_tools/reconstruction/m4_sparc_mdg.py stage NN | cmd NN | collect-ok NN COLLECT_OUTPUT | compare NN RECORD.json
"""
import sys, os, json, hashlib, collections, re, shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vmunix as V
import m3_sparc_wide as W
import m4_sparc_mdc as MDC
import m4_sparc_mdb as MDB
from m5_sparc_vmkern import obj_symbols

BASE = '08_build/runs/tools/m3p957-stage'
BASE_SHA = '77051edf3d63276904d03f8e49b0ac55f1854564d6e76ee26d3d5b6efb16c0da'
G1X_SHA = 'deaee38697c45688608e96d58892df83eb6420bfb74ced3c90ecffb4a7335cf5'
FP_BASE = '08_build/artifacts/m3p957/tools-post.txt'
MAX_ITER = 8
UNIT, KEY = 'unix_startup', 'L2_183'
X86_SRC = 'src/src/machdep/i386/unix_startup.c'
REL = 'src/machdep/sparc/unix_startup.c'
FUNCS = [('_startup_early', 0xf00aa940, 436), ('_startup', 0xf00aaaf4, 1048)]
DATA = (0xf011c058, tuple(range(1, 225)))
LOCAL = [(n, 'SECT', '__data', True, k) for n, k in (('_nbuf', 0), ('_nmfsbuf', 4), ('_bufpages', 8), ('_debug_init_done', 12), ('_show_space', 16))]
STRINGS = [(24, b'startup_early: no memory'), (56, b'physical memory = %d.%d%d megabytes.\n'), (96, b'using %d buffers containing %d.%d%d megabytes of memory\n'),
           (160, b'available memory = %d.%d%d megabytes. vm_page_free_count = %x\n')]
ORIG_DATA_LEN = 224
REC957 = ('09_validation/reconstruction/m4-sparc-sm-adopt-20261127.json', 'b5cb01b4')


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def vid(nn):
    assert re.match(r'^[0-9]{2}$', nn) and 1 <= int(nn) <= MAX_ITER, nn
    return 'p' + nn


stage = lambda nn: '08_build/runs/tools/m4p958-%s-stage' % vid(nn)
rid = lambda nn: 'm4p958-sparc-%s' % vid(nn)
cand = lambda nn: 'scratch/p958/iter/%s/unix_startup.c' % vid(nn)
out = lambda nn: 'P958%s__%s__%s.o' % (vid(nn), KEY, UNIT)
collect_path = lambda nn: 'scratch/p958/collect-%s.out' % vid(nn)
fp = lambda nn: ('08_build/artifacts/m4p958/%s-tools-pre.txt' % vid(nn), '08_build/artifacts/m4p958/%s-tools-post.txt' % vid(nn))


# ---- pure parts (tested by test_m4_sparc_mdg.py) ----
def commands_from(g1x_text, nn):
    G = [l for l in g1x_text.split('\n') if l.startswith('RUN ') and ' -c ' in l and ' -M ' not in l]
    m = [l for l in G if (' -c %s ' % X86_SRC) in l]
    assert len(m) == 1 and m[0].endswith(' -o stage/%s__%s.o' % (KEY, UNIT)), m
    xl = MDC.sparc_x_line(m[0], out(nn))
    a, b = m[0].split(), xl.split()
    assert len(a) == len(b) and [i for i in range(len(a)) if a[i] != b[i]] == [3, 35, len(a) - 1]
    w = list(b)
    w[w.index('-c') + 1] = 'src/' + REL
    comp = ' '.join(w)
    assert [i for i in range(len(a)) if a[i] != w[i]] == [3, 35, a.index('-c') + 1, len(a) - 1]
    dep = W.dep_line(comp)
    assert dep.split()[-2:] == ['-M', 'src/' + REL]
    return [dep, comp], ['EXPECT ' + out(nn)]


def data_check(db, orig):
    """the object's __data against the original interval: its length, the four strings in place, the bytes = the original's prefix."""
    if db is None:
        return dict(ok=False, length=None)
    strings = all(db[k:k + len(s) + 1] == s + b'\0' for k, s in STRINGS)
    prefix = len(db) <= len(orig) and db == orig[:len(db)]
    return dict(ok=bool(strings and prefix), length=len(db), strings=strings, prefix=prefix, uncovered=len(orig) - len(db) if prefix else None,
                uncovered_zero=prefix and orig[len(db):] == b'\0' * (len(orig) - len(db)))


# ---- file parts ----
def commands(nn):
    assert sha(W.G1X_CMD) == G1X_SHA
    return commands_from(open(W.G1X_CMD).read(), nn)


def base_check():
    m = json.load(open(BASE + '.manifest.json'))
    assert sha(BASE + '.manifest.json') == BASE_SHA and m['plan'] == 957
    w = P.walk(BASE)
    assert w == {e[0]: e[2] for e in m['files']} and REL not in w
    return w


def stage_check(nn):
    bw = base_check()
    m = json.load(open(stage(nn) + '.manifest.json'))
    w = P.walk(stage(nn))
    added = {REL: sha(cand(nn))}
    assert set(w) == set(bw) | set(added) and all(w[k] == bw[k] for k in bw) and w[REL] == added[REL]
    assert m == dict(plan=958, iteration=vid(nn), base=BASE, base_manifest_sha256=BASE_SHA, stage=stage(nn), added=added, sources={REL: cand(nn)})
    return w


def cmd_stage(nn):
    base_check()
    st = stage(nn)
    assert not os.path.exists(st) and os.path.isfile(cand(nn)), st
    shutil.copytree(BASE, st, symlinks=False)
    d = os.path.join(st, REL)
    assert not os.path.exists(d)
    os.makedirs(os.path.dirname(d), exist_ok=True)
    shutil.copyfile(cand(nn), d)
    os.chmod(d, 0o644)
    json.dump(dict(plan=958, iteration=vid(nn), base=BASE, base_manifest_sha256=BASE_SHA, stage=st, added={REL: sha(cand(nn))}, sources={REL: cand(nn)}),
              open(st + '.manifest.json', 'w'), indent=1)
    w = stage_check(nn)
    print('stage', st, len(w), 'added 1')


def cmd_cmd(nn):
    stage_check(nn)
    runs, exps = commands(nn)
    p = os.path.join('08_build/runs/tools', rid(nn) + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 958 (%s): the unix_startup byte-probe candidate compiled for SPARC (the x86 G1X line, source moved), from %s\n' % (vid(nn), stage(nn)))
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def cmd_collect_ok(nn, path):
    runs, exps = commands(nn)
    rdir = os.path.join('08_build/runs', rid(nn))
    status = [l.split() for l in open(os.path.join(rdir, 'stage', '_log', 'status')).read().splitlines()]
    assert V.status_ok(status, len(runs))
    failed = {i: int(status[i][1]) for i in range(len(status)) if status[i][1] != '0'}
    ok = MDC.collect_ok(open(path).read(), failed, {1: exps[0].split()[1]})
    print('collect-ok', ok, 'failed', failed)
    sys.exit(0 if ok else 1)


def run_info(nn, runs, exps):
    rdir = os.path.join('08_build/runs', rid(nn))
    chk = collections.OrderedDict()
    chk['no_FAILED'] = not os.path.exists(os.path.join(rdir, 'FAILED'))
    chk['DONE_id'] = open(os.path.join(rdir, 'DONE')).read().split() == [rid(nn), str(len(runs))]
    exp = open(os.path.join(rdir, 'input.expected')).read()
    chk['inputs'] = open(os.path.join(rdir, 'input.actual')).read() == exp == open(os.path.join(rdir, 'input.actual2')).read()
    chk['input_files_now'] = all(sha(os.path.join(rdir, rel)) == h and os.path.getsize(os.path.join(rdir, rel)) == int(sz)
                                 for h, sz, rel in (l.split(' ') for l in exp.split('\n') if l))
    chk['src_is_stage'] = {l.split(' ')[2][4:]: (l.split(' ')[0], int(l.split(' ')[1])) for l in exp.split('\n') if l and l.split(' ')[2].startswith('src/')} == \
        {k: (h, os.path.getsize(os.path.join(stage(nn), k))) for k, h in P.walk(stage(nn)).items()}
    chk['tools'] = open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read() == open(V.TOOLS_REF).read()
    chk['prepare_src'] = os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == stage(nn)
    chk['regular_only'] = open(os.path.join(rdir, 'nonregular')).read() == '' and open(os.path.join(rdir, 'hardlinks')).read() == ''
    rc = open(os.path.join(rdir, 'run.cmd')).read().split('\n')
    chk['run_line'] = [l for l in rc if l.startswith('RUN ')] == runs and [l for l in rc if l.startswith('EXPECT ')] == exps
    chk['cmd_file'] = open(os.path.join('08_build/runs/tools', rid(nn) + '.cmd')).read().split('\n')[1:-1] == runs + exps
    pub = os.path.isdir(os.path.join(rdir, 'out'))
    base = os.path.join(rdir, 'out' if pub else 'stage')
    status = [l.split() for l in open(os.path.join(base, '_log', 'status')).read().splitlines()]
    chk['status_lines'] = V.status_ok(status, len(runs))
    failed = {i: int(status[i][1]) for i in range(len(status)) if status[i][1] != '0'} if chk['status_lines'] else {}
    if pub:
        man = {}
        for l in open(os.path.join(rdir, 'output.manifest')).read().split('\n'):
            if l.strip():
                h, sz, rel = l.split(' ')
                assert rel not in man
                man[rel] = (h, int(sz))
        outset = sorted(os.path.relpath(os.path.join(dp, f), os.path.join(rdir, 'out')) for dp, ds, fs in os.walk(os.path.join(rdir, 'out')) for f in fs)
        chk['output_manifest'] = (not failed and sorted(x[len('stage/'):] for x in man) == [x for x in outset if x != 'run.json']
                                  and all((sha(os.path.join(rdir, 'out', x[len('stage/'):])), os.path.getsize(os.path.join(rdir, 'out', x[len('stage/'):]))) == man[x] for x in man))
    else:
        files = {os.path.relpath(os.path.join(dp_, f), rdir): (sha(os.path.join(dp_, f)), os.path.getsize(os.path.join(dp_, f)))
                 for dp_, ds, fs in os.walk(os.path.join(rdir, 'stage')) for f in fs}
        chk['stage_manifest'] = V.manifest_ok(open(os.path.join(rdir, 'output.manifest')).read().split('\n'), files)
        chk['failure_shape'] = bool(failed) and os.path.exists(collect_path(nn)) and MDC.collect_ok(open(collect_path(nn)).read(), failed, {1: exps[0].split()[1]})
    return rdir, pub, base, status, chk, failed


def cmd_compare(nn, outp):
    import macho_obj
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    try:
        stage_check(nn)
        S['stage_ok'] = True
    except (AssertionError, KeyError):
        S['stage_ok'] = False
    f2 = [open(x).read() for x in fp(nn)]
    S['fingerprints_ok'] = f2[0] == f2[1] == open(FP_BASE).read()
    orig_data = O.img.read(DATA[0], ORIG_DATA_LEN)
    S['original_ok'] = (MDC.contiguous(FUNCS) and all(O.single(n) == a and O.extent(a) == s for n, a, s in FUNCS)
                        and all(O.single(n) == DATA[0] + k for n, kind, sec, e, k in LOCAL) and all(orig_data[k:k + len(s) + 1] == s + b'\0' for k, s in STRINGS)
                        and orig_data[:24] == b'\0' * 24)
    S['previous_ok'] = sha(REC957[0]).startswith(REC957[1])
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'stage_ok', 'fingerprints_ok', 'original_ok', 'previous_ok'))
    orig_names = {y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT'}
    runs, exps = commands(nn)
    rdir, pub, base, status, chk, failed = run_info(nn, runs, exps)
    run_ok = all(chk.values())
    u = collections.OrderedDict(source=cand(nn), source_sha256=sha(cand(nn)), status_lines=status, failed=failed, run_checks=chk)
    p = os.path.join(base, out(nn))
    dep_ok = run_ok and status[0][1] == '0'
    compiled = run_ok and status[1][1] == '0' and os.path.isfile(p)
    u['dep_stderr'] = open(os.path.join(base, '_log', '00.err'), 'rb').read().decode('latin1')[:3000]
    u['stderr'] = open(os.path.join(base, '_log', '01.err'), 'rb').read().decode('latin1')[:3000]
    if compiled:
        d = open(p, 'rb').read()
        ob = macho_obj.parse(d)
        u['object'] = [p, sha(p)]
        u['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
        syms = obj_symbols(ob)
        u['symbols'] = sorted(syms)
        g = MDB.gates(ob, syms, FUNCS, DATA, LOCAL, orig_names)
        u['gates'] = g
        ds = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__DATA', '__data')]
        u['data'] = data_check(d[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if ds else None, orig_data)
        has_text = any(s['sectname'] == '__text' and s['size'] for s in ob['sections'])
        if has_text:
            c = O.mod.compare(O.img, p, {'__TEXT,__text': FUNCS[0][1], '__DATA,__data': DATA[0]}, None, {'__TEXT,__text'})
            u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
            u['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
            u['sections_l1'] = c.get('sections')
            u['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], image_range=f['image_range'], verdict=f['verdict'],
                                   bytes=f['byte_differences'], refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified'])) for f in c['functions']]
        else:
            u['l1'], u['placements'], u['functions'] = dict(verdict=None, reasons=['no __text']), {}, []
        u.update(MDB.judge(run_ok, dep_ok, True, g, u['l1'], u['placements'], u['functions'], FUNCS, DATA, S['global_ok']))
        if u['supported'] and not u['data']['ok']:
            u['status'], u['supported'] = 'not supported (data content)', False
    else:
        u.update(MDB.judge(run_ok, dep_ok, False, None, None, None, None, FUNCS, DATA, S['global_ok']))
    S[vid(nn)] = u
    S['status'], S['supported'] = u['status'], u['supported']
    here = os.path.dirname(os.path.abspath(__file__))
    files = [BASE + '.manifest.json', stage(nn) + '.manifest.json', FP_BASE, REC957[0], W.G1X_CMD, cand(nn)] + list(fp(nn)) + \
        [os.path.join('08_build/runs/tools', rid(nn) + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'output.manifest')] + \
        ([collect_path(nn)] if os.path.exists(collect_path(nn)) else [])
    json.dump(dict(plan=958, decision='D272', iteration=vid(nn), stage=stage(nn), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']), inputs={x: sha(x) for x in files},
                   tools={n: sha(os.path.join(here, n)) for n in ('m4_sparc_mdg.py', 'm4_sparc_mdb.py', 'm4_sparc_mdc.py', 'm5_sparc_vmunix.py', 'm3_sparc_wide.py', 'm5_sparc_vmkern.py',
                                                                  'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); probe stage only, 07 unchanged; the candidate is 07 x86 text adjusted to the original bytes and '
                          'startup_early written from them; the unit boundary is the plan 944 M2 key row; a supported probe is not an acceptance',
                   summary=S), open(outp, 'w'), indent=1)
    print(json.dumps(dict(global_ok=S['global_ok'], run_ok=run_ok, failed=failed, status=u['status'], sections=u.get('sections'), l1=u.get('l1'),
                          functions=[(f['names'], f['verdict'], f['bytes'], f['refs_differ']) for f in u.get('functions', [])], data=u.get('data'),
                          gates={k: v for k, v in (u.get('gates') or {}).items() if k != 'commons'}, stderr=u['stderr'][:800]), indent=1))


def main():
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == 'stage':
        cmd_stage(a[1])
    elif len(a) == 2 and a[0] == 'cmd':
        cmd_cmd(a[1])
    elif len(a) == 3 and a[0] == 'collect-ok':
        cmd_collect_ok(a[1], a[2])
    elif len(a) == 3 and a[0] == 'compare':
        cmd_compare(a[1], a[2])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
