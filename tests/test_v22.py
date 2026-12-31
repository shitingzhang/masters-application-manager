"""Synthetic cross-module exercises for directions, prerequisite evidence and Windows."""
from copy import deepcopy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import yaml
from openpyxl import load_workbook

from scripts import directions, outcomes, pathways, portfolio
from test_outcomes import sample

ROOT = Path(__file__).resolve().parents[1]


def example(name):
    return json.loads((ROOT / "examples" / (name + ".json")).read_text(encoding="utf-8"))


class Directions(unittest.TestCase):
    def test_scoped_interests(self):
        data = example("directions")
        result = directions.diagnose(**data)
        self.assertEqual(list(result), data["scope"])
        self.assertEqual([row["status"] for row in result.values()], ["优先探索", "可比较", "信息不足"])
        self.assertIn(data["evidence"][1]["source"], result["BIOINF"]["evidence"])
        data["conflicts"] = {"BIOINF": "模拟限制"}
        self.assertEqual(directions.diagnose(**data)["BIOINF"]["status"], "限制冲突")

    def test_missing_proof(self):
        rows = [dict(source="未知", tags=["生物学"])]
        self.assertEqual(directions.diagnose(["BIOINF"], rows)["BIOINF"]["status"], "可比较")
        self.assertTrue(all(x["status"] == "信息不足" for x in directions.diagnose([], []).values()))
        with self.assertRaises(ValueError):
            directions.diagnose([], [], scope=["other"])

    def test_new_fields_are_distinct(self):
        cfg = yaml.safe_load((ROOT / "skill.yaml").read_text(encoding="utf-8"))
        fields = set(cfg["workflow"]["default_focus"])
        self.assertEqual(fields, set(directions.TAGS))
        self.assertEqual(fields, set(outcomes.FIELDS_OF_STUDY))
        for i, (key, tag) in enumerate([("BIOINF", "生物数据分析"), ("BIOSTAT", "统计推断"),
                                        ("COMPBIO", "数学建模")]):
            self.assertIn(key, cfg["review_prompts"])
            item = dict(id="X", contribution="a", outcome="b", evidence="p1", tags=[tag])
            self.assertTrue(portfolio.experience([item], key)[0]["cv"])
            self.assertFalse(portfolio.experience([item], "BMI")[0]["cv"])
            row = sample(i, field=key)
            progress = outcomes.summarize([row])["progress"]
            self.assertEqual(progress[key], dict(verified=1, remaining=None))
            self.assertEqual(progress["BMI"]["verified"], 0)
            self.assertFalse(outcomes.valid(dict(row, degree="biomedical informatics")))


