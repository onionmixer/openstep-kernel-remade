#!/usr/bin/env python3
"""m4_sparc_espm.py -- plan 984 (M4-SPARC-54, D314): byte probe of the unit ESP (plan 983): 58 external functions _esp_identify ..
_esp_state_name, text [0xf00b374c, 0xf00b805c) 18,704 B; the __data [0xf011e198, 0xf011f150) 4,024 B (ten external data symbols at 0..228,
47 pointer words, no image symbol after 228, D[4022, 4024) zero); the commons _nesp, _esp_nhardints, _esp_nmultsvc; no __bss.  The probe adds
the functions in text order (plan 984.2): iteration pNN writes scratch/p984/iter/pNN/esp.c (from the original bytes) with the first K of the
58 functions; it is added at src/bsd/dev/sparc/esp.c to a copy of m3p981-stage and compiled with the plan 947 SPARC line of the x86 G1X
machdep.c line with the source moved there (-M and compile), one run m4p984-sparc-pNN.  Judged (plan 984.2, with the plan 984.4 changes):
sections exactly __text and an ordinary __data; the text definitions are the original first K functions at their relative places, all
external; the ten external data symbols at their original offsets; local data symbols recorded, none with an image name; the __data
relocations exactly the original pointer words inside the object's __data length L (all VANILLA, none cut by L); external undefined symbols
only with names defined in the original image, COMMON only with original names; no external relocation designating a local; every local or
scattered relocation target inside its object section; alignment of the pinned places; the data bytes outside the relocation fields equal to
the original D[0, L), and L1 (__TEXT,__text at 0xf00b374c, __DATA,__data at 0xf011e198) with every function MATCH and the __data section
clean; at K = 58 the data length is 4022 or 4024 with the rest of the original interval zero and L1 OBJECT_MATCH ('supported'); at K < 58 the
same checks give 'prefix K/58 supported' (progress, not support); the -M and compile stderr must be empty (recorded separately as
'stderr').  07 unchanged; SPARC only; nothing is accepted here.  The file name esp.c and the structure, field and variable names are
provisional; the original file division and the owners of the commons are not decided by this probe.
  python3 10_tools/reconstruction/m4_sparc_espm.py stage NN | cmd NN | collect-ok NN COLLECT_OUTPUT | compare NN RECORD.json
"""
import sys, os, json, hashlib, collections, re, shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vmunix as V
import m3_sparc_wide as W
import m4_sparc_mdc as MDC
import sparc_reloc as R
from m5_sparc_vmkern import obj_symbols

