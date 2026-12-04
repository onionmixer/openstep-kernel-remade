#!/usr/bin/env python3
"""m4_sparc_c3.py -- plan 960 (M4-SPARC-30, D274): byte probe of the two small M4-c3 assembly pieces of the SPARC middle range, each as one
assembly file generated from the original bytes: EventShmemLock [0xf00c2e30, 0xf00c2e6c) (_ev_lock, _ev_unlock, _ev_try_lock) at
src/bsd/dev/sparc/EventShmemLock.s and the zs piece [0xf00bb4d0, 0xf00bb570) (_zsintr_hi, _setzssoft, _clrzssoft, _zszread, _zszwrite) at
src/machdep/sparc/zsasm.s.  The generator takes a range: the plan 942/945 decoder and address-pair rule (m4_sparc_midasm.decode, uses_of;
m4_sparc_locore.name_at; m4_sparc_fronttail label/simm13/ALU/MEM; not changed), no strings or zero words.  Stage = m3p959-stage + the two
files; per unit a -M line and the kernel libc line of m3p959-cc with the source and output changed; one run m4p960-sparc-pNN.  Judged per unit
with the plan 945 gates and judge (range-parameterized) and l1_sparc (__text pinned at the unit start).  07 unchanged; nothing is accepted here.
  python3 10_tools/reconstruction/m4_sparc_c3.py gen NN | stage NN | cmd NN | compare NN RECORD.json
"""
import sys, os, json, hashlib, collections, shutil, struct, re

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vmunix as V
import m3_sparc_wide as W
import m4_sparc_fronttail as F
import m4_sparc_locore as LC
import m4_sparc_midasm as MA
from m5_sparc_vmkern import obj_symbols

UNITS = [dict(unit='EventShmemLock', rel='src/bsd/dev/sparc/EventShmemLock.s', lo=0xf00c2e30, hi=0xf00c2e6c,
              names=['_ev_lock', '_ev_unlock', '_ev_try_lock'], next='_lebufidentify',
              what='event-system shared memory locks (ev_lock, ev_unlock, ev_try_lock)'),
         dict(unit='zsasm', rel='src/machdep/sparc/zsasm.s', lo=0xf00bb4d0, hi=0xf00bb570,
              names=['_zsintr_hi', '_setzssoft', '_clrzssoft', '_zszread', '_zszwrite'], next='_fbopen',
              what='zs serial high-level interrupt, soft-interrupt set and clear, and zs register read and write')]
KMIN, KMAX = LC.KMIN, LC.KMAX
BASE = '08_build/runs/tools/m3p959-stage'
BASE_SHA = 'f92f8460'
BASE_RUN = '08_build/runs/m3p959-cc'
KOUT = 'stage/V959__L2_010__strchr.o'
KSRC = 'src/src/machdep/i386/libc/strchr.c'
FP_BASE = '08_build/artifacts/m3p959/tools-post.txt'
MAX_ITER = 8
RT_PAIR, RT_HI22, RT_LO10, RT_WDISP22, RT_WDISP30 = MA.RT_PAIR, MA.RT_HI22, MA.RT_LO10, MA.RT_WDISP22, MA.RT_WDISP30


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m4_sparc_c3.py) ----
def plan_refs(words, lo, ext_syms):
    """{index: text} for the address-pair words and the branch/call words; labels; undefined names; expected relocation sites {offset: type}
    (primary entries, no PAIR); pair uses.  No data words in the range.  ext_syms: (sorted addresses, {address: [names]}) outside the range."""
    addrs, order = ext_syms
    end = lo + 4 * len(words)
    labels, texts, undef, relocs, pair_count = set(), {}, set(), {}, 0

    def target(x):
        if lo <= x < end:
            assert x % 4 == 0, ('in-range target not an instruction', hex(x))
            labels.add(x)
            return F.label(x)
        nm, off = LC.name_at(addrs, order, x)
        undef.add(nm)
        return nm if off == 0 else '%s+%d' % (nm, off)

    for i, x in enumerate(words):
        t, k, tg = MA.decode(x, lo + 4 * i)
        if k in ('branch', 'call'):
            texts[i] = '%s %s' % (t, target(tg))
            if not (lo <= tg < end):
                relocs[4 * i] = RT_WDISP30 if k == 'call' else RT_WDISP22
        if k == 'sethi' and KMIN <= tg < KMAX:
            us = MA.uses_of(words, i)
            rd = F.REG[(x >> 25) & 31]
            if not us:
                texts[i] = 'sethi %%hi(0x%x),%s' % (tg, rd)
                continue
            first = None
            for j in us:
                y = words[j]
                full = tg + F.simm13(y)
                assert full & ~0x3ff == tg and F.simm13(y) == full & 0x3ff, ('use is not %lo', hex(lo + 4 * j))
                T = target(full)
                first = first or T
                rs1, rdy = F.REG[(y >> 14) & 31], F.REG[(y >> 25) & 31]
                op, op3 = y >> 30, (y >> 19) & 0x3f
                if op == 2 and op3 == 0x38:
                    texts[j] = 'jmpl %s+%%lo(%s),%s' % (rs1, T, rdy)
                elif op == 2 and op3 in F.ALU:
                    texts[j] = '%s %s,%%lo(%s),%s' % (F.ALU[op3], rs1, T, rdy)
                elif op == 3 and op3 in F.MEM:
                    texts[j] = ('%s %s,[%s+%%lo(%s)]' % (F.MEM[op3], rdy, rs1, T) if op3 in LC.STORE else '%s [%s+%%lo(%s)],%s' % (F.MEM[op3], rs1, T, rdy))
                else:
                    raise AssertionError(('use kind', hex(lo + 4 * j), hex(y)))
                assert 4 * j not in relocs, hex(lo + 4 * j)
                relocs[4 * j] = RT_LO10
                pair_count += 1
            texts[i] = 'sethi %%hi(%s),%s' % (first, rd)
            relocs[4 * i] = RT_HI22
    return texts, labels, undef, relocs, pair_count


