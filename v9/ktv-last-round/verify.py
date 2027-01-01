"""Offline checks for the optional KTV story. Python 3.9+, no save files."""
import csv
import re
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def score(rounds, allow_changes):
    a = b = 0
    for n, (hidden, first, changed) in enumerate(rounds, start=1):
        guess = changed if n in allow_changes else first
        if guess == hidden:
            b += 1
        else:
            a += 1
        if max(a, b) == 4:
            return n, a, b
    return None


def affection(current, penalty, previously=0):
    return max(0, current - max(0, penalty - previously))


def check():
    base = HERE.parent / "batch-01"
    cal = {x["V9"]: x for x in rows(base / "calendar-120.csv")}
    refs = {x["事件ID"] for x in rows(base / "events.csv")}
    prior = {x["设计ID"]: x for x in rows(HERE.parent / "batch-02/events.csv")}
    events = rows(HERE / "events.csv")
    names = [r["事件ID"] for r in events]
    assert names == [f"GL{i:02}" for i in range(1, 17)]
    assert len({r["游玩日"] for r in events}) == 14
    stamps = []
    for i, row in enumerate(events):
        assert None not in row and all(row.values())
        day = cal[row["游玩日"]]
        assert day["实际日期"] == row["实际日期"] and day["旧日"] == row["旧日"]
        assert day["主线ID"] == row["日主线"]
        assert row["关联事件"] in refs | set(prior) | set(names[:i])
        assert row["回收编号"] in set(names[i+1:]) | {"M105"}
        stamps.append(datetime.strptime(row["实际日期"]+" "+row["时间"], "%Y-%m-%d %H:%M"))
    assert all(x < y for x, y in zip(stamps, stamps[1:]))
    assert prior["Q4-4"]["V9"] < events[12]["游玩日"] < prior["Q4-6"]["V9"]
    assert events[14]["时间"] < prior["Z4-5"]["时间"]
    assert events[15]["时间"] > prior["Q4-6"]["时间"]
    for p in HERE.glob("*.md"):
        for ref in re.findall(r"\]\(([^)]+)\)", p.read_text(encoding="utf-8")):
            f, _, anchor = ref.partition("#")
            target = HERE / f
            assert target.is_file(), ref
            if anchor:
                doc = target.read_text(encoding="utf-8")
                if re.fullmatch("L[0-9]+", anchor):
                    assert int(anchor[1:]) <= len(doc.splitlines())
                else:
                    assert ("# "+anchor.lower()+"\n" in doc.lower()
                            or ('id="'+anchor+'"') in doc), ref
    guide = (HERE / "README.md").read_text(encoding="utf-8")
    raw = re.findall(r"^\|([1-7])\|([红蓝])\|([红蓝])\|([^|]*)\|(\d) 比 (\d)\|", guide, re.M)
    assert len(raw) == 7
    rounds = []
    for i, (n, hidden, first, note, a, b) in enumerate(raw, 1):
        assert int(n) == i
        final = "蓝" if i in (5, 7) else first
        if i in (5, 7):
            assert "蓝" in note and first == "红"
        rounds.append((hidden, first, final))
        assert sum(h != g for h, _, g in rounds) == int(a) == i - int(b)
    assert score(rounds, {5, 7}) == (7, 3, 4)
    assert score(rounds, {5}) == (7, 4, 3)
    assert score(rounds, set()) == (5, 4, 1)
    assert score(rounds[:3], set()) is None
    assert affection(45, 30) == 15 and affection(0, 30) == 0
    assert affection(20, 30, 25) == 15 and affection(15, 30, 30) == 15
    print("PASS: 16 records / 14 dates / references / 7 rounds / early exit / affection floor and deduplication")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    check()
