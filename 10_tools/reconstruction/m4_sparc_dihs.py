#!/usr/bin/env python3
"""m4_sparc_dihs.py -- plan 1020 (D358): the 64-bit helpers of the SPARC kernel [0xf000532c, 0xf0005ea4) (14 symbols, 2,936 B) and their
256-byte leading-zero table at __TEXT,__const 0xf00f4a98 as one assembly file generated from the original bytes (the decoder of
m4_sparc_fronttail.py: canonical mnemonics, L<address> labels, %hi/%lo for the address pairs).  It replaces the C file dihelp.c.  Only the
original image is read; no GCC text and no dihelp.c.  The text is a reconstruction from the bytes, not recovered original source.
  python3 10_tools/reconstruction/m4_sparc_dihs.py gen OUT.s | check OBJECT.o
"""
import sys, os, json, struct, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m4_sparc_fronttail as F
from m5_sparc_vmkern import obj_symbols

A, B = 0xf000532c, 0xf0005ea4
TEXT_SIZE = B - A
TABLE, TABLE_SIZE = 0xf00f4a98, 256
TABLE_LABEL = 'Lclz'
SYMS = [('__negdi2', 0xf000532c), ('__lshldi3', 0xf0005354), ('__lshrdi3', 0xf00053a0), ('__ashldi3', 0xf00053ec), ('__ashrdi3', 0xf0005438),
        ('__ffsdi2', 0xf0005484), ('__muldi3', 0xf00054c4), ('__udivmoddi4', 0xf0005598), ('__divdi3', 0xf0005cb8), ('__moddi3', 0xf0005d40),
        ('__umoddi3', 0xf0005dc8), ('__udivdi3', 0xf0005df0), ('__cmpdi2', 0xf0005e1c), ('__ucmpdi2', 0xf0005e60)]
EXTERNAL = {0xf0007fac: '_ffs', 0xf0006500: '.umul', 0xf0006600: '.udiv', 0xf00068a0: '.urem'}
REL = 'src/machdep/i386/libc/dihelp.s'


def generate(words, table):
    """the assembly text for the 734 words from A and the 256 table bytes."""
    n = len(words)
    end = A + 4 * n
    dec = [F.decode(words[i], A + 4 * i) for i in range(n)]
    targets, pairs = set(), set()
    for i, (t, k, tg) in enumerate(dec):
        pc = A + 4 * i
        if k in ('branch', 'call'):
            if A <= tg < end:
                targets.add(tg)
            else:
                assert k == 'call' and tg in EXTERNAL, ('outside target', hex(pc), hex(tg))
        if k == 'sethi' and 0xf0000000 <= tg < 0xf0200000:
            y, rd = words[i + 1], (words[i] >> 25) & 31
            assert y >> 30 == 2 and (y >> 19) & 0x3f == 0x02 and (y >> 25) & 31 == rd and (y >> 14) & 31 == rd and (y >> 13) & 1, hex(pc)
            assert tg + F.simm13(y) == TABLE, ('address pair not the table', hex(pc))
            pairs.add(i)
    names = {a: nm for nm, a in SYMS}
    out = ['! dihelp.s -- the 64-bit integer helpers of the SPARC kernel [0xf000532c, 0xf0005ea4) and their 256-byte leading-zero table at',
           '! 0xf00f4a98 (__TEXT,__const): a reconstruction generated from the original SPARC mach_kernel bytes by',
           '! 10_tools/reconstruction/m4_sparc_dihs.py (plan 1020, D358, D247); project text, not recovered original source.  Canonical',
           '! instruction forms; L<address> labels name the original addresses.',
           '\t.text', '\t.align 2'] + ['\t.globl %s' % nm for nm, a in SYMS]
    for i, (t, k, tg) in enumerate(dec):
        pc, x = A + 4 * i, words[i]
        rd = F.REG[(x >> 25) & 31]
        if pc in names:
            out.append('%s:' % names[pc])
        if pc in targets:
            out.append('%s:' % F.label(pc))
        if k == 'sethi':
            txt = 'sethi %%hi(%s),%s' % (TABLE_LABEL if i in pairs else '0x%x' % tg, rd)
        elif i - 1 in pairs:
            txt = 'or %s,%%lo(%s),%s' % (rd, TABLE_LABEL, rd)
        elif k in ('branch', 'call'):
            txt = '%s %s' % (t, F.label(tg) if A <= tg < end else EXTERNAL[tg])
        else:
            txt = t
        out.append('\t%s\t! %08x %08x' % (txt, pc, x))
    assert len(table) == TABLE_SIZE
    out += ['\t.const', '\t.align 3', '%s:\t! 0x%08x' % (TABLE_LABEL, TABLE)]
    out += ['\t.byte ' + ','.join(str(b) for b in table[k:k + 16]) for k in range(0, TABLE_SIZE, 16)]
    return '\n'.join(out) + '\n'


