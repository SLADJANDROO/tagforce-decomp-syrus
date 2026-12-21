"""Run from quality/ with python -m unittest -v test_mapping."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from check_mapping import check, rows


class MappingTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.report = Path(self.temp.name) / "results.csv"
        self.header = "configuration,test,revision,status,evidence\n"
        self.first = "case,a,example,PASS,synthetic-1\n"
        self.second = "case,b,example,PASS,synthetic-2\n"
        self.inventory = self.report.with_name("inventory.csv")
        self.inventory.write_text("function,configuration\nf,case\n")
        self.mapping = self.report.with_name("mapping.csv")
        self.mapping.write_text("function,configuration,test,contract,counterexample\nf,case,a,c,x\nf,case,b,c,y\n")

    def test_rows_reject_incomplete_reports(self):
        for text in ("bad\n", self.header, self.header + self.first.replace("PASS", "")):
            self.report.write_text(text)
            with self.assertRaises(ValueError):
                rows(self.report, "configuration test revision status evidence")

    def test_check_accepts_complete_evidence(self):
        self.report.write_text(self.header + self.first + self.second)
        self.assertEqual(check(self.inventory, self.mapping, self.report, "example"), (1, 2))

    def test_check_rejects_missing_duplicate_stale_or_failed_runs(self):
        for tail in ("", self.first, self.second.replace("example", "old"),
                     self.second.replace("PASS", "FAIL"), self.second.replace("PASS", "IGNORED")):
            self.report.write_text(self.header + self.first + tail)
            with self.assertRaises(ValueError):
                check(self.inventory, self.mapping, self.report, "example")

    def test_check_rejects_unmapped_function(self):
        self.report.write_text(self.header + self.first + self.second)
        self.inventory.write_text("function,configuration\nf,case\ng,case\n")
        with self.assertRaisesRegex(ValueError, "Inventory mismatch"):
            check(self.inventory, self.mapping, self.report, "example")
