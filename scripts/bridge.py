"""Query documented credit-bearing offerings. Never grant admission credit."""
from __future__ import annotations

import argparse
from datetime import date
import json
import math
from pathlib import Path
import sqlite3
import sys
from urllib.parse import urlsplit

DB = Path(__file__).resolve().parents[1] / "resources" / "bridge.json"
STATUS = {
    "conditional": "可按公开条件送审",
    "comparator": "待补同学分面授对照",
    "review": "课程内容待项目核定",
    "skills": "可作能力证据",
    "prep": "仅作准备",
    "none": "未列指定补课",
    "caution": "网课限制，先要书面答复",
    "exclude": "不满足该项或层级不符",
    "partial": "覆盖不全或等效待核",
}
MODE = {"online": "线上，时间待核", "async": "线上异步", "sync": "线上同步"}
EXAM = {"check": "在华考试待确认", "proctor": "有监考要求", "conflict": "日期冲突",
        "remote_option": "免到校，境内监考待核", "local_required": "如设期末须现场监考",
        "local_possible": "可能要线下监考", "onsite": "到校，不适用", "verified": "境外考试已核实"}
GRADE = {"letter_option": "可选字母成绩", "letter_only": "仅字母成绩", "check": "须核字母成绩"}
STRENGTH = {"required": "必须", "skills": "能力证明", "conditional": "视路径而定",
            "recommended": "建议"}
SYSTEM = {"semester": "学期", "quarter": "学季"}


def check(test, where):
    if not test:
        raise ValueError(f"补课库字段有误或证据缺失 / {where}")


def official(url):
    parts = urlsplit(url)
    return parts.scheme == "https" and (parts.hostname or "").endswith(".edu")


def load(source=DB):
    data = json.loads(Path(source).read_text(encoding="utf-8-sig"))
    date.fromisoformat(data["checked"])
    check(data["schema"] == "bridge-v1" and data["currency"] == "USD", "schema")
    check(set(data["tracks"]) == {"HDS", "BIOINF", "HI", "BMI", "BIOSTAT", "COMPBIO"}, "tracks")
    for table in ("courses", "programs"):
        ids = [x["id"] for x in data[table]]
        check(len(ids) == len(set(ids)) and ids, table)
    offered = set()
    codes = {c["id"] for c in data["courses"]}
    paired = {o["section"].split()[0]: o.get("overlap_sections", [])
              for c in data["courses"] for o in c["offerings"] if o.get("overlap_sections")}
    for key, provider in data["providers"].items():
        check(provider["system"] in SYSTEM and provider["tuition"] > 0 and provider["other"] >= 0, key)
        check({"enroll", "rates", "admissions", "records"} <= provider["sources"].keys(), key)
        check(all(official(url) for url in provider["sources"].values()), key)
        for k, v in provider.get("cost_rules", {}).items():
            check(all(math.isfinite(x) and x >= 0 for x in (v if isinstance(v, list) else [v])), k)
        if provider.get("deadline"):
            date.fromisoformat(provider["deadline"])
    for course in data["courses"]:
        key = course["id"]
        check(course["provider"] in data["providers"] and course["units"] > 0, key)
        check(course["grading"] in GRADE and official(course["url"]) and course["offerings"], key)
        if course.get("corequisite"):
            co = course["corequisite"]
            check(co["units"] > 0 and official(co["url"]) and co["section"], key)
        comp = course.get("comparator")
        if comp:
            check(comp["credits"] == course["units"] and official(comp["source"]) and comp["section"], key)
        check(set(course.get("check_before", [])) <= codes - {key}, key)
        check(set(course.get("concurrent_ok", [])) <= set(course.get("check_before", [])), key)
        for item in course["offerings"]:
            ref = key, item["term"], item["section"], item["start"], item["end"]
            check(ref not in offered, ref)
            offered.add(ref)
            check(item["mode"] in MODE and item["exam"] in EXAM and official(item["schedule"]), ref)
            start = date.fromisoformat(item["start"])
            if item["end"]:
                check(date.fromisoformat(item["end"]) >= start, ref)
            else:
                check(start <= date.fromisoformat(item["last_start"]), ref)
            if item.get("starts"):
                choices = item["starts"]
                check(choices == sorted(set(choices)) and choices[0] == item["start"]
                      and choices[-1] == item["last_start"], ref)
                for day in choices:
                    date.fromisoformat(day)
            for other in item.get("overlap_sections", []):
                check(item["section"].split()[0] in paired.get(other, []), ref)
            if item["exam"] == "verified":
                check(item.get("china_exam_proof") and official(item["china_exam_proof"]), ref)
    for p in data["programs"]:
        check(p["track"] in data["tracks"] and p["policy"] in STATUS, p["id"])
        check(p["sources"] and all(official(url) for url in p["sources"]), p["id"])
        check(all(p[k] for k in ("credit", "cc", "mooc", "online", "evidence", "rule")), p["id"])
        for slot in p["slots"]:
            check(bool(slot.get("ask_en", "").strip()), p["id"] + " ask_en")
            tags = [tag for field in ("match", "partial", "exclude") for tag in slot[field]]
            check(len(tags) == len(set(tags)) and slot["required"] in STRENGTH, p["id"])
    for blocked in data["exclusions"]:
        check(blocked["reason"] and official(blocked["url"]), blocked["section"])
    return data