def original(O):
    d = O.img.read(A, TEXT_SIZE)
    return [struct.unpack('>I', d[k:k + 4])[0] for k in range(0, TEXT_SIZE, 4)], O.img.read(TABLE, TABLE_SIZE)


def original_ok(O):
    s = [a for n, a in SYMS] + [B]
    return (all(O.single(n) == a for n, a in SYMS) and all(O.extent(s[j]) == s[j + 1] - s[j] for j in range(len(SYMS)))
            and all(O.single(n) == a for a, n in EXTERNAL.items()) and O.single('_memchr') == B)


def check(O, path):
    """the judgement of one object: sections, symbols, the table bytes and L1 at the pinned places (all references resolved)."""
    import macho_obj
    d = open(path, 'rb').read()
    ob = macho_obj.parse(d)
    u = collections.OrderedDict(object=[path, F.sha(path)])
    u['original_ok'] = original_ok(O)
    u['sections'] = [[s['segname'], s['sectname'], s['size'], s['align']] for s in ob['sections']]
    u['sections_ok'] = ([x for x in u['sections'] if x[2]] == [['__TEXT', '__text', TEXT_SIZE, 2], ['__TEXT', '__const', TABLE_SIZE, 3]])
    syms = obj_symbols(ob)
    u['symbols_ok'] = (sorted((x[0], x[2], x[4]) for x in syms if x[1] == 'SECT' and x[3]) == sorted((n, '__text', a - A) for n, a in SYMS)
                       and sorted(x[0] for x in syms if x[1] == 'UNDF') == sorted(EXTERNAL.values())
                       and not [x for x in syms if x[1] not in ('SECT', 'UNDF')])
    c = [s for s in ob['sections'] if s['sectname'] == '__const']
    u['table_equal'] = len(c) == 1 and d[c[0]['offset']:c[0]['offset'] + c[0]['size']] == O.img.read(TABLE, TABLE_SIZE)
    r = O.mod.compare(O.img, path, {'__TEXT,__text': A, '__TEXT,__const': TABLE}, None, {'__TEXT,__text'})
    tf = [x for x in r['functions'] if x['section'] == '__TEXT,__text']
    u['l1'] = dict(verdict=r['object_verdict'], reasons=r['object_reasons'], functions=[[x['names'], x['image_range'], x['verdict']] for x in tf])
    u['l1_ok'] = (r['object_verdict'] == 'OBJECT_MATCH' and r['object_reasons'] == [] and [x['image_range'][0] for x in tf] == [a for n, a in SYMS]
                  and all(x['verdict'] == 'MATCH' and not x['byte_differences'] and not x['refs_differ'] and not x['refs_unverified'] for x in tf))
    u['ok'] = all(u[k] for k in ('original_ok', 'sections_ok', 'symbols_ok', 'table_equal', 'l1_ok'))
    return u


def main():
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == 'gen':
        assert not os.path.exists(a[1]), a[1]
        O = P.OrigImg('sparc')
        assert F.sha(P.IMG['sparc']) == P.IMG_SHA['sparc'] and original_ok(O)
        t = generate(*original(O))
        open(a[1], 'w').write(t)
        print(a[1], F.sha(a[1]), t.count('\n'), 'lines')
    elif len(a) == 2 and a[0] == 'check':
        u = check(P.OrigImg('sparc'), a[1])
        print(json.dumps(u, indent=1))
        sys.exit(0 if u['ok'] else 1)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
