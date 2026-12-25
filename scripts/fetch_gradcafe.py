"""Read limited public GradCafe survey fields into a private JSON file."""
import argparse
import json
import math
import re
import time
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener
from urllib.robotparser import RobotFileParser

SITE = "https://www.thegradcafe.com"
UA = "MastersApplicationManager/1.3 (+https://github.com/shitingzhang/masters-application-manager)"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def read(url):
    with build_opener(NoRedirect).open(Request(url, headers={"User-Agent": UA}), timeout=20) as r:
        raw = r.read(5_000_001)
        if len(raw) > 5_000_000:
            raise ValueError("response too large")
        return raw.decode("utf-8")


class Survey(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows = []
        self.cells = None
        self.cell = None

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.cells, self.post = [], None
        elif self.cells is not None:
            if tag == "td":
                self.cell = []
            if tag == "a":
                url = dict(attrs).get("href") or ""
                if re.fullmatch(r"/result/\d+", url):
                    self.post = url

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if tag == "td" and self.cell is not None:
            self.cells.append(" ".join(" ".join(self.cell).split()))
            self.cell = None
        if tag == "tr" and self.cells is not None:
            self.rows.append((self.cells, self.post))
            self.cells = None


def parse(html):
    if re.search(r"(?i)<title[^>]*>[^<]*(captcha|sign in|just a moment|access denied)|cf-chl-|verify you are human", html):
        raise ValueError("login or challenge detected")
    table = Survey()
    table.feed(html)
    rows = []
    for i, (cells, post) in enumerate(table.rows):
        if not post or len(cells) < 4:
            continue
        detail = table.rows[i + 1][0] if i + 1 < len(table.rows) else []
        tags = detail[0] if len(detail) == 1 else ""
        term = re.search(r"\b(Fall|Spring|Summer|Winter)\s+\d{4}\b", tags, re.I)
        score = re.search(r"\bGPA\s*:?\s*(\d+(?:\.\d+)?)\b", tags, re.I)
        rows.append(dict(source="GradCafe", locator=SITE + post,
                         captured_on=datetime.now(timezone.utc).date().isoformat(),
                         school=cells[0], program=cells[1], outcome=cells[3].split(" on ")[0],
                         intake=term.group() if term else None, metric="GPA",
                         value=float(score[1]) if score else None,
                         basis=None, person=None, layer={}, verified=False))
    if not rows:
        raise ValueError("no recognized results: empty search, access restriction or layout change")
    return rows


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("query", help="school or program, no personal identifiers")
    p.add_argument("-o", "--output", required=True, type=Path, help="new JSON file")
    p.add_argument("--pages", type=int, choices=range(1, 6), default=1)
    p.add_argument("--interval", type=float, default=8, help="seconds between requests, minimum 5")
    p.add_argument("--permitted", action="store_true", help="confirm permitted personal use under current terms")
    args = p.parse_args()
    if not args.permitted or not math.isfinite(args.interval) or args.interval < 5:
        p.error("review site terms, confirm --permitted and set --interval >= 5")
    try:
        robots = RobotFileParser()
        rules = read(SITE + "/robots.txt")
        if not re.search(r"(?im)^user-agent:", rules):
            raise ValueError("cannot verify robots policy")
        robots.parse(rules.splitlines())
        delay = max(args.interval, robots.crawl_delay(UA) or 0)
        rate = robots.request_rate(UA)
        if rate:
            delay = max(delay, rate.seconds / rate.requests)
        records = {}
        for page in range(1, args.pages + 1):
            params = {"q": args.query}
            if page > 1:
                params["page"] = page
            url = SITE + "/survey?" + urlencode(params)
            if not robots.can_fetch(UA, url):
                raise ValueError("robots policy denies this query")
            time.sleep(delay)
            old = len(records)
            for row in parse(read(url)):
                records[row["locator"]] = row
            if len(records) == old:
                raise ValueError("repeated page; stop pagination")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("x", encoding="utf-8") as f:
            json.dump(list(records.values()), f, ensure_ascii=False, indent=2, allow_nan=False)
    except (OSError, ValueError, ArithmeticError) as e:
        p.exit(1, f"fetch failed: {e}\n")


if __name__ == "__main__":
    main()
