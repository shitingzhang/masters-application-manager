# 私人履历池

只有用户明确要求按六方向建立逐段经历样本、使用 `/履历池`，或给出本格式的私人文件时启用。一般去向分析见[毕业去向](outcomes.md)。本工具只在本地检查输入和名额，不抓取资料、联系校友或产生申请人录取概率。不要把联系人、真实履历、证据快照或私人工作簿加到技能目录、演示、公共补课库或版本库。

## 分开报告职业履历和待查线索

默认只计主来源为完整公开 CV、个人职业主页、获准查阅的本人 LinkedIn，并已逐段核过的履历。核对全部可见教育和任职后手动填写 `complete_history_checked: true`。它只表示该版本核完，无法证明本人没有省略经历。目标硕士和任职要求精确到月，其他学历缺月、项目更名和版本差异都要明示。

`--include-leads` 单独计算探索结果，其中包含本人 ORCID 或尚未核全其他经历的线索。即使自填 ORCID 的学位和所有任职都列出了年月，也不能单独证明工作史完整。此模式始终返回 `complete: false`。主样本和探索表分别从同一原始文件去重、分配学校名额。两份表交叉，人数不能相加，也不能从探索表直接筛出主样本。归并同源资料后先求各方向可达到的人数，再在该人数下优先覆盖更多学校、保留职业履历和有细节的时间线。每个人只计一次。

## 先确认一条经历能否入池

1. 本人公开的完整 CV、个人主页或本人维护且已获准查看的 LinkedIn 教育及任职详情。只有标题、当前单位、搜索摘要、聚合站、校友宣传页或单个片段不能入池。需要人工查阅 Education 和 Experience 的完整可见部分，查到的每段工作、实习、研究任职和助教经历都要列。在全部经历中剔除志愿、单纯学习和项目参与后，若实际任职只有一段，必须在 `single_role_basis` 中记录证明其为本人完整公开履历的额外依据和位置，人工核对后将 `complete_history_checked` 置为 true。单纯学籍与博士候选人身份记在教育栏。没有明确任职性质的论文、项目、奖项、志愿社团和课程不当成就业经历。本人在经历栏列出的无聘任证据的学会服务、工作组职务和同行评审也保留起止月，标为 `学会与评审服务`，不计就业。
2. 确认已经获得相关硕士学位，有入学月、毕业月、完整授位学校和专业。记录其他公开教育经历及其原始日期粒度。仅有博士、在读、预计毕业、辅修、零散选课和一般数据科学职位均不足。按实际硕士专业归类，不根据博士、岗位或研究主题推测。交叉项目须有明确方向，用 `track_basis` 写明分组依据，区分辅修、证书和主学位，不能沿用课程库检索标签，一人只进入一个方向。
3. 每段任职保留机构、职务、开始月、结束月及可核对的职责摘要。`detail` 写原文可支持的职责或部门。若仅有机构、职称和年月，保留原意，以 `detail_status` 为 `not_listed` 声明原文未列职责，不推断日常工作。资料写 Present 时保留其原意，仅指该版本的状态。日期缺月或版本冲突先留待核实，不能按学期惯例推算。至少一段有明确的硕后任职证据。可用毕业月之后的开始或结束月。同月先后不明。在毕业月或之前开始且只写 Present 的经历不足以证明硕后去向。若本人 LinkedIn 同时明确列出时长，保留 `end` 为 `present`，`confirmed_through` 写实际观察月，`visible_months` 写页面明示的月份数，`end_basis` 同时保留观察月及原始时长（如 `2024-11 核对 May 2024 - Present · 7 mos`）。只有来源、时长和起止月含首月计算一致且确实跨过毕业月，才作为持续任职。观察月不代表离职月。

   本人完整 CV 或主页所列的一段持续任职，也可用明确标注年月、同一人、同一机构和职称的公开雇主页面或会议讲者简介交叉核对。先逐项比对身份与岗位，原始任职起止依据仍为本人资料，保留 `end: present` 及 `month_sources: ["url","url"]`。在 `confirmed_through` 只写该独立材料明确证明其在任的月份，并让 `end_basis` 同时保留该月、机构与职称。岗位内 `dated_role` 需列 `kind`（`dated_employer_profile` 或 `dated_speaker_bio`）、`person_id`、`source`（`additional` 或 `supplement`）、`url`、`month`、`org`、`title`、原文位置 `section` 和人工确认标记 `reviewed: true`。`dated_role.section` 中保留对应机构、完整职称和 YYYY-MM。把独立佐证的完整网址同时记入个人的 `section`，前后以空格或换行隔开，便于与已核资料交叉比对。两种核验方式不可混用。不能用网页访问时间、发表论文或获奖年月代替岗位证明。
