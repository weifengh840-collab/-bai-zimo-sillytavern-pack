"""Read-only cross-check of V9 batch 02. Run without -O, using Python 3.9+."""
import csv
from collections import Counter
from datetime import date, datetime
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "batch-01"
ROOT = HERE.parents[1]
NAMES = dict(B="白千花", Q="蔡倩云", Y="夏悠米", Z="张宁欣")
PAGES = dict(B="BQH", Q="CQY", Y="XYM", Z="ZNX")


def read(folder, name):
    with (folder / (name + ".csv")).open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    assert rows and all(None not in x and all(x.values()) for x in rows) if folder == HERE else rows
    return rows


def phase(d):
    return 1 + sum(int(d[1:]) > k for k in (25, 55, 85, 105))


def stamp(r):
    return datetime.strptime(r["实际日期"] + " " + r["时间"], "%Y-%m-%d %H:%M")


def check():
    cal = {d["V9"]: d for d in read(BASE, "calendar-120")}
    old = {d["旧日"]: d for d in read(BASE, "days-493")}
    catalog = {e["事件ID"]: e for e in read(BASE, "events")}
    audit, work = read(HERE, "audit"), read(HERE, "events")
    assert len(cal) == 120 and len(old) == 493 and len(catalog) == 430
    ids = {r["设计ID"]: r for r in work}
    assert len(ids) == len(work) == 126 and len({r["标题"] for r in work}) == 126
    assert len({r["V9"] for r in work}) == 101
    assert work == sorted(work, key=stamp)
    assert len(audit) == 124
    assert {a["原编号"] for a in audit} == {k for k in catalog if catalog[k]["类型"] == "四线参考"}
    material, missing, used, occupies = Counter(), Counter(), Counter(), set()
    for a in audit:
        k = a["原编号"]
        e = catalog[k]
        o = old[a["原日"]]
        assert e["旧日"] == a["原日"] and a["日期"] == o["实际日期"]
        assert a["出处"] == e["原文件与行"] and a["材料状态"] == e["材料状态"]
        assert a["原日或下次复核"] == o["当天或下次复核"]
        assert int(a["阶段号"]) == phase(a["原日或下次复核"]) and a["人物"] == NAMES[k[0]]
        typ = "仅纲" if e["材料状态"].startswith("仅") else ("同日" if o["V9同日"] else "间隔")
        assert (typ == "同日") == (a["同日可查底本"] == "是")
        material[typ] += 1
        if typ == "同日":
            used[k[0]+a["阶段号"]] += 1
        full = {t for t in a["本批主取材"].split("、") if t != "未单列"}
        assert full == {i for i, r in ids.items() if r["取材ID"] == k}
    assert material == {"同日": 69, "间隔": 24, "仅纲": 31}
    count = Counter(k[:2] for k in ids)
    for h in NAMES:
        for j in "12345":
            cell = h + j
            missing[cell] = max(0, 5-used[cell])
            assert count[cell] >= 5
            assert {k for k in ids if k.startswith(cell)} == {f"{cell}-{i+1}" for i in range(count[cell])}
        page = (HERE / (PAGES[h] + ".md")).read_text(encoding="utf-8")
        assert re.findall(r"^### (\S+)$", page, re.M) == [k for k in ids if k[0] == h]
        for k, r in ids.items():
            if k[0] == h:
                part = page.split("### "+k+"\n", 1)[1].split("\n### ", 1)[0]
                for f in ("标题", "V9", "实际日期", "时间", "参与与关联", "地点", "取材ID", "触发与前置",
                          "表面结果", "实际选择与影响", "知情与来源", "拒绝或分歧", "回收内容"):
                    assert r[f] in part, (k, f)
    assert sum(missing.values()) == 42 and sum(bool(x) for x in missing.values()) == 15
    for k, r in ids.items():
        d = cal[r["V9"]]
        assert r["人物"] == NAMES[k[0]] and int(k[1]) == phase(r["V9"]) == int(r["阶段号"])
        assert all(r[f] == d[f] for f in ("实际日期", "旧日", "星期", "阶段"))
        assert d["主线ID"] == r["共享日主线"]
        e = catalog[r["取材ID"]]
        assert e["原文件与行"] == r["原文件与行"] and e["材料状态"] == r["参考状态"]
        for other in re.findall("另见([A-Z0-9-]+)", r["取用"]):
            assert other in catalog
        assert r["时段"] == ("早" if stamp(r).hour < 12 else "中" if stamp(r).hour < 18 else "晚")
        for actor in r["参与与关联"].split("、"):
            key = (stamp(r), actor)
            assert key not in occupies
            occupies.add(key)
        dest = r["回收ID"]
        assert dest == "终" or (dest in ids and stamp(ids[dest]) > stamp(r)), k
    assert sum(r["回收ID"] == "终" for r in work) == 4
    gates = [
        ("B2-4 B2-6 B2-7 B4-1", [30, 32, 34, 86], 236),
        ("Q2-3 Q3-1 Q4-4 Q4-6", [42, 56, 96, 102], 283),
        ("Y3-5 Y4-2 Y5-1 Y5-4", [74, 89, 112, 116], 221),
        ("Z2-3 Z2-6 Z5-2 Z5-4", [39, 48, 107, 109], 307)]
    for labels, numbers, days in gates:
        seq = [ids[k] for k in labels.split()]
        assert [int(r["V9"][1:]) for r in seq] == numbers
        assert (date.fromisoformat(seq[-1]["实际日期"]) - date.fromisoformat(seq[0]["实际日期"])).days == days
    for f in HERE.glob("*.md"):
        page = f.read_text(encoding="utf-8")
        for label in re.findall(r"(?<![A-Za-z0-9])([BYQZ][1-5]-[0-9]+)", page):
            assert label in ids, (f.name, label)
        for ref in re.findall(r"\]\(([^)]+)\)", page):
            if "://" in ref:
                continue
            path, _, anchor = ref.partition("#")
            dest = (HERE / path).resolve()
            assert dest.is_file() and ROOT in dest.parents, ref
            if anchor:
                text = dest.read_text(encoding="utf-8")
                if anchor.startswith("L"):
                    assert 0 < int(anchor[1:]) <= len(text.splitlines())
                else:
                    assert "### " + anchor.upper() + "\n" in text, ref
    assert len(re.findall(r"^\|[BQYZ]-[AB] ", (HERE / "clues.md").read_text(encoding="utf-8"), re.M)) == 8
    assert sum(r["类型"] == "固定窗口" for r in work) == 14
    check_games(ids)
    print("OK · 124 source rows / 126 designs / 20 cells / 16 gates / 122 callbacks / 4 games / 8 clues")


def check_games(ids):
    doc = (HERE / "games.md").read_text(encoding="utf-8")
    for key in ("B3-3", "Y3-6", "Q3-6", "Z3-5"):
        assert ids[key]["阶段号"] == "3" and "## "+key in doc
        assert ids[ids[key]["回收ID"]]["阶段号"] == "4"
    assert 240+100 < 290+240 and 240+100 > 290+20 and 240+50 < 290+20
    assert (5, -68) > (5, -86) and (5, -68) < (6, -90) and (6, -(68+12)) > (6, -90)
    def score(base, errors):
        return base + sum(abs(x) <= 100 for x in errors)
    assert score(3, [-140, -130]) < score(4, [180, 160]) < score(3, [60, 80]) < score(4, [50, 70])
    assert 420-90 < 460-90 < 410-20 < 425-20
    assert 20*60+34+20 < 21*60+5 < 20*60+49+20 < 21*60+10


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    check()
