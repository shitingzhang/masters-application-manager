"""Fetch explicitly supplied public HTML pages under the repository's data rules.

Each URL identifies one record. Extract only caller-selected, explicitly shown
text. Keep provenance and missing fields, mark records unverified, and stop on
access restrictions. Fetch counts describe this run's pages, not admissions.
"""

import argparse
import json
import math
import re
import sys
import time
from collections import defaultdict
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import unquote, urldefrag, urlsplit
from urllib.request import Request, build_opener
from urllib.robotparser import RobotFileParser

from fetch_gradcafe import NoRedirect, UA

FIELDS = ("title", "raw", "school", "program", "intake", "outcome",
          "gpa", "language", "board", "tag", "published_at")
GROUP_FIELDS = ("board", "tag", "published_at")
SELECTOR = re.compile(r"([a-zA-Z][a-zA-Z0-9-]*)?(?:([.#])([\w-]+))?")
BLOCKED_TITLE = re.compile(
    r"captcha|sign in|log[ -]?in|just a moment|access denied|"
    r"verify you are human|checking your browser|subscription required|"
    r"subscribe to continue|登录|验证码|访问受限|访问被拒绝|安全验证|付费阅读",
    re.IGNORECASE,
)


class AccessRestricted(ValueError):
    """Access or permission could not be established for this run."""


def now():
    return datetime.now(timezone.utc).isoformat()


def page_url(value):
    try:
        url = urldefrag(value).url
        parts = urlsplit(url)
        if (parts.scheme not in ("http", "https") or not parts.hostname
                or parts.username is not None or parts.netloc.endswith(":")
                or re.search(r"[\s\\]", value)):
            raise ValueError
        _ = parts.port
    except ValueError:
        raise argparse.ArgumentTypeError("supply a public HTTP(S) URL without credentials") from None
    return url


def field_selector(value):
    field, _, selector = value.partition("=")
    match = SELECTOR.fullmatch(selector)
    if field not in FIELDS or not selector or not match:
        raise argparse.ArgumentTypeError(
            "use FIELD=tag, FIELD=#id, FIELD=.class, or FIELD=tag.class / tag#id"
        )
    tag, kind, name = match.groups()
    return field, (tag.lower() if tag else None, kind, name)


class PageText(HTMLParser):
    VOID = set("area base br col embed hr img input link meta param source track wbr".split())
    IGNORE = {"script", "style", "template", "noscript"}
    BLOCK = set("br div p li section article h1 h2 h3 h4 h5 h6 td tr".split())

    def __init__(self, selectors):
        super().__init__()
        self.selectors = selectors
        self.stack = []
        self.text = defaultdict(list)
        self.challenge = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if (attrs.get("id") in ("challenge-form", "cf-chl-widget")
                or "cf-chl-" in (attrs.get("src") or "")):
            self.challenge = True
        if tag in self.BLOCK:
            self.handle_data(" ")
        if tag in self.VOID:
            return
        captures = []
        if not any(parent in self.IGNORE for parent, _ in self.stack) and tag not in self.IGNORE:
            for field, (wanted, kind, name) in self.selectors.items():
                if wanted and wanted != tag:
                    continue
                if kind == "#" and attrs.get("id") != name:
                    continue
                if kind == "." and name not in (attrs.get("class") or "").split():
                    continue
                chunks = []
                self.text[field].append(chunks)
                captures.append(chunks)
        self.stack.append((tag, captures))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in self.VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index][0] == tag:
                del self.stack[index:]
                if tag in self.BLOCK:
                    self.handle_data(" ")
                return

    def handle_data(self, data):
        if not any(tag in self.IGNORE for tag, _ in self.stack):
            for _, captures in self.stack:
                for chunks in captures:
                    chunks.append(data)


def parse_record(html, selectors, source_url, fetched_at, parse_raw=None):
    parser = PageText({**selectors, "_page_title": ("title", None, None)})
    parser.feed(html)
    parser.close()
    if parser.challenge or any(BLOCKED_TITLE.search("".join(chunks))
                               for chunks in parser.text["_page_title"]):
        raise AccessRestricted("login, challenge, or restricted page detected")

    record = dict(source_url=source_url, fetched_at=fetched_at, verified=False)
    for field in FIELDS:
        matches = parser.text[field]
        if len(matches) > 1:
            raise ValueError(f"selector for {field} matches multiple elements")
        value = " ".join("".join(matches[0]).split()) if matches else ""
        record[field] = value or None
    if not (record["title"] or record["raw"]):
        raise ValueError("selected title/raw missing or empty; check the public page and its structure")
    if parse_raw and record["raw"]:
        # Preserve raw evidence while separating adjacent inline HTML elements.
        text = " ".join(" ".join(parser.text["raw"][0]).split())
        for key, value in parse_raw(text).items():
            if key not in selectors:
                record[key] = value
    record["missing"] = [key for key, value in record.items() if value is None]
    return record