def generate(u, words, ext_syms, syms):
    """(source, undefined names, expected relocation sites, pair uses) of one unit.  syms: [(name, address)] of the original symbols in range."""
    lo = u['lo']
    texts, labels, undef, relocs, pairs = plan_refs(words, lo, ext_syms)
    names = collections.defaultdict(list)
    for nm, a in syms:
        names[a].append(nm)
    base = os.path.basename(u['rel'])
    out = ['! %s -- SPARC %s [0x%x, 0x%x):' % (base, u['what'], lo, u['hi']),
           '! a reconstruction generated from the original SPARC mach_kernel bytes by 10_tools/reconstruction/m4_sparc_c3.py (plan 960,',
           '! D024, D237, D274); project text, not recovered original source.  Canonical instruction forms; L<address> labels name the',
           '! original addresses.',
           '\t.text', '\t.align 2']
    out += ['\t.globl %s' % nm for nm, a in syms]
    for i, x in enumerate(words):
        pc = lo + 4 * i
        out += ['%s:' % nm for nm in names.get(pc, [])]
        if pc in labels:
            out.append('%s:' % F.label(pc))
        txt = texts.get(i)
        if txt is None:
            txt, k, tg = MA.decode(x, pc)
            if k == 'sethi':
                txt = 'sethi %%hi(0x%x),%s' % (tg, F.REG[(x >> 25) & 31])
            assert k not in ('branch', 'call'), hex(pc)
        out.append('\t%s\t! %08x %08x' % (txt, pc, x))
    return '\n'.join(out) + '\n', undef, relocs, pairs


def reloc_sites(ob):
    """{offset: type} of the non-PAIR relocations of the object's __text, and whether every site has exactly one."""
    rs = [r for s in ob['sections'] if s['sectname'] == '__text' for r in s['relocs'] if r.get('type') != RT_PAIR]
    sites = collections.Counter(r['address'] for r in rs)
    return {r['address']: r['type'] for r in rs}, all(v == 1 for v in sites.values())


def gates(ob, syms, undef, want_relocs, block, u):
    secs = [(s['segname'], s['sectname'], s['size'], s['align']) for s in ob['sections']]
    g = collections.OrderedDict()
    g['mh_object'] = ob['filetype'] == 1
    g['sparc_big_endian'] = ob['cputype'] == 14 and ob['endian'] in ('big', '>')
    g['sections_ok'] = len(secs) == 1 and secs[0][:3] == ('__TEXT', '__text', u['hi'] - u['lo']) and secs[0][3] <= 2
    want = sorted([(n, 'SECT', '__text', True, a - u['lo']) for n, a in block] + [(x, 'UNDF', None, True, 0) for x in undef])
    g['symbols_ok'] = sorted(syms) == want
    got, single = reloc_sites(ob)
    g['relocations_ok'] = single and got == want_relocs
    return g


