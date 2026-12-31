"""Connect reviewed transcript rows to single-path official prerequisites."""
from collections import defaultdict
from datetime import date
from decimal import Decimal
from math import isfinite

if __package__:
    from . import credit as academic
    from . import review
    from .evidence import valid
else:
    import credit as academic
    import review
    from evidence import valid


# Only normalize exact names. Neither a course title nor a synonym proves coverage.
NAMES = {
    "微积分": "calculus", "线性代数": "linear algebra", "概率论": "probability theory",
    "统计学": "statistics", "生物信息学": "bioinformatics", "生物统计学": "biostatistics",
    "计算生物学": "computational biology", "机器学习": "machine learning",
    "数据结构": "data structures", "算法": "algorithms", "编程": "programming",
}


def normalize(value):
    text = " ".join(value.casefold().split())
    return NAMES.get(text, text)


def numeric(n):
    return type(n) in (int, float) and isfinite(n) and n >= 0


def inspect_course(course, rule, approved, decision):
    """Report one reason to revisit a course, keeping evidence traceable."""
    issue = academic.issue(rule, course, decision)
    if issue:
        return issue
    if not valid(course.get("source")) or not valid(course.get("syllabus")):
        return "补学习凭证和大纲定位"
    if not approved:
        return "待核此项课程内容与可计范围"
    kind = course.get("type", "course")
    if kind not in ("course", "certificate") or kind not in rule["accepted_types"]:
        return "另核允许的证明类型"
    if rule.get("minimum") is not None:
        if course.get("unit") != rule.get("unit"):
            return "学分单位不一致或未知"
        if not numeric(course.get("credits")) or not course["credits"]:
            return "核对学分"
    if rule.get("by") is not None:
        deadline = review.day(rule["by"])
        finish = review.day(course.get("completed_on" if course.get("completed") is True else "expected_on"))
        if not deadline or not finish:
            return "核对完成日期与截止"
        if finish > deadline:
            return "完成日晚于规定时点"
    if course.get("completed") is not True:
        return "进行中" if course.get("in_progress") is True else "完成状态待核"
    if course.get("in_progress") is True:
        return "修读状态冲突"
    if "completed_on" in course:
        finished = review.day(course["completed_on"])
        if not finished or finished > date.today():
            return "实际完成日期待核"
    if course.get("passed") is not True:
        return "未通过或通过状态待核"
    if rule.get("min_points") is not None:
        lower, scale, points = rule["min_points"], rule.get("scale"), course.get("points")
        if (not all(map(numeric, (lower, scale, points))) or not scale
                or not numeric(course.get("scale")) or course["scale"] != scale
                or max(lower, points) > scale):
            return "核对成绩与分制"
        if points < lower:
            return "低于本项最低成绩"
    return None


def assess(check, courses):
    rule = check["rule"]
    result = dict(program=rule.get("program_id"), status="待核实",
                  candidates=[], issues={}, counted=[], credits=None, remaining=None)
    result["credit_required"] = academic.requirement(rule) if review.usable(rule) else None
    result["evidence_only"] = []
    if rule.get("kind") != "required":
        result["status"] = review.prerequisite(rule, [])
        return result
    if not review.ready_for_course_review(rule):
        result["credit_required"] = None
        result["issues"]["rule"] = "复核当季原文、限定词与学分条件"
        return result
    if result["credit_required"] is None:
        result["issues"]["rule"] = "是否要求正式学分待核，不能用证书或课名代判"
    decisions = check.get("recognition", {})
    if not isinstance(decisions, dict) or not decisions.keys() <= courses.keys():
        raise ValueError("Check recognition course IDs")
    topics = rule["topics"]
    minimum = rule.get("minimum")
    approved = check.get("approved", [])
    if not isinstance(approved, list) or not all(valid(k) and k in courses for k in approved):
        raise ValueError("Check approved course IDs")
    rule = dict(rule, topics=[normalize(t) for t in topics])
    wanted = set(rule["topics"])
    result.update(minimum=minimum, unit=rule.get("unit"), pending_topics=sorted(wanted))
    records, seen = [], set()
    for key, c in courses.items():
        raw = c.get("topics", [])
        if not isinstance(raw, list) or not all(map(valid, raw)):
            raise ValueError("Check syllabus topics")
        tags = {normalize(v) for v in raw}
        overlap = tags & wanted
        title = c.get("title")
        if not overlap and not (valid(title) and normalize(title) in wanted) and key not in approved:
            continue
        decision = decisions.get(key)
        recognition = academic.recognition(rule, c, decision)
        candidate = {k: c.get(k) for k in ("id", "source", "syllabus", "course_role", "delivery",
                                          "provider", "platform", "issuer", "credit_source",
                                          "credit_document", "credits", "unit")}
        candidate.update(credit_status=academic.credit_status(c), recognition=recognition,
                         recognition_source=decision["source"] if recognition != "unknown" else None)
        result["candidates"].append(candidate)
        reason = inspect_course(c, rule, key in approved, decision)
        if not overlap and not academic.issue(rule, c, decision):
            reason = "课名不能证明主题，核对大纲"
        if reason:
            result["issues"][key] = reason
            continue
        earned = candidate["credit_status"] == "earned"
        credit = c["credit_id"] if earned else "evidence:" + key
        if credit in seen:
            result["issues"][key] = "同一学分重复，先确认有效记录"
            return result
        seen.add(credit)
        records.append(dict(c, credit_id=credit, evidence=c["syllabus"], topics=sorted(overlap),
                            type=c.get("type", "course"), verified=True, conditions_met=True,
                            recognition=decision, amount=c.get("credits") if earned else None,
                            status="completed"))

    result["status"] = review.prerequisite(rule, records)
    if not records:
        if "进行中" in result["issues"].values():
            result["status"] = "进行中"
        return result

    if rule.get("combine") is not True and len(records) > 1:
        # One complete course is sufficient. Never sum across unapproved courses.
        single = next((r for r in records if review.prerequisite(rule, [r]) == "证据匹配"), None)
        if single is None:
            result["issues"]["combine"] = "无合并许可，逐门核对"
            return result
        records = [single]
    if result["status"] == "待核实":
        return result
    result["counted"] = [r["credit_id"] for r in records if r["amount"] is not None]
    result["evidence_only"] = [r["id"] for r in records if r["amount"] is None]
    result["pending_topics"] = sorted(wanted.difference(*(r["topics"] for r in records)))
    if minimum is not None:
        total = sum(Decimal(str(r["amount"])) for r in records)
        result.update(credits=str(total), remaining=str(max(Decimal(0), Decimal(str(minimum)) - total)))
    return result


def check_all(courses, checks):
    """Enforce shared credit policy across separate requirements in one program."""
    if not isinstance(checks, list):
        raise ValueError("Expected a list of checks")
    index = {c["id"]: c for c in courses}
    allocations = defaultdict(list)
    results = {}
    for check in checks:
        key = check["id"]
        if not valid(key) or key in results:
            raise ValueError("Duplicate or missing check ID")
        rule = check["rule"]
        result = results[key] = assess(check, index)
        for credit in result["counted"]:
            allocations[rule["program_id"], rule["intake"], credit].append(check)
    for (_, _, credit), entries in allocations.items():
        if len(entries) < 2 or all(c["rule"].get("reuse") is True for c in entries):
            continue
        for c in entries:
            row = results[c["id"]]
            row["issues"]["reuse:" + credit] = "跨条件重复学分，核对复用许可或重新分配"
            row.update(status="待核实", counted=[], evidence_only=[], credits=None, remaining=None, pending_topics=None)
    return results