def fees(data, course):
    school = data["providers"][course["provider"]]
    credits = course["units"]
    tuition = round(credits * school["tuition"], 2)
    extras = round(credits * school["other"], 2)
    co = course.get("corequisite", {}).get("units", 0) * (school["tuition"] + school["other"])
    return {"corequisite_usd": co, "required_courses_usd": tuition + extras + co,
            "tuition_usd": tuition, "unit_fees_usd": extras, "subtotal_usd": tuition + extras,
            "application_usd": school["application"], "term_fee_usd": school.get("semester_fee")}


def assess(p, slot, c, school):
    """Return a lead for one requirement, never a transcript match or a waiver."""
    tag = c["tag"]
    notes = []
    if tag in slot["exclude"]:
        state = "exclude"
    elif tag in slot["partial"]:
        state = "partial"
    elif tag not in slot["match"]:
        return None
    elif slot["required"] == "recommended":
        state = "prep"
    elif slot["required"] == "skills":
        state = "skills"
    else:
        state = p["policy"]
    if state == "exclude":
        if p["id"] == "UW-BHI" and tag == "database":
            notes.append("官网明确排除 SQL。该数据库课程不能算作程序设计课。")
        elif p["id"] == "UIC-HI" and tag in {"statistics", "health_stats", "business_stats"}:
            notes.append("该课为本科层次，不能满足此路径的研究生统计要求。")
        else:
            notes.append("本项的课程内容或层级不符，请改查其他课程。")
    else:
        if p["policy"] == "caution":
            notes.append("另有网课及院校类型限制，须先获书面答复。")
        if slot.get("scope"):
            notes.append(slot["scope"])
        if school["system"] == "quarter" and slot["required"] in {"required", "conditional"}:
            notes.append("学季不能直接按学期计算，核对学时和大纲。")
        if p["id"] == "BU-BS":
            comp = c.get("comparator")
            notes.append("要有字母成绩。")
            if comp:
                notes.append(f"同校 {comp['term']} 线下班 {comp['section']} 同为 {comp['credits']} 学分。对照只核到该学期，其他学期另查。")
            else:
                notes.append("缺同校面授同学分的对照。")
                if state == "conditional":
                    state = "comparator"
            if school["system"] == "quarter" and tag == "linear":
                state = "partial"
        if possible_lab(c):
            notes.append("核实验学时、境外材料和考核。")
        if p["id"] == "JHU-BI" and tag == "survey":
            notes.append("同一门概论不能自动算作两门独立先修。")
    if not notes:
        notes.append({
            "prep": "按项目建议准备，不列作硬性先修。",
            "skills": "保留作业或项目成果，以证明所需技能。",
            "partial": "提交大纲核查范围，未证明可完整抵扣本项。",
        }.get(state, "核实学分数、授课方式、课程大纲和成绩单能否满足本项。"))
    return {"program": p["id"], "course": c["id"], "topic": slot["topic"],
            "strength": slot["required"], "scope": slot.get("scope"), "policy": p["policy"],
            "status": state, "label": STATUS[state],
            "notes": "".join(notes), "course_approved": None, "recognition": "unknown"}


def possible_lab(course):
    return course["code"].startswith(("BIO-", "CHM-"))


def matrix(data):
    for p in data["programs"]:
        for slot in p["slots"]:
            for c in data["courses"]:
                result = assess(p, slot, c, data["providers"][c["provider"]])
                if result:
                    yield result


