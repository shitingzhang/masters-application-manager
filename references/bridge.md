# 在中国补修美国社区大学学分课

用 `/补课库` 核对有记录的补课机会。先查申请人已有学分与当季项目条款，缺什么再查什么。项目列表是六个方向的代表样本，不是择校推荐。此处的项目编号与个人档案中 P01 等编号分开，先核学校、学位、方向及申请季。

## 先判断是否需要补课

1. 本校必修和选修都可能取得正式学分。另列线上、线下、混合方式。记录授分学校、课程性质、授课方式、学分制、学分数、成绩和正式成绩单。已有合格课程时先核对大纲、范围、学时、最低成绩和完成日期。
2. 区分必须、视路径而定、能力证明和建议。项目明确要求正式学分时，未获高校授分的 Coursera、edX 等平台证书只记录学习经历。高校通过平台正式授分时，以该校成绩单为据。若项目另有证书通道，按所列认证方式和适用范围处理，不能改写成高校学分。
3. 开课学校可授予学分，目标项目仍要决定是否满足具体先修。申请先修与入学后转学分分别询问。按[逐项匹配](prerequisites.md)记录接受、拒绝或未知及原始证据。补课库的任何对照都不能更新个人录取资格或直接标记 approved。
4. 用户转述的招生沟通只用于定位特定项目和申请季。不能用一位招生人员的答复推断全校、其他学院或下一年度政策。保存正式答复时记下学校、项目、申请季、课程、授课方式和对应哪项要求，不留非必要个人信息。

## 如何查课

使用 Python 3.10 或以上，从本技能根目录运行。下列命令全程离线，导出目标须为新文件。省略日期时按运行当天筛选。历史演示用资料核对日，实际申请应换成计划日期。

```bash
python -X utf8 scripts/bridge.py --list
python -X utf8 scripts/bridge.py --program UW-BHI --keyword Python --max-usd 1500 --on 2026-12-29
python -X utf8 scripts/bridge.py --program UW-BHI --topic "程序设计至少两门" --keyword SQL --include-excluded --on 2026-12-29
python -X utf8 scripts/bridge.py --program BU-BS --keyword MAT219 --term 2027SP --on 2026-12-29
python -X utf8 scripts/bridge.py --provider CSM --china-exam --on 2026-12-29
python -X utf8 scripts/bridge.py --excluded
python -X utf8 scripts/bridge.py --draft --program UW-BHI --course DA-CIS40 --section 47836 --on 2026-12-29
python -X utf8 scripts/bridge.py --html bridge-2027.html
python -X utf8 scripts/bridge.py --sqlite bridge-2027.sqlite
```

- `--excluded` 列出因到校或资料冲突而剔除的班次。`--include-excluded` 同时列出与目标要求不符的课程对照。两者用途不同。日期已过的班次默认隐藏，用 `--include-closed` 查历史记录。
- `--china-exam` 只保留有具体证据表明能在中国完成考试的班次。结果为空时如实说明。境外报名资格、授课平台、时差、实验材料、考试和监考须逐班核实。开课日并不保证仍能报名。
- `--draft` 只生成英文草稿。请核实具体班号、招生季、项目路径和要抵的课程。相同开课日可能有不同结束日，用 `--term`、`--section` 缩小范围，发送前检查对应班次。核对项目对技能证明与建议课的表述。
- 交互页可试算组合费用。预选只保存在当前页面，刷新清空。同门换班只保留一个时段。冲突检查覆盖库内已知同步上课时段和部分先修关系，不能替代教师确认或校方系统排课。

## 2026-12-29 核对范围

[结构化资料](../resources/bridge.json)覆盖 2027 年春季与部分夏季。76 门课，132 个班次或时段，7 组暂时排除。EICC 的 ONLN 是同起止日的时段汇总，不能当作某一个班，也不代表无考试。19 个项目有 60 条要求和建议，512 行课程对照含不匹配、准备性及部分覆盖。没有逐门项目批准，也没有已确认能在中国考试的具体班次。无对照的项目不自动新增缺口。

