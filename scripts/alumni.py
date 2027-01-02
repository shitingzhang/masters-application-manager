"""Audit a private file of individually reviewed CVs. No remote reads or outreach."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict, deque
from datetime import date
import json
from pathlib import Path
import re
import sys
from urllib.parse import parse_qsl, unquote, urlencode, urlsplit

RANKING = "U.S. News 2027 National Universities"
TRACKS = ("HDS", "BMI", "HI", "BIOINF", "BIOSTAT", "COMPBIO")
TARGET = 30
CAP = 2
KINDS = {"cv", "personal", "linkedin"}
MAJORS = {
    "HDS": ("healthdatascience", "healthcaredatascience", "healthdataanalytics"),
    "BMI": ("biomedicalinformatics", "biomedicalandhealthinformatics", "medicalinformatics"),
    "HI": ("healthinformatics", "healthcareinformatics", "healthinformaticsanddatascience"),
    "BIOINF": ("bioinformatics",),
    "BIOSTAT": ("biostatistics",),
    "COMPBIO": ("computationalbiology",),
}

# Named specializations require both the primary degree and a university
# source documenting the track. A job or a course title never establishes it.
SPECIALIZATIONS = {
    "HDS": ("healthanalytics", "healthcareanalytics", "healthcaredataanalytics",
            "datascienceinhealth", "datascienceforhealth", "healthcareanalyticsandintelligence"),
    "BMI": ("biomedicaldatascienceandinformatics", "biomedicaldatascience", "healthandbiomedicalinformatics"),
    "HI": ("clinicalinformatics", "appliedhealthsciencesinformatics", "healthsciencesinformatics",
           "clinicalandhealthinformatics", "healthandmedicalinformatics"),
    "COMPBIO": ("computationalandintegrativebiology", "mathematicalcomputationalandsystemsbiology",
                "computationalmolecularbiology"),
    "BIOSTAT": ("medicalstatistics",),
}

# For historical equivalents a name alone is insufficient. Keep the original title.
# A domain match only helps catch mismatches. It never proves that the person
# graduated from that program. Review both the person's entry and the university page.
NAMED_PATHWAYS = {
    "biomedicaldatascienceandinformatics": ("clemson", "clemson.edu"),
    "biomedicaldatascience": ("stanforduniversity", "stanford.edu"),
    "appliedhealthsciencesinformatics": ("johnshopkins", "jhmi.edu", "jhu.edu"),
    "healthsciencesinformatics": ("johnshopkins", "jhmi.edu", "jhu.edu"),
    "computationalandintegrativebiology": ("rutgersuniversitycamden", "rutgers.edu"),
    "mathematicalcomputationalandsystemsbiology": ("universityofcaliforniairvine", "uci.edu"),
    "healthandbiomedicalinformatics": ("northwesternuniversity", "northwestern.edu"),
    "healthandmedicalinformatics": ("brandeisuniversity", "brandeis.edu"),
    "clinicalandhealthinformatics": ("universityofwisconsinmadison", "wisc.edu"),
    "medicalstatistics": ("universityofrochester", "rochester.edu"),
    "computationalmolecularbiology": ("universityofsoutherncalifornia", "usc.edu"),
    "computationalbiomedicalengineeringandbioinformatics": ("theuniversityoftexasataustin", "utexas.edu"),
    "healthcareanalyticsandintelligence": ("rutgersthestateuniversityofnewjersey", "rutgers.edu"),
}


# Only count an abbreviated professional degree with the named field,
# a matching awarding university, and the school's own program evidence.
PROFESSIONAL_TITLES = {
    "mba": ("universityofsouthflorida", "usf.edu", "healthcareanalytics"),
    "tepper": ("carnegiemellonuniversity", "cmu.edu", "healthcareanalytics"),
    "olin": ("washingtonuniversityinstlouis", "wustl.edu", "healthcareanalytics"),
    "msba": ("brandeisuniversity", "brandeis.edu", "healthcareanalytics"),
    "msqm": ("dukeuniversity", "duke.edu", "healthanalytics"),
    "mdsh": ("universityofcalifornialosangeles", "ucla.edu", "datascienceinhealth"),
}


def registry_source(row):
    return (urlsplit(row["url"]).hostname or "").removeprefix("www.") == "orcid.org"


def career_source(row):
    return row.get("complete_history_checked") is True and not registry_source(row)


def matches_major(value, track, *, direct=False):
    terms = MAJORS[track] + (() if direct else SPECIALIZATIONS.get(track, ()))
    words = re.findall(r"[a-z0-9]+", value.casefold())
    return any("".join(words[i:i+n]) in terms
               for i in range(len(words)) for n in range(1, min(6, len(words) - i) + 1))



def norm(value):
    return "".join(c for c in str(value).casefold() if c.isalnum())


def real(value):
    return (isinstance(value, str) and bool(norm(value))
            and norm(value) not in {"na", "tbd", "none", "unknown", "unspecified", "null",
                                    "待核", "待定", "待核实", "未知", "不详", "未填写", "未提供", "不适用"})


def month(value):
    return bool(isinstance(value, str) and re.fullmatch(r"(?:19|20)\d\d-(?:0[1-9]|1[0-2])", value))


def identity(link):
    """A source key, not proof that two distinct URLs belong to different people."""
    if not isinstance(link, str) or any(c.isspace() for c in link):
        return ""
    try:
        parsed = urlsplit(link)
        host = (parsed.hostname or "").removeprefix("www.")
        if (parsed.scheme != "https" or not re.fullmatch(r"(?:[a-z0-9][a-z0-9-]*\.)+[a-z]{2,}", host)
                or parsed.username is not None or parsed.password is not None):
            return ""
        path = parsed.path.rstrip("/")
        if host == "linkedin.com" or host.endswith(".linkedin.com"):
            match = re.match(r"^/in/([^/]+)", path)
            return "linkedin.com/in/" + match[1].casefold() if match else ""
        if (host == "scienti.minciencias.gov.co"
                and path == "/cvlac/visualizador/generarCurriculoCv.do"):
            # All CvLAC profiles share one route. Keep the ID's leading zeros.
            codes = [v for k, v in parse_qsl(parsed.query, keep_blank_values=True) if k == "cod_rh"]
            if len(codes) != 1 or not re.fullmatch(r"[0-9]+", codes[0]):
                return ""
            return host + path + "?cod_rh=" + codes[0]
        keys = [(k, v) for k, v in parse_qsl(parsed.query) if k.lower() in ("id", "user", "pid", "profile")]
        return host + path + ("?" + urlencode(sorted(keys)) if keys else "")
    except ValueError:
        return ""


def shared_school_report(value):
    # This institutional report is used across people and programs for the
    # New Brunswick / Rutgers Health boundary. It contains no individual dates.
    if not identity(value):
        return False
    parsed = urlsplit(value)
    return ((parsed.hostname or "").removeprefix("www.") == "irds.rutgers.edu"
            and unquote(parsed.path).rstrip("/") == "/IPEDS_page.html")


def campus_list(value):
    """Identify shared class lists separately from individual profiles."""
    if not identity(value):
        return ""
    parsed = urlsplit(value)
    if not (parsed.hostname or "").endswith(".edu"):
        return ""
    page = unquote(parsed.path).rstrip("/").rsplit("/", 1)[-1].casefold()
    if re.fullmatch(r"(?:19|20)\d\d-(?:masters|ms|phd)-students(?:\.html?)?", page):
        return "class"
    if re.fullmatch(r"20\d{2}[-_]20\d{2}_(?:residential|online)ms_merged(?:_r\d+)?\.pdf", page):
        return "class"
    if (page.endswith(".pdf") and re.search(r"(?:commencement|convocation)[._ -]*(?:program|booklet|book)|\b(?:grad|ugrad)[\w.-]*program[_ -]book", page)):
        return "award"
    if "/grad-lists/" in parsed.path and re.search(r"/\d{4}-(?:spring|summer|fall|winter)-grad/", parsed.path):
        return "award"
    return ""


def roster(payload):
    if payload.get("ranking") != RANKING:
        raise ValueError("榜单须为 " + RANKING)
    refs = payload.get("ranking_sources")
    if not isinstance(refs, list) or not refs or not all(identity(x) for x in refs):
        raise ValueError("缺少排名出处")
    schools = {}
    for rank, school in payload.get("ranks", []):
        key = norm(school)
        if not real(school) or key in schools or type(rank) is not int or not 1 <= rank <= 100:
            raise ValueError("校名重复或排名不在 1–100")
        schools[key] = (school, rank)
    if not schools:
        raise ValueError("缺少按实际授位校区整理的排名对照")
    return schools


def attested_role_month(record):
    """A dated byline or speaker bio can confirm the job on a personal CV.

    Treat the dated document as a checkpoint, never as a resignation date.
    Checking the same individual and reading the exact role is a manual step.
    """
    proof = record.get("dated_role")
    seen = record.get("confirmed_through")
    first = record.get("start")
    if (not isinstance(proof, dict) or proof.get("reviewed") is not True
            or proof.get("kind") not in ("dated_speaker_bio", "dated_employer_profile")
            or not month(seen) or not month(first) or first > seen
            or record.get("end") != "present" or "visible_months" in record
            or not real(proof.get("section")) or not real(proof.get("person_id"))
            or proof.get("source") not in ("additional", "supplement")):
        return ""
    link = proof.get("url")
    if (not identity(link) or not urlsplit(link).path.strip("/")
            or shared_school_report(link) or campus_list(link)
            or re.search(r"(?:^|\.)(?:linkedin\.com|orcid\.org)$", urlsplit(link).hostname or "")):
        return ""
    explanation = record.get("end_basis", "")
    location = proof["section"]
    if (not real(explanation) or seen not in explanation
            or not re.search(r"(?<!\d)" + re.escape(seen) + r"(?!\d)", location)):
        return ""
    for field in ("org", "title"):
        value = record.get(field)
        if (not real(value) or value != proof.get(field)
                or value not in explanation or value not in location):
            return ""
    return seen if proof.get("month") == seen else ""


def binds_dated_role(person, role):
    """Require a separate, verified employer/event page for this person."""
    proof = role["dated_role"]
    link = proof["url"]
    return (person.get("kind") in ("cv", "personal", "linkedin")
            and not identity(person.get("url")).startswith("orcid.org/")
            and person.get("complete_history_checked") is True
            and proof["person_id"] == person.get("id")
            and person.get(proof["source"]) == link
            and real(person.get("section")) and link in person["section"].split()
            and identity(link) not in (identity(person.get("url")), identity(person.get("program_source")))
            and role.get("month_sources") == ["url", "url"])


def active_month(record):
    """An explicit independent record or an observed, consistent duration."""
    if "dated_role" in record:
        return attested_role_month(record)
    first, seen, length = (record.get(key) for key in ("start", "confirmed_through", "visible_months"))
    if (record.get("end") != "present" or not month(first) or not month(seen)
            or seen < first or type(length) is not int or length < 1):
        return ""
    months = (int(seen[:4])-int(first[:4]))*12 + int(seen[5:])-int(first[5:]) + 1
    if months != length:
        return ""
    years, rest = divmod(length, 12)
    parts = ([str(years) + (" yr" if years == 1 else " yrs")] if years else [])
    if rest:
        parts.append(str(rest) + (" mo" if rest == 1 else " mos"))
    proof = record.get("end_basis")
    if not real(proof) or seen not in proof:
        return ""
    label = " ".join(parts)
    if not re.search(r"\bPresent\s*·\s*"+re.escape(label)+r"(?!\w|\s+\d+\s+mos?\b)", proof, re.I):
        return ""
    return seen


def dated_after(record, grad):
    """A bare Present label does not establish that a role continued after graduation."""
    end = record["end"] if record["end"] != "present" else active_month(record)
    return record["start"] > grad or end > grad


def roster_month(person, key):
    """A shared list needs a checked conferral entry tied to the same campus and source."""
    ref = person.get("award_roster")
    if (not isinstance(ref, dict) or ref.get("school") != person.get("school")
            or ref.get("month") != person.get("grad") or ref.get("source") != person.get(key)
            or not real(ref.get("entry")) or not identity(person.get("program_source"))):
        return False
    parsed = urlsplit(ref["source"])
    program = urlsplit(person["program_source"])
    if (parsed.hostname or "").split(".")[-2:] != (program.hostname or "").split(".")[-2:]:
        return False
    years = {int(x) for x in re.findall(r"(?<!\d)(?:19|20)\d{2}(?!\d)", unquote(parsed.path))}
    # Some commencements group the prior year's summer and fall awards.
    year = int(person["grad"][:4])
    return not years or bool(years.intersection({year, year+1}))


def supported_months(person, block, description):
    # The pair is ordered: entry/start and completion/end. It points to
    # material that was actually checked, and is not a substitute for review.
    keys = block.get("month_sources")
    if keys is not None:
        if not isinstance(keys, list) or len(keys) != 2:
            return False
        for pos, key in enumerate(keys):
            if key not in ("url", "additional", "supplement", "program_source") or not identity(person.get(key)):
                return False
            page_kind = campus_list(person[key])
            if (shared_school_report(person[key]) or page_kind == "class"
                    or page_kind == "award" and (block is not person or pos != 1
                    or person.get("award_month_source") != key or not roster_month(person, key))):
                return False
            source_id = identity(person[key])
            if source_id == identity(person.get("program_source")):
                if (block is not person or pos != 1 or key != "program_source"
                        or not real(person.get("award_registry"))):
                    return False
    elif identity(person.get("url")) == identity(person.get("program_source")):
        return False
    if block.get("months_inferred") is not None and block.get("months_inferred") is not False:
        return False
    if re.search(r"(?:linkedin|领英)[^。；，,;\n]{0,24}(?:起止月|起讫月|入学.{0,5}毕业月|both months|start and end months)(?!.{0,5}(?:由|取自|来自)\s*ORCID)", description, re.I):
        # A source that explicitly supplies both dates must be the link for
        # each of them. A LinkedIn profile used only as a cross-check is different.
        if not all(identity(person.get(k)).startswith("linkedin.com/in/") for k in (keys or ["url"])):
            return False
    if "orcid" in description.casefold() and not any(
            (urlsplit(person.get(field) or "").hostname or "").removeprefix("www.") == "orcid.org"
            for field in ("url", "additional", "supplement")):
        return False
    if block is person:
        # Class membership is not evidence of the month a degree was awarded.
        if (person.get("award_month_source") is not None or person.get("award_roster") is not None or re.search(
                r"(?:授位月|毕业月).{0,30}(?:毕业名册|授位名册|毕业手册|convocation program)", description, re.I)):
            selected = person.get("award_month_source")
            if not keys or selected not in ("additional", "supplement", "program_source") or keys[1] != selected:
                return False
            if not roster_month(person, selected):
                return False
            if (campus_list(person[selected]) != "award"
                    and not (selected == "program_source" and real(person.get("award_registry")))):
                return False
    elif "orcid" in str(block.get("end_basis", "")).casefold():
        endpoint = person[(keys or ["url", "url"])[1]]
        if (urlsplit(endpoint).hostname or "").removeprefix("www.") != "orcid.org":
            return False
    # Reject explicit assumptions, including when a machine-readable date
    # is present. A more precise second source may resolve a year-only entry.
    says_guess = re.search(
        r"(?:months?|dates?)\W+(?:(?:are|were|is|was)\W+)?(?:inferred|guessed|assumed|estimated|imputed|extrapolated)\b|"
        r"(?:inferred|guessed|assumed|estimated|imputed|extrapolated)\s+(?:the\s+)?(?:entry |work |role |job |graduation |start |end )?(?:months?|dates?)\b|"
        r"(?:按照|根据|按|由|从|依据)(?:原文)?(?:年份|学期|季度|季节|学制|课程表).{0,7}(?:推算|猜测|预估|推定|估计|估算|推断|补成|补齐)|"
        r"(?:月份|日期|起止月|入学月|毕业月)(?:系|是|为|根据|均为|暂按)?(?:推算|猜测|预估|推定|估计|推断|估算)",
        description, re.I)
    if says_guess:
        return False
    if re.search(r"\byears? only\b|(?:exact )?(?:months?|dates?) (?:not supplied|unknown|missing|not provided)|"
                 r"仅有年份|仅列年份|只列年份|只到年份|只有年份|未提供月份|月份缺失|没有月份", description, re.I):
        if not keys or all(identity(person[k]) == identity(person["url"]) for k in keys):
            return False
    return True


def participation_type(title):
    """Exclude participation and service without treating a real staff job as volunteering."""
    name = " ".join(title.casefold().split())
    if re.search(r"\b(?:summer fellowship|research workshop) participant$", name):
        return "科研参与"
    if name == "research elective":
        return "课程训练"
    if re.fullmatch(r"(?:(?:graduate|undergraduate|doctoral|visiting|master'?s?|ph\.?d\.?) )?research student(?: *[·:\-–—].*)?", name):
        return "研究生训练"
    if (re.search(r"\b(?:ph\.?\s?d\.?|doctoral)\s+(?:graduate\s+)?(?:student(?:\s+researcher)?|candidate)\b", name)
            and not re.search(r"\b(?:(?:research|teaching|graduate) (?:assistant|associate|fellow)|intern(?:ship)?"
                              r"|co-?op|student worker|instructor|tutor|grader|lecturer|trainee|coordinator)\b", name)):
        return "研究生训练"
    if re.fullmatch(r"graduate student\s*[·:\-–—]\s*research", name):
        return "研究生训练"
    if (re.search(r"\b(?:director|manager|coordinator) of volunteer (?:services|programs?|engagement)\b", name)
            or re.search(r"\bvolunteer (?:coordinator|manager|services director)\b.*\bpaid\b", name)) and not re.search(r"\bunpaid\b", name):
        return None
    if re.search(r"\b(?:volunteer|voluntary|unpaid service)\b|志愿者|志願者|义工|義工", name):
        return "志愿经历"
    if re.search(r"^(?:(?:mandatory|compulsory|required|obligatory|national) )?military service"
                 r"(?:$|\s*(?:[(:·/,\-–—]|as a conscript))|^(?:义务兵役|義務兵役|服兵役|服役|兵役)$", name):
        return "服役"
    if re.search(r"\b(?:research without compensation|unpaid research(?:er)?)\b|无薪科?研|無薪科?研", name):
        return "无薪科研"
    if re.search(r"\blab(?:oratory)? participation\b|^科研参与$", name):
        return "科研参与"
    if (re.search(r"(?:^|[·:–—\s-])(?:expert |ad hoc |journal )?peer reviewer$", name)
            or re.fullmatch(r"(?:peer reviewer|journal referee)(?:(?: for | [·:–—-] ).+)?", name)
            or re.search(r"(?:^| )proposal review task force(?: \(.+\))?$", name)):
        return "学会与评审服务"
    if name in ("client", "course participant", "co-coordinator · journal club"):
        return "教学参与"
    return None


def is_employment_role(role):
    """A volunteer item, coursework or training participation alone is insufficient."""
    if role.get("category") in {"志愿经历", "社区服务", "教学参与", "科研参与", "无薪科研", "服役", "研究生训练", "课程训练", "学生创业项目", "学会与评审服务"}:
        return False
    return not participation_type(role["title"])


def is_post_role(role, grad):
    return is_employment_role(role) and dated_after(role, grad)


def post_role_index(people):
    """Zero-based positions in the original timeline, not a count of full-time jobs."""
    return {p["id"]: [i for i, r in enumerate(p["roles"]) if is_post_role(r, p["grad"])]
            for p in people}


# UW–Madison's Biomedical Data Science degree has not always required
# the same field of concentration. Check the edition, not just the host.
MADISON_BMI_GUIDES = {
    ("guide.wisc.edu", "/pdf/2018-2019-spring-grad.pdf"): 2018,
    ("guide.wisc.edu", "/pdf/2019-2020-spring-grad.pdf"): 2019,
    ("biostat.wiscweb.wisc.edu", "/wp-content/uploads/sites/1008/2023/03/2022-2023-BDS-GRAD-Handbook.pdf"): 2022,
}


# The two Hopkins pathways and the Rice specialization have similar
# names to other programs. A link to any page at the same university
# does not identify a particular qualification.
def catalog_program(url):
    parsed = urlsplit(url or "")
    host = (parsed.hostname or "").removeprefix("www.")
    path = unquote(parsed.path).rstrip("/")
    if host == "stat.rice.edu" and path == "/~dobelman/M.Stat/mstat.specialization.html":
        return "rice-stat"
    for slug, key in (("health-sciences-informatics-research-ms", "jhu-research"),
                      ("applied-health-sciences-informatics-ms", "jhu-applied")):
        if host == "e-catalogue.jhu.edu":
            prefix = "/medicine/graduate-programs/" + slug
            if path in (prefix, prefix + "/" + slug + ".pdf"):
                return key
        if host == "bids.jhmi.edu":
            base = "/degrees-and-tracks/" + slug
            if path == base or key == "jhu-applied" and path in (base + "/onsite", base + "/online"):
                return key
    return ""


def rutgers_health_program(url):
    parsed = urlsplit(url or "")
    host = (parsed.hostname or "").removeprefix("www.")
    path = unquote(parsed.path).rstrip("/")
    if host == "catalogs.rutgers.edu":
        return bool(re.fullmatch(r"/generated/shp_2325/pg(?:180|183|186)\.html", path))
    return (host == "online.rutgers.edu" and path == "/programs/campus/rutgers-health"
            or host == "shp.rutgers.edu" and path == "/ms-health-informatics")


def minnesota_data_science_url(url):
    parsed = urlsplit(url or "")
    host = (parsed.hostname or "").removeprefix("www.")
    return (host == "sph.umn.edu"
            and unquote(parsed.path).rstrip("/") == "/academics/graduate/mph/data-science")


def madison_guide(url):
    """Identify catalogs independently of the selected edition or anchor."""
    parsed = urlsplit(url or "")
    host = (parsed.hostname or "").removeprefix("www.")
    path = unquote(parsed.path).casefold()
    return (host == "guide.wisc.edu"
            or host == "biostat.wiscweb.wisc.edu" and "handbook" in path)


def madison_bmi_cohort(person):
    if not month(person.get("from")):
        return False
    source = urlsplit(person["program_source"])
    year = MADISON_BMI_GUIDES.get((source.hostname, source.path))
    if year is None:
        return False
    # For readmission or a change of program use a separately documented
    # effective month. It must itself fall within the person's enrollment.
    effective = person.get("requirements_from", person["from"])
    if not month(effective) or not month(person.get("grad")) or not person["from"] <= effective <= person["grad"]:
        return False
    if effective != person["from"]:
        reason = person.get("requirements_basis")
        if (not real(reason)
                or re.search(r"\b(?:no|not|never|without|unverified|unknown|pending|declined|denied|"
                             r"refused|cancelled|rejected|unsuccessful|unconfirmed|didn['’]?t)\b|"
                             r"未|没有|待[查核]|不确定|不予|拒绝|否决|未获|无法|取消", reason, re.I)
                or not re.search(r"\b(?:re[- ]?admi(?:ssion|tted)|re[- ]?enroll(?:ment|ed)|"
                                 r"chang(?:ed|e)(?: of)? (?:academic )?(?:program|major)s?|"
                                 r"transfer(?:red)? (?:into|to|of) (?:the )?program)\b|重新入学|复学|转入|变更项目|转专业", reason, re.I)):
            return False
    return f"{year}-08" <= effective < f"{year+1}-08"


def problem(person, schools, cutoff, require_start):
    if person.get("flag"):
        return "manual_hold"
    if not re.fullmatch(r"P[0-9]{4,}", str(person.get("id", ""))):
        return "invalid_id"
    if not real(person.get("person_key")):
        return "identity_missing"
    school = schools.get(norm(person.get("school", "")))
    rank = person.get("rank")
    if not school or type(rank) is not int or school != (person.get("school"), rank):
        return "rank_mismatch"
    track = person.get("track")
    if track not in TRACKS:
        return "track"
    if person.get("kind") not in KINDS or not identity(person.get("url")):
        return "source"
    if any(person.get(key) and not identity(person[key]) for key in ("additional", "supplement", "program_source")):
        return "source"
    if person.get("program_source") and not (urlsplit(person["program_source"]).hostname or "").endswith(".edu"):
        return "program_source"
    if (person["kind"] == "linkedin") != identity(person["url"]).startswith("linkedin.com/in/"):
        return "source"
    for field in ("url", "additional", "supplement"):
        if not person.get(field):
            continue
        if field == "url" and (shared_school_report(person[field]) or campus_list(person[field])):
            return "source"
        if (madison_guide(person[field]) or catalog_program(person[field])
                or rutgers_health_program(person[field]) or minnesota_data_science_url(person[field])):
            return "source"
        parsed = urlsplit(person[field])
        host = (parsed.hostname or "").removeprefix("www.")
        if host == "orcid.org" or host.endswith(".orcid.org"):
            if (host != "orcid.org" or field == "url" and person["kind"] != "personal"
                    or not re.fullmatch(r"/\d{4}-\d{4}-\d{4}-\d{3}[\dX]/?", parsed.path)
                    or not real(person.get("awarding_entry"))
                    or person.get("owner_asserted") is not True
                    or "education" not in str(person.get("section", "")).lower()
                    or "employment" not in str(person.get("section", "")).lower()):
                return "profile_evidence"
    if person.get("reviewed") is not True or person.get("awarded") is not True:
        return "review_missing"
    for field in ("section", "degree", "education"):
        if not real(person.get(field)):
            return "education"
    degree = norm(person["degree"])
    title = person["degree"].strip().casefold().replace(".", "")
    title = re.sub(r"^online\s+", "", title)
    # Accept postfixed MS only for an exact field title. Keep the original
    # printed degree string in the output, including punctuation and order.
    postfix = re.fullmatch(r"(computational biology|medical informatics),?\s+(?:ms|msc|master of science)", title)
    if postfix:
        title = "ms in " + postfix[1]
    campus_key = norm(person["school"])
    program_url = person.get("program_source") or ""
    # Rutgers Health is reported with New Brunswick in IPEDS. A teaching
    # location (including an online course) does not create a Newark slot.
    if rutgers_health_program(program_url) or "rutgershealth" in degree:
        if (campus_key != "rutgersthestateuniversityofnewjersey" or track != "HI"
                or "healthinformatics" not in degree or person.get("award_registry")):
            return "program_source"
    if minnesota_data_science_url(program_url) and (
            campus_key != "universityofminnesota" or track != "HDS" or person.get("award_registry")):
        return "program_source"
    if shared_school_report(program_url):
        return "program_source"
    if madison_guide(program_url):
        if campus_key != "universityofwisconsinmadison" or person.get("award_registry"):
            return "program_source"
        if ("biomedicaldatascience" not in degree and
                (urlsplit(program_url).path.startswith("/pdf/") or "handbook" in program_url.casefold())):
            return "program_source"
    if campus_key == "universityofwisconsinmadison" and "biomedicaldatascience" in degree:
        if track != "BMI" or not re.fullmatch(
                r"(?:m(?:s|sc)|master of science(?:\s*\(ms\))?|master['’]s)\s*(?:[,–:—-]\s*|\s+in\s+|\s+)biomedical data science"
                r"(?:\s*\((?:bds|ms|msc)\))?", title):
            return "major"
    edition = catalog_program(program_url)
    if edition and person.get("award_registry"):
        return "program_source"
    if "healthsciencesinformatics" in degree or edition.startswith("jhu-"):
        applied = "appliedhealthsciencesinformatics" in degree
        suffix = (r"applied health sciences informatics(?:\s*[\(,–:—-]\s*(?:online|onsite|on-site)\)?)?"
                  if applied else r"health sciences informatics(?:\s*[\(,–:—-]?\s*research\)?)?")
        if (track != "HI" or not campus_key.startswith("johnshopkinsuniversity")
                or not re.fullmatch(r"(?:ms|msc|master of science(?:\s*\(ms\))?)"
                                    r"(?:\s+in\s+|\s*[,–:—-]\s*|\s+)" + suffix, title)):
            return "major"
        if edition != ("jhu-applied" if applied else "jhu-research"):
            return "program_source"
    rice_full = re.match(r"^(?:professional\s+)?master(?:['’]?s)? (?:of|in) statistics\b", title)
    if (re.match(r"^mstat\b", title) or edition == "rice-stat"
            or campus_key == "riceuniversity" and rice_full):
        if (campus_key != "riceuniversity" or track != "BIOSTAT"
                or edition != "rice-stat" or not real(person.get("track_basis"))):
            return "program_source"
        field = title[rice_full.end():] if rice_full else re.sub(r"^mstat\b", "", title)
        field = norm(field.replace("&", " and "))
        if not re.fullmatch(r"(?:mstat)?(?:with)?(?:(?:a)?(?:speciali[sz]ation|concentration|track))?"
                            r"(?:in)?bioinformaticsstatisticalgeneticsandbiostatistics", field):
            return "degree"
        title = "master of statistics, bioinformatics, statistical genetics, and biostatistics"
    # Split the credential first. In "Master of Public Health, Data Science"
    # the word 'health' belongs to the degree, not to the subject that follows.
    mph = re.match(r"^(?:master(?:['’]?s)?\s+(?:of|in)\s+public\s+health|mph)\b", title)
    if mph:
        field = title[mph.end():].strip(" ,·:/–—-()")
        field = re.sub(r"^mph\b", "", field).strip(" ,·:/–—-()")
        title = "mph, " + field
        if campus_key == "universityofminnesota" and "datascience" in norm(field) and track == "HDS":
            field_key = norm(field)
            if not re.fullmatch(r"(?:in)?(?:publichealth)?datascience"
                                r"(?:(?:with)?(?:a)?(?:minorinbiostatistics|biostatisticsminor))?", field_key):
                return "major"
            if (not month(person.get("from")) or not month(person.get("grad"))
                    or person["from"] < "2022-08" or person["grad"] < "2024-01"):
                return "degree_dates"
            if "publichealthdatascience" not in field_key:
                if not minnesota_data_science_url(program_url) or not real(person.get("track_basis")):
                    return "track_basis"
            title = "mph, public health data science"
        if track == "HDS" and norm(person["school"]) in ("northwesternuniversity", "northwesternuniversitynu"):
            # The catalog and course description use two official names.
            if not re.fullmatch(r"(?:in)?(?:(?:with)?(?:a)?concentration(?:in)?(?:publichealth)?datascience|"
                                r"(?:publichealth)?datascienceconcentration|publichealthdatascience)", norm(field)):
                return "major"
            host = urlsplit(person.get("program_source") or "").hostname or ""
            if host != "northwestern.edu" and not host.endswith(".northwestern.edu"):
                return "program_source"
            if not real(person.get("track_basis")):
                return "track_basis"
            title = "mph, public health data science concentration"
    short_title = re.match(r"^(mba|msba|msqm|mdsh|msa|msha)\b", title)
    if short_title:
        key = short_title[1]
        if key == "mba" and norm(person["school"]) == "carnegiemellonuniversity":
            key = "tepper"
        if key in ("msa", "msha") or (key == "msba" and norm(person["school"]).startswith("washingtonuniversityinstlouis")):
            key = "olin"
        campus, suffix, field = PROFESSIONAL_TITLES[key]
        host = urlsplit(person.get("program_source") or "").hostname or ""
        if (track != "HDS" or field not in degree or not real(person.get("track_basis"))
                or not norm(person["school"]).startswith(campus)
                or not (host == suffix or host.endswith("." + suffix))):
            return "degree"
    elif re.match(r"^mse\b", title):
        if track != "BIOINF" or "computationalbiomedicalengineeringandbioinformatics" not in degree:
            return "degree"
    elif not re.match(r"^(?:master(?:['’]?s)?|m(?:s|a|ph|hi|bi|msc|eng|sc|sph)|sm|scm)\b", title):
        return "degree"
    if (re.search(r"expected|candidate|inprogress|anticipated|notcompleted|incomplete|withdrawn|notawarded|notconferred|nondegree|notreceived|discontinued|uncompleted|notfinished|notgraduated|didnotgraduate|pending|unfinished|notgranted|notyet|didnot|notearned|droppedout|dropout|withdrawal|ongoing|student|enrolled|未毕业|未完成|在读|预计|肄业|就读|未获|未授|待授|预期|退学|待颁", degree)
            or not matches_major(title, track)):
        return "major"
    title = re.split(r"\b(?:work experience|employment|job title|career interests?|research(?: interests?|"
                     r" focus| areas?| topics?| projects?| in| on| speciali[sz]ation)?|dissertation|"
                     r"practicum|publications?|internships?|teaching|volunteering|workshops?|"
                     r"seminars?|capstone|labs?|laboratory|co-?curricular)\b|研究主题|研究兴趣|研究方向|课题|实习|论文", title)[0]
    if re.search(r"[(\[]\s*(?:elective|minor|certificate|short course)\s*[)\]]", title):
        return "major"
    major = re.split(r"\b(?:minor(?:ed|ing)?|certificates?|electives?|coursework|project|thesis|module|nondegree|courses?)\b|辅修|证书|选修|毕业论文|课程", title)[0]
    # A certificate or elective can follow the field it qualifies.
    parts = re.split(r"\b(?:with|plus|and|in addition to)\b|[,/;+·()–—]", title)
    for part in parts:
        if (re.search(r"\b(?:minor|certificates?|electives?|coursework|module|courses?)\b", part)
                and matches_major(part, track)):
            major = title[:min(len(major), title.find(part))]
            break
    if not matches_major(major, track):
        return "major"
    pathway = re.search(r"\b(?:concentration|speciali[sz]ation|specialty|pathway|track|option|"
                        r"emphasis|stream|subprogram|focus|concentrat(?:ing|ed)|speciali[sz](?:ing|ed))\b"
                        r"|专业方向|专门方向|分支|分轨", major)
    compact = norm(major)
    alias = next((key for key in NAMED_PATHWAYS if key in compact), None)
    if pathway or alias or not matches_major(major, track, direct=True):
        host = urlsplit(person.get("program_source") or "").hostname or ""
        if not real(person.get("track_basis")) or not host.endswith(".edu"):
            return "track_basis"
        if alias:
            campus, *domains = NAMED_PATHWAYS[alias]
            if alias == "biomedicaldatascience" and norm(person["school"]) == "universityofwisconsinmadison":
                campus, domains = "universityofwisconsinmadison", ("wisc.edu",)
                if not madison_bmi_cohort(person):
                    return "program_source"
            if not norm(person["school"]).startswith(campus) or not any(
                    host == suffix or host.endswith("." + suffix) for suffix in domains):
                return "program_source"
    # The applied bioinformatics concentration is part of GW's HDS degree.
    if (norm(person["school"]).startswith("georgewashingtonuniversity")
            and re.match(r"^(?:ms|msc|master(?:s)?(?:ofscience)?)(?:in)?healthdatascience", compact)
            and track != "HDS"):
        return "major"
    directions = {t for t in TRACKS if matches_major(major, t)}
    if len(directions) > 1 and not real(person.get("track_basis")):
        return "track_basis"
    if (("biomedicalandhealthinformatics" in compact or "healthandbiomedicalinformatics" in compact
         or "biomedicalinformatics" in compact) and track == "HI"):
        return "major"
    if "healthandmedicalinformatics" in compact and track != "HI":
        return "major"
    if ("computationalbiology" in compact and "bioinformatics" in compact and track == "BIOINF"):
        return "major"
    grad = person.get("grad")
    start = person.get("from")
    if not month(grad) or grad > cutoff or (start and (not month(start) or start > grad)):
        return "degree_dates"
    if require_start and not start:
        return "entry_month"
    if not supported_months(person, person, str(person.get("degree_evidence", ""))):
        return "degree_month_source"
    if (re.search(r"(?<!\d)(?:19|20)\d{2}(?!-(?:0[1-9]|1[0-2])(?!\d)|\d)|"
                  r"(?:未列|未给|未提供|未注明|没有|缺少|没列|缺失).{0,6}(?:月份|年月|起止月|入学月|毕业月|时间|日期)|"
                  r"(?:本人)?(?:未另列|未披露|未列出|没列)(?:其他|更早)(?:教育|学位|学历)|"
                  r"\b(?:months?|dates?) (?:not supplied|unknown|missing|not provided)\b",
                  person["education"], re.I)
            and not real(person.get("education_caveat"))):
        return "education_precision"
    roles = person.get("roles")
    if not isinstance(roles, list) or not roles:
        return "no_roles"
    seen = set()
    for role in roles:
        if not isinstance(role, dict):
            return "role_fields"
        for k in ("title", "org"):
            if not real(role.get(k)):
                return "role_fields"
        if (re.search(r"\b(?:course project|class project|capstone project|student project|coursework|student club|"
                     r"course participant|published paper|club member|club president|elective credit)\b|课程项目|课程作业|学生社团|发表论文",
                     role["title"], re.I) or (re.search(r"\bresearch project\b", role["title"], re.I)
                    and not re.search(r"\b(?:manager|coordinator|assistant|analyst|director|lead|officer|scientist|"
                                      r"administrator|associate|technician|specialist|intern|fellow|researcher)\b",
                                      role["title"], re.I))
                or re.match(r"^(?:ph\.?d\.?|doctoral|m\.?s\.?c?\.?|masters?|graduate|undergraduate|m\.?p\.?h\.?)"
                            r"\s+(?:candidate|student)(?:\s*$|\s*[-–—:(·,]|\s+in\b)",
                            role["title"].strip(), re.I)
                and not re.search(r"\b(?:assistant|intern|fellow|technician|teaching|coordinator|employee|worker)\b",
                                  role["title"], re.I)
                or re.fullmatch(
                     r"(?:student\b.*(?:phd|doctoral|msc|master).*|.*\b(?:candidate|student)|(?:doctoral |research |team )?project|thesis|student|member|"
                     r"publication|award|class participant|在读|博士生|学生|硕士生|课题研究|毕业论文)",
                     role["title"].strip(), re.I) and not re.search(
                     r"\b(?:research|researcher|intern|assistant|fellow|technician|teaching)\b", role["title"], re.I)):
            return "not_role"
        if not real(role.get("detail")) and not (role.get("detail_status") == "not_listed"
                                                 and not role.get("detail")):
            return "role_detail"
        a, b = role.get("start"), role.get("end")
        if not month(a) or a > cutoff or not (b == "present" or (month(b) and a <= b <= cutoff)):
            return "role_dates"
        if "dated_role" in role:
            through = active_month(role)
            if not through or through > cutoff or not binds_dated_role(person, role):
                return "role_month_source"
        elif "confirmed_through" in role or "visible_months" in role:
            through = active_month(role)
            origin = role.get("month_sources")
            if (not through or through > cutoff or not isinstance(origin, list) or len(origin) != 2
                    or origin[1] not in ("url", "additional", "supplement")
                    or not identity(person.get(origin[1])).startswith("linkedin.com/in/")
                    or len({identity(person.get(f)) for f in ("url", "additional", "supplement")
                            if identity(person.get(f)).startswith("linkedin.com/in/")}) != 1):
                return "role_month_source"
        if not supported_months(person, role, " ".join(str(role.get(s, "")) for s in ("date_note", "end_basis", "detail"))):
            return "role_month_source"
        key = a, b, norm(role["org"]), norm(role["title"])
        if key in seen:
            return "repeated_role"
        seen.add(key)
    if not any(is_post_role(r, grad) for r in roles):
        return "no_after"
    if sum(is_employment_role(r) for r in roles) == 1 and (person.get("complete_history_checked") is not True
                            or not real(person.get("single_role_basis"))
                            or len(norm(person["single_role_basis"])) < 8
                            or re.search(r"notsure|incomplete|cannotverify|unverified|未核实|未核验|待核实|不确定|无法确认",
                                         norm(person["single_role_basis"]))):
        return "single_role_review"
    return None


def fill_quotas(eligible):
    """Match one person to one direction. Redistribute a full school if another route exists."""
    by_track, chosen = defaultdict(list), defaultdict(list)
    for row in eligible:
        by_track[row["track"]].append(row)
    taken = set()

    def append(track, tried, visited):
        if track in tried:
            return False
        tried.add(track)
        options = sorted(by_track[track], key=lambda r: (len(chosen[r["school"]]), r["id"]))
        for row in options:
            key = row["school"]
            if key in visited or row["id"] in taken:
                continue
            visited.add(key)
            slot = chosen[key]
            if len(slot) >= CAP:
                replace = next((r for r in slot if append(r["track"], tried, visited)), None)
                if replace is None:
                    continue
                slot.remove(replace)
                taken.remove(replace["id"])
            slot.append(row)
            taken.add(row["id"])
            return True
        return False

    order = sorted(TRACKS, key=lambda t: len(by_track[t]))
    for _ in range(TARGET):
        for track in order:
            append(track, set(), set())
    return taken


def allocate(eligible):
    """Preserve feasible counts per direction. Prefer breadth and fuller histories."""
    provisional = fill_quotas(eligible)
    if len(provisional) == len(eligible):
        return provisional
    quotas = Counter(p["track"] for p in eligible if p["id"] in provisional)
    # Min-cost integral flow. Parallel edges represent people and two school slots.
    # Reverse edges allow a later assignment to displace an earlier one.
    source, sink = ("start",), ("end",)
    graph = defaultdict(list)

    def add(u, v, limit, cost):
        edge = [v, limit, cost, len(graph[v])]
        back = [u, 0, -cost, len(graph[u])]
        graph[u].append(edge)
        graph[v].append(back)
        return edge

    for t in TRACKS:
        add(source, ("track", t), quotas[t], 0)
    n = len(provisional)
    max_detail = 3 * sum(len(p["roles"]) for p in eligible) + 1
    unchecked = (n + 1) * max_detail
    new_school = (n + 1) * unchecked
    for school in sorted({p["school"] for p in eligible}):
        add(("school", school), sink, 1, 0)
        add(("school", school), sink, CAP - 1, new_school)
    people = {}
    for p in sorted(eligible, key=lambda row: row["id"]):
        is_registry = registry_source(p)
        details = sum(1 + 2 * bool(role.get("detail")) for role in p["roles"])
        cost = int(not career_source(p)) * unchecked + int(is_registry) * max_detail - details
        people[p["id"]] = add(("track", p["track"]), ("school", p["school"]), 1, cost)
    for _ in range(n):
        dist, path = {source: 0}, {}
        queue, queued = deque([source]), {source}
        while queue:
            u = queue.popleft()
            queued.remove(u)
            for edge in graph[u]:
                v, remaining, cost, _back = edge
                if remaining <= 0 or (v in dist and dist[v] <= dist[u] + cost):
                    continue
                dist[v], path[v] = dist[u] + cost, (u, edge)
                if v not in queued:
                    queue.append(v)
                    queued.add(v)
        if sink not in path:
            raise RuntimeError("名额调配失败，未生成样本")
        v = sink
        while v != source:
            u, edge = path[v]
            edge[1] -= 1
            graph[v][edge[3]][1] += 1
            v = u
    return {key for key, edge in people.items() if not edge[1]}


def link_keys(row):
    out = []
    if re.fullmatch(r"P[0-9]{4,}", str(row.get("id", ""))):
        out.append(("id", row["id"]))
    if real(row.get("person_key")):
        out.append(("person", norm(row["person_key"])))
    for k in ("url", "additional", "supplement"):
        if k != "url" and (shared_school_report(row.get(k)) or campus_list(row.get(k))):
            continue
        if (k != "url" and identity(row.get(k)) and identity(row.get(k)) == identity(row.get("program_source"))
                and (urlsplit(row[k]).hostname or "").endswith(".edu")):
            continue
        if token := identity(row.get(k)):
            out.append(("url", token))
    return out


def role_signature(row):
    roles = row.get("roles")
    if not isinstance(roles, list):
        return ()
    return tuple(sorted((r["start"], r["end"], norm(r["org"]), norm(r["title"]))
                        for r in roles if isinstance(r, dict)
                        and real(r.get("org")) and real(r.get("title"))
                        and month(r.get("start")) and (r.get("end") == "present" or month(r.get("end")))))


def timeline_conflict(rows):
    """Review differences across versions, not concurrent jobs in a single source."""
    previous = []
    for row in rows:
        current = set(role_signature(row))
        for other in previous:
            for a, b, org, title in current - other:
                for c, d, other_org, other_title in other - current:
                    if (org, title) == (other_org, other_title) and max(a, c) <= min(b, d):
                        return True
        previous.append(current)
    return False


def audit(payload, require_start=True, *, include_leads=False):
    if not isinstance(payload, dict) or not isinstance(payload.get("people"), list):
        raise ValueError("需要包含 people 数组的私有 JSON 文件")
    day = date.fromisoformat(payload.get("checked", ""))
    schools = roster(payload)
    if day > date.today():
        raise ValueError("核验日期不能晚于今天")
    rows = payload["people"]
    reasons, held = [], []
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("个人记录格式错误")
        reasons.append(problem(row, schools, day.isoformat()[:7], require_start))

    if "post_roles" in payload:
        index = payload["post_roles"]
        try:
            expected_index = post_role_index(rows)
        except (KeyError, TypeError, AttributeError, IndexError) as exc:
            raise ValueError("post_roles 无法从现有时间线重建，请修正记录或移除旧索引") from exc
        if (not isinstance(index, dict)
                or any(not isinstance(v, list) or any(type(i) is not int for i in v) for v in index.values())
                or len(index) != len(rows) or index != expected_index):
            raise ValueError("post_roles 索引与履历不符，修改记录后请移除旧索引并重建")

    # Build the identity graph before excluding invalid rows. An incomplete CV
    # may be the only link between two aliases, and may also carry a hold.
    parent = list(range(len(rows)))
    first = {}

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i, row in enumerate(rows):
        tokens = link_keys(row)
        roles = role_signature(row)
        if len(roles) > 1:
            tokens.append(("timeline", roles))
        for token in tokens:
            parent[find(i)] = find(first.setdefault(token, i))
    groups = defaultdict(list)
    for i, row in enumerate(rows):
        groups[find(i)].append((row, reasons[i]))

    eligible = []
    for group in groups.values():
        valid = [r for r, why in group if not why]
        held.extend((r, why) for r, why in group if why)
        if not valid:
            continue
        conflict = any(why == "manual_hold" for _, why in group)
        for name in ("school", "track", "grad", "from"):
            known = {r[name] for r, _ in group if real(r.get(name))
                     and (name not in {"grad", "from"} or month(r[name]))}
            conflict |= len(known) > 1
        if conflict or timeline_conflict([row for row, _ in group]):
            held.extend((r, "identity_conflict") for r in valid)
        else:
            if not include_leads:
                held.extend((row, "history_review") for row in valid if not career_source(row))
                valid = [row for row in valid if career_source(row)]
                if not valid:
                    continue
            valid.sort(key=lambda r: (not career_source(r), -len(r["roles"]), r["id"], r["url"]))
            eligible.append(valid[0])
            held.extend((r, "duplicate_identity") for r in valid[1:])
    taken = allocate(eligible)
    pool = [p for p in eligible if p["id"] in taken]
    held += [(p, "reserve_limit") for p in eligible if p["id"] not in taken]
    counts = Counter(p["track"] for p in pool)
    colleges = Counter(p["school"] for p in pool)
    results = {
        "ranking": RANKING, "checked": day.isoformat(), "require_start": require_start,
        "people": len(pool), "target": TARGET * len(TRACKS), "schools": len(colleges),
        "largest_school": max(colleges.values(), default=0),
        "counts": {t: counts[t] for t in TRACKS},
        "gaps": {t: TARGET - counts[t] for t in TRACKS},
        "mode": "strict" if require_start and not include_leads else "exploratory",
        "include_leads": include_leads,
        "career_sources": sum(career_source(p) for p in pool),
        "registry_primary": sum(registry_source(p) for p in pool),
        "complete": require_start and not include_leads and all(counts[t] == TARGET for t in TRACKS),
        "exploratory_quota_met": (not require_start or include_leads) and all(counts[t] == TARGET for t in TRACKS),
        "segments": sum(len(p["roles"]) for p in pool),
        "after_graduation": sum(dated_after(r, p["grad"]) for p in pool for r in p["roles"]),
        "held": dict(Counter(reason for _, reason in held)),
        "note": "按本人材料逐段记录。Present 指资料中的在职状态。人数不代表就业率。"
    }
    return results, pool, held


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path, help="本地私有 JSON")
    parser.add_argument("--award-month-only", action="store_true",
                        help="单独测算放宽入学月的结果，仍需授予年月和逐段经历")
    parser.add_argument("--include-leads", action="store_true",
                        help="另算含本人 ORCID 和尚未核全履历的线索，不能证明完成正式配额")
    args = parser.parse_args()
    try:
        data = json.loads(args.file.read_text(encoding="utf-8-sig"))
        summary, _, _ = audit(data, not args.award_month_only, include_leads=args.include_leads)
    except (ValueError, TypeError, KeyError, AttributeError, OSError):
        parser.error("请检查本地输入路径、UTF-8、核验日期、榜单及私人记录格式。具体字段见 references/alumni.md。")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