def windows(data, course, on):
    provider = data["providers"][course["provider"]]
    for item in course["offerings"]:
        if item["end"] and item["end"] < on:
            timing = "已结束"
        elif (item["term"] == "2027SP" and provider.get("deadline")
              and provider["deadline"] < on):
            timing = "常规申请期已过"
        elif item.get("last_start", item["start"]) < on:
            timing = "已过开课日"
        elif item["start"] < on:
            timing = "部分开课日已过，核对剩余日期"
        else:
            timing = "查余位和注册期限"
        remaining = [x for x in item.get("starts", []) if x >= on]
        yield dict(item, timing=timing, remaining_starts=remaining)


def query(data, *, program=None, track=None, provider=None, term=None, keyword="",
          course_id=None, max_usd=None, on=None, china_exam=False, include_closed=False,
          include_excluded=False, topic=None):
    on = date.fromisoformat(on).isoformat() if on else date.today().isoformat()
    if max_usd is not None and (not math.isfinite(max_usd) or max_usd < 0):
        raise ValueError("金额须为非负有限数")
    if term and term not in {w["term"] for c in data["courses"] for w in c["offerings"]}:
        raise ValueError("未收录这个学期")
    programs = [p for p in data["programs"] if (not program or p["id"] == program)
                and (not track or p["track"] == track)]
    if not programs:
        raise ValueError("项目或方向编号不匹配")
    if provider and provider not in data["providers"]:
        raise ValueError("未收录这个授课机构")
    if course_id and not any(c["id"] == course_id for c in data["courses"]):
        raise ValueError("未收录这个课程编号")
    selected = {p["id"] for p in programs}
    if topic and (not program or topic not in {s["topic"] for s in programs[0]["slots"]}):
        raise ValueError("请提供对应项目和完整的单项要求")
    rows = [r for r in matrix(data) if r["program"] in selected and (not topic or r["topic"] == topic)
            and (include_excluded or r["status"] != "exclude")]
    specific = program or track
    result = []
    for c in data["courses"]:
        if course_id and course_id != c["id"] or provider and provider != c["provider"]:
            continue
        relevant = [r for r in rows if r["course"] == c["id"]]
        if specific and not relevant:
            continue
        def normalize(value):
            return "".join(value.casefold().split()).replace("-", "")
        search = normalize(keyword)
        co = c.get("corequisite", {})
        words = [c[k] for k in ("id", "code", "title", "zh", "tag", "provider")]
        words.extend([data["providers"][c["provider"]]["name"], co.get("code", ""), co.get("section", "")])
        words.extend({"database": ["SQL"], "linear": ["线代"],
                      "multicalc": ["多元微积分", "多重积分", "multivariable calculus",
                                    "multivariate calculus"]}.get(c["tag"], []))
        by_title = any(search in normalize(v) for v in words)
        costs = fees(data, c)
        if max_usd is not None and costs["required_courses_usd"] > max_usd:
            continue
        offerings = [w for w in windows(data, c, on) if (not term or w["term"] == term)
                     and (by_title or any(search in normalize(val) for val in
                          [w["section"], w["term"], w["start"], *w.get("starts", [])]))
                     and (not china_exam or w["exam"] == "verified")
                     and w["exam"] != "onsite"
                     and (include_closed or w["timing"] not in {"常规申请期已过", "已结束", "已过开课日"})]
        if offerings:
            result.append(dict(c, offerings=offerings, **costs, checks=relevant if specific else []))
    result.sort(key=lambda r: (
        bool(r["checks"]) and all(x["status"] == "exclude" for x in r["checks"]),
        r["required_courses_usd"], r["id"]))
    no_match = [{"program": p["id"], "topic": s["topic"], "required": s["required"]}
                for p in programs for s in p["slots"] if specific and (not topic or s["topic"] == topic) and not any(
                    r["program"] == p["id"] and r["topic"] == s["topic"]
                    and r["status"] not in {"exclude", "partial"} for c in result for r in c["checks"])]
    coverage = [{"program": p["id"], "topic": s["topic"], "scope": s["scope"],
                 "warning": "不能凭某一候选班或条目判断已经满足"}
                for p in programs for s in p["slots"] if specific and s.get("scope") and (not topic or s["topic"] == topic)]
    return {"as_of": on, "sequence_review": coverage, "checked": data["checked"], "currency": data["currency"],
            "notice": "单课小计不含每次申请、每学期固定费及教材等，不能视为总价。未核实不等于拒绝。"
                      "本表没有个人批复。付款前逐班核实在中国注册、考试与费用，再向项目核对书面认可。",
            "programs": programs if specific else [], "no_direct_candidate_in_filter": no_match,
            "providers": {k: v for k, v in data["providers"].items()
                          if any(c["provider"] == k for c in result)}, "courses": result}


