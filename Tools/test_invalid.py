#!/usr/bin/env python3
"""对内存副本注入错误，确保复算器拒绝非法参考解。不会改写设计文件。"""
import copy
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_levels as rules


class RejectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original = rules.read_data(rules.DESIGN)
        rules.verify(*cls.original)  # 正样本出错时先报告基线，防止负测误通过。

    def setUp(self):
        self.main, self.alt = copy.deepcopy(self.original)

    def reject(self, reason):
        with self.assertRaisesRegex(ValueError, reason):
            rules.verify(self.main, self.alt)

    def test_missing_branch(self):
        self.alt.pop()
        self.reject("分支关号及顺序")

    def test_wraparound_swap(self):
        self.main[0]["turns"][0]["moves"] = [["N", [4, 5]]]
        self.reject("非法动作路径")

    def test_unowned_card(self):
        self.main[0]["hand"] = "P"
        self.reject("手中无此牌")

    def test_too_early(self):
        self.main[18]["turns"][0]["switch"] = True
        self.reject("尚未解锁改道")

    def test_extra_action(self):
        self.main[23]["turns"][0]["moves"] = [["N", [0, 1]], ["C", [0, 5, 10]]]
        self.main[23]["turns"][0]["switch"] = True
        self.reject("超过两次行动")

    def test_omitted_chain(self):
        self.main[18]["turns"][0]["waves"].pop()
        self.reject("漏记第 3 波")

    def test_wrong_auto_choice(self):
        # 第 24 关主线第二波还有一组合法小弯，但它在上游，不能抢先消除。
        self.main[23]["turns"][0]["waves"][1]["group"] = [3, 8, 9]
        self.reject("第 2 波的列、图案或格子不符")

    def test_wrong_post_redirect_lane(self):
        self.main[22]["turns"][0]["waves"][2]["lane"] = 0
        self.reject("第 3 波的列、图案或格子不符")

    def test_wrong_score(self):
        self.main[18]["turns"][0]["points"] += 1
        self.reject("本回合总分")

    def test_wrong_refill(self):
        self.main[0]["turns"][0]["after"] = "O" * 15
        self.reject("补珠后盘面")

    def test_missing_draw(self):
        self.main[25]["draw"] = ""
        self.reject("中途补牌不足")

    def test_alternative_changes_supply(self):
        self.alt[0]["fill"] += "B"
        self.reject("必须共用初始条件 fill")

    def test_false_ending(self):
        self.alt[-1] = copy.deepcopy(self.main[-1])
        self.reject("实际结局对应列")

    def test_locked_order(self):
        # 假设第 3 回合已经清空普通单，两列的末单仍需等第 4 回合。
        turn = dict(moves=[], lane=0, switch=False, group=[0, 1, 5, 6])
        with self.assertRaisesRegex(ValueError, "尚未解锁"):
            rules.play_turn(30, 3, turn, ["B"] * 15, [], [["S"], ["T"]], False)

    def test_goal_requires_three_waves(self):
        with self.assertRaisesRegex(ValueError, "一次三波"):
            rules.check_goal(30, 0, [[0, 0], [0], [1], [0]], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
