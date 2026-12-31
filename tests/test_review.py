"""Synthetic applications only. Run with python -B -m unittest discover -s tests."""
import unittest
from scripts import review as r

RULE = dict(program_id="P01", intake="F", scope="onsite", field="math",
            checked_on="2026-01-10", quote="Two credits in A and B", verified=True,
            url="https://example.org/ms", locator="Requirements", kind="required",
            topics=["A", "B"], minimum=2, unit="credit", accepted_types=["course"])
def snapshot(rule):
    rule["page"] = {k: rule[k] for k in ("program_id", "intake", "scope", "field", "url", "checked_on")}
    rule["page"].update(source_type="official", official_host="example.org", conflict=False,
                        accessible=True, authority_checked=True, applicability_checked=True,
                        context_checked=True, blocks={rule["locator"]: rule["quote"]})
    return rule


snapshot(RULE)
COURSE = dict(credit_id="C1", evidence="D1 p2", topics=["A"], type="course",
              verified=True, conditions_met=True, amount=1, unit="credit", status="completed")
def reviewed_course(course, rule):
    decision = {k: rule[k] for k in ("program_id", "intake", "scope", "field", "checked_on")}
    decision.update(status="policy_match", verified=True, conflict=False, source="Demo policy",
                    course_id=course["credit_id"])
    return dict(course, id=course["credit_id"], credit_basis="institutional", issuer="Example College",
                completed=True, passed=True, credits=course["amount"], credit_source="Transcript p1", credit_document="transcript",
                recognition=decision)


COURSE = reviewed_course(COURSE, RULE)
SECOND = reviewed_course(dict(COURSE, credit_id="C2", topics=["B"]), RULE)
PREF = dict(mode="按背景初筛", intake="F", confirmed_at="2026-01-04")
CANDIDATE = dict(RULE, features=["statistics"], constraints_met=True)
TARGET = dict(school="Sim", program="MS", intake="F", metric="GPA", source="Reddit",
              layer=dict.fromkeys(r.STRATA, "sim"), basis="4.0")
ROWS = [dict(TARGET, locator=f"post{i}", captured_on="2026-01-05", verified=True,
             outcome="录取", value=3.5, person=f"anon{i}") for i in range(10)]
TASK = dict(program_id="P01", action="补课程证明", proof="教务处盖章", kind="补证",
            days=5, due_on="2026-02-10")


