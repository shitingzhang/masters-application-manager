"""Group reviewed goals and evidence for the skill. No inferred eligibility or scores."""
import argparse
import json
from pathlib import Path

FIELDS_OF_STUDY = {
    "HDS": "health data science", "HI": "health informatics",
    "BMI": "biomedical informatics", "BIOINF": "bioinformatics",
    "BIOSTAT": "biostatistics", "COMPBIO": "computational biology",
}

TAGS = {
    "HDS": {"建模", "统计", "验证"},
    "BMI": {"临床语义", "EHR", "研究设计"},
    "HI": {"工作流", "实施", "协作"},
    "BIOINF": {"生物学", "编程", "生物数据分析"},
    "BIOSTAT": {"概率", "统计推断", "研究设计"},
    "COMPBIO": {"数学建模", "算法", "生物学"},
}


NEXT = {
    "HDS": "找一份数据分析报告，标出个人负责的建模与评价。",
    "BMI": "核对临床概念、数据来源与研究设计中的个人职责。",
    "HI": "找一段流程改进经历，区分访谈、实施与效果评估。",
    "BIOINF": "查一份分析作业，区分个人编程与实验参与。",
    "BIOSTAT": "对照概率和数学课程大纲，找一份解释统计推断的作业。",
    "COMPBIO": "对照算法与建模课程，确认是否想开发方法或模型。",
}


def present(value):
    return isinstance(value, str) and value.strip().casefold() not in {
        "", "?", "unknown", "未知", "待核实", "n/a", "null"}


def diagnose(goals, evidence, scope=None, conflicts=None):
    scope = list(TAGS) if scope is None else scope
    conflicts = {} if conflicts is None else conflicts
    if not (isinstance(goals, list) and isinstance(evidence, list)
            and isinstance(scope, list) and scope and isinstance(conflicts, dict)
            and all(k in TAGS for k in [*goals, *scope, *conflicts])
            and all(map(present, conflicts.values()))):
        raise ValueError("Check direction codes, goals, scope and constraints")
    sources = {}
    for row in evidence:
        if not isinstance(row.get("tags"), list) or not all(map(present, row["tags"])):
            raise ValueError("Expected a list of evidence tags")
        if present(row.get("source")):
            sources.setdefault(row["source"], set()).update(row["tags"])
    result = {}
    for field in scope:
        hits = {s: sorted(tags & TAGS[field]) for s, tags in sources.items()
                if tags & TAGS[field]}
        goal = field in goals
        if field in conflicts:
            label = "限制冲突"
        elif goal and hits:
            label = "优先探索"
        elif goal or hits:
            label = "可比较"
        else:
            label = "信息不足"
        step = "先核对具体项目能否避开该限制。" if field in conflicts else NEXT[field]
        result[field] = dict(status=label, goal=goal, evidence=hits,
                             conflict=conflicts.get(field), next_step=step)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.input.read_text(encoding="utf-8-sig"))
        print(json.dumps(diagnose(**data), ensure_ascii=False, indent=2))
    except (ValueError, OSError, TypeError, AttributeError):
        parser.error("Check input against examples/directions.json")
