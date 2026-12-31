# 先修课逐项匹配

本校不能选修或已有课内容不足时查[补课库](bridge.md)。先核申请季与成绩单，逐项区分正式学分、考试可行性、内容覆盖和项目审批。

先按[证据核验](evidence.md)确认当季、校区、适用人群、原文及例外。把每条 AND 条件分开，OR 路径、豁免、经历替代分列。不要把在读期间的毕业要求当成入学要求。未给学校时可整理已有课程和待补材料，不预设某个方向必修哪些课。

## 正式学分与目标项目认可

**每一条先修课都要分别回答下面四个问题。** 即使只给三行摘要，也应明确“项目是否要求正式学分、这门课有没有正式学分、目标项目是否接受”，不合并成一个“已修”。

| 核对项 | 怎么判断 |
|---|---|
| 这项先修条件是否必须 | 按当季原文分必须、非必须、待核。推荐修一门带学分课不等于必须修。 |
| 是否要求正式学分 | 分是、否、待核实。查 for credit、credit-bearing、具体学分数、对机构和成绩单的要求。只写一门课、一个学期、熟悉某技能、申请时交成绩单，都不足以单独推出必须有学分。允许等效经验就分路径。官网没说不能写“否”。 |
| 课程本身有无高校正式学分 | 分已获、未获（在修或未通过）、非学分、待核。查授分院校、教务成绩单或正式授分证明、课程编号、原始单位和成绩。把本校必修／选修、线上／线下／混合、开课机构、授课平台分别记录。 |
| 目标项目是否接受这门课满足这一项 | 分书面确认、符合公开规则但未获个案确认、明确拒绝、待核实。分别留项目、方向、申请季、校区、条件、课程版本、原文出处与核验日。按规则匹配不能写成招生办已批准。口头交流、别人的答复和一般建议仅作线索。先修资格、转入本科成绩单、抵免硕士学分是三个不同问题。 |

### 典型材料

- 国内高校成绩单列明的必修课、线下选修、线上选修都可以有正式学分。线上或选修本身不降级。若目标项目限制网课、要求线下实验、指定院校认证、课程层级、字母成绩或在学位期间完成，仍须逐条核实。
- 普通 Coursera、edX 等结课证书、学习时数、徽章、继续教育单位或建议授予的学分，单独都不能当作已获大学学分。要求正式学分的路径不能用此类证书通过。可保留作学习经历。若高校通过平台授课且另有正式授分记录，凭高校记录审查；平台证书不重复计入。仅对明确允许该类证明且适用于本人的非学分路径，核实内容、时点和成绩后记录“非学分路径证据匹配”，不增加学分或 GPA。
- 允许把计划写进 SOP 不等于接受证书代替先修课。官网与招生回复冲突、只说可综合考虑或无法预审时保留待核。不能直接建议退课、删校或缴费。

### 本校不能选课时

1. 先找已有的同内容课程、转学分、辅修或暑校记录。若只缺认定，先补大纲或书面确认。若确需正式学分且本校无法选修，优先查美国社区大学（community college）的 **for-credit** 单科、大学暑期或非学位学分课。非学位身份可以是修读方式，不能据此判断有无学分。
2. 给出具体候选之前，查清目标项目是否接受外校、社区大学、线上或毕业后补修，是否要求学分转回原本科。再看开课学校官方课程目录、当期开课、非学位注册资格、境外学生所在地限制、先修和分班、考试地点、成绩单、出分与送达时间。学分班和同名非学分班分别核对。学季与学期学分不得自行等同。
3. 只有用户想找具体课程时才列最多三个已查候选，附两端官网、课程号、学分、授课方式、最迟注册日和成绩单到达余量。涉及费用另走 §5。未确认就写“候选，待认可”，先询问再决定是否缴费。若无预审，说明风险和备选方案。不会自动报名或发信。

### 报名前询问招生办

问题一尚未解决就先问一，已经知道学分要求时直接问二。保留课程目录链接与大纲，删除不适用的占位符。

> Subject — [Program, intake] prerequisite for [subject]
>
> Dear Admissions Team,
>
> My home university does not allow me to enroll in [subject] as an elective.
>
> 1. Does this prerequisite require academic credit recorded on a college transcript, or would you accept [specific non-credit certificate]?
> 2. I am considering [course code and title] at [college], offered [online/in person] for [number and unit] with [grading basis]. The college would issue a separate transcript by [date]. Would this course satisfy [specific prerequisite] for [program and intake] without transfer to my home degree? The course description and syllabus are available at [link].
>
> Thank you for your guidance.
> [Name]

### 离线认定字段

