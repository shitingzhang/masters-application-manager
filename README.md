# 硕士申请管家

**简体中文** · [English](README.en.md)　|　v2.0.1 · [安装](#安装) · [第一次使用](#第一次使用) · [常用命令](#常用命令) · [换一个 AI](#换一个-ai) · [进阶工具](#进阶工具)

把简历或成绩单交给 AI，逐项对照目标项目的官网要求，找出**已经满足的条件、还缺的证明和最先要做的事**。

适用于各专业硕士申请，重点支持健康数据科学（HDS）、生物医学信息学（BMI）和健康信息学（HI）。

> **已经装好了？** 上传一份打码成绩单，直接说“帮我看看哪些先修课还需要证明”。没有文件也可以先描述一段经历。

## 从成绩单到就业

发一份打码成绩单和项目名，问“哪门课需要补大纲？”也可以说“对比两校必修课”或“这个实习赶得上 CPT 时间吗？”[核对方法与示例](references/pathways.md) 包括分组绩点、课程重合、美国就业、校友配额与自愿开启的私人结果复盘。课程等效和工作许可仍需校方或主管部门确认。

## 安装

**只用一个客户端**，可直接[下载 ZIP](https://github.com/shitingzhang/masters-application-manager/archive/refs/heads/main.zip)。解压后把含 `SKILL.md` 的文件夹改名为 `masters-application-manager`，完整放入下表目录，保留 `references/`。重启客户端，在私人工作区开始。

| 客户端 | 放入这个目录 | 如何启动 |
|---|---|---|
| Codex | `~/.agents/skills/` | `$masters-application-manager 开始申请` |
| Claude Code | `~/.claude/skills/` | `/masters-application-manager 开始申请` |
| Qwen Code | `~/.qwen/skills/` | 用 `/skills` 启用，再发 `/masters-application-manager 开始申请` |

<details>
<summary>用 Git 一次安装或更新三个客户端</summary>

先安装 Git。以下命令会下载并执行 GitHub main 上的脚本，建议先查看 [macOS / Linux 脚本](install.sh) 或 [Windows 脚本](install.ps1)。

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

**DeepSeek 等普通对话**　粘贴 [SKILL.md](SKILL.md)，附上 [skill.yaml](skill.yaml)、对应的[规则模块](references/)和必要的脱敏材料。无法读本地文件或访问官网时，需另附相关内容。

**Antigravity**　在私人工作区的 Workspace Rules 中添加 SKILL.md 正文，注明配置和规则目录的路径。设为 Always On，或用 @ 手动选中规则。

</details>

## 第一次使用

**先启用技能，再发「菜单」。** 在 Codex 中可以直接发 `$masters-application-manager 菜单`。看到“无命令”时不用找 `/开始`，这类短语是发给助手的聊天用语，不会注册到客户端的斜杠菜单。

首次空白启动会显示八项。**1** 建档 · **2** 推荐项目 · **3** 核对要求 · **4** 对照录取案例 · **5** 去向与联系人 · **6** 文书 · **7** 进度 · **8** 继续申请。

看到菜单后回复一个数字即可。已有档案会优先提示待办。也能跳过菜单，直接说“帮我核对这份成绩单还缺哪些先修课”。

1. **发材料。** “请整理附件中的课程和实习，保留成绩单页码。”先发一份就行。
2. **说范围。** “我想申健康数据科学。先查我列的两个项目，暂时不扩校。”没有名单就说“按我的经历找”。偏好不明时，助手会先问再做选校表。
3. **看下一步。** “我现在最该补什么？”默认先看三件事。需要全部出处时，发 `/详情 P01`。

### 示例：我到底缺不缺这门课？

假设项目要求一年微积分，而你上传的成绩单只显示一学期。助手应先提醒你查转学分记录。等证明确实不足，再考虑补课。

| 模拟官网措辞 | 是否必须 | 程度 | 建议 |
|---|---|---|---|
| One year of calculus is required. | 必须 | — | 先补另一学期的证明 |
| Programming experience is highly desirable but not required. | 非必须 | 强 | 优先展示已有编程项目 |
| Research experience is optional. | 非必须 | — | 不据此推断学校偏好 |

“—”表示官网未说明重视程度。五档依次为强、中强、中、中弱、弱。正式判断需核对当季原文、适用范围和个人证据。[查看核验规则](references/evidence.md)

**选校 Excel** 有三页。「选校结论」看风险与下一步，「要求核对」看官网原句和材料位置，「同背景参考」看可比的录取自报。客户端无法生成文件时会改给表格。评分仅按需展示，不预测录取概率。

## 常用命令

| 想做什么 | 发这句 |
|---|---|
| 整理附件或接着上次做 | `/开始` |
| 找项目、做选校表 | `/选校` |
| 对照官网查个人差距 | `/缺口 P01` |
| 排出近期最重要的行动 | `/规划` |
| 恢复已附上的交接档案 | `/同步` |

P01 是项目编号，直接说项目名也行。斜杠是聊天里的快捷说法，随时可以改用普通中文。

<details>
<summary>更多用法 · 也可以发 /帮助 高级</summary>

| 场景 | 用法 |
|---|---|
| 看材料与进度 | `/材料`、`/调用 X01`、`/进度` |
| 查名单风险和政策变化 | `/选校体检`、`/更新 P01`。首次核验建立基线 |
| 准备 Why Program | `/映射 P01` 对照个人贡献与项目资源 |
| 核验费用及语言 | `/学费 P01` 先核身份，`/ROI P01 P02` 统一基准币种，`/语言 P01` 查有效期 |
| 管理截止日期 | `/排期 P01`、`/催办`。仅调用时检查 |
| 管理追问 | 关键决定一次只问一题。用 `/grill-me 暂停`、`/grill-me 继续`、`/grill-me 状态` 控制 |
| 评审与终审 | `/评分 P01` 按[量表](references/materials.md)分析，`/审计 P01` 预审，`/终审 P01 提交` 核对最终版本 |

</details>

## 选校时可以直接问

- “这个项目能让我做真实临床数据分析吗？” 用 `/项目审查 P01` 查课程作业、数据权限、实习、导师与国际生限制。
- “还剩半年，补课还是做科研？” 用 `/提升规划` 对照新增收益、耗时和放弃的机会。
- “找几位和我背景相近的美国校友，排除顶尖学校。” 用 `/联系人 P01` 看联系理由、履历和英文草稿。需有可访问资料，不自动联系。

选校表默认三页。按需另加毕业去向或私人联系人表。来源等级与当季官网核验等级分别记录。[查看判断方法](references/decisions.md)

联系人可切换「精选」和「完整库」。精选按硕士授位院校跨专业合计每校最多 2 人，优先补未覆盖学校。同校其他记录保留在私人完整库。

## 毕业去向（Beta）

默认看美国授位院校，另核就业地。试点筛查 HDS 1 条、HI 10 条、BMI 10 条，含待核项。仅支持定性参考。每方向 300 人是采集目标，严格核实的 LinkedIn 首职样本各为 0。个人核验表不随包分发。

发 `/去向 HI`、`/去向 BMI` 或 `/去向 HDS`，也可以问“想做临床数据分析，我应该先找什么实习？”助手会区分毕业首站、当前工作和读博，列出实习、项目与研究证据，指出哪些只是校方展示的例子。[三方向公开资料与样本进度](references/outcomes.md)

## 换一个 AI

在原对话发 `/导出`，检查并保存最新版交接摘要。把文件附在新对话中，再发下面这句。

> /同步 请恢复附件里的申请档案，只告诉我下一步最该做什么。

摘要不会自动同步，逐字核对仍需原件。有写权限时，默认档案在私人工作区的 `applications/tracker.yaml`。也可把[空白模板](templates/applicant-profile.md)复制到私人目录再填写。

> **隐私与操作边界**　上传前遮住姓名、学号和联系方式。不要上传患者身份、密钥或保密推荐信正文。档案、交接摘要和原始数据请留在仓库外。助手只准备记录和草稿，发信、付款、投递由你完成。更换文件后需重审。

## 进阶工具

日常使用无需运行脚本。以下工具使用 Python 3.10+ 标准库，在仓库根目录运行。录取画像仅用 GradCafe、一亩三分地和 Reddit。每个可比组去重后少于 10 人只作定性说明。

<details>
<summary>核验官网引文，维护私人案例库</summary>

使用 Python 3.10+，仅标准库。下载包保留整个目录，旧版私人档案仍用格式 4，旧的 verified 不能替代新核验。官网核验输入参见 [规则](references/evidence.md)。`python3 scripts/evidence.py /path/to/claim.json` 用独立取得的完整段落核对原文。工具不联网、不判断域名所有权，也不能阻止输入者同时伪造两份数据。

在仓库外的私人目录准备下方 GradCafe 小节所述 reviewed.json。只有获准保留且人工核实过的三源录取记录才可入库。person 使用 P- 加 8 至 32 位随机字母数字，locator 用 L- 加同规格随机码。另存私人溯源索引映射原帖，勿用账号、姓名或学号编码。layer 用背景档位，不存原文。先确认已经去除身份细节。化名数据仍可能复识别，SQLite 不加密，默认不导入真实档案和跨 AI 摘要。

```bash
python3 scripts/cases.py /path/to/private/cases.sqlite --append /path/to/private/reviewed.json
python3 scripts/cases.py /path/to/private/cases.sqlite
```

两次调用都只输出达到样本门槛的描述统计或不足提示。相同记录重复导入不增加有效样本，冲突整批回滚。更正或失效时保留原库，在新库中只导入复核后的安全副本。字段白名单和基础格式检查不能识别所有个人信息。

</details>

<details>
<summary>GradCafe · 抓取许可、数据字段与分层分析</summary>

```bash
python3 scripts/fetch_gradcafe.py --help
python3 scripts/analyze.py --help
```

请先把示例里的 `/path/to/private/` 替换成仓库外的私人目录。核对 [GradCafe 条款](https://www.thegradcafe.com/terms) 和 [robots.txt](https://www.thegradcafe.com/robots.txt)。仅在实际获准时运行，`--permitted` 仅表示你已确认许可。不得抓取他人身份信息或重新发布个人数据。程序请求公开 survey 页面，标识 User-Agent，默认间隔 8 秒、最短 5 秒，每次最多 5 页。遇限制、重定向、验证码或页面结构不匹配时停止并报错。禁止绕过限制。

```bash
python3 scripts/fetch_gradcafe.py "Biostatistics" --pages 1 --permitted -o /path/to/private/raw.json
python3 scripts/analyze.py /path/to/private/raw.json
```

抓取结果是 UTF-8 JSON 数组，包含来源、帖子定位、日期、学校、项目、结果、可识别的学期与 GPA。网页会变化，**初始记录均未核实**，直接分析通常只会得到定性提示。不要批量改成已核实。仅在有权使用且可以核实的情况下，在私人副本 `/path/to/private/reviewed.json` 中逐条核对以下字段。

| 字段 | 口径 |
|---|---|
| source、locator、captured_on | 仅 GradCafe、一亩三分地、Reddit。公开链接或帖子标识，抓取日期 YYYY-MM-DD。后两源只接受自行合法整理的同格式数据 |
| school、program、intake、outcome | 统一学校、学位方向和校区名称，保留准确申请季。仅 Accepted 或录取进入分析 |
| metric、value、basis | 单项指标、数值、分制及统计口径。不能从文字猜测成绩 |
| person | 本地匿名去重键，同一申请人在不同帖子或平台用同一键。不要用姓名或账号。疑似重复且无法核实的记录隔离 |
| layer | 对象，六个非空字符串字段 degree、gpa_band、language、research、internship、international。按预先固定的同一分层标准填写 |
| verified | 原帖、口径、去重和层别全部核实后才填 JSON 布尔值 true。缺失时留空或 false |

```bash
python3 scripts/analyze.py /path/to/private/reviewed.json > /path/to/private/report.json
```

同人同季同项目同指标只计一次，优先人工保留原帖。等值副本按上表来源顺序取一，冲突报错。按来源、学校、方向、申请季、指标、口径和六维背景分格。去重后每格 **n < 10** 只提示样本不足，连样本数也不输出。达到门槛后输出来源、口径、样本量、均值、中位数、最小值、最大值及溯源索引。禁止跨层凑数。样本不足或无可核实记录时应接受未知，学校准入以当季官网为准。

</details>

<details>
<summary>指南者留学与一亩三分地 · 公开页面解析</summary>

```bash
python3 scripts/fetch_compass.py --help
python3 scripts/fetch_1point3acres.py --help
python3 scripts/fetch_compass.py --permitted \
  --url '<公开案例详情页 URL>' --select 'raw=<已核对的正文选择器>' -o /path/to/private/compass-raw.json
python3 scripts/fetch_1point3acres.py --permitted \
  --url '<公开帖子详情页 URL>' --select 'title=<已核对的标题选择器>' \
  --select 'raw=<已核对的正文选择器>' \
  --select 'board=<已核对的板块选择器>' --group-by board -o /path/to/private/1point3acres-raw.json
```

选择 `raw` 正文后，脚本会保留原文并尝试提取下列字段。显式指定的字段选择器优先。

| 来源 | 正文示例 | 解析结果 |
| --- | --- | --- |
| 指南者留学 | `学校：A 项目：CS PASS 学校：B 项目：DS FAIL` | 同一页面的 `cases` 中，A 对应 PASS，B 对应 FAIL。也支持每组以结果开头的布局。 |
| 一亩三分地 | `3.7 GPA 105 TOEFL 325 GRE` 或 `GPA: 3.7 TOEFL: 105 GRE: 325` | `gpa="3.7"`、`toefl="105"`、`gre="325"` |

请选择布局一致的正文区域。若同一页混用多种顺序，请对照原文逐条核验。只选择标题和板块时不会解析正文成绩。

尖括号内均为占位符。先检查当前站点条款和 robots.txt，确认获准后再提供详情页 URL，每个 URL 对应一条记录，每次最多五条 URL。支持标签、`#id`、`.class`、`tag#id` 和 `tag.class`，每个选择器应只匹配一个静态 HTML 元素。无法确认页面结构时先停下核对。可用 `--query` 记录检索词。请求默认间隔 8 秒、最短 5 秒，默认超时 20 秒，可显式设置标识脚本的 User-Agent。遇到访问限制、无法确认 robots 规则或重定向时停止。请避开含身份信息的文本，抓取结果仅保存在私人目录。

JSON 默认写到 stdout，也可通过 `--output` 写入新文件。记录保留页面链接、带时区的时间戳和所选标题或文本，按 URL 去重并报告去重数。缺失字段为 `null` 并列入 `missing`，所有记录均标为未核实。网络或解析失败写入 `metadata.errors`，进程返回非零。受限后未尝试的链接单独记录。

一亩三分地的计数只用于本次抓取台账，每个计数附页面 URL，缺字段和小于 10 的组单独标注。未抓到页面表示没有可用记录，不能解释为零录取。指南者仅供原始资料留档。两种输出均须按 [证据规则](references/evidence.md) 核验适用来源、原帖、口径、去重与分层后，再为受支持的来源手工整理分析输入。不要直接用于录取画像或概率、趋势判断。

</details>

<details>
<summary>复用快照、离线测试与跨 AI 检查</summary>

抓取失败时，可按[预抓缓存说明](data/README.md)手动查找同一来源、申请季和查询范围的旧快照，注明原抓取时间和待核实状态。脚本不会自动刷新或回退。

在仓库根目录运行以下命令，使用模拟 HTML 检查两种字段顺序和选择器优先级。测试不会访问真实网站。

```bash
python3 -m unittest discover -s tests -v
```

review.py 是可选的 Python 函数库，使用已核对的结构化记录。网页检索、阅读大纲及判定原文适用范围由支持相应能力的助手完成。测试数据均为模拟，不构成校规。

**跨 AI 一致性检查**

[20 个模拟场景](tests/scenarios.tsv) 同时提供题目、必要判断和错误信号。每个模型使用相同版本及独立新会话，只输入第二列，勿附答案。重复两轮，记录模型版本、证据编号、关键判断及追问数量。同一证据若得到不同硬性结论，回查官网与具体规则，不投票决定。自动测试覆盖组件和规则存在性，不能代替上述真实对话。

运行 `python3 tests/compare_sessions.py > /tmp/blind.tsv` 生成不含答案的题单。每轮复制一份到私人目录，在判断栏按验收表填“符合／不符合／未决”之一，追问数填整数，证据编号填对应规则或资料编号。用 `python3 tests/compare_sessions.py session1.tsv session2.tsv` 对照标注，缺题、重复题、未通过及标注差异需复查。它不自动评价自由文本。

</details>

[技能入口](SKILL.md) · [配置](skill.yaml) · [脚本](scripts/) · [测试](tests/) · [MIT 许可](LICENSE)（不含用户数据及第三方内容）
