"""《换我来说》可选第一人称插篇。Python 3.9+，从任意目录执行。"""
import argparse
import csv
import io
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'alibi'))
import edition

reader = edition.reader
CASINO = HERE.parent / 'last-table'
NAMES = {n[-2:]: n for n in ('张宁欣', '白千花', '蔡倩云', '夏悠米')}
NARRATORS = (*NAMES.values(), '尼克', '黑爹')


def scenes():
    base = edition.scenes()
    path = HERE / 'scenes.txt'
    raw = path.read_text(encoding='utf-8').splitlines()
    result = []
    for s in base:
        s.update(interlude=False, speaker='')
    # 位置写在原场之前或之后。选择跳过原场也不会吞掉同日的独立插篇。
    for day in reader.table('batch-01/calendar-120.csv'):
        same = [s for s in base if s['day'] == day['V9']]
        result.append((day['V9'], same))
    slots = {d: {} for d, _ in result}
    order = {d: [s['id'] for s in same] for d, same in result}
    for s in reader.parse(path, 'P'):
        head = raw[s['line'] - 1].split('|')
        if len(head) != 9:
            raise ValueError(str(s['line']) + ' 行的场头应有九项')
        person, speaker, at = head[6:]
        if person not in NAMES or speaker not in (NAMES[person], '尼克', '黑爹'):
            raise ValueError(s['id'] + ' 所属线或第一人称有误')
        ids = order[s['day']]
        idx = 0 if at == '前' else len(ids) if at == '后' else ids.index(at)
        s.update(interlude=True, extra=True, focus=True, groups=[person], person=person,
                 speaker=speaker, origin=at)
        slots[s['day']].setdefault(idx, []).append(s)
    story = []
    for d, same in result:
        for idx, s in enumerate(same + [None]):
            story.extend(slots[d].get(idx, []))
            if s:
                story.append(s)
    return story


def combined():
    base = scenes()
    by_id = {s['id']: s for s in base}
    path = CASINO / 'table.txt'
    raw = path.read_text(encoding='utf-8').splitlines()
    inserts = {}
    for s in reader.parse(path, 'K'):
        fields = raw[s['line']-1].split('|')
        where = fields[-1]
        if len(fields) != 7 or by_id[where]['day'] != s['day']:
            raise ValueError(s['id'] + ' 插入位置错误')
        s.update(interlude=False, speaker='', extra=True, person='终局', groups=[],
                 origin=where, casino=True)
        for c in s['choices']:
            c['fav'] = c['key'] == 'blame'
        inserts.setdefault(where, []).append(s)
    result = []
    for s in base:
        s.update(casino=False)
        result.extend(inserts.pop(s['id'], []))
        result.append(s)
    assert not inserts
    return result


def selected(s, mode):
    if s.get('casino'):
        return mode in ('合篇','终局')

    if mode in ('合篇', '白子墨'):
        return mode == '合篇' or not s['interlude']
    return s['interlude'] and mode in ('插篇', s['person'], s['speaker'])


def novel(story, mode='插篇', picks=()):
    title = '换我来说' if mode == '插篇' else '换我来说　·　' + mode
    out = ['# ' + title, '《白子墨》V9　／　第一人称插篇',
           '[阅读说明](README.md)　·　[场次与分支](index.csv)　·　[所有写法](scenes.txt)　·　[返回 V9](../README.md)']
    if mode == '终局':
        out = ['# 赌神，添茶', '《白子墨》V9　／　地下厅终局',
               '[十个班次与分线](README.md)　·　[全部走法](table.txt)　·　[返回 V9](../README.md)',
               '你是白子墨。去年第一次进地下厅，别人喊你白少，你把那一声退了回去。这次他们都记得该叫你什么了。']
    elif mode != '白子墨':
        out.append('每一篇开头署名的人，就是这一篇里的“我”。标有“前情”的故事发生在上次与这次见面之间。')
    for s, body, c, answer, pov in reader.walk(story, picks):
        if not selected(s, mode):
            continue
        desc = s['speaker'] if s['interlude'] else '替她说完' if s['extra'] else '面先下'
        if s.get('casino'):
            desc = '赌神，添茶' if mode == '合篇' else s['id']
        if s['interlude'] and s['speaker'] != NAMES[s['person']]:
            desc += '　·　' + s['person'] + '线'
        out += [f"## {s['day']}　{s['title']}", f"**{desc}**　／　{s['date']}　{s['slot']}"]
        out.extend(body)
        if c:
            out.append('> ' + c['label'])
        out.extend(answer)
        if pov and mode in ('合篇', '终局'):
            out += ['<details><summary>' + s['aside'] + '</summary>'] + pov + ['</details>']
    return '\n\n'.join(out) + '\n'


