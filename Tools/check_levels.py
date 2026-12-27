#!/usr/bin/env python3
"""离线重放《顺流成阵》主线与分支参考解。只用 Python 标准库，不读取 Unity 状态。"""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

DESIGN = Path(__file__).resolve().parent.parent / "Design"
# 棋盘编号是行优先的 0..14，CHANNEL 的下标才是顺流位置。
CHANNEL = (0, 1, 2, 3, 4, 9, 8, 7, 6, 5, 10, 11, 12, 13, 14)
RANK = {pos: rank for rank, pos in enumerate(CHANNEL)}
OFFSETS = {
    "H": (0, 1, 2), "V": (0, 5, 10), "X": (0, 6, 12),
    "L": (0, 5, 6), "T": (0, 1, 2, 6), "S": (0, 1, 5, 6),
}
ALT_IDS = [6, 7, 12, 13, 18, 20, 24, 24, 25, 25, 30]
SAME_START = {6, 12, 18, 24, 30}
START_FIELDS = ("board", "hand", "queues", "draw", "fill")


def require(condition, msg):
    if not condition:
        raise ValueError(msg)


def equal(expected, actual, label):
    if expected != actual:
        raise ValueError(f"{label}，应为 {expected!r}，记录为 {actual!r}")


def cells(seq):
    require(isinstance(seq, list) and all(type(i) is int and i in RANK for i in seq),
            f"格号越界或格式错误 {seq}")
    require(len(seq) == len(set(seq)), f"格号重复 {seq}")
    return frozenset(seq)


def masks(offsets):
    for start in range(15):
        if start + max(offsets) < 15 and start % 5 + max(d % 5 for d in offsets) < 5:
            yield frozenset(start + d for d in offsets)


GROUPS = {name: set(masks(pattern)) for name, pattern in OFFSETS.items()}


