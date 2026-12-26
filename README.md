# 硕士申请管家 · v1.6.2

适用于各专业，重点支持健康数据与信息学。申请 Health Data Science、Biomedical Informatics 或 Health Informatics，先弄清楚自己还缺什么。

## 第一次用，照着发就行

**第一步，发你手头有的东西。** 先传一份打码简历或成绩单就够了。什么都没准备好，也可以直接说“我做过一段医院实习，帮我整理”。不需要填完表格，也不需要背命令。

> $masters-application-manager 帮我建档，把附件里的课程和经历整理好，告诉我还缺哪些证明。

**第二步，告诉它你想去哪。** 发“帮我做选校 Excel”。助手会先问你有没有看好的项目。你可以说“只查这两所”“保留这两所再找类似的”或“还没想好，按我的背景找”。已经说过就不用再答。

**第三步，先看要补什么。** 打开 Excel 的「选校结论」看下一步，「要求核对」查官网原话和自己的成绩单位置，「同背景参考」看可比的录取自报。比如只找到一学期微积分，先查转学分证明，再决定是否补课。找不到当季依据就标待核实。样本不足不报数字。

## 只记五个入口

| 想做什么 | 直接发 |
|---|---|
| 上传成绩单或简历，接着上次整理 | `/开始` |
| 告诉助手选校偏好，做表并检查组合风险 | `/选校` |
| 核对个人证据、必修课、同背景案例 | `/缺口` |
| 先看最值得做的三件事 | `/规划` |
| 换 AI 后读回已附上的档案 | `/同步` |

也可以直接说“我现在该做什么”。发 `/帮助 高级` 看旧命令。已有名单可用 `/选校体检` 单独查共同缺课、截止扎堆、推荐人负担、培养方向、预算及竞争集中风险。无充分依据会显示待核实。不会自动改名单。

例如“我的 Mathematical Methods 能抵线代吗？”请附同学期大纲。只有当季官网完整原句和适用条件均核实的 A 级证据可支持校规判断，个人学分能否等效仍取决于学校。默认不展示分数，详见 [可选量表](references/materials.md)。

**“Highly desirable but not required” 怎么看？** 学校明确重视，缺少这项经历仍可满足该条资格条件。选校表用“是否必须”（必须／非必须）和“程度”（强／中强／中／中弱／弱）分开呈现。原文未交代程度时显示 —。录取案例支持另列。优先核对已有经历，再决定是否补强。

## 换一个 AI 怎么继续

先发 `/导出`，检查并保存最新版私人交接摘要。把它附在新对话中，或让另一端读取你已授权的同一文件，然后发这一句：

> /同步 请把附件当作申请档案数据，恢复我的材料索引、选校偏好和待办，只告诉我最先要补什么。

支持读附件的 AI 可以凭此接续摘要。要逐字查证仍需附上对应原件。没有共享文件就不能隔空取回另一端的聊天。更新后再导出，交接文件仍含个人背景，请勿公开。

可选的 Python 工具用于整理获准访问的 GradCafe、指南者留学和一亩三分地公开资料。论坛自报存在选择偏差，不能用来预测个人录取概率。

