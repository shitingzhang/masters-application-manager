"""Offline helpers for reviewed evidence. No crawling, transcript OCR or tracker writes."""
from datetime import date, timedelta
from math import isfinite
from decimal import Decimal
import re


if __package__:
    from . import credit as academic
    from .evidence import grade, cues, preference, valid
    from .analyze import analyze, known, SOURCES, STRATA, FIELDS
else:
    import credit as academic
    from evidence import grade, cues, preference, valid
    from analyze import analyze, known, SOURCES, STRATA, FIELDS


def day(value):
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError):
        return None


def usable(rule):
    """Old records without a checked page must be reverified."""
    return rule.get("verified") is True and grade(rule, rule.get("page")) == "A"


def official_preference(rule):
    """A clause must be the relevant verbatim span, not a paraphrase."""
    if not usable(rule):
        return "待核实"
    quote = rule["quote"]
    clause = rule.get("preference_clause", rule.get("mandatory_clause", quote) if rule.get("kind") == "required" else quote)
    if not known(clause) or clause not in quote:
        return "待核实"
    if clause != quote and rule.get("qualifiers_reviewed") is not True:
        return "待核实"
    return preference(clause)


def requirement_columns(rule):
    """Render a reviewed single condition. Pending and unstated values are not levels."""
    kind = rule.get("kind")
    empty = {"是否必须": None, "程度": None}
    if not usable(rule) or kind not in ("required", "recommended", "optional"):
        return empty
    if kind == "required" and "非硬性提示" in cues(rule["quote"]):
        clause = rule.get("mandatory_clause")
        if (not known(clause) or clause not in rule["quote"] or
                rule.get("qualifiers_reviewed") is not True or
                not re.search(r"\b(?:must|required|mandatory)\b|必须|必修", clause, re.I)
                or "非硬性提示" in cues(clause) or "否定" in cues(clause)):
            return empty
    level = official_preference(rule)
    return {"是否必须": "必须" if kind == "required" else "非必须",
            "程度": None if level in ("未明确", "待核实") else level}


def ready_for_course_review(rule):
    """Shared gate for topic and credit checks on one mandatory pathway."""
    if requirement_columns(rule)["是否必须"] != "必须":
        return False
    if cues(rule["quote"]) and rule.get("qualifiers_reviewed") is not True:
        return False
    for key in ("topics", "accepted_types"):
        values = rule.get(key)
        if not isinstance(values, list) or not values or not all(known(v) and valid(v) for v in values):
            return False
    minimum = rule.get("minimum")
    return minimum is None or (type(minimum) in (int, float) and isfinite(minimum)
                               and minimum > 0 and known(rule.get("unit")) and valid(rule.get("unit")))


def prerequisite(rule, records, *, exhaustive=False):
    """One official pathway, one reviewed credit unit. Uncertain equivalence stays open."""
    if not usable(rule) or rule.get("kind") not in ("required", "recommended", "optional"):
        return "待核实"
    if rule["kind"] != "required":
        level = official_preference(rule)
        if level == "待核实":
            return "待核实"
        if level != "未明确":
            return "非必须，程度" + level
        return "仅建议" if rule["kind"] == "recommended" else "可选"
    if not ready_for_course_review(rule):
        return "待核实"
    topics = set(rule["topics"])
    minimum = rule.get("minimum")
    unique = {}
    uncertain = pending = False
    for row in records:
        key = row.get("credit_id")
        if not known(key) or not known(row.get("evidence")):
            uncertain = True
            continue
        if key in unique and unique[key] != row:
            return "待核实"
        unique[key] = row
    eligible = []
    for row in unique.values():
        # Never infer formal credit from a skill, job or similarly named course.
        if row.get("type") not in rule["accepted_types"] or row.get("verified") is not True:
            uncertain = True
            continue
        if (not isinstance(row.get("topics"), list) or not row["topics"] or
                not all(map(known, row["topics"])) or row.get("conditions_met") is not True):
            uncertain = True
            continue
        if not topics.intersection(row["topics"]):
            continue
        if row["type"] in ("course", "certificate") or minimum is not None or rule.get("credit_required") is True:
            if academic.issue(rule, row, row.get("recognition")):
                uncertain = True
                continue
            if row.get("status") == "completed" and academic.requirement(rule):
                if (academic.credit_status(row) != "earned"
                        or (minimum is not None and row.get("amount") != row.get("credits"))):
                    uncertain = True
                    continue
        if row.get("status") == "in_progress":
            pending = True
            continue
        if row.get("status") != "completed":
            uncertain = True
            continue
        amount = row.get("amount")
        if minimum is not None and (row.get("unit") != rule["unit"] or
                                    type(amount) not in (int, float) or not isfinite(amount) or amount <= 0):
            uncertain = True
            continue
        eligible.append(row)
    def covers(group):
        return topics <= set().union(*(r["topics"] for r in group)) and (
            minimum is None or sum(Decimal(str(r["amount"])) for r in group) >= Decimal(str(minimum)))
    if any(covers([r]) for r in eligible):
        return "证据匹配"
    if covers(eligible) and rule.get("combine") is True:
        return "证据匹配"
    if pending:
        return "进行中"
    if eligible:
        return "部分匹配"
    return "明确缺失" if exhaustive is True and not uncertain else "待核实"