def sheet(rows):
    f = io.StringIO(newline='')
    csv.writer(f, lineterminator='\n').writerows(rows)
    return '\ufeff' + f.getvalue()


def cards():
    return {k: {row['V9'] for row in reader.table('batch-02/events.csv') if row['人物'] == name}
            for k, name in NAMES.items()}


def catalog(story):
    positions = cards()
    rows = [['场次','个人线','讲述人','游玩日','当日旧号','实景旧号','实际日期','时地','篇名',
             '当日原有个人卡','人物与关联','关联事件','时序','选项来源','原稿起行']]
    sources = {}
    for s in story:
        sources.update({c['key']: s['id'] for c in s['choices']})
        if not s['interlude']:
            continue
        person, d = s['person'], s['day']
        pos = {'前':'当日旧场之前', '后':'当日旧场之后'}.get(s['origin'], s['origin']+' 之前')
        if not any(t['day'] == d and not t['interlude'] for t in story):
            pos = '当日独立插篇'
        opts = '、'.join(sources[k]+' '+k for k in sorted(reader.uses(s)))
        rows.append([s['id'], NAMES[person], s['speaker'], d, s['anchor'], s['old'], s['date'],
                     s['slot'], s['title'], '有' if d in positions[person] else '无',
                     s['who'], s['refs'], pos, opts, s['line']])
    return sheet(rows)


def longest(days):
    # 将 D001 之前和 D120 之后视作边界。多个事件排在同一天只算一个日期。
    all_days = [0] + sorted(int(x[1:]) for x in set(days)) + [121]
    spans = [(b-a-1, f'D{a+1:03d}–D{b-1:03d}') for a,b in zip(all_days, all_days[1:]) if b-a > 1]
    gap = max((n for n, _ in spans), default=0)
    return gap, '、'.join(s for n,s in spans if n == gap)


def audit(story):
    rows = [['人物','原卡占日','原最长空档','原区间','新增场数','补到无卡日','同日增写',
             '合计占日','合计最长空档','合计区间','无卡日新增','同日增写日号']]
    for k, old in cards().items():
        part = [s['day'] for s in story if s['interlude'] and s['person'] == k]
        new = set(part)
        rows.append([NAMES[k],len(old),*longest(old),len(part),len(new-old),len(old & new),
                     len(old | new),*longest(old | new),'、'.join(sorted(new-old)),'、'.join(sorted(new & old))])
    return sheet(rows)


def shifts():
    days = {d['旧日']:d for d in reader.table('batch-01/days-493.csv')}
    rows = [['班次','旧日','日期','星期','承接日','抵扣前','抵扣','抵扣后','场次','当班内容']]
    balance = 1200
    for i,(old, scene, note) in enumerate([
        ('O482','K07','满杯添茶'), ('O483','K08 回顾','签下第二笔'),
        ('O484','K08','退回隔桌多付的零钱'), ('O485','K09 回顾','跑错两趟'),
        ('O486','K09 回顾','记下每桌习惯'), ('O487','K09','发现点名订桌'),
        ('O489','K10','接住昨天的选择'), ('O491','K11','黑老师在门边等车'),
        ('O492','K12','拒绝拿钱看牌'), ('O493','K13','傍晚交清，最后一次添茶')
    ], 1):
        d = days[old]
        rows.append([i,old,d['实际日期'],d['星期'],d['当天或下次复核'],balance,120,balance-120,scene,note])
        balance -= 120
    return sheet(rows)


def files(story):
    return {'novel.md':novel(story), 'index.csv':catalog(story), 'gaps.csv':audit(story),
            '../last-table/novel.md':novel(story,'终局'), '../last-table/shifts.csv':shifts()}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--mode', choices=['插篇', '合篇', '白子墨', '终局', *NAMES, *NARRATORS], default='插篇')
    p.add_argument('--pick', nargs='+', default=[], help='沿用原稿选项，例如 slow seat wrist van')
    p.add_argument('--build', action='store_true', help='重建两篇默认稿和三份表格')
    args = p.parse_args()
    story = combined()
    if args.build:
        for name, content in files(story).items():
            (HERE / name).write_bytes(content.encode('utf-8'))
    else:
        try:
            print(novel(story, args.mode, args.pick), end='')
        except ValueError as exc:
            p.error(str(exc))
