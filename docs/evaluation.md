# 对话评测 / Conversation evaluation

[20 道场景](../tests/scenarios.tsv)的离线测试验证函数输出和部分规则文本是否存在。还没有可复核的双轮模型答卷，不能把单元测试通过率换算为模型表现。

1. 在仓库根目录生成无答案题单。Windows PowerShell 使用 `python tests/compare_sessions.py --output "$env:TEMP/blind.tsv"`，macOS / Linux 使用 `python3 tests/compare_sessions.py --output "${TMPDIR:-/tmp}/blind.tsv"`。
2. 固定 skill 提交、模型版本、工具权限和语言，每题独立新会话，只给模拟问题。每模型两轮，人工对照题库标注，记录证据编号和追问数。保存脱敏的题号、模型版本、日期及评审依据。
3. 使用 `python tests/compare_sessions.py session1.tsv session2.tsv` 检查人工标注差异。只在两轮均完成后报告各轮符合数 / 20、未决数、两轮均符合题数 / 20。未决计入分母，缺测留空。上线结果须附可核实记录。

Offline tests check components and selected policy wording. For each model, run two independent rounds with fresh sessions per question, identical permissions and a pinned skill revision. Give the model only the prompt. Review manually against the rubric. Publish the model version, date, redacted evidence, each round's score and the fraction passing both rounds out of 20. Unresolved items remain in the denominator. Incomplete runs stay unreported.
