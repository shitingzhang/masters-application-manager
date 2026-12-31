"""Credit is a property of institutional records. Recognition is scoped to a program."""
from copy import deepcopy
import json
from pathlib import Path
import unittest

from scripts import pathways


class CreditReview(unittest.TestCase):
    def setUp(self):
        example = Path(__file__).resolve().parents[1] / "examples/prerequisites.json"
        self.data = json.loads(example.read_text(encoding="utf8"))
        self.course, _ = self.data["courses"]
        self.data["courses"] = [self.course]
        self.course["credits"] = 5
        self.check = self.data["checks"][0]
        self.check["approved"] = ["C1"]
        self.decision = self.check["recognition"]["C1"]
        self.check["recognition"] = {"C1": self.decision}
        self.rule = self.check["rule"]

    def report(self):
        return pathways.transcript(**self.data)

    def result(self):
        return self.report()["checks"]["R1"]

    def certificate(self):
        self.course.update(type="certificate", platform="Coursera", provider="platform",
                           credit_basis="noncredit", issuer=None, credit_source=None,
                           credit_id=None, source="Demo certificate")
        # Even an erroneous credit amount and inclusion flag cannot establish credit.

    def policy(self, text, required):
        self.rule.update(credit_required=required, quote=text, minimum=None, unit=None,
                         min_points=None, by=None)
        self.rule["page"]["blocks"]["Math"] = text

    def test_home_credit_does_not_depend_on_delivery_or_role(self):
        for role in ["required", "elective"]:
            for mode in ["online", "in_person", "hybrid"]:
                self.course.update(course_role=role, delivery=mode)
                item = self.result()
                self.assertEqual(item["status"], "证据匹配")
                self.assertEqual(item["candidates"][0]["credit_status"], "earned")
                self.assertEqual(item["candidates"][0]["recognition"], "policy_match")

    def test_certificate_without_credit(self):
        self.certificate()
        self.rule["accepted_types"].append("certificate")
        report = self.report()
        result = report["checks"]["R1"]
        self.assertEqual(result["counted"], [])
        self.assertIn("非学分", result["issues"]["C1"])
        self.assertIsNone(report["review_only"]["overall"]["gpa"])
        self.assertTrue(result["credit_required"])

    def test_catalog_or_certificate_is_not_a_transcript(self):
        for label in ["catalog", "certificate", None]:
            self.course["credit_document"] = label
            self.assertFalse(self.result()["counted"])
            self.assertEqual(self.result()["candidates"][0]["credit_status"], "unknown")

    def test_formal_credit_even_without_numeric_threshold(self):
        self.policy("A linear algebra course for academic credit is required.", True)
        self.certificate()
        self.assertIn("非学分", self.result()["issues"]["C1"])

    def test_silent_policy_and_missing_proof(self):
        self.policy("Linear algebra is required.", None)
        self.assertIsNone(self.result()["credit_required"])
        self.assertFalse(self.result()["counted"])
        self.policy("Credit-bearing linear algebra is required.", True)
        for key in ("credit_basis", "issuer", "credit_source", "credit_id", "unit", "credits"):
            with self.subTest(key=key):
                self.data["courses"] = [dict(self.course, **{key: None})]
                self.assertFalse(self.result()["counted"])

    def test_noncredit_exception_uses_no_credits(self):
        self.certificate()
        self.policy("The named noncredit certificate satisfies this requirement.", False)
        self.assertFalse(self.result()["evidence_only"])
        self.rule.update(accepted_types=["certificate"])
        item = self.result()
        self.assertEqual(item["status"], "证据匹配")
        self.assertEqual(item["evidence_only"], ["C1"])
        self.assertFalse(item["counted"])
        self.assertIsNone(item["credits"])
        self.decision["status"] = "rejected"
        self.assertFalse(self.result()["evidence_only"])

    def test_platform_delivery_with_real_college_credit(self):
        self.course.update(platform="Coursera", delivery="online", provider="external")
        self.assertEqual(self.result()["counted"], ["CR1"])
        self.course["credit_source"] = None
        self.assertFalse(self.result()["counted"])

    def test_community_college_recognition(self):
        self.course.update(provider="community_college", issuer="Example CC")
        for change in (dict(verified=False), dict(conflict=True), dict(status="unknown"),
                       dict(status="rejected"), dict(source=None), dict(scope="other"),
                       dict(field="other"), dict(checked_on="2025-12-01"),
                       dict(intake="Fall 2029"), dict(course_id="C3"), dict(program_id="P02")):
            self.check["recognition"]["C1"] = dict(self.decision, **change)
            self.assertFalse(self.result()["counted"], change)
        self.check["recognition"]["C1"] = dict(self.decision, status="confirmed")
        self.assertEqual(self.result()["candidates"][0]["recognition"], "confirmed")
        self.assertEqual(self.result()["counted"], ["CR1"])

    def test_different_programs_independent(self):
        second = deepcopy(self.check)
        second["id"] = "R2"
        second["rule"]["program_id"] = second["rule"]["page"]["program_id"] = "P02"
        self.data["checks"].append(second)
        checks = self.report()["checks"]
        self.assertEqual(checks["R1"]["counted"], ["CR1"])
        self.assertFalse(checks["R2"]["counted"])

    def test_numeric_requirement_and_contradictions(self):
        self.rule.pop("credit_required")
        self.assertTrue(self.result()["credit_required"])
        self.rule["credit_required"] = False
        self.assertIsNone(self.result()["credit_required"])
        self.assertFalse(self.result()["counted"])

    def test_legacy_approval_does_not_establish_recognition(self):
        self.check.pop("recognition")
        self.assertFalse(self.result()["counted"])
        self.assertEqual(self.result()["candidates"][0]["credit_status"], "earned")
        self.assertEqual(self.result()["candidates"][0]["recognition"], "unknown")
