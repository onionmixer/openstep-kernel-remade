#!/usr/bin/env python3
"""m4_sparc_spm.py -- plan 982 (M4-SPARC-52, D306): byte probe of the unit S of the scsi_control.c group (plan 975.2; after plan 981 the
unit R took _scsi_chkdma): thirteen named functions _scsi_poll .. _scsi_cmd_decode, text [0xf00b8f08, 0xf00b949c) 1428 B; the __data
0xf011f4e8 (the original interval is 1248 B, no image symbol: a word 60 at 0, four pointer tables at 4/244/632/1068 of 10/21/18/4 entries
(53 pointer words), 59 strings, the last ending at 1245, zero 1245-1248; the object's __data is 1245 or 1248 B with exactly the 53 VANILLA
relocations) and the __bss 0xf0131808 (one buffer used by _scsi_dname/_scsi_rname/_scsi_mname/_scsi_cmd_decode, no image symbol; its size
64 is a chosen candidate bounded by the next referenced address 0xf0131848, not fixed by bytes).  Iteration pNN:
scratch/p982/iter/pNN/scsi_subr.c (written from the original bytes) added at src/bsd/dev/sparc/ to a copy of m3p981-stage, compiled with the
plan 947 SPARC line of the x86 G1X machdep.c line with the source moved there (-M and compile), one run m4p982-sparc-pNN.  Judged as plan 980
(derived from m4_sparc_rdm.py by scratch/p982/derive_spm.py with one unit; the strings are the non-zero runs outside the pointer words and the
+0 word, plan 982.4): sections, definitions incl. the local data/bss symbols, exactly the 53 __data relocations, external undefined (value 0)
or COMMON with an original name, local names not image names, no external relocation designating a local, alignment, the relocation-aware
data check, empty -M and compile stderr, l1_sparc with the text, the data and the bss pinned; 'text and data supported, bss unverified' when
only the zero-fill __bss is unverified and exactly the four bss users are MATCH_UNVERIFIED.  07 unchanged; SPARC only; nothing is accepted
here.  The file boundary, the use of the unreferenced table and the buffer size are not decided by this probe.
  python3 10_tools/reconstruction/m4_sparc_spm.py stage NN | cmd NN | collect-ok NN COLLECT_OUTPUT | compare NN RECORD.json
"""
import sys, os, json, hashlib, collections, re, shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vmunix as V
import m3_sparc_wide as W
import m4_sparc_mdc as MDC
from m5_sparc_vmkern import obj_symbols

BASE = '08_build/runs/tools/m3p981-stage'
BASE_SHA = 'db0a5174681ea29fd8c6d9528d387b94552bcd42e44a14e4567de34773759a77'   # = the plan 981 record's pin (asserted in base_sha)
G1X_SHA = 'deaee38697c45688608e96d58892df83eb6420bfb74ced3c90ecffb4a7335cf5'
FP_BASE = '08_build/artifacts/m3p981/tools-post.txt'
REC981 = ('09_validation/reconstruction/m4-sparc-rs-adopt-20261205.json', '85cfb324')
MAX_ITER = 8                                        # plan 982.2
X86_SRC = 'src/src/machdep/i386/machdep.c'
X86_OUT = 'stage/L2_342__machdep.o'
LOCAL_TEXT = []                                     # every S function has an original symbol
FUNCS1 = [('_scsi_poll', 0xf00b8f08, 240), ('_scsi_pollintr', 0xf00b8ff8, 12), ('_makecom_g0', 0xf00b9004, 136), ('_makecom_g0_s', 0xf00b908c, 140),
          ('_makecom_g1', 0xf00b9118, 140), ('_makecom_g5', 0xf00b91a4, 140), ('_get_pktiopb', 0xf00b9230, 196), ('_free_pktiopb', 0xf00b92f4, 56),
          ('_scsi_cookie', 0xf00b932c, 12), ('_scsi_dname', 0xf00b9338, 92), ('_scsi_rname', 0xf00b9394, 68), ('_scsi_mname', 0xf00b93d8, 92),
          ('_scsi_cmd_decode', 0xf00b9434, 104)]
