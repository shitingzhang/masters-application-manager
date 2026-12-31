"""Offline decision aids. Inputs are reviewed facts, never raw credentials."""
import argparse
import json
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from itertools import combinations
from pathlib import Path
from urllib.parse import urlsplit

if __package__:
    from . import credit as academic
    from .prerequisites import check_all, normalize
    from .outcomes import valid, PILOT, FIELDS
else:
    import credit as academic
    from prerequisites import check_all, normalize
    from outcomes import valid, PILOT, FIELDS


def known(value):
    return isinstance(value, str) and value.strip().lower() not in (
        "", "unknown", "待核实", "未知", "n/a", "?")


def unique(rows):
    ids = [r["id"] for r in rows]
    if not all(map(known, ids)) or len(ids) != len(set(ids)):
        raise ValueError("需要唯一编号")


def number(x):
    if type(x) not in (int, float) or not 0 <= x < float("inf"):
        raise ValueError("需要非负有限数值")
    return Decimal(str(x))


def transcript(courses, terms, scale, requirements, low_below=None, checks=None):
    unique(courses)
    if not isinstance(terms,list) or any(not isinstance(v,list) for v in requirements.values()):
        raise ValueError("学期与知识点须为数组")
    if not terms or len(set(terms)) != len(terms) or not all(map(known, terms)) or not number(scale):
        raise ValueError("核对学期顺序及满分")
    if any(not known(t) for group in requirements.values() for t in group):
        raise ValueError("核对知识点")
    graded, evidence, flags = [], defaultdict(list), []
    for c in courses:
        if c["term"] not in terms or not known(c.get("source")):
            raise ValueError("缺学期或成绩单定位")
        if c.get("repeat"):
            flags.append([c["id"], "重修，核对计分政策"])
        if c.get("completed") is not True:
            flags.append([c["id"], "未确认完成"])
            continue
        if c.get("passed") is True and known(c.get("syllabus")):
            if not isinstance(c.get("topics", []),list):
                raise ValueError("知识点须为数组")
            for topic in {normalize(t) for t in c.get("topics", []) if known(t)}:
                evidence[topic].append([c["id"], c["syllabus"]])
        if c.get("include") is False:
            continue
        if (checks is not None or "credit_basis" in c or c.get("type") == "certificate"
                or c.get("platform")) and academic.credit_status(c) != "earned":
            flags.append([c["id"], "未核实正式学分，不计入参考 GPA"])
            continue
        if c.get("include") is not True or c.get("points") is None or not c.get("credits"):
            flags.append([c["id"], "计分待核实"])
            continue
        if number(c.get("scale")) != number(scale) or number(c["points"]) > number(scale):
            raise ValueError("禁止混用成绩尺度")
        graded.append(c)
        if low_below is not None and number(c["points"]) < number(low_below):
            flags.append([c["id"], "低于自定复核线"])
    def group(rows):
        units = {c.get("unit") for c in rows}
        if len(units) > 1 or any("unit" in c and not known(c["unit"]) for c in rows):
            return dict(gpa=None, credits=None, ids=[c["id"] for c in rows],
                        reason="学分单位不一致或未知，分开核算")
        weight = sum(number(c["credits"]) for c in rows)
        total = sum(number(c["points"]) * number(c["credits"]) for c in rows)
        return dict(gpa=str(round(total / weight, 3)) if weight else None,
                    credits=str(weight), ids=[c["id"] for c in rows])
    groups = {"overall": group(graded), "recent": group([c for c in graded if c["term"] in terms[-4:]])}
    for tag in ("major","quant"):
        groups[tag] = group([c for c in graded if c.get(tag) is True])
        groups[tag]["unclassified"] = [c["id"] for c in graded if type(c.get(tag)) is not bool]
    result = dict(review_only=groups, recent_terms=terms[-4:], flags=flags,
                  pending_grades=[key for key,reason in flags if reason=="计分待核实"],
                  matches={k:{t:evidence[normalize(t)] for t in topics} for k,topics in requirements.items()})
    if checks is not None:
        result["checks"] = check_all(courses, checks)
    return result


def cited(r):
    try:
        u = urlsplit(r["url"])
        return (u.scheme == "https" and bool(u.hostname) and known(r["quote"])
                and date.fromisoformat(r["checked"]) <= date.today() and r["verified"] is True)
    except (KeyError, ValueError, TypeError, AttributeError):
        return False


AXES = ("Statistical","Computational","Biological","Mathematical","Clinical","Informatics","Research","Management")


