"""验证日历、所有可达分支、索引及关键结果。运行 python3 verify.py。"""
from collections import Counter
from reader import HERE, enabled, index, markdown, parse, table, uses, visible, walk


def check(scenes):
    cal = table('batch-01/calendar-120.csv')
    old = table('batch-01/days-493.csv')
    assert len(cal) == 120 and len(old) == 493
    refs = {r['主线ID']: r['V9'] for r in cal}
    refs.update({r["事件ID"]:r["V9游玩日"] for r in table("batch-01/events.csv")})
    refs.update({r['设计ID']:r['V9'] for r in table('batch-02/events.csv')})
    refs.update({r['事件ID']:r['游玩日'] for r in table('ktv-last-round/events.csv')})
    linked = set()
    days = [s['day'] for s in scenes]
    assert days == sorted(days) and days.count('D120') == 1
    assert {'D%03d' % i for i in (*range(56,86),2,25,32,33,43,47,114,117,118)} <= set(days)
    assert len(set(days)) == 77
    for s in scenes:
        for k in s['refs'].split('、'):
            linked.add(k)
            assert refs[k] == s['day'] or (k == 'Q4-4' and s['day'] == 'D100'), k
        if s['old'] != s['anchor']:
            assert old[int(s['old'][1:])-1]['当天或下次复核'] == s['day']
    assert {'GL%02d' % i for i in range(1,17)} <= linked
    assert [(s['old'],s['date']) for s in scenes if s['old'] != s['anchor']] == [
        ('O432','2027-04-30'), ('O438','2027-05-06'), ('O488','2027-06-25')]
    # 合并未来无法区别的状态。每条路径都检查，分支数按玩家的实际可选项计。
    keys = set()
    reached = set()
    states = Counter({frozenset():1})
    for i, s in enumerate(scenes):
        before = dict(s, post=[], pov=[], choices=[dict(c, body=[]) for c in s['choices']])
        assert uses(before) <= keys, (s['id'], uses(before)-keys)
        for c in s['choices']:
            assert c['key'] not in keys
            keys.add(c['key'])
        assert uses(s) <= keys, (s['id'], uses(s)-keys)
        future = set().union(*(uses(t) for t in scenes[i+1:]))
        following = Counter()
        seen = set()
        conditions = {g for obj in [s] + s['choices'] for field in ('body','post','pov')
                      for g, _ in obj.get(field, [])}
        for st, count in states.items():
            if not enabled(s['guard'],st):
                following[st & future] += count
                continue
            assert visible(s['body'], st), (s['id'], st)
            options = [c for c in s['choices'] if enabled(c['guard'], st)]
            assert options or not s['choices'], s['id']
            for c in options or [None]:
                out = st
                if c:
                    reached.add(c['key'])
                    out = st | {c['key']}
                    assert visible(c['body'], out), (s['id'],c['key'],st)
                if s['aside']:
                    assert visible(s['pov'],out), (s['id'],out)
                for field in [s['body'], s['post'], s['pov'], c['body'] if c else []]:
                    seen.update(g for g, _ in field if g not in seen and enabled(g,out))
                following[out & future] += count
        assert conditions == seen, (s['id'],conditions - seen)
        states = following
    assert reached == keys and len(keys) == 85
    assert list(states) == [frozenset()]
    assert index(scenes).encode() == (HERE / 'events.csv').read_bytes()
    assert markdown(scenes).encode() == (HERE / 'novel.md').read_bytes()
    print(len(set(days)), '日', len(scenes), '场', len(keys), '项全部可达')


def results(s):
    def read(*keys):
        return {sc['id']: '\n'.join(b+a) for sc,b,c,a,v in walk(s,keys)}
    worst = read()
    assert '零。' in worst['F66'] and '三比四' in worst['F69']
    assert '那间厅已经有人了' in worst['F72'] and '第五局。你蓝' in worst['F74']
    assert '我还剩四分钟' in worst['F86'] and '你信我到了' in worst['F88']
    assert '他没说再给你担保一回' in worst['F88']
    assert '三百六十元净赢，在地面' in read('walk')['F35']
    for key in ('color','stop'):
        fine = read(key,'noplay','decline')
        assert all(i not in fine for i in ('F63','F66','F68','F69','F70','F71','F74','F80','F81'))
        assert '一项没有差' in fine['F72'] and '三碗。' in fine['F88']
    assert '那间厅已经有人了' not in read('honest')['F72']
    assert '原来的缺口还在' in read('pass')['F72']
    for route in (['leave'], ['pass','honest']):
        assert '删到甜品' in read(*route)['F72']
    fast = read('check','alone')
    assert '四比一' in fast['F68'] and 'F69' not in fast and 'F70' not in fast
    assert '没弄懂' in fast['F74'] and '靠过道' in fast['F72']
    review = read('record')
    assert '划掉后两轮，四比一' in review['F69'] and 'F70' not in review
    assert 'F71' in review and '第七轮他看懂了' in review['F74']
    assert '好端端' in read('nomark')['F74']
    for key in ('fold','endcall','match'):
        assert '来，手抖' in read(key)['F86']
    for key, phrase in [('breakfast','这回换我请'), ('alarm','真睡到了十点'), ('habit','请进')]:
        assert phrase in read(key)['F87']
    for conflict in [('noplay','mark'), ('gift','color'), ('stop','stake'), ('fold','wait')]:
        try:
            read(*conflict)
        except ValueError:
            continue
        raise AssertionError(conflict)
    print('钱局、试音票、面馆、钥匙、终镜及互斥检查通过')


if __name__ == '__main__':
    scenes = parse()
    check(scenes)
    results(scenes)