LEFT = ('_scsi_chkdma', 0xf00b8ebc, 76)
DATA = 0xf011f4e8
ORIG_DATA_LEN = 1248
DATA_SIZES = (1245, 1248)
DATA_DEFS = [('_scsi_poll_busycnt', 'SECT', '__data', False, 0), ('_scsi_dtype_names', 'SECT', '__data', False, 4),
             ('_scsi_reason_names', 'SECT', '__data', False, 244), ('_scsi_msg_names', 'SECT', '__data', False, 632),
             ('_scsi_extmsg_names', 'SECT', '__data', False, 1068)]      # provisional local names
ORIG_DATA_DEFS = []                                 # no image symbol in the S data
INIT_WORDS = [(0, bytes.fromhex('0000003c'))]       # plan 982.4: the word 60 at 0 (covered in original_ok)
STRINGS = [(48, b'Communications\x00'), (64, b'Changer\x00'), (72, b'Optical\x00'), (80, b'Scanner\x00'), (88, b'Read-Only Direct Access\x00'), (112, b'Write-Once/Read-Many\x00'), (136, b'Processor\x00'), (152, b'Printer\x00'), (160, b'Sequential Access\x00'), (184, b'Direct Access\x00'), (200, b'Not Present\x00'), (216, b'<unknown device type 0x%x>\x00'), (328, b'unexpected_bus_free\x00'), (352, b'id_fail\x00'), (360, b'bdr_fail\x00'), (376, b'per_fail\x00'), (392, b'nop_fail\x00'), (408, b'reject_fail\x00'), (424, b'abort_fail\x00'), (440, b'ide_fail\x00'), (456, b'xid_fail\x00'), (472, b'nomsgout\x00'), (488, b'badmsg\x00'), (496, b'sts_ovr\x00'), (504, b'ovr\x00'), (512, b'data_ovr\x00'), (528, b'timeout\x00'), (536, b'aborted\x00'), (544, b'reset\x00'), (552, b'tran_err\x00'), (568, b'dma_derr\x00'), (584, b'incomplete\x00'), (600, b'cmplt\x00'), (608, b'<unkown reason 0x%x>\x00'), (704, b'TERMINATE PROCESS\x00'), (728, b'RELEASE RECOVERY\x00'), (752, b'INITIATE RECOVERY\x00'), (776, b'CLEAR QUEUE\x00'), (792, b'ABORT TAG\x00'), (808, b'BUS DEVICE RESET\x00'), (832, b'LINKED COMMAND COMPLETE (W/FLAG)\x00'), (872, b'LINKED COMMAND COMPLETE\x00'), (896, b'MESSAGE PARITY\x00'), (912, b'NO-OP\x00'), (920, b'REJECT\x00'), (928, b'ABORT\x00'), (936, b'INITIATOR DETECTED ERROR\x00'), (968, b'DISCONNECT\x00'), (984, b'RESTORE POINTERS\x00'), (1008, b'SAVE DATA POINTER\x00'), (1032, b'EXTENDED\x00'), (1048, b'COMMAND COMPLETE\x00'), (1088, b'IGNORE WIDE RESIDUE\x00'), (1112, b'ORDERED QUEUE TAG\x00'), (1136, b'HEAD OF QUEUE TAG\x00'), (1160, b'SIMPLE QUEUE TAG\x00'), (1184, b'IDENTIFY\x00'), (1200, b'<unknown msg 0x%x>\x00'), (1224, b'<undecoded cmd 0x%x>\x00')]
RELOC_ADDRS = list(range(4, 44, 4)) + list(range(244, 328, 4)) + list(range(632, 704, 4)) + list(range(1068, 1084, 4))   # plan 982.1: 53 words
BEFORE = bytes.fromhex('6300000000000000')          # the end of the accepted R data (plan 981)
AFTER = bytes.fromhex('4028232973637369')           # the start of the accepted T data at G11 ('@(#)scsi')
BSS = (0xf0131808, 64)                              # place by the references; size chosen (upper bound 0xf0131848), plan 982.2
BSS_DEFS = [('_scsi_name_buf', 'SECT', '__bss', False, 0)]
BSS_USERS = ['_scsi_dname', '_scsi_rname', '_scsi_mname', '_scsi_cmd_decode']
BSS_ONLY = ['__DATA,__bss: unverified']

