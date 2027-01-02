"""用 Python 3.9+ 连读、筛选或重走《面先下》。无外部依赖。"""
import argparse
import csv
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULTS = {'milk', 'old', 'letter'}
GAMBLE = {'004','009','035','045','049','057','062','064','066','071','085','088',
          '092','095','096','097','099','100','101','102','105','114','115','119','120'}


def table(path):
    with (HERE / '..' / path).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def parse(source=None, prefix="F"):
    source = HERE / "story.txt" if source is None else Path(source)
    cal = {row['V9']: row for row in table('batch-01/calendar-120.csv')}
    old = {row['旧日']: row for row in table('batch-01/days-493.csv')}
    scenes = []
    for ln, raw in enumerate(source.read_text(encoding='utf8').splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        tag, rest = line[0], line[1:]
        if tag == '@':
            num, slot, title, refs, who, guard = (rest + '|').split('|')[:6]
            day = 'D' + num
            own = cal[day]['旧日']
            match = re.match(r'前情 (O[0-9]{3})', slot)
            datekey = match.group(1) if match else own
            focus = (num in GAMBLE and not
                     (refs.startswith('B5-') or refs.startswith('Z4-4')))
            scene = dict(id=f'{prefix}{len(scenes)+1:02d}', day=day, old=datekey,
                         date=old[datekey]['实际日期'], anchor=own, slot=slot, title=title,
                         refs=refs, who=who, guard=guard, line=ln, focus=focus,
                         body=[], choices=[], post=[], pov=[], aside='')
            scenes.append(scene)
            bucket = scene['body']
            cond = ''
        elif tag == ':':
            key, label, guard = (rest + '|').split('|')[:3]
            choice = dict(key=key, label=label, guard=guard, body=[], fav=key in DEFAULTS)
            scene['choices'].append(choice)
            bucket = choice['body']
            cond = ''
        elif tag == '+':
            scene['aside'] = rest
            bucket = scene['pov']
            cond = ''
        elif tag == '~':
            bucket = scene['post']
            cond = ''
        elif tag == '?':
            cond = rest
        else:
            bucket.append((cond, line))
    return scenes


def enabled(expr, flags):
    def atom(term):
        return term[1:] not in flags if term.startswith('!') else term in flags
    return not expr or any(all(atom(t) for t in alt.split('&')) for alt in expr.split(','))


def conditions(s):
    yield s['guard']
    for c in s['choices']:
        yield c['guard']
        yield from (g for g, _ in c['body'])
    for key in ('body', 'post', 'pov'):
        yield from (g for g, _ in s[key])


def uses(s):
    return set(re.findall('[a-z]+', ' '.join(conditions(s))))


def visible(lines, flags):
    return [t for g, t in lines if enabled(g, flags)]


def walk(scenes, picks=()):
    flags = set()
    picks = set(picks)
    for s in scenes:
        if not enabled(s['guard'], flags):
            continue
        body = visible(s['body'], flags)
        opts = [c for c in s['choices'] if enabled(c['guard'], flags)]
        chosen = None
        answer = []
        if s['choices']:
            if not opts:
                raise ValueError(s['id'] + ' 没有可走的选项')
            named = [c for c in opts if c['key'] in picks]
            if len(named) > 1:
                raise ValueError(s['id'] + ' 同场选项冲突')
            chosen = named[0] if named else next((c for c in opts if c['fav']), opts[0])
            flags.add(chosen['key'])
            answer = visible(chosen['body'], flags)
        answer += visible(s['post'], flags)
        yield s, body, chosen, answer, visible(s['pov'], flags)
    if picks - flags:
        raise ValueError('未触发或不存在的选项 ' + ', '.join(sorted(picks - flags)))


def markdown(scenes, picks=(), day='', focus=False):
    out = ['# 面先下', '《白子墨》 · V9 · S 级增补篇',
           '[篇目与走法](README.md)　/　[全选项稿](story.txt)　/　[对照表](events.csv)',
           '沿白子墨一次次回到牌桌的路线连读。灰线旁是这一回做的选择。折页里的事，只有当时在场的人知道。']
    for s, body, c, answer, pov in walk(scenes, picks):
        if (day and day != s['day']) or (focus and not s['focus']):
            continue
        out += [f"## {s['day']}　{s['title']}", f"*{s['date']}　{s['slot']}*"] + body
        if c:
            out += ['> ' + c['label']]
        out += answer
        if pov:
            out += ['<details><summary>' + s['aside'] + '</summary>'] + pov + ['</details>']
    return '\n\n'.join(out) + '\n'


def index(scenes):
    import io
    f = io.StringIO(newline='')
    w = csv.writer(f, lineterminator='\n')
    w.writerow('分镜 游玩日 日历锚点 场景旧日 场景日期 时间地点 篇名 出场或关联 原卡或前置 所需选择 选项及条件 引用的选择 后续分镜 侧写 赌局选读 原稿行'.split())
    for i, s in enumerate(scenes):
        own = {c['key'] for c in s['choices']}
        links = [t['id'] + ' ' + t['day'] for t in scenes[i+1:] if own & uses(t)]
        labels = [c['key'] + ('[' + c['guard'] + ']' if c['guard'] else '') + ' ' + c['label']
                  for c in s['choices']]
        w.writerow([s[k] for k in ('id','day','anchor','old','date','slot','title','who','refs','guard')]
                   + [' / '.join(labels), '、'.join(sorted(uses(s)-own)), '、'.join(links),
                      s['aside'], '是' if s['focus'] else '', s['line']])
    return '\ufeff' + f.getvalue()


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('day', nargs='?', default='', help='例如 D100')
    p.add_argument('--pick', nargs='+', default=[], help='替换指定选项，其余采用连读默认值')
    p.add_argument('--focus', action='store_true', help='只显示赌局与直接前后文')
    p.add_argument('--build', action='store_true', help='按默认路线更新 novel.md 和全篇索引')
    args = p.parse_args()
    story = parse()
    if args.build:
        (HERE / 'novel.md').write_bytes(markdown(story).encode())
        (HERE / 'events.csv').write_bytes(index(story).encode())
    else:
        try:
            if args.day and args.day not in {s['day'] for s in story}:
                p.error('本增补篇没有该游玩日')
            print(markdown(story, args.pick, args.day, args.focus), end='')
        except ValueError as exc:
            p.error(str(exc))