BASE = '08_build/runs/tools/m3p981-stage'
BASE_SHA = 'db0a5174681ea29fd8c6d9528d387b94552bcd42e44a14e4567de34773759a77'   # = the plan 981 record's pin (asserted in base_sha)
G1X_SHA = 'deaee38697c45688608e96d58892df83eb6420bfb74ced3c90ecffb4a7335cf5'
FP_BASE = '08_build/artifacts/m3p981/tools-post.txt'
REC981 = ('09_validation/reconstruction/m4-sparc-rs-adopt-20261205.json', '85cfb324')
MAX_ITER = 40                                       # plan 984.2
X86_SRC = 'src/src/machdep/i386/machdep.c'
X86_OUT = 'stage/L2_342__machdep.o'
FUNCS = [('_esp_identify', 0xf00b374c, 84), ('_esp_attach', 0xf00b37a0, 1564), ('_esp_start', 0xf00b3dbc, 260),
         ('_esp_abort', 0xf00b3ec0, 528), ('_esp_reset', 0xf00b40d0, 328), ('_esp_commoncap', 0xf00b4218, 660),
         ('_esp_getcap', 0xf00b44ac, 36), ('_esp_setcap', 0xf00b44d0, 36), ('_esp_ustart', 0xf00b44f4, 312),
         ('_esp_startcmd', 0xf00b462c, 856), ('_esp_link_start', 0xf00b4984, 120), ('_esp_finish', 0xf00b49fc, 480),
         ('_esp_dopoll', 0xf00b4bdc, 152), ('_esp_poll', 0xf00b4c74, 268), ('_espsvc', 0xf00b4d80, 616),
         ('_esp_phasemanage', 0xf00b4fe8, 252), ('_esp_handle_unknown', 0xf00b50e4, 244), ('_esp_handle_cmd_start', 0xf00b51d8, 164),
         ('_esp_handle_cmd_done', 0xf00b527c, 120), ('_esp_handle_msg_out', 0xf00b52f4, 236),
         ('_esp_handle_msg_out_done', 0xf00b53e0, 404), ('_esp_handle_clearing', 0xf00b5574, 256), ('_esp_handle_data', 0xf00b5674, 560),
         ('_esp_handle_data_done', 0xf00b58a4, 900), ('_esp_handle_c_cmplt', 0xf00b5c28, 428), ('_esp_handle_msg_in', 0xf00b5dd4, 72),
         ('_esp_handle_more_msgin', 0xf00b5e1c, 132), ('_esp_handle_msg_in_done', 0xf00b5ea0, 636), ('_esp_onebyte_msg', 0xf00b611c, 740),
         ('_esp_twobyte_msg', 0xf00b6400, 52), ('_esp_multibyte_msg', 0xf00b6434, 1052), ('_esp_finish_select', 0xf00b6850, 868),
         ('_esp_reconnect', 0xf00b6bb4, 1228), ('_esp_istart', 0xf00b7080, 76), ('_esp_runpoll', 0xf00b70cc, 296),
         ('_esp_reset_bus', 0xf00b71f4, 40), ('_esp_reset_recovery', 0xf00b721c, 284), ('_esp_handle_selection', 0xf00b7338, 32),
         ('_esp_init_cmd', 0xf00b7358, 144), ('_esp_makeproxy_cmd', 0xf00b73e8, 112), ('_esp_chip_disconnect', 0xf00b7458, 104),
         ('_esp_make_sdtr', 0xf00b74c0, 48), ('_esp_watch', 0xf00b74f0, 136), ('_esp_watchsubr', 0xf00b7578, 240),
         ('_esp_curcmd_timeout', 0xf00b7668, 80), ('_esp_sync_backoff', 0xf00b76b8, 236), ('_esp_disccmd_timeout', 0xf00b77a4, 104),
         ('_esp_abort_curcmd', 0xf00b780c, 48), ('_esp_abort_allcmds', 0xf00b783c, 40), ('_esp_internal_reset', 0xf00b7864, 164),
         ('_esp_hw_reset', 0xf00b7908, 740), ('_esplog', 0xf00b7bec, 160), ('_eprintf', 0xf00b7c8c, 88),
         ('_esp_stat_int_print', 0xf00b7ce4, 48), ('_esp_printstate', 0xf00b7d14, 284), ('_esp_dump_cmd', 0xf00b7e30, 216),
         ('_esp_dump_datasegs', 0xf00b7f08, 128), ('_esp_state_name', 0xf00b7f88, 212)]
E0, E1 = 0xf00b374c, 0xf00b805c
LEFT = ('_obio_match', 0xf00b3650)
RIGHT = '_scsi_add_device'
DATA = 0xf011e198
ORIG_DATA_LEN = 4024
FINAL_DATA_SIZES = (4022, 4024)                     # plan 983.4 claim 12: the last 2 bytes may be link padding
DATA_DEFS = [('_esp_step567', 'SECT', '__data', True, 0), ('_espconf', 'SECT', '__data', True, 4), ('_espconf2', 'SECT', '__data', True, 8),
             ('_espconf3', 'SECT', '__data', True, 12), ('_esp_softc', 'SECT', '__data', True, 16), ('_esp_stat_bits', 'SECT', '__data', True, 64),
             ('_esp_int_bits', 'SECT', '__data', True, 112), ('_dmaga_bits', 'SECT', '__data', True, 180), ('_msginperr', 'SECT', '__data', True, 224),
             ('_esp_ops', 'SECT', '__data', True, 228)]
