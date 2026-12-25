import sys
import unittest
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import public_case_fetch as fetch
import fetch_compass
import fetch_1point3acres


class LayoutTests(unittest.TestCase):
    def record(self, module, body, **selectors):
        args = SimpleNamespace(url=["https://example.org/case"], query=None,
                               user_agent="test", interval=8, timeout=20,
                               selectors={"raw": ("article", None, None), **selectors})
        with patch.object(fetch.PublicPages, "fetch", return_value=f"<article>{body}</article>"):
            result = fetch.run(args, "test", parse_raw=module.parse_raw)
        self.assertFalse(result["metadata"]["errors"])
        return result["records"][0]

    def test_compass(self):
        for before in (True, False):
            with self.subTest(before=before):
                body = ""
                for school, outcome in zip("AB", ["PASS", "FAIL"]):
                    fields = f"<div>学校：{school}</div><div>项目：CS</div>"
                    marker = f"<b>{outcome}</b>"
                    body += fields + marker if before else marker + fields
                cases = self.record(fetch_compass, body)["cases"]
                self.assertEqual([(c["school"], c["program"], c["outcome"]) for c in cases],
                                 [("A", "CS", "PASS"), ("B", "CS", "FAIL")])

    def test_scores(self):
        for body in ("3.7 GPA 105 TOEFL 325 GRE", "GPA: 3.7 TOEFL: 105 GRE: 325",
                     "<i>3.7</i><b>GPA</b><i>105</i><b>TOEFL</b><i>325</i><b>GRE</b>"):
            with self.subTest(body=body):
                record = self.record(fetch_1point3acres, body)
                self.assertEqual((record["gpa"], record["toefl"], record["gre"]),
                                 ("3.7", "105", "325"))
                self.assertNotIn("gpa", record["missing"])

    def test_explicit_selector(self):
        record = self.record(fetch_1point3acres, "GPA 3.7 <em>3.8</em>", gpa=("em", None, None))
        self.assertEqual(record["gpa"], "3.8")
        self.assertFalse(record["verified"])
