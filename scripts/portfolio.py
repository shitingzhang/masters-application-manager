"""Portfolio and experience triage on normalized, non-identifying inputs."""
from collections import defaultdict
from datetime import datetime, timezone, timedelta
from decimal import Decimal


def money(value):
    if type(value) in (int, float) and 0 <= value < float("inf"):
        return Decimal(str(value))
    return None


def audit(programs, *, currency=None, fee_budget=None, total_budget=None):
    """One intake, one record per program. All thresholds are planning prompts."""
    findings, deadlines = [], []
    ids = [p["id"] for p in programs]
    if not ids or len(set(ids)) != len(ids):
        raise ValueError("Supply distinct program IDs")
    if len({p["intake"] for p in programs}) != 1 or not programs[0]["intake"]:
        raise ValueError("Use one confirmed intake per audit")

    def flag(reason, affected, next_step):
        findings.append(dict(reason=reason, programs=sorted(affected), action=next_step))

    for field, reason, step in (
        ("blocks", "共同硬缺口", "先核替代路径和补齐时点"),
        ("letters", "推荐人集中", "确认推荐人余量和各校到件日"),
        ("track", "培养方向重复", "对照核心课程、实习和毕业要求"),
    ):
        groups = defaultdict(set)
        for p in programs:
            values = [p.get(field)] if field == "track" else (p.get(field) or [])
            if not isinstance(values, list):
                raise ValueError("Expected list of normalized keys")
            for key in values:
                if key and key not in ("未知", "待核实"):
                    groups[key].add(p["id"])
        for key, affected in sorted(groups.items()):
            if len(affected) >= (3 if field == "letters" else 2):
                flag(reason + " · " + key, affected, step)

    hard = [p["id"] for p in programs if p.get("competition") == "高" and p.get("basis") not in (None, "", "未知", "待核实")]
    if len(hard) >= 2 and 3 * len(hard) >= 2 * len(ids):
        flag("竞争风险集中", hard, "确认是否允许扩校，核查不同培养路径")
    unknown = [p["id"] for p in programs if p.get("basis") in (None, "", "未知", "待核实") or p.get("competition") not in ("高","中","低")]
    if unknown:
        flag("竞争证据不足", unknown, "不据排名或评分补齐")
    missing = []
    for p in programs:
        try:
            due = datetime.fromisoformat(p.get("deadline") or "")
            if not due.tzinfo:
                raise ValueError
            deadlines.append((due.astimezone(timezone.utc), p["id"]))
        except (ValueError, TypeError):
            missing.append(p["id"])
    deadlines.sort()
    covered = set()
    for i, (start, _) in enumerate(deadlines):
        window = {pid for dt, pid in deadlines[i:] if dt - start < timedelta(days=7)}
        if len(window) >= 3 and not window <= covered:
            flag("截止集中", window, "按学校当地时间倒排共享材料")
            covered.update(window)
    if missing:
        flag("截止待核实", missing, "查官网时刻与时区")
    priced = [p for p in programs if currency and p.get("currency") == currency
              and p.get("pricing_verified") is True]
    if (money(fee_budget) is None or len(priced) != len(programs)
            or any(money(p.get("fee")) is None for p in priced)):
        flag("申请费待核实", ids, "确认身份、预算、币种和报价依据")
    elif sum(money(p["fee"]) for p in priced) > money(fee_budget):
        flag("申请费合计超预算", ids, "查减免与重复申请成本")
    over, missing = [], []
    for p in programs:
        if p not in priced or money(total_budget) is None or money(p.get("net")) is None:
            missing.append(p["id"])
        elif money(p["net"]) > money(total_budget):
            over.append(p["id"])
    if missing:
        flag("全程预算待核实", missing, "按单个入读方案核价")
    if over:
        flag("单校全程超预算", over, "核查已确认资助，不累加互斥录取方案")
    return findings


def experience(rows, focus):
    """Rank evidence fit, not admissions probability. Tags must come from source records."""
    wanted = {"HDS": {"建模","统计","验证"}, "BMI": {"临床语义","EHR","研究设计"},
              "HI": {"工作流","实施","协作"}}[focus]
    seen, result = set(), []
    for row in rows:
        key = row.get("contribution_id") or row["id"]
        tags = sorted(wanted.intersection(row.get("tags", [])))
        missing = [k for k in ("evidence", "contribution", "outcome") if not row.get(k)]
        result.append(dict(id=row["id"], key=key, matched=tags, missing=missing,
                           reflection=bool(row.get("question"))))
    result.sort(key=lambda x: (bool(x["missing"]), -len(x["matched"]), x["id"]))
    for row in result:
        row["duplicate"] = row["key"] in seen
        seen.add(row["key"])
        row["cv"] = bool(row["matched"]) and not row["missing"] and not row["duplicate"]
        row["sop"] = row["cv"] and row["reflection"]
    return result