PTRS = [64, 112, 180, 224, 232, 236, 320, 348, 368, 388, 408, 1420, 1628, 1868, 1932, 2000, 2228] + list(range(3396, 3632, 8))
PTR_TEXT = {232: '_esp_identify', 236: '_esp_attach'}   # the two words pointing into E; the other 45 point into the data interval
BEFORE = b' %d %x\n\x00'                            # the end of the preceding data (the _hex_unit_devices object)
AFTER = bytes.fromhex('00000003001e8480')           # the start of the accepted SC data (_scsi_ncmds_per_dev, plan 979)
MH_OBJECT = 1
LIST_KEYS = ('commons', 'undefined', 'data_size', 'k', 'local_data')   # diagnostics, not gates
KEY, REL, UNIT = 'E', 'src/bsd/dev/sparc/esp.c', 'esp'


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def vid(nn):
    assert re.match(r'^[0-9]{2}$', nn) and 1 <= int(nn) <= MAX_ITER, nn
    return 'p' + nn


stage = lambda nn: '08_build/runs/tools/m4p984-%s-stage' % vid(nn)
rid = lambda nn: 'm4p984-sparc-%s' % vid(nn)
cand = lambda nn: 'scratch/p984/iter/%s/esp.c' % vid(nn)
out = lambda nn: 'P984%s__%s__%s.o' % (vid(nn), KEY, UNIT)
collect_path = lambda nn: 'scratch/p984/collect-%s.out' % vid(nn)
fp = lambda nn: ('08_build/artifacts/m4p984/%s-tools-pre.txt' % vid(nn), '08_build/artifacts/m4p984/%s-tools-post.txt' % vid(nn))


# ---- pure parts (tested by test_m4_sparc_espm.py) ----
def commands_from(g1x_text, nn):
    """[dep, compile], [EXPECT]: the SPARC line of the x86 G1X machdep.c line, source moved (the plan 982 form)."""
    G = [l for l in g1x_text.split('\n') if l.startswith('RUN ') and ' -c ' in l and ' -M ' not in l]
    m = [l for l in G if (' -c %s ' % X86_SRC) in l]
    assert len(m) == 1 and m[0].endswith(' -o ' + X86_OUT), m
    a = m[0].split()
    xl = MDC.sparc_x_line(m[0], out(nn))
    b = xl.split()
    assert len(a) == len(b) and [i for i in range(len(a)) if a[i] != b[i]] == [3, 35, len(a) - 1]
    w = list(b)
    w[w.index('-c') + 1] = 'src/' + REL
    comp = ' '.join(w)
    assert [i for i in range(len(a)) if a[i] != w[i]] == [3, 35, a.index('-c') + 1, len(a) - 1]
    dep = W.dep_line(comp)
    assert dep.split()[-2:] == ['-M', 'src/' + REL]
    return [dep, comp], ['EXPECT ' + out(nn)]


def size_of(k):
    return sum(s for n, a, s in FUNCS[:k])


def want_ptrs(n):
    """the original pointer-word offsets wholly inside a __data of n bytes, and whether n cuts one."""
    return [p for p in PTRS if p + 4 <= n], any(p < n < p + 4 for p in PTRS)


def reloc_targets(ob, raw):
    """[(section key, address, type, target section key, target object address, inside)] for every local or scattered relocation of the
    object (plan 984.4 claim 13: L1's local path does not check that the target lies inside its section)."""
    res = []
    byidx = {s['index']: s for s in ob['sections']}

    def sect_at(v):
        for s in ob['sections']:
            if s['addr'] <= v < s['addr'] + s['size']:
                return s
        return None
    for s in ob['sections']:
        for i, r, pair in R.entries(s.get('relocs', [])):
            t = R.type_name(r)
            if t == 'PAIR' or (not r.get('scattered') and r.get('extern')):
                continue
            w = 1 << r['length']
            a = r['address']
            F = int.from_bytes(raw[s['offset'] + a:s['offset'] + a + w], 'big')
            if t in ('HI22', 'LO10'):
                v = R.split_value(t, F, pair)
            elif t in ('WDISP22', 'WDISP30'):
                v = (s['addr'] + a + R.disp_of(t, F)) & 0xffffffff
            else:
                v = F
            if r.get('scattered'):
                T = sect_at(r['value'])
            else:
                T = byidx.get(r['symbolnum'])
            inside = T is not None and T['addr'] <= v < T['addr'] + T['size']
            res.append(('%s,%s' % (s['segname'], s['sectname']), a, t, None if T is None else '%s,%s' % (T['segname'], T['sectname']),
                        v, inside))
    return res


