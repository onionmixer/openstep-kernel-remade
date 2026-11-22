#!/usr/bin/env python3
"""sparc_disasm.py -- plan 819 (M5-SPARC-2): SPARC V8 decoder that returns the fields of a word and the text NeXT
/bin/otool -arch sparc -tv prints for it.  The rendering rules were set by comparing with the real-machine listing of
the original kernel (08_build/artifacts/m2p797/otool/image.txt); no reference disassembler source was used.

  python3 10_tools/reconstruction/sparc_disasm.py check RECORD.json DECODED.txt\n      (all original __text words against the listing; the plan 815 objects' __text forms; DECODED.txt = addr<TAB>text)

decode(word, addr) -> dict(word, fmt, op, ..., base (underlying instruction), alias, text, otool_long, form)
"""
import sys, os, re, json, struct, hashlib, collections

REG = ['%g0', '%g1', '%g2', '%g3', '%g4', '%g5', '%g6', '%g7', '%o0', '%o1', '%o2', '%o3', '%o4', '%o5', '%sp', '%o7',
       '%l0', '%l1', '%l2', '%l3', '%l4', '%l5', '%l6', '%l7', '%i0', '%i1', '%i2', '%i3', '%i4', '%i5', '%fp', '%i7']
BICC = ['bn', 'be', 'ble', 'bl', 'bleu', 'bcs', 'bneg', 'bvs', 'b', 'bne', 'bg', 'bge', 'bgu', 'bcc', 'bpos', 'bvc']
TICC = ['tn', 'te', 'tle', 'tl', 'tleu', 'tcs', 'tneg', 'tvs', 'ta', 'tne', 'tg', 'tge', 'tgu', 'tcc', 'tpos', 'tvc']
FBFCC = ['fbn', 'fbne', 'fblg', 'fbul', 'fbl', 'fbug', 'fbg', 'fbu', 'fba', 'fbe', 'fbue', 'fbge', 'fbuge', 'fble', 'fbule', 'fbo']
OP2 = {0x00: 'add', 0x01: 'and', 0x02: 'or', 0x03: 'xor', 0x04: 'sub', 0x05: 'andn', 0x06: 'orn', 0x07: 'xnor', 0x08: 'addx',
       0x0a: 'umul', 0x0b: 'smul', 0x0c: 'subx', 0x0e: 'udiv', 0x0f: 'sdiv',
       0x10: 'addcc', 0x11: 'andcc', 0x12: 'orcc', 0x13: 'xorcc', 0x14: 'subcc', 0x15: 'andncc', 0x16: 'orncc', 0x17: 'xnorcc',
       0x18: 'addxcc', 0x1a: 'umulcc', 0x1b: 'smulcc', 0x1c: 'subxcc', 0x1e: 'udivcc', 0x1f: 'sdivcc',
       0x20: 'taddcc', 0x21: 'tsubcc', 0x22: 'taddcctv', 0x23: 'tsubcctv', 0x24: 'mulscc', 0x25: 'sll', 0x26: 'srl', 0x27: 'sra',
       0x28: 'rd', 0x29: 'rd', 0x2a: 'rd', 0x2b: 'rd', 0x30: 'wr', 0x31: 'wr', 0x32: 'wr', 0x33: 'wr',
       0x38: 'jmpl', 0x39: 'rett', 0x3a: 'ticc', 0x3b: 'flush', 0x3c: 'save', 0x3d: 'restore'}
OP3 = {0x00: 'ld', 0x01: 'ldub', 0x02: 'lduh', 0x03: 'ldd', 0x04: 'st', 0x05: 'stb', 0x06: 'sth', 0x07: 'std',
       0x09: 'ldsb', 0x0a: 'ldsh', 0x0d: 'ldstub', 0x0f: 'swap',
       0x10: 'lda', 0x11: 'lduba', 0x12: 'lduha', 0x13: 'ldda', 0x14: 'sta', 0x15: 'stba', 0x16: 'stha', 0x17: 'stda',
       0x19: 'ldsba', 0x1a: 'ldsha', 0x1d: 'ldstuba', 0x1f: 'swapa',
       0x20: 'ld', 0x21: 'ld', 0x23: 'ldd', 0x24: 'st', 0x25: 'st', 0x26: 'std', 0x27: 'std'}
