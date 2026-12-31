"""Synthetic rows only, no personal information."""
import csv
import unittest
from pathlib import Path
from scripts import outcomes as o


def sample(i, field="HI", **changes):
    r = dict.fromkeys(o.FIELDS, "unknown")
    r.update(person=f"P-{i:08d}", ref=f"L-{i:08d}", source="LinkedIn",
             authorized="yes", degree_verified="yes", first_verified="yes",
             reviewed="yes", checked_on="2025-06-01", field=field,
             degree=o.FIELDS_OF_STUDY[field], school="TEST", school_country="US",
             rank_band="1-50", rank_url="https://www.shanghairanking.com/universities/test",
             graduation="2024-06", first_start="2024-07", prior_work="no",
             destination="job", market="US", role="analysis", project="ehr")
    r.update(changes)
    return r


class Outcomes(unittest.TestCase):
    def test_empty_template(self):
        with (Path(__file__).resolve().parents[1]/"templates/outcomes.csv").open() as f:
            self.assertEqual(list(csv.reader(f)), [o.FIELDS])
        self.assertEqual(o.summarize([])["comparisons"], [])

    def test_country_and_destination(self):
        rows = [sample(1, school_country="GB"), sample(2, market="CA"),
                sample(3, market="unknown"), sample(4), sample(5, school_country="unknown")]
        def count(**scope):
            return o.summarize(rows, **scope)["progress"]["HI"]["verified"]
        self.assertEqual(count(), 3)
        self.assertEqual(count(market="US"), 1)
        self.assertEqual(count(school_country="ALL"), 5)
        self.assertEqual(count(school_country="GB", market="US"), 1)

    def test_quota(self):
        report = o.summarize(sample(i+300*j, field)
                             for j, field in enumerate(o.PILOT) for i in range(300))
        self.assertEqual(len(report["comparisons"]), 3)
        for field in o.PILOT:
            item = report["progress"][field]
            self.assertEqual(item, dict(verified=300, remaining=0))
        self.assertNotIn("P-", str(report))
        self.assertNotIn("L-", str(report))

    def test_conflicts(self):
        rows = [sample(1), sample(1), sample(2), sample(2, role="other"),
                sample(3), sample(4, ref=sample(3)["ref"])]
        r = o.summarize(rows)
        self.assertEqual(r["conflicts"], 3)
        self.assertEqual(r["progress"]["HI"]["verified"], 1)

    def test_minimum(self):
        rows = [sample(i) for i in range(9)]
        self.assertFalse(o.summarize(rows+[sample(10, market="UK")])["comparisons"])
        cells = o.summarize(rows+[sample(10, project="other")])["comparisons"][0]["cells"]
        self.assertNotIn("project", str(cells))
        self.assertNotIn("unknown", str(cells))
        cells = o.summarize(rows+[sample(10)])["comparisons"][0]["cells"]
        self.assertIn(dict(labels=("job","project","ehr","analysis"), n=10), cells)

    def test_evidence(self):
        for changes in [dict(authorized="no"), dict(source="school"), dict(degree="informatics"),
                        dict(first_start="2024-05"), dict(first_start="2025-07"),
                        dict(first_start="", current_role="analysis"), dict(first_verified="no"),
                        dict(destination="retained"), dict(rank_url="https://example.org")]:
            with self.subTest(changes=changes):
                self.assertFalse(o.valid(sample(0, **changes)))
