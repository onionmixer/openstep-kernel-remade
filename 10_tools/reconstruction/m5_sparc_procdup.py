#!/usr/bin/env python3
"""m5_sparc_procdup.py -- plan 927 (M5-SPARC-109): probe of the SPARC form of procdup in vm/vm_unix.c.  The plan 926 object (07 text)
matched 23 of 24 functions; the SPARC original _procdup has two more words after save: call _flush_user_windows_to_stack; nop.
p01 puts an #if sparc arm after the procdup declarations (line 318) with flush_user_windows_to_stack(); (authored from the bytes, D024).
Probe stage only (m3p925-stage + that file); 07 unchanged; SPARC only.  Uses m5_sparc_vmunix (plan 926) without changing it.
  python3 10_tools/reconstruction/m5_sparc_procdup.py stage | cmd | collect-fail-ok COLLECT_OUTPUT | compare RECORD.json
"""
import sys, os, json, shutil, hashlib, collections, re, struct

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vmunix as V
import sparc_reloc
from m5_sparc_vmkern import strip_arms, obj_symbols

BASE = V.BASE                                              # m3p925-stage (checked by V.base_check)
STAGE = '08_build/runs/tools/m5p927-p01-stage'
RID = 'm5p927-sparc-p01'
OUT = 'P927p01__L2_160__vm_unix.o'
TAG = 'plan 927 (SPARC)'
ARM = ['#if\tsparc\t/* %s: the SPARC original _procdup calls _flush_user_windows_to_stack first (0xf008a084); authored from the bytes (D024) */' % TAG,
       '\tflush_user_windows_to_stack();',
       '#endif\t/* %s */' % TAG]
ANCHORS = {312: 'thread_t procdup(child, parent)', 318: '\tboolean_t\tinherit = TRUE;\t/* plan 221.1: variant l1 (s5p199-v2) */', 319: ''}
STAGED_LINES = 727
ADD927 = ('_memcpy', '_simple_lock_try', '_flush_user_windows_to_stack')   # plan 927.2: the first two called by the original (plan 926.8)
DATA0, DATA_LEN = 0xf0111df8, 142                                           # plan 927.1 (_facts2.out)
WARN_LINE = 627                                                             # the kfree warning of the x86 319.err
FP926_POST = ('08_build/artifacts/m5p926/tools-post.txt', '999e65712e5d2fc67aa63da8e766b14f14df8637ee404e6e42ae4bf46995d8e7')
FP927 = ('08_build/artifacts/m5p927/tools-pre.txt', '08_build/artifacts/m5p927/tools-post.txt')
OBJ926 = ('08_build/runs/m5p926-sparc-a00/out/' + V.OUT, '28a82851')
COLLECT = 'scratch/p927/collect-p01.out'
PROCDUP_OFF = 696                                           # offset of _procdup in the unit (sum of the 12 sizes before it)
INSERT_AT = PROCDUP_OFF + 4                                 # after save
FLUSH = '_flush_user_windows_to_stack'
NOP = 0x01000000


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m5_sparc_procdup.py) ----
def edit_p01(main_text):
    """p01: the arm after line 318; strip_arms gives the 07 file back."""
    assert hashlib.sha256(main_text.encode('latin1')).hexdigest() == V.MAIN_SHA, 'pinned 07 main file'
    L = main_text.split('\n')
    assert len(L) == V.MAIN_LINES + 1 and L[-1] == '', 'line count'
    assert all(L[k - 1] == v for k, v in ANCHORS.items()) and main_text.count(ANCHORS[312]) == 1, 'anchors'
    assert 'sparc' not in main_text and TAG not in main_text and FLUSH not in main_text, 'anchors'
    t = '\n'.join(L[:318] + ARM + L[318:])
    back, src = strip_arms(t, 'sparc', TAG)
    assert back == main_text and t.count(TAG) == 2 and t.count('\n') == STAGED_LINES
    return t