IMM_FIRST = ('add', 'addcc', 'and', 'or')  # otool puts simm13 first only for these (listing: 0xf0003358 add 0x4,%g1,%g1)
SPECIAL = {0x28: '%y', 0x29: '%psr', 0x2a: '%wim', 0x2b: '%tbr', 0x30: '%y', 0x31: '%psr', 0x32: '%wim', 0x33: '%tbr'}


def sext(v, bits):
    return v - (1 << bits) if v & (1 << (bits - 1)) else v


def hx(v):
    return '0x%x' % (v & 0xffffffff)


def fields(w):
    """format-specific fields of a word (no rendering)."""
    op = w >> 30
    f = dict(word=w, op=op)
    if op == 1:
        f.update(fmt='call', disp30=sext(w & 0x3fffffff, 30))
    elif op == 0:
        f.update(fmt='f2', op2=(w >> 22) & 7, rd=(w >> 25) & 31, a=(w >> 29) & 1, cond=(w >> 25) & 15,
                 imm22=w & 0x3fffff, disp22=sext(w & 0x3fffff, 22))
    else:
        f.update(fmt='f3', rd=(w >> 25) & 31, op3=(w >> 19) & 0x3f, rs1=(w >> 14) & 31, i=(w >> 13) & 1,
                 simm13=sext(w & 0x1fff, 13), rs2=w & 31, asi=(w >> 5) & 0xff, bits12_5=(w >> 5) & 0xff, shcnt=w & 31)
    return f


def decode(w, addr=0):
    f = fields(w)
    d = dict(f)
    op = f['op']
    if op == 1:
        t = (addr + 4 * f['disp30']) & 0xffffffff
        d.update(base='call', alias=None, target=t, text='call\t' + hx(t))
    elif op == 0:
        op2 = f['op2']
        if op2 == 0:
            if f['rd']:
                return _long(d, 'op2 0 with rd != 0')
            d.update(base='unimp', alias=None, text='unimp\t' + hx(f['imm22']))
        elif op2 == 4:
            if f['rd'] == 0 and f['imm22'] == 0:
                d.update(base='sethi', alias='nop', text='nop\t')
            else:
                d.update(base='sethi', alias=None, text='sethi\t%s,%s' % (hx(f['imm22'] << 10), REG[f['rd']]))
        elif op2 in (2, 6):
            t = (addr + 4 * f['disp22']) & 0xffffffff
            m = (BICC if op2 == 2 else FBFCC)[f['cond']]
            if f['a']:
                d.update(base=m, alias=None, target=t, text='%s,a\t %s' % (m, hx(t)))
            else:
                d.update(base=m, alias=None, target=t, text='%s\t%s' % (m, hx(t)))
        else:
            return _long(d, 'op2 %d' % op2)
    elif op == 2:
        _f3_alu(d)
    else:
        _f3_mem(d)
    d['form'] = form_key(d)
    return d


def _long(d, why):
    d.update(base=None, alias=None, otool_long=why, text='.long ' + '0x%08x' % d['word'], form=('long', why))
    return d


def src2(d):
    return hx(d['simm13']) if d['i'] else REG[d['rs2']]


