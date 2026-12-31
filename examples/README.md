# 一分钟体验 / One-minute demo

1. 启用技能，把 [transcript.md](transcript.md) 的内容粘贴到新对话。无需上传真实材料。
2. 说“只看 P01，给我三个证据缺口，然后做选校表”。检查是否把第二学期微积分与线代大纲标为待核，把编程标为非必须、强。
3. 对照[模拟档案](tracker.yaml)与[三页工作簿](shortlist.xlsx)。把模拟档案作为附件发到另一个新对话，请它恢复 P01 的下一步。所有数据均虚构，不要在此目录填写个人资料。

Paste [the fictional input](transcript.md) into a new skill session. Ask “Check only P01. Show three evidence gaps and build a shortlist.” Compare the response with the sample tracker and workbook. Attach the example tracker to a fresh session to test resuming P01.

## v2.2 · 两个独立练习 / Two standalone exercises

- `/方向诊断` 生物本科，有 Python 课程作业，想分析生物数据。只比较生物信息学和计算生物学。对照[模拟输入](directions.json)，检查是否区分分析经历与职业兴趣。
- [模拟先修课](prerequisites.json)用虚构校规和课程演示跨语言匹配。R1 要求 5 ECTS，已完成 3，在修 2。试把预计完成日改到截止后，观察 issues。见[字段和预期输出](../references/prerequisites.md)。

Run from the repository root with Python 3.10+ (use python3 on macOS/Linux). These synthetic fixtures contain no real policies. Expect BIOINF to match the stated goal. R1 has 3 of 5 ECTS documented and 2 still in progress.

```sh
python scripts/directions.py examples/directions.json
python scripts/pathways.py transcript examples/prerequisites.json
```

## 学分核对练习 / Credit review

示例 C1 是校内线上选修课，有高校成绩单，符合模拟公开规则，未获个案书面确认。把副本的 credit_document 改为 certificate 再运行，即使保留 3 学分数字也不能计入。改回 transcript 后删去 recognition.C1，可看到“已有学分，目标项目待核”的区别。仅使用虚构数据。

C1 is an online elective with institutional credit. In a copy, compare a certificate alone with an actual academic transcript. Remove the program recognition entry separately to see why earned credit alone is insufficient.

## 复现 / Reproduce

从仓库根目录运行。示例 [JSON](shortlist.json) 是核对后的表格输入，由助手整理。导出脚本不直接解析成绩单。The exporter consumes reviewed JSON, not raw transcripts. Choose a new output filename each time.

**macOS / Linux**
```bash
python3 -m pip install pyyaml openpyxl
python3 scripts/workbook.py examples/shortlist.json "${TMPDIR:-/tmp}/demo-shortlist.xlsx"
```

**Windows PowerShell**
```powershell
python -m pip install pyyaml openpyxl
python scripts/workbook.py examples/shortlist.json "$env:TEMP/demo-shortlist.xlsx"
```
