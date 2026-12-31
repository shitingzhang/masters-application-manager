# 开发者工具

## 补课库和私人履历池

使用 Python 3.10+ 标准库，在仓库根目录执行。查看[补课库](../references/bridge.md)的查询、核验范围和导出选项，以及[履历池](../references/alumni.md)的私有输入示例。只读查询不会写入个人档案，导出使用新路径。

```powershell
python -X utf8 scripts/bridge.py --list
python -X utf8 scripts/bridge.py --program BU-BS --keyword MAT219 --on 2026-12-29
python -X utf8 scripts/bridge.py --html bridge-2027.html
python -X utf8 scripts/alumni.py --help
```

## 其他工具

仅供开发者。日常直接粘贴获准使用的原文或上传脱敏导出文本。以下命令在仓库根目录运行，完整测试需 Python 3.10+、PyYAML 和 openpyxl。下文多行命令使用 Bash。

**Windows PowerShell** 用 python，替换为自己的私人路径。下文 Bash 多行命令需去掉行末反斜杠并合成一行。

```powershell
python -m pip install pyyaml openpyxl
python -m unittest discover -s tests
$blind = Join-Path $env:TEMP "blind.tsv"
python tests/compare_sessions.py --output $blind
```

## 进阶工具

日常使用无需运行脚本。以下数据提取工具使用 Python 3.10+ 标准库，在仓库根目录运行。录取画像仅用 GradCafe、一亩三分地和 Reddit。每个可比组去重后少于 10 人只作定性说明。

<details>
<summary>核验官网引文，维护私人案例库</summary>

使用 Python 3.10+，仅标准库。下载包保留整个目录，旧的 verified 不能替代新核验。官网核验输入参见 [规则](../references/evidence.md)。`python3 scripts/evidence.py /path/to/claim.json` 用独立取得的完整段落核对原文。工具不联网、不判断域名所有权，也不能阻止输入者同时伪造两份数据。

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

一亩三分地的计数只用于本次抓取台账，每个计数附页面 URL，缺字段和小于 10 的组单独标注。未抓到页面表示没有可用记录，不能解释为零录取。指南者仅供原始资料留档。两种输出均须按 [证据规则](../references/evidence.md) 核验适用来源、原帖、口径、去重与分层后，再为受支持的来源手工整理分析输入。不要直接用于录取画像或概率、趋势判断。

</details>

<details>
<summary>复用快照、离线测试与跨 AI 检查</summary>

抓取失败时，可按[预抓缓存说明](../data/README.md)手动查找同一来源、申请季和查询范围的旧快照，注明原抓取时间和待核实状态。脚本不会自动刷新或回退。

在仓库根目录运行以下命令，使用模拟 HTML 检查两种字段顺序和选择器优先级。测试不会访问真实网站。

```bash
python3 -m unittest discover -s tests -v
```

review.py 是可选的 Python 函数库，使用已核对的结构化记录。网页检索、阅读大纲及判定原文适用范围由支持相应能力的助手完成。测试数据均为模拟，不构成校规。

**跨 AI 一致性检查**

[20 个模拟场景](../tests/scenarios.tsv) 同时提供题目、必要判断和错误信号。每个模型使用相同版本及独立新会话，只输入第二列，勿附答案。重复两轮，记录模型版本、证据编号、关键判断及追问数量。同一证据若得到不同硬性结论，回查官网与具体规则，不投票决定。自动测试覆盖组件和规则存在性，不能代替上述真实对话。

运行 `python3 tests/compare_sessions.py --output "${TMPDIR:-/tmp}/blind.tsv"` 生成不含答案的题单。每轮复制一份到私人目录，在判断栏按验收表填“符合／不符合／未决”之一，追问数填整数，证据编号填对应规则或资料编号。用 `python3 tests/compare_sessions.py session1.tsv session2.tsv` 对照标注，缺题、重复题、未通过及标注差异需复查。它不自动评价自由文本。

</details>