def inquiry(data, program, course_id, section=None, **filters):
    p = next((p for p in data["programs"] if p["id"] == program), None)
    c = next((c for c in data["courses"] if c["id"] == course_id), None)
    if not p or not c:
        raise ValueError("请提供已收录的项目与课程编号")
    choices = query(data, program=program, course_id=course_id, **filters)["courses"]
    if not choices:
        raise ValueError("没有符合日期、预算或其他筛选条件的班次")
    offers = [w for w in choices[0]["offerings"] if not section or
              w["section"].split()[0] == section or w["start"] == section or w["section"] == section
              or section in w.get("remaining_starts", [])]
    if not offers:
        raise ValueError("班号或开课日未匹配")
    provider = data["providers"][c["provider"]]
    selected = " / ".join(
        w["section"] + " (" + w["term"] + ", "
        + (w["start"] + " to " + w["end"] if w["end"] else
           ", ".join(w.get("remaining_starts", [])) + " start options")
        + ")" for w in offers)
    links = " and ".join(dict.fromkeys(w["schedule"] for w in offers))
    if c.get("corequisite"):
        selected += " together with " + c["corequisite"]["code"]
    title = f"{provider['name']} {c['code']} {c['title']} ({c['units']} {provider['system']} credits)"
    checks = [m for m in choices[0]["checks"] if m["status"] != "exclude"]
    if not checks or any(o["timing"] in {"常规申请期已过", "已结束", "已过开课日"} for o in offers):
        raise ValueError("已过期或没有可询问的对应要求")
    subjects = {m["topic"] for m in checks}
    body = [s["ask_en"] for s in p["slots"] if s["topic"] in subjects]
    if any(m["status"] == "partial" for m in checks):
        body.append("The content may overlap only in part. What additional coursework, if any, would I need?")
    if (len(subjects) > 1 or c["id"] == "EICC-CHM-132" and p["id"] == "JHU-BI"):
        body.append("I am not assuming one course can count twice. Please specify which item it could cover.")
    if p.get("follow_up_en"):
        body.append(p["follow_up_en"])
    ask = " ".join(body)
    catalog = ""
    if c["url"] not in {w["schedule"] for w in c["offerings"]}:
        catalog = "Course information (" + c["url"] + "). "
    return {
        "provider_draft": f"Hello, I will live in mainland China throughout my studies. May I enroll in {title} "
            f"as a non-degree student from abroad? I am considering {selected}. Can all lectures, exams, "
            "identity checks and any labs be completed from China without travelling to the US? "
            "Please confirm any local proctor approval, software, time zones, prerequisites and international "
            "transcript evaluation, total fees, refund deadlines, letter grading and official transcript dates. "
            "Could you share the syllabus and the credit value of the corresponding campus course? Thank you.",
        "program_draft": f"Hello, I am preparing an application for {p['school']} {p['name']} for [intake]. "
            f"I plan to take {title} online from mainland China. {ask} "
            f"I am considering {selected}. Course schedule ({links}). {catalog}"
            "Could you confirm whether community-college credit is eligible, whether a letter-graded transcript "
            "is mandatory, what minimum grade, credit equivalence and topics you require, and when evidence "
            "must arrive, if applicable? This is for admission, not transfer credit. I can provide the syllabus. "
            "Thank you.",
        "sent": False}


