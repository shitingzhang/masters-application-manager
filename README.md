# Masters Application Manager · v1.3.0

面向 Health Data Science、Biomedical Informatics 和生物统计硕士申请者的中文助手技能。它帮助申请人核对项目要求、整理经历、追踪材料和准备终审。论坛自报有选择偏差，不能用来预测个人录取概率。

## 核心流程

- **关键决策确认**　查询、整理和草稿直接做。只有选方向、删校等关键决定缺必要信息时才逐题确认。模拟招生官需明确开启。用 `/grill-me 暂停`、`/grill-me 继续` 或 `/grill-me 状态` 管理追问。
- **Why Program**　用 `/经历` 和 `/映射 P01` 对照个人贡献与项目资源，列出证据强度、准入限制和待补材料。
- **一致性审计**　`/审计 P01` 是预审。提交、付款、发信等动作前须用对应范围终审，如 `/终审 P01 提交`。换附件、项目、对象或金额均需重审。通过后仍由申请人自行操作。
- **资格、排期与预算**　`/语言 P01` 按各校规定核对有效期、单项、拼分和豁免，默认提前 30 天预警。`/学费 P01` 先核身份，国际生只用适用费率。`/ROI P01 P02` 用申请人确认的地区基准币种，保留原币、汇率来源、日期和公式，默认比较 ±5% 情景。`/排期 P01` 和 `/催办` 在调用时检查，无后台推送。

## 目录

```text
README.md                       使用与数据说明
SKILL.md                        对话工作流程
skill.yaml                      配置与档案字段（格式 4）
LICENSE                         MIT
.gitignore                      本地资料排除规则
scripts/fetch_gradcafe.py       GradCafe 公开结果提取
scripts/analyze.py              分层描述统计
templates/applicant-profile.md  空白私人档案模板
```

## 安装和使用

在支持 Agent Skills 的 Codex 环境中执行以下命令。已有旧版时先备份并移走旧技能目录，个人档案保留在私人工作区。

```bash
git clone https://github.com/shitingzhang/masters-application-manager.git "$HOME/.agents/skills/masters-application-manager"
```

重新打开 Codex，在私人工作区使用 `$masters-application-manager 请整理当前材料清单`。斜杠口令是对话约定，可嵌入普通消息。P01 代表实际项目编号。助手按 SKILL.md 读取配置和当前工作区的 `applications/tracker.yaml`。也可复制空白模板到私人目录并指定助手沿用。旧格式 1–3 按技能说明在首次获准保存时补字段。仓库内两个脚本只处理论坛数据，不负责档案迁移、身份认定或自动审核。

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

## 隐私与限制

请在仓库外保管真实档案、成绩单、推荐信、密钥、原始数据和分析报告。不要直接填写并提交受版本控制的空白模板。`.gitignore` 不能保护已跟踪文件。脚本不登录，不识别跨站真实身份，不验证用户提供的事实，也不保证站点未来可访问。技能只生成本地记录与草稿，不发信、付款或投递。

代码与说明采用 [MIT](LICENSE) 许可。第三方网站内容及用户数据不在本仓库许可范围内。
