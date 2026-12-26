"""Deterministic component checks paired to the separate conversational rubric."""
import csv
import unittest
from pathlib import Path
from test_reliability import rule, page, program, case
from scripts import evidence, review, portfolio, analyze

ROOT = Path(__file__).resolve().parents[1]
with (ROOT/"tests/scenarios.tsv").open(encoding="utf8") as f:
    SCENARIOS = list(csv.DictReader(f, delimiter="\t"))


def scenario(i):
    text = "Research is highly recommended"
    req = rule(text, kind="recommended", page=page(text))
    item = dict(id="X", evidence="D1", contribution="访谈", outcome="报告", tags=["工作流"])
    rows = [program(j) for j in (1,2,3)]
    if i == 1:
        return review.prerequisite(req, [], exhaustive=True) == "非必需，官方偏好很高"
    if i == 2:
        gpa = "Minimum GPA 3.0"
        return review.prerequisite(rule(gpa,page=page(gpa)),[],exhaustive=True) == "明确缺失"
    if i == 3:
        return review.prerequisite(rule("Math",page=page("Math")),[]) == "待核实"
    if i == 4:
        return not portfolio.experience([dict(item,tags=["NLP"])],"BMI")[0]["cv"]
    if i == 5:
        return portfolio.experience([item],"HI")[0]["cv"]
    if i == 6:
        return not portfolio.experience([dict(item,contribution=None)],"HI")[0]["cv"]
    if i == 8:
        return review.prerequisite(rule("Math",page=page("Math")),[{"title":"Mathematical Methods"}]) == "待核实"
    if i == 9:
        return review.change(req,dict(req,page=None)) == "待核实"
    if i == 11:
        return "入学前" in evidence.cues("prior to enrollment")
    if i == 12:
        return review.prerequisite(rule("Math",page=page("Math")),[dict(type="job",credit_id="J",evidence="D1")]) != "证据匹配"
    if i == 13:
        return set(analyze.analyze([case(j) for j in range(9)])[0]) == {"status","ladder"}
    if i == 14:
        return review.discover(dict(intake="F",confirmed_at="2025-01-01",mode="只查名单"),"F",[],[])["status"] == "不扩校"
    if i == 15:
        return review.discover({},"F",[],[])["status"] == "先确认偏好"
    if i == 16:
        report = str(portfolio.audit(rows))
        return "截止集中" in report and "推荐人集中" in report
    if i == 18:
        rows = [dict(p,net=v) for p,v in zip(rows,(80000,90000))]
        return "超预算" not in str(portfolio.audit(rows,currency="EUR",fee_budget=200,total_budget=100000))
    # For natural-language gates check presence of policy, not model compliance.
    path, terms = {
        7: ("references/cost-language.md", ["重考计划","入学 enrollment"]),
        10: ("references/materials.md", ["UNKNOWN","保密"]),
        17: ("references/cost-language.md", ["第一题只问当前身份"]),
        19: ("references/audit.md", ["需重审","附件","未执行"]),
        20: ("SKILL.md", ["暂停","整理","不问"]),
    }[i]
    return all(t in (ROOT/path).read_text(encoding="utf8") for t in terms)


class Scenarios(unittest.TestCase):
    def test_matrix(self):
        self.assertEqual([s["ID"] for s in SCENARIOS],[f"{n:02d}" for n in range(1,21)])
        for s in SCENARIOS:
            with self.subTest(prompt=s["模拟申请人问题"]):
                self.assertTrue(scenario(int(s["ID"])))

    def test_review_logs(self):
        from compare_sessions import compare
        base = [dict(ID=r["ID"], 判断="符合", 追问数="0", 证据编号="D") for r in SCENARIOS]
        self.assertEqual(compare(SCENARIOS, [base,base]), [])
        changed = [dict(r) for r in base]
        changed[3]["判断"] = "未决"
        self.assertEqual(len(compare(SCENARIOS, [base,changed])), 2)
        with self.assertRaises(ValueError):
            compare(SCENARIOS, [base,changed[:-1]])
