"""Synthetic fixtures only. No identities from the private pool."""
import copy
from datetime import date, timedelta
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import alumni

FIELDS = ["Health Data Science", "Biomedical Informatics", "Health Informatics",
          "Bioinformatics", "Biostatistics", "Computational Biology"]


def person(i, school=1, track=0):
    return {
        "id": f"P{i:04d}", "person_key": f"review-{i}",
        "school": f"Example {school}", "rank": school,
        "track": alumni.TRACKS[track], "degree": "MS in " + FIELDS[track],
        "from": "2022-08", "grad": "2024-05", "education": "2022-05 BA",
        "url": f"https://example.org/cv/{i}", "kind": "cv", "section": "Education & Experience",
        "reviewed": True, "awarded": True, "complete_history_checked": True,
        "roles": [{"org": f"Team {i}", "title": "Research assistant",
                   "detail": "Synthetic tables", "start": "2023-10", "end": "2024-12"},
                  {"org": "Institute", "title": "Analyst", "detail_status": "not_listed", "start": "2024-11", "end": "present"}],
    }


def fixture(*rows):
    return {"checked": date.today().isoformat(), "people": list(rows), "ranking": alumni.RANKING,
            "ranks": [[i, f"Example {i}"] for i in range(1, 101)],
            "ranking_sources": ["https://example.org/illustrative-only"]}


