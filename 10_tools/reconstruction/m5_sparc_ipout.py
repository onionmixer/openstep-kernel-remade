#!/usr/bin/env python3
"""m5_sparc_ipout.py -- plan 889 (M5-SPARC-72): SPARC probe of bsd/netinet/ip_output.c with the fragmentation loop head of the
m68k plan 459 overlay (off = hlen; / for (off += len; ...), D077) under #if sparc: g01.  The probe leaves 07 unchanged; SPARC only.
  python3 10_tools/reconstruction/m5_sparc_ipout.py stage          (08_build/runs/tools/m5p889-stage)
  python3 10_tools/reconstruction/m5_sparc_ipout.py cmd            (08_build/runs/tools/m5p889-sparc-1.cmd)
  python3 10_tools/reconstruction/m5_sparc_ipout.py compare RECORD.json
Plan 890 (M5-SPARC-73): ten probes that change only the declaration order or register of the locals of ip_output (h01-h10,
no markers, probe stages only), one stage and one run per variant (plan 821.8).
  python3 10_tools/reconstruction/m5_sparc_ipout.py stage890        (08_build/runs/tools/m5p890-<vid>-stage)
  python3 10_tools/reconstruction/m5_sparc_ipout.py cmd890          (08_build/runs/tools/m5p890-sparc-<vid>.cmd)
  python3 10_tools/reconstruction/m5_sparc_ipout.py compare890 RECORD.json
Plan 891 (M5-SPARC-74): ten probes of the checksum store in the fragment loop (07 lines 352-367, the plan 383 block) (k01-k10),
same layout as plan 890, with a global gate (SHAs, control D, fingerprints) on the judgement.
  python3 10_tools/reconstruction/m5_sparc_ipout.py stage891 | cmd891 | compare891 RECORD.json
"""
import sys, os, json, shutil, hashlib, collections, struct, difflib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
from m5_sparc_vmkern import strip_arms, obj_symbols

BASE = '08_build/runs/tools/m3p888-stage'
STAGE = '08_build/runs/tools/m5p889-stage'
SRC = 'src/bsd/netinet/ip_output.c'
MAIN = '07_kernel/' + SRC
MAIN_SHA = '6d81e9770dacaa4c7ca82439d925650b478fb59acb51a43c6ada7d0ab46b4172'
M68K = '07_kernel/v183.34/m68k/' + SRC
M68K_SHA = 'e43901ab26ae5df1b9979f7f5f2e2e4d0ba9edc922871fede49b7a02ff1bdcc1'
M68K_TAG = 'plan 459 (m68k)'
M68K_MARKS = {323: '#if\tm68k\t/* plan 459 (m68k) begin: first fragment offset set before the loop (original off in a2; D077) */',
              327: '#else\t/* plan 459 (m68k) end */', 330: '#endif\t/* plan 459 (m68k) */'}
ARM = ['\toff = hlen;', '\tmhlen = sizeof (struct ip);', '\tfor (off += len; off < ip->ip_len; off += len) {']   # m68k overlay lines 324-326
OLD = ['\tmhlen = sizeof (struct ip);', '\tfor (off = hlen + len; off < ip->ip_len; off += len) {']        # 07 lines 323-324 (and 384-385)
OUT0 = 'V815__L2_314__ip_output.o'
CTRL = '08_build/runs/m3p832-cc/out/V832__L2_314__ip_output.o'
CTRL_SHA_FULL = '3dd2b3caede5458cd4a0d73dbf3c5b3d8fc302e16ae788176aabf1b88e1b3e3e'
CTRL_TOOLS = '08_build/runs/m3p832-cc/tools.actual'
CTRL_ERR = '08_build/runs/m3p832-cc/out/_log/392.err'
RID, OUT = 'm5p889-sparc-1', 'P889__L2_314__ip_output.o'
MAIN_LINES, NEW_LINES = 1034, 1040
TAG = 'plan 889 (SPARC)'
MARKS = ['#if\tsparc\t/* plan 889 (SPARC) begin: first fragment offset set before the loop, the m68k plan 459 form (D077) */',
         '#else\t/* plan 889 (SPARC) end */', '#endif\t/* plan 889 (SPARC) */']
TEXT0, TEXT_LEN, DATA_LEN = 0xf0033480, 5072, 13
FN, FN_ORIG_LEN = '_ip_output', 1948
ORIG_FUNCS = [('_ip_output', 1948), ('_ip_insertoptions', 384), ('_ip_optcopy', 172), ('_ip_ctloutput', 336), ('_ip_pcbopts', 372),
              ('_ip_setmoptions', 1364), ('_ip_getmoptions', 296), ('_ip_freemoptions', 88), ('_ip_mloopback', 112)]
