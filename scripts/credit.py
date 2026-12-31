"""Separate academic credit, program policy and course-specific recognition."""
from math import isfinite

if __package__:
    from .evidence import SCOPE, valid
else:
    from evidence import SCOPE, valid


def requirement(rule):
    """None means silent, conflicting or not checked. A numeric credit minimum is explicit."""
    value = rule.get("credit_required")
    if rule.get("minimum") is not None:
        return True if value is None or value is True else None
    return value if type(value) is bool else None


def credit_status(course):
    """Delivery, elective status, platform and course title never award credit."""
    kind = course.get("credit_basis")
    if kind == "noncredit" or course.get("type") == "certificate":
        return "noncredit"
    if (kind != "institutional" or not valid(course.get("issuer"))
            or not valid(course.get("credit_source"))):
        return "unknown"
    if course.get("completed") is not True or course.get("passed") is not True:
        return "not_earned"
    if course.get("credit_document") not in ("transcript", "registrar"):
        return "unknown"
    units = course.get("credits")
    if not (type(units) in (int, float) and isfinite(units) and units > 0
            and valid(course.get("unit")) and valid(course.get("credit_id"))):
        return "unknown"
    return "earned"


def recognition(rule, course, decision):
    """An official general policy match is distinct from a personal written decision."""
    if (not isinstance(decision, dict) or decision.get("verified") is not True
            or not valid(decision.get("source")) or decision.get("conflict") is not False
            or not valid(course.get("id")) or decision.get("course_id") != course["id"]
            or any(decision.get(k) != rule.get(k) for k in (*SCOPE, "checked_on"))):
        return "unknown"
    status = decision.get("status")
    if status != "rejected" and requirement(rule) and credit_status(course) == "noncredit":
        return "unknown"
    return status if status in ("confirmed", "policy_match", "rejected") else "unknown"


def issue(rule, course, decision):
    needed = requirement(rule)
    status = credit_status(course)
    accepted = recognition(rule, course, decision)
    if accepted == "rejected":
        return "目标项目不认可此课，核对其他路径"
    if needed is None:
        return "先核目标项目是否要求正式学分"
    if needed and status == "noncredit":
        return "仅有非学分学习证明，不能满足正式学分要求"
    if needed and status == "unknown":
        return "补授分院校、正式学分和成绩单依据"
    if accepted == "unknown":
        return "核对目标项目是否接受此课，报名前争取书面确认"
    return None