def line_map(staged_text):
    """{07 line: staged line} from strip_arms."""
    _, src = strip_arms(staged_text, 'sparc', TAG)
    return {i + 1: s for i, s in enumerate(src)}


def expected_stderr(x86_err, lmap):
    """the x86 stderr with the vm_unix.c line numbers moved by the arm (plan 927.4 #2)."""
    s = x86_err.decode('latin1')
    found = [int(x) for x in re.findall(r'vm_unix\.c:(\d+):', s)]
    assert found == [WARN_LINE] and s.count('warning:') == 1 and 'error' not in s, found
    return re.sub(r'vm_unix\.c:(\d+):', lambda m: 'vm_unix.c:%d:' % lmap[int(m.group(1))], s).encode('latin1')


def expected_symbols(x86, m68k):
    """plan 927.2: the plan 926 expectation (44 undefined, 14 COMMON) + ADD927 as required undefined names."""
    undf, common = V.expected_symbols(x86, m68k)
    assert len(undf) == 44 and len(common) == 14 and not set(ADD927) & set(undf)
    return sorted(set(undf) | set(ADD927)), common


def symbol_gate(x86, m68k, new):
    """as V.symbol_gate with the 927 expectation: external text = the 24 original names at the original offsets; external undefined
    (value 0) = the 47 required names, extra only MILLI; external COMMON exactly; nothing else; no REJECT names; no duplicate."""
    undf, common = expected_symbols(x86, m68k)
    names = [n for n, *_ in new]
    text = sorted((n, v) for n, k, ss, e, v in new if k == 'SECT' and ss == '__text' and e)
    u = sorted(n for n, k, ss, e, v in new if k == 'UNDF' and e and v == 0)
    c = {n: v for n, k, ss, e, v in new if k == 'COMMON' and e}
    other = sorted((n, k, ss, e, v) for n, k, ss, e, v in new
                   if not ((k == 'SECT' and ss == '__text' and e) or (k == 'UNDF' and e and v == 0) or (k == 'COMMON' and e)))
    R = dict(text_ok=text == V.TEXT_PLACES, missing_undefined=sorted(set(undf) - set(u)), extra_undefined=sorted(set(u) - set(undf)),
             common=c, common_expected=common, other=other, rejected=sorted(n for n in names if n in V.REJECT), unique=len(names) == len(set(names)))
    R['ok'] = (R['text_ok'] and not R['missing_undefined'] and all(n in V.MILLI for n in R['extra_undefined']) and c == common
               and not other and not R['rejected'] and R['unique'])
    return R


def data_gate(sections, placements):
    """plan 927.4 #9: __DATA,__data of DATA_LEN at DATA0 (judge asks neither)."""
    sz = [z for s, n, z in sections if (s, n) == ('__DATA', '__data')]
    return dict(size_ok=sz == [DATA_LEN], placement_ok=(placements or {}).get('__DATA,__data') == hex(DATA0))


def verdict(j, dg):
    """the judge result with the data gate on top: a support claim needs the data gate."""
    ok = dg['size_ok'] and dg['placement_ok']
    r = dict(j)
    if j['gates_ok'] and not ok and (j['supported'] or j['text_data_supported']):
        r.update(status='not supported', supported=False, text_data_supported=False, bss_only_unverified=False)
    r['data_gate'] = dg
    return r


