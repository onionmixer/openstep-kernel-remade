#!/usr/bin/env python3
"""m0_abi_sparc.py -- plan 792 (M0-SPARC-2): check the SPARC ABI probe runs and record what they show.
D182: a SPARC tool next to m0_abi_probe.py (m68k), which is not changed.

  python3 10_tools/reconstruction/m0_abi_sparc.py RUN1 RUN2 OTOOL_DIR TOOLS_PRE TOOLS_POST I386_OBJC REPORT.json

RUN1, RUN2   published kr_run directories (08_build/runs/m0p792-abi1, -abi2), same inputs
OTOOL_DIR    target `otool -arch sparc -r / -rv / -tv` listings of RUN1's objects (<stem>.r.txt, .rv.txt, .tv.txt)
TOOLS_PRE/POST  krsha256 lines of the toolchain before and after the runs
I386_OBJC    the i386 H objc_probe.o of plan 412 (section-set comparison only)
Checks (792.4): a determinism and diagnostics, b relocations against otool, c layout tables and value instances
read twice (macho_obj and llvm-objdump), d disassembly of compiler -S vs otool vs capstone and the cited
observations, e ObjC sections, f .s preprocessing, g MIG output, h designated symbols, i tool hashes.
Every number is computed here.  The bitfield and layout predictions in FIELDS were fixed before the objects
were read (scratch/p792/predictions.json, plan 792).
"""
import sys, os, re, json, hashlib, subprocess, collections, struct

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
import sparc_reloc as R
import test_l1_sparc as T

LLVM = 'llvm-objdump-14'
CROSS = '09_validation/reconstruction/m0-toolchain-cross-20261009.json'
I386_LAYOUT = '09_validation/reconstruction/toolchain/c-layout-probe-20261001.json'
ABI = __import__('m0_abi_probe')
ABI_KEYS, INSTANCES, GLOBALS = ABI.ABI_KEYS, ABI.INSTANCES, ABI.GLOBALS
# (width, value, signed, bit offset from the most significant bit); fixed before reading (plan 792)
FIELDS = {
    '_kr_v_bfa': [(3, 5, 0, 0), (5, 17, 0, 3), (9, 300, 0, 8), (8, 0x5a, 0, 24)],
    '_kr_v_bfb': [(12, 0xabc, 0, 0), (12, 0x123, 0, 12), (12, 0x456, 0, 32)],
    '_kr_v_bfc': [(8, 0x11, 0, 0), (4, -3, 1, 8)],
    '_kr_v_bfd': [(4, 9, 0, 0), (4, 6, 0, 32)],
    '_kr_v_bfe': [(4, 3, 0, 0), (4, 12, 0, 4)],
    '_kr_v_bff': [(8, 0x22, 0, 0), (9, 0x1a5, 0, 8)],
    '_kr_v_s1': [(8, 0x11, 0, 0), (32, 0x22334455, 0, 32), (16, 0x6677, 0, 64)],
    '_kr_v_ll': [(64, 0x0102030405060708, 0, 0)],
}
DEFINES = dict(ABI.DEFINES)
DEFINES.pop('c_iasm')
DEFINES.pop('asm_pp_m68k')
DEFINES['c_iasm_sparc'] = ['_kr_ia_add', '_kr_ia_imm', '_kr_ia_tied', '_kr_ia_load', '_kr_ia_store', '_kr_ia_cc']
DEFINES['asm_pp_sparc'] = ['_kr_pp', '_kr_pp_leaf', '_kr_pp_data']
# numbers quoted in OBS, checked here: (decimal in the listing, hex meaning)
NUMBERS = [(1083179008, 0x40900000, 'float 4.5 bits'), (1074003968, 0x40040000, 'double 2.5 high word'),
           (1073217536, 0x3ff80000, 'double/long double 1.5 high word'), (16909060, 0x01020304, 'long long high word'),
           (84281096, 0x05060708, 'long long low word'), (1074528256, 0x400c0000, 'double 3.5 high word'),
           (1074921472, 0x40120000, 'double 4.5 high word (promoted float)'), (1075183616, 0x40160000, 'double 5.5 high word')]
