"""No network calls or personal data. Verify the policy and registration boundary."""
import json
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import bridge

SNAP = "2026-12-29"


class Catalog(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = bridge.load()
        cls.courses = {c["id"]: c for c in cls.data["courses"]}
        cls.rows = list(bridge.matrix(cls.data))

    def test_remote_option_does_not_guarantee_testing_from_china(self):
        self.assertEqual(self.select(keyword="45593")[0]["offerings"][0]["exam"], "remote_option")
        self.assertFalse(self.select(provider="CSM", china_exam=True))
        self.assertIn("SQL", self.checks("UW-BHI", "CSM-CIS132")[0]["notes"])
        self.assertTrue(all(m["notes"] for m in self.rows))
        self.assertFalse(any("同校" in m["notes"] for m in self.rows if m["status"] == "exclude"))

    def test_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "补课.html"
            extended = json.loads(json.dumps(self.data))
            extended["courses"][0]["note"] = "</script><i>未核</i>"
            bridge.export_html(extended, path)
            self.assertRaises(FileExistsError, bridge.export_html, self.data, path)
            page = path.read_text(encoding="utf-8")
            self.assertNotIn("__BRIDGE_DATA__", page)
            self.assertNotIn("</script><i>", page)
            data = json.loads(page.split('id="payload">', 1)[1].split("</script>", 1)[0])
            self.assertEqual(data["matrix"], self.rows)
            self.assertTrue(all(c["pricing"] == bridge.fees(self.data, c) for c in data["courses"]))
            self.assertNotIn("<script src", page.lower())

    def select(self, **kwargs):
        kwargs.setdefault("on", SNAP)
        return bridge.query(self.data, **kwargs)["courses"]

    def checks(self, p, c):
        return [r for r in self.rows if r["course"] == c and r["program"] == p]

    def test_no_false_acceptance(self):
        self.assertEqual(set(self.data["tracks"]), {p["track"] for p in self.data["programs"]})
        self.assertTrue(all(r["course_approved"] is None and r["recognition"] == "unknown"
                            for r in self.rows))
        self.assertFalse(self.select(china_exam=True))
        self.assertFalse(self.select(program="PITT-HI"))
        self.assertTrue(all(r["status"] == "prep" for r in self.rows if r["program"] == "NYU-BI"))

    def test_uw_restrictions(self):
        self.assertEqual(self.checks("UW-BHI", "CSM-CIS132")[0]["status"], "exclude")
        found = self.select(program="UW-BHI", course_id="DA-CIS40")
        self.assertEqual(len(found), 1)
        self.assertEqual(len(found[0]["offerings"]), 2)
        self.assertIn("两门", found[0]["checks"][0]["scope"])
        self.assertNotIn("R 或 Python", str(self.checks("HMS-BMI", "CSM-CIS256")))

    def test_coverage(self):
        self.assertEqual(self.checks("UM-HDS", "DA-MATH11")[0]["status"], "partial")
        self.assertIn("网课", self.checks("UM-HDS", "FH-MATH1C")[0]["notes"])
        self.assertIn("241022", self.checks("BU-BS", "EICC-MAT-219")[0]["notes"])
        self.assertEqual(self.checks("BU-BS", "FH-MATH2B")[0]["status"], "partial")
        self.assertEqual(self.checks("BU-BS", "RIO-MAT225")[0]["status"], "comparator")
        self.assertIn("一年", self.checks("BU-BS", "EICC-MAT-210")[0]["scope"])
        self.assertEqual(self.checks("UIC-HI", "EICC-MAT-156")[0]["status"], "exclude")
        self.assertEqual(len(self.checks("UIC-HI", "EICC-HSC-113")), 1)
        self.assertEqual([r["status"] for r in self.checks("JHU-BI", "EICC-CHM-132")],
                         ["partial", "partial"])

    def test_pricing(self):
        for code, cost in [("CSM-CIS117", 1764), ("EICC-CIS-189", 699), ("EICC-MAT-219", 932),
                           ("DA-CIS40", 1278), ("RIO-MAT225", 759), ("FH-MATH2B", 1420)]:
            self.assertEqual(bridge.fees(self.data, self.courses[code])["subtotal_usd"], cost)
        self.assertEqual(bridge.fees(self.data, self.courses["DA-CIS11"])["required_courses_usd"], 1846)
        self.assertFalse(self.select(course_id="DA-CIS11", max_usd=1845))
        for bad in (-1, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                self.select(max_usd=bad)

    def test_planned_and_conflicting_policies(self):
        p = {r["id"]: r for r in self.data["programs"]}
        self.assertIn("不能推定", p["UMN-BS"]["mooc"])
        self.assertIn("两处措辞不同", p["CLT-DSHA"]["rule"])
        self.assertEqual(self.checks("UMN-BS", "EICC-MAT-219")[0]["status"], "review")
        self.assertTrue(all(x["strength"] == "conditional"
                            for x in self.checks("CLT-DSHA", "EICC-MAT-210")))
        self.assertTrue(self.checks("CLT-DSHA", "EICC-MAT-210"))
        self.assertFalse(any(x["course_approved"] for x in self.rows))

    def test_english_keywords(self):
        for key in ("multivariable calculus", "multivariate calculus", "多元微积分"):
            self.assertEqual(self.select(program="BU-BS", keyword=key)[0]["id"], "EICC-MAT-219")

    def test_search(self):
        self.assertEqual({x["tag"] for x in self.select(keyword="Python")},
                         {"python", "python_structures"})
        self.assertEqual({x["tag"] for x in self.select(keyword="SQL")}, {"database"})
        self.assertEqual(len(self.select(keyword="49209")[0]["offerings"]), 1)
        self.assertFalse(self.select(keyword="40284"))
        self.assertEqual(self.select(keyword="41155")[0]["offerings"][0]["exam"], "local_required")
        self.assertEqual(self.select(term="2027SU", keyword="CIS-189")[0]["offerings"][0]["start"],
                         "2027-05-24")
        self.assertEqual(len(self.select(keyword="CSC-110")[0]["offerings"]), 5)

    def test_dates(self):
        self.assertTrue(self.select(provider="CSM", on="2027-01-01"))
        for after in ("2027-01-02", "2027-01-20"):
            self.assertFalse(self.select(provider="CSM", on=after))
        self.assertFalse(self.select(provider="DA", on="2027-04-06"))
        self.assertTrue(self.select(provider="RIO", on="2027-03-30"))
        self.assertFalse(self.select(on="2036-01-01"))
        for bad in ({"term": "bad"}, {"track": "HI", "program": "BU-BS"}, {"on": "bad"}):
            with self.assertRaises(ValueError):
                self.select(**bad)

    def test_draft(self):
        letter = bridge.inquiry(self.data, "UW-BHI", "DA-CIS40", section="49209", on=SNAP)
        self.assertIn("crn=49209", letter["program_draft"])
        self.assertNotIn("47836", str(letter))
        self.assertFalse(letter["sent"])
        eicc = bridge.inquiry(self.data, "GW-HDS", "EICC-CIS-189", term="2027SU", on=SNAP)
        self.assertIn("2027SU-ONLINE", str(eicc))
        self.assertNotRegex(str(eicc), r"[\u4e00-\u9fff]")
        with self.assertRaises(ValueError):
            bridge.inquiry(self.data, "UW-BHI", "DA-CIS40", china_exam=True, on=SNAP)

    def test_questions_are_specific(self):
        for p, c, expected in (("UW-BHI", "CSM-CIS117", "one of the two"),
                               ("UMN-BS", "EICC-MAT-210", "three-semester calculus"),
                               ("CLT-DSHA", "EICC-MAT-156", "first semester"),
                               ("JHU-BI", "EICC-CHM-132", "count twice")):
            target = bridge.inquiry(self.data, p, c, on=SNAP)["program_draft"]
            self.assertIn(expected, target)
            self.assertNotIn("[specific prerequisite]", target)
            self.assertNotRegex(target, r"[\u4e00-\u9fff]")
        self.assertIn("catalog.collegeofsanmateo.edu", bridge.inquiry(
            self.data, "UW-BHI", "CSM-CIS117", on=SNAP)["program_draft"])
        target = bridge.inquiry(self.data, "JHU-BI", "EICC-CHM-132",
                                on=SNAP, topic="一学期有机化学")["program_draft"]
        self.assertIn("organic chemistry", target)
        self.assertNotIn("biochemistry", target.split("Would this")[1])
        with self.assertRaises(ValueError):
            bridge.inquiry(self.data, "UMN-BS", "RIO-MAT225", on="2027-05-17",
                           include_closed=True, section="24916")

    def test_topic_and_alternative_names(self):
        self.assertFalse(self.select(keyword="SQL", program="UW-BHI"))
        self.assertTrue(self.select(keyword="SQL", program="UW-BHI", include_excluded=True))
        self.assertEqual(self.select(keyword="49759")[0]["id"], "DA-CIS11")
        self.assertEqual(self.select(keyword="MAT 219")[0]["id"], "EICC-MAT-219")
        self.assertNotIn("CSM-CIS121", [c["id"] for c in self.select(keyword="AI")])
        with self.assertRaises(ValueError):
            bridge.inquiry(self.data, "UW-BHI", "CSM-CIS132", include_excluded=True, on=SNAP)
        query = self.select(provider="RIO", on="2027-04-26")[0]["offerings"][0]
        self.assertEqual(query["remaining_starts"], ["2027-04-26"])
        self.assertIn("useful preparation", bridge.inquiry(self.data, "NYU-BI", "DA-CIS40", on=SNAP)["program_draft"])
        with self.assertRaises(ValueError):
            self.select(topic="bad", program="BU-BS")
        rows = self.select(topic="程序设计至少两门", program="UW-BHI")
        self.assertTrue(rows)
        self.assertTrue(all(r["topic"] == "程序设计至少两门" for c in rows for r in c["checks"]))

    def test_export(self):
        with tempfile.TemporaryDirectory() as folder:
            dest = Path(folder) / "补课.sqlite"
            bridge.export_sqlite(self.data, dest)
            with self.assertRaises(FileExistsError):
                bridge.export_sqlite(self.data, dest)
            db = sqlite3.connect(dest)
            try:
                self.assertEqual(list(db.execute("PRAGMA foreign_key_check")), [])
                self.assertEqual(db.execute("SELECT count(*) FROM matches").fetchone()[0], len(self.rows))
                for code, amount in db.execute("SELECT id, required_courses_usd FROM prices"):
                    self.assertEqual(amount, bridge.fees(self.data, self.courses[code])["required_courses_usd"])
            finally:
                db.close()

    def test_redirected_unicode(self):
        exe = [sys.executable, "-B", "-X", "utf8=0", str(ROOT / "scripts" / "bridge.py")]
        payload = subprocess.check_output(exe + ["--program", "BU-BS", "--keyword", "微积分", "--on", SNAP])
        self.assertTrue(json.loads(payload.decode("utf-8"))["courses"])
        fail = subprocess.run(exe + ["--term", "不详"], capture_output=True)
        self.assertNotEqual(fail.returncode, 0)
        self.assertIn("未收录", fail.stderr.decode("utf-8"))


if __name__ == "__main__":
    unittest.main()
