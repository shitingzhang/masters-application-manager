"""Describe verified admission reports in separate comparable cells. JSON in/out."""
import argparse
import json
import math
import statistics
from datetime import date
from pathlib import Path

SOURCES = ("GradCafe", "一亩三分地", "Reddit")
STRATA = ("degree", "gpa_band", "language", "research", "internship", "international")
FIELDS = ("school", "program", "intake", "metric", "basis")
MIN_N = 10
LADDER = ("合并周期", "降分层", "多源合并去重")


def known(value):
    return isinstance(value, str) and value.strip().lower() not in {
        "", "unknown", "all", "n/a", "none", "未知", "待核实", "全部", "*"
    }


def ladder_hint(level, insufficient):
    hint = {"level": level, "methods": list(LADDER[:level])}
    if insufficient:
        hint["next"] = LADDER[level] if level < len(LADDER) else "停止降级，仅定性描述"
    return hint


def analyze(rows, *, ladder_level=0):
    """Label caller-confirmed preprocessing without changing the grouping keys."""
    if ladder_level not in range(len(LADDER) + 1):
        raise ValueError("invalid ladder level")
    if not isinstance(rows, list):
        raise ValueError("expected a JSON array")
    people, posts = {}, {}
    pending = False
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("each record must be an object")
        source = row.get("source")
        layer = row.get("layer")
        value = row.get("value")
        if (source not in SOURCES or row.get("verified") is not True
                or not all(known(row.get(k)) for k in FIELDS + ("person", "locator", "captured_on"))
                or not isinstance(layer, dict) or set(layer) != set(STRATA)
                or not all(known(v) for v in layer.values())
                or type(value) not in (int, float) or not math.isfinite(value)):
            pending = True
            continue
        if row.get("outcome") not in ("Accepted", "录取"):
            continue
        try:
            date.fromisoformat(row["captured_on"])
        except ValueError:
            pending = True
            continue
        scope = tuple(row[k].strip() for k in FIELDS)
        strata = tuple(layer[k].strip() for k in STRATA)
        person = row["person"].strip()
        post = (source, row["locator"].strip(), row["metric"].strip())
        if post in posts and posts[post] != (person, scope, strata, value):
            raise ValueError("conflicting post; verify records before analysis")
        posts[post] = (person, scope, strata, value)
        key = (person, *scope[:4])
        if key in people:
            previous = people[key]
            if previous[:3] != (scope, strata, value):
                raise ValueError("conflicting reports for one applicant; review required")
            if SOURCES.index(previous[3]) <= SOURCES.index(source):
                continue
        people[key] = (scope, strata, value, source, post[1], row["captured_on"])

    groups = {}
    for scope, strata, value, source, locator, captured in people.values():
        groups.setdefault((source, scope, strata), []).append((value, locator, captured))
    results = []
    suppressed = not groups
    for (source, scope, strata), entries in sorted(groups.items()):
        if len(entries) < MIN_N:
            suppressed = True
            continue
        values = [v for v, _, _ in entries]
        results.append(dict(source=source, **dict(zip(FIELDS, scope)), outcome="录取自报",
                            layer=dict(zip(STRATA, strata)), n=len(values),
                            mean=statistics.mean(values), median=statistics.median(values),
                            minimum=min(values), maximum=max(values),
                            trace=[dict(locator=k, captured_on=d) for _, k, d in entries]))
        if ladder_level:
            results[-1]["ladder"] = ladder_hint(ladder_level, False)
    if suppressed:
        status = "样本不足，未生成统计。未核实记录请先复核。" if pending else "样本不足"
        results.append({"status": status, "ladder": ladder_hint(ladder_level, True)})
    elif pending:
        results.append({"status": "存在待核实记录，已排除"})
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="private UTF-8 JSON array, see README for review fields")
    parser.add_argument("--ladder-level", type=int, choices=range(len(LADDER) + 1), default=0,
                        help="标注整批输入已完成的累计阶梯级别（默认 0，脚本不自动合并）")
    args = parser.parse_args()
    try:
        result = analyze(json.loads(args.input.read_text(encoding="utf-8")),
                         ladder_level=args.ladder_level)
        print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
    except (OSError, ValueError, OverflowError) as exc:
        parser.exit(1, f"analysis failed: {exc}\n")


if __name__ == "__main__":
    main()
