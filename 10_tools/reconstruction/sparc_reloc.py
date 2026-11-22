#!/usr/bin/env python3
"""SPARC Mach-O relocations (plan 791, decision D182: SPARC-only module; macho_obj and l1_compare unchanged).

Types are those of the SDK header mach-o/sparc/reloc.h.  Instruction relocations use the bits named in MASK.
HI22 and LO10 are each followed by their own PAIR entry, whose r_address holds the part of the reference that the
instruction does not contain:
  HI22  V = (imm22 << 10) | (PAIR.address & 0x3ff)
  LO10  V = ((PAIR.address & 0x3fffff) << 10) | low10(instruction)
WDISP22/WDISP30 hold a word displacement, D = sign_extend(field) << 2 bytes.  The rule that links V and D to the
linked instruction was fixed by the link probes of plan 791 (run m0p791-pr2), not by reading the linker.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj

CPU_SPARC = 14
TYPES = {0: 'VANILLA', 1: 'PAIR', 2: 'HI22', 3: 'LO10', 4: 'WDISP22', 5: 'WDISP30', 6: 'SECTDIFF',
         7: 'HI22_SECTDIFF', 8: 'LO10_SECTDIFF', 9: 'PB_LA_PTR'}
MASK = {'HI22': 0x3fffff, 'LO10': 0x3ff, 'WDISP22': 0x3fffff, 'WDISP30': 0x3fffffff}
HAS_PAIR = ('HI22', 'LO10', 'SECTDIFF', 'HI22_SECTDIFF', 'LO10_SECTDIFF')
UNSUPPORTED = ('SECTDIFF', 'HI22_SECTDIFF', 'LO10_SECTDIFF', 'PB_LA_PTR')


class RelocError(macho_obj.MachOError):
    pass


def require_sparc(o, what):
    if o['cputype'] != CPU_SPARC or o['endian'] != 'big':
        raise macho_obj.MachOError('%s: only SPARC big-endian is supported (cputype %d, %s)' % (what, o['cputype'], o['endian']))


def type_name(r):
    t = TYPES.get(r['type'])
    if t is None:
        raise RelocError('unknown SPARC relocation type %d' % r['type'])
    return t


def entries(rels):
    """Group a section's relocation entries: [(index, entry, pair or None)]; a PAIR must directly follow the
    entry that needs it, and nothing else may be a PAIR."""
    out, i = [], 0
    while i < len(rels):
        r = rels[i]
        t = type_name(r)
        if t == 'PAIR':
            raise RelocError('stray PAIR at entry %d' % i)
        pair = None
        if t in HAS_PAIR:
            if i + 1 >= len(rels) or type_name(rels[i + 1]) != 'PAIR':
                raise RelocError('%s at entry %d without its PAIR' % (t, i))
            pair = rels[i + 1]
            i += 1
        out.append((i, r, pair))
        i += 1
    return out


def sign_extend(v, bits):
    return v - (1 << bits) if v >> (bits - 1) else v


def split_value(t, insn, pair):
    """Reference value V held by an instruction and its PAIR."""
    if t == 'HI22':
        return ((insn & MASK['HI22']) << 10) | (pair['address'] & 0x3ff)
    if t == 'LO10':
        return ((pair['address'] & 0x3fffff) << 10) | (insn & 0x3ff)
    raise ValueError(t)


def split_field(t, value):
    """Instruction bits (within MASK[t]) that encode the linked value."""
    value &= 0xffffffff
    return (value >> 10) & MASK['HI22'] if t == 'HI22' else value & MASK['LO10']


def disp_of(t, insn):
    bits = 30 if t == 'WDISP30' else 22
    return sign_extend(insn & MASK[t], bits) << 2


def disp_field(t, d):
    """Instruction bits for byte displacement d, or None when it is misaligned or out of range."""
    bits = 30 if t == 'WDISP30' else 22
    if d % 4:
        return None
    w = d >> 2
    if not -(1 << (bits - 1)) <= w < (1 << (bits - 1)) and bits != 30:
        return None
    return w & MASK[t]
