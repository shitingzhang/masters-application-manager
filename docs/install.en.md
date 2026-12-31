# Install

**For a versioned ZIP, extract the entire masters-application-manager folder.** Keep SKILL.md, skill.yaml, references, resources, scripts and all other bundled files together in the client directory below. Keep personal data outside it. Online installation reads GitHub main, which may differ from your local release. Patches target clean Git checkouts at the named base revision. When switching operating systems, replace an old ZIP installation with a freshly extracted copy.

For a single client, [download the ZIP](https://github.com/shitingzhang/masters-application-manager/archive/refs/heads/main.zip). Extract it, rename the folder containing `SKILL.md` to `masters-application-manager`, and place the whole folder in the directory below. Keep `references/` intact. Restart your client and open a private workspace.

| Client | Parent directory | Start a conversation |
|---|---|---|
| Codex | `~/.agents/skills/` | `$masters-application-manager Help me get started in English.` |
| Claude Code | `~/.claude/skills/` | `/masters-application-manager Help me get started in English.` |
| Qwen Code | `~/.qwen/skills/` | Enable it via `/skills`, then use `/masters-application-manager` |

<details>
<summary>Install or update all three clients with Git</summary>

Install Git first. These commands download and execute the installer from the main branch. Review the [shell script](../install.sh) or [PowerShell script](../install.ps1) before running it.

**macOS / Linux**

```bash
curl -fsSL https://raw.githubusercontent.com/shitingzhang/masters-application-manager/main/install.sh | bash
```

**Windows PowerShell**

```powershell
irm https://raw.githubusercontent.com/shitingzhang/masters-application-manager/main/install.ps1 | iex
```

The installer writes to all three directories above. On subsequent runs, it fast-forwards existing checkouts of this repository and backs up unrelated folders with a timestamped .bak suffix. Back up your own edits before upgrading.

</details>

<details>
<summary>Install a single client with Git or use DeepSeek / Antigravity</summary>

Choose one command. Back up and move any existing folder with the same name first.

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

For project-only installation, use `.qwen/skills/` in the project. See the [Qwen Code documentation](https://github.com/QwenLM/qwen-code/blob/main/docs/users/features/skills.md).

**DeepSeek and other chat clients** · Paste [SKILL.md](../SKILL.md) and attach [skill.yaml](../skill.yaml), the relevant [reference modules](../references/), and redacted records. Supply source material yourself if the client cannot access files or official pages.

**Antigravity** · Add the contents of SKILL.md to Workspace Rules in a private workspace. Specify the paths to the configuration and references. Choose Always On or mention the rule with @ in manual mode.

</details>
