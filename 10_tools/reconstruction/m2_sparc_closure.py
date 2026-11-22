#!/usr/bin/env python3
"""m2_sparc_closure.py -- plan 808 (M2-SPARC-13): the plan 807 function verdicts joined to the plan 803 object rows,
and the M2 end-condition checklist; no new judgement.

  python3 10_tools/reconstruction/m2_sparc_closure.py TABLE.tsv RECORD.json

Read-only apart from the outputs.  All numbers are recomputed from the SHA-checked plan 796-807 tables and records;
only the status words and wording of the checklist are written by hand (plan 808.2 step 3).
"""
import sys, os, json, csv, hashlib, collections, bisect

INPUTS = {
    '06_reconstruction/sparc-objects.tsv': '7aa8214b7a0a25bf64b5b9932215566210ef8dac76b04fc206b6dfc94703ed61',
    '09_validation/reconstruction/m2-sparc-objects-20261113.json': '9b713000e93cac085e651411584935809a6a44ae1762a6dfd1909cebc5557502',
    '06_reconstruction/sparc-functions-o7.tsv': '681bf78e3c7dad61ac4f05000579698192ee533ec8b64c060ddcd6a18f094626',
    '09_validation/reconstruction/m2-sparc-functions-o7-20261113.json': 'f7d6427be0b457def4de46b1ccbc6e6e80ef45a7c51d0c168e9b8259af5df509',
    '09_validation/reconstruction/m2-sparc-functions-lit-20261113.json': '61ac080d7f6bbd6a28e984a727d0e792acfd58091e89f9ee84faa65e763d1c02',
    '09_validation/reconstruction/m2-sparc-libs-20261113.json': 'c41e7da9968d90008a2dd23ba61d06311c9008f252bde68f8534c0959a0aaef8',
    '09_validation/reconstruction/m2-sparc-text-map-20261113.json': 'be479748f6f7ed3cfea2622949e4539412b66ded64e9118365c77ae2c3e94f85',
    '09_validation/reconstruction/m2-sparc-boundaries-20261113.json': 'a57950676192db8615ae76d18f2379d964f7419831b202801180b055f73cf04c',
    '06_reconstruction/sparc-data-map.tsv': '60aa43406c44493efd179fc543f1d7ad1c68804d43ebe336113fcb20818bbe90',
}
OBJ, OBJR, FUN, FUNR, LITR, LIBR, MAPR, BNDR, DMAP = list(INPUTS)
T0, T1 = 0xf0002000, 0xf00f4a98
NOTE = '# plan 808: plan 807 function verdicts per plan 803 row (entry placement); bookkeeping, not object or function proof'
H = lambda x: int(x, 16)


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def tsv(p):
    return list(csv.DictReader((l for l in open(p) if not l.startswith('#')), delimiter='\t'))


def split_bytes(s, e, core_lo, core_hi):
    """bytes of [s, e) inside the guaranteed span [core_lo, core_hi) and outside it."""
    inside = max(0, min(e, core_hi) - max(s, core_lo))
    return inside, (e - s) - inside


