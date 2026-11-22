#!/usr/bin/env python3
"""Tests of objc_meta_sparc.py (plan 795).  test_objc_meta_sparc.py REPORT.json"""
import csv, collections, hashlib, json, os, re, shutil, struct, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import l1_sparc as L
import macho_obj as M
import objc_meta_sparc as O

ORIG = '03_original/sparc/binaries/mach_kernel'
PROBE = '08_build/runs/m0p791-pr2/out/probe.out'
X86 = '03_original/x86/binaries/mach_kernel'
SYMS = '03_original/sparc/inventory/symbols.tsv'


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def main():
    rep = sys.argv[1]
    res = []

    def check(tid, what, ok, detail=''):
        res.append(dict(id=tid, what=what, ok=bool(ok), detail=str(detail)[:400]))
        print('%-4s %-4s %s %s' % ('ok' if ok else 'FAIL', tid, what, str(detail)[:160]))

    p = L.Image(PROBE)
    m = O.Meta(p).read()
    sym = {y['name']: y['value'] for y in p.o['symbols'] if y['kind'] == 'SECT'}
    imps = {('-' if x['kind'] == 'instance' else '+') + '[%s %s]' % (x['owner'], x['selector']): x['imp'] for x in m['methods']}
    check('P1', 'probe: one class KrProbe, IMPs equal the method symbols',
          [c['name'] for c in m['classes']] == ['KrProbe'] and imps == {k: sym[k] for k in ('-[KrProbe v]', '+[KrProbe c]')}, imps)
    img = L.Image(ORIG)
    meta = O.Meta(img)
    m = meta.read()
    protos = meta.protocols()
    cls = {c['name'] for c in m['classes']}
    cats = {'%s_%s' % (c['class_name'], c['name']) for c in m['categories']}
    marks = [r['name'] for r in csv.DictReader(open(SYMS), delimiter='\t') if r['type'] == '0x3' and r['name'].startswith('.objc_')]
    mc = {n[len('.objc_class_name_'):] for n in marks if n.startswith('.objc_class_name_')}
    mk = {n[len('.objc_category_name_'):] for n in marks if n.startswith('.objc_category_name_')}
    check('P2', 'original: classes equal the .objc_class_name_ markers', cls == mc and len(mc) + len(mk) == len(marks), (len(cls), len(mc), sorted(cls ^ mc)[:4]))
    check('P3', 'original: categories equal the .objc_category_name_ markers', cats == mk, (len(cats), len(mk), sorted(cats ^ mk)[:4]))
    names = {mm['name'] for mm in m['modules']}
    cn = [s for s in img.secs if s['sectname'] == '__class_names'][0]
    raw = img.read(cn['addr'], cn['size']).split(b'\0')
    mpaths = {x.decode('latin1') for x in raw if x.endswith(b'.m')}
    check('P4', 'original: module names equal the .m strings of __class_names', names == mpaths and len(m['modules']) == len(names),
          (len(m['modules']), len(names), len(mpaths)))
    raw = img.read([s for s in img.secs if s['sectname'] == '__module_info'][0]['addr'], 16 * len(m['modules']))
    fields = [struct.unpack('>4I', raw[16 * k:16 * k + 16])[:2] for k in range(len(m['modules']))]
    check('P5', 'original: module version 5 and size 16 in every module', set(fields) == {(5, 16)}, sorted(set(fields)))
    check('P6', 'original: every method list first word is zero (chains not exercised)',
          all(x['list_first_word'] == 0 for x in m['methods']), collections.Counter(x['list_first_word'] == 0 for x in m['methods']))
    kinds = collections.Counter(x['kind'] for x in m['methods'])
    psec = [s for s in img.secs if s['sectname'] == '__protocol'][0]
    check('P7', 'original: protocol records fill __protocol (20 B each) and every isa is 2',
          len(protos) * 20 == psec['size'] and {x['isa'] for x in protos} == {2},
          (len(protos), psec['size'], sorted({x['isa'] for x in protos})))
    ext = meta.extents()
    tiles = {}
    for s in img.secs:
        if s['segname'] != '__OBJC' or s['sectname'] in ('__message_refs', '__cls_refs', '__class_names', '__meth_var_types',
                                                         '__meth_var_names') or not s['size']:
            continue
        e = ext.get(('__OBJC', s['sectname']), [])
        pos, ok = s['addr'], True
        for a, n in e:
            ok = ok and a == pos
            pos = a + n
        tiles[s['sectname']] = ok and pos == s['addr'] + s['size']
    check('P8', 'original: records read tile every __OBJC record section exactly (no gap, no overlap)', all(tiles.values()) and len(tiles) == 12,
          tiles)
    try:
        O.Meta(L.Image(X86))
        check('N1', 'i386 image refused', False)
    except M.MachOError as e:
        check('N1', 'i386 image refused', True, e)
    tmp = tempfile.mkdtemp(prefix='p795', dir='scratch/p795')
    b = bytearray(open(ORIG, 'rb').read())
    mi = [s for s in img.secs if s['sectname'] == '__module_info'][0]
    off = mi['offset'] + 4
    b[off:off + 4] = struct.pack('>I', 20)
    q = os.path.join(tmp, 'n2.out')
    open(q, 'wb').write(b)
    try:
        O.Meta(L.Image(q)).read()
        check('N2', 'a changed module size field is rejected', False)
    except O.Bad as e:
        check('N2', 'a changed module size field is rejected', True, e)
    b = bytearray(open(ORIG, 'rb').read())
    meth = m['methods'][0]
    so = [s for s in img.secs if s['addr'] <= meth['metadata_address'] < s['addr'] + s['size']][0]
    off = so['offset'] + meth['metadata_address'] - so['addr'] + 8
    b[off:off + 4] = struct.pack('>I', meth['imp'] + 2)
    q = os.path.join(tmp, 'n3.out')
    open(q, 'wb').write(b)
    try:
        O.Meta(L.Image(q)).read()
        check('N3', 'an unaligned IMP is rejected', False)
    except O.Bad as e:
        check('N3', 'an unaligned IMP is rejected', True, e)
    b = bytearray(open(ORIG, 'rb').read())
    iv = [s for s in img.secs if s['sectname'] == '__instance_vars'][0]
    off = iv['offset']
    b[off:off + 4] = struct.pack('>I', iv['size'] // 12 + 1)
    q = os.path.join(tmp, 'n4.out')
    open(q, 'wb').write(b)
    try:
        O.Meta(L.Image(q)).read()
        check('N4', 'an ivar count running out of __instance_vars is rejected', False)
    except O.Bad as e:
        check('N4', 'an ivar count running out of __instance_vars is rejected', True, e)
    shutil.rmtree(tmp)
    print(sum(x['ok'] for x in res), '/', len(res))
    json.dump(dict(plan='795', results=res, counts=dict(modules=len(m['modules']), classes=len(m['classes']), categories=len(m['categories']),
                                                         methods=len(m['methods']), methods_by_kind=dict(kinds), ivars=len(m['ivars']),
                                                         ivars_by_kind=dict(collections.Counter(x['kind'] for x in m['ivars'])),
                                                         protocols=len(protos),
                                                         protocol_descriptions=sum(x['instance_descriptions'] + x['class_descriptions'] for x in protos),
                                                         markers=len(marks)),
                   inputs={x: sha(x) for x in (ORIG, PROBE, X86, SYMS)},
                   tools={x: sha('10_tools/reconstruction/' + x) for x in ('objc_meta_sparc.py', 'test_objc_meta_sparc.py', 'l1_sparc.py')},
                   modules=m['modules'], classes=m['classes'], categories=m['categories'], protocols=protos), open(rep, 'w'), indent=1)
    sys.exit(0 if all(x['ok'] for x in res) else 1)


if __name__ == '__main__':
    main()