4. 按 U.S. News 2027 National Universities 名次 1–100，包含第 100 名的所有并列。以授予目标硕士的校区为准，统一校名别称，不能借主校、医学院合作方或博士学校排名。每人一个稳定代号，跨方向合计每校最多两人，HDS、BMI、HI、BIOINF、BIOSTAT、COMPBIO 各 30 人。达到 180 人至少需 90 所学校。满足学校和方向的计数不保证代表性，不能推断就业率、签证、国籍或工资。
5. 只保留完成核实必需的履历信息及来源。分开存储联系名单，去掉地址、邮箱、照片、电话和多余标识。没有公开资料不等于没有工作，不替人推测空白期。遵守来源的访问限制和使用许可。权限不足时可分析用户获准提供的导出件。

主来源或补充来源为 [ORCID](https://info.orcid.org/documentation/integration-guide/orcid-record/)，仅在用户接受个人主页、学历和任职均为本人公开填写且符合月份要求时作为待核线索或补充证据。核对实际来源标记，`owner_asserted` 为 true，`awarding_entry` 保存原院校、学位及专业表述，`section` 列 Education 和 Employment 及条目位置。只有开始日没有结束日时，平台按持续显示。保留 `present` 并说明是平台日期规则，不能认定核验当天还在该岗。按来源类型分列，不声称已获独立雇主或学校认证。仅限[许可的个人非商业用途](https://info.orcid.org/public-client-terms-of-service/)。

## 确认专业和资料版本

保持学位原文。Stanford 将 Biomedical Informatics 更名为 Biomedical Data Science，有[校方更名说明](https://dbds.stanford.edu/faqs-about-the-biomedical-informatics-name-change-to-biomedical-data-science/)和申请人本人学位依据时可计入 BMI。UW–Madison 的 [2019–20 年目录第 216 页](https://guide.wisc.edu/pdf/2019-2020-spring-grad.pdf#page=216)及 [2022–23 年手册](https://biostat.wiscweb.wisc.edu/wp-content/uploads/sites/1008/2023/03/2022-2023-BDS-GRAD-Handbook.pdf#page=16)明确要求该硕士在生物医学信息学内选定方向。归为 BMI 前必须核实本人适用的学年并记录来源。另可核对 [2018–19 年目录](https://guide.wisc.edu/pdf/2018-2019-spring-grad.pdf#page=195)。[2024–25 年目录](https://guide.wisc.edu/pdf/2024-2025-spring-graduate.pdf#page=238)和 [2025–26 年目录](https://guide.wisc.edu/pdf/2025-2026-fall-graduate.pdf#page=252)已不再明列 BMI。工具仅对前述三份含 BMI 的版本做日期初筛，默认按 8 月至次年 7 月匹配目录学年。按 [UW-1207](https://policy.wisc.edu/library/UW-1207) 复核实际注册学期。重返或变更项目时可填 `requirements_from` 生效月和 `requirements_basis` 证据说明，写明复学、转入或变更项目及可复核出处。学校目录只能证明课程要求，不能充当个人履历或毕业证明。此处是研究方向归组，不据此声称成绩单另记方向。其他学校的同名专业需独立判断。

[JHU 的 Health Sciences Informatics 研究型 MS](https://e-catalogue.jhu.edu/medicine/graduate-programs/health-sciences-informatics-research-ms/health-sciences-informatics-research-ms.pdf#page=1)可归入 HI。[Rice 的 M.Stat. 专业方向](https://www.stat.rice.edu/~dobelman/M.Stat/mstat.specialization.html)中，只有本人明确列出 Bioinformatics, Statistical Genetics, and Biostatistics 的对应方向，才能据此归入生物统计。沿用本人授位原文并附校方链接。对 USF 或 Carnegie Mellon 的 MBA、Brandeis 的 MSBA、Duke 的 MSQM、UCLA 的 MDSH，仅在本人列出对应健康分析或健康数据方向且附授位大学的专业证据时按 HDS 检查。单独缩写不够。UT Austin 的 MSE 需要本人明确列出校方认可的 Computational Biomedical Engineering and Bioinformatics 专业方向，只有“Track 3”或课程名时暂缓。联合项目按有依据的主注册或授位学校计一次，无法区分时不得为符合配额任选学校。

同一个人有多个相关硕士时，选择有明确学位与月份证据的较晚学位，其他学位完整保留在教育栏。不得用博士或岗位为另一个硕士补专业。主学位直接属于六方向之一时按主学位计。例如生物统计硕士的公共卫生数据科学专门方向列出生统，同时保留专门方向。主学位未直接对应时，可依据本人列明且学校有正式课程依据的专门方向归类。Health Analytics、Clinical Informatics 等相关方向要保留原名、写明 `track_basis` 并给出学校的 `program_source`。涉及商学院或管理学位须注明。院系名、研究兴趣和论文题目不能证明具体分轨。为陈述正式方向、选项或专门项目必须有该校网页依据。脚本对少数容易混淆的项目另查校名和域名，不能取代人工核对。联合学位保持同一规则，Bioinformatics and Computational Biology 归 COMPBIO，Biomedical and Health Informatics 归 BMI，每人只计一次。毕业后读博或晋升不证明硕士直接带来了该结果。

班级名单和毕业名册可能同时有多名毕业生，不能作为身份去重依据，也不能代替个人工作履历。学校明确列出正式授位月份时，可在 `additional` 或 `supplement` 提供名册，设置 `award_month_source` 指向相应字段，并把它放在 `month_sources` 的第二位。以校方名册的授位月计算硕后时间，个人教育栏所写学习结束月份另存。只有典礼日期、候选资格或在读名录时，不据此填写个人授位月。使用 `program_source` 作为授位依据时仍要填写 `award_registry`。任职的持续状态若标明根据 ORCID，必须同时将该段的第二个日期来源指向对应本人档案。

对两份本人资料使用 `additional` 或 `supplement`，逐项核对明确的结束年月与后续任职。资料之间若仅为旧版未填结束月而新版明确补齐，记录依据和两版差异。学位以校方授位名册和本人教育栏为依据。任职以同一人内容更完整的职业资料为主，精确到月的职级分段优先于学术档案中的合并期。完整职业资料与自填学术档案月份不同，要保留另一版的具体时间和选择理由，并说明没有独立证明哪一版错误。同等完整的材料相互矛盾且无法确定采用依据，或同一份资料内部起讫月冲突时先暂缓。目标硕士以外的教育差异也要标明。不要将个人资料中的最早一条经历称为人生第一份工作，也不要把未披露的月份解释为失业。学校的项目链接使用大学 `.edu` 官网，只用于专业复核，不能拿来判定两份个人履历是否同人。

[Rutgers Health 的健康信息学 MS](https://catalogs.rutgers.edu/generated/shp_2325/pg183.html)按[校方 IPEDS 说明](https://irds.rutgers.edu/IPEDS_page.html)与 New Brunswick 合计。共同使用的统计口径页无法证明两名学生为同一人，也不证明授位日期。

[明尼苏达大学公共卫生数据科学 MPH](https://www.sph.umn.edu/academics/graduate/mph/data-science/)从 [2022 年秋季](https://www.sph.umn.edu/news/school-of-public-health-launches-new-public-health-data-science-mph/)开始招生，[首届于 2024 年毕业](https://advances.umn.edu/fall-2024/expanding-our-depth-breadth-and-reach-2024/)。本人使用 Data Science 简称时，须有该项目链接和个人主修依据。生物统计辅修不能充当第二个主修。若在读结束与授位日期不同，分列来源，存在未解的时间冲突时暂缓。

### 月份证据

将目标硕士的入学月、授予月，以及各段任职的开始、结束日期按顺序记在对应的 `month_sources` 数组中。数组中的值是本人记录里的链接字段名，可用 `url`、`additional` 或 `supplement`。只有另附实际授位名册并在 `award_registry` 写明授位批次、名单位置后才能用 `program_source` 指明毕业年月，普通项目页不能证明个人学位。名册不能作为入学或任职的月份来源，也不能将同一网址写到其他链接字段绕开核查。未填数组默认引用主来源。辅助来源补月时必须保留相应链接，不能拼写未给出的月份。标明 `months_inferred: true` 时直接暂缓。保留明确写出推算的叙述也可能触发暂缓，机器检查不能证明日期确实出现在资料中。

其他教育的标准记录格式为 YYYY-MM 至 YYYY-MM。只给年份、缺月或资料冲突须标 `education_caveat`，网页支持单独筛除。保留在校教学参与、课程反馈及无薪服务的记录，这些记录不能单独证明硕士毕业后的任职。统计项 `after_graduation` 是所有有明确毕业后年月的经历行，含重叠任职和服务参与。

## 本地检查

```powershell
python -X utf8 scripts/alumni.py "../private/alumni.json"
```

输出仅有进度和问题分类。没有随包附送真实履历。下列示意行和排名均为虚构，只说明字段。请把核验结果放在技能目录外。日期为 ISO，所有证据链接须用 HTTPS。

```json
{
  "ranking": "U.S. News 2027 National Universities",
  "ranking_sources": ["https://example.org/fictional-list"],
  "ranks": [[88, "Fictional College"]],
  "checked": "2026-12-29",
  "people": [{
    "id": "P9001",
    "person_key": "fictional-person-a",
    "kind": "cv",
    "url": "https://example.org/sample-a.pdf",
    "section": "Education p.1 / Positions pp.1–2",
    "reviewed": true,
    "awarded": true,
    "complete_history_checked": true,
    "school": "Fictional College",
    "rank": 88,
    "track": "BIOSTAT",
    "degree": "MS in Biostatistics",
    "from": "2022-09",
    "grad": "2024-05",
    "education": "2018-09 – 2022-06 BS in Mathematics, Example College",
    "roles": [
      {"org": "Fictional College", "title": "Teaching Assistant", "start": "2023-09", "end": "2023-12", "detail": "批改作业"},
      {"org": "Example Institute", "title": "Analyst", "start": "2024-07", "end": "present", "detail": "维护分析报表"}
    ],
    "note": "虚构示例"
  }]
}
```

- `kind` 取 cv、personal、linkedin。额外来源填 `additional`。先人工核实名录版本、专业、姓名别称、资料完整度和学位授予情况，再将 `reviewed` 和 `awarded` 分别置为 true。脚本只核对所提供的排名表和字段，无法替你证明真实性，也不能自动识别所有别名。发现疑点给 `flag` 写非空原因。
- 用同一 `person_key` 关联同一个人的多份资料。先人工合并不同版本和补充经历。完整与缺项记录都参与身份关联。程序按编号、本人代号、规范化链接或一致的多段履历合并重复项。同人记录涉及暂缓、指向不同大学、方向、入学月、毕业月份或同岗重叠但不一致的任期时要复查。冲突组暂不入池。学校名额冲突时会尝试调配给仍缺样本的方向。
- 即使只看一个方向，也先对全池执行身份和名额检查，再筛选显示。先报 `counts`、`gaps`、`schools`、`largest_school`、`segments` 和 `held`。任职分段允许重叠，`after_graduation` 含延续到毕业后的已结束任职，不等于首次就业数。只有正式样本六个方向均满足目标时 `complete` 才为 true。
- 只在另行要求时才可用 `--award-month-only` 观察缺入学月的影响。此模式 `mode` 为 `exploratory`，仅 `exploratory_quota_met` 反映测算，`complete` 始终为 false。其结果单列，不得替代正式样本。不要把历史匿名试点、求职线索、项目官网就业概览或测试数据并入正式人数。

### 硕后任职筛选

`post_roles` 是可选索引。每个编号对应原始 `roles` 数组里从 0 开始的下标。只有明确延续到毕业月以后或在毕业月以后开始的任职和实习才入选。包括教学、助研和博士后等岗位。服役、志愿服务、无薪科研参与、仅有学生身份的研究训练、未能证实为任职的学生创业项目和单纯课程参与仍可保留在经历表。任职数不能视作全职就业人数。修改履历后移除旧索引，或调用 `post_role_index(people)` 重新生成。带索引的文件须与逐段原文一致。

西北大学 MPH 需本人明确列出 Data Science Concentration 才可归入 HDS。请按毕业年份对照[学位目录](https://catalogs.northwestern.edu/tgs/public-health/public-health-mph/public-health-mph.pdf#page=1)和 [PUB_HLTH 360-1 的说明](https://catalogs.northwestern.edu/tgs/courses-az/pub_hlth/)，保留原始学位名称并写明方向判断依据。通用 MPH 或单门课程不适用。

### 容易混淆的材料

- 学校毕业名册若直接支持授位月，`award_month_source` 必须指向该页，`award_roster` 记录 `school`、`month`、`source` 和 `entry`（姓名所在页的授位批次或图例）。核对 `program_source` 的学校域名、册子年份和具体授位月份。名单上出现过姓名本身不足以证明授位月，典礼日期也不等同于授位日期。
- George Washington University 的 Health Data Science 硕士即使写 Applied Bioinformatics 方向也只归入 HDS。该校独立 Bioinformatics 学位可单独归入 BIOINF。