def _f3_alu(d):
    op3, rd, rs1, i = d['op3'], d['rd'], d['rs1'], d['i']
    b = OP2.get(op3)
    d['base'] = b
    d['alias'] = None
    R = REG
    if b is None:
        _long(d, 'op3 %#x' % op3)
        return
    if b == 'jmpl':
        if rd == 0 and i and d['simm13'] == 8 and rs1 == 31:
            d.update(alias='ret', text='ret\t')
        elif rd == 0 and i and d['simm13'] == 8 and rs1 == 15:
            d.update(alias='retl', text='retl\t')
        elif rd == 0:
            d.update(alias='jmp', text='jmp\t' + _addr(d))
        elif rd == 15:
            d.update(alias='call', text='call\t' + _addr(d))
        else:
            d.update(text='jmpl\t%s,%s' % (_addr(d), R[rd]))
        return
    if b == 'rett':
        d['text'] = 'rett\t' + _addr(d)
        return
    if b == 'ticc':
        d['text'] = '%s\t%s' % (TICC[rd & 15], src2(d) if d['i'] else _addr(d))
        return
    if b in ('save', 'restore'):
        if rd == 0 and rs1 == 0 and ((i and d['simm13'] == 0) or (not i and d['rs2'] == 0)):
            d['text'] = b + '\t'
        else:
            d['text'] = '%s\t%s,%s,%s' % (b, R[rs1], src2(d), R[rd])
        return
    if b == 'rd':
        d.update(text='rd\t%s,%s' % (SPECIAL[op3], R[rd]) if op3 == 0x28 else 'mov\t%s,%s' % (SPECIAL[op3], R[rd]))
        return
    if b == 'wr':  # otool writes every wr as mov (0xf0003054, 0xf000304c, 0xf0003678)
        if (i and d['simm13'] == 0) or (not i and d['rs2'] == 0):
            d.update(alias='mov', text='mov\t%s,%s' % (R[rs1], SPECIAL[op3]))
        else:
            d.update(alias='mov', text='mov\t%s,%s,%s' % (R[rs1], src2(d), SPECIAL[op3]))
        return
    if b in ('sll', 'srl', 'sra'):
        d['text'] = '%s\t%s,%s,%s' % (b, R[rs1], hx(d['shcnt']) if i else R[d['rs2']], R[rd])
        return
    # aliases (each rule checked against the original listing; see plan 819 result)
    if b == 'or' and not i:
        if rs1 == 0:  # 0xf00031b8 mov %g0,%g6 (rs2 g0 is not clr)
            d.update(alias='mov', text='mov\t%s,%s' % (R[d['rs2']], R[rd]))
            return
        if d['rs2'] == 0:
            d.update(alias='mov', text='mov\t%s,%s' % (R[rs1], R[rd]))
            return
    if b == 'or' and i:
        if rs1 == 0:
            if d['simm13'] == 0:
                d.update(alias='clr', text='clr\t' + R[rd])
            else:
                d.update(alias='mov', text='mov\t%s,%s' % (hx(d['simm13']), R[rd]))
            return
        if d['simm13'] == 0:
            d.update(alias='mov', text='mov\t%s,%s' % (R[rs1], R[rd]))
            return
    if b == 'subcc' and rd == 0:
        d.update(alias='cmp', text='cmp\t%s,%s' % (R[rs1], src2(d)))
        return
    if b == 'orcc' and rd == 0 and not i and d['rs2'] == 0:
        d.update(alias='tst', text='tst\t' + R[rs1])
        return
    if b == 'andcc' and rd == 0:
        if i:
            d.update(alias='btst', text='btst\t%s,%s' % (hx(d['simm13']), R[rs1]))
        else:
            d.update(alias='btst', text='btst\t%s,%s' % (R[rs1], R[d['rs2']]))
        return
    if b in ('add', 'addcc', 'sub', 'subcc') and i and d['simm13'] == 1 and rs1 == rd:
        a = {'add': 'inc', 'addcc': 'inccc', 'sub': 'dec', 'subcc': 'deccc'}[b]
        d.update(alias=a, text='%s\t%s' % (a, R[rd]))
        return
    if b == 'sub' and rs1 == 0 and not i:
        d.update(alias='neg', text='neg\t%s,%s' % (R[d['rs2']], R[rd]) if d['rs2'] != rd else 'neg\t' + R[rd])
        return
    if i and b in IMM_FIRST:
        d['text'] = '%s\t%s,%s,%s' % (b, hx(d['simm13']), R[rs1], R[rd])
        return
    d['text'] = '%s\t%s,%s,%s' % (b, R[rs1], src2(d), R[rd])


def _addr(d):
    R = REG
    if d['i']:
        if d['simm13'] == 0:
            return R[d['rs1']]
        return '%s+%s' % (R[d['rs1']], hx(d['simm13']))
    if d['rs2'] == 0:
        return R[d['rs1']]
    return '%s+%s' % (R[d['rs1']], R[d['rs2']])


