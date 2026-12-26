"""Check a complete claim against independently retrieved plain text, never a search snippet."""
import argparse
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

SCOPE = ("program_id", "intake", "scope", "field")


def valid(value):
    return isinstance(value, str) and value.strip().lower() not in (
        "", "?", "未知", "待核实", "unknown", "*", "null", "n/a")


def clean(s):
    return " ".join(s.split())


def grade(rule, page):
    """A requires human-reviewed provenance AND verbatim context. Metadata isn't inferred."""
    if not isinstance(page, dict) or page.get("conflict") is True:
        return "D"
    if page.get("source_type") in ("archive", "snippet", "third_party"):
        return "C"
    if (page.get("conflict") is not False or page.get("source_type") != "official" or page.get("accessible") is not True
            or page.get("authority_checked") is not True):
        return "D"
    if not all(valid(rule.get(k)) for k in (*SCOPE, "url", "quote", "locator", "checked_on")):
        return "D"
    try:
        url = urlsplit(rule["url"])
        checked = date.fromisoformat(rule["checked_on"])
        if (url.scheme != "https" or not url.hostname or url.username is not None
                or url.hostname != page.get("official_host") or checked > date.today()
                or page.get("url") != rule["url"] or page.get("checked_on") != rule["checked_on"]):
            return "D"
    except ValueError:
        return "D"
    # Blocks represent full paragraphs/list items with headings, not assistant-created quotes.
    blocks = page.get("blocks")
    if not isinstance(blocks, dict):
        return "D"
    block = blocks.get(rule["locator"])
    if not valid(block) or clean(rule["quote"]) not in clean(block):
        return "D"
    if any(valid(page.get(k)) and rule[k] != page[k] for k in SCOPE):
        return "D"
    if (any(not valid(page.get(k)) for k in SCOPE)
            or page.get("applicability_checked") is not True
            or page.get("context_checked") is not True
            or clean(rule["quote"]) != clean(block)):
        return "B"
    return "A"


def preference(text):
    """Interpret one reviewed condition, never infer odds or admissions weights."""
    text = clean(text).lower()
    if re.search(r"\b(?:not|never|no longer) (?:strongly |highly |slightly )?(?:recommended|preferred|desirable|encouraged)\b|不建议|不鼓励", text):
        return "待核实"
    levels = {
        "强": r"\b(?:strongly|highly) (?:recommended|preferred|desirable|encouraged)\b|强烈建议|高度优先",
        "弱": r"\b(?:slightly preferred|minor advantage|small plus)\b|略有优势|轻微加分",
        "中强": r"\bpreferred\b|优先考虑",
        "中": r"\b(?:recommended|desirable)\b|建议",
        "中弱": r"\bencouraged\b|鼓励",
    }
    for level, pattern in levels.items():
        if re.search(pattern, text):
            return level
    return "未明确"


def cues(text):
    """Flags for review, never infer a hard minimum from a keyword."""
    patterns = {
        "非硬性提示": r"\b(?:recommended|preferred|desirable|encouraged|minor advantage|small plus|generally have|optional|not required)\b|建议|优先考虑|通常具备",
        "入学前": r"\b(?:prior to|before|by) (?:enrollment|enrolment|matriculation)\b|入学前",
        "替代或例外": r"\b(?:or|equivalent|unless|waiver|except)\b|等效|豁免|或",
        "否定": r"\b(?:not|no|never)\b|不要求|无需",
    }
    return [key for key, pattern in patterns.items() if re.search(pattern, text, re.I)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="private JSON object with rule and page")
    args = parser.parse_args()
    data = json.loads(args.input.read_text(encoding="utf-8"))
    rule, page = data["rule"], data.get("page")
    print(json.dumps(dict(grade=grade(rule, page), cues=cues(rule.get("quote") or ""),
                          wording_hint=preference(rule.get("quote") or "")),
                     ensure_ascii=False))


if __name__ == "__main__":
    main()
