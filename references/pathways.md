# 从成绩单到去向

补修学分时查[补课库](bridge.md)。按 2027 年全美综合大学前百筛选六方向月度履历时，使用独立的[私人履历池](alumni.md)，不沿用本文的院校分层和抽样设置。

按任务读取对应小节，遵守[证据核验](evidence.md)和[日常管理](tracking.md)。仅在用户要明细时展示表格。新数据默认临时处理，保存时用私人目录独立 JSON，每位申请人、申请季分开，保留材料版本。旧档缺字段就标未知。

## 1 成绩单与先修课

先读[逐项匹配](prerequisites.md)。先取具体项目当季原文，再拆成知识点、学分、最低成绩、时间和替代条件。逐项给“要求短引与官网链接 → 课程编号、成绩及大纲页码 → 已覆盖内容 → 尚缺证明 → 最小补救”。例如回归课用过矩阵不能证明修过完整线代。大纲匹配只说明讲过，是否认定按项目规定，必要时草拟等效课询问信。无大纲先调资料，禁止直接判缺课。

分列校方原始 GPA 与自算参考值。仅在同一评分尺度、学分单位和已知计分规则下用 Σ(学分×绩点)/Σ学分，列总、专业、定量、最近四个已完成学期。按成绩单顺序纳入有记录的夏季学期，不足四期注明实际跨度。专业按培养方案，定量按大纲核对数学、统计、计算内容，交叉课可进两组，总计一次。标重修、退课、P/F、低分和缺失，重修替换及不计分须有校规。缺计分依据只报可核部分，禁转美制、禁用子集代替官网 GPA。未提供复核线不贴低分标签。

## 2 培养方案与选校体检

按方向和校区读取当届培养方案。以课程主要考核内容归入统计、计算、生物、数学、临床、信息系统、研究或管理，交叉课只记一个主轴。分列必修学分、限选要求、实际可选路径、实习、capstone 或 thesis 及导师条件。限选池不整池累加，选一条满足约束的方案，未定就并列。学分制不同只比主题。核实跨院限制、近期开课、名额和时间。HDS 关注建模验证，HI 关注临床工作流与落地，BMI 关注临床数据和研究设计，BIOINF 关注生物数据分析项目，BIOSTAT 关注统计理论与研究设计，COMPBIO 关注建模与算法。参见[方向诊断](directions.md)，不能从名称推断。

对已确认名单两两比较共同必修和独有必修，再看实践、导师、目标岗位的差异及申请成本。核心课重叠但一方必做医院实习时，说明这个差异是否值得保留。证据不全不判重复，不自动删校。涉及费用先走 §5。

## 3 国际生就业

逐项目核对学校公布的具体 CIP 与适用年度 [DHS STEM 清单](https://studyinthestates.dhs.gov/stem-opt-hub)，另查 [USCIS OPT](https://www.uscis.gov/working-in-the-united-states/students-and-exchange-visitors/optional-practical-training-opt-for-f-1-students)、延长条件、雇主 E-Verify 与培训计划。按本人身份、学校国际办 CPT 规则和校历逐日核对课程注册、等待期、毕业日与实习起止。日期覆盖仅表示排期可行，授权需 DSO 等确认。按地区、行业、岗位和发布日分别摘录雇主工作授权与未来签证支持条款。无声明留未知，不从校名、雇主历史或校友经历推断。冲突保留双方原文并列出向国际办确认的一件事。

## 4 历史匿名抽样专用（不适用于私人履历池） · 美国校友抽样

遵守[去向核验](outcomes.md)。仅在私人索引保存获准的 LinkedIn 链接、Education 原名和日期、逐段可见 Experience、科研与实习证据，缺页注明。联系人按职业目标、入学前背景相似处和可请教的问题排序，标一项关键差异，默认每次展示最多三名，按[联系人规则](decisions.md)执行跨专业每校最多 2 人，保留私人完整库。明确排除的学校先过滤。线索、在读生、在职留任和毕业新入职分列。

美国全国大学榜同一指定版次，每方向规划 21–50 名 60 人、51–100 名 105 人、101–150 名 90 人、另核专门院校 45 人。精选抽样跨专业每校合计最多 2 人。先合并学校别名，所有方向和历史批次合并输入后一次计数。分档规划仅供对照，受限额影响可能无法填满，如实报告缺口。排除前 20 及用户排除校，缺排名不自动归专门院校，不从 ARWU 换算。没有核实榜单就留空。配额只衡量采集进度，便利样本不能估计就业率。去向比较仍按原同层门槛执行。个人资料不随包、不跨 AI 导出。

## 5 结果复盘

只有用户明确同意才在私人档案追加事件，撤回授权即停止读取及写入。保留申请当时的判断、证据版本与日期，之后按项目、季和时间串联面试、候补、录取、拒绝、奖学金、入读。更正保留原记录并标替代关系，冲突待本人确认，未回复不记拒绝。逐项回看“原判断 → 实际事件 → 哪项事实需要复查 → 下次怎么验证”。不得从结果倒推原因、改动官方条件或自动调权。无事先快照只列过程。不进入公共画像、模型训练或默认同步。

## 离线核对

运行 `python3 scripts/pathways.py transcript /path/to/private/input.json`，替换模式和文件。每次一个 JSON 对象，输出到终端。只核对已整理字段，不下载网页或识别 PDF。引用对象含 url、quote、checked（YYYY-MM-DD）、verified（当季原文适用性已人工核实才为 true）。保留输入供回查，日期和链接格式检查不能替代原文验证。

- transcript 最小示例（模拟数据，空数组表示证据未找到）
```json
{"terms":["T1"],"scale":4,"requirements":{"P01":["SQL","微积分"]},"courses":[{"id":"C1","term":"T1","source":"p1","syllabus":"p2","topics":["SQL"],"completed":true,"passed":true,"include":true,"credits":3,"points":3,"scale":4,"major":true,"quant":false}]}
```
  重修标 repeat，low_below 可选。每次修读用不同 id，terms 由早到晚。include 按校规决定。知识点须先统一术语，提供学分单位时统一使用 unit。混合单位的分组不输出 GPA。matches 只列主题证据。可选 checks 走[逐项匹配](prerequisites.md)。
- curriculum 输入 programs 数组，每项含 id、complete 和 courses。每课含引用字段及 id、kind（required/elective）、axis（Statistical/Computational/Biological/Mathematical/Clinical/Informatics/Research/Management）、credits、topic。每项目只输入一条已核路径，完整且无待核课才比较主题集合。
- employment 每次一个项目和岗位，facts 下 cip、stem_list、opt、cpt、job_authorization、sponsorship 各为引用对象。顶层 internship 和 window 各为带 dates 双日期数组的引用对象，分别表示实习期和核实可用期。
- sampling 的 rows 为原 outcomes.csv 行对象数组。edition 指定榜单版次，excluded 为排除校代码数组。schools 按统一学校代码索引，每项含引用字段及 system（US National Universities）、edition、eligible（已核排除条件）、rank（整数，专门院校用 null 并标 specialty_verified）。按匿名代码顺序填配额，输出无个人信息的工作进度。
- feedback 输入 consent 与 events 数组，每项含 id、program、intake、date、source、event（interview/waitlist/admit/reject/scholarship/enrolled），仅输入当前有效事件。可选 snapshots 数组按 program、intake 唯一，包含 date、assessment、version、source。仅展示早于最早事件且结果无冲突的事前判断。脚本只读，离线存档由用户控制。