| 授课学校 | 境外资格线索 | 收费及复核 |
| --- | --- | --- |
| [College of San Mateo](https://www.smccd.edu/international/gol/) | 有在中国学习的实例。学区规定纯网课需提供[远程参与方案](https://smccd.edu/admissionsandrecords/instructionalmethods.php)。 | GOL 每学期学分 441 美元，春季截止见[申请页](https://www.smccd.edu/international/admission.php)。确认具体课程、平台及监考。 |
| [Foothill 和 De Anza](https://applyinternational.fhda.edu/apply/) | 可申请 Online-Only，核对境外成绩单、分级和校区。 | 每学季学分 284 美元，每次申请 75 美元。换校区须重报。核[Foothill](https://www.foothill.edu/cashier/fees.html)与[De Anza](https://www.deanza.edu/cashier/fees.html)各自费用和豁免。 |
| [Eastern Iowa Community Colleges](https://eicc.edu/admission-aid/applying-enrolling/process/international/) | 通过国际生的境外在线路径核非学位单修。 | [网课学费](https://eicc.edu/admission-aid/paying/tuition-fees/)每学期学分 230 加 3 美元。教材方案另计 23 美元，核有无例外及退出日期。 |
| [Rio Salado College](https://www.riosalado.edu/start-rio/international-education/international-enrollment-nonimmigrant-visa-holders) | 向国际处确认本人所在地和在中国考试的方案。 | 按州外网课每学分 253 美元估计，另有 15 美元注册费。留意[付款时间](https://www.riosalado.edu/start-rio/earn-degree/step-4-make-payment-arrangements)。 |

费用以美元和学校当地日期计。先报学分制和按学分收费，再报强制并修、申请费、季度费用、教材及未知的保险、监考、设备和邮寄等。学季学分不能直接当作学期学分。课程价格上限含并修，其他支出单列。

## 项目条款怎样影响决定

- [UW Biomedical and Health Informatics](https://bime.uw.edu/bime-admission-requirements/) 有两门编程要求，SQL 不计。不要把一门课的两个开课时段重复计数。学校另有经认证的非传统课程通道，要逐条核实。
- [Boston University Biostatistics](https://www.bu.edu/sph/education/degrees-and-programs/ma-ms-programs/master-of-arts-ma-in-biostatistics/) 要一年微积分含多元部分及完整一学期线性代数。网上课程须核授分与同校面授学分相同、字母成绩等条件。EICC 的 MAT-219 只对应多元部分，春季面授对照不能代替整套先修或项目确认。
- [Rochester Biostatistics](https://www.urmc.rochester.edu/biostat/gradprograms/faq) 提及社区大学补课路径，强调成绩和成绩单。普通网课证书不能自动替代正式修课证明。不要将此结论套用到 UW。

- [明尼苏达大学生物统计硕士](https://www.sph.umn.edu/academics/graduate/ms/biostatistics/admissions/)列出三学期微积分含多元及一学期线代。[FAQ](https://www.sph.umn.edu/academics/graduate/ms/biostatistics/faq/)允许在目的陈述中说明社区大学或 Coursera 的学习计划和预计完成时间，未直接批准普通证书或特定课程。中国等国际学历申请 MS 须在提交 SOPHAS 时备好 WES 评估。
- [UNC Charlotte 数据科学与健康分析](https://dsha.charlotte.edu/admissions/overview/masters-science/)把课程按方向列作建议，[FAQ](https://dsha.charlotte.edu/overview/frequently-asked-questions/)明确推荐社区大学，并把数学课列作要求。两方向都建议相关学科经历。请核对微积分与编程对健康服务结局方向是否适用。校方建议在第一学期开课前补完，以免限选。此项目仅作政策对照，前百院校限制用于独立的私人履历池。

[UC Davis 健康信息学硕士](https://health.ucdavis.edu/phs/academic/mhi/admissions)已宣布暂停 2027–28 学年招生。虽列有先修课例子，此项目未列入本期可查询的 19 个代表项目。不要凭往年课表建议为此季缴费。

## 维护

核对 `providers` 的申请、学费、成绩单和证据网址，逐条更新 `courses[].offerings` 的日期、脚注、时区、考试和排除项。增加同步班时复查两地夏令时及互相指向的冲突班号。检查 `programs[].slots` 的层级、例外、课程标签和英文提问 `ask_en`后运行测试，重新导出。时间戳只在重新核实后修改。

SQLite 先查 `providers`、`courses`、`offerings` 和 `prices`。用 `requirements` 查全部要求，再看 `matches` 或 `program_courses`，避免内连接漏掉没有候选的条件。`inquiry_topics` 给出逐项英文问法，草稿不假定同一门课能抵两项。用 `exclusions` 核对不可用的班次。筛选学段、时段与项目时，按课程去重后再算课费。
