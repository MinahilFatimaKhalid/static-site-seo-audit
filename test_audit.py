import tempfile
import unittest
from pathlib import Path

from audit import audit


class AuditTests(unittest.TestCase):
    def test_example_flags(self):
        report = audit(Path(__file__).with_name("sample"))
        self.assertEqual(report["page_count"], 2)
        self.assertEqual({row["check"] for row in report["findings"]},
                         {"noindex", "missing_description", "missing_canonical"})

    def test_duplicate_title_ignores_case_and_whitespace(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for filename, title in [("a.html", "Help Desk"), ("b.html", "help   desk")]:
                (root / filename).write_text(f"<title>{title}</title>", encoding="utf-8")
            duplicate = [row for row in audit(root)["findings"] if row["check"] == "duplicate_title"]
            self.assertEqual(duplicate, [{"pages": ["a.html", "b.html"], "check": "duplicate_title"}])

    def test_empty_directory(self):
        with tempfile.TemporaryDirectory() as temporary:
            with self.assertRaisesRegex(ValueError, "No HTML pages"):
                audit(Path(temporary))