# d: observations, each tied to a line of the compiler's own assembly (RUN1 out/)
OBS = [
    ('first six word arguments in %o0-%o5 (call delay slot loads the sixth)', 'sparc_O_c_call.s', 17, 'mov 6,%o5'),
    ('seventh word argument on the stack at [%sp+92]', 'sparc_O_c_call.s', 9, 'st %o0,[%sp+92]'),
    ('narrow constants widened in registers', 'sparc_O_c_call.s', 10, 'mov -2,%o0'),
    ('call has a delay slot (", 0" form)', 'sparc_O_c_call.s', 16, 'call _ext_narrow,0'),
    ('prototyped float argument passed as single bits in an integer register (4.5f)', 'sparc_O_c_call.s', 42, 'sethi %hi(1083179008),%o4'),
    ('double argument in an integer register pair, no 8-byte alignment (after a char: %o1:%o2)', 'sparc_O_c_call.s', 43, 'mov %o2,%o1'),
    ('  (low word)', 'sparc_O_c_call.s', 44, 'mov %o3,%o2'),
    ('long long argument in %o0:%o1, high word first', 'sparc_O_c_call.s', 62, 'sethi %hi(16909060),%o0'),
    ('  (low word in %o1)', 'sparc_O_c_call.s', 64, 'sethi %hi(84281096),%o1'),
    ('long double argument is 8 bytes (1.5 as a double) in %o3:%o4', 'sparc_O_c_call.s', 66, 'sethi %hi(1073217536),%o4'),
    ('variadic call: promoted float (4.5 as double) in %o3:%o4', 'sparc_O_c_call.s', 101, 'sethi %hi(1074921472),%g2'),
    ('variadic call: double 5.5 split between %o5 and [%sp+92]', 'sparc_O_c_call.s', 99, 'st %g0,[%sp+92]'),
    ('variadic call: long long at [%sp+96] by std', 'sparc_O_c_call.s', 96, 'std %o0,[%sp+96]'),
    ('unprototyped call promotes float 3.5 to double', 'sparc_O_c_call.s', 126, 'sethi %hi(1074528256),%o2'),
    ('struct arguments of every size passed as the address of a caller copy', 'sparc_O_c_call.s', 144, 'add %fp,-9,%o0'),
    ('  (struct{char} copy)', 'sparc_O_c_call.s', 146, 'stb %o1,[%fp-9]'),
    ('struct{char} result taken from %o0 (no unimp)', 'sparc_O_c_call.s', 204, 'nop'),
    ('struct{int,int} result: caller stores the buffer address at [%sp+64]', 'sparc_O_c_call.s', 208, 'st %o1,[%sp+64]'),
    ('  and an unimp word with the size follows the delay slot', 'sparc_O_c_call.s', 212, 'unimp 8'),
    ('struct{int[3]} result: unimp 12', 'sparc_O_c_call.s', 217, 'unimp 12'),
    ('struct{double} result: in memory, unimp 8', 'sparc_O_c_call.s', 222, 'unimp 8'),
    ('struct result callee reads the buffer from [%fp+64]', 'sparc_O_c_call.s', 401, 'ld [%fp+64],%g3'),
    ('  and returns past the unimp word', 'sparc_O_c_call.s', 408, 'jmp %i7+12'),
    ('struct{int} result in %o0', 'sparc_O_c_call.s', 393, 'restore %i0,1,%o0'),
    ('minimum frame with -fno-omit-frame-pointer: save %sp,-104 (SDK estimate 96)', 'sparc_O_c_call.s', 240, 'save %sp,-104,%sp'),
    ('signed char result sign-extended by the callee', 'sparc_O_c_call.s', 243, 'sra %i0,24,%i0'),
    ('unsigned char result zero-extended by the callee', 'sparc_O_c_call.s', 252, 'and %i0,0xff,%i0'),
    ('float argument arrives in %i0', 'sparc_O_c_call.s', 289, 'st %i0,[%fp-12]'),
    ('float result in %f0', 'sparc_O_c_call.s', 293, 'fadds %f2,%f3,%f0'),
    ('double argument arrives in %i0:%i1', 'sparc_O_c_call.s', 302, 'std %i0,[%fp-16]'),
    ('double result in %f0:%f1', 'sparc_O_c_call.s', 306, 'faddd %f2,%f4,%f0'),
    ('long double handled as double', 'sparc_O_c_call.s', 329, 'faddd %f2,%f4,%f0'),
    ('long long result in %i0:%i1 (high in %i0)', 'sparc_O_c_call.s', 316, 'addx %i0,0,%i0'),
    ('old-style definition: float parameter arrives as double in %i2:%i3', 'sparc_O_c_call.s', 457, 'std %i2,[%fp-16]'),
    ('plain int bitfield is signed (sra)', 'sparc_O_c_call.s', 478, 'sra %i0,29,%i0'),
    ('unsigned bitfield (srl)', 'sparc_O_c_call.s', 488, 'srl %i0,26,%i0'),
    ('values live across a call kept in %l registers', 'sparc_O_c_call.s', 498, 'ld [%i0],%l0'),
    ('floating values live across a call spilled to the frame (no callee-saved FP registers)', 'sparc_O_c_call.s', 508, 'std %f4,[%fp-16]'),
    ('int multiply calls .umul', 'sparc_O_c_call.s', 521, 'call .umul,0'),
    ('int divide calls .div', 'sparc_O_c_call.s', 686, 'call .div,0'),
    ('int remainder calls .rem', 'sparc_O_c_call.s', 690, 'call .rem,0'),
    ('unsigned divide calls .udiv', 'sparc_O_c_call.s', 702, 'call .udiv,0'),
    ('unsigned remainder calls .urem', 'sparc_O_c_call.s', 706, 'call .urem,0'),
    ('long long multiply calls __muldi3', 'sparc_O_c_call.s', 552, 'call __muldi3,0'),
    ('long long divide calls __divdi3', 'sparc_O_c_call.s', 568, 'call __divdi3,0'),
    ('long long to double calls __floatdidf', 'sparc_O_c_call.s', 661, 'call __floatdidf,0'),
    ('annulled floating branch', 'sparc_O_c_call.s', 638, 'fbge,a L69'),
    ('variadic callee stores register arguments into the argument area', 'sparc_H_c_vararg.s', 78, 'st %i1,[%fp+72]'),
    ('long double is 8 bytes (STABS)', 'sparc_H_c_vararg.s', 17, '.stabs "long double:t14=r1;8;0;"'),
    ('inline asm "=r","r" -> %i registers', 'sparc_O_c_iasm_sparc.s', 9, 'add %i0,%i1,%i0'),
    ('inline asm "I" immediate', 'sparc_O_c_iasm_sparc.s', 20, 'add %i0,100,%i0'),
    ('inline asm "0" tied operand', 'sparc_O_c_iasm_sparc.s', 31, 'add %i0,1,%i0'),
    ('inline asm "m" operand', 'sparc_O_c_iasm_sparc.s', 42, 'ld [%i0],%i0'),
    ('inline asm "=m" operand', 'sparc_O_c_iasm_sparc.s', 53, 'st %i1,[%i0]'),
    ('-fwritable-strings: string literal in .data', 'sparc_O_c_str.s', 1, '.data'),
    ('  aligned to 8 bytes', 'sparc_O_c_str.s', 2, '.align 3'),
    ('  and not merged with an equal literal', 'sparc_O_c_str.s', 19, '.ascii "kr-same\\0"'),
]


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# otool -rv type names (target output: the SECTDIFF family prints as HI22DIFF/LO10DIFF/SECTDIFF, glued to the
# scattered column when the name fills its field)
RV_NAMES = dict(T.NAMES, SECTDIFF='SECTDIFF', HI22_SECTDIFF='HI22DIFF', LO10_SECTDIFF='LO10DIFF', PB_LA_PTR='PB_LA_PTR')