def compare(rows, target, own):
    """Only original, fully matching cells. Never emit individual small-cell values."""
    keys = ("source", *FIELDS, "layer")
    if (target.get("source") not in SOURCES or not isinstance(target.get("layer"), dict)
            or set(target["layer"]) != set(STRATA)
            or not all(known(v) for v in target["layer"].values())
            or not all(known(target.get(k)) for k in FIELDS)
            or type(own) not in (int, float) or not isfinite(own)):
        return {"status": "待核实"}
    if target.get("ladder_level", 0) != 0 or any(row.get("ladder_level", 0) != 0 for row in rows):
        return {"status": "扩大范围，不能直接比较"}
    for cell in analyze(rows):
        if "median" in cell and all(cell[k] == target[k] for k in keys):
            return dict(cell, difference=round(own - cell["median"], 6))
    return {"status": "样本不足或无可比资料"}


def discover(preference, intake, strengths, candidates):
    """Filter a supplied catalogue of official records. Do not change a shortlist."""
    if not known(intake) or preference.get("intake") != intake or not preference.get("confirmed_at"):
        return {"status": "先确认偏好"}
    mode = preference.get("mode")
    if mode not in ("按背景初筛", "保留并扩校"):
        return {"status": "不扩校"}
    if mode == "保留并扩校" and not preference.get("named_programs"):
        return {"status": "先确认偏好"}
    if not strengths or not all(map(known, strengths)):
        return {"status": "先补背景"}
    excluded = set(preference.get("named_programs", []))
    found = {}
    for item in candidates:
        pid = item.get("program_id")
        if (pid in excluded or item.get("intake") != intake or not usable(item)
                or item.get("constraints_met") is not True):
            continue
        matches = set(strengths).intersection(item.get("features") or [])
        if matches:
            found.setdefault(pid, set()).update(matches)
    return {"status": "候选待核资格" if found else "无可核候选",
            "matches": {k: sorted(v) for k, v in found.items()}}


def priorities(actions, today):
    """Group identical remedies, keep earliest safe start and all affected projects."""
    now = date.fromisoformat(today)
    grouped = {}
    for a in actions:
        due, days = day(a.get("due_on")), a.get("days")
        start = due - timedelta(days=days) if due and type(days) is int and days >= 0 else None
        priority = {"硬缺口": 0, "补证": 1, "强偏好缺口": 2, "提升": 3}[a["kind"]]
        key = (a["action"], a.get("proof") or a["program_id"])
        entry = grouped.setdefault(key, dict(action=a["action"], proof=a.get("proof"), programs=set(),
                                                     rank=priority, start=None, unknown=False))
        entry["programs"].add(a["program_id"])
        entry["rank"] = min(entry["rank"], priority)
        if start:
            entry["start"] = min(entry["start"] or start, start)
        else:
            entry["unknown"] = True
    for entry in grouped.values():
        start = entry["start"]
        entry["urgent"] = bool(start and (start - now).days <= 2)
        entry["late"] = bool(start and start < now)
        entry["programs"] = sorted(entry["programs"])
    ordered = sorted(grouped.values(), key=lambda e: (
        not e["urgent"], e["rank"], e["start"] or date.max, -len(e["programs"]), e["action"]))
    for entry in ordered:
        if entry["start"]:
            entry["start"] = entry["start"].isoformat()
    return ordered[:3] + [e for e in ordered[3:] if e["urgent"]]


def change(old, new):
    """Compare reviewed excerpts within one policy scope, never infer deletion."""
    if not new or not usable(new):
        return "待核实"
    if not old:
        return "首次建档"
    if not usable(old) or any(old[k] != new[k] for k in ("program_id", "intake", "scope", "field")):
        return "不可直接比较"
    if day(new["checked_on"]) < day(old["checked_on"]):
        return "旧快照不可覆盖"
    if " ".join(old["quote"].split()) != " ".join(new["quote"].split()):
        return "原文变化，需复核影响"
    return "该条原文未变"