def _f3_mem(d):
    op3 = d['op3']
    b = OP3.get(op3)
    d['base'] = b
    d['alias'] = None
    if b is None:
        _long(d, 'op3 %#x' % op3)
        return
    if op3 == 0x01 and not d['i'] and d['bits12_5']:
        _long(d, 'ldub i=0 bits12:5 != 0')
        return
    a = '[%s]' % _addr(d)
    if op3 & 0x10 and op3 < 0x20:
        a += '(%d)' % d['asi']
    R = REG
    if op3 >= 0x20:  # floating point: otool keeps the integer mnemonic (0xf009540c ld [%o0],%f1)
        r = {0x21: '%fsr', 0x25: '%fsr', 0x26: '%fq'}.get(op3, '%%f%d' % d['rd'])
        d['text'] = ('%s\t%s,%s' % (b, r, a)) if op3 & 4 else ('%s\t%s,%s' % (b, a, r))
        return
    if b in ('st', 'stb', 'sth', 'std', 'sta', 'stba', 'stha', 'stda'):
        if d['rd'] == 0 and b in ('st', 'stb', 'sth'):
            al = {'st': 'clr', 'stb': 'clrb', 'sth': 'clrh'}[b]
            d.update(alias=al, text='%s\t%s' % (al, a))
        else:
            d['text'] = '%s\t%s,%s' % (b, R[d['rd']], a)
    else:
        d['text'] = '%s\t%s,%s' % (b, a, R[d['rd']])


def form_key(d):
    """the parts of a word that select its otool spelling: printed mnemonic, underlying instruction, alias and the
    zero / hidden-field flags (a form seen in the original listing is a text-verified form)."""
    if d.get('otool_long'):
        return ('long', d['otool_long'])
    m = d['text'].split('\t')[0]
    if d['op'] == 1:
        return (m,)
    if d['op'] == 0:
        return (m, d['base'], d.get('alias'), d['a'] if d['op2'] in (2, 6) else None)
    return (m, d['base'], d.get('alias'), d['i'], (d['simm13'] == 0) if d['i'] else (d['rs2'] == 0), d['rd'] == 0,
            d['rs1'] == 0, (not d['i']) and d['bits12_5'] != 0)


def field_line(a, w):
    """canonical field line used for the field digest (the verifier rebuilds it with its own bit slicing)."""
    f = fields(w)
    return '%08x %08x %s ' % (a, w, f['fmt']) + ' '.join('%s=%d' % (k, f[k]) for k in sorted(f) if k not in ('fmt', 'word'))


# ---- check against the original listing ----
NOTE = re.compile(r'^(.*)\t! (0x[0-9a-f]+)$')


def split_note(t):
    """otool appends '\t! 0x...' to some rows; the value is not decoded from the word (plan 819 result)."""
    m = NOTE.match(t)
    return (m.group(1), int(m.group(2), 16)) if m else (t, None)


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def original_words():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import macho_obj
    img = open('03_original/sparc/binaries/mach_kernel', 'rb').read()
    o = macho_obj.parse(img)
    t = [s for s in o['sections'] if (s['segname'], s['sectname']) == ('__TEXT', '__text')][0]
    return [(t['addr'] + k, struct.unpack('>I', img[t['offset'] + k:t['offset'] + k + 4])[0]) for k in range(0, t['size'], 4)]


def listing():
    rows = {}
    for l in open('08_build/artifacts/m2p797/otool/image.txt', encoding='latin1').read().split('\n'):
        if re.match(r'^[0-9a-f]{8}\t', l):
            rows[int(l[:8], 16)] = l.split('\t', 1)[1]
    return rows


RUN = '08_build/runs/m3p815-cc/out'
LIST = '08_build/artifacts/m2p797/otool/image.txt'
IMG = '03_original/sparc/binaries/mach_kernel'


