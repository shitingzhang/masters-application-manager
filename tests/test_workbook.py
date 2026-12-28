import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from scripts.workbook import export
try:
    import yaml
    from openpyxl import load_workbook
except ImportError:
    load_workbook = None


@unittest.skipUnless(load_workbook, "Optional workbook dependencies")
class WorkbookTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "sample.xlsx"
        self.data = {"选校结论": [{"编号": "P01", "项目与方向": "=1+2"}],
                     "毕业去向": [{"编号": "P01", "案例代号": "A01"}],
                     "潜在联系人": [{"编号": "P01", "联系人代号": "C01", "岗位": "demo"}]}

    def test_variants(self):
        for a, b in [(False, False), (True, False), (False, True), (True, True)]:
            path = self.path.with_name(f"{a}-{b}.xlsx")
            export(self.data, path, outcomes=a, private_contacts=b)
            book = load_workbook(path)
            self.assertEqual(len(book.sheetnames), 3 + a + b)
            self.assertEqual("潜在联系人" in book, b)
            self.assertEqual("毕业去向" in book, a)
            self.assertEqual(book["选校结论"]["B2"].data_type, "s")
            self.assertEqual(book["选校结论"]["B2"].value, "=1+2")
            book.close()

    def test_link_boundary(self):
        key = "https://www." + "linkedin.com" + "/in/example-test/"
        self.data["毕业去向"][0]["案例代号"] = key
        with self.assertRaises(ValueError):
            export(self.data, self.path, outcomes=True)
        self.data["潜在联系人"][0]["LinkedIn URL"] = key
        export(self.data, self.path, private_contacts=True)
        book = load_workbook(self.path)
        self.assertEqual(book["潜在联系人"]["D2"].hyperlink.target, key)
        book.close()

    def test_no_overwrite(self):
        self.path.write_bytes(b"keep")
        with self.assertRaises(FileExistsError):
            export(self.data, self.path)
        self.assertEqual(self.path.read_bytes(), b"keep")

    def test_config(self):
        root = Path(__file__).resolve().parents[1]
        c = yaml.safe_load((root / "skill.yaml").read_text())
        self.assertIn("管家 v" + c["version"], (root / "SKILL.md").read_text())
        for i, option in c["workflow"]["menu"]["choices"].items():
            self.assertIn(f"{i}. {option['label']}", (root / "SKILL.md").read_text())
            self.assertIn(option["action"], c["commands"])
