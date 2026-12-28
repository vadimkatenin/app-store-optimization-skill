"""Exercise the same command an agent runs from a project."""

import json
from pathlib import Path
import subprocess
import sys
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "skills/aso/scripts/check_metadata.py"


class MetadataTests(unittest.TestCase):
    def run_check(self, *args, expected=0):
        result = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), *args],
            capture_output=True, text=True, encoding="utf-8",
        )
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return json.loads(result.stdout)

    def test_readme_example(self):
        result = self.run_check(
            "--name", "Stitchlog Knitting Row Counter",
            "--subtitle", "Track repeats across projects",
            "--keywords", "crochet,stitch,pattern,tally,rounds",
            "--phrase", "crochet stitch counter",
            "--phrase", "knitting tutorials",
        )
        self.assertEqual(result["errors"] + result["warnings"], [])
        self.assertEqual([field["used"] for field in result["fields"].values()], [30, 29, 35])
        self.assertEqual(result["phrase_checks"][0]["missing_words"], [])
        self.assertEqual(result["phrase_checks"][1]["missing_words"], ["tutorials"])

    def test_exact_byte_limit_includes_separator(self):
        value = "編" * 17 + "," + "針" * 16
        self.assertEqual(self.run_check("--keywords", value)["fields"]["keywords"]["used"], 100)
        result = self.run_check("--keywords", value + "a", expected=1)
        self.assertEqual(result["fields"]["keywords"]["used"], 101)
        self.assertTrue(result["errors"])

    def test_normalization_does_not_change_keyword_bytes(self):
        result = self.run_check("--name", "café", "--keywords", "cafe\u0301")
        self.assertEqual(result["fields"]["keywords"]["used"], 6)
        self.assertEqual(result["fields"]["keywords"]["value"], "cafe\u0301")
        self.assertTrue(result["warnings"])

    def test_visible_field_bounds(self):
        self.run_check("--name", "X", expected=1)
        self.run_check("--name", "  ", expected=1)
        self.run_check("--name", "XY", "--subtitle", "")
        self.run_check("--name", "é" * 30, "--subtitle", "a" * 30)
        self.run_check("--name", "é" * 31, expected=1)
        self.run_check("--subtitle", "x" * 31, expected=1)

    def test_empty_entries_and_line_breaks(self):
        for bad in ["", ",wool", "wool,", "wool,,craft", "wool, ,craft", "wool\ncraft"]:
            with self.subTest(bad=bad):
                self.run_check("--keywords", bad, expected=1)

    def test_keyword_advice_does_not_fail_the_command(self):
        for field in ["knit,KNIT", "knit, stitch", "knit，craft", "編み", "TRICOT,laine"]:
            with self.subTest(field=field):
                result = self.run_check("--subtitle", "Projet tricot", "--keywords", field)
                self.assertTrue(result["warnings"])
                self.assertEqual(result["errors"], [])

    def test_words_have_boundaries_and_accents(self):
        result = self.run_check("--keywords", "counter,filé", "--phrase", "COUNT file")
        self.assertEqual(result["phrase_checks"][0]["missing_words"], ["count", "file"])

    def test_partial_audit_omits_unsupplied_fields(self):
        result = self.run_check("--subtitle", "L’historique des rangs", "--phrase", "l'historique")
        self.assertEqual(list(result["fields"]), ["subtitle"])
        self.assertEqual(result["phrase_checks"][0]["missing_words"], [])

    def test_complex_visible_text_calls_for_review(self):
        result = self.run_check("--name", "Knitting 🧶")
        self.assertTrue(result["warnings"])


if __name__ == "__main__":
    unittest.main()
