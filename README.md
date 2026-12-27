# 顺流成阵 · 首次协作包 0.2

这个目录可作为一个新私有仓库的根目录。含设计数据、标准库复算、GitHub 模板和团队约定。没有 Unity 工程或游戏可执行文件，也没有绑定任何个人账号。

## 第一次

1. 新建私有仓库（建议 flow-grid，有 README 即可），用 GitHub Desktop 克隆。保留 .git，将本包解压的内容放到根目录，确保 .github 和 .agents 与 README 同级。初次仅合并空仓库里自动生成的说明，不要覆盖已有项目。Windows 可按手册在终端使用 py -3 逐条运行下列脚本。
2. 安装 Git LFS，在本机终端运行 git lfs install。安装 Python 3.10 或更高版本。Linux 或 Git Bash 在有 python3 时运行 bash Tools/verify.sh。Windows 已允许本地脚本时可用 .\\Tools\\verify.ps1，亦可依次运行下列四条命令。仓库已包含所需数据，不需要 API 密钥或 Unity 许可证来复算。
3. 初始内容经检查后提交到新仓库 main，查看 Actions 是否通过。后续由 Issue 开分支，提交 PR，验收后合并。先用文档改动练一次。需要多人时通过组织或仓库成员管理逐个邀请，每人用自己的账号。
4. 负责人在本机另建空的 Unity 2D 工程，关闭后仅复制 Assets、Packages、ProjectSettings 至这里，通过新分支提交。在 Hub 中 Add 打开本仓库。以 ProjectVersion.txt 为准。项目规则见 AGENTS.md。

```powershell
py -3 Tools/check_levels.py
py -3 Tools/test_invalid.py
py -3 Tools/check_duel.py
py -3 Tools/check_routes.py
```

## 目录

- Design/ 保存 30 条主解、11 条补充路线及字段定义。修改时同时检查所有分支。
- Review/Balance/ 是可选的 768,000 回合无尽模拟复核，需要 g++，日常 CI 不编译它。
- .github/ 包含两个 Issue 表单、PR 模板及自动执行的 flowgrid-design 检查。默认在推送 main、向 main 提交 PR 或手动触发时运行。仅需读取内容。它不会编译 C# 或启动编辑器。
- .agents/skills/ 内的 level-replay、unity-handoff 可在支持的 Codex 环境内调用，也可直接阅读。在新的云环境中先确认工具实际可用。
- 如需第一张任务卡，使用 FIRST-PR.md。正式选题前不建立带题材的目录和规则类。

## 维护

如果修改引擎规则，先把回放夹具和验收变化交给设计审查。创建独立的 C# 规则测试项目后，在 CI 追加 dotnet test 任务。版本、依赖和许可确定前，禁止把 Unity 密钥、个人账号或付费凭据放入仓库。设计检查不能替代工程测试。
