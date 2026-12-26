"""Synthetic evidence only. No requests or access to existing application files."""
import tempfile
import unittest
from pathlib import Path
from scripts import cases, evidence, portfolio, review
from scripts.analyze import STRATA


def rule(text, **extra):
    d = dict(quote=text, verified=True, url="https://example.org/ms", program_id="S",
             locator="requirements", intake="Fall", scope="MS", field="math",
             checked_on="2025-09-01", kind="required", topics=["A"], accepted_types=["course"])
    d.update(extra)
    return d


def page(text, **extra):
    d = dict(blocks={"requirements": text}, source_type="official", authority_checked=True,
             url="https://example.org/ms", official_host="example.org", checked_on="2025-09-01",
             program_id="S", intake="Fall", scope="MS", field="math", conflict=False,
             accessible=True, applicability_checked=True, context_checked=True)
    d.update(extra)
    return d


def program(i):
    return dict(id=f"P{i}", intake="Fall", track="HI", blocks=["数学"], letters=["R01"],
                deadline=f"2026-10-0{i}T09:00:00+08:00", competition="高", basis="official",
                currency="EUR", fee=50, net=900, pricing_verified=True)


def case(i):
    return dict(school="Sim", program="MS", intake="Fall", metric="GPA", basis="4",
                verified=True, source="Reddit", locator=f"L-{i:08d}", person=f"P-{i:08d}",
                outcome="Accepted", value=3, captured_on="2025-01-01",
                layer=dict.fromkeys(STRATA, "sim"))


class Reliability(unittest.TestCase):
    def test_grades(self):
        text = "A or equivalent experience."
        r = rule(text)
        for p, expected in [(page(text), "A"), (page(text, scope=None), "B"),
                            (page(text, source_type="archive"), "C"), (None, "D"),
                            (page(text, conflict=True), "D"), (page(text, intake="Spring"), "D"),
                            (page(text, official_host="unrelated.org"), "D"),
                            (page(text, accessible=False), "D"), (page("B"), "D")]:
            self.assertEqual(evidence.grade(r, p), expected)
        self.assertEqual(evidence.grade(rule("A"), page(text)), "B")
        self.assertEqual(review.prerequisite(r, [], exhaustive=True), "待核实")
        self.assertEqual(review.prerequisite(dict(r, page=page(text)), [], exhaustive=True), "待核实")

    def test_five_qualifiers(self):
        for text in ("Highly recommended", "Preferred", "Prior to enrollment",
                     "Or equivalent experience", "Applicants generally have"):
            self.assertTrue(evidence.cues(text))
            self.assertEqual(review.prerequisite(rule(text, page=page(text)), [], exhaustive=True), "待核实")

    def test_portfolio(self):
        rows = [program(i) for i in (1,2,3)]
        findings = portfolio.audit(rows, currency="EUR", fee_budget=140, total_budget=1000)
        self.assertEqual({f["reason"].split(" · ")[0] for f in findings},
                         {"申请费合计超预算","竞争风险集中","共同硬缺口","培养方向重复","推荐人集中","截止集中"})
        rows[0].update(net=1100, currency="USD", deadline=None)
        missing = portfolio.audit(rows, currency="EUR", fee_budget=140, total_budget=1000)
        self.assertIn("截止待核实", str(missing))
        self.assertNotIn("超预算", str(missing))
        with self.assertRaises(ValueError):
            portfolio.audit([program(1),program(1)])

    def test_cv(self):
        x = dict(id="X1", contribution_id="I1", evidence="D01", contribution="review",
                 outcome="report", tags=["EHR","验证"], question="why")
        a,b = portfolio.experience([x,dict(x,id="X2")],"BMI")
        self.assertTrue(a["cv"] and a["sop"] and b["duplicate"])
        self.assertFalse(b["cv"])
        self.assertFalse(portfolio.experience([x],"HI")[0]["cv"])

    def test_library(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/"local.sqlite"
            self.assertNotIn("median", cases.library(p,[case(i) for i in range(9)])[0])
            self.assertNotIn("median", cases.library(p,[case(0)])[0])
            for bad in (dict(case(0), value=1), dict(case(0), email="private"),
                        dict(case(0), person="name"), dict(case(0), verified=False)):
                with self.assertRaises(ValueError):
                    cases.library(p,[case(9),bad])
                self.assertNotIn("median", cases.library(p)[0])
            self.assertEqual(cases.library(p,[case(9)])[0]["n"],10)
            self.assertEqual(cases.library(p)[0]["median"],3)


class Preference(unittest.TestCase):
    def test_emory(self):
        text = ("Work or academic experience in the health field and programming experiences "
                "are highly desirable but not required")
        checked = rule(text, kind="optional", page=page(text))
        self.assertEqual(review.prerequisite(checked, [], exhaustive=True), "非必须，程度强")
        self.assertEqual(review.official_preference(dict(checked, page=None)), "待核实")
        self.assertEqual(review.prerequisite(dict(checked, kind="required"), []), "待核实")

    def test_mixed(self):
        text = "Calculus is required. Programming is highly preferred."
        req = rule(text, page=page(text), qualifiers_reviewed=True)
        self.assertEqual(review.prerequisite(dict(req, mandatory_clause="Calculus is required."), [], exhaustive=True), "明确缺失")
        self.assertEqual(review.prerequisite(dict(req, mandatory_clause="Programming"), [], exhaustive=True), "待核实")

    def test_scale(self):
        for wording, level in [("Strongly recommended","强"), ("Highly preferred","强"),
                               ("preferred","中强"), ("recommended","中"),
                               ("encouraged","中弱"), ("not required","未明确"),
                               ("Optional","未明确"), ("not highly desirable","待核实")]:
            self.assertEqual(evidence.preference(wording), level)

    def test_order(self):
        tasks = [dict(program_id="P", action=k, kind=k) for k in ("提升","强偏好缺口","硬缺口")]
        self.assertEqual([a["action"] for a in review.priorities(tasks, "2026-01-01")],
                         ["硬缺口","强偏好缺口","提升"])

    def test_two_columns(self):
        for text,kind,level in [
            ("highly desirable but not required","optional","强"),
            ("preferred","recommended","中强"),
            ("recommended","recommended","中"),
            ("encouraged","recommended","中弱"),
            ("slightly preferred","optional","弱"),
            ("not required","optional",None), ("Optional","optional",None),
            ("Calculus is required","required",None)]:
            r = rule(text, kind=kind, page=page(text))
            self.assertEqual(review.requirement_columns(r), {
                "是否必须":"必须" if kind=="required" else "非必须", "程度":level})
        self.assertEqual(review.requirement_columns(rule("unverified")), {"是否必须":None,"程度":None})