def apply_move(board, hand, move):
    card, positions = move
    require(card in hand, f"手中无此牌 {card}，当前手牌 {hand}")
    group = cells(positions)
    pairs = list(zip(positions, positions[1:] + positions[:1]))
    dx = [b % 5 - a % 5 for a, b in pairs]
    dy = [b // 5 - a // 5 for a, b in pairs]
    valid = False
    if card == "N":
        valid = len(group) == 2 and abs(dx[0]) + abs(dy[0]) == 1
    elif card == "D":
        valid = len(group) == 2 and abs(dx[0]) == abs(dy[0]) == 1
    elif card == "R":
        valid = group in GROUPS["S"] and all(abs(x) + abs(y) == 1 for x, y in zip(dx, dy))
    elif card in ("C", "P"):
        step, fixed, size = (dx, dy, 5) if card == "P" else (dy, dx, 3)
        valid = (len(group) == size and not any(fixed)
                 and {x % size for x in step} in ({1}, {size - 1}))
    require(valid, f"非法动作路径 {move}")
    result = board.copy()
    for src, dest in pairs:
        result[dest] = board[src]
    require(result != board, f"无变化的动作不应记作出牌 {move}")
    hand.remove(card)  # 删除最左边一张同种牌。
    return result


def matching(board, shape, moved):
    for group in GROUPS[shape]:
        colors = {board[i] for i in group}
        if group & moved and None not in colors and len(colors) == 1:
            yield group


def downstream_key(group):
    return tuple(sorted(RANK[i] for i in group))


def flow(board, removed):
    # 从下游向上游写入每颗幸存珠，按源/目标格判断是否移动，不能仅比较颜色。
    result, moved = [None] * 15, set()
    write = 14
    for src in reversed(CHANNEL):
        if board[src] is None or src in removed:
            continue
        dest = CHANNEL[write]
        result[dest] = board[src]
        if dest != src:
            moved.add(dest)
        write -= 1
    return result, moved


def play_turn(n, index, t, board, hand, queues, trace):
    lane, switch = t["lane"], t["switch"]
    require(type(lane) is int and lane in (-1, 0, 1), "首单列号错误")
    require(type(switch) is bool, "改道标志必须是布尔值")
    require(len(t["moves"]) + int(switch) <= 2, "出牌和改道合计超过两次行动")
    require(n >= 20 or not switch, "尚未解锁改道")
    final = n == 30 and index == 4
    if final:
        equal([["S"], ["T"]], queues, "末回合开始时应仅剩甲方阵与乙丁字")
    for move in t["moves"]:
        board = apply_move(board, hand, move)
    score, lanes = 0, []
    if lane == -1:
        require(not switch and not t["group"], "空过不能指定交单组或预拨改道")
    else:
        # 首波允许任意命中组。从第二波开始必须含有上波顺流中实际移动过的珠子。
        moved = set(CHANNEL)
        for wave in range(1, 2 if final else 4):
            if wave == 2 and switch:
                lane = 1 - lane
            queue = queues[lane]
            if not queue or (n == 30 and not final and len(queue) == 1):
                require(wave > 1, "首单列为空或订单尚未解锁")
                break
            shape = queue[0]
            available = list(matching(board, shape, moved))
            if wave == 1:
                chosen = cells(t["group"])
                require(chosen in available, f"首波无法交付 {shape}，格子为 {sorted(chosen)}")
            elif available:
                chosen = max(available, key=downstream_key)
            else:
                break
            require(wave <= len(t["waves"]), f"漏记第 {wave} 波 {shape} {sorted(chosen)}")
            rec = t["waves"][wave - 1]
            require(type(rec["lane"]) is int, "波次列号须为整数")
            equal((lane, shape, sorted(chosen)),
                  (rec["lane"], rec["shape"], sorted(cells(rec["group"]))),
                  f"第 {wave} 波的列、图案或格子不符")
            board, moved = flow(board, chosen)
            score += len(chosen) * wave
            lanes.append(lane)
            queue.pop(0)
            if trace:
                interim = "".join(c or "." for c in board)
                print(f"    {wave}  {'甲乙'[lane]} {shape} {sorted(chosen)} → {interim}  +{len(chosen)*wave}")
    equal(len(lanes), len(t["waves"]), "波数")
    require(type(t["points"]) is int, "分数须为整数")
    equal(score, t["points"], "本回合总分")
    return board, lanes, score


def check_goal(n, variant, records, points):
    """records 是复算出的每回合实际消除列。variant=0 主线，1、2 按分支文件内次序。"""
    counts = list(map(len, records))
    delivered = sum(counts)
    switched = [len(set(lanes)) == 2 for lanes in records]
    expected_turns = 1 if n < 25 else (2 if n < 28 else (3 if n < 30 else 4))
    equal(expected_turns, len(records), "参考解回合数")
    if n <= 12:
        equal(1, delivered, "交单数")
        specific = {7: int(variant != 0), 8: 0, 9: 1, 10: 1, 11: 0}
        if n in specific:
            equal(specific[n], records[0][0], "指定交付列")
    elif n <= 18:
        equal([2], counts, "要求双波")
    elif n == 19:
        require(points >= 18, "未达到 18 分")
    elif n <= 23:
        require(switched[0], "必须成功改道")
        equal(3 if n == 23 else 2, delivered, "改道波数")
    elif n == 24:
        require(delivered >= 2, "至少完成两波")
    elif n == 25:
        equal(3, delivered, "两回合共交三单")
    elif n == 26:
        require(max(counts) >= 2, "两回合中至少一次双波")
    elif n == 27:
        equal([2, 2], counts, "两回合各交两单")
    elif n == 28:
        require(delivered == 5 and 3 in counts, "三回合共交五单且有一次三波")
    elif n == 29:
        require(delivered == 6 and all(switched), "三回合各成功改道且共交六单")
    elif n == 30:
        require(sum(counts[:3]) == 4 and 3 in counts[:3], "前三回合须完成四单且有一次三波")
        equal(1, counts[3], "末回合只交一单")
    if n in SAME_START:
        expected = [{0}, {1}, {0, 1}][variant]
        equal(expected, set(records[-1]), "实际结局对应列")


def replay(lv, variant=0, trace=False):
    n = lv["n"]
    board, draw, hand, fill = map(list, (lv["board"], lv["draw"], lv["hand"], lv["fill"]))
    queues = [list(q) for q in lv["queues"]]
    hand_size = len(hand)
    require(1 <= hand_size <= 3 and set(hand + draw) <= set("NDRPC"), "起手牌或补牌错误")
    require(len(queues) == 2 and set(queues[0] + queues[1]) <= set(OFFSETS), "订单错误")
    require(len(board) == 15 and set(board + fill) <= set("BOGP"), "初盘或补珠错误")
    if n == 30:
        require(len(queues[0]) + len(queues[1]) == 6 and queues[0][-1:] == ["S"]
                and queues[1][-1:] == ["T"], "末关须有四张普通单和两张锁定末单")
    stats, records = Counter(routes=1), []
    for i, t in enumerate(lv["turns"], 1):
        try:
            if trace:
                print(f"  回合 {i}  {''.join(board)}  {''.join(hand)}  {t['moves']}  改道={t['switch']}")
            board, lanes, score = play_turn(n, i, t, board, hand, queues, trace)
            records.append(lanes)
            stats.update(turns=1, actions=len(t["moves"]), waves=len(lanes), points=score,
                         switches=int(t["switch"]), successful=int(len(set(lanes)) == 2))
            for pos in CHANNEL:
                if board[pos] is None:
                    require(fill, "补珠不足")
                    board[pos] = fill.pop(0)
                    stats["beads"] += 1
            while len(hand) < hand_size and draw:
                hand.append(draw.pop(0))
            require(i == len(lv["turns"]) or len(hand) == hand_size, "中途补牌不足")
            equal("".join(board), t["after"], "补珠后盘面")
            if trace:
                print(f"    结算 {score} 分  {''.join(board)}  剩余订单 {list(map(''.join, queues))}")
        except (ValueError, TypeError, KeyError, IndexError) as e:
            raise ValueError(f"回合 {i}，{e}") from e
    check_goal(n, variant, records, stats["points"])
    return stats


def read_data(design):
    return tuple(json.loads((design / (name + ".json")).read_text(encoding="utf-8-sig"))
                 for name in ("levels", "alt"))


def verify(main, alt, trace=False):
    """按两个固定文件的顺序逐解核验，在第一处不一致时退出。"""
    totals = []
    for label, rows, expected_ids in (("主线", main, list(range(1, 31))), ("分支", alt, ALT_IDS)):
        require(all(type(row["n"]) is int for row in rows), f"{label}关号须为整数")
        equal(expected_ids, [row["n"] for row in rows], f"{label}关号及顺序")
        variants, total = Counter(), Counter()
        for lv in rows:
            n = lv["n"]
            if label == "分支":
                variants[n] += 1
            variant = variants[n]
            tag = f"{label} {n:02d}" + (f"-{variant}" if variant else "")
            try:
                if trace:
                    print(tag)
                if variant and n in SAME_START:
                    for field in START_FIELDS:
                        equal(main[n - 1][field], lv[field], f"替代结算必须共用初始条件 {field}")
                total.update(replay(lv, variant, trace))
            except (ValueError, TypeError, KeyError, IndexError) as e:
                raise ValueError(f"{tag}，{e}") from e
        totals.append(total)
    return totals


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--design", type=Path, default=DESIGN, help="指定包含两个 JSON 的目录")
    parser.add_argument("--trace", action="store_true", help="输出逐回合盘面、动作、改道和逐波结果")
    args = parser.parse_args()
    try:
        totals = verify(*read_data(args.design), trace=args.trace)
    except (OSError, ValueError, TypeError, KeyError, IndexError) as e:
        print(f"FAIL  {e}", file=sys.stderr)
        return 1
    for label, t in zip(("主线", "分支", "合计"), [*totals, sum(totals, Counter())]):
        print(f"PASS  {label}  {t['routes']} 条解  {t['turns']} 回合  {t['actions']} 次出牌  "
              f"{t['successful']}/{t['switches']} 次成功改道  {t['waves']} 单  "
              f"{t['beads']} 颗补珠  {t['points']} 分")
    return 0


if __name__ == "__main__":
    sys.exit(main())