def robots_disallows(rules, user_agent, url):
    """Conservatively honor matching disallows, including wildcard rules."""
    product = user_agent.split()[0].split("/")[0].lower()
    path = unquote(urlsplit(url).path or "/")
    if urlsplit(url).query:
        path += "?" + unquote(urlsplit(url).query)
    agents = []
    has_directives = False
    for line in rules.splitlines():
        key, _, value = line.partition("#")[0].partition(":")
        key, value = key.strip().lower(), value.strip()
        if key == "user-agent":
            if has_directives:
                agents = []
                has_directives = False
            agents.append(value.lower())
        elif key in {"allow", "disallow", "crawl-delay", "request-rate"}:
            has_directives = True
            if key != "disallow" or not value or not any(
                agent == "*" or agent and agent in product for agent in agents
            ):
                continue
            anchor = value.endswith("$")
            rule = value[:-1] if anchor else value
            pattern = ".*".join(re.escape(unquote(part)) for part in rule.split("*"))
            if re.match(pattern + ("$" if anchor else ""), path):
                return True
    return False


class PublicPages:
    def __init__(self, user_agent, interval, timeout):
        self.user_agent = user_agent
        self.interval = interval
        self.timeout = timeout
        self.opener = build_opener(NoRedirect)
        self.policies = {}
        self.last_request = None

    def read(self, url, delay, *, robots=False):
        if self.last_request is not None:
            time.sleep(max(0, delay - (time.monotonic() - self.last_request)))
        try:
            with self.opener.open(
                Request(url, headers={"User-Agent": self.user_agent}), timeout=self.timeout
            ) as response:
                content_type = response.headers.get_content_type()
                allowed_types = {"text/plain"} if robots else {"text/html", "application/xhtml+xml"}
                if content_type not in allowed_types:
                    raise ValueError(f"unexpected content type: {content_type}")
                raw = response.read(5_000_001)
                if len(raw) > 5_000_000:
                    raise ValueError("response too large")
                return raw.decode(response.headers.get_content_charset() or "utf-8-sig")
        except HTTPError as error:
            error.close()
            if 300 <= error.code < 400 or error.code in (401, 402, 403, 407, 429, 451, 503):
                raise AccessRestricted(f"HTTP {error.code}: redirect or access restriction") from error
            raise
        finally:
            self.last_request = time.monotonic()

    def fetch(self, url):
        parts = urlsplit(url)
        origin = f"{parts.scheme}://{parts.netloc}"
        if origin not in self.policies:
            robots_url = origin + "/robots.txt"
            try:
                rules = self.read(robots_url, self.interval, robots=True)
                if not re.search(r"(?im)^\s*user-agent\s*:", rules):
                    raise ValueError("no recognizable user-agent rules")
                policy = RobotFileParser(robots_url)
                policy.parse(rules.splitlines())
                delay = max(self.interval, policy.crawl_delay(self.user_agent) or 0)
                rate = policy.request_rate(self.user_agent)
                if rate and rate.requests > 0:
                    delay = max(delay, rate.seconds / rate.requests)
                self.policies[origin] = (policy, rules, delay)
            except (OSError, ValueError, LookupError) as error:
                raise AccessRestricted(f"cannot verify {robots_url}: {error}") from error

        policy, rules, delay = self.policies[origin]
        if not policy.can_fetch(self.user_agent, url) or robots_disallows(rules, self.user_agent, url):
            raise AccessRestricted("robots.txt denies this URL")
        return self.read(url, delay)


def summarize(records, group_fields):
    """Produce a URL-indexed fetch inventory for private audit."""
    urls = [record["source_url"] for record in records]
    groups = {}
    for field in group_fields:
        members = defaultdict(list)
        for record in records:
            members[record[field]].append(record["source_url"])
        groups[field] = [
            {
                "value": value,
                "count": len(sources),
                "source_urls": sources,
                "status": ("missing" if value is None else
                           "insufficient_sample" if len(sources) < 10 else "retrieved"),
            }
            for value, sources in members.items()
        ]
    return {
        "scope": "Private retrieval inventory only; page counts are not admissions statistics.",
        "count": len(urls),
        "source_urls": urls,
        "status": "insufficient_sample" if len(urls) < 10 else "retrieved",
        "groups": groups,
    }