def main(tsv_out, json_out):
    for p, h in INPUTS.items():
        assert sha(p) == h, p
    O = tsv(OBJ)
    rows = [r for r in O if r['row']]
    drows = [r for r in O if not r['row']]
    byid = {r['id']: r for r in rows}
    F = tsv(FUN)
    assert len(rows) == 492 and len(F) == 5117
    # contiguous function ranges cover __text
    assert H(F[0]['entry']) == T0 and H(F[-1]['end']) == T1 and all(F[k]['end'] == F[k + 1]['entry'] for k in range(len(F) - 1))
    orec = json.load(open(OBJR))
    mods = collections.defaultdict(list)
    for name, m in orec['modules'].items():
        for i in m['rows']:
            mods['sparc-%03d' % i].append(name.rsplit('/', 1)[-1])
    per = {r['id']: collections.Counter() for r in rows}
    reasons = {r['id']: collections.Counter() for r in rows}
    win = {r['id']: collections.Counter() for r in rows}
    seen = 0
    total_in = total_out = 0
    for x in F:
        rid = x['object_row']
        w = rid.startswith('window-after-')
        base = rid.replace('window-after-', '')
        assert base in byid, rid
        seen += 1
        r = byid[base]
        if w:
            win[base][x['cls'] + ':' + (x['verdict'] or '-')] += 1
            # a window entry lies in [end_lower, end_upper) of its row
            assert H(r['end_lower']) <= H(x['entry']) < H(r['end_upper']), x['entry']
            if x['verdict'] == 'confirmed':
                total_out += H(x['end']) - H(x['entry'])
            continue
        assert H(r['start_upper']) <= H(x['entry']) < H(r['end_lower']), x['entry']
        c = per[base]
        c[x['cls'] + ':' + (x['verdict'] or '-')] += 1
        c['source:' + x['entry_source']] += 1
        if x['cls'] == 'function' and x['verdict'] == 'unconfirmed':
            for why in x['reasons'].split(';'):
                reasons[base][why] += 1
        if x['verdict'] == 'confirmed':
            a, b = split_bytes(H(x['entry']), H(x['end']), H(r['start_upper']), H(r['end_lower']))
            c['confirmed_bytes'] += a + b
            c['confirmed_bytes_in_span'] += a
            c['confirmed_bytes_in_window'] += b
            c['crossing'] += 1 if b else 0
            total_in += a
            total_out += b
    assert seen == len(F)
    frec = json.load(open(FUNR))['summary']
    assert total_in + total_out == frec['confirmed_bytes']
    out = []
    for r in rows:
        c, wc = per[r['id']], win[r['id']]
        out.append(dict(id=r['id'], kind=r['kind'], key=r['key'], start_lower=r['start_lower'], start_upper=r['start_upper'],
                        end_lower=r['end_lower'], end_upper=r['end_upper'], exact=r['exact'], bytes_min=r['bytes_min'], bytes_max=r['bytes_max'],
                        rule802=r['rule802'], functions=c['function:confirmed'] + c['function:unconfirmed'], confirmed=c['function:confirmed'],
                        unconfirmed=c['function:unconfirmed'], data_names=c['data name:-'], literals=c['text literal:-'],
                        trap_table=c['trap table:unconfirmed'], confirmed_bytes=c['confirmed_bytes'], confirmed_bytes_in_span=c['confirmed_bytes_in_span'],
                        confirmed_bytes_in_window=c['confirmed_bytes_in_window'], crossing=c['crossing'],
                        window_confirmed=wc['function:confirmed'], window_unconfirmed=wc['function:unconfirmed'],
                        sources=','.join('%s:%d' % (k[7:], v) for k, v in sorted(c.items()) if k.startswith('source:')),
                        reasons=';'.join('%s:%d' % kv for kv in sorted(reasons[r['id']].items())), data_runs=r['data_runs'],
                        modules=','.join(sorted(mods.get(r['id'], [])))))
    for d in drows:
        out.append(dict(id=d['id'], kind=d['kind'], key=d['key'], data_runs=d['data_runs']))
    k = collections.Counter()
    b = collections.Counter()
    for x in out[:492]:
        k[(x['kind'], 'confirmed')] += x['confirmed']
        k[(x['kind'], 'unconfirmed')] += x['unconfirmed']
        k[(x['kind'], 'data names')] += x['data_names']
        k[(x['kind'], 'literals')] += x['literals']
        k[(x['kind'], 'trap table')] += x['trap_table']
        b[x['kind']] += x['confirmed_bytes']
    for r in rows:
        k[('window', 'confirmed')] += win[r['id']]['function:confirmed']
        k[('window', 'unconfirmed')] += win[r['id']]['function:unconfirmed']
    b['window'] = sum(H(x['end']) - H(x['entry']) for x in F if x['object_row'].startswith('window-after-') and x['verdict'] == 'confirmed')
    assert sum(b.values()) == frec['confirmed_bytes']
    allconf = [x for x in out[:492] if x['functions'] and not x['unconfirmed']]
    srcs = collections.Counter(x['entry_source'] for x in F)
    osum = orec['summary']
    mapsum = json.load(open(MAPR))['summary']
    libsum = json.load(open(LIBR))['summary']
    litrec = json.load(open(LITR))
    bnd = json.load(open(BNDR))
    unc = sum(x['unconfirmed'] for x in out[:492]) + sum(win[r['id']]['function:unconfirmed'] for r in rows)
    assert unc == frec['unconfirmed'] and sum(x['confirmed'] for x in out[:492]) + sum(win[r['id']]['function:confirmed'] for r in rows) == frec['confirmed']
    facts = dict(
        rows=len(rows), candidate_rows=osum['candidate_rows'], unassigned_rows=osum['unassigned_rows'], candidate_keys=osum['candidate_keys'],
        split_keys=osum['split_keys'], bracket_rows=len(osum['bracket_rows']), data_owner_rows=len(drows), exact_rows=osum['exact_rows'],
        exact_rows_percent=round(100 * osum['exact_rows'] / len(rows), 2), exact_bytes_percent=osum['exact_percent'],
        undecided_boundaries=osum['boundaries'] - osum['decided'], bridges=osum['bridges'], data_links=osum['data_links'],
        unassigned_sections=osum['unassigned_sections'], objc_sections=osum['objc_sections'], objc_modules=osum['objc_modules'],
        objc_modules_no_imps=osum['objc_modules_no_imps'],
        entries=len(F), entry_sources=dict(srcs), functions=frec['functions'], confirmed=frec['confirmed'], confirmed_bytes=frec['confirmed_bytes'],
        confirmed_percent=frec['confirmed_percent'], unconfirmed=frec['unconfirmed'],
        unconfirmed_in_unassigned=k[('unassigned', 'unconfirmed')], symbols=mapsum['symbols'], address_groups=mapsum['address_groups'],
        alias_groups=mapsum['alias_groups'], accepted_tables=len(bnd['tables']), rejected_tables=len(bnd['summary']['rejected_tables']),
        text_literals=litrec['summary']['text_literals'], literal_bytes=litrec['summary']['literal_bytes'],
        libs_classes=libsum['classes'], libcc_match=sorted(n for n, v in libsum['libcc_l1'].items() if v[0] == 'OBJECT_MATCH'),
        image_only_groups=libsum['image_only_front'])
    checklist = [
        dict(item='객체 후보 목록', status='채움(규칙 아래)', evidence='§803 행 %d(candidate %d·unassigned %d), 양 끝 결정 %d(행 %.2f %%·바이트 %.2f %%)' % (
            facts['rows'], facts['candidate_rows'], facts['unassigned_rows'], facts['exact_rows'], facts['exact_rows_percent'], facts['exact_bytes_percent'])),
        dict(item='객체 분할(실제 객체 단위)', status='부분', evidence='unassigned %d·split 열쇠 %d·감쌈 후보 %d 미분할, 다리 후보 %d, 미결정 경계 %d' % (
            facts['unassigned_rows'], facts['split_keys'], facts['bracket_rows'], facts['bridges'], facts['undecided_boundaries'])),
        dict(item='링크 순서', status='부분', evidence='행의 주소순은 기록된 구간의 순서; 객체 단위 입력 순서는 분할 뒤; §796 의 x86·m68k 대조는 진단'),
        dict(item='절 배정', status='부분', evidence='§800 자료 구간 이음 %s; __cstring·__bss·__common 배정 불가 %s; __OBJC %d 절·모듈 %d(IMP 없음 %d)' % (
            facts['data_links'], facts['unassigned_sections'], facts['objc_sections'], facts['objc_modules'], facts['objc_modules_no_imps'])),
        dict(item='함수 분모', status='채움(조건부)', evidence='함수 후보 %d, 범위 확인 %d(%d B, %.2f %%), 미확정 %d(unassigned %d); 이름 %d / 주소 묶음 %d(별칭 %d); 진입점 완전성·복귀 모형은 조건' % (
            facts['functions'], facts['confirmed'], facts['confirmed_bytes'], facts['confirmed_percent'], facts['unconfirmed'],
            facts['unconfirmed_in_unassigned'], facts['symbols'], facts['address_groups'], facts['alias_groups'])),
        dict(item='__text 안 점프 표·리터럴 소유', status='부분', evidence='받은 표 %d·거부 %d, 문자열 리터럴 %d(%d B), 계산된 점프 기준 4·편향 기준 2(§806 사람 분류); 소유·포인터 없는 리터럴은 열림' % (
            facts['accepted_tables'], facts['rejected_tables'], facts['text_literals'], facts['literal_bytes'])),
        dict(item='millicode 의 출처', status='부분', evidence='§801 분류 %s(CALL_NAMES 는 호출 낱말이 다름), libcc OBJECT_MATCH %s, 짝 없는 묶음 %d' % (
            facts['libs_classes'], facts['libcc_match'], facts['image_only_groups'])),
    ]
    summary = dict(facts=facts, by_kind={'%s %s' % kv: v for kv, v in sorted(k.items())}, confirmed_bytes_by_kind=dict(b),
                   rows_all_assigned_confirmed=len(allconf), rows_all_assigned_confirmed_exact=sum(1 for x in allconf if x['exact'] == '1'),
                   rows_with_unconfirmed=sum(1 for x in out[:492] if x['unconfirmed']),
                   rows_without_function=[x['id'] for x in out[:492] if not x['functions']],
                   crossing_functions=sum(x['crossing'] for x in out[:492]), crossing_bytes=total_out - sum(
                       H(x['end']) - H(x['entry']) for x in F if x['object_row'].startswith('window-after-') and x['verdict'] == 'confirmed'),
                   rows_with_window_unconfirmed=[x['id'] for x in out[:492] if x['window_unconfirmed']])
    here = os.path.dirname(os.path.abspath(__file__))
    rec = dict(plan=808, note=NOTE[2:], summary=summary, checklist=checklist, inputs=dict(INPUTS),
               tools={os.path.relpath(os.path.join(here, 'm2_sparc_closure.py')): sha(os.path.join(here, 'm2_sparc_closure.py'))})
    with open(json_out, 'w') as f:
        f.write(json.dumps(rec, indent=1, sort_keys=True, ensure_ascii=False) + '\n')
    cols = ['id', 'kind', 'key', 'start_lower', 'start_upper', 'end_lower', 'end_upper', 'exact', 'bytes_min', 'bytes_max', 'rule802',
            'functions', 'confirmed', 'unconfirmed', 'data_names', 'literals', 'trap_table', 'confirmed_bytes', 'confirmed_bytes_in_span',
            'confirmed_bytes_in_window', 'crossing', 'window_confirmed', 'window_unconfirmed', 'sources', 'reasons', 'data_runs', 'modules']
    with open(tsv_out, 'w') as f:
        f.write(NOTE + '\n')
        w = csv.DictWriter(f, fieldnames=cols, delimiter='\t', lineterminator='\n', restval='')
        w.writeheader()
        for x in out:
            w.writerow(x)
    print(json.dumps(summary, indent=1, sort_keys=True, ensure_ascii=False))
    for c_ in checklist:
        print(c_['item'], '|', c_['status'], '|', c_['evidence'])


if __name__ == '__main__':
    main(*sys.argv[1:])
