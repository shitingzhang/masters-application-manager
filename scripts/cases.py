"""Private, pseudonymous case records. Input is checked by a person before import."""
import argparse
import json
import os
import re
import sqlite3
from contextlib import closing
from pathlib import Path
if __package__:
    from .analyze import analyze, FIELDS, STRATA, SOURCES, known
else:
    from analyze import analyze, FIELDS, STRATA, SOURCES, known


def check(row):
    keys = {*FIELDS, "person", "locator", "source", "outcome", "layer",
            "value", "captured_on", "verified"}
    if not isinstance(row, dict) or set(row) != keys or not isinstance(row["layer"], dict):
        raise ValueError("Only reviewed, redacted case fields are permitted")
    if not all(isinstance(row[k], str) and re.fullmatch(pattern, row[k]) for k, pattern in
               (("person", r"P-[A-Za-z0-9]{8,32}"), ("locator", r"L-[A-Za-z0-9]{8,32}"))):
        raise ValueError("Use random private person and source-reference codes")
    for s in [*(row[k] for k in FIELDS), *row["layer"].values()]:
        if not known(s) or len(s) > 80 or re.search(r"@|://|\d{8}|[\r\n]", s):
            raise ValueError("Use short de-identified labels only")
    if (set(row["layer"]) != set(STRATA) or row["source"] not in SOURCES or
            row["outcome"] not in ("录取","Accepted") or row["verified"] is not True
            or analyze([row])[0]["status"] != "样本不足"):
        raise ValueError("Incomplete or unverified case")


def library(path, batch=None):
    """Transactional append, reject conflicts, suppress small cells even in summaries."""
    path = Path(path)
    if path.is_symlink() or path.suffix != ".sqlite":
        raise ValueError("Choose a private .sqlite file")
    if not path.exists():
        if batch is None:
            raise ValueError("No library yet")
        os.close(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS cases (record TEXT PRIMARY KEY)")
        if batch is not None:
            if not isinstance(batch, list):
                raise ValueError("Expected a JSON array")
            for row in batch:
                check(row)
                db.execute("INSERT OR IGNORE INTO cases VALUES (?)",
                           (json.dumps(row, ensure_ascii=False, sort_keys=True),))
        records = [json.loads(x) for x, in db.execute("SELECT record FROM cases ORDER BY record")]
        for row in records:
            check(row)
        return analyze(records)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("store", type=Path)
    cli.add_argument("--append", type=Path, help="reviewed anonymous JSON array")
    args = cli.parse_args()
    try:
        batch = json.loads(args.append.read_text(encoding="utf8")) if args.append else None
        print(json.dumps(library(args.store, batch), ensure_ascii=False))
    except (ValueError, OSError, sqlite3.Error, TypeError) as exc:
        cli.exit(1, f"Import or read failed: {exc}\n")