def export_sqlite(data, target):
    """Produce a portable snapshot. An existing file is never overwritten."""
    path = Path(target)
    path.touch(exist_ok=False)
    db = sqlite3.connect(path)
    try:
        db.execute("PRAGMA foreign_keys=ON")
        db.executescript("""
        CREATE TABLE metadata (schema_version TEXT, checked TEXT, currency TEXT);
        CREATE TABLE tracks (id TEXT PRIMARY KEY, name TEXT);
        CREATE TABLE providers (id TEXT PRIMARY KEY, name TEXT, system TEXT, enrollment TEXT,
            evidence TEXT, application_details TEXT, deadline TEXT, deadline_note TEXT,
            tuition_per_unit REAL, fees_per_unit REAL, application_fee REAL, term_fee REAL,
            basis TEXT, extras TEXT, records TEXT, sources_json TEXT, cost_rules_json TEXT);
        CREATE TABLE courses (id TEXT PRIMARY KEY, provider TEXT REFERENCES providers(id), code TEXT,
            title TEXT, chinese TEXT, subject TEXT, credits REAL, grading TEXT, prerequisite TEXT,
            note TEXT, source TEXT, campus_comparison_json TEXT, corequisite_json TEXT, corequisite_credits REAL, check_before_json TEXT, concurrent_json TEXT);
        CREATE TABLE offerings (course TEXT REFERENCES courses(id), term TEXT, section TEXT,
            mode TEXT, start TEXT, end TEXT, exam TEXT, notes TEXT, schedule TEXT, last_start TEXT, exam_proof TEXT,
            start_dates_json TEXT, overlap_sections_json TEXT);
        CREATE TABLE exclusions (provider TEXT REFERENCES providers(id), code TEXT, term TEXT,
            section TEXT, reason TEXT, url TEXT);
        CREATE TABLE programs (id TEXT PRIMARY KEY, track TEXT REFERENCES tracks(id),
            school TEXT, name TEXT, credit TEXT, community_college TEXT, online TEXT,
            mooc TEXT, policy TEXT, requirements TEXT, focus TEXT, location TEXT, sources_json TEXT);
        CREATE TABLE requirements (program TEXT REFERENCES programs(id), topic TEXT, strength TEXT, scope TEXT,
            PRIMARY KEY(program,topic));
        CREATE TABLE inquiry_topics (program TEXT, topic TEXT, question_en TEXT NOT NULL, follow_up_en TEXT,
            PRIMARY KEY(program,topic), FOREIGN KEY(program,topic) REFERENCES requirements(program,topic));
        CREATE TABLE matches (program TEXT, topic TEXT, course TEXT REFERENCES courses(id),
            status TEXT, explanation TEXT, notes TEXT, recognition TEXT CHECK(recognition='unknown'),
            FOREIGN KEY(program,topic) REFERENCES requirements(program,topic),
            PRIMARY KEY(program,topic,course));
        CREATE VIEW prices AS SELECT c.id, p.name, c.code, c.chinese, c.credits, p.system,
            c.credits*p.tuition_per_unit AS tuition_usd, c.credits*p.fees_per_unit AS unit_fees_usd,
            c.credits*(p.tuition_per_unit+p.fees_per_unit) AS subtotal_usd,
            (c.credits+c.corequisite_credits)*(p.tuition_per_unit+p.fees_per_unit) AS required_courses_usd,
            p.application_fee AS application_usd, p.term_fee AS term_fee_usd, p.extras
            FROM courses c JOIN providers p ON c.provider=p.id;
        CREATE VIEW program_courses AS SELECT m.*, v.*, p.school, p.name AS degree, p.track
            FROM matches m JOIN prices v ON v.id=m.course JOIN programs p ON p.id=m.program;
        """)
        def enc(item):
            return json.dumps(item, ensure_ascii=False) if item is not None else None

        def insert(table, *values):
            db.execute("INSERT INTO " + table + " VALUES (" + ",".join("?" * len(values)) + ")", values)

        insert("metadata", data["schema"], data["checked"], data["currency"])
        for tid, name in data["tracks"].items():
            insert("tracks", tid, name)
        for key, s in data["providers"].items():
            insert("providers", key, s["name"], s["system"], s["channel"], s["evidence"], s["admit"],
                   s["deadline"], s["deadline_type"], s["tuition"], s["other"], s["application"],
                   s.get("semester_fee"), s["basis"], s["extras"], s["record"], enc(s["sources"]),
                   enc(s.get("cost_rules")))
        for c in data["courses"]:
            insert("courses", c["id"], c["provider"], c["code"], c["title"], c["zh"], c["tag"],
                   c["units"], GRADE[c["grading"]], c["requires"], c["note"], c["url"], enc(c.get("comparator")),
                   enc(c.get("corequisite")), c.get("corequisite", {}).get("units", 0),
                   enc(c.get("check_before")), enc(c.get("concurrent_ok")))
            for w in c["offerings"]:
                insert("offerings", c["id"], w["term"], w["section"], MODE[w["mode"]], w["start"],
                       w["end"], EXAM[w["exam"]], w["details"], w["schedule"], w.get("last_start"),
                       w.get("china_exam_proof"), enc(w.get("starts")), enc(w.get("overlap_sections")))
        for e in data["exclusions"]:
            insert("exclusions", e["provider"], e["code"], e["term"], e["section"], e["reason"], e["url"])
        for p in data["programs"]:
            insert("programs", p["id"], p["track"], p["school"], p["name"], p["credit"], p["cc"],
                   p["online"], p["mooc"], p["policy"], p["rule"], p["focus"], p["evidence"], enc(p["sources"]))
            for item in p["slots"]:
                insert("requirements", p["id"], item["topic"], STRENGTH[item["required"]], item.get("scope"))
                insert("inquiry_topics", p["id"], item["topic"], item["ask_en"], p.get("follow_up_en"))
        for r in matrix(data):
            insert("matches", r["program"], r["topic"], r["course"], r["status"], r["label"],
                   r["notes"], r["recognition"])
        db.commit()
        check(db.execute("pragma integrity_check").fetchone()[0] == "ok", "integrity_check")
        check(not db.execute("pragma foreign_key_check").fetchall(), "foreign_key_check")
    finally:
        db.close()


