"""Synthetic records only."""
import unittest
from scripts import pathways as p
if __package__:
    from .test_outcomes import sample
else:
    from test_outcomes import sample


SOURCE = dict(verified=True, quote="example", url="https://example.org", checked="2024-01-01")
COURSE = dict(id="A",scale=4,points=2,credits=1,term="1",source="p1",major=True,
              completed=True,include=True,passed=True,topics=["SQL"])
CORE = dict(SOURCE,id="A",kind="required",axis="Computational",credits=3,topic="SQL")
SCHOOL = dict(SOURCE,system="US National Universities",edition="test",rank=42,eligible=True)


class Paths(unittest.TestCase):
    def calc(self,*courses):
        return p.transcript(courses,list("12345"),4,{"P01":["SQL"]},3)

    def test_weighted(self):
        b = dict(COURSE,id="B",term="5",credits=3,points=4,major=False,quant=True)
        g = self.calc(COURSE,b)["review_only"]
        self.assertEqual([g[k]["gpa"] for k in ("overall","recent","major","quant")],
                         ["3.500","4.000","2.000","4.000"])
        self.assertEqual(g["quant"]["unclassified"],["A"])

    def test_repeat(self):
        a = self.calc(dict(COURSE,include=False),dict(COURSE,id="B",repeat=True))
        self.assertEqual(a["review_only"]["overall"]["ids"],["B"])
        self.assertEqual(len(a["flags"]),2)

    def test_evidence(self):
        self.assertFalse(self.calc(COURSE)["matches"]["P01"]["SQL"])
        self.assertTrue(self.calc(dict(COURSE,syllabus="p2"))["matches"]["P01"]["SQL"])
        self.assertFalse(self.calc(dict(COURSE,syllabus="p2",passed=False))["matches"]["P01"]["SQL"])

    def test_scale(self):
        with self.assertRaises(ValueError):
            self.calc(dict(COURSE,scale=100))
        with self.assertRaises(ValueError):
            self.calc(COURSE,COURSE)

    def test_curriculum(self):
        a = dict(id="A",complete=True,courses=[CORE,dict(CORE,id="B",topic="X",kind="elective")])
        b = dict(id="B",complete=True,courses=[CORE,dict(CORE,id="C",topic="Y")])
        pair = p.curriculum([a,b])["comparisons"][0]
        self.assertEqual((pair["shared"],pair["left_only"],pair["right_only"]),(["SQL"],[],["Y"]))
        b["courses"][0]=dict(CORE,verified=False)
        self.assertFalse(p.curriculum([a,b])["comparisons"])

    def test_employment(self):
        d = dict(SOURCE,dates=["2024-05-01","2024-06-01"])
        self.assertEqual(p.employment({},d,d)["timing"],"待核实")
        e = p.employment({"cpt":SOURCE},d,d)
        self.assertEqual(e["timing"],"日期覆盖")
        self.assertIn("DSO",e["individual_eligibility"])
        self.assertIsNone(e["evidence"]["sponsorship"])
        w = dict(d,dates=["2024-05-02","2024-08-01"])
        self.assertEqual(p.employment({"cpt":SOURCE},d,w)["timing"],"日期冲突")

    def count(self,rows,school=SCHOOL,exclude=None):
        return p.sampling(rows,{"TEST":school},"test",exclude or [])["HI"]["21-50"]["filled"]

    def test_quotas(self):
        self.assertEqual(sum(p.QUOTAS.values()),300)
        self.assertEqual(self.count([sample(i) for i in range(20)]),2)
        self.assertEqual(self.count([sample(1),sample(1)]),1)
        self.assertEqual(self.count([sample(1),sample(2,ref=sample(1)["ref"])]),0)

    def test_shared_school_cap_preserves_history(self):
        rows = [sample(1), sample(2, "BMI"), sample(3, "HDS"),
                sample(4, "HDS", school="OTHER")]
        history = [r.copy() for r in rows]
        schools = {"TEST": SCHOOL, "OTHER": SCHOOL}
        result = p.sampling(rows, schools, "test", [])
        for field in ("HI", "BMI", "HDS"):
            self.assertEqual(result[field]["21-50"]["filled"], 1)
        self.assertEqual(rows, history)
        self.assertEqual(p.sampling(rows[::-1], schools, "test", []), result)

    def test_no_rank_substitution(self):
        for changes in (dict(system="ARWU"),dict(rank=20),dict(edition="old"),dict(eligible=False)):
            self.assertEqual(self.count([sample(1)],dict(SCHOOL,**changes)),0)
        self.assertEqual(self.count([sample(1)],exclude=["TEST"]),0)
        self.assertEqual(self.count([sample(1,first_verified="no")]),0)

    def test_feedback(self):
        a = dict(id="1",event="admit",date="2024-03-01",source="letter",program="P",intake="F24")
        b = dict(a,id="2",event="reject")
        self.assertEqual(p.feedback([a]),{"status":"未启用"})
        self.assertTrue(p.feedback([a,b],True)[0]["conflict"])
        self.assertEqual(len(p.feedback([a,dict(b,intake="F25")],True)),2)
        self.assertFalse(p.feedback([a,dict(b,event="waitlist")],True)[0]["conflict"])

    def test_no_hindsight(self):
        a = dict(id="1",event="admit",date="2024-03-01",source="letter",program="P",intake="F24")
        prior = dict(program="P",intake="F24",source="review",version="A",assessment="gap",date="2024-02-01")
        self.assertEqual(p.feedback([a],True,[prior])[0]["baseline"],"gap")
        for changed in (dict(date="2024-03-01"),dict(intake="F23")):
            self.assertIsNone(p.feedback([a],True,[dict(prior,**changed)])[0]["baseline"])
