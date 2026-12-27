#!/usr/bin/env python3
"""复算《顺流成阵》基础对局第 15、16 手。只验证给定残局，不推演前 14 手。"""

import sys
from itertools import combinations

# 各行从左到右，行号从上到下。N 为邻换，P 为推行。
FIRST = ("GOOOBPOBOOOBOPO", "NNP", 22)
SECOND = ("GOOBOBBGBGOOPPP", "NNN", 24)
QUEUES = {"甲": ("横三", "丁字", "小弯"), "乙": ("方阵", "竖三", "横三")}
CELLS = tuple(col + row for row in "123" for col in "ABCDE")
INDEX = {cell: i for i, cell in enumerate(CELLS)}
EDGES = tuple(
    (a, b) for a, b in combinations(range(15), 2)
    if abs(a // 5 - b // 5) + abs(a % 5 - b % 5) == 1
)

# 固定朝向，仅平移。偏移量为 (列, 行)。
SHAPES = {
    "横三": ((0, 0), (1, 0), (2, 0)),
    "竖三": ((0, 0), (0, 1), (0, 2)),
    "丁字": ((0, 0), (1, 0), (2, 0), (1, 1)),
    "小弯": ((0, 0), (0, 1), (1, 1)),
    "方阵": ((0, 0), (1, 0), (0, 1), (1, 1)),
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def groups(shape):
    for y in range(3):
        for x in range(5):
            if all(x + dx < 5 and y + dy < 3 for dx, dy in shape):
                yield tuple(5 * (y + dy) + x + dx for dx, dy in shape)


MASKS = {name: tuple(groups(shape)) for name, shape in SHAPES.items()}


def matches(board, group):
    return all(board[i] == board[group[0]] for i in group)


def swap(board, a, b):
    require((min(a, b), max(a, b)) in EDGES, "邻换只能交换上下或左右相邻的棋子")
    cells = list(board)
    cells[a], cells[b] = cells[b], cells[a]
    return "".join(cells)


def reply_boards(board, hand):
    """广度优先去重。后手只有邻换，相同盘面只需保留耗牌最少的路径。"""
    require(hand == "NNN", "后手可用牌已变，邻换枚举不再完整")
    frontier = {board}
    seen = {board}
    counts = [1]
    for _ in range(min(2, len(hand))):
        frontier = {
            swap(state, a, b)
            for state in frontier for a, b in EDGES
            if state[a] != state[b]
        } - seen
        seen.update(frontier)
        counts.append(len(frontier))
    require(counts == [1, 16, 155], f"按最少行动次数统计的盘面数异常 {counts}")
    print(f"后手最少用 0 / 1 / 2 次邻换的盘面数分别为 {counts}，共 {len(seen)} 个。")
    return seen


def check_line(queue, moves, cells, available, expected_heads, expected_best, expected_final):
    board, hand, score = FIRST
    require(len(moves) <= min(2, hand.count("N")), "先手邻换次数越界")
    for src, dst in moves:
        changed = swap(board, INDEX[src], INDEX[dst])
        require(changed != board, "先手所列邻换未改变棋盘")
        board = changed

    order = QUEUES[queue][0]
    group = tuple(sorted(INDEX[cell] for cell in cells))
    require(group in MASKS[order] and matches(board, group), f"先手不能在 {cells} 交{order}")

    # 双方独立棋盘，共用订单。先手不再行动，补棋、补牌和队尾都不影响结果。
    heads = tuple(orders[int(key == queue)] for key, orders in QUEUES.items())
    require(heads == expected_heads, f"首单推进错误 {heads}")
    # 基础对局至多交一单，也可以空过。每个可交图案得分为其棋子数。
    best = max([0] + [len(SHAPES[name]) for name in heads if available[name]])
    final = (score + len(group), SECOND[2] + best)
    require(best == expected_best, f"后手最高得分错误 {best}")
    require(final == expected_final, f"终局得分错误 {final}")
    action = "、".join(f"邻换 {a} 和 {b} 后，" for a, b in moves) or "原地"
    print(f"第 15 手{action}交{queue}列{order}（{'、'.join(cells)}），"
          f"第 16 手首单为{heads[0]}和{heads[1]}，最高得 {best} 分。终局 {final[0]}:{final[1]}。")


def main():
    for board, hand, score in (FIRST, SECOND):
        require(len(board) == 15 and set(board) <= set("BOGP"), "盘面格式错误")
        require(len(hand) == 3 and score >= 0, "起始手牌或分数错误")
    require(FIRST[1] == "NNP", "先手手牌与给定残局不符")
    require(len(EDGES) == 22, "邻接边数量错误")
    states = reply_boards(SECOND[0], SECOND[1])
    available = {
        name: sum(any(matches(state, mask) for mask in MASKS[name]) for state in states)
        for name in ("横三", "竖三", "丁字", "方阵")
    }
    require(available == {"横三": 107, "竖三": 3, "丁字": 0, "方阵": 0},
            f"后手可交盘面数异常 {available}")
    print(f"各图案的可交盘面数（允许重叠）为 {available}。")
    witness = tuple(INDEX[cell] for cell in ("C3", "D3", "E3"))
    require(witness in MASKS["横三"] and matches(SECOND[0], witness), "后手原地横三未命中")
    check_line("乙", (("B2", "C2"),), ("C1", "D1", "C2", "D2"),
               available, ("横三", "竖三"), 3, (26, 27))
    check_line("甲", (), ("B1", "C1", "D1"),
               available, ("丁字", "方阵"), 0, (25, 24))


if __name__ == "__main__":
    try:
        main()
    except ValueError as error:
        sys.exit(f"残局核验失败，{error}")
