"""校验本篇位置、四线信息差、全部新选项组合和旧篇衔接。"""
from itertools import product
from edition import HERE, BRIDGES, scenes, reader, novel, catalog, selected


def structure(story):
    old = reader.parse()
    new = [s for s in story if s['extra']]
    assert len(new) == 20 and all(s['aside'] and s['pov'] for s in new)
    assert len({s['day'] for s in new}) == 17
    assert [s['id'] for s in story if not s['extra']] == [s['id'] for s in old]
    assert [s['day'] for s in story] == sorted(s['day'] for s in story)
    assert [s['date'] for s in story] == sorted(s['date'] for s in story)
    assert story[-1]['id'] == 'F89'
    dates = {r['旧日']:r['当天或下次复核'] for r in reader.table('batch-01/days-493.csv')}
    refs = {r['主线ID']:r['V9'] for r in reader.table('batch-01/calendar-120.csv')}
    refs.update({r['设计ID']:r['V9'] for r in reader.table('batch-02/events.csv')})
    refs.update({r['事件ID']:r['游玩日'] for r in reader.table('ktv-last-round/events.csv')})
    seen = set()
    for s in story:
        names = {c['key'] for c in s['choices']}
        assert not seen & names and len(names) == len(s['choices'])
        before = dict(s, post=[], pov=[], choices=[dict(c, body=[]) for c in s['choices']])
        assert reader.uses(before) <= seen
        seen |= names
        assert reader.uses(s) <= seen
        if s['extra']:
            assert all(refs[k]==s['day'] for k in s['refs'].split('、'))
            if s['anchor'] != s['old']:
                assert dates[s['old']] == s['day']
    assert len(seen) == 97
    for mode in ('四线', *BRIDGES):
        part = [s for s in new if selected(s, mode)]
        assert len(part) == {'四线':20,'千花':4,'倩云':6,'宁欣':5,'悠米':5}[mode]
        heads = {s['id'] for s in story if selected(s, mode)}
        for s in part:
            for t in old:
                if reader.uses(s) & {c['key'] for c in t['choices']}:
                    assert t['id'] in heads, (mode, s['id'], t['id'])
    assert novel(story).encode() == (HERE / 'novel.md').read_bytes()
    assert catalog(story).encode() == (HERE / 'index.csv').read_bytes()


def routes(story):
    def text(*args):
        return {s['id']: ('\n'.join(b + a), '\n'.join(v)) for s,b,c,a,v in reader.walk(story,args)}
    pairs = [[c['key'] for c in s['choices']] for s in story if s['extra'] and s['choices']]
    assert len(pairs) == 6 and all(len(pair)==2 for pair in pairs)
    for keys in product(*pairs):
        r = text(*keys)
        assert all(b and v for k,(b,v) in r.items() if k.startswith('L'))
        assert ('我输了。服你了' in r['L20'][0]) == ('concede' in keys)
        assert ('我熨的时候' in r['L06'][1]) == ('untie' in keys)
        assert ('两张椅子的灯' in r['L17'][1]) == ('lamp' in keys)
        assert ('我吃了馄饨，你喝了汤' in r['L17'][1]) == ('soup' in keys)
        assert ('左边耳机' in r['L18'][0]) == ('splice' in keys)
        assert ('半支' in r['L18'][1]) == ('bar' in keys)
        assert ('等哥哥自己来问' in r['L20'][1])
        assert ('我等他问的' in r['L20'][1]) == ('listen' in keys)
    for b,y,q,z in product(('slow','old'),('seat','fast'),('breath','wrist'),('full','van')):
        r = text(b,y,q,z)
        assert ('让他听听我输给别人的声音' in r['L03'][0]) == (b == 'slow')
        assert ('失望' in r['L19'][0]) == (y == 'seat')
        assert ('侧机位' in r['L07'][0]) == (q == 'wrist')
        assert ('十五' in r['L09'][0]) == (z == 'van')
    for picks in [('noplay',),('check','alone'),('check','invite'),('record','alone'),
                  ('record','invite'),('blind','mark'),('blind','nomark')]:
        r = text(*picks)
        private = r['L16'][1]
        assert ('第七把你自己也改了' in private) == ('blind' in picks)
        assert ('第五把就让我把手拿开了' in private) == ('check' in picks)
        assert ('你第二回还真听我的呀' in private) == ('record' in picks)
        assert ('F74' in r) == ('noplay' not in picks)
        assert ('F70' in r) == ('blind' in picks)
    plain = novel(story,plain=True)
    for secret in ['我等他问的，是四月', '我这头只剪了半边', '赢了一分四十七秒', '那声叮可以跟着存下来',
                   '楼之间的连廊却在六点半落锁', '是我进门时替他别上去的',
                   '我把只剩我一个人声音的那条发给了黑老师']:
        assert secret in novel(story) and secret not in plain, secret
    assert '<details>' not in plain
    print('20 场 · 64 组新增选择 · 16 种对决组合 · 7 条纸船局路径通过')


if __name__ == '__main__':
    story = scenes()
    structure(story)
    routes(story)
