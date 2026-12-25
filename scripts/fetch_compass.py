"""Collect unverified 指南者留学 case text from permitted public detail pages.

Record source URLs and timestamps, preserve selected evidence, mark absent
fields as missing, and stop on access restrictions. Use as a raw inventory.
"""

import re

from public_case_fetch import main


LABELS = {"学校": "school", "院校": "school", "录取院校": "school",
          "项目": "program", "专业": "program", "录取专业": "program",
          "gpa": "gpa", "语言": "language", "申请季": "intake",
          "school": "school", "program": "program"}
FIELD = re.compile(r"(?<![a-zA-Z])(" + "|".join(LABELS) + r")(?:\s*[:：]\s*|\s+)", re.I)
MARKER = re.compile(r"(?<![a-zA-Z])(?:PASS|FAIL)(?![a-zA-Z])")


def parse_raw(text):
    """Keep multiple cases within their source page, in display order."""
    markers = list(MARKER.finditer(text))
    cases = []
    if not markers:
        return {"cases": cases}
    prefix = text[:markers[0].start()].strip()
    suffix = text[markers[-1].end():].strip()
    trailing = bool(FIELD.search(prefix) or (prefix and not suffix))
    for i, marker in enumerate(markers):
        if trailing:
            start = markers[i - 1].end() if i else 0
            evidence = text[start:marker.start()]
        else:
            end = markers[i + 1].start() if i + 1 < len(markers) else len(text)
            evidence = text[marker.end():end]
        case = {"outcome": marker.group(), "text": evidence.strip()}
        fields = list(FIELD.finditer(evidence))
        for j, field in enumerate(fields):
            end = fields[j + 1].start() if j + 1 < len(fields) else len(evidence)
            label = field[1]
            key = LABELS[label.lower()]
            case[key] = evidence[field.end():end].strip(" |,，;；") or None
        cases.append(case)
    result = {"cases": cases}
    if len(cases) == 1:
        result.update({k: v for k, v in cases[0].items() if k != "text"})
    return result


if __name__ == "__main__":
    raise SystemExit(main("指南者留学", __doc__, parse_raw=parse_raw))
