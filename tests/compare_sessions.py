"""Create blind prompts or compare human-checked, de-identified outcome logs."""
import argparse
import csv
from pathlib import Path


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def compare(rubric, logs):
    ids = [r["ID"] for r in rubric]
    for log in logs:
        if sorted(r["ID"] for r in log) != sorted(ids):
            raise ValueError("Need exactly one row per case per session")
        for r in log:
            if r["判断"] not in ("符合", "不符合", "未决") or not r["追问数"].isdigit() or not r["证据编号"].strip():
                raise ValueError("Review each answer before comparison")
    results = []
    for row in rubric:
        key = row["ID"]
        items = [next(r for r in log if r["ID"] == key) for log in logs]
        if any(r["判断"] != "符合" for r in items):
            results.append((key, "未通过或未决"))
        if len({(r["判断"], r["追问数"], r["证据编号"]) for r in items}) > 1:
            results.append((key, "结果、追问或依据不一致"))
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("logs", type=Path, nargs="*")
    parser.add_argument("--output", type=Path, help="New UTF-8 blind TSV (without logs)")
    args = parser.parse_args()
    if args.output and args.logs:
        parser.error("--output only applies to blind prompts")
    rubric = read(Path(__file__).with_name("scenarios.tsv"))
    if not args.logs:
        import sys
        from contextlib import nullcontext
        target = args.output.open("x", encoding="utf-8-sig", newline="") if args.output else nullcontext(sys.stdout)
        with target as stream:
            writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
            writer.writerow(["ID", "模拟申请人问题", "判断", "追问数", "证据编号"])
            for row in rubric:
                writer.writerow([row["ID"], row["模拟申请人问题"], "", "", ""])
    elif len(args.logs) < 2:
        parser.error("Supply at least two completed sessions")
    else:
        issues = compare(rubric, [read(p) for p in args.logs])
        for issue in issues:
            print(*issue)
        print("需复核" if issues else "已标注结果一致")
        raise SystemExit(bool(issues))