def reloc_view(ob, sect, data):
    """{address: (type, target, fixed bits)}: target ('ext', name, addend) or ('sect', 'SEG,sect', offset in that section)."""
    secs = ob['sections']
    syms = ob['symbols']
    out = {}
    for _, r, pair in sparc_reloc.entries(sect['relocs']):
        assert not r['scattered'], 'scattered relocation'
        t = sparc_reloc.type_name(r)
        a = r['address']
        w = struct.unpack('>I', data[sect['offset'] + a:sect['offset'] + a + 4])[0]
        if t in ('HI22', 'LO10'):
            v = sparc_reloc.split_value(t, w, pair)
        elif t in ('WDISP30', 'WDISP22'):
            v = (sect['addr'] + a + sparc_reloc.disp_of(t, w)) & 0xffffffff
        else:
            raise ValueError(t)
        if r['extern']:
            tgt = ('ext', syms[r['symbolnum']]['name'], v)
        else:
            s = secs[r['symbolnum'] - 1]
            tgt = ('sect', '%s,%s' % (s['segname'], s['sectname']), v - s['addr'])
        assert a not in out, ('two relocations at', a)
        out[a] = (t, tgt, w & ~sparc_reloc.MASK[t] & 0xffffffff)
    return out


def shift(o):
    return o + 8 if o >= INSERT_AT else o


def diff_926(old, new):
    """plan 927.2: the new __text = the plan 926 __text with call FLUSH; nop inserted after the save of _procdup; relocated words
    compared by type, fixed bits and target (text targets moved by the insertion); __data equal.  old/new = (parsed, bytes)."""
    (oo, od), (no, nd) = old, new
    sec = lambda o, n: [s for s in o['sections'] if (s['segname'], s['sectname']) == n][0]
    ot, nt = sec(oo, ('__TEXT', '__text')), sec(no, ('__TEXT', '__text'))
    ow = lambda k: struct.unpack('>I', od[ot['offset'] + k:ot['offset'] + k + 4])[0]
    nw = lambda k: struct.unpack('>I', nd[nt['offset'] + k:nt['offset'] + k + 4])[0]
    orv, nrv = reloc_view(oo, ot, od), reloc_view(no, nt, nd)
    bad = []
    if nt['size'] != ot['size'] + 8:
        bad.append(('text size', ot['size'], nt['size']))
    ins = nrv.get(INSERT_AT)
    inserted_ok = (ins is not None and ins[0] == 'WDISP30' and ins[1] == ('ext', FLUSH, 0) and INSERT_AT + 4 not in nrv
                   and nw(INSERT_AT + 4) == NOP)
    for k in range(0, ot['size'], 4):
        m = shift(k)
        a, b = orv.get(k), nrv.get(m)
        if a is None and b is None:
            if ow(k) != nw(m):
                bad.append(('word', k, hex(ow(k)), hex(nw(m))))
        elif a is None or b is None:
            bad.append(('relocation presence', k, a, b))
        else:
            ta = a[1]
            if ta[0] == 'sect' and ta[1] == '__TEXT,__text':
                ta = (ta[0], ta[1], shift(ta[2]))
            if (a[0], ta, a[2]) != b:
                bad.append(('relocation', k, a, b))
    extra = sorted(set(nrv) - {shift(k) for k in orv} - {INSERT_AT})
    if extra:
        bad.append(('extra relocations', extra))
    ods, nds = sec(oo, ('__DATA', '__data')), sec(no, ('__DATA', '__data'))
    data_equal = od[ods['offset']:ods['offset'] + ods['size']] == nd[nds['offset']:nds['offset'] + nds['size']] and not ods['relocs'] and not nds['relocs']
    return dict(ok=inserted_ok and not bad and data_equal, inserted_ok=inserted_ok, data_equal=data_equal, differences=bad[:20], n_differences=len(bad))


# ---- file parts ----
def commands():
    """the plan 926 a00 lines with the output name replaced."""
    r, e = V.commands()['a00']
    runs = [l.replace(V.OUT, OUT) for l in r]
    assert runs[0] == r[0] and runs[1] != r[1] and runs[1].replace(OUT, V.OUT) == r[1] and r[1].count(V.OUT) == 1
    return runs, ['EXPECT ' + OUT]


