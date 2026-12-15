#!/usr/bin/env python3
"""gen_fpsp.py -- plan 2001: generate the m68k FPSP assembly from the Motorola
FPSP sources of the legacy NS 3.x codebase.

  python3 10_tools/reconstruction/gen_fpsp.py [--check]

Input: 07_kernel/legacynext/mk/machdep/m68k/fpsp/ (the .sa sources, fpsp.sa,
conv.c and Makefile as in that codebase; skeleton.sa carries the plan 2001
lines).  The converter conv.c is compiled on the host, unchanged, with
10_tools/reconstruction/conv_shim.c (see there), and run as the Makefile does:
'conv < x.sa > x.s' for every member of SA, 'conv < fpsp.sa > fpsp.h'.
Output: 07_kernel/v183.34/m68k/generated/fpsp/<x>.s and fpsp.h (the m68k
overlay tree, so the x86 build never sees them).  The build then assembles
each .s with 'cc -arch m68k -c -g' and links them with 'ld -arch m68k -r' in
the Makefile's TRANS order into M4_fpsp.o (06_reconstruction/m68k-l2-compile.cmd).
--check compares the files on disk with what would be written.
Needs a host C compiler (cc).
"""
import os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
SRC = os.path.join(REPO, '07_kernel', 'legacynext', 'mk', 'machdep', 'm68k', 'fpsp')
OUT = os.path.join(REPO, '07_kernel', 'v183.34', 'm68k', 'generated', 'fpsp')
SHIM = os.path.join(HERE, 'conv_shim.c')


def members():
    """SA and TRANS of the Makefile; TRANS must be SA with .sa -> .o."""
    mk = open(os.path.join(SRC, 'Makefile')).read()
    get = lambda name: re.search(r'^%s\s*=\s*(.*)$' % name, mk, re.M).group(1).split()
    sa, trans = get('SA'), get('TRANS')
    assert [s[:-3] for s in sa] == [t[:-2] for t in trans], 'SA and TRANS differ'
    return [s[:-3] for s in sa]


def render():
    with tempfile.TemporaryDirectory() as tmp:
        conv = os.path.join(tmp, 'conv')
        subprocess.run(['cc', '-w', '-std=gnu89', '-fno-builtin', '-Dstrcpy=conv_strcpy', '-o', conv,
                        os.path.join(SRC, 'conv.c'), SHIM], check=True, stderr=subprocess.DEVNULL)
        out = {}
        for name, src in [(m + '.s', m + '.sa') for m in members()] + [('fpsp.h', 'fpsp.sa')]:
            with open(os.path.join(SRC, src), 'rb') as f:
                out[name] = subprocess.run([conv], stdin=f, capture_output=True, check=True).stdout
        return out


def main():
    check = sys.argv[1:] == ['--check']
    if sys.argv[1:] not in ([], ['--check']):
        sys.exit(__doc__)
    out = render()
    bad = []
    if not check:
        os.makedirs(OUT, exist_ok=True)
    on_disk = sorted(os.listdir(OUT)) if os.path.isdir(OUT) else []
    for name, data in out.items():
        p = os.path.join(OUT, name)
        if check:
            if not os.path.isfile(p) or open(p, 'rb').read() != data:
                bad.append(name)
        else:
            open(p, 'wb').write(data)
    extra = sorted(set(on_disk) - set(out))
    if check:
        if bad or extra:
            sys.exit('differ: %s; extra: %s' % (bad, extra))
        print('ok', len(out), 'files')
    else:
        assert not extra, ('extra files in ' + OUT, extra)
        print('wrote', len(out), 'files to', os.path.relpath(OUT, REPO))


if __name__ == '__main__':
    main()
