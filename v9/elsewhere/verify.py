"""检查日期、角色分线、旧选项和赌场终局。与正文共用同一套解析规则。"""
import csv
import io
from collections import Counter
from itertools import product
from voices import HERE, NAMES, reader, edition, combined, novel, files, selected, shifts, audit


def check_structure(story):
    base = edition.scenes()
    assert [s['id'] for s in story if not (s['casino'] or s['interlude'])] == [s['id'] for s in base]
    assert len(story) == len({s['id'] for s in story}) == 178
    for field in ['day','date','old']:
        seq = [s[field] for s in story]
        assert sorted(seq) == seq, field
    assert story[-1]['id'] == 'F89'
    v9 = reader.table('batch-01/calendar-120.csv')
    lengths = {d['旧日']:d['当天或下次复核'] for d in reader.table('batch-01/days-493.csv')}
    assert len(v9) == 120 and len(lengths) == 493
    codes = {d['主线ID'] for d in v9}
    codes |= {d['设计ID'] for d in reader.table('batch-02/events.csv')}
    codes |= {d['事件ID'] for d in reader.table('ktv-last-round/events.csv')}
    parts = [s for s in story if s['interlude']]
    assert len(parts)==56 and len({s['day'] for s in parts})==54
    assert sum(s['old']!=s['anchor'] for s in parts)==7
    assert Counter(s['person'] for s in parts)=={n:14 for n in NAMES}
    assert Counter(s['speaker'] for s in parts)==dict(白千花=10,夏悠米=11,张宁欣=10,蔡倩云=9,尼克=10,黑爹=6)
    assert all(not (s['choices'] or s['guard'] or s['pov']) for s in parts)
    assert len([s for s in parts if reader.uses(s)])==17
    assert sum(s['casino'] for s in story)==13
    seen = set()
    for s in story:
        assert lengths[s['old']] == s['day']
        if s['casino'] or s['interlude']:
            assert set(s['refs'].split('、')) <= codes, s['id']
        assert reader.uses(dict(s,choices=[],pov=[],post=[])) <= seen, s['id']
        keys = {c['key'] for c in s['choices']}
        assert len(keys) == len(s['choices']) and not keys & seen
        seen |= keys
        assert reader.uses(s) <= seen, s['id']
    assert len(seen)==105
    rows = list(csv.reader(io.StringIO(audit(story))))[1:]
    assert [(int(r[2]),int(r[8])) for r in rows]==[(10,6),(12,6),(19,5),(10,6)]
    assert sum(int(r[5]) for r in rows)==46
    rows = list(csv.reader(io.StringIO(shifts())))[1:]
    assert [int(r[1][1:]) for r in rows] == [482,483,484,485,486,487,489,491,492,493]
    for i, r in enumerate(rows):
        assert (int(r[5]), int(r[6]),int(r[7]))==(1200-i*120,120,1080-i*120)
    for name, data in files(story).items():
        assert data.encode('utf-8')==(HERE/name).read_bytes(), name
    assert all(not selected(s,'白子墨') for s in parts)
    assert '一只空袋子' not in novel(story,'白子墨')
    assert '我没给他看的那一张' not in novel(story,'插篇')
    for mode in (*NAMES,'尼克','黑爹'):
        assert novel(story,mode).count('## ') == {'尼克':10,'黑爹':6}.get(mode,14)


def check_routes(story):
    base = edition.scenes()
    covered=set()
    def run(keys):
        out={}
        old=[]
        for s,b,c,a,v in reader.walk(story,keys):
            text='\n'.join(b+a+v)
            out[s['id']]=text
            if s['interlude']:
                assert '我' in text and len(text)>170
                covered.update((s['id'],t) for t in b)
            if not (s['casino'] or s['interlude']):
                old.append((s['id'],b,c,a,v))
        assert len([k for k in out if k.startswith('P')])==56
        return out,old
    for picks in ([],['cheer','team','late','name','bonus','slow','blank','wrist','soup',
                      'full','tram','private','record','fast','quiet','alarm','match'],
                  ['call','breath','noplay','habit','decline','stop'],['check','seat','van']):
        r,old=run(picks)
        assert old==[(s['id'],b,c,a,v) for s,b,c,a,v in reader.walk(base,picks)]
    expected={(s['id'],t) for s in story if s['interlude'] for g,t in s['body']}
    assert not expected-covered, sorted(expected-covered)[:2]
    finals=[['refuse']]+[['keepred',end] for end in ['cup','nameplate']]
    finals += [['switchcard',why,end] for why,end in product(['blame','ownup'],['cup','nameplate'])]
    tested=0
    for pre,day,branch in product(['blind','check','record','noplay'],
                                  [['friday','wait'],['friday','match'],['endcall'],['fold'],['decline']],finals):
        r,_=run([pre,*day,*branch])
        assert list(r)[-1]=='F89'
        assert {'blind':'我叫她那么干','record':'第七局他要看第五局','noplay':'头一局都没玩成','check':'第五局就把你逮住'}[pre] in r['P44']
        assert ('K05' in r)==('switchcard' in branch)
        assert ('K13' in r)==('refuse' not in branch)
        if 'refuse' in branch:
            assert [k for k in r if k.startswith('K')]==['K01']
        else:
            assert ('昨天你放了小满桥' in r['K10'])==('wait' in day)
            assert ('昨天你选了去小满桥' in r['K10'])==('wait' not in day)
            assert ('半块铜牌' in r['K13'])==('switchcard' in branch)
            assert '一千二百，已清' in r['K13']
            assert '添茶' in r['K07']
            assert ('三杯' in r['K13'])==('cup' in branch)
            if 'K05' in r:
                assert ('我想让陈雅琳认下来' in r['K05'])==('blame' in branch)
                assert '神字底下' in r['K04']
            else:
                assert 'K04' not in r and '牌的事，我现在不敢' not in r['K08']
        tested+=1
    print(f'通过 · 56 篇第一视角的全部条件段 · {tested} 组终局路径 · 10 次还款 · 原稿顺序及文本')


if __name__ == '__main__':
    story=combined()
    check_structure(story)
    check_routes(story)