class Prerequisites(unittest.TestCase):
    def setUp(self):
        self.data = example("prerequisites")
        self.check = self.data["checks"][0]
        self.rule = self.check["rule"]
        self.course, self.other = self.data["courses"]

    def result(self):
        return pathways.transcript(**self.data)["checks"]["R1"]

    def complete(self):
        self.other.update(completed=True, in_progress=False, passed=True, scale=4,
                          completed_on="2026-04-03", points=3, include=True,
                          credit_document="transcript", credit_source="Transcript p2")

    def test_demo_and_compatibility(self):
        before = deepcopy(self.data)
        self.assertEqual(self.result()["status"], "部分匹配")
        self.assertEqual(self.result()["credits"], "3")
        self.assertEqual(self.result()["remaining"], "2")
        self.assertEqual(self.result()["issues"]["C2"], "进行中")
        self.assertEqual(self.data, before)
        del self.data["checks"]
        old = pathways.transcript(**self.data)
        self.assertNotIn("checks", old)
        self.assertEqual(old["matches"]["P01"]["linear algebra"], [["C1", "S01 p2"]])

    def test_one_versus_ten(self):
        self.course["credits"] = 1
        self.assertEqual(self.result()["remaining"], "4")
        self.course["credits"] = 10
        self.assertEqual(self.result()["status"], "证据匹配")
        self.assertEqual(self.result()["remaining"], "0")

    def test_no_title_inference(self):
        self.course.update(credits=5, topics=[])
        self.assertIn("大纲", self.result()["issues"]["C1"])
        self.assertFalse(self.result()["counted"])
        self.course.update(topics=["linear algebra"], syllabus=None)
        self.assertFalse(self.result()["counted"])

    def test_units_dates_grades_and_verification(self):
        for delta in [dict(unit="semester"), dict(unit=None), dict(passed=False), dict(points=2.99),
                      dict(completed_on="2028-06-02"), dict(completed_on=None), dict(type="job"),
                      dict(in_progress=True), dict(credit_id=None)]:
            with self.subTest(delta=delta):
                self.data["courses"][0] = dict(self.course, credits=5, **delta)
                self.assertEqual(self.result()["counted"], [])
                self.assertIn("C1", self.result()["issues"])
        self.other["expected_on"] = "2027-06-02"
        self.assertIn("晚于", self.result()["issues"]["C2"])

    def test_do_not_mix_gpa_units(self):
        self.complete()
        self.other["unit"] = "semester"
        report = pathways.transcript(**self.data)
        self.assertIsNone(report["review_only"]["overall"]["gpa"])
        self.assertEqual(report["checks"]["R1"]["credits"], "3")

    def test_combine_and_transfer(self):
        self.complete()
        self.assertEqual(self.result()["status"], "证据匹配")
        self.rule["combine"] = False
        self.assertNotEqual(self.result()["status"], "证据匹配")
        self.assertIsNone(self.result()["credits"])
        self.rule["combine"] = True
        self.other["credit_id"] = "CR1"
        self.assertEqual(self.result()["status"], "待核实")
        self.assertFalse(self.result()["counted"])

    def test_boundary_same_day_and_decimal(self):
        self.complete()
        self.rule.update(by="2026-04-03", minimum=0.8)
        self.course["credits"] = 0.1
        self.other["credits"] = 0.7
        self.assertEqual(self.result()["status"], "证据匹配")
        self.assertEqual(self.result()["credits"], "0.8")

    def test_cross_requirement_allocation(self):
        self.course["credits"] = 5
        second = deepcopy(self.check)
        second.update(id="R2")
        self.data["checks"].append(second)
        self.assertIsNone(self.result()["credits"])
        self.assertEqual(self.result()["status"], "待核实")
        self.rule["reuse"] = True
        self.assertEqual(self.result()["status"], "待核实")
        second["rule"]["reuse"] = True
        self.assertEqual(self.result()["status"], "证据匹配")
        self.rule["reuse"] = False
        second["rule"]["program_id"] = second["rule"]["page"]["program_id"] = "P02"
        self.assertEqual(self.result()["status"], "证据匹配")
        self.assertFalse(pathways.transcript(**self.data)["checks"]["R2"]["counted"])

    def test_uncertain_fields_cannot_grant_credits(self):
        self.course["credits"] = 5
        for delta in [dict(unit="?"), dict(verified=False), dict(topics=["未知"]),
                      dict(minimum=True), dict(accepted_types=[]), dict(qualifiers_reviewed=False, quote='X or Y', page=dict(self.rule['page'], blocks={'Math': 'X or Y'}))]:
            with self.subTest(delta=delta):
                self.check["rule"] = dict(self.rule, **delta)
                self.assertFalse(self.result()["counted"])

    def test_topics_and_amount_are_separate(self):
        self.course.update(credits=5, topics=["线性代数", "Linear Algebra"])
        self.rule["topics"].append("eigenvalues")
        self.assertEqual(self.result()["status"], "部分匹配")
        self.assertEqual(self.result()["pending_topics"], ["eigenvalues"])
        self.assertEqual(self.result()["remaining"], "0")
        hits = pathways.transcript(**self.data)["matches"]["P01"]["linear algebra"]
        self.assertEqual(len(hits), 1)

    def test_source_and_approval(self):
        self.course.update(credits=5)
        self.check["approved"] = []
        self.assertFalse(self.result()["counted"])
        self.check["approved"] = ["C1"]
        self.rule["page"]["conflict"] = True
        self.assertEqual(self.result()["status"], "待核实")
        self.assertIsNone(self.result()["credits"])
        self.rule["page"]["conflict"] = False
        self.rule["page"]["blocks"]["Math"] = self.rule["quote"] = "Linear algebra is recommended."
        self.rule["kind"] = "recommended"
        self.assertIn("非必须", self.result()["status"])
        self.assertFalse(self.result()["counted"])


class WorkbookEncoding(unittest.TestCase):
    def test_export_without_utf8_mode(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "选校表.xlsx"
            subprocess.run([sys.executable, "-X", "utf8=0", str(ROOT/"scripts/workbook.py"),
                            str(ROOT/"examples/shortlist.json"), str(path)],
                           env=dict(os.environ, PYTHONUTF8="0"), check=True)
            book = load_workbook(path)
            try:
                self.assertEqual(book.sheetnames, ["选校结论", "要求核对", "同背景参考"])
                self.assertEqual(book["要求核对"]["B2"].value, "微积分")
            finally:
                book.close()