def judge(global_ok, state, g, l1, block, u):
    if not global_ok or state == 'bad':
        return dict(status='invalid', supported=False)
    if state == 'compile failed':
        return dict(status='compile failed', supported=False)
    if not all(g.values()):
        return dict(status='not supported (gate)', supported=False)
    tf = [x for x in l1['functions'] if x['section'] == '__TEXT,__text']
    starts = sorted({a for n, a in block})
    ends = starts[1:] + [u['hi']]
    sup = (l1['verdict'] == 'OBJECT_MATCH' and l1['reasons'] == [] and len(tf) == len(starts) == len(u['names'])
           and [list(x['image_range']) for x in tf] == [[a, b] for a, b in zip(starts, ends)]
           and all(x['verdict'] == 'MATCH' and not x['bytes'] and not x['refs_differ'] and not x['refs_unverified'] for x in tf))
    return dict(status='supported' if sup else 'not supported', supported=sup)


def unit_states(run_ok, status, n_units, present):
    """per unit 'ok' | 'compile failed' | 'bad': run_ok (integrity checks), status [[NN, rc], ...] for 2 * n_units commands (-M, compile per
    unit), present [bool per unit: the object file exists]."""
    shape = len(status) == 2 * n_units and all(len(s) == 2 and s[0] == '%02d' % i for i, s in enumerate(status))
    out = []
    for j in range(n_units):
        if not run_ok or not shape:
            out.append('bad')
        elif status[2 * j][1] == '0' and status[2 * j + 1][1] == '0' and present[j]:
            out.append('ok')
        elif status[2 * j][1] == '0' and status[2 * j + 1][1] != '0' and not present[j]:
            out.append('compile failed')
        else:
            out.append('bad')
    return out


def compile_line(kernel_line, rel, outname):
    """the kernel libc compile line with only the -c source and the -o output changed."""
    w = kernel_line.split()
    assert w.count(KSRC) == 1 and w[-2:] == ['-o', KOUT] and w[w.index('-c') + 1] == KSRC
    n = list(w)
    n[n.index('-c') + 1] = 'src/' + rel
    n[-1] = 'stage/' + outname
    assert [i for i in range(len(w)) if w[i] != n[i]] == [w.index('-c') + 1, len(w) - 1]
    return ' '.join(n)


# ---- file parts ----
def vid(nn):
    assert re.match(r'^[0-9]{2}$', nn) and 1 <= int(nn) <= MAX_ITER, nn
    return 'p' + nn


stage = lambda nn: '08_build/runs/tools/m4p960-%s-stage' % vid(nn)
rid = lambda nn: 'm4p960-sparc-%s' % vid(nn)
src = lambda nn, u: 'scratch/p960/iter/%s/%s' % (vid(nn), os.path.basename(u['rel']))
out = lambda nn, u: 'P960%s__%s.o' % (vid(nn), u['unit'])
cmdfile = lambda nn: '08_build/runs/tools/%s.cmd' % rid(nn)
fp = lambda nn: ('08_build/artifacts/m4p960/%s-tools-pre.txt' % vid(nn), '08_build/artifacts/m4p960/%s-tools-post.txt' % vid(nn))


def block_syms(O, u):
    s = [(y['value'], k, y['name']) for k, y in enumerate(O.img.o['symbols']) if not y['stab'] and y['kind'] == 'SECT' and u['lo'] <= y['value'] < u['hi']]
    return [(n, a) for a, k, n in sorted(s)]


def ext_symbols(O, u):
    order = collections.OrderedDict()
    for y in O.img.o['symbols']:
        if not y['stab'] and y['kind'] == 'SECT' and not (u['lo'] <= y['value'] < u['hi']):
            order.setdefault(y['value'], []).append(y['name'])
    return sorted(order), order


def original_words(O, u):
    d = O.img.read(u['lo'], u['hi'] - u['lo'])
    return [struct.unpack('>I', d[k:k + 4])[0] for k in range(0, len(d), 4)]