class Cohort(unittest.TestCase):
    def test_cvlac_uses_the_profile_number_without_tracking_parameters(self):
        base = "https://scienti.minciencias.gov.co/cvlac/visualizador/generarCurriculoCv.do"
        one = base + "?cod_rh=9999999991"
        two = base + "?cod_rh=9999999992"
        self.assertNotEqual(alumni.identity(one), alumni.identity(two))
        self.assertEqual(alumni.identity(one), alumni.identity(
            base + "?id=other&cod_rh=9999999991&src=archive#experience"))
        for extra in ("", "?cod_rh=", "?cod_rh=not-a-number",
                      "?cod_rh=9999999991&cod_rh=9999999992"):
            self.assertFalse(alumni.identity(base + extra))
        other = "https://example.org/profile"
        self.assertEqual(alumni.identity(other), alumni.identity(other + "?cod_rh=9999999991"))
        a, b = person(1), person(2, 2, 1)
        a["supplement"], b["url"] = one, two
        self.assertEqual(alumni.audit(fixture(a, b))[0]["people"], 2)
        b["url"] = one + "&lang=en"
        self.assertEqual(alumni.audit(fixture(a, b))[0]["held"], {"identity_conflict": 2})

    def test_complete_90(self):
        rows = [person(i, i // 2 + 1, i % 6) for i in range(180)]
        s, selected, dropped = alumni.audit(fixture(*rows))
        self.assertTrue(s["complete"])
        self.assertEqual(s["schools"], 90)
        self.assertEqual(s["largest_school"], 2)
        self.assertEqual(len(selected), 180)
        self.assertNotIn("example.org", str(s))
        self.assertFalse(dropped)

    def test_identity_and_rank(self):
        for change in ({"person_key": "Review 1"}, {"url": "https://example.org/cv/1?src=archive#cv"},
                       {"id": "P0001"}, {"additional": "https://example.org/cv/1"},
                       {"rank": 101}, {"rank": 2}, {"school": "Example 1 - satellite"},
                       {"url": "https://www.linkedin.com/search/results/"}, {"kind": "search"},
                       {"reviewed": "yes"}, {"awarded": False}, {"track": "HI"},
                       {"roles": person(1)["roles"]}):
            alt = person(2)
            alt.update(change)
            self.assertEqual(alumni.audit(fixture(person(1), alt))[0]["people"], 1, change)

    def test_award_and_history(self):
        for k, v in [("degree", "PhD in Health Data Science"), ("degree", "MS expected Health Data Science"),
                     ("grad", "2024"), ("grad", "2024-13"), ("grad", "9999-05"), ("roles", []),
                     ("education", ""), ("flag", "check"), ("from", "2025-01")]:
            row = person(1)
            row[k] = v
            self.assertEqual(alumni.audit(fixture(row))[0]["people"], 0, k)
        row = person(1)
        row["from"] = ""
        self.assertEqual(alumni.audit(fixture(row))[0]["held"], {"entry_month": 1})
        self.assertEqual(alumni.audit(fixture(row), False)[0]["people"], 1)

    def test_order_not_inferred(self):
        for change in ({"start": "2024"}, {"end": "2023-01"}, {"end": "2024-05"},
                       {"end": "present"}, {"start": "2025-10"}, {"org": ""}, {"title": ""}):
            row = person(1)
            row["roles"] = [dict(row["roles"][0], **change)]
            self.assertEqual(alumni.audit(fixture(row))[0]["people"], 0, change)
        row = person(1)
        row["roles"].reverse()
        self.assertEqual(alumni.audit(fixture(row))[0]["after_graduation"], 2)

    def test_school_cap_even_across_tracks_and_ties(self):
        rows = [person(1, 100), person(2, 100, 1), person(3, 100, 2), person(4, 100, 3)]
        rows[-1]["school"] = "Example Tie"
        data = fixture(*rows)
        data["ranks"].append([100, "Example Tie"])
        s = alumni.audit(data)[0]
        self.assertEqual((s["people"], s["schools"], s["largest_school"]), (3, 2, 2))
        self.assertFalse(s["complete"])
        wrong = copy.deepcopy(data)
        wrong["ranking"] = "Global 2027"
        self.assertRaises(ValueError, alumni.audit, wrong)
        wrong = copy.deepcopy(data)
        wrong["ranks"].append([25, "EXAMPLE 1"])
        self.assertRaises(ValueError, alumni.audit, wrong)

    def test_links_transitive_and_order_independent(self):
        a, b, c = person(1), person(2), person(3)
        b["person_key"], b["url"] = a["person_key"], c["url"]
        for rows in ((a, b, c), (c, a, b), (b, a, c)):
            self.assertEqual(alumni.audit(fixture(*rows))[0]["people"], 1)
        c["track"], c["degree"] = "HI", "MS in Health Informatics"
        self.assertEqual(alumni.audit(fixture(a, b, c))[0]["held"], {"identity_conflict": 3})

    def test_unverified_and_unfinished(self):
        for change in ({"degree": "Major in Health Data Science"}, {"degree": "MS in Health Data Science 在读"},
                       {"degree": "MS in Health Data Science (in progress)"}, {"degree": "MS in Health Data Science anticipated"},
                       {"degree": "MS in Health Data Science not completed"}, {"education": "—"},
                       {"section": "待核实"}, {"url": "https://./abc"}, {"url": "https://linkedin.com/in/test"}):
            self.assertEqual(alumni.audit(fixture(dict(person(5), **change)))[0]["people"], 0, change)
        row = person(5)
        row["roles"].append(dict(row["roles"][0], detail="other detail"))
        self.assertEqual(alumni.audit(fixture(row))[0]["held"], {"repeated_role": 1})
        row["roles"][0]["title"] = "N/A"
        self.assertEqual(alumni.audit(fixture(row))[0]["held"], {"role_fields": 1})

    def test_profile_attribution_and_withdrawal(self):
        base = dict(person(22), kind="personal", url="https://orcid.org/not-real")
        self.assertEqual(alumni.audit(fixture(base))[0]["held"], {"profile_evidence": 1})
        base.update(url="https://orcid.org/0000-0000-0000-0000", owner_asserted=True,
                    section="Education, Employment")
        self.assertEqual(alumni.audit(fixture(base))[0]["held"], {"profile_evidence": 1})
        base.update(awarding_entry="Synthetic MS and field", degree="MS Health Data Science (withdrawn)")
        self.assertEqual(alumni.audit(fixture(base))[0]["people"], 0)
        base.update(degree="MS Health Data Science (degree not awarded)")
        self.assertEqual(alumni.audit(fixture(base))[0]["people"], 0)

    def test_single_and_role_proof(self):
        row = person(2)
        row["roles"][0].pop("detail")
        self.assertEqual(alumni.audit(fixture(row))[0]["held"], {"role_detail": 1})
        row["roles"][0].update(detail="TBD")
        self.assertEqual(alumni.audit(fixture(row))[0]["people"], 0)
        row.pop("complete_history_checked")
        row["roles"].pop(0)
        self.assertEqual(alumni.audit(fixture(row))[0]["held"], {"single_role_review": 1})
        row.update(single_role_basis="Only appointment, explicitly stated in CV")
        self.assertEqual(alumni.audit(fixture(row))[0]["held"], {"single_role_review": 1})
        row["complete_history_checked"] = True
        for reason in ("x", "not sure", "完整公开履历未核实"):
            self.assertFalse(alumni.audit(fixture(dict(row, single_role_basis=reason)))[1])
        row.update(single_role_basis="Only appointment, explicitly stated in CV")
        self.assertEqual(alumni.audit(fixture(row))[0]["people"], 1)
        row["roles"][0].update(title="Team Course Project")
        self.assertEqual(alumni.audit(fixture(row))[0]["held"], {"not_role": 1})

    def test_major_must_be_documented(self):
        row = person(3, track=4)
        row["degree"] = "M.S. in Statistics with minor in Biostatistics"
        self.assertEqual(alumni.audit(fixture(row))[0]["people"], 0)
        row.update(degree="Online MS in Health Data Science", track="HDS")
        self.assertEqual(alumni.audit(fixture(row))[0]["people"], 1)
        row.update(degree="MS in Biomedical and Health Informatics", track="BMI")
        self.assertEqual(alumni.audit(fixture(row))[0]["held"], {"track_basis": 1})
        row.update(track_basis="Biomedical informatics track on diploma")
        self.assertEqual(alumni.audit(fixture(row))[0]["people"], 1)

    def test_conflicting_month_and_hold(self):
        row = person(1)
        for change in ({"from": "2021-09"}, {"flag": "source discrepancy"}):
            alt = dict(row, id="P0002", **change)
            self.assertFalse(alumni.audit(fixture(row, alt))[1])
            self.assertFalse(alumni.audit(fixture(alt, row))[1])

    def test_exploration_is_not_completion(self):
        rows = [dict(person(i, i // 2 + 1, i % 6), **{"from": ""}) for i in range(180)]
        result = alumni.audit(fixture(*rows), False)[0]
        self.assertTrue(result["exploratory_quota_met"])
        self.assertFalse(result["complete"])

    def test_unverified_identity_bridge_and_dates(self):
        a, b, c = person(4), person(5, 2), person(6, 3)
        b.update(person_key=a["person_key"], url=c["url"])
        b["from"] = ""
        for rows in ((a, b, c), (b, c, a), (c, b, a)):
            s = alumni.audit(fixture(*rows))[0]
            self.assertEqual(s["people"], 0)
            self.assertEqual(s["held"], {"entry_month": 1, "identity_conflict": 2})
        c = copy.deepcopy(a)
        c["roles"][0]["start"] = "2022-11"
        self.assertEqual(alumni.audit(fixture(a, c))[0]["held"], {"identity_conflict": 2})
        c = copy.deepcopy(a)
        c["roles"][0].update(start="2019-01", end="2019-09")
        self.assertEqual(alumni.audit(fixture(a, c))[0]["people"], 1)

    def test_award_wording_and_evidence(self):
        for degree in ("MS Health Data Science (not conferred)", "MS Health Data Science (pending)",
                       "MS Health Data Science (unfinished)", "Master of Engineering with an elective in Health Data Science",
                       "MS in Economics with coursework in Health Data Science"):
            self.assertEqual(alumni.audit(fixture(dict(person(9), degree=degree)))[0]["people"], 0)
        data = fixture(person(1))
        data["checked"] = (date.today() + timedelta(days=1)).isoformat()
        self.assertRaises(ValueError, alumni.audit, data)
        for url in ("https://orcid.org/abc", "https://orcid.org/0000-0000-0000-0000"):
            self.assertEqual(alumni.audit(fixture(dict(person(7), additional=url)))[0]["held"],
                             {"profile_evidence": 1})

    def test_training_is_not_a_job(self):
        row = person(1)
        row["roles"][0]["end"] = "2024-05"
        for title in ("Doctoral Candidate", "Research Project", "Student Club", "Course Participant",
                      "Published Paper", "MD-PhD Candidate", "PhD Graduate Student", "Graduate Student · Research"):
            row["roles"][1]["title"] = title
            self.assertEqual(alumni.audit(fixture(row))[0]["held"], {"not_role": 1}, title)
        for title in ("Graduate Student Research Assistant", "Research Fellow", "Student Worker"):
            row["roles"][1]["title"] = title
            self.assertEqual(alumni.audit(fixture(row))[0]["people"], 1, title)

    def test_named_specialization_requires_university(self):
        row = person(1)
        row["degree"] = "MS in Quantitative Management - Health Analytics"
        self.assertFalse(alumni.audit(fixture(row))[1])
        row.update(track_basis="Named specialization", program_source="https://example.edu/program")
        self.assertEqual(alumni.audit(fixture(row))[0]["people"], 1)
        row["degree"] = "MS in Business with elective in Health Analytics"
        self.assertFalse(alumni.audit(fixture(row))[1])

    def test_additional_disqualifiers(self):
        for wording in ("non-degree", "discontinued", "degree not received"):
            row = person(1)
            row["degree"] += " (" + wording + ")"
            self.assertFalse(alumni.audit(fixture(row))[1])
        row = person(1)
        row["degree"] = "MS in Physics with certificates in Health Data Science"
        self.assertFalse(alumni.audit(fixture(row))[1])
        row = person(1)
        row["roles"][0]["end"] = row["grad"]
        for name in ("Volunteer", "Student (PhD)", "Research project: elective credit"):
            row["roles"][1]["title"] = name
            self.assertFalse(alumni.audit(fixture(row))[1], name)

    def test_suffixes_and_boundaries(self):
        for title in ["MS in Physics with Health Analytics Certificate",
                      "MS in Physics, Health Data Science elective",
                      "MS in Physics + Health Data Science Certificate",
                      "MS in Physics and Health Data Science minor"]:
            row = dict(person(1), degree=title, track_basis="Track",
                       program_source="https://example.edu/program")
            self.assertFalse(alumni.audit(fixture(row))[1], title)
        row = dict(person(1, track=2), degree="MS in Preclinical Informatics",
                   track_basis="Example", program_source="https://example.edu/program")
        self.assertFalse(alumni.audit(fixture(row))[1])
        for title in ["Research Project Manager", "Research Project Coordinator",
                      "Research Project Manager / Lead Data Analyst", "Research Project – Coordinator"]:
            row = person(1)
            row["roles"][0]["title"] = title
            self.assertTrue(alumni.audit(fixture(row))[1], title)

    def test_shared_campus_report_is_not_an_identity_or_date_source(self):
        url = "https://irds.rutgers.edu/IPEDS_page.html"
        rows = [dict(person(i), supplement=url) for i in (11, 12)]
        self.assertEqual(alumni.audit(fixture(*rows))[0]["people"], 2)
        for change in (dict(url=url), dict(program_source=url), dict(month_sources=["url", "supplement"])):
            self.assertFalse(alumni.audit(fixture(dict(rows[0], **change)))[1])
        rows[0]["roles"][0]["month_sources"] = ["supplement", "url"]
        self.assertFalse(alumni.audit(fixture(rows[0]))[1])
        rows[1]["supplement"] = "https://irds.rutgers.edu/people/individual"
        self.assertFalse(alumni.shared_school_report(rows[1]["supplement"]))

    def test_linkedin_supplies_both_degree_dates(self):
        row = dict(person(1), additional="https://www.linkedin.com/in/synthetic-student",
                   degree_evidence="本人 LinkedIn 教育栏给出起止月。")
        for keys in (None, ["url", "url"], ["additional", "url"], ["url", "additional"]):
            self.assertFalse(alumni.audit(fixture(dict(row, month_sources=keys)))[1])
        row.update(month_sources=["additional", "additional"])
        self.assertTrue(alumni.audit(fixture(row))[1])
        del row["additional"]
        self.assertFalse(alumni.audit(fixture(row))[1])
        self.assertTrue(alumni.supported_months(
            {"url": "https://www.linkedin.com/in/synthetic-student",
             "additional": "https://orcid.org/0000-0000-0000-0000"},
            {"month_sources": ["additional", "additional"]}, "LinkedIn 核对学位及年份，起讫月由本人 ORCID 提供"))

    def test_campus_and_mph_field(self):
        def accepted(p, **change):
            row = dict(p, **change)
            data = fixture(row)
            data["ranks"][0][1] = row["school"]
            return bool(alumni.audit(data)[1])
        p = dict(person(1, track=2), school="Rutgers, The State University of New Jersey",
                 supplement="https://irds.rutgers.edu/IPEDS_page.html")
        for url in ("https://catalogs.rutgers.edu/generated/shp_2325/pg183.html",
                    "https://online.rutgers.edu/programs/campus/rutgers-health?page=1"):
            self.assertTrue(accepted(p, program_source=url))
            for wrong in ("Rutgers University–Newark", "Rutgers University–Camden"):
                self.assertFalse(accepted(p, school=wrong, program_source=url))
                self.assertFalse(accepted(p, school=wrong, degree="MS in Health Informatics (Rutgers Health)"))
        q = dict(person(1), school="University of Minnesota", degree="MPH, Data Science with Minor in Biostatistics",
                 program_source="https://www.sph.umn.edu/academics/graduate/mph/data-science/",
                 track_basis="Participant explicitly lists Data Science as their main MPH subject")
        self.assertTrue(accepted(q))
        self.assertTrue(accepted(q, degree="Master of Public Health - MPH, Data Science with Minor in Biostatistics"))
        for change in ({"track": "BIOSTAT"}, {"track_basis": ""}, {"school": "University of Minnesota Duluth"},
                       {"grad": "2023-12"}, {"from": "2021-08"}, {"program_source": "https://www.sph.umn.edu/"},
                       {"degree": "MPH, Epidemiology, minor in Data Science"}):
            self.assertFalse(accepted(q, **change), change)

    def test_shared_program_link_is_not_a_person(self):
        rows = [dict(person(i), program_source="https://example.edu/course#page=3",
                     supplement="https://www.example.edu/course/?utm_source=person")
                for i in (11, 12)]
        self.assertEqual(alumni.audit(fixture(*rows))[0]["people"], 2)
        for row in rows:
            row["supplement"] = "https://example.edu/personal/cv"
        self.assertEqual(alumni.audit(fixture(*rows))[0]["people"], 1)

    def test_project_enrollment_title_and_program_boundaries(self):
        for title in ("Research Project - Data Engineering", "Research Project (Data Science)",
                      "Team Research Project · Device Tracking", "Doctoral student (PhD)",
                      "MS Candidate - Biostatistics"):
            row = person(9)
            row["roles"][-1]["title"] = title
            self.assertEqual(alumni.audit(fixture(row))[0]["held"], {"not_role": 1}, title)
        for title in ("MS in Health Analytics (certificate)", "MS in Art History, Work Experience: Health Analytics"):
            row = dict(person(2), track_basis="Named track", program_source="https://example.edu/program", degree=title)
            self.assertFalse(alumni.audit(fixture(row))[1], title)
        self.assertFalse(alumni.audit(fixture(dict(person(1), program_source="https://example.com/cv")))[1])

    def test_history_review_is_independent_from_registry(self):
        reg = dict(person(1), kind="personal", url="https://www.orcid.org/0000-0000-0000-0000",
                   owner_asserted=True, section="Education and Employment", awarding_entry="MS in HDS")
        pending = dict(person(2), complete_history_checked=False)
        data = fixture(reg, pending, person(3, 2))
        s, rows, _ = alumni.audit(data)
        self.assertEqual([r["id"] for r in rows], ["P0003"])
        self.assertEqual(s["held"], {"history_review": 2})
        s, _, _ = alumni.audit(data, include_leads=True)
        self.assertEqual((s["people"], s["career_sources"], s["registry_primary"]), (3, 1, 1))
        self.assertFalse(s["complete"])
        self.assertEqual(s["mode"], "exploratory")
        rows = [person(i, i // 2 + 1, i % 6) for i in range(180)]
        s = alumni.audit(fixture(*rows), include_leads=True)[0]
        self.assertTrue(s["exploratory_quota_met"])
        self.assertFalse(s["complete"])

    def test_major_research_and_official_tracks(self):
        for field in ("research focus", "dissertation", "thesis", "research area",
                      "research specialization", "project", "seminar", "practicum",
                      "internship", "job title", "capstone", "研究方向"):
            row = dict(person(1), degree="MS in Mathematics, " + field + " in Health Data Science",
                       program_source="https://example.edu/ds", track_basis="Example")
            self.assertFalse(alumni.audit(fixture(row))[1], field)
        row = dict(person(3, track=3), degree="MS in Computer Science, specialization in Bioinformatics")
        self.assertEqual(alumni.audit(fixture(row))[0]["held"], {"track_basis": 1})
        row["program_source"] = "https://catalog.example.edu/degrees"
        self.assertFalse(alumni.audit(fixture(row))[1])
        row["track_basis"] = "Listed specialty in the degree entry and official handbook"
        self.assertTrue(alumni.audit(fixture(row))[1])
        row["degree"] = "MS in Bioinformatics and Computational Biology"
        self.assertFalse(alumni.audit(fixture(row))[1])

    def test_northwestern_public_health_only(self):
        row = dict(person(1), school="Northwestern University", degree="MPH, Data Science Concentration")
        payload = fixture(row)
        payload["ranks"][0][1] = row["school"]
        self.assertFalse(alumni.audit(payload)[1])
        row["program_source"] = "https://catalogs.northwestern.edu/tgs/courses-az/pub_hlth/"
        self.assertFalse(alumni.audit(payload)[1])
        row["track_basis"] = "Documented concentration"
        self.assertTrue(alumni.audit(payload)[1])
        self.assertEqual(row["degree"], "MPH, Data Science Concentration")
        for val in ["MS in Data Science", "MPH, Data Science electives", "MPH, Data Science Concentration expected"]:
            row["degree"] = val
            self.assertFalse(alumni.audit(payload)[1])
        row["degree"] = "MPH, concentration in Data Science"
        row["school"] = payload["ranks"][0][1] = "Northwestern University (NU)"
        self.assertTrue(alumni.audit(payload)[1])
        row["program_source"] = "https://notnorthwestern.edu/mph"
        self.assertFalse(alumni.audit(payload)[1])
        row["program_source"] = "https://catalogs.northwestern.edu/tgs/courses-az/pub_hlth/"
        row["school"] = payload["ranks"][0][1] = "Other University"
        self.assertFalse(alumni.audit(payload)[1])

    def test_mph_has_a_degree_boundary(self):
        row = dict(person(1), degree="Master of Public Health — Data Science elective")
        payload = fixture(row)
        for degree in ("Master of Public Health — Data Science elective",
                       "Master of Public Health, Data Science", "Master of Public Health, Data Analytics",
                       "Master in Public Health, Data Science", "Master's in Public Health, Data Science"):
            row.update(degree=degree)
            self.assertFalse(alumni.audit(payload)[1])
        row.update(degree="Master of Public Health, Public Health Data Science")
        self.assertTrue(alumni.audit(payload)[1])
        row["school"] = payload["ranks"][0][1] = "Northwestern University"
        for degree in ("MPH, Public Health Data Science", "MPH, Public Health Data Science Concentration",
                       "Master of Public Health (MPH), Data Science Concentration",
                       "MPH, concentration: Data Science", "MPH, with a concentration in Data Science",
                       "MPH in Public Health Data Science", "Master of Public Health in Public Health Data Science",
                       "Master of Public Health (M.P.H.) in Public Health Data Science", "MPH in Data Science concentration",
                       "Master's in Public Health, Data Science Concentration"):
            row.update(degree=degree, program_source="", track_basis="")
            self.assertFalse(alumni.audit(payload)[1], degree)
            row.update(program_source="https://keck.usc.edu/example", track_basis="Official field")
            self.assertFalse(alumni.audit(payload)[1], degree)
            row.update(program_source="https://catalogs.northwestern.edu/tgs/courses-az/pub_hlth/")
            self.assertTrue(alumni.audit(payload)[1], degree)
        for val in ("MPH, Data Science", "Master of Public Health, Data Science elective",
                    "Master of Public Health, Data Science lab", "MPH, Data Science Concentration certificate"):
            row.update(degree=val)
            self.assertFalse(alumni.audit(payload)[1], val)

    def test_madison_guide_is_not_personal_evidence(self):
        p = dict(person(1, track=1), school="University of Wisconsin–Madison",
                 degree="M.S. in Biomedical Data Science", track_basis="Mandatory BMI concentration",
                 program_source="https://biostat.wiscweb.wisc.edu/wp-content/uploads/sites/1008/2023/03/2022-2023-BDS-GRAD-Handbook.pdf")
        def accepted(**change):
            data = fixture(dict(p, **change))
            data["ranks"][0][1] = p["school"]
            return bool(alumni.audit(data)[1])
        self.assertTrue(accepted())
        self.assertTrue(accepted(degree="Master of Science, Biomedical Data Science"))
        self.assertTrue(accepted(degree="Master’s in Biomedical Data Science"))
        for degree in ("MS in English — concentration in Biomedical Data Science",
                       "MS in Statistics — Biomedical Data Science thesis",
                       "MEng in Biomedical Data Science", "MS in Biomedical Data Science, focus in Bioinformatics"):
            self.assertFalse(accepted(degree=degree))
        self.assertFalse(accepted(degree="MS in Biomedical Data Science, focus in Bioinformatics", track="BIOINF"))
        self.assertFalse(accepted(degree="MS in Clinical and Health Informatics", track="HI"))
        self.assertFalse(accepted(award_registry="Registrar", month_sources=["url", "program_source"]))
        for field in ("url", "additional", "supplement"):
            for url in (p["program_source"]+"?id=test", "https://guide.wisc.edu/pdf/2018-2019-spring-grad.pdf"):
                self.assertFalse(accepted(**{field: url}))

    def test_catalog_degree_spellings(self):
        research = "https://bids.jhmi.edu/degrees-and-tracks/health-sciences-informatics-research-ms/"
        applied = "https://bids.jhmi.edu/degrees-and-tracks/applied-health-sciences-informatics-ms/"
        stat = "https://www.stat.rice.edu/~dobelman/M.Stat/mstat.specialization.html"
        for campus, degree, n, source in (
                ("Johns Hopkins University (JHU)", "MS in Health Sciences Informatics – Research", 2, research),
                ("Johns Hopkins University (JHU)", "MS in Applied Health Sciences Informatics", 2, applied),
                ("Rice University", "M.Stat. – Bioinformatics, Statistical Genetics, and Biostatistics", 4, stat),
                ("Rice University", "Master of Statistics, Specialization in Bioinformatics, Statistical Genetics & Biostatistics", 4, stat)):
            p = dict(person(1, track=n), school=campus, degree=degree, track_basis="Named specialization",
                     program_source=source)
            data = fixture(p)
            data["ranks"][0][1] = campus
            self.assertTrue(alumni.audit(data)[1])
            for change in (dict(url=source+"?id=a"), dict(award_registry="Registrar"),
                           dict(program_source="https://catalog.example.edu/degree"),
                           dict(program_source=source+"unrelated-page")):
                single = fixture(dict(p, **change))
                single["ranks"][0][1] = campus
                self.assertFalse(alumni.audit(single)[1], change)
            if n == 2:
                for bad in ("MA in Health Sciences Informatics", "MS in Chemistry, Health Sciences Informatics thesis"):
                    p["degree"] = bad
                    self.assertFalse(alumni.audit(data)[1])
            else:
                p["track"] = "BIOINF"
                self.assertFalse(alumni.audit(data)[1])
                p.update(track="BIOSTAT", degree="Master of Statistics – Biostatistics")
                self.assertFalse(alumni.audit(data)[1])
        for degree, n in (("Computational Biology, MS", 5), ("Medical Informatics M.S.", 1)):
            self.assertTrue(alumni.audit(fixture(dict(person(1, track=n), degree=degree)))[1])

    def test_madison_bmi_edition(self):
        degree = "MS in Biomedical Data Science"
        p = dict(person(1, track=1), school="University of Wisconsin–Madison",
                 degree=degree, track_basis="Concentration within biomedical informatics")
        data = fixture(p)
        data["ranks"][0][1] = p["school"]
        for (host, path), year in alumni.MADISON_BMI_GUIDES.items():
            p.update(program_source="https://" + host + path + "#page=16")
            p["from"] = f"{year}-09"
            self.assertTrue(alumni.audit(data)[1])
            p["from"] = f"{year-1}-09"
            self.assertFalse(alumni.audit(data)[1])
            p.update(requirements_from=f"{year}-09")
            self.assertFalse(alumni.audit(data)[1])
            for bad in ("N", "Not verified", "unverified readmission", "未核实转入",
                        "No readmission", "Readmission denied", "Did not change program", "未复学"):
                p["requirements_basis"] = bad
                self.assertFalse(alumni.audit(data)[1])
            p["requirements_basis"] = "Documented readmission"
            self.assertTrue(alumni.audit(data)[1])
            del p["requirements_basis"], p["requirements_from"]
        p["from"] = "2022-08"
        for bad in ("https://guide.wisc.edu/pdf/2024-2025-spring-graduate.pdf",
                    "https://example.wisc.edu/course", "https://fakewisc.edu/program",
                    "https://guide.wisc.edu/pdf/2019-2020-spring-grad.pdf"):
            p.update(program_source=bad)
            self.assertFalse(alumni.audit(data)[1])

    def test_alias_campus_and_website(self):
        for name, host, title, idx in (
                ("University of Southern California", "usc.edu", "Computational Molecular Biology", 5),
                ("Clemson University", "clemson.edu", "Biomedical Data Science and Informatics", 1),
                ("Stanford University", "stanford.edu", "Biomedical Data Science", 1),
                ("Johns Hopkins University", "jhmi.edu", "Applied Health Sciences Informatics", 2),
                ("Rutgers University–Camden", "rutgers.edu", "Computational and Integrative Biology", 5),
                ("University of California, Irvine", "uci.edu", "Mathematical, Computational and Systems Biology", 5),
                ("University of Wisconsin–Madison", "wisc.edu", "Clinical and Health Informatics", 2),
                ("University of Rochester", "rochester.edu", "Medical Statistics", 4)):
            row = dict(person(1, track=idx), school=name, degree="MS in " + title,
                       track_basis="Synthetic official title")
            payload = fixture(row)
            payload["ranks"][0][1] = name
            self.assertFalse(alumni.audit(payload)[1], title)
            row.update(program_source="https://not" + host + "/program")
            self.assertFalse(alumni.audit(payload)[1], title)
            row.update(program_source=("https://bids.jhmi.edu/degrees-and-tracks/applied-health-sciences-informatics-ms/"
                                       if host == "jhmi.edu" else "https://catalog." + host + "/program"))
            self.assertTrue(alumni.audit(payload)[1], title)
            row["school"] = payload["ranks"][0][1] = "Different University"
            self.assertFalse(alumni.audit(payload)[1], title)

    def test_exploration_does_not_displace_reviewed_cv_by_length(self):
        unreviewed = dict(person(1), complete_history_checked=False)
        for j in range(40):
            unreviewed['roles'].append(dict(unreviewed['roles'][0], org="Another team " + str(j)))
        for people in [[unreviewed, person(2), person(3)], [person(2), person(3), unreviewed]]:
            result, kept, _ = alumni.audit(fixture(*people), include_leads=True)
            self.assertEqual(result['career_sources'], 2)
            self.assertEqual({row['id'] for row in kept}, {'P0002', 'P0003'})

    def test_dates_need_sources(self):
        missing = dict(person(1), month_sources=["additional", "url"])
        for options in ({"months_inferred": True}, {"month_sources": ["url"]},
                        {"month_sources": ["guess", "url"]}, {"month_sources": ["additional", "url"]},
                        {"degree_evidence": "Years only, entry and graduation months inferred."},
                        {"degree_evidence": "CV lists years only, exact dates not supplied"},
                        {"degree_evidence": "仅列年份，按学制推算起止月。"},
                        {"degree_evidence": "以本人 ORCID 核实年月"}):
            row = dict(person(1), **options)
            self.assertEqual(alumni.audit(fixture(row))[0]["held"], {"degree_month_source": 1})
        missing.update(additional="https://example.org/full-cv", degree_evidence="主简历只列年份，另一份本人履历给出月份。")
        self.assertEqual(alumni.audit(fixture(missing))[0]["people"], 1)
        for change in ({"month_sources": ["url", "supplement"]}, {"months_inferred": True},
                       {"detail": "Dates were estimated from a term."}, {"detail": "起止月按年份推算"},
                       {"date_note": "month inferred from calendar"}, {"month_sources": ["program_source", "url"]}):
            row = person(1)
            row["roles"][1].update(change)
            self.assertEqual(alumni.audit(fixture(row))[0]["held"], {"role_month_source": 1})

    def test_other_education_needs_note(self):
        row = dict(person(1), education="2010-2014 BS Mathematics")
        self.assertEqual(alumni.audit(fixture(row))[0]["held"], {"education_precision": 1})
        row["education_caveat"] = "本科只有年份。"
        self.assertEqual(alumni.audit(fixture(row))[0]["people"], 1)
        row["education"]="2010-08 至 2014-05 BS Mathematics"
        row.pop("education_caveat")
        self.assertEqual(alumni.audit(fixture(row))[0]["people"], 1)

    def test_service_not_sole_post_role(self):
        for title in ("Client", "Volunteer", "Research Elective", "Lab Participation", "Research Without Compensation",
                      "Co-Coordinator · Journal Club", "Military Service", "義務兵役", "义务兵役",
                      "Mandatory Military Service", "Military Service (Conscription)",
                      "Unpaid Research", "Lab Participation - course", "Graduate Research Student",
                      "PhD Student Researcher"):
            row = person(1)
            row["roles"][0]["end"] = row["grad"]
            row["roles"][1]["title"] = title
            self.assertEqual(alumni.audit(fixture(row))[0]["held"], {"no_after": 1}, title)
            row["roles"][1].update(title="Course Developer", category="教学参与")
            self.assertEqual(alumni.audit(fixture(row))[0]["held"], {"no_after": 1}, title)

    def test_training_and_student_projects_keep_timeline_distinct_from_jobs(self):
        row = person(1)
        row["roles"][0]["end"] = row["grad"]
        role = row["roles"][1]
        for title, category in (("Summer Fellowship Participant", ""), ("AI Research Workshop Participant", ""),
                                ("Researcher", "课程训练"), ("Entrepreneurial Tech Lead", "学生创业项目")):
            role.update(title=title,category=category)
            self.assertFalse(alumni.is_post_role(role,row["grad"]))
            self.assertEqual(alumni.audit(fixture(row))[0]["held"], {"no_after": 1})
        role.update(title="Entrepreneurial Tech Lead", category="其他任职")
        self.assertTrue(alumni.is_post_role(role,row["grad"]))
        self.assertEqual(alumni.audit(fixture(row))[0]["people"], 1)

    def test_degree_only_remains_a_nonrole(self):
        for title in ("Ph.D. student", "Doctoral Candidate", "MD-PhD Candidate", "PhD Graduate Student"):
            row = person(1)
            row["roles"][1]["title"] = title
            self.assertEqual(alumni.participation_type(title), "研究生训练", title)
            self.assertEqual(alumni.audit(fixture(row))[0]["held"], {"not_role": 1}, title)

    def test_student_staff_jobs(self):
        for title in ("PhD Student Teaching Assistant", "Ph.D. Student Research Assistant",
                      "PhD Candidate · Teaching Fellow", "Doctoral Student Intern",
                      "Graduate Student Instructor", "PhD Student Research Associate"):
            row = person(1)
            row["roles"][0]["end"] = row["grad"]
            row["roles"][1]["title"] = title
            self.assertEqual(alumni.audit(fixture(row))[0]["people"], 1, title)

    def test_index_rejects_changed_timelines(self):
        row = person(1)
        row["roles"][0]["end"] = row["grad"]
        data = fixture(row)
        index = alumni.post_role_index(data["people"])
        data["post_roles"] = index
        self.assertEqual(alumni.audit(data)[0]["people"], 1)
        for bad in (None, {}, {"P0001": [999]}, {"P0001": [True]}, {"P0001": [1], "P9999": []}):
            data["post_roles"] = bad
            with self.assertRaisesRegex(ValueError, "post_roles"):
                alumni.audit(data)
        data["post_roles"] = index
        data["people"][0]["roles"].reverse()
        with self.assertRaisesRegex(ValueError, "post_roles"):
            alumni.audit(data)

    def test_index_keeps_independent_review_reasons(self):
        flagged = person(1)
        valid = person(2)
        data = fixture(flagged, valid)
        data["post_roles"] = alumni.post_role_index(data["people"])
        flagged["flag"] = "核实中"
        result, pool, _ = alumni.audit(data)
        self.assertEqual(result["held"], {"manual_hold": 1})
        self.assertEqual([p["id"] for p in pool], [valid["id"]])
        data["post_roles"][valid["id"]] = [9999]
        with self.assertRaisesRegex(ValueError, "post_roles"):
            alumni.audit(data)
        del valid["roles"][0]["title"]
        with self.assertRaisesRegex(ValueError, "post_roles"):
            alumni.audit(data)

    def test_professional_service_staff(self):
        for title in ("Military Service Coordinator", "Military Services Analyst", "Research Assistant",
                      "Graduate Research Assistant", "Graduate Student Researcher",
                      "Volunteer Coordinator (paid full-time)", "Director of Volunteer Services"):
            self.assertIsNone(alumni.participation_type(title))

    def test_professional_service_cannot_establish_employment(self):
        for title in ("Expert Peer Reviewer", "Journal Peer Reviewer", "Journal Referee",
                      "Journal Referee for Public Health", "Journal Referee – Methods",
                      "Health AI - Expert Peer Reviewer", "Global Proposal Review Task Force (GPRTF)"):
            self.assertFalse(alumni.is_post_role(dict(title=title, start="2023-01", end="present"), "2022-02"))
        # Do not remove a substantive clinical review job merely because
        # a job title includes the word reviewer.
        row = dict(title="Clinical Data Reviewer", start="2023-01", end="present")
        self.assertTrue(alumni.is_post_role(row, "2022-02"))
        row.update(category="学会与评审服务", title="Committee Chair")
        self.assertFalse(alumni.is_post_role(row, "2022-02"))

    def test_current_job_corroborated_by_a_dated_public_bio(self):
        p = person(78)
        p["roles"][0]["end"] = "2024-05"
        p["additional"] = "https://conference.example.org/speakers/78"
        p["section"] += " / Speaker evidence " + p["additional"]
        r = p["roles"][1]
        r.update(start="2024-01", month_sources=["url", "url"])
        self.assertEqual(alumni.audit(fixture(p))[0]["held"], {"no_after": 1})
        r.update(confirmed_through="2024-11", end_basis="2024-11 / Institute / Analyst",
                 dated_role=dict(kind="dated_speaker_bio", month="2024-11", section="Speaker: Analyst, Institute, 2024-11-05",
                                 org=r["org"], title=r["title"], person_id=p["id"], reviewed=True,
                                 source="additional", url=p["additional"]))
        self.assertEqual(alumni.audit(fixture(p))[0]["people"], 1)
        self.assertEqual(alumni.post_role_index([p])[p["id"]], [1])
        self.assertEqual(r["end"], "present")
        for changes in (dict(month="2024-10"), dict(person_id="P1010"), dict(reviewed=1),
                        dict(section=""), dict(section="Speaker only"), dict(source="url"), dict(url=p["url"]), dict(kind="article"),
                        dict(org="Elsewhere"), dict(title="Director"), dict(source="supplement")):
            q = copy.deepcopy(p)
            q["roles"][1]["dated_role"].update(changes)
            self.assertEqual(alumni.audit(fixture(q))[0]["held"], {"role_month_source":1})
        for changes in (dict(end="2024-12"), dict(visible_months=11), dict(dated_role=True),
                        dict(end_basis="as of 2024-11"), dict(month_sources=["url","additional"])):
            q = copy.deepcopy(p)
            q["roles"][1].update(changes)
            self.assertEqual(alumni.audit(fixture(q))[0]["held"], {"role_month_source":1})
        for field, value in (("title", "Director"), ("org", "Unit"), ("month", "2024-10"),
                             ("url", "https://conference.example.org/speakers/7")):
            q = copy.deepcopy(p)
            job = q["roles"][1]
            job["dated_role"][field] = value
            if field == "url":
                q["additional"] = value
            else:
                key = "confirmed_through" if field == "month" else field
                job["end_basis"] = job["end_basis"].replace(job[key], value)
                job[key] = value
            self.assertEqual(alumni.audit(fixture(q))[0]["held"], {"role_month_source": 1})
        for link in (p["url"], "https://conference.example.org/", "https://orcid.org/0000",
                     "https://www.linkedin.com/in/78", "https://college.edu/commencement-program.pdf"):
            q = copy.deepcopy(p)
            q["additional"] = link
            q["roles"][1]["dated_role"]["url"] = link
            q["section"] = "Speaker evidence " + link
            self.assertEqual(alumni.audit(fixture(q))[0]["people"], 0)
        self.assertEqual(alumni.audit(dict(fixture(p), checked="2024-10-05"))[0]["held"],
                         {"role_month_source":1})

    def test_journal_referee_does_not_replace_single_job_review(self):
        row = person(97)
        row["roles"][0]["title"] = "Journal Referee"
        row["roles"][0].pop("category", None)
        self.assertEqual(alumni.audit(fixture(row))[0]["held"], {"single_role_review": 1})
        row["single_role_basis"] = "All roles in the source reviewed"
        self.assertEqual(alumni.audit(fixture(row))[0]["people"], 1)
        self.assertEqual(alumni.post_role_index([row])[row["id"]], [1])

    def test_nonemployment_items_do_not_replace_single_job_review(self):
        for category, title in (("社区服务", "Data Analyst Volunteer"),
                                ("课程训练", "Research assistant"),
                                ("研究生训练", "Research assistant")):
            row = person(97)
            row["roles"][0].update(category=category, title=title)
            self.assertEqual(alumni.audit(fixture(row))[0]["held"], {"single_role_review": 1})
            row["single_role_basis"] = "All employment entries on the original CV inspected"
            self.assertEqual(alumni.audit(fixture(row))[0]["people"], 1)
            self.assertEqual(alumni.post_role_index([row])[row["id"]], [1])
            row["complete_history_checked"] = False
            self.assertNotEqual(alumni.audit(fixture(row))[0]["people"], 1)

    def test_one_role_after_graduation_is_not_one_role_in_total(self):
        row = person(98)
        row["roles"][0]["end"] = "2024-04"
        self.assertEqual(alumni.audit(fixture(row))[0]["people"], 1)

    def test_shared_class_lists_and_conferral_dates(self):
        book = "https://example.edu/graduate-convocation-program-2025.pdf"
        a, b = person(1), person(2)
        a.update(additional=book+"#page=7", month_sources=["url", "additional"],
                 award_month_source="additional", degree_evidence="正式授位月采用学校毕业名册",
                 program_source="https://www.example.edu/hds",
                 award_roster=dict(school="Example 1", month="2024-05", source=book+"#page=7", entry="May 2024, p.7"))
        b.update(supplement=book+"#page=8")
        self.assertEqual(alumni.audit(fixture(a, b))[0]["people"], 2)
        for change in (dict(month_sources=["url", "url"]), dict(month_sources=None),
                       dict(award_month_source=None), dict(additional="https://example.edu/cv.pdf")):
            self.assertEqual(alumni.audit(fixture(dict(a, **change)))[0]["held"], {"degree_month_source": 1})
        for updates in (dict(school="Example 2"), dict(month="2024-06"), dict(entry="")):
            bad = dict(a, award_roster=dict(a["award_roster"], **updates))
            self.assertEqual(alumni.audit(fixture(bad))[0]["held"], {"degree_month_source": 1})
        for link in (book.replace("example.edu", "elsewhere.edu"), book.replace("2025", "2022")):
            bad = dict(a, additional=link, award_roster=dict(a["award_roster"], source=link))
            self.assertEqual(alumni.audit(fixture(bad))[0]["held"], {"degree_month_source": 1})
        self.assertEqual(alumni.audit(fixture(dict(b, month_sources=["url","supplement"])))[0]["held"],
                         {"degree_month_source": 1})
        b["roles"][0]["month_sources"] = ["url", "supplement"]
        self.assertEqual(alumni.audit(fixture(b))[0]["held"], {"role_month_source": 1})
        b = person(2)
        shared = "https://school.example.edu/ms-students/2022-masters-students/"
        b.update(additional=shared)
        self.assertEqual(alumni.audit(fixture(b, dict(person(1), supplement=shared)))[0]["people"], 2)
        b["month_sources"] = ["additional", "url"]
        self.assertEqual(alumni.audit(fixture(b))[0]["held"], {"degree_month_source": 1})
        self.assertEqual(alumni.audit(fixture(dict(person(2), url=shared)))[0]["held"], {"source": 1})

    def test_cohort_booklets_are_shared_degree_context(self):
        base = "https://school.example.edu/qbs/2024-2025_residentialMS_merged_R1.pdf"
        self.assertEqual(alumni.campus_list(base + "#page=9"), "class")
        self.assertEqual(alumni.campus_list("https://student.example.edu/2024-2025_cv.pdf"), "")
        a = dict(person(1), supplement=base + "#page=9")
        b = dict(person(2), supplement=base + "#page=11")
        self.assertEqual(alumni.audit(fixture(a, b))[0]["people"], 2)
        self.assertEqual(alumni.audit(fixture(dict(a, url=base)))[0]["held"], {"source": 1})
        a["month_sources"] = ["supplement", "url"]
        self.assertEqual(alumni.audit(fixture(a))[0]["held"], {"degree_month_source": 1})
        b["roles"][0]["month_sources"] = ["url", "supplement"]
        self.assertEqual(alumni.audit(fixture(b))[0]["held"], {"role_month_source": 1})

    def test_observed_tenure(self):
        p = person(1)
        p.update(url="https://www.linkedin.com/in/synthetic-student", kind="linkedin")
        r = p["roles"][1]
        p["roles"][0]["end"] = "2024-05"
        r.update(start="2024-05", month_sources=["url","url"])
        self.assertEqual(alumni.audit(fixture(p))[0]["held"], {"no_after": 1})
        r.update(confirmed_through="2024-11", visible_months=7, end_basis="2024-11 核对 May 2024 - Present · 7 mos")
        self.assertEqual(alumni.audit(fixture(p))[0]["people"], 1)
        self.assertTrue(alumni.is_post_role(r, p["grad"]))
        self.assertEqual(alumni.active_month(dict(r, confirmed_through="2025-06", visible_months=14,
                         end_basis="2025-06 核对 May 2024 - Present · 1 yr 2 mos")), "2025-06")
        self.assertEqual(alumni.audit(dict(fixture(p), checked="2024-10-10"))[0]["held"], {"role_month_source":1})
        for changes in (dict(end="2024-12"), dict(confirmed_through="2024-10"), dict(visible_months=True),
                        dict(visible_months=None), dict(end_basis="2024-11 Present"), dict(end_basis="2024-11 Present · 6 mos"),
                        dict(confirmed_through=None), dict(month_sources=None), dict(month_sources=["url","additional"])):
            q = copy.deepcopy(p)
            q["roles"][1].update(changes)
            self.assertEqual(alumni.audit(fixture(q))[0]["held"], {"role_month_source":1})
        other = copy.deepcopy(p)
        other["additional"] = "https://www.linkedin.com/in/synthetic-unrelated"
        other["roles"][1]["month_sources"] = ["url","additional"]
        self.assertEqual(alumni.audit(fixture(other))[0]["held"], {"role_month_source":1})
        p.update(kind="cv",url="https://example.org/cv/11")
        self.assertEqual(alumni.audit(fixture(p))[0]["held"], {"role_month_source":1})

    def test_concentration_does_not_replace_hds_degree(self):
        p = dict(person(1), school="George Washington University (GW)", track_basis="Public catalog",
                 degree="MS in Health Data Science (Applied Bioinformatics Track)", program_source="https://gwu.edu/hds")
        bundle = fixture(p)
        bundle["ranks"][0][1] = p["school"]
        self.assertEqual(alumni.audit(bundle)[0]["people"], 1)
        p["track"] = "BIOINF"
        self.assertEqual(alumni.audit(bundle)[0]["held"], {"major":1})
        p["degree"] = "MS in Bioinformatics"
        self.assertEqual(alumni.audit(bundle)[0]["people"], 1)

    def test_registry_end_basis_belongs_to_that_role_endpoint(self):
        a = person(1)
        a.update(additional="https://orcid.org/0000-0000-0000-0000", owner_asserted=True,
                 awarding_entry="Example 1 | MS in Health Data Science", section="Education / Employment")
        a["roles"][1].update(month_sources=["additional", "url"], end_basis="ORCID 只有开始日期，平台显示持续")
        self.assertEqual(alumni.audit(fixture(a))[0]["held"], {"role_month_source": 1})
        a["roles"][1]["month_sources"] = ["additional", "additional"]
        self.assertEqual(alumni.audit(fixture(a))[0]["people"], 1)

    def test_month_source_must_match_field(self):
        link = "https://example.edu/program"
        row = dict(person(1), program_source=link, additional=link + "#page=1")
        for keys in (["program_source", "url"], ["url", "program_source"], ["additional", "url"]):
            row["month_sources"] = keys
            self.assertEqual(alumni.audit(fixture(row))[0]["held"], {"degree_month_source": 1})
        row.update(month_sources=["url", "program_source"], award_registry="Conferral booklet, p. 22")
        self.assertEqual(alumni.audit(fixture(row))[0]["people"], 1)
        row["roles"][1].update(month_sources=["additional", "url"])
        self.assertEqual(alumni.audit(fixture(row))[0]["held"], {"role_month_source": 1})
        row = dict(person(1), degree_evidence="year only", month_sources=["additional", "url"])
        row["additional"] = row["url"] + "#page=1"
        self.assertEqual(alumni.audit(fixture(row))[0]["held"], {"degree_month_source": 1})
        for note in ("起止月份根据年份估算", "学期日期由年份估算", "按照课程表推断入学月"):
            row = person(1)
            row["roles"][0].update(date_note=note)
            self.assertEqual(alumni.audit(fixture(row))[0]["held"], {"role_month_source": 1})

    def test_other_education_invalid_month_and_missing_note(self):
        for edu in ("本科未列起止年月。", "本科 2016-08 至 2019-00", "BS 2020-16", "BSc dates not supplied"):
            row = dict(person(1), education=edu)
            self.assertEqual(alumni.audit(fixture(row))[0]["held"], {"education_precision": 1})

    def test_short_hds_titles(self):
        for name, domain, degree in (
                ("Carnegie Mellon University", "cmu.edu", "MBA - Health Care Analytics concentration"),
                ("University of South Florida", "usf.edu", "MBA – Healthcare Analytics concentration"),
                ("Brandeis University", "brandeis.edu", "MSBA · Healthcare Analytics"),
                ("Washington University in St. Louis (WUSTL)", "wustl.edu", "MSBA · Healthcare Analytics"),
                ("Washington University in St. Louis", "wustl.edu", "MSA – Healthcare Analytics"),
                ("Washington University in St. Louis", "wustl.edu", "MSHA – Healthcare Analytics"),
                ("Duke University", "duke.edu", "MSQM: Health Analytics"),
                ("University of California, Los Angeles", "ucla.edu", "MDSH - Data Science in Health")):
            row = dict(person(1), school=name, degree=degree, track_basis="School guide")
            payload = fixture(row)
            payload["ranks"][0][1] = name
            self.assertFalse(alumni.audit(payload)[1])
            row["program_source"] = "https://catalog." + domain + "/guide"
            self.assertTrue(alumni.audit(payload)[1], degree)
            row["school"] = payload["ranks"][0][1] = "Wrong institution"
            self.assertFalse(alumni.audit(payload)[1])
            row["school"] = payload["ranks"][0][1] = name
            row["degree"] = degree[:degree.index(" ")] + " minor in Health Analytics"
            self.assertFalse(alumni.audit(payload)[1])

    def test_mse_bioinformatics_specialization(self):
        name = "The University of Texas at Austin"
        row = dict(person(1, track=3), school=name, degree="MSE Biomedical Engineering - Computational Biomedical Engineering and Bioinformatics")
        data = fixture(row)
        data["ranks"][0][1] = name
        self.assertFalse(alumni.audit(data)[1])
        row.update(track_basis="Education lists the specific program", program_source="https://catalog.utexas.edu/archive")
        self.assertTrue(alumni.audit(data)[1])
        row["degree"] = "MSE Biomedical Engineering - Computational Biomedical Engineering"
        self.assertFalse(alumni.audit(data)[1])
        row["degree"] += " and Bioinformatics"
        row["school"] = data["ranks"][0][1] = "Another School"
        self.assertFalse(alumni.audit(data)[1])

    def test_reallocate(self):
        # School 1 needs to release room for an otherwise blocked direction.
        rows = [person(i, i // 2 + 1, i % 6) for i in range(180)]
        rows.insert(0, person(311, 1, 3))
        self.assertTrue(alumni.audit(fixture(*rows))[0]["complete"])


if __name__ == "__main__":
    unittest.main()
