"""在临时目录编译、运行和核对六组无尽模式实验。只使用 Python 标准库。"""
import csv
import io
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

N = 2000
STAGES = 8
TURNS = 8
OLD = (4, 5, 6, 7, 8, 9, 10, 10)
NEW = (4, 6, 8, 10, 12, 13, 14, 15)
LABELS = ("全手两张", "全手两张＋改道", "仅看首张", "仅看首张＋改道", "三选一", "三选一＋改道")
ORDER = (2, 3, 4, 5, 0, 1)
# 初次独立统计记录，每行依次为首段 0/1/2/3 波次数及改道回合数、旧门槛和新门槛累计通过数。
EXPECTED = (
    ((270, 4893, 8314, 2523, 0),
     (2000, 1999, 1999, 1998, 1997, 1989, 1963, 1944),
     (2000, 1999, 1995, 1969, 1777, 1379, 852, 361)),
    ((299, 4001, 8763, 2937, 1650),
     (2000, 1999, 1999, 1999, 1998, 1991, 1975, 1960),
     (2000, 1999, 1998, 1981, 1873, 1621, 1185, 667)),
    ((4843, 8469, 2446, 242, 0),
     (1859, 1434, 941, 456, 136, 24, 4, 1),
     (1859, 1224, 401, 43, 1, 0, 0, 0)),
    ((4962, 7365, 3290, 383, 1408),
     (1868, 1444, 995, 546, 219, 48, 8, 0),
     (1868, 1269, 504, 75, 2, 0, 0, 0)),
    ((2554, 9236, 3713, 497, 0),
     (1955, 1788, 1552, 1272, 851, 444, 165, 56),
     (1955, 1710, 1164, 441, 43, 1, 0, 0)),
    ((2634, 7659, 4962, 745, 2103),
     (1954, 1803, 1587, 1323, 1013, 631, 301, 145),
     (1954, 1726, 1290, 642, 145, 15, 3, 0)),
)


def simulate():
    compiler = shutil.which("g++")
    if not compiler:
        raise RuntimeError("找不到 g++。请安装支持 C++17 的 g++ 并确认 g++ --version 可用。")
    src = Path(__file__).resolve().with_name("sim.cpp")
    with tempfile.TemporaryDirectory(prefix="balance-") as work:
        exe = Path(work) / ("sim.exe" if os.name == "nt" else "sim")
        subprocess.run([compiler, "-std=c++17", "-O3", str(src), "-o", str(exe)],
                       check=True, cwd=work)
        return subprocess.run([str(exe)], cwd=work, stdout=subprocess.PIPE,
                              encoding="ascii", check=True).stdout


def summarize(raw):
    stats = [([0] * 5, [0] * STAGES, [0] * STAGES) for _ in LABELS]
    rows = csv.DictReader(io.StringIO(raw))
    seen = set()
    for row in rows:
        mode, seed = int(row["mode"]), int(row["seed"])
        turns = row["turns"]
        redirects = int(row["diverted"])
        if not (0 <= mode < len(stats) and 1 <= seed <= N and (mode, seed) not in seen):
            raise ValueError(f"实验编号重复或越界 {mode}, {seed}")
        if len(turns) != STAGES * TURNS or set(turns) - set("0123"):
            raise ValueError(f"回合记录异常 {mode}, {seed}")
        if not (0 <= redirects <= TURNS) or (mode % 2 == 0 and redirects):
            raise ValueError(f"改道次数异常 {mode}, {seed}")
        seen.add((mode, seed))
        waves, old, new = stats[mode]
        for ch in turns[:TURNS]:
            waves[int(ch)] += 1
        waves[4] += redirects
        orders = [sum(map(int, turns[i:i + TURNS])) for i in range(0, len(turns), TURNS)]
        for targets, totals in ((OLD, old), (NEW, new)):
            for index, (count, target) in enumerate(zip(orders, targets)):
                if count < target:
                    break
                totals[index] += 1
    if len(seen) != N * len(stats):
        raise ValueError(f"运行记录不全，收到 {len(seen)} 条，应有 {N * len(stats)} 条。")
    return stats


def table(title, columns, rows):
    print(f"\n{title}\n")
    print("| 策略 | " + " | ".join(columns) + " |")
    print("| --- | " + " ---: |" * len(columns))
    for index in ORDER:
        print("| " + LABELS[index] + " | " + " | ".join(map(str, rows[index])) + " |")


def main():
    print("正在编译并复跑 6 组模拟，每组 2,000 个种子，每个种子 64 回合。", flush=True)
    stats = summarize(simulate())
    first = []
    for waves, _, _ in stats:
        mean = sum(i * waves[i] for i in range(4)) / N
        first.append([*waves, f"{mean:.4f}", f"{(waves[2] + waves[3]) / (N*TURNS):.3%}"])
    table("首段共 16,000 回合，改道列与波数列有重合。",
          ["零波", "一波", "两波", "三波", "改道", "每局首段平均单数", "连锁回合占比"], first)
    for slot, label, targets in ((1, "旧门槛", OLD), (2, "拟议门槛", NEW)):
        table(f"{label}累计达标局数，括号内为当段要求。",
              [f"第{i}段（{t}）" for i, t in enumerate(targets, 1)], [s[slot] for s in stats])
    errors = []
    for mode, current in enumerate(stats):
        for label, actual, baseline in zip(("首段", "旧门槛", "拟议门槛"), current, EXPECTED[mode]):
            if tuple(actual) != baseline:
                errors.append(f"{LABELS[mode]} {label}，实测 {actual}，预期 {list(baseline)}")
    if errors:
        raise ValueError("复核未通过。\n" + "\n".join(errors))
    print("\n复核通过。六组首段统计及两套门槛下所有八段的累计达标数与记录一致。")


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, ValueError, OSError, csv.Error, subprocess.CalledProcessError) as exc:
        print(f"失败：{exc}", file=sys.stderr)
        sys.exit(1)