def types_rv(text):
    out, cur = {}, None
    for l in text.splitlines():
        m = re.match(r'Relocation information \((\S+)\)', l)
        if m:
            cur = out.setdefault(m.group(1), [])
            continue
        w = l.split()
        if cur is None or not w or w[0] == 'address':
            continue
        if w[0] in ('True', 'False') and len(w) > 3 and w[3] == 'PAIR':
            cur.append(('PAIR', int(w[-1], 16) if 'other_part' in w else None))
        elif len(w) >= 6:
            cur.append((re.sub(r'(True|False)$', '', w[4]), None))
    return out


def expected_rv(o):
    e = {}
    for s in o['sections']:
        if not s['relocs']:
            continue
        rows, prev = [], None
        for r in s['relocs']:
            t = R.type_name(r)
            if t == 'PAIR':
                rows.append(('PAIR', None if prev == 'SECTDIFF' else r['address']))
            else:
                rows.append((RV_NAMES[t], None))
            prev = t
        e['%s,%s' % (s['segname'], s['sectname'])] = rows
    return e


def llvm(args, path):
    r = subprocess.run([LLVM] + args + [path], capture_output=True, text=True)
    assert r.returncode == 0, (args, path, r.stderr)
    return r.stdout.splitlines()


def stem(rel):
    m = re.match(r'^(sparc|i386)_([DOGHW])_(.+?)(\.[osi])$', rel)
    return m.groups() if m else None


