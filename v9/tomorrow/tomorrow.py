"""《明晚照旧》合篇、人物选读与静态正文。Python 3.9+，无第三方依赖。"""
import argparse
import csv
import io
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'elsewhere'))
import voices

reader = voices.reader
GROUPS = ('宁欣', '倩云', '千花', '悠米', '赌桌', '子墨')
TITLE = '明晚照旧'
MODES = (TITLE, '合篇', *GROUPS)
PARTS = {'T01': '一　到门口再说', 'T06': '二　先替我收着',
         'T12': '三　单件拍卖', 'T18': '四　楼梯上的灯', 'T21': '五　那天是哪天'}


def combined():
    base = voices.combined()
    dates = [row['V9'] for row in reader.table('batch-01/calendar-120.csv')]
    days = {key: [] for key in dates}
    for s in base:
        days[s['day']].append(s)
    path = HERE / 'scenes.txt'
    raw = path.read_text(encoding='utf-8').splitlines()
    slots = {}
    for s in reader.parse(path, 'T'):
        head = raw[s['line'] - 1].split('|')
        if len(head) != 8 or head[6] not in GROUPS:
            raise ValueError(f"请核对第 {s['line']} 行的场头与人物线")
        group, at = head[6:]
        day = s['day']
        order = [t['id'] for t in days[day]]
        index = 0 if at == '前' else len(order) if at == '后' else order.index(at)
        s.update(tomorrow=True, interlude=False, casino=False, extra=True, speaker='',
                 groups=[group], person=group, focus=group=='赌桌', origin=at)
        slots.setdefault((day, index), []).append(s)
    # 先排入原场，再由 walk 判定分支。拒绝入局也可以读到同日的家庭片段。
    story = []
    for day, same in days.items():
        for index in range(len(same) + 1):
            story.extend(slots.pop((day, index), []))
            if index < len(same):
                story.append(same[index])
    assert not slots
    return story


def select(s, mode):
    return mode == '合篇' or (s.get('tomorrow') and mode in (TITLE, s['person']))


def novel(story, mode=TITLE, picks=(), private=True):
    title = TITLE if mode == TITLE else TITLE + '　·　' + mode
    out = ['# ' + title, '《白子墨》V9　／　' + ('四条旧约与地下厅终局' if mode == TITLE else mode),
           '[阅读说明](README.md)　·　[场次与选择](index.csv)　·　[全部分支](scenes.txt)　·　[返回 V9](../README.md)']
    if mode == TITLE:
        out.append('你是白子墨。故事从尼克搬进白家的那个晚上开始。折页里的“我”只把话讲给读者听。')
    for s, body, c, answer, pov in reader.walk(story, picks):
        if not select(s, mode):
            continue
        if mode == TITLE and s['id'] in PARTS:
            out.append('## ' + PARTS[s['id']])
        head = '### ' if mode == TITLE else '## '
        voice = s['speaker'] + ' · ' if s['interlude'] else ''
        slot = s['slot'].split(' · ', 1)[-1] if s['slot'].startswith('前情 ') else s['slot']
        if s['old'] != s['anchor']:
            _, mo, day = s['date'].split('-')
            slot = slot.removeprefix(f'{int(mo)} 月 {int(day)} 日').lstrip('， ')
        out += [head + voice + s['title'], f"*{s['date']}　{slot}*"] + body
        if c:
            out.append('> ' + c['label'])
        out += answer
        if private and pov:
            out += ['<details><summary>' + s['aside'] + '</summary>', *pov, '</details>']
    return '\n\n'.join(out) + '\n'


def index(story):
    f = io.StringIO(newline='')
    w = csv.writer(f, lineterminator='\n')
    w.writerow('场号 人物线 游玩日 旧日 实际日期 时间地点 标题 出场或关联 对照卡 同日位置 依赖选择 本场选择 后文回应 折页 原稿行'.split())
    for i, s in enumerate(story):
        if not s.get('tomorrow'):
            continue
        own = {c['key'] for c in s['choices']}
        later = [t['id'] for t in story[i+1:] if reader.uses(t) & own]
        labels = [c['key'] + ' ' + c['label'] for c in s['choices']]
        pos = s['origin']
        w.writerow([s[k] for k in ('id','person','day','old','date','slot','title','who','refs')]
                   + [pos if pos in ('前','后') else pos + ' 前', '、'.join(sorted(reader.uses(s)-own)),
                      ' / '.join(labels),'、'.join(later),s['aside'],s['line']])
    return '\ufeff' + f.getvalue()


def outputs(story):
    return {'novel.md': novel(story), 'index.csv': index(story)}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode', choices=MODES, default=TITLE)
    parser.add_argument('--pick', nargs='*', default=[], help='用空格分隔选项键')
    parser.add_argument('--no-asides', action='store_true', help='不输出全部折页，合篇仍含署名独立插篇')
    parser.add_argument('--build', action='store_true', help='重建默认正文与场次表')
    args = parser.parse_args()
    all_scenes = combined()
    if args.build:
        if args.pick or args.mode != TITLE or args.no_asides:
            parser.error('--build 仅生成默认版本')
        for filename, text in outputs(all_scenes).items():
            (HERE / filename).write_bytes(text.encode('utf-8'))
    else:
        try:
            print(novel(all_scenes, args.mode, args.pick, not args.no_asides), end='')
        except ValueError as e:
            parser.error(str(e))