def curriculum(programs):
    unique(programs)
    result, cores = {}, {}
    for p in programs:
        unique(p["courses"])
        sections = {"required": Counter(), "elective": Counter()}
        core, pending = set(), []
        for r in p["courses"]:
            if (not cited(r) or r.get("axis") not in AXES or r.get("kind") not in sections
                    or not r.get("credits") or not known(r.get("topic"))):
                pending.append(r["id"])
                continue
            sections[r["kind"]][r["axis"]] += number(r["credits"])
            if r["kind"] == "required":
                core.add(r["topic"])
        result[p["id"]] = dict(credits={k:{a:str(v) for a,v in s.items()} for k,s in sections.items()},
                               pending=pending, core=sorted(core))
        if core and not pending and p.get("complete") is True:
            cores[p["id"]] = core
    pairs = [dict(pair=[a,b], shared=sorted(x & y), left_only=sorted(x-y), right_only=sorted(y-x))
             for (a,x),(b,y) in combinations(cores.items(),2)]
    return dict(programs=result, comparisons=pairs)


def employment(facts, internship=None, window=None):
    keys = ["cip","stem_list","opt","cpt","job_authorization","sponsorship"]
    checks = {k:r["quote"] if cited(r := facts.get(k, {})) else None for k in keys}
    timing = "待核实"
    if checks["cpt"] and internship and window and cited(internship) and cited(window):
        a,b = map(date.fromisoformat, internship["dates"])
        x,y = map(date.fromisoformat, window["dates"])
        if a>b or x>y:
            raise ValueError("日期倒置")
        timing = "日期覆盖" if x<=a<=b<=y else "日期冲突"
    return dict(evidence=checks, timing=timing, individual_eligibility="请向 DSO 核实")


QUOTAS = {"21-50":60,"51-100":105,"101-150":90,"specialty":45}


PER_SCHOOL = 2


def sampling(rows, schools, edition, excluded):
    """Use a separate national ranking crosswalk. Never output personal identifiers."""
    if not known(edition):
        raise ValueError("指定美国全国大学榜版本")
    if not isinstance(excluded, list):
        raise ValueError("需要排除名单")
    bins, used, seen, refs = Counter(), Counter(), defaultdict(dict), defaultdict(set)
    for r in rows:
        if valid(r) and r["field"] in PILOT:
            key = tuple(r[k] for k in FIELDS if k not in ("ref","checked_on"))
            seen[r["person"]][key] = r
            refs[r["ref"]].add(r["person"])
    blocked = set().union(*(v for v in refs.values() if len(v)>1))
    for person, entries in sorted(seen.items()):
        if len(entries)!=1 or person in blocked:
            continue
        r = next(iter(entries.values()))
        school, field = r["school"], r["field"]
        s = schools.get(school,{})
        if (r["school_country"]!="US" or school in excluded or not cited(s)
                or s.get("edition")!=edition or s.get("system")!="US National Universities"
                or s.get("eligible") is not True):
            continue
        rank = s.get("rank")
        if type(rank) is int:
            band = next((k for k in list(QUOTAS)[:3] if int(k.split("-")[0])<=rank<=int(k.split("-")[1])),None)
        else:
            band = "specialty" if rank is None and s.get("specialty_verified") is True else None
        if band and used[school] < PER_SCHOOL and bins[field,band]<QUOTAS[band]:
            used[school] += 1
            bins[field,band]+=1
    return {f:{b:dict(filled=bins[f,b], remaining=n-bins[f,b]) for b,n in QUOTAS.items()}
            for f in PILOT}


def feedback(events, consent=False, snapshots=None):
    if consent is not True:
        return {"status":"未启用"}
    unique(events)
    baseline = {}
    for record in snapshots or []:
        key = record["program"],record["intake"]
        if key in baseline or not all(known(record[k]) for k in ("assessment","version","source")):
            raise ValueError("核对事前快照")
        baseline[key] = record
    history = defaultdict(list)
    for e in events:
        if (e["event"] not in ("interview","waitlist","admit","reject","scholarship","enrolled")
                or not all(known(e[k]) for k in ("program","intake","source"))
                or date.fromisoformat(e["date"])>date.today()):
            raise ValueError("核对结果、日期与来源")
        history[e["program"],e["intake"]].append(e)
    result = []
    for (p,t),items in history.items():
        events_seen = {r["event"] for r in items}
        conflict = "reject" in events_seen and bool(events_seen & {"admit","enrolled"})
        prior = baseline.get((p,t))
        if prior and date.fromisoformat(prior["date"]) >= min(date.fromisoformat(r["date"]) for r in items):
            prior = None
        result.append(dict(program=p,intake=t,conflict=conflict,
                           baseline=prior["assessment"] if prior and not conflict else None,
                           timeline=[[r["date"],r["event"],r["id"]] for r in sorted(items,key=lambda r:r["date"])]))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    modes = {f.__name__:f for f in (transcript,curriculum,employment,sampling,feedback)}
    parser.add_argument("mode",choices=modes)
    parser.add_argument("input",type=Path,help="private reviewed JSON, see references/pathways.md")
    args = parser.parse_args()
    try:
        obj = json.loads(args.input.read_text(encoding="utf-8-sig"))
        print(json.dumps(modes[args.mode](**obj),ensure_ascii=False,indent=2))
    except (OSError, KeyError, TypeError, ValueError, AttributeError, OverflowError):
        parser.error("输入不完整或冲突，请核对 references/pathways.md 中对应字段")
