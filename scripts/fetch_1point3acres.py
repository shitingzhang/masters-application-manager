"""Collect permitted public 一亩三分地 pages and count only fetched records.

Keep URL-indexed counts for private audit and flag missing fields and small
groups. Treat all extracted text as unverified; draw no admissions conclusions.
"""

import re

from public_case_fetch import main


LABEL = r"(?P<label>GPA|TOEFL|GRE)"
VALUE = r"(?P<value>\d+(?:\.\d+)?)"
SEP = r"(?:\s*[:：]\s*|\s+)"
LAYOUTS = [re.compile(r"(?<![A-Za-z0-9.])" + pattern + r"(?![A-Za-z0-9]|\.\d)", re.I)
           for pattern in (LABEL + SEP + VALUE, VALUE + SEP + LABEL)]


def parse_raw(text):
    # Choose one orientation for the whole row. In "3.7 GPA 105", the
    # middle label otherwise also looks like the start of "GPA 105".
    candidates = [list(pattern.finditer(text)) for pattern in LAYOUTS]
    matches = max(candidates, key=len)
    scores = dict.fromkeys(("gpa", "toefl", "gre"))
    for match in matches:
        scores[match["label"].lower()] = match["value"]
    return scores


if __name__ == "__main__":
    raise SystemExit(main("一亩三分地", __doc__, parse_raw=parse_raw, summary=True))