class Review(unittest.TestCase):
    def test_official_permission(self):
        rows = [COURSE, SECOND]
        self.assertEqual(r.prerequisite(RULE, rows), "部分匹配")
        self.assertEqual(r.prerequisite(dict(RULE, combine=True), rows), "证据匹配")

    def test_duplicate_transfer(self):
        rule = dict(RULE, topics=["A"], combine=True)
        self.assertEqual(r.prerequisite(rule, [COURSE, COURSE]), "部分匹配")
        self.assertEqual(r.prerequisite(rule, [COURSE, dict(COURSE, amount=2)]), "待核实")

    def test_wrong_evidence(self):
        for update in (dict(type="job"), dict(unit="hour"), dict(verified=False),
                       dict(conditions_met=False), dict(evidence=""), dict(topics="AB")):
            self.assertEqual(r.prerequisite(RULE, [dict(COURSE, **update)]), "待核实")

    def test_absence(self):
        self.assertEqual(r.prerequisite(RULE, []), "待核实")
        self.assertEqual(r.prerequisite(RULE, [], exhaustive=True), "明确缺失")
        self.assertEqual(r.prerequisite(dict(RULE, quote=""), [], exhaustive=True), "待核实")
        self.assertEqual(r.prerequisite(dict(RULE, kind="recommended"), []), "仅建议")
        self.assertEqual(r.prerequisite(RULE, [dict(COURSE, status="in_progress")]), "进行中")

    def test_no_mixing(self):
        for row in (ROWS[0], dict(ROWS[9], intake="G"), dict(ROWS[9], source="GradCafe"),
                    dict(ROWS[9], verified=False), dict(ROWS[9], outcome="Rejected"),
                    dict(ROWS[9], layer=dict(TARGET["layer"], degree="other"))):
            self.assertEqual(r.compare(ROWS[:9]+[row], TARGET, 3), {"status":"样本不足或无可比资料"})

    def test_expanded_window(self):
        self.assertNotIn("median", r.compare(ROWS, dict(TARGET, ladder_level=1), 3))

    def test_comparable(self):
        result = r.compare(ROWS, TARGET, 3.25)
        self.assertEqual(result["difference"], -0.25)
        self.assertEqual(len(result["trace"]), 10)
        self.assertEqual(r.compare(ROWS, TARGET, None), {"status":"待核实"})

    def test_no_expansion(self):
        for pref in ({}, dict(PREF, intake="other"), dict(PREF, mode="暂缓"),
                     dict(PREF, mode="只查名单"), dict(PREF, mode="保留并扩校")):
            self.assertNotIn("matches", r.discover(pref, "F", ["statistics"], [CANDIDATE]))

    def test_reverse_match(self):
        items = [CANDIDATE, CANDIDATE, dict(CANDIDATE, program_id="P02", constraints_met=False),
                 dict(CANDIDATE, program_id="P03", verified=False), dict(CANDIDATE, program_id="P04", intake="Z")]
        self.assertEqual(r.discover(PREF, "F", ["statistics"], items)["matches"], {"P01":["statistics"]})
        pref = dict(PREF, mode="保留并扩校", named_programs=["P01"])
        self.assertFalse(r.discover(pref, "F", ["statistics"], items)["matches"])

    def test_action_merge(self):
        result = r.priorities([TASK, dict(TASK, program_id="P02", due_on="2026-01-30"),
                               dict(TASK, proof="课程说明", days=None)], "2026-01-26")
        self.assertEqual(result[0]["programs"], ["P01","P02"])
        self.assertTrue(result[0]["late"])
        self.assertTrue(result[1]["unknown"])

    def test_urgent_not_hidden(self):
        actions = [dict(TASK, action=str(i)) for i in range(5)]
        self.assertEqual(len(r.priorities(actions, "2026-01-01")), 3)
        self.assertEqual(len(r.priorities(actions, "2026-02-04")), 5)

    def test_changes(self):
        for new in (None, dict(RULE, verified=False), dict(RULE, quote="")):
            self.assertEqual(r.change(RULE, new), "待核实")
        self.assertEqual(r.change(None, RULE), "首次建档")
        self.assertEqual(r.change(RULE, snapshot(dict(RULE, intake="Z"))), "不可直接比较")
        self.assertEqual(r.change(RULE, snapshot(dict(RULE, checked_on="2025-10-01"))), "旧快照不可覆盖")
        self.assertEqual(r.change(RULE, snapshot(dict(RULE, quote=" Three credits "))), "原文变化，需复核影响")
        self.assertEqual(r.change(RULE, snapshot(dict(RULE, quote="  "+RULE["quote"]))), "该条原文未变")

    def test_synthetic_journey(self):
        pid, = r.discover(PREF, "F", ["statistics"], [CANDIDATE])["matches"]
        self.assertEqual(pid, RULE["program_id"])
        self.assertEqual(r.prerequisite(RULE, [COURSE]), "部分匹配")
        self.assertNotIn("median", r.compare(ROWS[:9], TARGET, 3))
        self.assertEqual(r.priorities([TASK], "2026-01-11")[0]["start"], "2026-02-05")
        new = dict(RULE, checked_on="2026-01-12", quote="One credit in A", topics=["A"], minimum=1)
        self.assertIn("需复核", r.change(RULE, snapshot(new)))
        self.assertEqual(r.prerequisite(new, [COURSE]), "待核实")
        self.assertEqual(r.prerequisite(new, [reviewed_course(COURSE, new)]), "证据匹配")