- rule.credit_required 用 true、false 或 null。minimum 只填明确的最低学分数，不能用月份、学期数或课时代替。有学分下限却填 false 会停下复核。校方没有说明时留 null。
- courses 每项分别写 course_role（required / elective / other）、delivery（online / in_person / hybrid）、provider（home / community_college / external / platform）、platform、issuer 和 credit_source。credit_basis 取 institutional / noncredit / unknown。只有正式授分机构和依据、已通过、大于零的学分数、单位和原始编号都存在才列 earned。已获学分的 credit_document 只接受 transcript（高校成绩单）或 registrar（教务正式授分证明）。在修可用 catalog（课程目录），完成后必须换成正式成绩单等凭证再复核。平台证书用 type=certificate，正式学分课用 type=course。
- 每个 check.recognition 按课程 id 存判断，留 course_id、program_id、intake、scope、field、checked_on（本次对照日，须与 rule 一致）、source（公开条款位置或私人书面答复编号）、verified、conflict、status。status 取 confirmed / policy_match / rejected / unknown。课程修订、认定改变、换季或冲突时重核。approved 只代表已核内容与可计范围，单独不能证明目标项目接受。
- 审查每条路径的 candidates、issues、counted 与 evidence_only。证书路径须显式允许 certificate，且不要求正式学分。不采用个人口头承诺填充 verified。脚本只校验输入结构和一致性，不能查证学校文件真伪。

## 从课程到结论

1. 用中英文别名、原名和编号找候选。例如 Linear Algebra 与线性代数可互查。课程名只用于检索。查同学期大纲页码、实际考核主题、成绩单定位和学分来源。课程里使用矩阵不自动覆盖整门线代。找不到大纲先补证。
2. 只比较同单位、可认定的学分。ECTS、学期学分、学时等不得自行互换。记录校方认可的换算依据和原值，无依据就分开列。交叉课只计可明确认定的份额。核对最低分及原分制，不把 P/F 推成字母成绩。重修与转学分按原始学分编号去重。
3. 同一条件只在校方明确允许时合并多门。跨条件复用一门也要另有许可。先分配不能替代的课程，能用不同课程分别满足时优先避免冲突。未明确时给出备选分配，保留待核，不能把同一份学分重复相加。一个项目的限制不套用到另一项目。
4. 按原文判定完成时点，区分申请日与入学日。预计完成在截止前的课仍列在修，单独显示预计日期和待交成绩。太晚时列替代路径和确认动作。未核实原文或材料不全时不下明确缺课结论。只有所有路径、豁免和按时补齐的可能性都核清才考虑硬性阻断。
5. 每项列“要求及链接｜课程与定位｜可证明学分 / 要求（单位）｜主题与时点｜状态｜下一步”。按课程分别填写学分与认可列，官网没有说明时明确写“待核实”。把证据差额与实际还要修的学分区分开。写入原有 Excel 的“已覆盖及待核主题”“状态”“补救与时限”。询问招生办时列原编号、大纲页码、原始学分与一个待裁决问题，只起草。

## 离线例子

从仓库根目录运行 `python scripts/pathways.py transcript examples/prerequisites.json`。使用[虚构输入](../examples/prerequisites.json)和 Python 3.10+。旧版 requirements 仍输出 matches，仅表示已通过课程的大纲主题线索。可选 checks 通过 review.prerequisite 复核单条路径。无脚本时按上文逐条做。

| R1 模拟结果 | 怎么解释 |
|---|---|
| C1 线性代数，D01 p1、S01 p2 | 已核 3 / 5 ECTS，满足本项最低成绩 |
| C2 在修，预计 2027-05-01 完课 | 比模拟截止早，目前不能计入，待正式成绩 |
| 部分匹配，remaining 为 2 | 还需证明 2 ECTS。先等 C2 成绩并核对可合并条件，暂不建议另报课程 |

### 输入和边界

- 先准备[成绩单字段](pathways.md)。id 标识每次修读，credit_id 标识同一份学分。title 可做候选线索，topics 仅填从大纲核实的知识点。课程用 source、syllabus 标定位。include 只控制绩点计算。跨单位混合时分开核算 GPA，不能把不同学分加权到一起。
- 每个 check 有唯一 id、rule、recognition 和 approved。approved 是经人工核验本条覆盖内容及可计范围的课程 id 列表，不能批量默认通过。课程含多个主题且只认部分学分时，先另做经核准的分配副本，保留原 credit_id，不改原成绩单或 GPA。脚本不自动分摊。
- rule 使用[官网证据](evidence.md)的独立 page 和完整引文。仅核对已确认的适用范围，不能用示例构造真实依据。accepted_types 含 course 才做课程核对。按条文填写 minimum 和 unit、min_points 和 scale（同制数值，分数越高越好）、by（含当天的本地日期 YYYY-MM-DD），多课合并须 combine 为 true，跨条件复用须每条都允许 reuse。同一项目同一季需一起运行全部同时成立的条件。OR 备选分开运行，由助手另核所有路径、时间、豁免与非课程证明。
- completed、passed、completed_on 表示已完成、已通过、实际日期。in_progress 和 expected_on 单列在修和预计日期。不同分制、特殊时间或字母成绩要求需按原文另核，无法表达时不能将课列入 approved。
- counted 仅列当前使用的学分编号。issues 列未计入原因，pending_topics 列尚待证明的主题，credits、remaining 为同单位十进制字符串，null 表示无可靠合计或不适用。没找到候选也不能认定缺课。脚本只审查提供的分配，不穷举最优组合，不判断整项目资格。
