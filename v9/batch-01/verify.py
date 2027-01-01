"""Run with Python 3.9+ in a checkout of the batch branch. Read-only and offline."""
import csv
from collections import Counter
from datetime import date, timedelta
import hashlib
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def table(name):
    with (HERE / (name + '.csv')).open(encoding='utf-8-sig', newline='') as fp:
        rows = list(csv.DictReader(fp))
    assert rows and all(None not in row and None not in row.values() for row in rows), name
    return rows


def check():
    days, played, events, lookup, sources = map(
        table, ('days-493', 'calendar-120', 'events', 'lookup', 'sources'))
    assert (len(days), len(played), len(events)) == (493, 120, 430)
    old = {d['旧日']: d for d in days}
    by_id = {e['事件ID']: e for e in events}
    assert len(by_id) == len(events)
    assert sum(bool(d['日章出处']) for d in days) == 326
    assert [d['旧日'] for d in days if '｜' in d['日章出处']] == ['O281']
    assert [i['旧日'] for i in played] == [d['旧日'] for d in days if d['V9同日']]
    assert list(Counter(d['阶段'] for d in played).values()) == [25, 30, 30, 20, 15]
    assert sum(int(d['间隔天数']) for d in played) == 373
    assert sum(int(d['旧日'][1:]) <= 326 for d in played) == 93
    assert sum(bool(d['旧长线提示出处']) for d in days) == 45
    last = 0
    for i, d in enumerate(played, 1):
        k = int(d['旧日'][1:])
        assert k > last and int(d['间隔天数']) == k - last - 1
        assert d['V9'] == f'D{i:03}' and d['主线ID'] == f'M{i:03}'
        ev = by_id[d['主线ID']]
        assert ev['类型'] == '日主线' and ev['旧日'] == d['旧日']
        assert ev['事件名或目标'] == d['推进目标']
        assert ev['V9游玩日'] == d['V9'] == old[d['旧日']]['V9同日']
        assert d['实际日期'] == old[d['旧日']]['实际日期']
        for j in range(last, k):
            assert days[j]['当天或下次复核'] == d['V9']
        last = k
    assert last == 493
    for i, d in enumerate(days, 1):
        assert d['旧日'] == f'O{i:03}'
        day = date(2026, 2, 22) + timedelta(days=i)
        assert str(day) == d['实际日期'] and d['星期'] == '周' + '一二三四五六日'[day.weekday()]
        assert bool(d['日章出处']) == (i <= 326)
        assert d['NPC周线'] in by_id and d['旧NPC动作仅对照']
        for k in filter(None, d['事件表ID'].split('、')):
            assert by_id[k]['旧日'] == d['旧日']
    for e in events:
        if e['旧日']:
            d = old[e['旧日']]
            assert d['实际日期'] == e['故事参考日']
            assert e['V9游玩日'] == (d['V9同日'] or '间隔')
            if e['类型'] != 'NPC周线':
                assert e['事件ID'] in d['事件表ID'].split('、')
        else:
            assert e['V9游玩日'] == '待定' and not e['故事参考日']
        assert all(e[k] for k in ('材料状态','原文件与行','前置与触发','缺席拒绝与分歧','知情上限及来源','后续编号或回收条件'))
        for code in re.findall(r'\b[OM]\d{3}\b', e['后续编号或回收条件']):
            assert code in old or code in by_id
    kinds = Counter(e['类型'] for e in events)
    assert [kinds[k] for k in ('日主线','NPC周线','四线参考','配角参考','探索候选')] == [120,71,124,29,44]
    assert sum(e['备注'].startswith('第四批第') for e in events) == 8
    assert len({r['源编号'] for r in lookup}) == len(lookup) == 1267
    assert sum(r['分类'] == '§244衍生候选' for r in lookup) == 880
    assert all(r['旧日或父项'] in by_id for r in lookup if r['分类'] == '§244衍生候选')
    assert {r['源编号'] for r in lookup if r['分类'] == '幕间或续场'} == {
        k for d in days for k in d['旧镜头ID'].split('、') if k}
    for key, val in {'D01-NICK-01':'O001','B05':'O049','M051':'O114','Q28':'O298',
                     'M104':'O372','M105':'O379','M110':'O386','M120':'O493',
                     'POOL-CASE':'','AFTER-WEDDING':'','TMX-M03':''}.items():
        assert by_id[key]['旧日'] == val
    assert '腰椎横突骨折' in by_id['M051']['前置与触发']
    assert '左踝' not in by_id['M051']['影响或核对项']
    assert all(old[f'O{k:03}']['V9同日'] for k in range(22, 29))
    assert by_id['Z41']['同场或互斥组'] == 'M109'
    assert old['O385']['旧镜头ID'] == 'N17、N18、N19、N20'
    # Check sources against the pinned base, including both November 30 chapters.
    limits = {}
    for s in sources:
        f = s['文件']
        assert f.startswith('script-pack/') or f == 'README.md'
        b = (ROOT / f).read_bytes()
        h = hashlib.sha1(b'blob ' + str(len(b)).encode() + b'\0' + b).hexdigest()
        assert s['Git_blob_SHA'] == h, ('Source changed since batch 01', f)
        limits[f] = len(b.decode('utf-8').splitlines())
        assert limits[f] == int(s['总行数'])
    assert len(limits) == 288
    paths = [f for f in limits if f.startswith('script-pack/supplement/')]
    assert len(paths) == 24
    assert '限中后期' in by_id['GMY-GYM']['前置与触发']
    assert by_id['SM-L04']['后续编号或回收条件'] == 'SM-L05-PRE'
    for code, count in [('SM-L04', 8670), ('SM-L05-PRE', 1995)]:
        assert by_id[code]['V9游玩日'] == '待定'
        fname = by_id[code]['原文件与行'].split('#L')[0]
        assert len((ROOT / fname).read_text(encoding='utf-8').rstrip('\n')) == count
    assert all(any(p+'#L' in e['原文件与行'] for e in events) for p in paths)
    for group, cols in ((days,['旧日表出处','日章出处','旧长线提示出处']),
                        (played,['日章定位','日表定位']), (events,['原文件与行']), (lookup,['来源'])):
        for x in group:
            for col in cols:
                for ptr in filter(None, x[col].split('｜')):
                    path, n = ptr.rsplit('#L', 1)
                    assert 1 <= int(n) <= limits[path], ptr
    for file in HERE.glob('*.md'):
        for url in re.findall(r'\]\(([^)]+)\)', file.read_text(encoding='utf-8')):
            if url.startswith('https://'):
                if '/script-pack/' in url:
                    f, n = url.split('/script-pack/')[1].rsplit('#L',1)
                    assert 1 <= int(n) <= limits['script-pack/'+f], url
            else:
                assert (HERE / url.split('#')[0]).exists(), url
    print('PASS | 493 dates | 326 chapter days | 120 playable | 430 index rows | 288 sources | 24 supplements')


if __name__ == '__main__':
    check()