OBS_WORDS = {'ld [%fp-0x4c],%o5': 0xf0033bd8, 'mov 0xa,%i5': 0xf0033a14}   # original addresses of the words counted as side observations


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m5_sparc_ipout.py) ----
def edit(main_text, m68k_text):
    """g01: the 07 text with 07 lines 323-324 under #else of an #if sparc arm ARM (the m68k plan 459 arm). Returns (text, {07 line: new line})."""
    assert hashlib.sha256(main_text.encode('latin1')).hexdigest() == MAIN_SHA, 'pinned 07 main file'
    assert hashlib.sha256(m68k_text.encode('latin1')).hexdigest() == M68K_SHA, 'pinned m68k overlay'
    L = main_text.split('\n')
    assert len(L) == MAIN_LINES + 1 and L[-1] == '', 'lines'
    assert 'sparc' not in main_text and 'm68k' not in main_text and 'plan 88' not in main_text and 'plan 459' not in main_text
    assert [i + 1 for i in range(len(L) - 1) if L[i:i + 2] == OLD] == [323, 384] and [i + 1 for i, l in enumerate(L) if l == OLD[1]] == [324, 385], 'anchors'
    K = m68k_text.split('\n')
    assert {i + 1: l for i, l in enumerate(K) if M68K_TAG in l} == M68K_MARKS, 'm68k markers'
    assert K[323:326] == ARM and K[327:329] == OLD, 'm68k arm'
    assert strip_arms(m68k_text, 'm68k', M68K_TAG)[0] == main_text, 'the m68k overlay is not the 07 main file with the plan 459 group'
    N = L[:322] + [MARKS[0]] + ARM + [MARKS[1]] + L[322:324] + [MARKS[2]] + L[324:]
    t = '\n'.join(N)
    assert len(N) == NEW_LINES + 1 and [l for l in N if 'm68k' in l] == [MARKS[0]] and [i + 1 for i, l in enumerate(N) if TAG in l] == [323, 327, 330]
    assert N[384 + 6 - 1:384 + 6 + 1] == OLD                        # the #else NeXT copy kept (07 384-385, moved by 6)
    back, src = strip_arms(t, 'sparc', TAG)
    assert back == main_text
    return t, {k + 1: src[k] for k in range(len(src))}


def unedit(text):
    t, _ = strip_arms(text, 'sparc', TAG)
    assert TAG not in t and 'sparc' not in t
    return t


def symbol_gate(ctrl, new):
    """external text names and binding as in the control; no non-external symbol; no external data symbol; COMMON names, binding
    and sizes and undefined names and binding as in the control; exactly the sections __text and __data; no duplicate names."""
    def pick(s):
        return dict(text_ext=sorted(n for n, k, ss, e, v in s if k == 'SECT' and ss == '__text' and e),
                    local=sorted((n, k, ss, v) for n, k, ss, e, v in s if not e),
                    data_ext=sorted((n, v) for n, k, ss, e, v in s if k == 'SECT' and ss == '__data' and e),
                    common=sorted((n, e, v) for n, k, ss, e, v in s if k == 'COMMON'),
                    undefined=sorted((n, e) for n, k, ss, e, v in s if k == 'UNDF'),
                    other=sorted({(k, ss) for n, k, ss, e, v in s if k not in ('SECT', 'COMMON', 'UNDF') or (k == 'SECT' and ss not in ('__text', '__data'))}))
    R_, C = pick(new), pick(ctrl)
    names = [n for n, *_ in new]
    R_['ok'] = (R_['text_ext'] == C['text_ext'] and R_['local'] == [] and C['local'] == [] and R_['data_ext'] == [] and C['data_ext'] == []
                and R_['common'] == C['common'] and R_['undefined'] == C['undefined'] and not R_['other'] and len(names) == len(set(names)))
    return R_


def manifest_entry(rdir, rel):
    """(sha, size) of the one output.manifest line for rel; None when absent; AssertionError when there are several."""
    hits = []
    with open(os.path.join(rdir, 'output.manifest')) as f:
        for l in f.read().split('\n'):
            x = l.split()
            if len(x) == 3 and x[2] == rel:
                hits.append((x[0], int(x[1])))
    assert len(hits) <= 1, ('duplicate manifest entries', rel)
    return hits[0] if hits else None


def word_key(w, callname):
    """plan 889.2 key of one word: calls by target name, conditional branches by (op2, cond, a), other words as they are."""
    if w >> 30 == 1:
        return ('call', callname)
    if w >> 30 == 0 and (w >> 22) & 7 in (2, 6):
        return ('br', (w >> 22) & 7, (w >> 25) & 0xf, (w >> 29) & 1)
    return ('w', w)


def distance(ok, gk):
    """D: words in the unequal blocks of difflib (autojunk off), object side + original side."""
    sm = difflib.SequenceMatcher(None, ok, gk, autojunk=False)
    return sum((i2 - i1) + (j2 - j1) for t, i1, i2, j1, j2 in sm.get_opcodes() if t != 'equal')


# ---- file parts ----
def image_names(O):
    """{address: sorted tuple of the image's non-STABS __text symbol names at it} (aliases such as _bzero/_blkclr share an address)."""
    tx = O.text
    names = collections.defaultdict(set)
    for y in O.img.o['symbols']:
        if y['kind'] == 'SECT' and not y['stab'] and y['sect'] == tx['index']:
            names[y['value']].add(y['name'])
    return {a: tuple(sorted(v)) for a, v in names.items()}


