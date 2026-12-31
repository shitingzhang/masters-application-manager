# 硕士申请管家

[English](README.en.md) · v2.3.0 · [安装指南](docs/install.md) · [试用示例](examples/README.md)

**先查清楚哪门课真的要补，哪门课只差一份证明。** 给管家一份打码成绩单和目标项目，它会把招生原文与你的材料逐条对照，列出最值得先做的三件事。

覆盖美国健康数据科学（HDS）、生物医学信息学（BMI）、健康信息学（HI）、生物信息学（Bioinformatics）、生物统计学（Biostatistics）和计算生物学（Computational Biology）。

**还没定方向？** 直接发“/方向诊断 生物本科，学过统计，用 Python 做过课程作业，想做数据分析。生信和计算生物学怎么选？”先看目标、证据、最值得核实的一件事，再决定查哪些学校。[查看六个方向与示例](references/directions.md)

**已经有目标项目？** 发“/缺口 P01”，附当季要求和打码课程记录。课程名只用于找线索，按大纲、学分单位、成绩、完成日期和合并规则分别核实。[查看先修课示例](references/prerequisites.md)

其他专业和地区也能复用建档、选校、文书和排期流程，具体政策按当地和项目核对。

**本校不能自由选课？** 试问“本校线上选修有学分，我另有 Coursera 证书。这个项目认可哪项？需要去社区大学补修吗？”先核授分凭证和目标项目认可，再决定是否报名。[核对方法与英文询问信](references/prerequisites.md)

**在中国怎么补学分？** 试试 `/补课库 BU-BS 多元微积分` 或 `/补课库 UW-BHI Python`。可以查 5 个社区大学办学单位的 76 门课程、132 个班次或时段，以及六个方向 19 个代表项目的公开条款。费用按学期或学季学分分别计算。先看项目是否要求学分，再查已有成绩单、报名、考试和项目认可。[离线查询与询问信草稿](references/bridge.md)

**要逐段核实校友经历？** `/履历池` 按六个方向、每个方向 30 人、每所授位校跨方向最多 2 人检查个人提供的履历。只接收已核验的本人公开资料。真实履历和联系人不随包发布。[入池规则](references/alumni.md)

## 30 秒上手

1. [装好技能](docs/install.md)后在私人工作区启用。用 Codex 可以发 `$masters-application-manager 帮我核对先修课`。
2. 附上成绩单或直接粘贴课程、成绩与招生要求。还没准备材料？用[虚构成绩单和模拟项目](examples/transcript.md)就能试。
3. 直接说想解决什么。需要引导时发“菜单”，按数字选择。`/缺口 P01` 等[可选速记](docs/shortcuts.md)也能用。

## 你会收到什么

> **申请人**　我只考虑 P01，已附成绩单和 Python 项目摘要。现在就要报名补课吗？
>
> **管家**　先查转学分明细。现有材料还不能证明你缺课，暂时不用急着报名。
>
> 1. **微积分 · 必须，时长待核。** “One year of calculus is required.” D01 只列 Calculus I。找第二学期记录或转学分证明。
> 2. **线性代数 · 必须，等效待核。** “A course in linear algebra is required.” D01 的 Quantitative Methods 仅凭课名无法判断。调出大纲，核对授课内容与等效要求。
> 3. **编程 · 非必须，重视程度强。** “Programming experience is highly desirable but not required.” D02 已有 Python 清洗项目，补一段代码和你的具体贡献即可增强说服力。

以上为模拟对话，原句来自示例 P01。真实申请须核对当季招生页。[查看证据规则](references/evidence.md)

[下载三页选校 Excel](examples/shortlist.xlsx) · [查看对应档案](examples/tracker.yaml)

![三页工作簿节选，展示选校结论、要求核对和同背景参考](examples/preview.png)

## 接下来可以问

- **选校**　“我想做临床数据分析，先比较这两校的必修课。”做表前先确认是否有偏好或已有名单。
- **文书**　“哪段实习最能解释我为什么选这个项目？”按个人贡献、项目资源和证据强度整理。
- **毕业去向（Beta）**　“HI 毕业生做什么？哪些实习值得借鉴？”区分毕业首站、当前岗位和读博，标明校方展示案例。当前仅供定性参考。[资料与进度](references/outcomes.md)
- **校友**　“找几位背景相似的人。”私人精选跨专业每校最多 2 人，完整库保留历史。[筛选方法](references/decisions.md)
- **换一个 AI**　先让管家导出交接摘要，在新对话附上该文件，说“恢复申请档案，只告诉我下一步”。逐字核对仍需原件。

有写权限时，进度保存在私人工作区的 `applications/tracker.yaml`。上传前请打码，发信、付款和提交由你完成。[隐私与操作边界](docs/privacy.md)

## 工作方式

```mermaid
flowchart LR
  I[材料与问题] --> S[SKILL.md 识别任务]
  S -->|按需| Y[skill.yaml 字段与菜单]
  S --> R[references/ 核验规则]
  Y --> V[对照来源与证据]
  R --> V
  V --> T[本地 tracker.yaml]
  V -->|可选| P[scripts/ 计算和导出]
  P --> X[选校 Excel]
```

## 验证与开发

[20 道模拟题](tests/scenarios.tsv)在 v2.3.0 本地离线检查中通过 20/20，覆盖组件行为和关键规则文本。对话盲测另行记录，未测不计为零分。

| 模型 | 两轮对话通过率 |
|---|---|
| Claude | 未测 |
| Codex / GPT | 未测 |
| Gemini | 未测 |
| DeepSeek | 未测 |

[评测方法](docs/evaluation.md) · [可选数据工具](docs/data-tools.md) · [升级说明](MIGRATION.md) · [MIT](LICENSE)