def object_words():
    """(object, section offset, word, relocation type or None) for every __text word of the plan 815 objects."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import macho_obj
    import sparc_reloc
    out = []
    for o in sorted(x for x in os.listdir(RUN) if x.endswith('.o')):
        d = open(os.path.join(RUN, o), 'rb').read()
        ob = macho_obj.parse(d)
        for t in [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__TEXT', '__text')]:
            rt = {}
            for _, r, _ in sparc_reloc.entries(t['relocs']):
                rt.setdefault(r['address'], []).append(sparc_reloc.type_name(r))
            for k in range(0, t['size'], 4):
                out.append((o, k, struct.unpack('>I', d[t['offset'] + k:t['offset'] + k + 4])[0], rt.get(k)))
    return out


def check(out, decoded):
    W = original_words()
    R = listing()
    assert len(W) == len(R) == 248486 and [a for a, _ in W] == sorted(R)
    bad = collections.defaultdict(list)
    notes, forms, fd = [], collections.Counter(), hashlib.sha256()
    with open(decoded, 'w') as f:
        for a, w in W:
            d = decode(w, a)
            forms[d['form']] += 1
            f.write('%08x\t%s\n' % (a, d['text']))
            fd.update((field_line(a, w) + '\n').encode())
            t, note = split_note(R[a])
            if note is not None:
                notes.append(dict(addr=hex(a), word='0x%08x' % w, text=t, note=hex(note), base=d.get('base'), alias=d.get('alias'),
                                  i=d.get('i'), low10_is_simm13=(note - d.get('simm13', 0)) & 0x3ff == 0))
            if d['text'] != t:
                bad[t.split('\t')[0]].append((hex(a), hex(w), R[a], d['text']))
    O = object_words()
    oforms = collections.Counter()
    ocomb = collections.Counter()
    seen_comb = collections.Counter()
    for a, w in W:
        x = fields(w)
        seen_comb[(x['op'], x.get('op2'), x.get('op3'), x.get('i'))] += 1
    unverified = collections.defaultdict(list)
    for o, k, w, rt in O:
        d = decode(w, k)
        x = fields(w)
        ocomb[(x['op'], x.get('op2'), x.get('op3'), x.get('i'))] += 1
        oforms[d['form']] += 1
        if d['form'] not in forms:
            unverified[d['form']].append(dict(object=o, offset=k, word='0x%08x' % w, text=d['text'], relocs=rt))
    S = collections.OrderedDict()
    S['words'] = len(W)
    S['text_mismatches'] = sum(len(v) for v in bad.values())
    S['mismatches_by_mnemonic'] = {k: len(v) for k, v in sorted(bad.items())}
    S['original_forms'] = len(forms)
    S['otool_notes'] = len(notes)
    S['otool_notes_i1'] = sum(1 for n in notes if n['i'] == 1)
    S['otool_notes_low10_is_simm13'] = sum(1 for n in notes if n['low10_is_simm13'])
    S['object_files'] = len(set(o for o, _, _, _ in O))
    S['object_words'] = len(O)
    S['object_new_combinations'] = sorted(map(str, set(ocomb) - set(seen_comb)))
    S['object_forms'] = len(oforms)
    S['object_unverified_forms'] = len(unverified)
    S['object_unverified_words'] = sum(len(v) for v in unverified.values())
    S['object_unverified_reloc_types'] = dict(collections.Counter(','.join(x['relocs'] or ['none']) for v in unverified.values() for x in v))
    S['fields_sha256'] = fd.hexdigest()
    S['decoded_sha256'] = sha(decoded)
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=819, inputs={x: sha(x) for x in (LIST, IMG)},
                   objects_sha256={o: sha(os.path.join(RUN, o)) for o in sorted(set(o for o, _, _, _ in O))},
                   tool=dict(path='10_tools/reconstruction/sparc_disasm.py', sha256=sha(os.path.join(here, 'sparc_disasm.py'))),
                   decoded_file=decoded,
                   limits='text gate compares the instruction text before the otool annotation "\\t! 0x..."; the annotation value is '
                          'not decoded; forms absent from the original listing are decoded but text-unverified; the decoder does not '
                          'decide code versus data',
                   summary=S, mismatch_examples={k: v[:5] for k, v in bad.items()},
                   original_form_counts=[[list(k), v] for k, v in forms.most_common()],
                   object_unverified=[dict(form=list(k), count=len(v), rows=v) for k, v in sorted(unverified.items(), key=lambda kv: -len(kv[1]))],
                   otool_note_rows=notes), open(out, 'w'), indent=1)
    print(json.dumps(S, indent=1))


if __name__ == '__main__':
    if len(sys.argv) == 4 and sys.argv[1] == 'check':
        check(sys.argv[2], sys.argv[3])
    else:
        sys.exit(__doc__)