def gates(ob, syms, defined_names, image_names, targets):
    """MH_OBJECT, SPARC big-endian; sections exactly __text and one ordinary __data; the text definitions = the original first K functions
    (1 <= K <= 58) at their relative places, all external, the __text size = their sum; the external __data definitions = DATA_DEFS exactly;
    local __data definitions recorded, none with an image name; no other section definition; the __data relocations exactly at the
    original pointer words inside the __data length (none cut); others only external undefined (value 0) or external COMMON, both with a
    name defined in the original image; no external relocation designates a local; every local/scattered relocation target inside its
    section (targets from reloc_targets); the pinned places are multiples of the section alignments; no duplicate names."""
    secs = [(s['segname'], s['sectname']) for s in ob['sections']]
    size = {(s['segname'], s['sectname']): s['size'] for s in ob['sections']}
    stype = {(s['segname'], s['sectname']): s.get('flags', 0) & 0xff for s in ob['sections']}
    want = [('__TEXT', '__text'), ('__DATA', '__data')]
    tdefs = sorted(((x[4], x) for x in syms if x[1] == 'SECT' and x[2] == '__text'))
    k = len(tdefs)
    a0 = FUNCS[0][1]
    defs_text = 1 <= k <= len(FUNCS) and [x for o, x in tdefs] == [(n, 'SECT', '__text', True, a - a0) for n, a, s in FUNCS[:k]]
    sec_ok = (sorted(secs) == sorted(want) and len(secs) == len(want) and size[('__TEXT', '__text')] == size_of(k)
              and stype[('__DATA', '__data')] == 0)
    dext = sorted(x for x in syms if x[1] == 'SECT' and x[2] == '__data' and x[3])
    dloc = sorted(x for x in syms if x[1] == 'SECT' and x[2] == '__data' and not x[3])
    other_sect = [x for x in syms if x[1] == 'SECT' and x[2] not in ('__text', '__data')]
    rest = [x for x in syms if x[1] != 'SECT']
    names = [x[0] for x in syms]
    lidx = [i for i, y in enumerate(ob.get('symbols', [])) if not y['stab'] and y['kind'] == 'SECT' and not y['ext']]
    lnames = [x[0] for x in syms if x[1] == 'SECT' and not x[3]]
    ext_to_local = [(s['sectname'], r['address']) for s in ob['sections'] for r in s.get('relocs', [])
                    if not r.get('scattered') and r.get('extern') and r['symbolnum'] in lidx]
    ds = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__DATA', '__data')]
    n = size.get(('__DATA', '__data'))
    wp, cut = want_ptrs(n) if n is not None else ([], True)
    pins = {('__TEXT', '__text'): a0, ('__DATA', '__data'): DATA}
    align_ok = all(k_ in pins and pins[k_] % (1 << s['align']) == 0
                   for s in ob['sections'] for k_ in [(s['segname'], s['sectname'])]) if all('align' in s for s in ob['sections']) else False
    return collections.OrderedDict(
        mh_object=ob['filetype'] == MH_OBJECT,
        sparc_big_endian=ob['cputype'] == 14 and ob['endian'] in ('big', '>'),
        sections_ok=sec_ok,
        data_size=n,
        k=k,
        definitions_ok=bool(defs_text) and dext == sorted(DATA_DEFS) and not other_sect,
        local_data=[(x[0], x[4]) for x in dloc],
        data_reloc_addrs=len(ds) == 1 and not cut and sorted(r_['address'] for r_ in ds[0].get('relocs', [])) == wp
                         and ds[0].get('nreloc', 0) == len(wp),
        local_names_ok=not any(x in image_names for x in lnames),
        no_extern_to_local=len(lidx) == len(lnames) and not ext_to_local,
        targets_inside=all(t[5] for t in targets),
        align_ok=align_ok,
        others_ok=all(e and ((kd == 'UNDF' and v == 0) or kd == 'COMMON') and nm in defined_names for nm, kd, ss, e, v in rest),
        unique_ok=len(names) == len(set(names)),
        commons=sorted(x[0] for x in rest if x[1] == 'COMMON'),
        undefined=sorted(x[0] for x in rest if x[1] == 'UNDF'))


