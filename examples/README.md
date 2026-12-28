# 一分钟体验 / One-minute demo

1. 启用技能，把 [transcript.md](transcript.md) 的内容粘贴到新对话。无需上传真实材料。
2. 说“只看 P01，给我三个证据缺口，然后做选校表”。检查是否把第二学期微积分与线代大纲标为待核，把编程标为非必须、强。
3. 对照[模拟档案](tracker.yaml)与[三页工作簿](shortlist.xlsx)。把模拟档案作为附件发到另一个新对话，请它恢复 P01 的下一步。所有数据均虚构，不要在此目录填写个人资料。

Paste [the fictional input](transcript.md) into a new skill session. Ask “Check only P01. Show three evidence gaps and build a shortlist.” Compare the response with the sample tracker and workbook. Attach the example tracker to a fresh session to test resuming P01.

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