def export_html(data, target):
    """Write one offline viewer, with no dependence on the skill after export."""
    template = (DB.parent / "bridge.html").read_text(encoding="utf-8")
    check(template.count("__BRIDGE_DATA__") == 1, "HTML template")
    bundle = dict(data, courses=[dict(c, pricing=fees(data, c)) for c in data["courses"]],
                  matrix=list(matrix(data)),
                  enum=dict(EXAM=EXAM, MODE=MODE, GRADE=GRADE, SYSTEM=SYSTEM, STRENGTH=STRENGTH))
    # Keep data out of the parser's script-end state even for a locally edited catalog.
    payload = json.dumps(bundle, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    with Path(target).open("x", encoding="utf-8") as page:
        page.write(template.replace("__BRIDGE_DATA__", payload))


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--program", help="如 UW-BHI")
    parser.add_argument("--track", help="如 BIOSTAT")
    parser.add_argument("--provider", help="如 EICC")
    parser.add_argument("--course", dest="course_id", help="如 DA-CIS40")
    parser.add_argument("--term", help="如 2027SP")
    parser.add_argument("--keyword", default="")
    parser.add_argument("--max-usd", type=float, help="含强制并修的课程小计上限，另核杂费")
    parser.add_argument("--on", help="YYYY-MM-DD")
    parser.add_argument("--include-closed", action="store_true")
    parser.add_argument("--include-excluded", action="store_true", help="另列不满足的对照课程")
    parser.add_argument("--topic", help="与 --program 一起用，指定完整的一项要求")
    parser.add_argument("--china-exam", action="store_true", help="只查明确核实境内可考的班")
    parser.add_argument("--section", help="生成草稿时给班号或开课日，同日可能对应多个时段")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--list", action="store_true", help="列出项目、机构及课程数")
    group.add_argument("--excluded", action="store_true")
    group.add_argument("--draft", action="store_true", help="生成两份询问草稿，不发送")
    group.add_argument("--sqlite", type=Path, help="完整数据库导出到新文件")
    group.add_argument("--html", type=Path, help="导出可离线筛选的单文件网页")
    opts = vars(parser.parse_args())
    try:
        data = load()
        listing, excluded, draft, target, html, section = [
            opts.pop(k) for k in ("list", "excluded", "draft", "sqlite", "html", "section")
        ]
        if (listing or excluded or target or html) and (section or any(v is not None and v != "" and v is not False
                                                              for v in opts.values())):
            parser.error("整库操作不与课程筛选参数混用")
        if listing or len(sys.argv) == 1:
            result = {"checked": data["checked"], "courses": len(data["courses"]),
                      "programs": {p["id"]: [p["track"], p["school"], p["name"]] for p in data["programs"]},
                      "providers": {k: v["name"] for k, v in data["providers"].items()}}
        elif html:
            export_html(data, html)
            result = {"offline_page": str(html)}
        elif target:
            export_sqlite(data, target)
            result = {"full_catalog": str(target)}
        elif excluded:
            result = data["exclusions"]
        elif draft:
            result = inquiry(data, section=section, **opts)
        else:
            if section:
                parser.error("--section 仅与 --draft 一起使用，查班号请用 --keyword")
            result = query(data, **opts)
    except (ValueError, KeyError, OSError, sqlite3.Error) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
