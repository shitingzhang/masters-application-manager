# Master's Application Manager

[简体中文](README.md) · **English**　|　v2.0.1 · [Install](#install) · [Get started](#get-started) · [Shortcuts](#shortcuts) · [Switch assistants](#switch-assistants) · [Optional tools](#optional-tools)

Compare your transcript and résumé with official program requirements. See **what you already meet, what needs evidence, and what to do next**.

The skill supports master's applications across disciplines, with a focus on Health Data Science (HDS), Biomedical Informatics (BMI), and Health Informatics (HI).

> **Already installed?** Attach a redacted transcript and ask, “Please answer in English. Which prerequisites do I still need to document?” You can also start by describing a project or internship.

## From transcript to career

Ask “Which course needs a syllabus?”, “Compare required courses” or “Does this internship fit the CPT window?” Start with one redacted transcript and a program name. [Methods and local examples](references/pathways.md) cover credit-weighted GPA, curriculum overlap, US job evidence, alumni quotas and private opt-in decisions. Only verified inputs count. The offline helper cannot certify course equivalence or work authorization.

## Install

For a single client, [download the ZIP](https://github.com/shitingzhang/masters-application-manager/archive/refs/heads/main.zip). Extract it, rename the folder containing `SKILL.md` to `masters-application-manager`, and place the whole folder in the directory below. Keep `references/` intact. Restart your client and open a private workspace.

| Client | Parent directory | Start a conversation |
|---|---|---|
| Codex | `~/.agents/skills/` | `$masters-application-manager Help me get started in English.` |
| Claude Code | `~/.claude/skills/` | `/masters-application-manager Help me get started in English.` |
| Qwen Code | `~/.qwen/skills/` | Enable it via `/skills`, then use `/masters-application-manager` |

<details>
<summary>Install or update all three clients with Git</summary>

Install Git first. These commands download and execute the installer from the main branch. Review the [shell script](install.sh) or [PowerShell script](install.ps1) before running it.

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

**DeepSeek and other chat clients** · Paste [SKILL.md](SKILL.md) and attach [skill.yaml](skill.yaml), the relevant [reference modules](references/), and redacted records. Supply source material yourself if the client cannot access files or official pages.

**Antigravity** · Add the contents of SKILL.md to Workspace Rules in a private workspace. Specify the paths to the configuration and references. Choose Always On or mention the rule with @ in manual mode.

</details>

## Get started

**Activate the skill and ask for the menu.** In Codex, send `$masters-application-manager Show the menu in English`. If the client shows “No commands”, use plain text. Shortcuts like `/开始` work inside the conversation and do not register client commands.

On an empty first start, choose **1** Create a profile · **2** Find programs · **3** Check requirements · **4** Compare admissions cases · **5** Explore outcomes and contacts · **6** Prepare essays · **7** Check progress · **8** Resume.

Reply with one number after the menu appears. An existing profile opens with pending tasks. Skip the menu anytime by asking a question or attaching a redacted document.

1. **Share one document.** “Organize my coursework and internships. Keep the transcript page numbers.”
2. **Set the scope.** “I'm applying to Health Data Science programs. Compare only the two I listed.” If you have no shortlist, try “Find programs that fit my experience.” The assistant checks your preferences before building a spreadsheet.
3. **Choose the next step.** “What should I work on first?” The default summary highlights up to three priorities. Ask for the full evidence when needed.

### Example: Do I need another calculus course?

A program requires a year of calculus. Your transcript shows one semester. Check your transfer credits before enrolling in another course.

| Illustrative wording | Required? | Emphasis | Next step |
|---|---|---|---|
| One year of calculus is required. | Yes | — | Document the second semester |
| Programming experience is highly desirable but not required. | No | Strong | Highlight a programming project |
| Research experience is optional. | No | — | Leave the preference unspecified |

A dash means the school gave no clear signal about emphasis. The five levels are strong, moderately strong, moderate, moderately weak, and weak. The assistant checks the official wording for your intake, its scope, and your documents. [How evidence is reviewed](references/evidence.md)

The **Excel workbook** covers shortlist decisions, official requirements alongside your evidence, and comparable self-reported admissions. Clients without file generation can return tables. Scores are optional and do not predict admission probabilities.

## Shortcuts

The skill defaults to Chinese. Ask for English in your first message. You can use ordinary English throughout, or copy the Chinese shortcuts below exactly.

| What to ask | Shortcut |
|---|---|
| Organize my files or resume my application | `/开始` |
| Find programs and build a shortlist | `/选校` |
| Check what I still need for this program | `/缺口 P01` |
| Prioritize the next steps | `/规划` |
| Restore the attached handoff summary | `/同步` |

P01 is an example program ID. A program name also works. These shortcuts are conversational prompts.

<details>
<summary>More examples · /帮助 高级</summary>

| Task | Prompt |
|---|---|
| Check records and progress | `/材料`, `/调用 X01`, `/进度` |
| Review shortlist risks and policy changes | `/选校体检`, `/更新 P01`. The first check establishes a baseline. |
| Prepare a Why Program statement | `/映射 P01` connects your contributions to program resources |
| Check costs and language scores | `/学费 P01` checks fee status first. `/ROI P01 P02` uses your confirmed currency. `/语言 P01` checks validity. |
| Check deadlines | `/排期 P01`, `/催办`. Checks run on demand. |
| Pause, resume, or inspect questions | `/grill-me 暂停`, `/grill-me 继续`, `/grill-me 状态`. Key decisions prompt one question at a time. |
| Review documents | `/评分 P01` uses the [rubric](references/materials.md). Use `/审计 P01` for a preliminary check and `/终审 P01 提交` for a final submission review. |

</details>

## Choosing a program

Ask “Can I work with clinical data here?” (`/项目审查 P01`), “Which gap can I close in six months?” (`/提升规划`), or “Find alumni with similar experience” (`/联系人 P01`). The assistant checks access to training, compares time and opportunity costs, and drafts questions using available evidence. No invitations are sent. Three sheets remain standard. Outcomes and private contacts are separate opt-ins. Source provenance and current policy verification have independent grades. [Methods in Chinese](references/decisions.md)

## Graduate outcomes (Beta)

The private contact shortlist includes at most two people per master’s institution across all fields combined. Prioritize schools with no coverage. Keep every previous record in the full private library.

Graduate outcomes default to US institutions. Job location is checked separately. The pilot screened 1 HDS, 10 HI and 10 BMI cases, including incomplete records. These examples support qualitative exploration only. No LinkedIn records yet meet the first-destination criteria. Individual review notes are excluded.

Ask “Where do Health Informatics graduates work?” or use `/去向 HI`. [Sources and methods](references/outcomes.md) separate first jobs, current roles, doctoral study, and training examples. The target is 300 distinct authorized records per field. The package contains no LinkedIn profiles. School reports do not count toward that target.

## Switch assistants

Send `/导出` in the original conversation. Review and save the latest summary, attach it in the new chat, and send this prompt.

> /同步 Restore my application records from the attached summary. Tell me in English what I should do next.

Updates do not sync automatically. Keep the original files for verbatim checks. With write access, the default record is `applications/tracker.yaml` in your private workspace. You can also copy the [blank template](templates/applicant-profile.md) to a private folder.

> **Privacy and control** · Redact names, student IDs, and contact details. Never upload patient identifiers, credentials, or confidential recommendation letters. Store records, summaries, and raw data outside the repository. You send messages, make payments, and submit applications yourself. Changed documents require a new review.

## Optional tools

You can use the skill without running scripts. The tools below use the Python 3.10+ standard library. Run them from the repository root. Admissions comparisons use GradCafe, 1Point3Acres, and Reddit. Groups with fewer than 10 verified, distinct observations receive qualitative feedback only.

<details>
<summary>Check official quotations and maintain a private case library</summary>

Run `python3 scripts/evidence.py /path/to/claim.json` with a rule and an independently retrieved page. See the [evidence rules](references/evidence.md). The checker compares supplied text and metadata offline. It cannot authenticate a domain or detect two fabricated inputs. Existing records use schema 4. A previous verification flag alone is insufficient.

Use only authorized, reviewed reports with the fields described in the GradCafe section. For this library, use P- plus 8–32 random alphanumeric characters for person and L- plus a similar code for locator. Keep the key to original posts in a separate private index. Use broad background categories and remove identifying details. SQLite is unencrypted and pseudonyms can still be identifiable.

```bash
python3 scripts/cases.py /path/to/private/cases.sqlite --append /path/to/private/reviewed.json
python3 scripts/cases.py /path/to/private/cases.sqlite
```

Both calls enforce the sample threshold. Duplicates do not increase the effective sample. A conflict rolls back the batch. To correct invalid records, build a new library from reviewed copies. Format checks cannot identify all personal data.

</details>

<details>
<summary>GradCafe · permissions, fields, and analysis</summary>

Check the [terms](https://www.thegradcafe.com/terms) and [robots.txt](https://www.thegradcafe.com/robots.txt). Only run permitted requests. The flag records your confirmation. Never bypass access controls, logins, or CAPTCHAs. The script identifies itself, waits eight seconds by default (minimum five), and fetches at most five pages.

```bash
python3 scripts/fetch_gradcafe.py --help
python3 scripts/analyze.py --help
```

```bash
python3 scripts/fetch_gradcafe.py "Biostatistics" --pages 1 --permitted -o /path/to/private/raw.json
python3 scripts/analyze.py /path/to/private/raw.json
```

Raw records are unverified. Review each original post before preparing a private JSON array. Replace example data paths with private paths outside this repository.

| Field | Required meaning |
|---|---|
| source, locator, captured_on | GradCafe, 一亩三分地, or Reddit, post reference, YYYY-MM-DD |
| school, program, intake, outcome | Exact program, track, campus, and intake. Only Accepted or 录取 qualify. |
| metric, value, basis | One numeric measure, scale, and definition |
| person | Anonymous key shared by confirmed duplicates. Isolate uncertain matches. |
| layer | Six fields — degree, gpa_band, language, research, internship, international |
| verified | Boolean true only after source, comparability, and duplication checks |

```bash
python3 scripts/analyze.py /path/to/private/reviewed.json > /path/to/private/report.json
```

Compare like-for-like cells by platform, program, intake, metric, scale, and background. Conflicting records require review. Small cells suppress all statistics, including counts. Larger cells include sample size, descriptive statistics, and provenance. Self-reports are subject to selection bias.

</details>

<details>
<summary>Compass and 1Point3Acres · public page extraction</summary>

```bash
python3 scripts/fetch_compass.py --help
python3 scripts/fetch_1point3acres.py --help
python3 scripts/fetch_compass.py --permitted \
  --url '<public case URL>' --select 'raw=<verified body selector>' -o /path/to/private/compass-raw.json
python3 scripts/fetch_1point3acres.py --permitted \
  --url '<public post URL>' --select 'title=<verified title selector>' \
  --select 'raw=<verified body selector>' \
  --select 'board=<verified board selector>' --group-by board -o /path/to/private/1point3acres-raw.json
```

Replace placeholders with authorized public URLs and verified selectors. Check site terms and robots.txt first. Each tag, #id, .class, tag#id, or tag.class selector must match one static element. Use up to five URLs, eight seconds apart by default (minimum five). Stop on redirects or access restrictions. Keep raw output private.

Compass pairs school and program entries with PASS or FAIL for archival use only. 1Point3Acres can extract scores from either “3.7 GPA” or “GPA: 3.7”. Explicit selectors take precedence. Verify mixed layouts manually. Missing fields are null. Review metadata.errors and the process exit status. No results do not imply zero admissions.

Neither raw output is ready for analysis. Only eligible sources may be included after review, deduplication, and stratification.

</details>

<details>
<summary>Snapshots, offline tests, and cross-assistant checks</summary>

Follow the [snapshot guide](data/README.md) to reuse a matching private capture. Retain the original date and flag stale results. There is no automatic refresh or fallback.

```bash
python3 -m unittest discover -s tests -v
```

The tests use synthetic records. The optional review.py helpers rely on previously checked data. Web access and document interpretation depend on the host assistant.

Use [20 scenarios](tests/scenarios.tsv) and run `python3 tests/compare_sessions.py > /tmp/blind.tsv` to create prompts without answers. Use fresh conversations with the same skill version. Run two rounds and record model versions separately. Enter 符合 (pass), 不符合 (fail), or 未决 (unresolved), an integer follow-up count, and an evidence ID. Compare human annotations with `python3 tests/compare_sessions.py session1.tsv session2.tsv`. The tool cannot grade free text.

</details>

[Skill](SKILL.md) · [Configuration](skill.yaml) · [Scripts](scripts/) · [Tests](tests/) · [MIT license](LICENSE) excludes user data and third-party content.
