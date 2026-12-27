---
name: unity-handoff
description: 为《顺流成阵》准备 Unity 工程、场景、预制件和美术音频资源的交接。用于提交前审查、编辑器版本或 GUID 问题、LFS 素材核对和整理 PR 验证证据。
---

# Unity 交接

1. 从根目录读取 `AGENTS.md`、Issue 验收条件和 `ProjectSettings/ProjectVersion.txt`。记录精确补丁和目标平台。版本未锁定或本机不匹配时停止编辑器导入，继续可执行的静态检查。不要让 Unity 自动升级项目。
2. 运行 `git status --short --branch`、`git diff --name-status`、`git diff --cached --name-status`。同时检查新增、删除、重命名和未跟踪项。对照 `Assets/` 下的资源或目录与同名 `.meta`，移动后 GUID 应保留。不要手工批量重写序列化文件。
3. 运行 `git lfs version`、`git lfs ls-files` 和 `git lfs status`。对可疑路径使用 `git check-attr filter -- "实际路径"`。核对源素材使用 LFS，普通 PNG、场景、预制件和元数据未误入 LFS。若源文件只剩指针，报告路径并通过已授权的项目远端恢复，先别用占位文件覆盖。
4. 检查 `Assets/FlowGrid/Core/` 是否仍独立于 Unity。执行 `python3 Tools/check_levels.py`，关卡问题按 level-replay 复算。检查提交范围不含私有素材、凭据或生成目录，不打印敏感内容。
5. 有匹配的编辑器和可用项目时，等待编译完成，检查 Console 和相关场景的缺失引用，运行现有 Edit Mode / Play Mode 测试。按 Issue 手动走一遍受影响流程。若改动涉及连锁或改道，比较完整播放与跳过后的盘面、分数、每波实际交单列和记录分支。能够在独立构建复测时另记系统、构建号和结果。
6. 按 `.github/pull_request_template.md` 整理本地交接说明。逐项写明通过、失败、未运行或不适用及理由。说明审查重点、风险和回退方法。未经授权不发布 PR。单人项目由本人验收并记录结果，最新提交的 CI 通过即可由本人合并，无需第二人批准。多人项目另需一位非作者批准。AI 不代替人验收或合并。