def field(b, width, off):
    n = len(b) * 8
    return (int.from_bytes(b, 'big') >> (n - off - width)) & ((1 << width) - 1)


def check_fields(name, b):
    res = []
    for w, val, sg, off in FIELDS.get(name, []):
        got = field(b, w, off)
        if sg and got >> (w - 1):
            got -= 1 << w
        res.append(dict(width=w, offset=off, expect=val, got=got, ok=(got == val)))
    return res


def floats(name, b):
    if name == '_kr_v_f':
        return struct.unpack('>f', b[:4])[0]
    if name == '_kr_v_od':
        return [b[0], struct.unpack('>d', b[8:16])[0], 'double at byte 8']
    if name == '_kr_v_ld':
        return [len(b), struct.unpack('>d', b[:8])[0] if len(b) >= 8 else None, 'read as IEEE double']
    return None


def read_llvm(path, name, size):
    addr = sect = None
    for l in llvm(['-t'], path):
        m = re.match(r'^([0-9a-f]{8}) .{7} (\S+)\s+(\S+)$', l)
        if m and m.group(3) == name:
            addr, sect = int(m.group(1), 16), m.group(2)
    assert addr is not None, name
    mem, cur = {}, None
    for l in llvm(['--macho', '-s'], path):
        m = re.match(r'^Contents of section (\S+):$', l)
        if m:
            cur = m.group(1)
            continue
        m = re.match(r'^ ([0-9a-f]{4,8}) ((?:[0-9a-f]{2,8} ?){1,4})', l)
        if m and cur == sect:
            a = int(m.group(1), 16)
            for byte in bytes.fromhex(m.group(2).replace(' ', '')):
                mem[a] = byte
                a += 1
    return bytes(mem[addr + k] for k in range(size)), addr


def table(path, name, keys, order):
    o = macho_obj.read(path)
    b, addr, sect, nrel = ABI.read_mine(o, path, name)
    w = ABI.words(b, order)
    end = w.index(0x454e4421) + 1
    b2, addr2 = read_llvm(path, name, 4 * end)
    w2 = ABI.words(b2, order)
    assert len(keys) == end, (name, len(keys), end)
    return dict(zip(keys, w[:end])), dict(section=sect, address=addr, relocations_in_table=nrel,
                                          llvm_same=(w2 == w[:end] and addr2 == addr))


def s_functions(path):
    funcs, cur = {}, None
    for l in open(path).read().splitlines():
        m = re.match(r'^(_[A-Za-z0-9_]+):$', l)
        if m:
            cur = m.group(1)
            funcs[cur] = []
            continue
        if re.match(r'^\.(text|const|data|cstring|literal\d*)\b', l.strip()) and not l.startswith('\t'):
            cur = None if l.strip() != '.text' else cur
            continue
        if cur is None or not l.startswith('\t'):
            continue
        t = l.strip()
        if t.startswith('.') or t.startswith('!') or t.startswith('#'):
            continue
        funcs[cur].append(t)
    return funcs


def capstone_functions(path):
    import capstone
    o = macho_obj.read(path)
    text = [s for s in o['sections'] if s['sectname'] == '__text']
    if not text or not text[0]['size']:
        return {}
    t = text[0]
    b = open(path, 'rb').read()[t['offset']:t['offset'] + t['size']]
    starts = sorted({(y['value'], y['name']) for y in o['symbols'] if not y['stab'] and y['kind'] == 'SECT' and y['sect'] == t['index']})
    md = capstone.Cs(capstone.CS_ARCH_SPARC, capstone.CS_MODE_BIG_ENDIAN)
    res = {}
    for k, (a, n) in enumerate(starts):
        e = starts[k + 1][0] if k + 1 < len(starts) else t['addr'] + t['size']
        ins, pos = [], a
        for i in md.disasm(b[a - t['addr']:e - t['addr']], a):
            ins.append((i.address, i.size, i.mnemonic, i.op_str))
            pos = i.address + i.size
        res[n] = dict(range=[a, e], ins=ins, complete=(pos == e))
    return res