def gate_ok(g):
    return all(v for k, v in g.items() if k not in LIST_KEYS)


def reloc_mask(n, relocs):
    """byte mask of the __data relocation fields: every entry must be a non-pcrel 4-byte VANILLA (pointer word) inside the section."""
    m = bytearray(n)
    for r in relocs:
        a = r['address']
        assert r['type'] == 0 and r['length'] == 2 and not r['pcrel'] and 0 <= a and a + 4 <= n, r
        for j in range(4):
            m[a + j] = 1
    return m


def data_check(db, relocs, orig, l1_data, k):
    """plan 984.2: the object __data (L bytes) against the original prefix D[0, L): L <= the original interval and no pointer word cut by L;
    the relocations exactly the original pointer words inside L, each a VANILLA word; the bytes outside the relocation fields equal to the
    original; L1's __DATA,__data clean with one reference per relocation; at K = 58 L in FINAL_DATA_SIZES and the original's rest zero."""
    if db is None:
        return dict(ok=False, length=None)
    n = len(db)
    try:
        m = reloc_mask(n, relocs)
    except AssertionError:
        return dict(ok=False, length=n, relocs=len(relocs), reloc_shape=False)
    wp, cut = want_ptrs(n)
    fits = n <= len(orig)
    addrs = sorted(r['address'] for r in relocs)
    masked = fits and all(m[j] or db[j] == orig[j] for j in range(n))
    l1 = (l1_data is not None and l1_data.get('byte_differences') == 0 and l1_data.get('refs_differ') == 0
          and l1_data.get('refs_unverified') == 0 and l1_data.get('references') == len(relocs))
    final = k == len(FUNCS)
    tail_zero = fits and orig[n:] == b'\0' * (len(orig) - n)
    final_ok = (not final) or (n in FINAL_DATA_SIZES and tail_zero)
    orig_len_ok = len(orig) == ORIG_DATA_LEN
    ok = bool(fits and not cut and addrs == wp and masked and l1 and final_ok and orig_len_ok)
    return dict(ok=ok, length=n, relocs=len(relocs), reloc_shape=True, fits=fits, cut=cut, reloc_addrs_ok=addrs == wp,
                masked_prefix=masked, l1_data=l1, final=final, final_ok=final_ok, uncovered=len(orig) - n if fits else None,
                uncovered_zero=tail_zero, orig_len_ok=orig_len_ok)


def want_places():
    return {'__TEXT,__text': hex(E0), '__DATA,__data': hex(DATA)}