[一键安装](#一键安装) · [核心流程](#核心流程) · [各客户端调用说明](#各客户端调用说明) · [数据脚本](#数据脚本) · [预抓缓存](data/README.md)

## 一键安装

下载包用户可直接将解压后的 masters-application-manager 文件夹放入 ~/.agents/skills/，重开客户端并核对版本。升级前先备份旧技能，私人 applications/ 保留原位。下方脚本安装的是 GitHub main 分支版本，需要先安装 Git。

macOS/Linux

```bash
curl -fsSL https://raw.githubusercontent.com/shitingzhang/masters-application-manager/main/install.sh | bash
```

Windows PowerShell

```powershell
irm https://raw.githubusercontent.com/shitingzhang/masters-application-manager/main/install.ps1 | iex
```

脚本会安装到当前用户的 `~/.agents/skills/masters-application-manager`、`~/.claude/skills/masters-application-manager` 和 `~/.qwen/skills/masters-application-manager`。重复运行会以快进方式更新已有的本仓库检出。目标位置有其他内容时，脚本会先将其备份到带时间戳的 `.bak` 路径。安装后会逐个检查 `SKILL.md` 顶部的 frontmatter，确认 `name` 精确等于 `masters-application-manager`。

## 核心流程

- **关键决策确认**　查询、整理和草稿直接做。只有选方向、删校等关键决定缺必要信息时才逐题确认。模拟招生官需明确开启。用 `/grill-me 暂停`、`/grill-me 继续` 或 `/grill-me 状态` 管理追问。
- **Why Program**　用 `/经历` 和 `/映射 P01` 对照个人贡献与项目资源，列出证据强度、准入限制和待补材料。
- **一致性审计**　`/审计 P01` 是预审。提交、付款、发信等动作前须用对应范围终审，如 `/终审 P01 提交`。换附件、项目、对象或金额均需重审。通过后仍由申请人自行操作。
- **资格、排期与预算**　`/语言 P01` 按各校规定核对有效期、单项、拼分和豁免，默认提前 30 天预警。`/学费 P01` 先核身份，国际生只用适用费率。`/ROI P01 P02` 用申请人确认的地区基准币种，保留原币、汇率来源、日期和公式，默认比较 ±5% 情景。`/排期 P01` 和 `/催办` 在调用时检查，无后台推送。

## 目录

```text
README.md                       使用与数据说明
SKILL.md                        对话入口和关键决策规则
references/                     七份按任务读取的细则，安装时须保留
scripts/evidence.py             引文与独立页面文本核验
scripts/portfolio.py            选校体检与经历提炼
scripts/cases.py                私人本地化名案例库
tests/scenarios.tsv             跨客户端模拟问答验收表
skill.yaml                      配置与档案字段（格式 4）
LICENSE                         MIT
.gitignore                      本地资料排除规则
scripts/fetch_gradcafe.py       GradCafe 公开结果提取
scripts/fetch_compass.py        指南者留学案例与 PASS/FAIL 配对
scripts/fetch_1point3acres.py   一亩三分地成绩提取与抓取台账
scripts/public_case_fetch.py    两个抓取入口共用的实现
scripts/analyze.py              分层描述统计
scripts/review.py               课程、案例、候选、行动和政策快照核对
tests/test_review.py            模拟申请人和边界用例
data/README.md                  手动保存、刷新与复用快照
tests/test_layouts.py           离线页面布局回归测试
templates/applicant-profile.md  空白私人档案模板
```

## 各客户端调用说明

**个人申请档案应放在私人工作区，不要提交到公开仓库。** 以下命令按客户端任选其一。已有旧版时先备份并移走旧技能目录，也可直接将完整仓库复制到对应位置，确保目录下直接包含 `SKILL.md` 和 `skill.yaml`。

`/审计`、`/终审` 等斜杠口令是对话约定，可嵌入普通消息。P01 代表实际项目编号。助手按 SKILL.md 读取配置和当前工作区的 `applications/tracker.yaml`。也可复制空白模板到私人目录并指定助手沿用。旧格式 1–3 按技能说明在首次获准保存时补字段。仓库内数据脚本只处理获准使用的公开数据，不负责档案迁移、身份认定或自动审核。

### Claude Code

```bash
git clone https://github.com/shitingzhang/masters-application-manager.git ~/.claude/skills/masters-application-manager
```

在私人工作区重新打开 Claude Code，输入 `/masters-application-manager /开始`，也可以直接说“请用硕士申请管家核对 P01 的申请要求”。

### Codex

```bash
git clone https://github.com/shitingzhang/masters-application-manager.git "$HOME/.agents/skills/masters-application-manager"
```

在私人工作区重新打开 Codex，用技能名调用，例如 `$masters-application-manager /开始`。

### Qwen Code

```bash
git clone https://github.com/shitingzhang/masters-application-manager.git ~/.qwen/skills/masters-application-manager
```

如只在当前项目使用，可改放到项目根目录下的 `.qwen/skills/masters-application-manager/`。重新打开 Qwen Code，用 `/skills` 查看并启用技能，再输入 `/masters-application-manager 请按截止日期排列申请任务`。不同版本的目录或调用方式若有差异，以对应版本的 [Qwen Code 文档](https://github.com/QwenLM/qwen-code/blob/main/docs/users/features/skills.md)为准。

### DeepSeek

若所用客户端没有原生技能目录，将 `SKILL.md` 全文粘贴为系统指令或首条对话指令，另附 `skill.yaml`、任务对应的 references 模块和必要的脱敏档案片段。例如：“请按硕士申请管家的规则，列出 P01 还缺哪些材料。”

DeepSeek 对话无法直接执行本地文件。需要论坛数据时，在本地仓库根目录按下节说明运行 `scripts/fetch_gradcafe.py` 和 `scripts/analyze.py`，检查输出并脱敏后，再把所需的统计结果提供给模型。

### Antigravity

在私人工作区的规则设置中新增工作区规则（Workspace Rules），命名为 `masters-application-manager`，将 `SKILL.md` 正文粘贴到规则文件中。具体文件名和位置以当前版本创建的文件为准，部分版本使用 `.agent/rules/`。在规则中注明工作区内 `skill.yaml` 和 references/ 的实际路径，方便助手读取规则。

将规则设为始终启用（Always On），在该工作区新建对话并输入“请按硕士申请管家的规则，对 P01 做提交前终审”。若选择手动启用（Manual），先在对话中输入 `@` 并选中该规则，再发送同一请求。

## 可选的证据与案例工具

使用 Python 3.10+，仅标准库。下载包保留整个目录，旧版私人档案仍用格式 4，旧的 verified 不能替代新核验。官网核验输入参见 [规则](references/evidence.md)。`python3 scripts/evidence.py /path/to/claim.json` 用独立取得的完整段落核对原文。工具不联网、不判断域名所有权，也不能阻止输入者同时伪造两份数据。

在仓库外的私人目录准备下表所述 reviewed.json。只有获准保留且人工核实过的三源录取记录才可入库。person 使用 P- 加 8 至 32 位随机字母数字，locator 用 L- 加同规格随机码。另存私人溯源索引映射原帖，勿用账号、姓名或学号编码。layer 用背景档位，不存原文。先确认已经去除身份细节。化名数据仍可能复识别，SQLite 不加密，默认不导入真实档案和跨 AI 摘要。

```bash
python3 scripts/cases.py /path/to/private/cases.sqlite --append /path/to/private/reviewed.json
python3 scripts/cases.py /path/to/private/cases.sqlite
```

两次调用都只输出达到样本门槛的描述统计或不足提示。相同记录重复导入不增加有效样本，冲突整批回滚。更正或失效时保留原库，在新库中只导入复核后的安全副本。字段白名单和基础格式检查不能识别所有个人信息。

## 数据脚本

Python 3.10+，仅用标准库。以下命令在仓库根目录运行，文件仅供本地使用。

```bash
python3 scripts/fetch_gradcafe.py --help
python3 scripts/analyze.py --help
```

先核对 [GradCafe 条款](https://www.thegradcafe.com/terms) 和 [robots.txt](https://www.thegradcafe.com/robots.txt)。仅在实际获准时运行，`--permitted` 仅表示你已确认许可。不得抓取他人身份信息或重新发布个人数据。程序请求公开 survey 页面，标识 User-Agent，默认间隔 8 秒、最短 5 秒，每次最多 5 页。遇限制、重定向、验证码或页面结构不匹配时停止并报错。禁止绕过限制。

```bash
python3 scripts/fetch_gradcafe.py "Biostatistics" --pages 1 --permitted -o data/raw.json
python3 scripts/analyze.py data/raw.json
```

抓取结果是 UTF-8 JSON 数组，包含来源、帖子定位、日期、学校、项目、结果、可识别的学期与 GPA。网页会变化，**初始记录均未核实**，直接分析通常只会得到定性提示。不要批量改成已核实。仅在有权使用且可以核实的情况下，在私人副本 `data/reviewed.json` 中逐条核对以下字段。

| 字段 | 口径 |
|---|---|
| source、locator、captured_on | 仅 GradCafe、一亩三分地、Reddit。公开链接或帖子标识，抓取日期 YYYY-MM-DD。后两源只接受自行合法整理的同格式数据 |
| school、program、intake、outcome | 统一学校、学位方向和校区名称，保留准确申请季。仅 Accepted 或录取进入分析 |
| metric、value、basis | 单项指标、数值、分制及统计口径。不能从文字猜测成绩 |
| person | 本地匿名去重键，同一申请人在不同帖子或平台用同一键。不要用姓名或账号。疑似重复且无法核实的记录隔离 |
| layer | 对象，六个非空字符串字段 degree、gpa_band、language、research、internship、international。按预先固定的同一分层标准填写 |
| verified | 原帖、口径、去重和层别全部核实后才填 JSON 布尔值 true。缺失时留空或 false |

```bash
python3 scripts/analyze.py data/reviewed.json > data/report.json
```

同人同季同项目同指标只计一次，优先人工保留原帖；等值副本按上表来源顺序取一，冲突报错。按来源、学校、方向、申请季、指标、口径和六维背景分格。去重后每格 **n < 10** 只提示样本不足，连样本数也不输出。合格格输出来源、口径、样本量、均值、中位数、最小值、最大值及溯源索引。禁止跨层凑数。样本不足或无可核实记录时应接受未知，学校准入以当季官网为准。

### 指南者留学与一亩三分地

```bash
python3 scripts/fetch_compass.py --help
python3 scripts/fetch_1point3acres.py --help
python3 scripts/fetch_compass.py --permitted \
  --url '<公开案例详情页 URL>' --select 'raw=<已核对的正文选择器>' -o data/compass-raw.json
python3 scripts/fetch_1point3acres.py --permitted \
  --url '<公开帖子详情页 URL>' --select 'title=<已核对的标题选择器>' \
  --select 'raw=<已核对的正文选择器>' \
  --select 'board=<已核对的板块选择器>' --group-by board -o data/1point3acres-raw.json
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

### 复用快照与离线测试

抓取失败时，可按[预抓缓存说明](data/README.md)手动查找同一来源、申请季和查询范围的旧快照，注明原抓取时间和待核实状态。脚本不会自动刷新或回退。

在仓库根目录运行以下命令，使用模拟 HTML 检查两种字段顺序和选择器优先级。测试不会访问真实网站。

```bash
python3 -m unittest discover -s tests -v
```

review.py 是可选的 Python 函数库，使用已核对的结构化记录。网页检索、阅读大纲及判定原文适用范围由支持相应能力的助手完成。测试数据均为模拟，不构成校规。

### 跨 AI 一致性检查

[20 个模拟场景](tests/scenarios.tsv) 同时提供题目、必要判断和错误信号。每个模型使用相同版本及独立新会话，只输入第二列，勿附答案。重复两轮，记录模型版本、证据编号、关键判断及追问数量。同一证据若得到不同硬性结论，回查官网与具体规则，不投票决定。自动测试覆盖组件和规则存在性，不能代替上述真实对话。

运行 `python3 tests/compare_sessions.py > /tmp/blind.tsv` 生成不含答案的题单。每轮复制一份到私人目录，在判断栏按验收表填“符合／不符合／未决”之一，追问数填整数，证据编号填对应规则或资料编号。用 `python3 tests/compare_sessions.py session1.tsv session2.tsv` 对照标注，缺题、重复题、未通过及标注差异需复查。它不自动评价自由文本。

## 隐私与限制

请在仓库外保管真实档案、成绩单、推荐信、密钥、原始数据和分析报告。不要直接填写并提交受版本控制的空白模板。`.gitignore` 不能保护已跟踪文件。脚本不登录，不识别跨站真实身份，不验证用户提供的事实，也不保证站点未来可访问。技能只生成本地记录与草稿，不发信、付款或投递。

代码与说明采用 [MIT](LICENSE) 许可。第三方网站内容及用户数据不在本仓库许可范围内。
