# 《顺流成阵》协作约定

## 开始一项改动

1. 读对应的 GitHub Issue，写清要复现的情境和通过条件。新手可以先在 Issues 里选「设计或制作任务」或「缺陷或规则偏差」，再指定负责人。尚无建库或发帖授权时只在本地整理草稿。
2. 在仓库根目录运行 `git status --short --branch`。保护已有改动，遇到同文件并行编辑先协调。一个 Issue 用一条短期分支，如 `fix/42-flow-preview`。从最新主分支开始，提交前核对 `git diff`、`git diff --cached` 和未跟踪文件。
3. 在 Issue 里约好同一时间谁编辑共享场景和预制件。其他人拆成独立资源、预制件或脚本，避免多人同时编辑同一份 Unity 序列化文件。

## 工程和素材

- Unity 工程放在仓库根目录。首次建工程时负责人选定 Unity 6 LTS 的一个精确补丁，提交 `ProjectSettings/ProjectVersion.txt`、`Packages/manifest.json` 和 `Packages/packages-lock.json`。此后按 `m_EditorVersion` 安装完全相同的编辑器。缺版本文件时说明尚未锁定，禁止静默升级或手改版本号。
- 使用 Visible Meta Files 和 Force Text。通过编辑器移动资产，资源、文件夹与相应的 `.meta` 一起提交。不要删掉已有 GUID 来修引用。禁止提交 Library、Temp、日志、个人设置或构建输出。
- 每台机器安装 Git LFS 并执行一次 `git lfs install`。先提交 `.gitattributes`，再加入 PSD、PSB、KRA、BLEND、WAV 等源素材。已有克隆在确认有权访问远端后执行 `git lfs pull`。用 `git lfs ls-files` 核对。PNG、场景、预制件、元数据由普通 Git 跟踪。遇到 LFS 指针缺内容时先恢复素材，暂停相关导入。
- 只使用项目有权共享的素材。密钥、许可证文件、服务令牌、私人聊天和原始个人资料放在仓库以外。禁止粘贴到任务、提交、截图、日志或 PR。忽略规则无法保护已经跟踪的内容。

## 文件职责

| 路径 | 职责 |
| --- | --- |
| `Assets/FlowGrid/Core/` | 纯 C# 规则、状态和确定性结算，不引用 UnityEngine、UnityEditor、画面或系统时钟。 |
| `Assets/FlowGrid/Presentation/` | 输入、界面、动效、声音。消费核心产生的结果，跳过动画不得重复结算。 |
| `Assets/FlowGrid/Scenes/` | 场景装配和入口。 |
| `Assets/FlowGrid/Content/` | 运行时内容和导入资源，记录对应的设计版本。 |
| `Assets/FlowGrid/Tests/` | 规则回归、Unity 编辑器和运行模式测试。 |
| `Design/levels.json` | 关卡设计母表。先改母表，再按工程已有流程更新运行时副本。 |
| `Tools/check_levels.py` | 离线复算入口。检查范围以脚本实际执行的断言为准。 |

## 验证和交接

关卡变更或规则偏差参照 `.agents/skills/level-replay/SKILL.md`。Unity 工程、素材或交接参照 `.agents/skills/unity-handoff/SKILL.md`。支持项目技能的工具可以调用相应技能，也可以直接阅读文件。

在根目录执行 `python3 Tools/check_levels.py`。记录退出状态和发现的问题。Windows 已安装 Python 启动器时可用 `py -3 Tools/check_levels.py`。离线脚本、Unity 编译与测试、人工游玩、独立构建分开报告。未运行的项目写出原因和复现步骤。

PR 关联 Issue，说明变化、风险与回退方案。只有一名真人参与时，由本人对照 Issue 验收，在 PR 记录结果，最新提交的 CI 通过后由本人合并。无需第二人批准，不设置会阻止本人合并的强制审批人数。多人协作时，最新提交的 CI 和一名非作者的人工审查均通过后，由人合并。AI 不自行推送、上传、发布、合并、开启自动合并或修改仓库权限。外部操作需明确授权，不索取凭据。