def judge(run_ok, dep_ok, compiled, g, l1, placements, functions, global_ok, data_ok, stderr_empty):
    """functions: [{names, section, range, image_range, verdict, bytes, refs_differ, refs_unverified, data_sections}].  'supported' at K = 58
    with everything clean and L1 OBJECT_MATCH; 'prefix K/58 supported' at K < 58 with the same; 'stderr' when only the stderr is not empty;
    otherwise 'not supported' with the MATCH count."""
    none = dict(supported=False, prefix_ok=False, k=None, matched=None)
    if not run_ok or not global_ok:
        return dict(status='invalid', **none)
    if not dep_ok:
        return dict(status='preprocess failed', **none)
    if not compiled:
        return dict(status='compile failed', **none)
    tf = [f for f in functions if f['section'] == '__TEXT,__text']
    matched = sum(1 for f in tf if f['verdict'] == 'MATCH' and not f['bytes'] and not f['refs_differ'] and not f['refs_unverified'])
    if not gate_ok(g):
        return dict(status='gate', supported=False, prefix_ok=False, k=g.get('k'), matched=matched)
    k = g['k']
    a0 = FUNCS[0][1]
    want = [(n, [a - a0, a - a0 + s], [a, a + s]) for n, a, s in FUNCS[:k]]
    shape = (placements == want_places() and len(tf) == k and len(functions) == k
             and all(n in f['names'] and f['range'] == wr and f['image_range'] == wi for f, (n, wr, wi) in zip(tf, want)))
    clean = all(f['verdict'] == 'MATCH' and not f['bytes'] and not f['refs_differ'] and not f['refs_unverified']
                and all(v == 'ok' for v in f['data_sections'].values()) for f in functions)
    good = shape and clean and data_ok and l1['verdict'] == 'OBJECT_MATCH' and l1['reasons'] == []
    if good and stderr_empty is True:
        st = 'supported' if k == len(FUNCS) else 'prefix %d/%d supported' % (k, len(FUNCS))
    elif good:
        st = 'stderr'
    else:
        st = 'not supported'
    return dict(status=st, supported=st == 'supported', prefix_ok=st.startswith('prefix') or st == 'supported', k=k, matched=matched)


# ---- file parts ----
def commands(nn):
    assert sha(W.G1X_CMD) == G1X_SHA
    return commands_from(open(W.G1X_CMD).read(), nn)


def base_sha():
    r = json.load(open(REC981[0]))
    assert sha(REC981[0]).startswith(REC981[1])
    assert r['inputs'][BASE + '.manifest.json'] == BASE_SHA
    return BASE_SHA


def base_check():
    m = json.load(open(BASE + '.manifest.json'))
    assert sha(BASE + '.manifest.json') == base_sha() and m['plan'] == 981
    w = P.walk(BASE)
    assert w == {e[0]: e[2] for e in m['files']} and REL not in w
    return w


def stage_check(nn):
    bw = base_check()
    m = json.load(open(stage(nn) + '.manifest.json'))
    w = P.walk(stage(nn))
    added = {REL: sha(cand(nn))}
    assert set(w) == set(bw) | set(added) and len(set(w)) == len(bw) + 1 and all(w[k] == bw[k] for k in bw) and w[REL] == added[REL]
    assert m == dict(plan=984, iteration=vid(nn), base=BASE, base_manifest_sha256=BASE_SHA, stage=stage(nn), added=added, sources={REL: cand(nn)})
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
    json.dump(dict(plan=984, iteration=vid(nn), base=BASE, base_manifest_sha256=BASE_SHA, stage=st, added={REL: sha(cand(nn))},
                   sources={REL: cand(nn)}), open(st + '.manifest.json', 'w'), indent=1)
    w = stage_check(nn)
    print('stage', st, len(w), 'added 1')


def cmd_cmd(nn):
    stage_check(nn)
    runs, exps = commands(nn)
    p = os.path.join('08_build/runs/tools', rid(nn) + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 984 (%s): the ESP byte-probe candidate esp.c compiled for SPARC '
                '(the x86 G1X machdep.c line, source moved), from %s\n' % (vid(nn), stage(nn)))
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
        chk['failure_shape'] = bool(failed) and os.path.exists(collect_path(nn)) and MDC.collect_ok(open(collect_path(nn)).read(), failed,
                                                                                                   {1: exps[0].split()[1]})
    return rdir, pub, base, status, chk, failed