def stage_check():
    """the probe stage = the base stage with vm_unix.c replaced by edit_p01(07)."""
    bw = V.base_check()
    sm = json.load(open(STAGE + '.manifest.json'))
    vw = P.walk(STAGE)
    want = hashlib.sha256(edit_p01(open(V.MAIN, encoding='latin1').read()).encode('latin1')).hexdigest()
    assert set(vw) == set(bw) and sorted(k for k in vw if vw[k] != bw[k]) == [V.SRC] and vw[V.SRC] == want
    assert sm == dict(plan=927, vid='p01', base=BASE, stage=STAGE, changed={V.SRC: [bw[V.SRC], want]})
    return vw


def cmd_stage():
    bw = V.base_check()
    assert not os.path.exists(STAGE) and not os.path.exists(STAGE + '.manifest.json'), STAGE
    shutil.copytree(BASE, STAGE, symlinks=False)
    p = os.path.join(STAGE, V.SRC)
    n = edit_p01(open(p, encoding='latin1').read())
    os.chmod(p, 0o644)
    with open(p, 'w', encoding='latin1', newline='') as f:
        f.write(n)
    vw = P.walk(STAGE)
    assert set(vw) == set(bw) and sorted(k for k in vw if vw[k] != bw[k]) == [V.SRC]
    json.dump(dict(plan=927, vid='p01', base=BASE, stage=STAGE, changed={V.SRC: [bw[V.SRC], vw[V.SRC]]}), open(STAGE + '.manifest.json', 'w'), indent=1)
    stage_check()
    print('stage', STAGE)


