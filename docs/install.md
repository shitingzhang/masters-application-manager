# 安装

**已拿到版本 ZIP 时直接解压。** 保留 `masters-application-manager` 文件夹中的 `SKILL.md`、`skill.yaml`、`references/`、`resources/`、`scripts/` 和其余文件，整体放入下方对应的目录。先把个人申请档案保存在技能目录外。下方在线安装读取 GitHub main，可能与本地版本不同。开发者补丁适用于对应版本的干净 Git 工作树。跨系统升级旧 ZIP 时建议完整换包。

**只用一个客户端**，可直接[下载 ZIP](https://github.com/shitingzhang/masters-application-manager/archive/refs/heads/main.zip)。解压后把含 `SKILL.md` 的文件夹改名为 `masters-application-manager`，完整放入下表目录，保留 `references/`。重启客户端，在私人工作区开始。

| 客户端 | 放入这个目录 | 如何启动 |
|---|---|---|
| Codex | `~/.agents/skills/` | `$masters-application-manager 开始申请` |
| Claude Code | `~/.claude/skills/` | `/masters-application-manager 开始申请` |
| Qwen Code | `~/.qwen/skills/` | 用 `/skills` 启用，再发 `/masters-application-manager 开始申请` |

<details>
<summary>用 Git 一次安装或更新三个客户端</summary>

先安装 Git。以下命令会下载并执行 GitHub main 上的脚本，建议先查看 [macOS / Linux 脚本](../install.sh) 或 [Windows 脚本](../install.ps1)。

**macOS / Linux**

```bash
curl -fsSL https://raw.githubusercontent.com/shitingzhang/masters-application-manager/main/install.sh | bash
```

**Windows PowerShell**

```powershell
irm https://raw.githubusercontent.com/shitingzhang/masters-application-manager/main/install.ps1 | iex
```

脚本会写入上表全部三个目录。再次运行可快进更新已有检出，其他同名目录会先备份到带时间戳的 .bak 路径。升级前请另行备份个人修改。

</details>

<details>
<summary>只用 Git 安装一个客户端，或使用 DeepSeek / Antigravity</summary>

选择一条命令。已有同名目录请先备份移走。

**Codex**

```bash
git clone https://github.com/shitingzhang/masters-application-manager.git "$HOME/.agents/skills/masters-application-manager"
```

**Claude Code**

```bash
git clone https://github.com/shitingzhang/masters-application-manager.git ~/.claude/skills/masters-application-manager
```

**Qwen Code**

```bash
git clone https://github.com/shitingzhang/masters-application-manager.git ~/.qwen/skills/masters-application-manager
```

也可仅安装到项目的 `.qwen/skills/`，详见 [Qwen Code 文档](https://github.com/QwenLM/qwen-code/blob/main/docs/users/features/skills.md)。

**DeepSeek 等普通对话**　粘贴 [SKILL.md](../SKILL.md)，附上 [skill.yaml](../skill.yaml)、对应的[规则模块](../references/)和必要的脱敏材料。无法读本地文件或访问官网时，需另附相关内容。

**Antigravity**　在私人工作区的 Workspace Rules 中添加 SKILL.md 正文，注明配置和规则目录的路径。设为 Always On，或用 @ 手动选中规则。

</details>