def linked_function(objpath, O):
    """the plan 889.2 linked words of FN of an object (__text at TEXT0), their call names and the masked local __data words."""
    import macho_obj
    import sparc_reloc as R
    d = open(objpath, 'rb').read()
    ob = macho_obj.parse(d)
    ts = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__TEXT', '__text')][0]
    assert ts['size'] % 4 == 0
    words = [struct.unpack('>I', d[ts['offset'] + k:ts['offset'] + k + 4])[0] for k in range(0, ts['size'], 4)]
    sy = ob['symbols']
    loc = {}
    for y in sy:
        if y['kind'] == 'SECT' and y['sect'] == ts['index'] and not y['stab']:
            loc.setdefault(y['value'] - ts['addr'], y['name'])
    def isym(n):
        a = O.single(n)
        assert a is not None, n
        return a
    IN = image_names(O)
    calls, masked = {}, []
    for _, r, pair in R.entries(ts['relocs']):
        assert not r['scattered']
        t = R.type_name(r)
        a = r['address']
        w = words[a // 4]
        assert a % 4 == 0 and r['length'] == 2
        if t in ('HI22', 'LO10'):
            V = R.split_value(t, w, pair)
            if r['extern']:
                T = isym(sy[r['symbolnum']]['name']) + V
            elif r['symbolnum'] == ts['index']:
                T = TEXT0 + V - ts['addr']
            else:
                words[a // 4] = w & ~R.MASK[t] & 0xffffffff
                masked.append(a)
                continue
            words[a // 4] = (w & ~R.MASK[t] & 0xffffffff) | R.split_field(t, T)
        elif t == 'WDISP30':
            nm = sy[r['symbolnum']]['name'] if r['extern'] else loc.get(a + R.disp_of(t, w))
            ia = O.single(nm) if nm else None
            calls[a] = IN.get(ia, ('?',)) if ia is not None else ('?', nm)
        elif t == 'WDISP22':
            pass
        elif t == 'VANILLA':
            if r['extern']:
                words[a // 4] = (isym(sy[r['symbolnum']]['name']) + w) & 0xffffffff
            elif r['symbolnum'] == ts['index']:
                words[a // 4] = (TEXT0 + w - ts['addr']) & 0xffffffff
            else:
                words[a // 4] = 0
                masked.append(a)
        else:
            raise AssertionError(('relocation type', t))
    _, _, fs = P.functions(objpath)
    lo, hi = [(l, h) for n, l, h in fs if FN in n][0]
    keys = [word_key(words[k // 4], calls.get(k)) for k in range(lo, hi, 4)]
    return dict(size=hi - lo, words=[words[k // 4] for k in range(lo, hi, 4)], keys=keys, masked=[a for a in masked if lo <= a < hi])


def original_function(O):
    img = open(P.IMG['sparc'], 'rb').read()
    tx = O.text
    a0 = O.single(FN)
    n = O.extent(a0)
    IN = image_names(O)
    words = [struct.unpack('>I', img[tx['offset'] + a - tx['addr']:tx['offset'] + a - tx['addr'] + 4])[0] for a in range(a0, a0 + n, 4)]
    keys = []
    for i, w in enumerate(words):
        cn = None
        if w >> 30 == 1:
            t = (a0 + 4 * i + 4 * (((w & 0x3fffffff) ^ 0x20000000) - 0x20000000)) & 0xffffffff
            cn = IN.get(t, ('?',))
        keys.append(word_key(w, cn))
    return dict(addr=a0, size=n, words=words, keys=keys)


def closeness(objpath, O, G):
    f = linked_function(objpath, O)
    obs = {k: f['words'].count(G['words'][(a - G['addr']) // 4]) for k, a in OBS_WORDS.items()}
    save = f['words'][0]
    assert save >> 30 == 2 and (save >> 19) & 0x3f == 0x3c and (save >> 13) & 1
    return dict(D=distance(f['keys'], G['keys']), Lb=abs(G['size'] - f['size']), size=f['size'], masked_data_words=len(f['masked']),
                frame=((save & 0x1fff) ^ 0x1000) - 0x1000, observations=obs)


def cmd_stage():
    assert not os.path.exists(STAGE)
    bw = P.walk(BASE)
    assert bw[SRC] == MAIN_SHA
    shutil.copytree(BASE, STAGE, symlinks=False)
    p = os.path.join(STAGE, SRC)
    n, _ = edit(open(p, encoding='latin1').read(), open(M68K, encoding='latin1').read())
    with open(p, 'w', encoding='latin1', newline='') as f:
        f.write(n)
    vw = P.walk(STAGE)
    assert set(vw) == set(bw) and sorted(k for k in vw if vw[k] != bw[k]) == [SRC]
    json.dump(dict(plan=889, base=BASE, stage=STAGE, m68k_overlay=[M68K, sha(M68K)], changed={SRC: [bw[SRC], vw[SRC]]}),
              open(STAGE + '.manifest.json', 'w'), indent=1)
    print('stage', STAGE)


def cmd_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/' + OUT0
    u[u.index('-o') + 1] = 'stage/' + OUT
    p = os.path.join('08_build/runs/tools', RID + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 889: the ip_output.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), OUT))
    print(p)


def cmd_compare(out):
    import macho_obj
    O = P.OrigImg('sparc')
    rdir = os.path.join('08_build/runs', RID)
    for f in ('DONE', 'output.manifest', 'input.actual', 'input.expected', 'tools.actual', 'tools.expected', 'prepare.json'):
        assert os.path.exists(os.path.join(rdir, f)), f
    assert not os.path.exists(os.path.join(rdir, 'FAILED'))
    assert open(os.path.join(rdir, 'input.actual')).read() == open(os.path.join(rdir, 'input.expected')).read()
    assert open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read()
    assert os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == STAGE
    assert open(os.path.join(rdir, 'out', '_log', 'status')).read().split() == ['00', '0']
    p = os.path.join(rdir, 'out', OUT)
    d = open(p, 'rb').read()
    S = collections.OrderedDict()
    S['control_sha_ok'] = sha(CTRL) == CTRL_SHA_FULL
    S['main_sha_ok'] = sha(MAIN) == MAIN_SHA
    S['m68k_sha_ok'] = sha(M68K) == M68K_SHA
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    S['output_manifest_ok'] = manifest_entry(rdir, 'stage/' + OUT) == (sha(p), os.path.getsize(p))
    S['tools_equal_to_control_run'] = open(os.path.join(rdir, 'tools.actual')).read() == open(CTRL_TOOLS).read()
    err = open(os.path.join(rdir, 'out', '_log', '00.err'), 'rb').read()
    S['stderr'] = err.decode('latin1')
    S['stderr_empty_as_control'] = err == b'' and open(CTRL_ERR, 'rb').read() == b''
    ob, cb = macho_obj.parse(d), macho_obj.parse(open(CTRL, 'rb').read())
    S['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
    S['symbols'] = symbol_gate(obj_symbols(cb), obj_symbols(ob))
    _, _, fs = P.functions(p)
    S['function_sizes'] = [[n[0], h - l] for n, l, h in fs]
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    S['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    S['placements'] = {k: (hex(v) if v is not None else None) for k, v in c['placements'].items()}
    S['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], verdict=f['verdict'], bytes=f['byte_differences'],
                           refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified'])) for f in c['functions']]
    G = original_function(O)
    assert G['size'] == FN_ORIG_LEN and G['addr'] == TEXT0
    S['closeness'] = dict(probe=closeness(p, O, G), control=closeness(CTRL, O, G),
                          original=dict(frame=((G['words'][0] & 0x1fff) ^ 0x1000) - 0x1000,
                                        observations={k: G['words'].count(G['words'][(a - G['addr']) // 4]) for k, a in OBS_WORDS.items()}))
    S['gates_ok'] = (S['control_sha_ok'] and S['main_sha_ok'] and S['m68k_sha_ok'] and S['image_sha_ok'] and S['output_manifest_ok']
                     and S['tools_equal_to_control_run'] and S['stderr_empty_as_control'] and S['symbols']['ok'] and len(S['symbols']['text_ext']) == 9
                     and len(S['symbols']['common']) == 18 and len(S['symbols']['undefined']) == 29)
    S['supported'] = (S['gates_ok'] and S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons']
                      and S['placements'].get('__TEXT,__text') == hex(TEXT0) and S['placements'].get('__DATA,__data') is not None
                      and S['sections'] == [['__TEXT', '__text', TEXT_LEN], ['__DATA', '__data', DATA_LEN]]
                      and S['function_sizes'] == [list(x) for x in ORIG_FUNCS])
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=889, run=RID, stage=dict(path=STAGE, manifest_sha256=sha(STAGE + '.manifest.json')),
                   main_file=[MAIN, sha(MAIN)], m68k_overlay=[M68K, sha(M68K)], tag=TAG, marks=MARKS, arm=ARM,
                   command=[os.path.join('08_build/runs/tools', RID + '.cmd'), sha(os.path.join('08_build/runs/tools', RID + '.cmd'))],
                   objects=dict(probe=[p, sha(p)], control=[CTRL, sha(CTRL)]), control_stderr=[CTRL_ERR, sha(CTRL_ERR)],
                   image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_ipout.py', 'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py',
                                                                  'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only (m68k uses its plan 459 overlay, x86 the 07 main file); the control is not recompiled (same stage file, same '
                          'tools); STABS not judged; closeness D masks the local __data fields on the object side only; the loop head form is the part '
                          'common to the four m68k forms that the m68k bytes do not tell apart (D077); byte agreement is not proof of the original source',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps({k: v for k, v in S.items() if k not in ('functions', 'symbols')}, indent=1))


# ---- plan 890 ----
V890 = ['h01', 'h02', 'h03', 'h04', 'h05', 'h06', 'h07', 'h08', 'h09', 'h10']
DECL = {66: '\tint flags;', 68: '{', 69: '\tregister int hlen = sizeof (struct ip);\t/* plan 175.1: declaration order from the original stack slots */',
        70: '\tregister struct ip *ip, *mhip;', 71: '\tregister struct ifnet *ifp;', 72: '\tregister struct in_ifaddr *ia = 0;',
        73: '\tregister struct mbuf *m = m0;', 74: '\tint len, off, error = 0;', 75: '\tstruct route iproute;', 76: '\tstruct ip iph;',
        77: '\tstruct sockaddr_in *dst;', 78: '#ifdef\tMULTICAST', 79: '\tstruct ip_moptions *imo;', 80: '#endif\tMULTICAST',
        81: '#if\tNeXT', 82: '\tnetbuf_t nb;', 83: '\tchar *map;', 84: '\tint mhlen;', 85: '#endif\tNeXT', 86: ''}


def edit890(main_text, vid):
    """the plan 890 variant vid of the 07 text (one change in the declarations, lines 66-85; no markers)."""
    assert vid in V890, vid
    assert hashlib.sha256(main_text.encode('latin1')).hexdigest() == MAIN_SHA, 'pinned 07 main file'
    L = main_text.split('\n')
    assert len(L) == MAIN_LINES + 1 and L[-1] == '' and all(L[k - 1] == v for k, v in DECL.items()), 'declaration anchors'
    NB, MC = L[80:85], L[77:80]
    for b in (NB, MC):
        assert sum(1 for i in range(len(L) - len(b) + 1) if L[i:i + len(b)] == b) == 1, 'block not unique'
    N = list(L)
    if vid == 'h01':
        N = L[:73] + NB + L[73:80] + L[85:]
    elif vid == 'h02':
        N = L[:68] + NB + L[68:80] + L[85:]
    elif vid == 'h03':
        N = L[:81] + [L[83], L[82], L[81]] + L[84:]
    elif vid == 'h04':
        N[81], N[82] = '\tregister netbuf_t nb;', '\tregister char *map;'
    elif vid == 'h05':
        N[83] = '\tregister int mhlen;'
    elif vid == 'h06':
        N[73] = '\tint off, len, error = 0;'
    elif vid == 'h07':
        N = L[:77] + NB + MC + L[85:]
    elif vid == 'h08':
        N[65] = '\tregister int flags;'
    elif vid == 'h09':
        N = L[:81] + [L[82], L[81]] + L[83:]
    elif vid == 'h10':
        N = L[:73] + ['\tint len, error = 0;'] + L[74:85] + ['\tint off;'] + L[85:]
    assert len(N) == len(L) + (1 if vid == 'h10' else 0)
    assert N[len(N) - len(L) + 85:] == L[85:] and N[:65] == L[:65], 'body changed'
    assert N != L
    return '\n'.join(N)


def decl_conditions(lines):
    """[(declaration line, (conditions))] of the declaration part (after the body brace up to the first empty line), conditions as
    the stack of #if/#ifdef lines around it."""
    i = lines.index('{', 61)
    out, st = [], []
    for l in lines[i + 1:]:
        if l == '':
            break
        if l.startswith('#if'):
            st.append(l)
        elif l.startswith('#endif'):
            st.pop()
        else:
            out.append((l, tuple(st)))
    assert not st
    return out


STAGE890 = '08_build/runs/tools/m5p890-%s-stage'


def pairing_ok(prepare_src, rid, vid):
    """the run of variant vid must be RID890 % vid and compile STAGE890 % vid."""
    return vid in V890 and rid == RID890 % vid and os.path.normpath(prepare_src) == STAGE890 % vid
RID890 = 'm5p890-sparc-%s'
OUT890 = 'P890%s__L2_314__ip_output.o'


def cmd_stage890():
    for vid in V890:
        assert not os.path.exists(STAGE890 % vid), vid
    bw = P.walk(BASE)
    assert bw[SRC] == MAIN_SHA
    for vid in V890:
        st = STAGE890 % vid
        shutil.copytree(BASE, st, symlinks=False)
        p = os.path.join(st, SRC)
        n = edit890(open(p, encoding='latin1').read(), vid)
        with open(p, 'w', encoding='latin1', newline='') as f:
            f.write(n)
        vw = P.walk(st)
        assert set(vw) == set(bw) and sorted(k for k in vw if vw[k] != bw[k]) == [SRC]
        json.dump(dict(plan=890, variant=vid, base=BASE, stage=st, changed={SRC: [bw[SRC], vw[SRC]]}), open(st + '.manifest.json', 'w'), indent=1)
        print('stage', st)


def cmd_cmd890():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    for vid in V890:
        u = list(t)
        assert u[u.index('-o') + 1] == 'stage/' + OUT0
        u[u.index('-o') + 1] = 'stage/' + OUT890 % vid
        p = os.path.join('08_build/runs/tools', RID890 % vid + '.cmd')
        assert not os.path.exists(p), p
        with open(p, 'w') as f:
            f.write('# plan 890 %s: the ip_output.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (vid, P.CMDS['sparc'], ' '.join(u), OUT890 % vid))
        print(p)


def rank890(rows, control_d=85):
    """plan 890.2 rule: supported rows win (one: that one, several: ask); else gate-passing rows by (D, Lb); continue only when the
    smallest D is strictly below the control D."""
    sup = [r['vid'] for r in rows if r['status'] == 'compiled' and r['supported']]
    if sup:
        return dict(outcome='supported' if len(sup) == 1 else 'several supported: ask the user', supported=sup, order=[])
    ok = sorted((r for r in rows if r['status'] == 'compiled' and r['gates_ok']), key=lambda r: (r['closeness']['D'], r['closeness']['Lb'], r['vid']))
    if not ok:
        return dict(outcome='test not established (no variant passed the gates)', supported=[], order=[])
    best = ok[0]['closeness']['D']
    return dict(outcome='closer: plan the next attempt from %s (after a user decision)' % ok[0]['vid'] if best < control_d
                else 'stop: no variant below D %d; ask the user' % control_d,
                supported=[], order=[[r['vid'], r['closeness']['D'], r['closeness']['Lb']] for r in ok])


def cmd_compare890(out):
    import macho_obj
    O = P.OrigImg('sparc')
    G = original_function(O)
    assert G['size'] == FN_ORIG_LEN and G['addr'] == TEXT0
    cb = macho_obj.parse(open(CTRL, 'rb').read())
    ctrl_secs = canon_sections(CTRL)
    rows = []
    for vid in V890:
        rdir = os.path.join('08_build/runs', RID890 % vid)
        st = STAGE890 % vid
        for f in ('DONE', 'input.actual', 'input.expected', 'tools.actual', 'tools.expected', 'prepare.json'):
            assert os.path.exists(os.path.join(rdir, f)), (vid, f)
        assert not os.path.exists(os.path.join(rdir, 'FAILED')), vid
        assert open(os.path.join(rdir, 'input.actual')).read() == open(os.path.join(rdir, 'input.expected')).read()
        assert open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read()
        assert pairing_ok(json.load(open(os.path.join(rdir, 'prepare.json')))['src'], os.path.basename(rdir), vid), vid
        r = collections.OrderedDict(vid=vid, stage=dict(path=st, manifest_sha256=sha(st + '.manifest.json'), file_sha256=sha(os.path.join(st, SRC))),
                                    command=[os.path.join('08_build/runs/tools', RID890 % vid + '.cmd'), sha(os.path.join('08_build/runs/tools', RID890 % vid + '.cmd'))])
        logd = os.path.join(rdir, 'out', '_log') if os.path.isdir(os.path.join(rdir, 'out')) else os.path.join(rdir, 'stage', '_log')   # out after collect
        status = open(os.path.join(logd, 'status')).read().split()
        if status != ['00', '0']:
            assert len(status) == 2 and status[0] == '00' and status[1] != '0' and not os.path.isdir(os.path.join(rdir, 'out')), (vid, status)
            r['status'] = 'compile failed'
            r['stderr'] = open(os.path.join(logd, '00.err'), 'rb').read().decode('latin1')
            rows.append(r)
            continue
        p = os.path.join(rdir, 'out', OUT890 % vid)
        d = open(p, 'rb').read()
        ob = macho_obj.parse(d)
        r['status'] = 'compiled'
        r['object'] = [p, sha(p)]
        r['output_manifest_ok'] = manifest_entry(rdir, 'stage/' + OUT890 % vid) == (sha(p), os.path.getsize(p))
        r['tools_equal_to_control_run'] = open(os.path.join(rdir, 'tools.actual')).read() == open(CTRL_TOOLS).read()
        err = open(os.path.join(rdir, 'out', '_log', '00.err'), 'rb').read()
        r['stderr'] = err.decode('latin1')
        r['symbols'] = symbol_gate(obj_symbols(cb), obj_symbols(ob))
        r['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
        _, _, fs = P.functions(p)
        r['function_sizes'] = [[n[0], h - l] for n, l, h in fs]
        pl = O.mod.placements_from_image(O.img, p)
        c = O.mod.compare(O.img, p, pl, None, set(pl))
        r['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
        r['placements'] = {k: (hex(v) if v is not None else None) for k, v in c['placements'].items()}
        r['equal_to_control_outside_stabs'] = canon_sections(p) == ctrl_secs
        r['closeness'] = closeness(p, O, G)
        r['gates_ok'] = (r['output_manifest_ok'] and r['tools_equal_to_control_run'] and err == b'' and r['symbols']['ok']
                         and len(r['symbols']['text_ext']) == 9 and len(r['symbols']['common']) == 18 and len(r['symbols']['undefined']) == 29)
        r['supported'] = (r['gates_ok'] and r['l1']['verdict'] == 'OBJECT_MATCH' and not r['l1']['reasons']
                          and r['placements'].get('__TEXT,__text') == hex(TEXT0) and r['placements'].get('__DATA,__data') is not None
                          and r['sections'] == [['__TEXT', '__text', TEXT_LEN], ['__DATA', '__data', DATA_LEN]]
                          and r['function_sizes'] == [list(x) for x in ORIG_FUNCS])
        rows.append(r)
    groups = collections.defaultdict(list)
    for r in rows:
        if r['status'] == 'compiled':
            groups[json.dumps(canon_sections(r['object'][0]), sort_keys=True)].append(r['vid'])
    S = collections.OrderedDict()
    S['control_sha_ok'] = sha(CTRL) == CTRL_SHA_FULL
    S['main_sha_ok'] = sha(MAIN) == MAIN_SHA
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    S['control_closeness'] = closeness(CTRL, O, G)
    S['rows'] = rows
    S['equal_groups_outside_stabs'] = sorted(sorted(v) for v in groups.values())
    S['rank'] = rank890(rows, S['control_closeness']['D'])
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=890, base=BASE, main_file=[MAIN, sha(MAIN)], control=[CTRL, sha(CTRL)], image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_ipout.py', 'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py',
                                                                  'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only; probe stages only (no markers, 07 unchanged); declaration order and register do not change the C meaning, so '
                          'byte agreement would not prove the original source; the GCC tie-break reading is from the public GCC 2.7.2.3 source, '
                          'not the NeXT compiler; closeness D masks the local __data fields on the object side only',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps({k: (v if k != 'rows' else [{x: r.get(x) for x in ('vid', 'status', 'gates_ok', 'supported', 'equal_to_control_outside_stabs')}
                                                    | ({'D': r['closeness']['D'], 'Lb': r['closeness']['Lb'], 'frame': r['closeness']['frame'],
                                                        'obs': r['closeness']['observations']} if r['status'] == 'compiled' else {}) for r in v])
                      for k, v in S.items()}, indent=1))


# ---- plan 891 ----
V891 = ['k01', 'k02', 'k03', 'k04', 'k05', 'k06', 'k07', 'k08', 'k09', 'k10']
LINES891 = dict(k01=1020, k02=1033, k03=1034, k04=1034, k05=1033, k06=1033, k07=1021, k08=1034, k09=1034, k10=1033)
CK = ['\t\t\tcp = map + 10;', '\t\t\tmap = (char *)&iph.ip_sum;', '\t\t\tcp[0] = map[0];', '\t\t\tcp[1] = map[1];']        # 07 lines 363-366
S0, S1 = '((char *)&iph.ip_sum)[0]', '((char *)&iph.ip_sum)[1]'
FIRST = ['\tiph.ip_sum = in_cksum(nb, hlen);', '\tmap[10] = ((char *)&iph.ip_sum)[0];', '\tmap[11] = ((char *)&iph.ip_sum)[1];']   # 07 lines 311-313
BODY891 = {'k02': ['\t\t\tcp = map + 10;', '\t\t\tcp[0] = %s;' % S0, '\t\t\tcp[1] = %s;' % S1],
           'k03': ['\t\t\tcp = map + 10;', '\t\t\tmap = 0;', '\t\t\tcp[0] = %s;' % S0, '\t\t\tcp[1] = %s;' % S1],
           'k04': ['\t\t\tcp = map + 10;', '\t\t\tsp = (char *)&iph.ip_sum;', '\t\t\tcp[0] = sp[0];', '\t\t\tcp[1] = sp[1];'],
           'k05': ['\t\t\tcp = (char *)&mhip->ip_sum;', '\t\t\tcp[0] = %s;' % S0, '\t\t\tcp[1] = %s;' % S1],
           'k06': ['\t\t\tcp = map + 10;', '\t\t\t*cp++ = %s;' % S0, '\t\t\t*cp = %s;' % S1],
           'k09': ['\t\t\tmap[10] = %s;' % S0, '\t\t\tcp = map + 10;', '\t\t\tmap = (char *)&iph.ip_sum;', '\t\t\tcp[1] = map[1];'],
           'k10': ['\t\t\tmap[10] = %s;' % S0, '\t\t\tcp = map + 10;', '\t\t\tcp[1] = %s;' % S1]}
BODY891['k08'] = BODY891['k02']
TWO = ['\t\tmap[10] = %s;' % S0, '\t\tmap[11] = %s;' % S1]


def edit891(main_text, vid):
    """the plan 891 variant vid of the 07 text, made in 07 coordinates from the bottom up (no markers)."""
    assert vid in V891, vid
    assert hashlib.sha256(main_text.encode('latin1')).hexdigest() == MAIN_SHA, 'pinned 07 main file'
    L = main_text.split('\n')
    assert len(L) == MAIN_LINES + 1 and L[-1] == ''
    assert L[351] == '\t\t{' and L[360] == '\t\t\tchar *cp;' and L[361] == '' and L[362:366] == CK and L[366] == '\t\t}', 'checksum block'
    assert L[310:313] == FIRST and L[322:324] == OLD and L[383:385] == OLD, 'anchors'
    blk = L[351:367]
    assert sum(1 for i in range(len(L) - len(blk) + 1) if L[i:i + len(blk)] == blk) == 1 and sum(1 for i in range(len(L) - 3) if L[i:i + 4] == CK) == 1
    N = list(L)
    if vid in ('k01', 'k07'):
        N[351:367] = TWO
    else:
        N[362:366] = BODY891[vid]
        if vid == 'k04':
            N[360] = '\t\t\tchar *cp, *sp;'
    if vid in ('k07', 'k08'):
        N[322:324] = ARM
    assert len(N) - 1 == LINES891[vid], (vid, len(N) - 1)
    t = '\n'.join(N)
    k = 1 if vid in ('k07', 'k08') else 0
    assert N[:322] == L[:322] and N[310:313] == FIRST and N[322 + 2 + k:351 + k] == L[324:351], 'outside the edits'
    tail = len(L) - 367
    assert N[-tail:] == L[367:] and N[-tail + 383 - 367:-tail + 385 - 367] == OLD, 'after the block, the #else NeXT loop kept'
    assert t != main_text
    return t


def rank891(rows, global_ok, control_d=85):
    """plan 891.2: no judgement unless the global gate holds; otherwise the plan 890 rule."""
    if not global_ok:
        return dict(outcome='stop: global gate false', supported=[], order=[])
    return rank890(rows, control_d)


STAGE891, RID891, OUT891 = '08_build/runs/tools/m5p891-%s-stage', 'm5p891-sparc-%s', 'P891%s__L2_314__ip_output.o'
FP890, FP891 = '08_build/artifacts/m5p890/tools-post.txt', ('08_build/artifacts/m5p891/tools-pre.txt', '08_build/artifacts/m5p891/tools-post.txt')


def cmd_stage891():
    for vid in V891:
        assert not os.path.exists(STAGE891 % vid), vid
    bw = P.walk(BASE)
    assert bw[SRC] == MAIN_SHA
    for vid in V891:
        st = STAGE891 % vid
        shutil.copytree(BASE, st, symlinks=False)
        p = os.path.join(st, SRC)
        n = edit891(open(p, encoding='latin1').read(), vid)
        with open(p, 'w', encoding='latin1', newline='') as f:
            f.write(n)
        vw = P.walk(st)
        assert set(vw) == set(bw) and sorted(k for k in vw if vw[k] != bw[k]) == [SRC]
        json.dump(dict(plan=891, variant=vid, base=BASE, stage=st, changed={SRC: [bw[SRC], vw[SRC]]}), open(st + '.manifest.json', 'w'), indent=1)
        print('stage', st)


def cmd_cmd891():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    for vid in V891:
        u = list(t)
        assert u[u.index('-o') + 1] == 'stage/' + OUT0
        u[u.index('-o') + 1] = 'stage/' + OUT891 % vid
        p = os.path.join('08_build/runs/tools', RID891 % vid + '.cmd')
        assert not os.path.exists(p), p
        with open(p, 'w') as f:
            f.write('# plan 891 %s: the ip_output.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (vid, P.CMDS['sparc'], ' '.join(u), OUT891 % vid))
        print(p)


def cmd_compare891(out):
    import macho_obj
    O = P.OrigImg('sparc')
    G = original_function(O)
    assert G['size'] == FN_ORIG_LEN and G['addr'] == TEXT0
    cb = macho_obj.parse(open(CTRL, 'rb').read())
    ctrl_secs = canon_sections(CTRL)
    rows = []
    for vid in V891:
        rdir = os.path.join('08_build/runs', RID891 % vid)
        st = STAGE891 % vid
        for f in ('DONE', 'input.actual', 'input.expected', 'tools.actual', 'tools.expected', 'prepare.json'):
            assert os.path.exists(os.path.join(rdir, f)), (vid, f)
        assert not os.path.exists(os.path.join(rdir, 'FAILED')), vid
        assert open(os.path.join(rdir, 'input.actual')).read() == open(os.path.join(rdir, 'input.expected')).read()
        assert open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read()
        assert vid in V891 and os.path.basename(rdir) == RID891 % vid and os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == st, vid
        r = collections.OrderedDict(vid=vid, stage=dict(path=st, manifest_sha256=sha(st + '.manifest.json'), file_sha256=sha(os.path.join(st, SRC))),
                                    command=[os.path.join('08_build/runs/tools', RID891 % vid + '.cmd'), sha(os.path.join('08_build/runs/tools', RID891 % vid + '.cmd'))])
        logd = os.path.join(rdir, 'out', '_log') if os.path.isdir(os.path.join(rdir, 'out')) else os.path.join(rdir, 'stage', '_log')
        status = open(os.path.join(logd, 'status')).read().split()
        if status != ['00', '0']:
            assert len(status) == 2 and status[0] == '00' and status[1] != '0' and not os.path.isdir(os.path.join(rdir, 'out')), (vid, status)
            r['status'] = 'compile failed'
            r['stderr'] = open(os.path.join(logd, '00.err'), 'rb').read().decode('latin1')
            rows.append(r)
            continue
        p = os.path.join(rdir, 'out', OUT891 % vid)
        ob = macho_obj.parse(open(p, 'rb').read())
        err = open(os.path.join(rdir, 'out', '_log', '00.err'), 'rb').read()
        r['status'] = 'compiled'
        r['object'] = [p, sha(p)]
        r['output_manifest_ok'] = manifest_entry(rdir, 'stage/' + OUT891 % vid) == (sha(p), os.path.getsize(p))
        r['tools_equal_to_control_run'] = open(os.path.join(rdir, 'tools.actual')).read() == open(CTRL_TOOLS).read()
        r['stderr'] = err.decode('latin1')
        r['symbols'] = symbol_gate(obj_symbols(cb), obj_symbols(ob))
        r['sections'] = [[x['segname'], x['sectname'], x['size']] for x in ob['sections']]
        _, _, fs = P.functions(p)
        r['function_sizes'] = [[n[0], h - l] for n, l, h in fs]
        pl = O.mod.placements_from_image(O.img, p)
        c = O.mod.compare(O.img, p, pl, None, set(pl))
        r['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
        r['placements'] = {k: (hex(v) if v is not None else None) for k, v in c['placements'].items()}
        r['equal_to_control_outside_stabs'] = canon_sections(p) == ctrl_secs
        r['closeness'] = closeness(p, O, G)
        r['gates_ok'] = (r['output_manifest_ok'] and r['tools_equal_to_control_run'] and err == b'' and r['symbols']['ok']
                         and len(r['symbols']['text_ext']) == 9 and len(r['symbols']['common']) == 18 and len(r['symbols']['undefined']) == 29)
        r['supported'] = (r['gates_ok'] and r['l1']['verdict'] == 'OBJECT_MATCH' and not r['l1']['reasons']
                          and r['placements'].get('__TEXT,__text') == hex(TEXT0) and r['placements'].get('__DATA,__data') is not None
                          and r['sections'] == [['__TEXT', '__text', TEXT_LEN], ['__DATA', '__data', DATA_LEN]]
                          and r['function_sizes'] == [list(x) for x in ORIG_FUNCS])
        rows.append(r)
    groups = collections.defaultdict(list)
    for r in rows:
        if r['status'] == 'compiled':
            groups[json.dumps(canon_sections(r['object'][0]), sort_keys=True)].append(r['vid'])
    S = collections.OrderedDict()
    S['control_sha_ok'] = sha(CTRL) == CTRL_SHA_FULL
    S['main_sha_ok'] = sha(MAIN) == MAIN_SHA
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    S['control_closeness'] = closeness(CTRL, O, G)
    fp = [open(x).read() for x in FP891]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP890).read()
    S['global_ok'] = (S['control_sha_ok'] and S['main_sha_ok'] and S['image_sha_ok'] and S['control_closeness']['D'] == 85 and S['fingerprints_ok'])
    S['rows'] = rows
    S['equal_groups_outside_stabs'] = sorted(sorted(v) for v in groups.values())
    S['rank'] = rank891(rows, S['global_ok'], S['control_closeness']['D'])
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=891, base=BASE, main_file=[MAIN, sha(MAIN)], control=[CTRL, sha(CTRL)], image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   fingerprints={x: sha(x) for x in FP891 + (FP890,)},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_ipout.py', 'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py',
                                                                  'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only; probe stages only (no markers, 07 unchanged); the forms are chosen to test the bytes, byte agreement would not '
                          'prove the original source; the loop-invariant reading has no GCC source (loop.c not read); closeness D masks the local '
                          '__data fields on the object side only',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps({k: (v if k != 'rows' else [dict({x: r.get(x) for x in ('vid', 'status', 'gates_ok', 'supported', 'equal_to_control_outside_stabs')},
                                                       **({'D': r['closeness']['D'], 'Lb': r['closeness']['Lb'], 'frame': r['closeness']['frame'],
                                                           'obs': r['closeness']['observations']} if r['status'] == 'compiled' else {})) for r in v])
                      for k, v in S.items()}, indent=1))


def canon_sections(p):
    """the sections (name, size, bytes, relocation entries) and the non-STABS symbols of an object, for 'equal outside STABS'."""
    import macho_obj
    d = open(p, 'rb').read()
    ob = macho_obj.parse(d)
    secs = [[s['segname'], s['sectname'], s['size'], hashlib.sha256(d[s['offset']:s['offset'] + s['size']]).hexdigest(),
             [[r['address'], r['type'], r['extern'], r['symbolnum'], r['pcrel'], r['length'], r['scattered']] for r in s['relocs']]] for s in ob['sections']]
    syms = sorted([y['name'], y['kind'], y['sect'], y['value'], bool(y['ext'])] for y in ob['symbols'] if not y['stab'])
    return [secs, syms]


if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['stage']:
        cmd_stage()
    elif a == ['cmd']:
        cmd_cmd()
    elif len(a) == 2 and a[0] == 'compare':
        cmd_compare(a[1])
    elif a == ['stage890']:
        cmd_stage890()
    elif a == ['cmd890']:
        cmd_cmd890()
    elif len(a) == 2 and a[0] == 'compare890':
        cmd_compare890(a[1])
    elif a == ['stage891']:
        cmd_stage891()
    elif a == ['cmd891']:
        cmd_cmd891()
    elif len(a) == 2 and a[0] == 'compare891':
        cmd_compare891(a[1])
    else:
        sys.exit(__doc__)