def cmd_cmd():
    stage_check()
    runs, exps = commands()
    p = os.path.join('08_build/runs/tools', RID + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 927 (p01): the plan 926 a00 vm_unix.c -M and compile lines (output name only changed), from the p01 probe stage %s\n' % STAGE)
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def run_info(runs, exps):
    """V.run_info with this run's name and the probe stage as the prepare source (plan 927.4 #1)."""
    rdir = os.path.join('08_build/runs', RID)
    chk = collections.OrderedDict()
    chk['no_FAILED'] = not os.path.exists(os.path.join(rdir, 'FAILED'))
    chk['DONE_id'] = open(os.path.join(rdir, 'DONE')).read().split() == [RID, str(len(runs))]
    exp = open(os.path.join(rdir, 'input.expected')).read()
    chk['inputs'] = open(os.path.join(rdir, 'input.actual')).read() == exp == open(os.path.join(rdir, 'input.actual2')).read()
    chk['input_files_now'] = all(sha(os.path.join(rdir, rel)) == h and os.path.getsize(os.path.join(rdir, rel)) == int(sz)
                                 for h, sz, rel in (l.split(' ') for l in exp.split('\n') if l))
    chk['tools'] = open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read() == open(V.TOOLS_REF).read()
    chk['prepare_src'] = os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == STAGE
    chk['regular_only'] = open(os.path.join(rdir, 'nonregular')).read() == '' and open(os.path.join(rdir, 'hardlinks')).read() == ''
    rc = open(os.path.join(rdir, 'run.cmd')).read().split('\n')
    chk['run_line'] = [l for l in rc if l.startswith('RUN ')] == runs and [l for l in rc if l.startswith('EXPECT ')] == exps
    chk['cmd_file'] = open(os.path.join('08_build/runs/tools', RID + '.cmd')).read().split('\n')[1:-1] == runs + exps
    pub = os.path.isdir(os.path.join(rdir, 'out'))
    logd = os.path.join(rdir, 'out' if pub else 'stage', '_log')
    status = [l.split() for l in open(os.path.join(logd, 'status')).read().splitlines()]
    chk['status_lines'] = V.status_ok(status, len(runs))
    if pub:
        man = {}
        for l in open(os.path.join(rdir, 'output.manifest')).read().split('\n'):
            if l.strip():
                h, sz, rel = l.split(' ')
                assert rel not in man, ('duplicate manifest entries', rel)
                man[rel] = (h, int(sz))
        outset = sorted(os.path.relpath(os.path.join(dp, f), os.path.join(rdir, 'out')) for dp, ds, fs in os.walk(os.path.join(rdir, 'out')) for f in fs)
        chk['output_manifest'] = (sorted(x[len('stage/'):] for x in man) == [x for x in outset if x != 'run.json']
                                  and all((sha(os.path.join(rdir, 'out', x[len('stage/'):])), os.path.getsize(os.path.join(rdir, 'out', x[len('stage/'):]))) == man[x] for x in man)
                                  and all('stage/' + e.split()[1] in man for e in exps))
    logs = {k: dict(err=sha(os.path.join(logd, '%02d.err' % k)), out=sha(os.path.join(logd, '%02d.out' % k))) for k in range(len(status))}
    return rdir, pub, logd, status, chk, logs


def cmd_compare(out):
    import macho_obj
    assert out.endswith('.json') and not os.path.exists(out), out
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['main_sha_ok'] = sha(V.MAIN) == V.MAIN_SHA and open(V.MAIN, encoding='latin1').read().count('\n') == V.MAIN_LINES
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    try:
        stage_check()
        S['stages_ok'] = True
    except AssertionError:
        S['stages_ok'] = False
    S['references_ok'] = (all(sha(p) == h for p, h in (V.X86_OBJ, V.X86_ERR, V.M68K_OBJ, V.M68K_ERR, FP926_POST))
                          and sha(OBJ926[0]).startswith(OBJ926[1]))
    fp = [open(x).read() for x in FP927]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP926_POST[0]).read()
    S['global_ok'] = all(S[k] for k in ('main_sha_ok', 'image_sha_ok', 'stages_ok', 'references_ok', 'fingerprints_ok'))
    runs, exps = commands()
    rdir, pub, logd, status, chk, logs = run_info(runs, exps)
    R = collections.OrderedDict(run=RID, published=pub, status=status, logs=logs)
    compiled = pub and status == [['00', '0'], ['01', '0']]
    if not compiled:
        chk['compile_failure_shape'] = (not pub and len(status) == 2 and status[0] == ['00', '0'] and status[1][1] != '0')
        sdir = os.path.join(rdir, 'stage')
        files = {os.path.relpath(os.path.join(dp_, f), rdir): (sha(os.path.join(dp_, f)), os.path.getsize(os.path.join(dp_, f)))
                 for dp_, ds, fs in os.walk(sdir) for f in fs}
        chk['stage_manifest'] = V.manifest_ok(open(os.path.join(rdir, 'output.manifest')).read().split('\n'), files)
        chk['collect_output'] = V.collect_fail_ok(open(COLLECT).read(), 1, OUT)
    R['run_checks'] = chk
    run_ok = all(chk.values())
    staged = open(os.path.join(STAGE, V.SRC), encoding='latin1').read()
    err = open(os.path.join(logd, '01.err'), 'rb').read()
    dep = open(os.path.join(logd, '00.out'), 'rb').read().decode('latin1')
    R['stderr'] = err.decode('latin1')
    R['diagnostic_expectations'] = dict(stderr_equals_x86_moved=err == expected_stderr(open(V.X86_ERR[0], 'rb').read(), line_map(staged)),
                                        dep_stderr_empty=open(os.path.join(logd, '00.err'), 'rb').read() == b'',
                                        dep_lists_source='src/src/vm/vm_unix.c' in dep.replace('\\', ' ').split())
    if compiled:
        p = os.path.join(rdir, 'out', OUT)
        R['object'] = [p, sha(p)]
        nd = open(p, 'rb').read()
        ob = macho_obj.parse(nd)
        R['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
        R['section_kind'] = V.section_kind(R['sections'])
        X = obj_symbols(macho_obj.parse(open(V.X86_OBJ[0], 'rb').read()))
        M = obj_symbols(macho_obj.parse(open(V.M68K_OBJ[0], 'rb').read()))
        R['symbols'] = symbol_gate(X, M, obj_symbols(ob))
        pl = O.mod.placements_from_image(O.img, p)
        c = O.mod.compare(O.img, p, pl, None, set(pl))
        R['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
        R['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
        sname = {s['index']: '%s,%s' % (s['segname'], s['sectname']) for s in ob['sections']}
        R['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], verdict=f['verdict'], bytes=f['byte_differences'],
                               refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified']), data_sections=V.section_names(f['data_sections'], sname))
                          for f in c['functions']]
        j = V.judge(run_ok, True, R['symbols']['ok'], R['section_kind'], R['l1'], R['placements'], R['functions'], S['global_ok'])
        R.update(verdict(j, data_gate(R['sections'], R['placements'])))
        od = open(OBJ926[0], 'rb').read()
        R['against_926'] = diff_926((macho_obj.parse(od), od), (ob, nd))
        if not R['supported']:
            fr = P.func_report(O, p, None)
            R['func_report'] = {n: dict(size=x['size'], extent=x['extent'], verdict=x['verdict'], status=x['status'], bytes=x['byte_differences'],
                                        refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified'])) for n, x in sorted(fr.items())}
    else:
        R.update(V.judge(run_ok, False, False, 'other', None, None, None, S['global_ok']))
    S['p01'] = R
    # the residue ledger: a supported probe is not an acceptance (plan 927.4 #12)
    units = collections.OrderedDict([('kern_xxx', 'OBJECT_MATCH'), ('mach_process', 'not compiled'), ('kalloc', 'CODE+BSS_INFERRED'),
                                     ('ns_timer', 'CODE+BSS_INFERRED'), ('vm_unix', 'probe supported, not accepted' if R['supported'] else 'probe ' + R['status'])])
    S['residue'] = dict(units=units, counts=dict(collections.Counter(units.values())), total=5)
    S['expected'] = bool(S['global_ok'] and R['supported'])
    here = os.path.dirname(os.path.abspath(__file__))
    files = [BASE + '.manifest.json', STAGE + '.manifest.json', os.path.join(STAGE, V.SRC), V.MAIN, V.X86_OBJ[0], V.X86_ERR[0], V.M68K_OBJ[0], V.M68K_ERR[0],
             FP926_POST[0], OBJ926[0]] + list(FP927)
    files += [os.path.join('08_build/runs/tools', RID + '.cmd'), os.path.join('08_build/runs', RID, 'run.cmd'), os.path.join('08_build/runs', RID, 'output.manifest')]
    if not compiled:
        files.append(COLLECT)
    json.dump(dict(plan=927, base=BASE, stage=STAGE, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']), inputs={x: sha(x) for x in files},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_procdup.py', 'm5_sparc_vmunix.py', 'm3_sparc_wide.py', 'm5_sparc_vmkern.py',
                                                                  'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); probe stage only, 07 unchanged, no overlay; the call line is authored from the '
                          'original bytes (D024; no reference text has the name); byte agreement does not fix the original spelling (an extern '
                          'declaration or its absence is not visible in the bytes)',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict(global_ok=S['global_ok'], status=R['status'], supported=R['supported'], l1=R.get('l1'), placements=R.get('placements'),
                          sections=R.get('sections'), symbols_ok=R.get('symbols', {}).get('ok'), data_gate=R.get('data_gate'),
                          against_926=R.get('against_926'), diagnostic=R['diagnostic_expectations'], residue=S['residue']['counts'],
                          expected=S['expected'], func_report=R.get('func_report')), indent=1))


def main():
    a = sys.argv[1:]
    if a == ['stage']:
        cmd_stage()
    elif a == ['cmd']:
        cmd_cmd()
    elif len(a) == 2 and a[0] == 'collect-fail-ok':
        sys.exit(0 if V.collect_fail_ok(open(a[1]).read(), 1, OUT) else 1)
    elif len(a) == 2 and a[0] == 'compare':
        cmd_compare(a[1])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