def disasm(out, otd, stems):
    res = {}
    for st in stems:
        S = s_functions(os.path.join(out, st + '.s')) if os.path.exists(os.path.join(out, st + '.s')) else {}
        ot = ABI.otool_functions(os.path.join(otd, st + '.tv.txt'))
        cs = capstone_functions(os.path.join(out, st + '.o'))
        rows = {}
        for n in sorted(set(cs) | set(ot)):
            c = cs.get(n, {})
            oaddr = [x[0] for x in ot.get(n, [])]
            caddr = [x[0] for x in c.get('ins', [])]
            rows[n] = dict(range=[hex(x) for x in c.get('range', [])], otool_count=len(oaddr), capstone_count=len(caddr),
                           compiler_s_count=len(S.get(n, [])), capstone_complete=c.get('complete'),
                           boundaries_equal=(oaddr == caddr), s_vs_otool_count_equal=(len(S.get(n, [])) == len(oaddr)) if S else None,
                           otool_mnemonics_vs_capstone=[(hex(a), mn, y[2]) for (a, mn, _), y in
                                                        zip(ot.get(n, []), c.get('ins', [])) if mn != y[2]][:6])
        res[st] = rows
    return res


def check_obs(out):
    res = []
    for what, f, ln, text in OBS:
        lines = open(os.path.join(out, f)).read().splitlines()
        res.append(dict(what=what, at='%s:%d' % (f, ln), text=text, ok=(ln <= len(lines) and text in lines[ln - 1])))
    return res