U = collections.OrderedDict()
U['scsi_subr'] = dict(key='S', rel='src/bsd/dev/sparc/scsi_subr.c', funcs=FUNCS1, local_text=LOCAL_TEXT,
                      neighbours=(LEFT, ('_pkt_transport', 0xf00b949c)))
MH_OBJECT = 1
LIST_KEYS = ('commons', 'undefined', 'data_size')    # diagnostics, not gates


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def vid(nn):
    assert re.match(r'^[0-9]{2}$', nn) and 1 <= int(nn) <= MAX_ITER, nn
    return 'p' + nn


stage = lambda nn: '08_build/runs/tools/m4p982-%s-stage' % vid(nn)
rid = lambda nn: 'm4p982-sparc-%s' % vid(nn)
cand = lambda nn, unit: 'scratch/p982/iter/%s/%s.c' % (vid(nn), unit)
out = lambda nn, unit: 'P982%s__%s__%s.o' % (vid(nn), U[unit]['key'], unit)
collect_path = lambda nn: 'scratch/p982/collect-%s.out' % vid(nn)
fp = lambda nn: ('08_build/artifacts/m4p982/%s-tools-pre.txt' % vid(nn), '08_build/artifacts/m4p982/%s-tools-post.txt' % vid(nn))


# ---- pure parts (tested by test_m4_sparc_rdm.py) ----
def commands_from(g1x_text, nn):
    """[dep S, compile S], [EXPECT S]: the SPARC line of the x86 G1X machdep.c line, source moved."""
    G = [l for l in g1x_text.split('\n') if l.startswith('RUN ') and ' -c ' in l and ' -M ' not in l]
    m = [l for l in G if (' -c %s ' % X86_SRC) in l]
    assert len(m) == 1 and m[0].endswith(' -o ' + X86_OUT), m
    a = m[0].split()
    R, E = [], []
    for unit in U:
        xl = MDC.sparc_x_line(m[0], out(nn, unit))
        b = xl.split()
        assert len(a) == len(b) and [i for i in range(len(a)) if a[i] != b[i]] == [3, 35, len(a) - 1]
        w = list(b)
        w[w.index('-c') + 1] = 'src/' + U[unit]['rel']
        comp = ' '.join(w)
        assert [i for i in range(len(a)) if a[i] != w[i]] == [3, 35, a.index('-c') + 1, len(a) - 1]
        dep = W.dep_line(comp)
        assert dep.split()[-2:] == ['-M', 'src/' + U[unit]['rel']]
        R += [dep, comp]
        E.append('EXPECT ' + out(nn, unit))
    return R, E


def data_defs_from(symbols, d0, d1):
    """the original's data definitions inside [d0, d1) as gate entries (name, 'SECT', '__data', external, offset)."""
    return sorted((y['name'], 'SECT', '__data', bool(y['ext']), y['value'] - d0) for y in symbols
                  if not y['stab'] and y['kind'] == 'SECT' and d0 <= y['value'] < d1)


def strings_from(b):
    """C strings (printable run >= 4 then NUL) in b, scanned as plan 965/967 facts: [(offset, bytes incl. NUL)]."""
    res, k = [], 0
    while k < len(b):
        j = k
        while j < len(b) and (32 <= b[j] < 127 or b[j] in (9, 10)):
            j += 1
        if j - k >= 4 and j < len(b) and b[j] == 0:
            res.append((k, bytes(b[k:j + 1])))
            k = j + 1
        else:
            k += 1
    return res


