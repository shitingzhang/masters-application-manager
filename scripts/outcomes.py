"""Count reviewed, licensed graduate records. No network or individual output."""
import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

if __package__:
    from .directions import FIELDS_OF_STUDY
else:
    from directions import FIELDS_OF_STUDY

FIELDS = ("person ref source authorized degree_verified first_verified reviewed checked_on "
          "field degree school school_country rank_band rank_url graduation first_start prior_work "
          "destination market industry role employer_group current_role internship project research").split()

PILOT = ("HDS", "HI", "BMI")
TARGET = 300
MIN_CELL = 10


def month(value):
    d = date.fromisoformat(value + "-01")
    if d.day != 1 or d.strftime("%Y-%m") != value:
        raise ValueError
    return d.year * 12 + d.month


def valid(r):
    if set(r) != set(FIELDS) or not all(isinstance(x, str) for x in r.values()):
        return False
    if r["source"] != "LinkedIn" or any(r[k] != "yes" for k in
            ("authorized", "degree_verified", "first_verified", "reviewed")):
        return False
    if not all(re.fullmatch(prefix + "-[a-zA-Z0-9]{8,32}", r[key])
               for prefix, key in (("P", "person"), ("L", "ref"))):
        return False
    if r["field"] not in FIELDS_OF_STUDY or r["degree"].lower() != FIELDS_OF_STUDY[r["field"]]:
        return False
    try:
        checked = date.fromisoformat(r["checked_on"])
        if not (month("1900-01") <= month(r["graduation"]) <= month(r["first_start"])
                <= month(r["graduation"]) + 12 and checked <= date.today()
                and month(r["first_start"]) <= checked.year * 12 + checked.month):
            return False
        if r["rank_band"] != "unknown":
            url = urlsplit(r["rank_url"])
            if (r["rank_band"] not in ("1-50", "51-100", "101-200", "201+")
                    or url.scheme != "https" or url.netloc != "www.shanghairanking.com"
                    or not url.path.startswith("/universities/")):
                return False
    except ValueError:
        return False
    if r["destination"] == "retained" and r["first_start"] != r["graduation"]:
        return False
    if r["destination"] not in ("job", "phd", "retained", "other_study"):
        return False
    if r["prior_work"] not in ("yes", "no", "unknown"):
        return False
    return all(re.fullmatch(r"[\w -]{1,64}", r[k]) and r[k].strip() for k in
               "school school_country market industry role employer_group current_role internship project research".split()) and r["school"].strip().lower() != "unknown"


def summarize(rows, school_country="US", market=None):
    people, refs = defaultdict(dict), defaultdict(set)
    rejected = 0
    for r in rows:
        if not valid(r):
            rejected += 1
            continue
        # Multiple source references can support an identical fact pattern.
        key = tuple(r[k] for k in FIELDS if k not in ("ref", "checked_on"))
        people[r["person"]][key] = r
        refs[r["ref"]].add(r["person"])
    blocked = {p for p in people if len(people[p]) != 1}
    for users in refs.values():
        if len(users) > 1:
            blocked.update(users)
    progress, groups = Counter(), defaultdict(list)
    dims = ("field", "school_country", "rank_band", "market", "prior_work")
    for pid, facts in people.items():
        if pid in blocked:
            continue
        row = next(iter(facts.values()))
        if school_country != "ALL" and row["school_country"] != school_country:
            continue
        if market and row["market"] != market:
            continue
        progress[row["field"]] += 1
        groups[tuple(row[k] for k in dims)+(row["graduation"][:4],)].append(row)
    visible = []
    for key, group in sorted(groups.items()):
        if len(group) < MIN_CELL or "unknown" in key:
            continue
        cells = Counter()
        for row in group:
            cells[(row["destination"],)] += 1
            for name in ("industry", "role", "employer_group", "current_role", "internship", "project", "research"):
                value = row[name]
                if value == "unknown":
                    continue
                cells[(row["destination"], name, value)] += 1
                if name in ("internship","project","research") and row["role"] != "unknown":
                    cells[(row["destination"], name, value, row["role"])] += 1
        visible.append(dict(group=dict(zip((*dims, "cohort"), key)), n=len(group),
                            schools=len({r["school"] for r in group}),
                            single_school=len({r["school"] for r in group}) == 1,
                            cells=[dict(labels=k, n=v) for k,v in sorted(cells.items()) if v >= MIN_CELL]))
    totals = {f: dict(verified=progress[f], remaining=max(0, TARGET - progress[f]) if f in PILOT else None)
              for f in FIELDS_OF_STUDY}
    return dict(school_country=school_country, market=market, progress=totals, invalid_rows=rejected,
                conflicts=len(blocked), comparisons=visible)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("csv", type=Path)
    cli.add_argument("--school-country", default="US", help="Awarding country (US by default, ALL for all countries)")
    cli.add_argument("--market", help="First destination country, e.g. US")
    args = cli.parse_args()
    with args.csv.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != FIELDS:
            cli.error("Use the exact header from templates/outcomes.csv")
        print(json.dumps(summarize(reader, args.school_country, args.market), ensure_ascii=False, indent=2))