def main():
    run1, run2, otd, tpre, tpost, i386_objc, rep = sys.argv[1:8]
    out = os.path.join(run1, 'out')
    Rr = {'plan': 792, 'runs': [run1, run2]}
    # a
    p1, p2 = ABI.products(run1), ABI.products(run2)
    c1, c2 = (open(os.path.join(r, 'run.cmd')).read().splitlines()[1:] for r in (run1, run2))
    # source inputs; run.cmd and run.sh carry the run ID in their first line, compared as commands_equal instead
    i1, i2 = ([l for l in open(os.path.join(r, 'input.expected')).read().splitlines() if l.split()[-1] not in ('run.cmd', 'run.sh')]
              for r in (run1, run2))
    errs = {}
    for f in sorted(os.listdir(os.path.join(out, '_log'))):
        if f.endswith('.err'):
            t = open(os.path.join(out, '_log', f)).read()
            if t:
                errs[f] = t.splitlines()[:2]
    Rr['a_determinism'] = dict(files=len(p1), same_set=(set(p1) == set(p2)), differing=sorted(k for k in p1 if p1[k] != p2.get(k)),
                               commands_equal=(c1 == c2), inputs_equal=(i1 == i2), nonempty_stderr=errs)
    # i
    rd = lambda p: {l.split()[2]: l.split()[0] for l in open(p).read().splitlines() if re.match(r'^[0-9a-f]{64} \d+ /', l)}
    pre, post = rd(tpre), rd(tpost)
    cross = json.load(open(CROSS))['target_sha256']
    Rr['i_tools'] = dict(files=len(pre), pre_equals_post=(pre == post),
                         vs_409={k: (cross[k]['sha256'] == v if k in cross else None) for k, v in sorted(pre.items())})
    # b
    objs = sorted(f for f in p1 if f.endswith('.o') and '/' not in f)
    sobjs = [f for f in objs if f.startswith('sparc_')]
    Rr['b_otool'] = {}
    census = collections.Counter()
    for f in sobjs:
        o = macho_obj.read(os.path.join(out, f))
        a = T.parse_r(open(os.path.join(otd, f[:-2] + '.r.txt')).read())
        v = types_rv(open(os.path.join(otd, f[:-2] + '.rv.txt')).read())
        e = expected_rv(o)
        for s in o['sections']:
            for _, x, _ in R.entries(s['relocs']):
                census['%s %s ext%d scat%d' % (s['sectname'], R.type_name(x), bool(x.get('extern')), x['scattered'])] += 1
        Rr['b_otool'][f] = dict(entries_equal=(a == T.ours_r(o)), names_equal=(v == e),
                                sections=[['%s,%s' % (s['segname'], s['sectname']), s['size'], s['align'], len(s['relocs'])] for s in o['sections']])
    Rr['b_census'] = dict(sorted(census.items()))
    # c
    old = json.load(open(I386_LAYOUT))
    layout_keys = [k for k in old['s1a-probes-kernel-2'] if k != 'sha256']
    Rr['c_tables'] = {}
    for f in objs:
        a, s, n, _ = stem(f)
        order = 'big' if a == 'sparc' else 'little'
        if n == 'c_layout':
            v, where = table(os.path.join(out, f), '_kr_layout', layout_keys, order)
            Rr['c_tables'][f] = dict(values=v, where=where)
        elif n == 'c_abi':
            v, where = table(os.path.join(out, f), '_kr_abi', ABI_KEYS, order)
            o = macho_obj.read(os.path.join(out, f))
            inst = {}
            for name in INSTANCES:
                b, addr, sect, nrel = ABI.read_mine(o, os.path.join(out, f), name)
                b2, addr2 = read_llvm(os.path.join(out, f), name, len(b))
                inst[name] = dict(hex=b.hex(), size=len(b), address=addr, llvm_same=(b == b2 and addr == addr2),
                                  relocations=nrel, fields=check_fields(name, b), float=floats(name, b))
            ix = ABI.sym_index(o)
            glob = {name: dict(address=ix[name]['value'], section='%s,%s' % (o['sections'][ix[name]['sect'] - 1]['segname'],
                                                                             o['sections'][ix[name]['sect'] - 1]['sectname'])) for name in GLOBALS}
            Rr['c_tables'][f] = dict(values=v, where=where, instances=inst, globals=glob)
    sets = collections.defaultdict(dict)
    for f, v in Rr['c_tables'].items():
        a, s, n, _ = stem(f)
        sets[(a, n)][s] = v
    Rr['c_set_equal'] = {'%s %s' % k: dict(sets=sorted(d), equal=(len({json.dumps([x['values'], x.get('instances') and {q: y['hex'] for q, y in x['instances'].items()}, x.get('globals')], sort_keys=True) for x in d.values()}) == 1))
                         for k, d in sorted(sets.items())}
    il = Rr['c_tables'].get('i386_O_c_layout.o')
    Rr['c_i386_layout_vs_20261001'] = il is not None and all(il['values'][k] == old['s1a-probes-kernel-2'][k] for k in layout_keys)
    Rr['c_fields_ok'] = all(x['ok'] for t in Rr['c_tables'].values() for i in t.get('instances', {}).values() for x in i['fields'])
    Rr['c_llvm_same'] = all(t['where']['llvm_same'] and all(i['llvm_same'] for i in t.get('instances', {}).values()) for t in Rr['c_tables'].values())
    Rr['c_table_relocations'] = sum(t['where']['relocations_in_table'] for t in Rr['c_tables'].values())
    # d
    Rr['d_numbers'] = [dict(decimal=d, hex=hex(h), what=w, ok=(d == h)) for d, h, w in NUMBERS]
    Rr['d_disasm'] = disasm(out, otd, ['sparc_O_c_codegen', 'sparc_O_c_call', 'sparc_O_c_iasm_sparc', 'sparc_O_c_str',
                                        'sparc_H_c_vararg', 'sparc_H_asm_pp_sparc'])
    tot = collections.Counter()
    for rows in Rr['d_disasm'].values():
        for r in rows.values():
            tot['functions'] += 1
            tot['boundaries_equal'] += r['boundaries_equal']
            tot['capstone_complete'] += bool(r['capstone_complete'])
            tot['with_s'] += r['s_vs_otool_count_equal'] is not None
            tot['s_vs_otool_equal'] += bool(r['s_vs_otool_count_equal'])
            tot['mnemonic_differences'] += len(r['otool_mnemonics_vs_capstone'])
    Rr['d_summary'] = dict(tot)
    Rr['d_undefined'] = {f: sorted(y['name'] for y in macho_obj.read(os.path.join(out, f))['symbols'] if not y['stab'] and y['kind'] == 'UNDF')
                         for f in objs if f.startswith('sparc_O_')}
    Rr['d_observations'] = check_obs(out)
    # e
    Rr['e_objc'] = {}
    for f, p in (('sparc_D_objc_probe.o', os.path.join(out, 'sparc_D_objc_probe.o')), ('sparc_H_objc_probe.o', os.path.join(out, 'sparc_H_objc_probe.o')),
                 ('i386_H_objc_probe.o (plan 412)', i386_objc)):
        o = macho_obj.read(p)
        Rr['e_objc'][f] = [['%s,%s' % (s['segname'], s['sectname']), s['size'], s['align'], len(s['relocs'])] for s in o['sections']]
    nm = lambda f: {x[0] for x in Rr['e_objc'][f]}
    Rr['e_objc_section_sets'] = dict(sparc_H_eq_i386_H=(nm('sparc_H_objc_probe.o') == nm('i386_H_objc_probe.o (plan 412)')),
                                     only_sparc=sorted(nm('sparc_H_objc_probe.o') - nm('i386_H_objc_probe.o (plan 412)')),
                                     only_i386=sorted(nm('i386_H_objc_probe.o (plan 412)') - nm('sparc_H_objc_probe.o')),
                                     i386_sha256=sha(i386_objc))
    # f
    p = os.path.join(out, 'sparc_H_asm_pp_sparc.o')
    o = macho_obj.read(p)
    b = open(p, 'rb').read()
    secs = {s['sectname']: s for s in o['sections']}
    t, d = secs['__text'], secs['__data']
    tw = ABI.words(b[t['offset']:t['offset'] + t['size']], 'big')
    dw = ABI.words(b[d['offset']:d['offset'] + d['size']], 'big')
    Rr['f_asm'] = dict(text=[hex(x) for x in tw], data=[hex(x) for x in dw],
                       add_imm5=(tw[1] & 0x1fff) == 5 and (tw[1] >> 13) & 1 == 1, data_first_word_5=(dw[0] == 5),
                       undefined=sorted(y['name'] for y in o['symbols'] if y['kind'] == 'UNDF'),
                       relocs={k: [dict(address=r['address'], type=R.TYPES.get(r['type']), extern=r.get('extern'), scattered=r['scattered'])
                                   for r in s['relocs']] for k, s in secs.items()})
    # g
    Rr['g_mig'] = {}
    for fn in ('krprobe.h', 'krprobeUser.c', 'krprobeServer.c'):
        a = open(os.path.join(out, 'mig_sparc', fn)).read().splitlines()
        i = open(os.path.join(out, 'mig_i386', fn)).read().splitlines()
        diff = [(k + 1, x, y) for k, (x, y) in enumerate(zip(a, i)) if x != y]
        Rr['g_mig'][fn] = dict(lines_sparc=len(a), lines_i386=len(i), differing=diff[:20], n_differing=len(diff))
    # h
    Rr['h_missing'] = {}
    for f in objs:
        a, s, n, _ = stem(f)
        if n in DEFINES:
            have = {y['name'] for y in macho_obj.read(os.path.join(out, f))['symbols'] if not y['stab'] and y['kind'] == 'SECT'}
            Rr['h_missing'][f] = sorted(set(DEFINES[n]) - have)
    gate = dict(a=(Rr['a_determinism']['same_set'] and not Rr['a_determinism']['differing'] and Rr['a_determinism']['commands_equal']
                   and Rr['a_determinism']['inputs_equal'] and set(errs) <= {'31.err'}),
                b=all(x['entries_equal'] and x['names_equal'] for x in Rr['b_otool'].values()),
                c=(Rr['c_llvm_same'] and Rr['c_table_relocations'] == 0 and all(x['equal'] for x in Rr['c_set_equal'].values())
                   and Rr['c_i386_layout_vs_20261001']),
                f=(Rr['f_asm']['add_imm5'] and Rr['f_asm']['data_first_word_5']),
                h=not any(Rr['h_missing'].values()),
                i=(Rr['i_tools']['pre_equals_post'] and all(v is not False for v in Rr['i_tools']['vs_409'].values())),
                observations=all(x['ok'] for x in Rr['d_observations']) and all(x['ok'] for x in Rr['d_numbers']))
    Rr['gate'] = gate
    Rr['tool_sha256'] = sha(os.path.abspath(__file__))
    open(rep, 'w').write(json.dumps(Rr, indent=1) + '\n')
    print(json.dumps(dict(gate=gate, d_summary=Rr['d_summary'], c_fields_ok=Rr['c_fields_ok'], c_set_equal=Rr['c_set_equal'],
                          e=Rr['e_objc_section_sets'], g={k: v['n_differing'] for k, v in Rr['g_mig'].items()}), indent=1))
    sys.exit(0 if all(gate.values()) else 1)


if __name__ == '__main__':
    main()