def gates(ob, syms, unit, original_names, image_names):
    """MH_OBJECT, SPARC big-endian; sections exactly __text (the unit's size), one ordinary __data whose size is one of DATA_SIZES and one
    zero-fill __bss of BSS[1]; text definitions = the unit's functions at their relative places (LOCAL_TEXT local, the others external);
    __data/__bss definitions = DATA_DEFS + BSS_DEFS exactly; __data relocations exactly at RELOC_ADDRS (shape checked in data_check; text
    relocations are judged by L1); others only external undefined (value 0) or external COMMON whose name is an original defined symbol; no
    local definition carries an image symbol name and no external relocation designates a local (plan 965.6); the pinned places are multiples
    of the section alignments; no duplicate names."""
    u = U[unit]
    funcs = u['funcs']
    a0 = funcs[0][1]
    secs = [(s['segname'], s['sectname']) for s in ob['sections']]
    size = {(s['segname'], s['sectname']): s['size'] for s in ob['sections']}
    stype = {(s['segname'], s['sectname']): s.get('flags', 0) & 0xff for s in ob['sections']}
    want = [('__TEXT', '__text'), ('__DATA', '__data'), ('__DATA', '__bss')]
    sec_ok = (sorted(secs) == sorted(want) and len(secs) == len(want) and size[('__TEXT', '__text')] == MDC.size_of(funcs)
              and size[('__DATA', '__data')] in DATA_SIZES and stype[('__DATA', '__data')] == 0
              and size[('__DATA', '__bss')] == BSS[1] and stype[('__DATA', '__bss')] == 1)
    tdefs = sorted(x for x in syms if x[1] == 'SECT' and x[2] == '__text')
    ddefs = sorted(x for x in syms if x[1] == 'SECT' and x[2] in ('__data', '__bss'))
    other_sect = [x for x in syms if x[1] == 'SECT' and x[2] not in ('__text', '__data', '__bss')]
    rest = [x for x in syms if x[1] != 'SECT']
    names = [x[0] for x in syms]
    lidx = [i for i, y in enumerate(ob.get('symbols', [])) if not y['stab'] and y['kind'] == 'SECT' and not y['ext']]
    lnames = [x[0] for x in syms if x[1] == 'SECT' and not x[3]]
    ext_to_local = [(s['sectname'], r['address']) for s in ob['sections'] for r in s.get('relocs', [])
                    if not r.get('scattered') and r.get('extern') and r['symbolnum'] in lidx]
    ds = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__DATA', '__data')]
    pins = {('__TEXT', '__text'): a0, ('__DATA', '__data'): DATA, ('__DATA', '__bss'): BSS[0]}
    align_ok = all(k in pins and pins[k] % (1 << s['align']) == 0
                   for s in ob['sections'] for k in [(s['segname'], s['sectname'])]) if all('align' in s for s in ob['sections']) else False
    return collections.OrderedDict(
        mh_object=ob['filetype'] == MH_OBJECT,
        sparc_big_endian=ob['cputype'] == 14 and ob['endian'] in ('big', '>'),
        sections_ok=sec_ok,
        data_size=size.get(('__DATA', '__data')),
        definitions_ok=(tdefs == sorted((n, 'SECT', '__text', n not in u['local_text'], a - a0) for n, a, s in funcs)
                        and ddefs == sorted(DATA_DEFS + BSS_DEFS) and not other_sect),
        data_reloc_addrs=len(ds) == 1 and sorted(r_['address'] for r_ in ds[0].get('relocs', [])) == RELOC_ADDRS
                         and ds[0].get('nreloc', 0) == len(RELOC_ADDRS),
        local_names_ok=not any(n in image_names for n in lnames),
        no_extern_to_local=len(lidx) == len(lnames) and not ext_to_local,
        align_ok=align_ok,
        others_ok=all((k == 'UNDF' and e and v == 0) or (k == 'COMMON' and e and n in original_names) for n, k, ss, e, v in rest),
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


def data_check(db, relocs, orig, strings, l1_data):
    """the plan 973 check: bytes outside the relocation fields = the original prefix, the strings in place (no relocation inside), the
    relocation fields by L1 (its __DATA,__data section: no byte difference, no reference that differs or is unverified, one L1 reference
    per relocation), the uncovered tail of the original interval zero."""
    if db is None:
        return dict(ok=False, length=None)
    try:
        m = reloc_mask(len(db), relocs)
    except AssertionError:
        return dict(ok=False, length=len(db), relocs=len(relocs), reloc_shape=False)
    fits = len(db) <= len(orig)
    masked = fits and all(m[j] or db[j] == orig[j] for j in range(len(db)))
    content = all(db[k:k + len(s)] == s and not any(m[k:k + len(s)]) for k, s in strings)
    l1 = (l1_data is not None and l1_data.get('byte_differences') == 0 and l1_data.get('refs_differ') == 0
          and l1_data.get('refs_unverified') == 0 and l1_data.get('references') == len(relocs))
    tail = orig[len(db):] if fits else None
    return dict(ok=bool(masked and content and l1 and tail == b'\0' * len(tail)), length=len(db), relocs=len(relocs), reloc_shape=True,
                masked_prefix=masked, content=content, l1_data=l1, uncovered=len(tail) if fits else None,
                uncovered_zero=fits and tail == b'\0' * len(tail))


def data_check_s(db, relocs, orig, l1_data):
    """data_check with the plan 982 expectations: the 59 strings STRINGS, the relocation addresses exactly RELOC_ADDRS (53), the size one of
    DATA_SIZES, the original interval ORIG_DATA_LEN bytes."""
    r = data_check(db, relocs, orig, STRINGS, l1_data)
    r['reloc_addrs'] = sorted(x['address'] for x in relocs)
    r['reloc_addrs_ok'] = r['reloc_addrs'] == RELOC_ADDRS
    r['size_ok'] = db is not None and len(db) in DATA_SIZES
    r['orig_len_ok'] = len(orig) == ORIG_DATA_LEN
    r['ok'] = bool(r['ok'] and r['reloc_addrs_ok'] and r['size_ok'] and r['orig_len_ok'])
    return r


def want_places(unit):
    return {'__TEXT,__text': hex(U[unit]['funcs'][0][1]), '__DATA,__data': hex(DATA), '__DATA,__bss': hex(BSS[0])}


def judge(run_ok, dep_ok, compiled, g, l1, placements, functions, unit, global_ok, data_ok, stderr_empty, bss_relocs):
    """functions: [{names, section, range, image_range, verdict, bytes, refs_differ, refs_unverified, data_sections (by section name)}];
    stderr_empty: the -M and the compile stderr files are both empty (plan 967.3); bss_relocs: text relocations designating the __bss (plan
    963 form).  'text and data supported, bss unverified' needs exactly BSS_USERS as MATCH_UNVERIFIED with only the __bss unverified."""
    none = dict(text_data_supported=False, bss_only_unverified=False, supported=False)
    if not run_ok or not global_ok:
        return dict(status='invalid', **none)
    if not dep_ok:
        return dict(status='preprocess failed', **none)
    if not compiled:
        return dict(status='compile failed', **none)
    if not gate_ok(g):
        return dict(status='gate', **none)
    u = U[unit]
    a0 = u['funcs'][0][1]
    want = [(n, [a - a0, a - a0 + s], [a, a + s]) for n, a, s in u['funcs']]
    tf = [f for f in functions if f['section'] == '__TEXT,__text']
    shape = (placements == want_places(unit) and len(tf) == len(u['funcs'])
             and all(n in f['names'] and f['range'] == wr and f['image_range'] == wi for f, (n, wr, wi) in zip(tf, want)))
    clean = all(not f['bytes'] and not f['refs_differ'] and not f['refs_unverified'] for f in functions)
    sup = (shape and clean and data_ok and all(f['verdict'] == 'MATCH' for f in functions) and l1['verdict'] == 'OBJECT_MATCH'
           and l1['reasons'] == [] and stderr_empty is True)
    bss = False
    if not sup:
        def unv_ok(f):
            ds = f['data_sections']
            if f['verdict'] == 'MATCH':
                return all(v == 'ok' for v in ds.values()) and '__DATA,__bss' not in ds
            return (f['verdict'] == 'MATCH_UNVERIFIED' and ds.get('__DATA,__bss') == 'unverified'
                    and all(v == 'ok' for s, v in ds.items() if s != '__DATA,__bss'))
        users = sorted(f['names'][0] for f in tf if '__DATA,__bss' in f['data_sections'])
        bss = (shape and clean and data_ok and all(unv_ok(f) for f in functions) and users == sorted(BSS_USERS)
               and bss_relocs >= len(BSS_USERS) and l1['verdict'] == 'NOT_MATCH' and l1['reasons'] == BSS_ONLY and stderr_empty is True)
    return dict(status='supported' if sup else 'text and data supported, bss unverified' if bss else 'not supported',
                text_data_supported=sup or bss, bss_only_unverified=bss, supported=sup)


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
    assert w == {e[0]: e[2] for e in m['files']} and all(U[u]['rel'] not in w for u in U)
    return w


def stage_check(nn):
    bw = base_check()
    m = json.load(open(stage(nn) + '.manifest.json'))
    w = P.walk(stage(nn))
    added = {U[u]['rel']: sha(cand(nn, u)) for u in U}
    assert set(w) == set(bw) | set(added) and len(set(w)) == len(bw) + 1 and all(w[k] == bw[k] for k in bw) and all(w[k] == h for k, h in added.items())
    assert m == dict(plan=982, iteration=vid(nn), base=BASE, base_manifest_sha256=BASE_SHA, stage=stage(nn), added=added,
                     sources={U[u]['rel']: cand(nn, u) for u in U})
    return w


def cmd_stage(nn):
    base_check()
    st = stage(nn)
    c1 = cand(nn, 'scsi_subr')
    assert not os.path.exists(st) and os.path.isfile(c1), st
    shutil.copytree(BASE, st, symlinks=False)
    for u in U:
        d = os.path.join(st, U[u]['rel'])
        assert not os.path.exists(d)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copyfile(cand(nn, u), d)
        os.chmod(d, 0o644)
    json.dump(dict(plan=982, iteration=vid(nn), base=BASE, base_manifest_sha256=BASE_SHA, stage=st, added={U[u]['rel']: sha(cand(nn, u)) for u in U},
                   sources={U[u]['rel']: cand(nn, u) for u in U}), open(st + '.manifest.json', 'w'), indent=1)
    w = stage_check(nn)
    print('stage', st, len(w), 'added 1')


def cmd_cmd(nn):
    stage_check(nn)
    runs, exps = commands(nn)
    p = os.path.join('08_build/runs/tools', rid(nn) + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 982 (%s): the S byte-probe candidate scsi_subr compiled for SPARC '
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
    """the original (plan 982.1): the functions at their addresses, contiguous, exactly the unit's external names as section symbols inside
    its text, the left neighbour ending and the right one starting at its ends, nothing between; the data interval: BEFORE right before and
    AFTER right after its 1248 bytes, no image definition, the word 60 at 0 (INIT_WORDS), the 59 strings in place, every other byte outside
    the 53 pointer words zero, exactly the 53 aligned words pointing into an image section and each pointing at the start of one of the
    strings; the bss interval: no section symbol inside it."""
    syms = [y for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT']
    ok = True
    for unit in U:
        u = U[unit]
        f = u['funcs']
        t0, t1 = f[0][1], f[-1][1] + f[-1][2]
        (ln, la, ls), (rn, ra) = u['neighbours']
        ok = ok and MDC.contiguous(f)
        for n, a, s in f:
            if n in u['local_text']:
                ok = ok and not any(y['value'] == a for y in syms)
            else:
                ok = ok and O.single(n) == a
        ok = ok and sorted(y['name'] for y in syms if t0 <= y['value'] < t1) == sorted(n for n, a, s in f if n not in u['local_text'])
        ok = ok and O.single(ln) == la and la + ls == t0 and O.single(rn) == ra == t1
        ok = ok and not any(la < y['value'] < t0 for y in syms)
    d = O.img.read(DATA, ORIG_DATA_LEN)
    ok = ok and O.img.read(DATA - 8, 8) == BEFORE and O.img.read(DATA + ORIG_DATA_LEN, 8) == AFTER
    ok = ok and data_defs_from(O.img.o['symbols'], DATA, DATA + ORIG_DATA_LEN) == ORIG_DATA_DEFS
    ok = ok and all(d[k:k + len(s)] == s for k, s in STRINGS)
    ok = ok and all(d[k:k + len(w)] == w for k, w in INIT_WORDS)           # plan 982.4
    cov = bytearray(ORIG_DATA_LEN)
    for k, s in STRINGS:
        for j in range(k, k + len(s)):
            cov[j] = 1
    for k in RELOC_ADDRS + [k_ for k_, w in INIT_WORDS]:
        for j in range(k, k + 4):
            cov[j] = 1
    ok = ok and all(cov[j] or d[j] == 0 for j in range(ORIG_DATA_LEN))
    secs = O.img.o['sections']
    ptr = [k for k in range(0, ORIG_DATA_LEN, 4) if any(s['addr'] <= int.from_bytes(d[k:k + 4], 'big') < s['addr'] + s['size'] for s in secs)]
    starts = {k for k, s in STRINGS}
    ok = ok and ptr == RELOC_ADDRS and all(int.from_bytes(d[k:k + 4], 'big') - DATA in starts for k in ptr)
    ok = ok and not any(BSS[0] <= y['value'] < BSS[0] + BSS[1] for y in syms)
    return bool(ok)


def compare_unit(nn, unit, O, base, status, run_ok, global_ok, original_names, image_names, j):
    import macho_obj
    u = collections.OrderedDict(source=cand(nn, unit), source_sha256=sha(cand(nn, unit)))
    p = os.path.join(base, out(nn, unit))
    dep_ok = run_ok and status[2 * j][1] == '0'
    compiled = run_ok and status[2 * j + 1][1] == '0' and os.path.isfile(p)
    de = open(os.path.join(base, '_log', '%02d.err' % (2 * j)), 'rb').read()
    ce = open(os.path.join(base, '_log', '%02d.err' % (2 * j + 1)), 'rb').read()
    u['dep_stderr'] = de.decode('latin1')[:3000]
    u['stderr'] = ce.decode('latin1')[:6000]
    u['stderr_empty'] = de == b'' and ce == b''
    if not compiled:
        u.update(judge(run_ok, dep_ok, False, None, None, None, None, unit, global_ok, False, u['stderr_empty'], 0))
        return u
    d = open(p, 'rb').read()
    ob = macho_obj.parse(d)
    u['object'] = [p, sha(p)]
    u['sections'] = [[s['segname'], s['sectname'], s['size'], s.get('nreloc')] for s in ob['sections']]
    syms = obj_symbols(ob)
    u['symbols'] = sorted(syms)
    g = gates(ob, syms, unit, original_names, image_names)
    u['gates'] = g
    places = {k: int(v, 16) for k, v in want_places(unit).items()}
    sname = {s['index']: '%s,%s' % (s['segname'], s['sectname']) for s in ob['sections']}
    c = O.mod.compare(O.img, p, places, None, {'__TEXT,__text'})          # as plan 958: only the text counts as given by symbol
    u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    u['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
    u['sections_l1'] = c.get('sections')
    u['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], image_range=f['image_range'], verdict=f['verdict'],
                           bytes=f['byte_differences'], refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified']),
                           diff_offsets=f['diff_offsets'][:16], ref_diff_offsets=f['ref_diff_offsets'][:16],
                           data_sections={sname[k]: v for k, v in sorted(f['data_sections'].items())}) for f in c['functions']]
    ds = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__DATA', '__data')]
    l1d = (c.get('sections') or {}).get('__DATA,__data')
    u['data'] = data_check_s(d[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if len(ds) == 1 else None, ds[0]['relocs'] if len(ds) == 1 else [],
                             O.img.read(DATA, ORIG_DATA_LEN), l1d)
    tsec = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__TEXT', '__text')][0]
    bidx = [s['index'] for s in ob['sections'] if (s['segname'], s['sectname']) == ('__DATA', '__bss')]
    u['bss_relocs'] = 0
    if bidx:                                                              # plan 963 form
        import sparc_reloc as R
        for i, r, pair in R.entries(tsec['relocs']):
            if not r.get('extern') and r.get('symbolnum') == bidx[0]:
                u['bss_relocs'] += 1
            elif r.get('scattered') and r.get('value') is not None and any(s['index'] == bidx[0] and s['addr'] <= r['value'] < s['addr'] + s['size'] for s in ob['sections']):
                u['bss_relocs'] += 1
    u.update(judge(run_ok, dep_ok, True, g, u['l1'], u['placements'], u['functions'], unit, global_ok, u['data']['ok'], u['stderr_empty'],
                   u['bss_relocs']))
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
    original_names = {y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT'}
    image_names = {y['name'] for y in O.img.o['symbols'] if not y['stab']}
    runs, exps = commands(nn)
    rdir, pub, base, status, chk, failed = run_info(nn, runs, exps)
    run_ok = all(chk.values())
    S['run'] = dict(status_lines=status, failed=failed, run_checks=chk, run_ok=run_ok)
    S['units'] = collections.OrderedDict((unit, compare_unit(nn, unit, O, base, status, run_ok, S['global_ok'], original_names, image_names, j))
                                         for j, unit in enumerate(U))
    S['status'] = {k: v['status'] for k, v in S['units'].items()}
    S['supported'] = all(v['supported'] is True for v in S['units'].values())
    here = os.path.dirname(os.path.abspath(__file__))
    files = [BASE + '.manifest.json', stage(nn) + '.manifest.json', FP_BASE, REC981[0], W.G1X_CMD] + [cand(nn, u) for u in U] + list(fp(nn)) + \
        [os.path.join('08_build/runs/tools', rid(nn) + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'output.manifest')] + \
        ([collect_path(nn)] if os.path.exists(collect_path(nn)) else [])
    json.dump(dict(plan=982, decision=['D306'], iteration=vid(nn), stage=stage(nn), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={n: sha(os.path.join(here, n)) for n in ('m4_sparc_spm.py', 'm4_sparc_rdm.py', 'm4_sparc_mdc.py', 'm5_sparc_vmunix.py', 'm3_sparc_wide.py',
                                                                  'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py',
                                                                  'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); probe stage only, 07 unchanged; the candidate is written from the original bytes; '
                          'the unit S (plan 975.2) is a clue from the text references and the data layout, not a proof of the original file; the '
                          'source order (the word, the functions, each table before its user) is a hypothesis tested by bytes; the use of the '
                          'unreferenced table at 1068 is not decided; a zero-fill __bss cannot be compared by content and the buffer size 64 is a '
                          'chosen candidate (the place is inferred from the references, the size is not fixed by bytes); the original text of the '
                          '_scsi_poll ending is not decided; _blkclr/_bzero are one address; the file, structure, field and variable names are '
                          'provisional; a supported probe is not an acceptance',
                   summary=S), open(outp, 'w'), indent=1)
    print(json.dumps(dict(global_checks=[S[k] for k in ('image_sha_ok', 'stage_ok', 'fingerprints_ok', 'original_ok', 'previous_ok')], run_ok=run_ok,
                          failed=failed, supported=S['supported'],
                          units={k: dict(status=v['status'], sections=v.get('sections'), l1=v.get('l1'), data=v.get('data'), stderr_empty=v['stderr_empty'], bss_relocs=v.get('bss_relocs'),
                                         gates={a: b for a, b in (v.get('gates') or {}).items()},
                                         functions=[(f['names'], f['verdict'], f['bytes'], f['refs_differ'], f['refs_unverified'], f['diff_offsets'],
                                                     f['ref_diff_offsets']) for f in v.get('functions', [])],
                                         stderr=v['stderr'][:1500]) for k, v in S['units'].items()}), indent=1))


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
