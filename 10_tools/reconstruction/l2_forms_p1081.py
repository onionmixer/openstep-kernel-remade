#!/usr/bin/env python3
"""l2_forms_p1081.py -- plan 1081 (D411): forms and expectations with bsd/dev/i386/PCKeymap.c as an object of its own.

  python3 10_tools/reconstruction/l2_forms_p1081.py OUT_FORMS.tsv OUT_EXPECT.json

OUT_FORMS = 06_reconstruction/l2_build_forms-s6p398.tsv, its 402 rows unchanged, and row 403, x86-PCKeymap: the form of x86-FBConsole (a plain C file of the same
directory) with only the -c source and the -o name replaced.  OUT_EXPECT = 06_reconstruction/l2_expect-s6p398.json without row 53 (PCinit.c is the Darwin 0.1 text
again, so its object must equal the plan 394 baseline) and with row 403.  Nothing is built.
"""
import json, os, sys

FORMS, EXPECT = '06_reconstruction/l2_build_forms-s6p398.tsv', '06_reconstruction/l2_expect-s6p398.json'
OBJ, SRC, LOGICAL, TMPL = 'x86-PCKeymap', '07_kernel/nextdev_private/bsd/dev/i386/PCKeymap.c', 'bsd/dev/i386/PCKeymap.c', 'x86-FBConsole'
PLACE = {'__TEXT,__const': '0x1d58e4'}


def build(forms, expect, out_name):
    """(text of the new table, new expectations)"""
    assert forms.endswith('\n') and '"' not in forms.split('\n')[0]
    L = forms[:-1].split('\n')
    hdr = L[0].split('\t')
    rows = [l.split('\t') for l in L[1:]]
    assert len(rows) == 402 and all(len(r) == len(hdr) for r in rows) and not [r for r in rows if r[0] == OBJ]
    t = [dict(zip(hdr, r)) for r in rows if r[0] == TMPL]
    assert len(t) == 1 and not t[0]['runin_dir']
    t = t[0]
    w = t['argv'].split()
    i, o = w.index('-c') + 1, w.index('-o') + 1
    assert w[i] == 'src/src/bsd/dev/i386/FBConsole.c' and w[o].endswith('__FBConsole.o')
    w[i], w[o] = 'src/src/' + LOGICAL, w[o].replace('__FBConsole.o', '__PCKeymap.o')
    t.update(object=OBJ, table='objects_data', grade='A', source=SRC, text_start='', text_end_exclusive='', basis='plan1081-template:' + TMPL, argv=' '.join(w),
             note='plan 1081 (D411): data-only object; form of ' + TMPL)
    e = dict(expect['expect'])
    assert e.pop('53')['object'] == 'x86-PCinit' and '403' not in e
    e['403'] = dict(object=OBJ, verdict='OBJECT_MATCH', reasons=[], place=PLACE, kind='new')
    return forms + '\t'.join(t[h] for h in hdr) + '\n', dict(expect, expect=e, forms=out_name)


def main():
    if len(sys.argv) != 3 or any(os.path.exists(p) for p in sys.argv[1:]):
        sys.exit(__doc__)
    with open(FORMS, encoding='utf-8', newline='') as f:
        a = f.read()
    with open(EXPECT) as f:
        b = json.load(f)
    t, e = build(a, b, sys.argv[1])
    with open(sys.argv[1], 'x', encoding='utf-8', newline='') as f:
        f.write(t)
    with open(sys.argv[2], 'x') as f:
        f.write(json.dumps(e, indent=1, sort_keys=True) + '\n')
    print('rows', t.count('\n') - 1, 'expectations', len(e['expect']))


if __name__ == '__main__':
    main()
