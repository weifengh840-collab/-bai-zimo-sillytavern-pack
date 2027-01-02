"""核对日历、场次、折页、各组选择的后效和旧四篇的走法。"""
import csv
import io
from collections import Counter
from itertools import product
from tomorrow import HERE, combined, voices, reader, novel, outputs, index


def structure(book):
    base = voices.combined()
    assert [s for s in book if not s.get('tomorrow')] == base
    assert len({s['id'] for s in book}) == len(book) == 202
    dates = reader.table('batch-01/days-493.csv')
    days = reader.table('batch-01/calendar-120.csv')
    assert (len(days),len(dates)) == (120,493)
    match = {r['旧日']:(r['当天或下次复核'], r['实际日期']) for r in dates}
    refs = {r['主线ID'] for r in days} | {r['设计ID'] for r in reader.table('batch-02/events.csv')}
    refs.update(r['事件ID'] for r in reader.table('ktv-last-round/events.csv'))
    for k in ('old', 'day', 'date'):
        order = [s[k] for s in book]
        assert order == sorted(order), k
    items = [s for s in book if s.get('tomorrow')]
    assert Counter(s['person'] for s in items) == dict(宁欣=5,倩云=5,千花=4,悠米=6,赌桌=3,子墨=1)
    assert len(items) == 24 and sum(bool(s['aside']) for s in items) == 11
    assert sum(bool(s['choices']) for s in items) == 8
    assert len(list(csv.reader(io.StringIO(index(book))))) == 25
    assert [s['id'] for s in book[-3:]] == ['T24','K13','F89']
    seen = set()
    for i,s in enumerate(book):
        assert match[s['old']] == (s['day'],s['date']), s['id']
        keys = {c['key'] for c in s['choices']}
        assert len(keys) == len(s['choices']) and not keys & seen
        assert reader.uses(dict(s,choices=[],post=[],pov=[])) <= seen
        if s.get('tomorrow'):
            assert set(s['refs'].split('、')) <= refs
            assert bool(s['pov']) == bool(s['aside'])
            assert all(any(k in reader.uses(t) for t in book[i+1:]) for k in keys)
        seen.update(keys)
        assert reader.uses(s) <= seen
    assert len(seen) == 121
    assert '<details>' not in novel(book, private=False)
    for name, contents in outputs(book).items():
        assert (HERE/name).read_bytes() == contents.encode('utf-8'), name
    return base,items


def routes(book, base, items):
    newkeys = {c['key'] for s in items for c in s['choices']}
    wanted = {(s['id'],t) for s in items for lines in
              (s['body'],s['post'],s['pov'],*[c['body'] for c in s['choices']]) for g,t in lines}
    seen = set()
    def check(picks, compare=False):
        new, old = {}, []
        for s,b,c,a,v in reader.walk(book,picks):
            if s.get('tomorrow'):
                new[s['id']] = '\n'.join(b+a+v)
                seen.update((s['id'], t) for t in b+a+v)
                assert bool(v) == bool(s['aside'])
            else:
                old.append((s,b,c,a,v))
        if compare:
            assert old == list(reader.walk(base,set(picks)-newkeys))
        assert len(new) == 24 and old[-1][0]['id']=='F89'
        assert '这一枚' in new['T04'] and '买家已付款' in new['T14']
        assert '以前我想让你给我戴呀' in new['T15'] and '齐了' in new['T17']
        assert '以后晚上我都不来送了' in new['T20']
        assert '那儿有两枚戒指' in new['T24']
        return new
    choices = [[c['key'] for c in s['choices']] for s in items if s['choices']]
    total = 0
    for picks in product(*choices):
        text = check(picks)
        assert ('自己这杯多一点' in text['T19']) == ('extra' in picks)
        assert ('八十岁那年拆' in text['T23']) == ('eighty' in picks)
        assert ('明年还可以抱' in text['T24']) == ('ear' in picks)
        assert ('主人瘦了六斤' in text['T22']) == ('kettle' in picks)
        total += 1
    cases = [(),('refuse',),('keepred',),('switchcard','ownup'),('switchcard','blame')]
    other = ('request','late','stop','doze','time','stay','quiet','match','ear','eighty','redbean')
    for end, earlier in product(cases, ((),other)):
        text = check((*end,*earlier),True)
        assert ('换掉自己手里那一张' in text['T24']) == (not end or 'switchcard' in end)
        assert ('你去过，没签' in text['T24']) == ('refuse' in end)
        assert ('二比三' in text['T24']) == ('keepred' in end)
    assert not wanted-seen, sorted(wanted-seen)[:5]
    print(f'通过 · 24 场 · 11 则折页 · {total} 组新选择 · 10 组跨篇比对 · 全部新条件段 · 120 日与 493 天日历')


if __name__ == '__main__':
    story = combined()
    routes(story, *structure(story))