def run(args, source, group_fields=None, *, parse_raw=None):
    urls = list(dict.fromkeys(args.url))
    metadata = {
        "source": source,
        "fetched_at": now(),
        "query": args.query,
        "urls": urls,
        "record_count": 0,
        "duplicates_removed": len(args.url) - len(urls),
        "errors": [],
        "not_attempted_urls": [],
        "protocol": "Public pages only; unverified source text; null and missing for unavailable fields.",
    }
    records = []
    client = PublicPages(args.user_agent, args.interval, args.timeout)
    for index, url in enumerate(urls):
        stage = "fetch"
        try:
            html = client.fetch(url)
            stage = "parse"
            records.append(parse_record(html, args.selectors, url, now(), parse_raw))
        except (OSError, ValueError, LookupError) as error:
            restricted = isinstance(error, AccessRestricted)
            metadata["errors"].append({
                "source_url": url, "stage": stage, "message": str(error),
                "status": "access_restricted" if restricted else "unverified",
            })
            if restricted:
                metadata["not_attempted_urls"] = urls[index + 1:]
                break
    metadata["record_count"] = len(records)
    metadata["status"] = ("complete" if not metadata["errors"] else
                          "partial" if records else "unverified")
    result = {"metadata": metadata, "records": records}
    if group_fields is not None:
        result["summary"] = summarize(records, group_fields)
    return result


def main(source, description, *, summary=False, parse_raw=None):
    parser = argparse.ArgumentParser(
        description=description,
        epilog="Placeholders: --url '<PUBLIC_DETAIL_URL>' --select 'title=<VERIFIED_SELECTOR>' "
               "--permitted. Each URL must point to one permitted public HTML record; "
               "replace both placeholders after inspecting the page. Do not select personal identifiers.",
    )
    parser.add_argument("--url", type=page_url, action="append", required=True,
                        help="public detail URL; repeat up to five times")
    parser.add_argument("--query", help="optional search label for provenance; does not build URLs")
    parser.add_argument("--select", type=field_selector, action="append", required=True,
                        metavar="FIELD=SELECTOR", help="repeat for explicit page fields: " + ", ".join(FIELDS))
    parser.add_argument("-o", "--output", type=Path, help="new UTF-8 JSON file (default: stdout)")
    parser.add_argument("--interval", type=float, default=8, help="request interval in seconds (default: 8, min: 5)")
    parser.add_argument("--timeout", type=float, default=20, help="socket timeout in seconds (default: 20)")
    parser.add_argument("--user-agent", default=UA, help="transparent identifying HTTP User-Agent")
    parser.add_argument("--permitted", action="store_true",
                        help="confirm the current site terms authorize this collection")
    if summary:
        parser.add_argument("--group-by", action="append", choices=GROUP_FIELDS,
                            help="group fetched pages by a selected literal field; repeatable")
    args = parser.parse_args()
    if not args.permitted:
        parser.error("review the site terms and confirm permission with --permitted")
    if len(args.url) > 5 or not math.isfinite(args.interval) or args.interval < 5:
        parser.error("supply up to five URLs and --interval >= 5")
    if not math.isfinite(args.timeout) or args.timeout <= 0:
        parser.error("--timeout must be positive and finite")
    if not args.user_agent.strip() or any(ord(char) < 32 or ord(char) > 126 for char in args.user_agent):
        parser.error("--user-agent must be a nonempty printable ASCII identifier")
    args.selectors = dict(args.select)
    if len(args.selectors) != len(args.select) or not {"title", "raw"} & args.selectors.keys():
        parser.error("specify each selector field once, including at least title or raw")
    group_fields = None
    if summary:
        group_fields = list(dict.fromkeys(args.group_by or ()))
        if any(field not in args.selectors for field in group_fields):
            parser.error("each --group-by field must have a corresponding --select")
    result = run(args, source, group_fields, parse_raw=parse_raw)
    try:
        payload = json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with args.output.open("x", encoding="utf-8") as output:
                output.write(payload)
        else:
            sys.stdout.write(payload)
    except (OSError, UnicodeError) as error:
        parser.exit(1, f"cannot write JSON: {error}\n")
    for error in result["metadata"]["errors"]:
        print(f"{error['stage']} {error['source_url']}: {error['message']}", file=sys.stderr)
    return int(bool(result["metadata"]["errors"]))
