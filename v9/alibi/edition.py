"""《替她说完》。默认选读本篇，可并入《面先下》。Python 3.9+。"""
import argparse
import csv
import io
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 's-rank'))
import reader

# 这些场次给出约定、选择和兑现。其余旧场只在合篇模式显示。
BRIDGES = {
    '千花': (10, 11, 27, 37, 58),
    '倩云': (13, 38, 46, 47, 58, 62, 67, 68, 69, 70, 71, 73, 74),
    '悠米': (42, 44, 56),
    '宁欣': (28, 51, 65),
}


def scenes():
    prior = reader.parse()
    path = HERE / 'inserts.txt'
    raw = path.read_text(encoding='utf-8').splitlines()
    new = reader.parse(path, 'L')
    slots = {}
    for s in new:
        parts = raw[s['line'] - 1].split('|')
        if len(parts) != 8:
            raise ValueError('请核对插入位置 ' + str(s['line']))
        where, owner = parts[-2:]
        if owner not in BRIDGES:
            raise ValueError(owner)
        s.update(origin=where, person=owner, groups=[owner], extra=True, focus=True)
        slots.setdefault(where, []).append(s)
    result = []
    for i, s in enumerate(prior, 1):
        groups = [name for name, ids in BRIDGES.items() if i in ids]
        s.update(origin=s['id'], person='旧场', groups=groups, extra=False, focus=bool(groups))
        result += slots.pop(s['id'] + '-', [])
        result.append(s)
        result += slots.pop(s['id'] + '+', [])
    if slots:
        raise ValueError('缺少原场 ' + str(list(slots)))
    return result


def selected(s, mode):
    if mode == '合篇':
        return True
    if mode == '四线':
        return s['focus']
    return mode in s['groups']


def novel(all_scenes, mode='四线', picks=(), plain=False):
    title = '替她说完' if mode == '四线' else '替她说完　·　' + mode
    out = ['# ' + title, '《白子墨》V9　／　双视角增补篇',
           '[本篇说明](README.md)　·　[逐场目录](index.csv)　·　[另一条路](inserts.txt)　·　[面先下](../s-rank/novel.md)',
           '白子墨听得出录音里多了一口气，看得出一张票从来没被翻过。偏偏每次再想一步，他都替最信任的人找到了理由。',
           '先跟白子墨读一遍。想知道她当时在想什么，就展开每场下面的折页。' if not plain else '本次只读白子墨一侧。']
    for s, body, choice, answer, pov in reader.walk(all_scenes, picks):
        if not selected(s, mode):
            continue
        out.extend([f"## {s['day']}　{s['title']}",
                    f"*{s['date']}　{s['slot']}　·　{s['person'] if s['extra'] else '面先下'}*"])
        out += body
        if choice:
            out += ['> ' + choice['label']]
        out += answer
        if pov and not plain:
            out += ['<details><summary>' + s['aside'] + '</summary>'] + pov + ['</details>']
    return '\n\n'.join(out) + '\n'


def catalog(story):
    data = io.StringIO(newline='')
    w = csv.writer(data, lineterminator='\n')
    w.writerow('场次,线索,日号,日历日,场景实际日,时地,篇名,取材,插入位置,前置,选择,后文读取,读者折页,原稿,起行'.split(','))
    for i, s in enumerate(story):
        if not s['focus']:
            continue
        options = {c['key'] for c in s['choices']}
        later = [t['id'] for t in story[i+1:] if options & reader.uses(t)]
        order = s['origin']
        where = order[:-1] + (' 之后' if order.endswith('+') else ' 之前') if s['extra'] else '沿用'
        w.writerow([s['id'], '、'.join(s['groups']), s['day'], s['anchor'], s['date'],
                    s['slot'], s['title'], s['refs'], where, s['guard'],
                    ' / '.join(c['key'] + ' ' + c['label'] for c in s['choices']),
                    '、'.join(later), s['aside'], 'inserts.txt' if s['extra'] else '../s-rank/story.txt', s['line']])
    return '\ufeff' + data.getvalue()


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--mode', choices=['四线','合篇',*BRIDGES], default='四线')
    p.add_argument('--pick', nargs='+', default=[], help='改选一个或多个选项，如 slow seat wrist van')
    p.add_argument('--plain', action='store_true', help='隐藏读者折页')
    p.add_argument('--build', action='store_true', help='用默认选择重建本篇和目录')
    args = p.parse_args()
    story = scenes()
    if args.build:
        (HERE / 'novel.md').write_bytes(novel(story).encode('utf-8'))
        (HERE / 'index.csv').write_bytes(catalog(story).encode('utf-8'))
    else:
        try:
            print(novel(story, args.mode, args.pick, args.plain), end='')
        except ValueError as e:
            p.error(str(e))