def original_ok(O, u):
    bs = block_syms(O, u)
    starts = [a for n, a in bs]
    ext = {y['name']: y.get('ext') for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT'}
    return (sorted(n for n, a in bs) == sorted(u['names']) and [n for n, a in bs] == u['names'] and len(set(starts)) == len(starts) and starts[0] == u['lo']
            and all(ext[n] for n in u['names']) and O.single(u['next']) == u['hi'] and (u['hi'] - u['lo']) % 4 == 0
            and all(O.extent(starts[j]) == starts[j + 1] - starts[j] for j in range(len(starts) - 1)) and O.extent(starts[-1]) == u['hi'] - starts[-1])


def generated(O, u):
    return generate(u, original_words(O, u), ext_symbols(O, u), block_syms(O, u))


def cmd_gen(nn):
    O = P.OrigImg('sparc')
    for u in UNITS:
        assert original_ok(O, u), u['unit']
        p = src(nn, u)
        assert not os.path.exists(p), p
        os.makedirs(os.path.dirname(p), exist_ok=True)
        t, undef, relocs, pairs = generated(O, u)
        open(p, 'w').write(t)
        print(p, sha(p)[:8], t.count('\n'), 'lines; undefined', sorted(undef), 'pairs', pairs, 'relocation sites',
              {hex(k): v for k, v in sorted(relocs.items())})


def base_check():
    m = json.load(open(BASE + '.manifest.json'))
    assert sha(BASE + '.manifest.json').startswith(BASE_SHA) and m['plan'] == 959
    w = P.walk(BASE)
    assert w == {e[0]: e[2] for e in m['files']} and all(u['rel'] not in w for u in UNITS), 'base stage'
    return w


def stage_check(nn):
    bw = base_check()
    m = json.load(open(stage(nn) + '.manifest.json'))
    w = P.walk(stage(nn))
    added = {u['rel']: sha(src(nn, u)) for u in UNITS}
    assert set(w) == set(bw) | set(added) and all(w[k] == bw[k] for k in bw) and all(w[k] == h for k, h in added.items())
    assert m == dict(plan=960, iteration=vid(nn), base=BASE, base_manifest_sha256=sha(BASE + '.manifest.json'), stage=stage(nn), added=added,
                     sources={u['rel']: src(nn, u) for u in UNITS})
    return w


def cmd_stage(nn):
    base_check()
    st = stage(nn)
    assert not os.path.exists(st) and all(os.path.isfile(src(nn, u)) for u in UNITS), st
    shutil.copytree(BASE, st, symlinks=False)
    for u in UNITS:
        d = os.path.join(st, u['rel'])
        assert not os.path.exists(d) and os.path.isdir(os.path.dirname(d)), d
        shutil.copyfile(src(nn, u), d)
        os.chmod(d, 0o644)
    json.dump(dict(plan=960, iteration=vid(nn), base=BASE, base_manifest_sha256=sha(BASE + '.manifest.json'), stage=st,
                   added={u['rel']: sha(src(nn, u)) for u in UNITS}, sources={u['rel']: src(nn, u) for u in UNITS}), open(st + '.manifest.json', 'w'), indent=1)
    w = stage_check(nn)
    print('stage', st, len(w), 'added', len(UNITS))


def commands(nn):
    L = open(os.path.join(BASE_RUN, 'run.cmd')).read().split('\n')
    k = [l for l in L if l.startswith('RUN ') and l.endswith(' -o ' + KOUT)]
    assert len(k) == 1 and W.dep_line(k[0]) in L
    runs = []
    for u in UNITS:
        c = compile_line(k[0], u['rel'], out(nn, u))
        runs += [W.dep_line(c), c]
    return runs, ['EXPECT ' + out(nn, u) for u in UNITS]


def cmd_cmd(nn):
    stage_check(nn)
    runs, exps = commands(nn)
    p = cmdfile(nn)
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 960 (%s): the generated EventShmemLock.s and zsasm.s of %s, each -M then compile with the kernel libc line of %s\n'
                % (vid(nn), stage(nn), BASE_RUN))
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def run_info(nn, runs, exps):
    rdir = os.path.join('08_build/runs', rid(nn))
    chk = collections.OrderedDict()
    chk['no_FAILED'] = not os.path.exists(os.path.join(rdir, 'FAILED'))
    chk['DONE_id'] = open(os.path.join(rdir, 'DONE')).read().split() == [rid(nn), str(len(runs))]
    exp = open(os.path.join(rdir, 'input.expected')).read()
    chk['inputs'] = open(os.path.join(rdir, 'input.actual')).read() == exp == open(os.path.join(rdir, 'input.actual2')).read()
    chk['input_files_now'] = all(sha(os.path.join(rdir, rel)) == h and os.path.getsize(os.path.join(rdir, rel)) == int(sz)
                                 for h, sz, rel in (l.split(' ') for l in exp.split('\n') if l))
    ent = {l.split(' ')[2][4:]: (l.split(' ')[0], int(l.split(' ')[1])) for l in exp.split('\n') if l and l.split(' ')[2].startswith('src/')}
    chk['src_is_stage'] = ent == {k: (h, os.path.getsize(os.path.join(stage(nn), k))) for k, h in P.walk(stage(nn)).items()}
    chk['tools'] = open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read() == open(V.TOOLS_REF).read()
    chk['prepare_src'] = os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == stage(nn)
    chk['regular_only'] = open(os.path.join(rdir, 'nonregular')).read() == '' and open(os.path.join(rdir, 'hardlinks')).read() == ''
    rc = open(os.path.join(rdir, 'run.cmd')).read().split('\n')
    chk['run_line'] = [l for l in rc if l.startswith('RUN ')] == runs and [l for l in rc if l.startswith('EXPECT ')] == exps
    chk['cmd_file'] = open(cmdfile(nn)).read().split('\n')[1:-1] == runs + exps
    pub = os.path.isdir(os.path.join(rdir, 'out'))
    base = os.path.join(rdir, 'out' if pub else 'stage')
    status = [l.split() for l in open(os.path.join(base, '_log', 'status')).read().splitlines()]
    if pub:
        man = {l.split(' ')[2]: (l.split(' ')[0], int(l.split(' ')[1])) for l in open(os.path.join(rdir, 'output.manifest')).read().split('\n') if l.strip()}
        outset = sorted(os.path.relpath(os.path.join(dp, f), os.path.join(rdir, 'out')) for dp, ds, fs in os.walk(os.path.join(rdir, 'out')) for f in fs)
        chk['output_manifest'] = (sorted(x[len('stage/'):] for x in man) == [x for x in outset if x != 'run.json']
                                  and all((sha(os.path.join(rdir, 'out', x[len('stage/'):])), os.path.getsize(os.path.join(rdir, 'out', x[len('stage/'):]))) == man[x] for x in man))
    present = [os.path.isfile(os.path.join(base, out(nn, u))) for u in UNITS]
    states = unit_states(all(chk.values()), status, len(UNITS), present)
    return rdir, pub, base, status, chk, states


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
    S['original_ok'] = all(original_ok(O, u) for u in UNITS)
    runs, exps = commands(nn)
    rdir, pub, base, status, chk, states = run_info(nn, runs, exps)
    S['run'] = dict(run=rid(nn), stage=stage(nn), published=pub, status=status, run_checks=chk, unit_states=states)
    UU = collections.OrderedDict()
    srcs_ok = []
    for j, u in enumerate(UNITS):
        r = collections.OrderedDict()
        text = open(os.path.join(stage(nn), u['rel'])).read()
        gen, undef, want_relocs, pairs = generated(O, u)
        block = block_syms(O, u)
        r['source'] = dict(path=u['rel'], sha256=hashlib.sha256(text.encode()).hexdigest(), lines=text.count('\n'),
                           word_directives=len(re.findall(r'^\s*\.word\b', text, re.M)), generated_equal=text == gen, undefined=sorted(undef), pair_uses=pairs,
                           relocation_sites={'%#x' % k: v for k, v in sorted(want_relocs.items())})
        srcs_ok.append(r['source']['word_directives'] == 0 and r['source']['generated_equal'])
        r['state'] = states[j]
        r['dep_stderr'] = open(os.path.join(base, '_log', '%02d.err' % (2 * j)), 'rb').read().decode('latin1')[:2000]
        r['stderr'] = open(os.path.join(base, '_log', '%02d.err' % (2 * j + 1)), 'rb').read().decode('latin1')[:2000]
        UU[u['unit']] = (r, block, undef, want_relocs)
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'stage_ok', 'fingerprints_ok', 'original_ok')) and all(srcs_ok)
    units = collections.OrderedDict()
    for j, u in enumerate(UNITS):
        r, block, undef, want_relocs = UU[u['unit']]
        p = os.path.join(base, out(nn, u))
        if r['state'] == 'ok':
            d = open(p, 'rb').read()
            ob = macho_obj.parse(d)
            syms = obj_symbols(ob)
            r['object'] = [p, sha(p)]
            r['sections'] = [[s['segname'], s['sectname'], s['size'], s['align']] for s in ob['sections']]
            r['symbols'] = sorted(syms)
            r['relocations'] = dict(collections.Counter('%s%s%s' % (x.get('type'), 's' if x.get('scattered') else '', 'x' if x.get('extern') else '')
                                                        for s in ob['sections'] for x in s['relocs']))
            got, single = reloc_sites(ob)
            r['relocation_sites'] = dict(missing=sorted(k for k in want_relocs if k not in got), extra=sorted(k for k in got if k not in want_relocs),
                                         wrong_type=sorted(k for k in got if k in want_relocs and got[k] != want_relocs[k]), single=single)
            g = gates(ob, syms, undef, want_relocs, block, u)
            r['gates'] = g
            c = O.mod.compare(O.img, p, {'__TEXT,__text': u['lo']}, None, {'__TEXT,__text'})
            r['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'],
                           functions=[dict(names=x['names'], section=x['section'], range=x['object_range'], image_range=x['image_range'], verdict=x['verdict'],
                                           bytes=x['byte_differences'], refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified'])) for x in c['functions']])
            r.update(judge(S['global_ok'], 'ok', g, r['l1'], block, u))
        else:
            r.update(judge(S['global_ok'], r['state'], None, None, block, u))
        units[u['unit']] = r
    S['units'] = units
    S['supported'] = [k for k, v in units.items() if v['supported']]
    here = os.path.dirname(os.path.abspath(__file__))
    files = [BASE + '.manifest.json', os.path.join(BASE_RUN, 'run.cmd'), FP_BASE] + list(fp(nn)) + [stage(nn) + '.manifest.json'] + \
        [os.path.join(stage(nn), u['rel']) for u in UNITS] + [src(nn, u) for u in UNITS] + [cmdfile(nn), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'input.expected')]
    if pub:
        files.append(os.path.join(rdir, 'output.manifest'))
    json.dump(dict(plan=960, decisions=['D274'], iteration=vid(nn), stage_base=BASE, stage=stage(nn), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={n: sha(os.path.join(here, n)) for n in ('m4_sparc_c3.py', 'm4_sparc_midasm.py', 'm4_sparc_locore.py', 'm4_sparc_fronttail.py', 'm5_sparc_vmunix.py',
                                                                  'm3_sparc_wide.py', 'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py',
                                                                  'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); probe stage only, 07 unchanged; the assembly is a reconstruction generated from the original '
                          'bytes (D024, D237), not recovered source; the pieces are the plan 944 M4-c3 units, not proven original object boundaries; the file '
                          'names and places are not fixed here; a supported probe is not an acceptance',
                   summary=S), open(outp, 'w'), indent=1)
    print(json.dumps(dict(global_ok=S['global_ok'], states=states, supported=S['supported'],
                          units={k: dict(status=v['status'], gates=v.get('gates'), sections=v.get('sections'), relocations=v.get('relocations'),
                                         relocation_sites=v.get('relocation_sites'), l1=(v.get('l1') or {}).get('verdict'),
                                         functions=[(x['names'], x['verdict'], x['bytes'], x['refs_differ']) for x in (v.get('l1') or {}).get('functions', [])],
                                         stderr=v['stderr'][:600]) for k, v in units.items()}), indent=1))


def main():
    a = sys.argv[1:]
    if len(a) == 2 and a[0] in ('gen', 'stage', 'cmd'):
        dict(gen=cmd_gen, stage=cmd_stage, cmd=cmd_cmd)[a[0]](a[1])
    elif len(a) == 3 and a[0] == 'compare':
        cmd_compare(a[1], a[2])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
