"""Collect permitted public 一亩三分地 pages and count only fetched records.

Keep URL-indexed counts for private audit and flag missing fields and small
groups. Treat all extracted text as unverified; draw no admissions conclusions.
"""

from public_case_fetch import main


if __name__ == "__main__":
    raise SystemExit(main("一亩三分地", __doc__, summary=True))
