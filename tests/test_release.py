"""Offline documentation and synthetic example checks."""
import csv
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from urllib.parse import unquote, urlsplit

import yaml
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "examples"
CFG = yaml.safe_load((ROOT / "skill.yaml").read_text(encoding="utf8"))


class Release(unittest.TestCase):
    def test_identity_and_menu(self):
        entry = (ROOT / "SKILL.md").read_text(encoding="utf8")
        meta = yaml.safe_load(entry.split("---", 2)[1])
        for key in ("name", "description"):
            self.assertEqual(meta[key], CFG[key])
        self.assertIn("workflow.menu", entry)
        for name in ("README.md", "README.en.md", "SKILL.md"):
            versions = re.findall(r"\bv(\d+\.\d+\.\d+)\b", (ROOT/name).read_text(encoding="utf8"))
            self.assertEqual(set(versions), {CFG["version"]}, name)
        choices = CFG["workflow"]["menu"]["choices"]
        self.assertEqual(list(choices), list(range(1, 9)))
        for key in ("label", "action"):
            self.assertEqual(len({v[key].strip() for v in choices.values()}), 8)
        for v in choices.values():
            self.assertIn(v["action"], CFG["commands"])
        self.assertTrue(CFG["workflow"]["menu"]["numbers_only_after_menu"])

    def test_documented_shortcuts(self):
        commands = {v.split()[0] for v in CFG["commands"].values()}
        commands.add(CFG["grill_me"]["trigger"])
        for suffix in ("", ".en"):
            texts = [ROOT / f"README{suffix}.md", ROOT / f"docs/shortcuts{suffix}.md"]
            for path in texts:
                for token in re.findall(r"`(/[^\s`]+)", path.read_text(encoding="utf8")):
                    self.assertIn(token, commands, path)

    def test_relative_links(self):
        for md in ROOT.rglob("*.md"):
            if md.relative_to(ROOT).parts[0] not in {"docs","examples","references","data","templates"} and md.parent != ROOT:
                continue
            for href in re.findall(r"\]\(([^)\s]+)\)", md.read_text(encoding="utf8")):
                url = urlsplit(href)
                if url.scheme or url.netloc:
                    continue
                target = (md.parent/unquote(url.path)).resolve() if url.path else md
                self.assertTrue(target.is_relative_to(ROOT) and target.exists(), (md,href))
                if url.fragment and target.suffix == ".md":
                    headings = re.findall(r"^#+ +(.+)$",target.read_text(encoding="utf8"),re.M)
                    self.assertIn(unquote(url.fragment), [re.sub(r"[^\w -]", "", h.lower()).replace(" ","-") for h in headings], (md,href))

    def test_demo(self):
        tracker = yaml.safe_load((DEMO/"tracker.yaml").read_text(encoding="utf8"))
        self.assertEqual(set(tracker), set(CFG["initial_state"]))
        self.assertEqual(tracker["schema_version"], CFG["initial_state"]["schema_version"])
        for table in ("programs","documents","gaps"):
            for row in tracker[table]:
                self.assertFalse(set(row)-set(CFG["fields"][table]))
        raw = (DEMO/"transcript.md").read_text(encoding="utf8")
        data = json.loads((DEMO/"shortlist.json").read_text(encoding="utf8"))
        self.assertEqual([g["remedy"] for g in tracker["gaps"]], [r["补救与时限"] for r in data["要求核对"]])
        for r in data["要求核对"]:
            self.assertIn(r["官网原文"], raw)
        book = load_workbook(DEMO/"shortlist.xlsx", read_only=True)
        try:
            self.assertEqual(book.sheetnames,list(CFG["workflow"]["workbook"]))
            for tab, cols in CFG["workflow"]["workbook"].items():
                values = [tuple(cols)] + [tuple(r.get(c) for c in cols) for r in data[tab]]
                self.assertEqual(list(book[tab].values),values)
        finally:
            book.close()

    def test_blind_export(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)/"blind.tsv"
            args = [sys.executable, str(ROOT/"tests/compare_sessions.py"), "--output", str(path)]
            subprocess.run(args, check=True)
            with path.open(encoding="utf-8-sig") as f:
                rows = list(csv.reader(f, delimiter="\t"))
            self.assertEqual(len(rows),21)
            self.assertTrue(all(r[2:]==["","",""] for r in rows[1:]))
            self.assertNotEqual(subprocess.run(args, capture_output=True).returncode,0)
