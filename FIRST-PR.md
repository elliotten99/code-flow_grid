# 第一次合并演练

建议用一个只改说明的 Issue 走通全部协作，无需碰场景或购买工具。

## Issue 草稿

标题为「把第 24 关的三种走法写进交接记录」。负责人为协作者 B。由 E 验收。

在 Design/ 新建 level-24-notes.md，写明 24A、24B、24C 的动作、首单、第二波、得分和第 25 关变体。不可改关卡数据。验收要求三种都是 9 分，且分别走甲、乙、双线。说明为什么改道花掉一个操作。执行完整校验并报告输出。

## 分支与交接

从最新 main 开 docs/24-routes。先自己动手或将下段交给单个 Codex 任务。若已有同名分支，继续该任务或使用自己的唯一后缀。由负责人检查改动后提交、推送并申请审查。

> 读 AGENTS.md 和 .agents/skills/level-replay/SKILL.md。只新增 Design/level-24-notes.md。读取 Design/levels.json 和 Design/alt.json 的第 24 关，把三条路线翻译成人能照做的坐标步骤，核对第 25 关初盘和起手。运行 bash Tools/verify.sh，交代通过项和没有测试的部分。最后列出变更，不推送、不合并。

审查人在 PR 的 Files changed 核对仅新增约定文件。查 Actions 的 flowgrid-design 通过。先留一条有实际改进意义的意见，例如要求标明甲乙列顺序。负责人在同一分支再提交，审查人对最新提交验收，Squash and merge 后两人都切回 main 并同步。新鲜克隆应能复算。

## 之后的前三张工单

1. 负责人建立 Unity 2D 工程并锁定版本。第二台电脑或干净克隆导入，记录 Console 与空场景启动结果。
2. 规则开发在 Assets/FlowGrid/Core 写不引用 UnityEngine 的结算器，读第 19 关两路夹具和第 24 关三路夹具独立计算，扩到全部样本。补 C# 测试项目与真实 CI 检查。
3. 界面开发只改 Presentation 和独立预制件，显示第一波预览和跳过动画，复盘核对跳过前后稳定状态。由场景负责人最后装配。