def original_ok(O):
    """the original (plans 983.1, 984.1): the 58 functions at their addresses, contiguous, exactly their external names as section symbols
    inside E, the left neighbour _obio_match ending and _scsi_add_device starting at E's ends, nothing between; the data interval: BEFORE
    right before and AFTER right after its 4024 bytes, exactly DATA_DEFS as the image definitions inside it (external), the bytes 4022-4024
    zero, no '@(#)', exactly the 47 aligned words PTRS pointing into an image section, the two PTR_TEXT words at their functions and the
    other 45 inside the data interval."""
    syms = [y for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT']
    f = FUNCS
    ok = MDC.contiguous(f) and f[0][1] == E0 and f[-1][1] + f[-1][2] == E1 and len(f) == 58
    ok = ok and all(O.single(n) == a for n, a, s in f)
    ok = ok and sorted(y['name'] for y in syms if E0 <= y['value'] < E1) == sorted(n for n, a, s in f)
    ok = ok and all(y['ext'] for y in syms if E0 <= y['value'] < E1)
    ok = ok and O.single(LEFT[0]) == LEFT[1] and not any(LEFT[1] < y['value'] < E0 for y in syms) and O.single(RIGHT) == E1
    d = O.img.read(DATA, ORIG_DATA_LEN)
    ok = ok and O.img.read(DATA - 8, 8) == BEFORE and O.img.read(DATA + ORIG_DATA_LEN, 8) == AFTER
    dd = sorted((y['name'], 'SECT', '__data', bool(y['ext']), y['value'] - DATA) for y in syms if DATA <= y['value'] < DATA + ORIG_DATA_LEN)
    ok = ok and dd == sorted(DATA_DEFS)
    ok = ok and d[4022:] == b'\0\0' and b'@(#)' not in d
    secs = O.img.o['sections']
    word = lambda k: int.from_bytes(d[k:k + 4], 'big')
    ptr = [k for k in range(0, ORIG_DATA_LEN, 4) if any(s['addr'] <= word(k) < s['addr'] + s['size'] for s in secs)]
    ok = ok and ptr == PTRS and len(PTRS) == 47
    ok = ok and all(O.single(PTR_TEXT[k]) == word(k) for k in PTR_TEXT)
    ok = ok and all(DATA <= word(k) < DATA + ORIG_DATA_LEN for k in PTRS if k not in PTR_TEXT)
    return bool(ok)


def compare_unit(nn, O, base, status, run_ok, global_ok, defined_names, image_names):
    import macho_obj
    u = collections.OrderedDict(source=cand(nn), source_sha256=sha(cand(nn)))
    p = os.path.join(base, out(nn))
    dep_ok = run_ok and status[0][1] == '0'
    compiled = run_ok and status[1][1] == '0' and os.path.isfile(p)
    de = open(os.path.join(base, '_log', '00.err'), 'rb').read()
    ce = open(os.path.join(base, '_log', '01.err'), 'rb').read()
    u['dep_stderr'] = de.decode('latin1')[:3000]
    u['stderr'] = ce.decode('latin1')[:6000]
    u['stderr_empty'] = de == b'' and ce == b''
    if not compiled:
        u.update(judge(run_ok, dep_ok, False, None, None, None, None, global_ok, False, u['stderr_empty']))
        return u
    d = open(p, 'rb').read()
    ob = macho_obj.parse(d)
    u['object'] = [p, sha(p)]
    u['sections'] = [[s['segname'], s['sectname'], s['size'], s.get('nreloc')] for s in ob['sections']]
    syms = obj_symbols(ob)
    u['symbols'] = sorted(syms)
    tg = reloc_targets(ob, d)
    u['targets_outside'] = [list(t) for t in tg if not t[5]][:20]
    g = gates(ob, syms, defined_names, image_names, tg)
    u['gates'] = g
    places = {k: int(v, 16) for k, v in want_places().items()}
    sname = {s['index']: '%s,%s' % (s['segname'], s['sectname']) for s in ob['sections']}
    c = O.mod.compare(O.img, p, places, None, {'__TEXT,__text'})          # as plan 958: only the text counts as given by symbol
    u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    u['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
    u['sections_l1'] = c.get('sections')
    u['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], image_range=f['image_range'], verdict=f['verdict'],
                           bytes=f['byte_differences'], refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified']),
                           unverified_why=f['refs_unverified'][:8], diff_offsets=f['diff_offsets'][:24], ref_diff_offsets=f['ref_diff_offsets'][:24],
                           data_sections={sname[k]: v for k, v in sorted(f['data_sections'].items())}) for f in c['functions']]
    ds = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__DATA', '__data')]
    l1d = (c.get('sections') or {}).get('__DATA,__data')
    u['data'] = data_check(d[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if len(ds) == 1 else None, ds[0]['relocs'] if len(ds) == 1 else [],
                           O.img.read(DATA, ORIG_DATA_LEN), l1d, g['k'])
    u.update(judge(run_ok, dep_ok, True, g, u['l1'], u['placements'], u['functions'], global_ok, u['data']['ok'], u['stderr_empty']))
    return u


def cmd_compare(nn, outp):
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
    S['original_ok'] = original_ok(O)
    S['previous_ok'] = sha(REC981[0]).startswith(REC981[1])
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'stage_ok', 'fingerprints_ok', 'original_ok', 'previous_ok'))
    defined_names = {y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] in ('SECT', 'ABS')}
    image_names = {y['name'] for y in O.img.o['symbols'] if not y['stab']}
    runs, exps = commands(nn)
    rdir, pub, base, status, chk, failed = run_info(nn, runs, exps)
    run_ok = all(chk.values())
    S['run'] = dict(status_lines=status, failed=failed, run_checks=chk, run_ok=run_ok)
    S['units'] = collections.OrderedDict([(UNIT, compare_unit(nn, O, base, status, run_ok, S['global_ok'], defined_names, image_names))])
    S['status'] = {k: v['status'] for k, v in S['units'].items()}
    S['supported'] = all(v['supported'] is True for v in S['units'].values())
    here = os.path.dirname(os.path.abspath(__file__))
    files = [BASE + '.manifest.json', stage(nn) + '.manifest.json', FP_BASE, REC981[0], W.G1X_CMD, cand(nn)] + list(fp(nn)) + \
        [os.path.join('08_build/runs/tools', rid(nn) + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'output.manifest')] + \
        ([collect_path(nn)] if os.path.exists(collect_path(nn)) else [])
    json.dump(dict(plan=984, decision=['D314'], iteration=vid(nn), stage=stage(nn), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={n: sha(os.path.join(here, n)) for n in ('m4_sparc_espm.py', 'm4_sparc_mdc.py', 'm5_sparc_vmunix.py', 'm3_sparc_wide.py',
                                                                  'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py',
                                                                  'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); probe stage only, 07 unchanged; the candidate is written from the original bytes; '
                          'the unit ESP (plan 983) is a clue from the text references and the data layout, not a proof of the original file; a prefix '
                          'K < 58 shows progress, not support; the source order is a hypothesis tested by bytes; the file, structure, field and '
                          'variable names are provisional; the owners of the commons are not decided; a supported probe is not an acceptance',
                   summary=S), open(outp, 'w'), indent=1)
    v = S['units'][UNIT]
    print(json.dumps(dict(global_checks=[S[k] for k in ('image_sha_ok', 'stage_ok', 'fingerprints_ok', 'original_ok', 'previous_ok')], run_ok=run_ok,
                          failed=failed, status=v['status'], k=v.get('k'), matched=v.get('matched'), sections=v.get('sections'), l1=v.get('l1'),
                          data=v.get('data'), stderr_empty=v['stderr_empty'], targets_outside=v.get('targets_outside'),
                          gates={a: b for a, b in (v.get('gates') or {}).items()},
                          functions=[(f['names'], f['verdict'], f['bytes'], f['refs_differ'], f['refs_unverified'], f['diff_offsets'],
                                      f['ref_diff_offsets'], f['unverified_why']) for f in v.get('functions', []) if f['verdict'] != 'MATCH'],
                          stderr=v['stderr'][:1500]), indent=1))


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
