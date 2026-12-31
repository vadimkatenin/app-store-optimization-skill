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

    def test_live_example_keyword_field(self):
        result = self.run_check(
            "--name", "Stitchlog Knitting Row Counter",
            "--subtitle", "Track repeats across projects",
            "--keywords", "knit,crochet,stitch,pattern,tracker,round,progress,tally,wip,granny,square,amigurumi,loom,cable",
            "--phrase", "crochet stitch counter",
            "--phrase", "knitting tutorials",
        )
        self.assertEqual(result["errors"] + result["warnings"], [])
        self.assertEqual([field["used"] for field in result["fields"].values()], [30, 29, 95])
        self.assertEqual(result["phrase_checks"][0]["missing_words"], [])
        self.assertEqual(result["phrase_checks"][1]["missing_words"], ["tutorials"])

    def test_exact_byte_limit_includes_separator(self):
        value = "編" * 17 + "," + "針" * 16
        self.assertEqual(self.run_check("--keywords", value)["fields"]["keywords"]["used"], 100)
        result = self.run_check("--keywords", value + "a", expected=1)
        self.assertEqual(result["fields"]["keywords"]["used"], 101)
        self.assertTrue(result["errors"])

    def test_keyword_budget_guidance_uses_raw_bytes_in_every_locale(self):
        for locale, prefix in [("en-US", "knit,"), ("fr-CA", "répétitions,"), ("ja", "編み物,"), ("th", "นับแถว,")]:
            for size, status in [(89, "expand"), (90, "review"), (94, "review"), (95, "on_target"),
                                 (100, "on_target"), (101, "over_limit")]:
                with self.subTest(locale=locale, size=size):
                    value = prefix + "x" * (size - len(prefix.encode("utf-8")))
                    report = self.run_check("--locale", locale, "--keywords", value, expected=int(size > 100))
                    field = report["fields"]["keywords"]
                    self.assertEqual(field["budget_status"], status)
                    self.assertEqual(field["remaining"], max(0, 100 - size))
                    self.assertEqual(report["warnings"], [])
                    self.assertEqual(bool(report["errors"]), size > 100)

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

    def test_hindi_vowel_signs_stay_with_their_words(self):
        result = self.run_check(
            "--locale", "hi", "--keywords", "किताब,कहानी,कविता",
            "--phrase", "किताब कहानी कविता", "--phrase", "कवि",
        )
        self.assertEqual(result["warnings"], [])
        self.assertEqual(result["fields"]["keywords"]["used"], 47)
        self.assertEqual(result["phrase_checks"][0]["missing_words"], [])
        self.assertEqual(result["phrase_checks"][1]["missing_words"], ["कवि"])

    def test_hindi_duplicates_report_only_the_complete_word(self):
        result = self.run_check(
            "--locale", "hi", "--keywords", "किताब,कहानी,किताब",
        )
        self.assertEqual(result["warnings"], ["Repeated keyword words: किताब"])

    def test_thai_missing_words_preserve_vowels_and_tones(self):
        result = self.run_check(
            "--locale", "th", "--keywords", "ถักไหมพรม,เสื้อ",
            "--phrase", "นับแถว", "--phrase", "ถักไหมพรม เสื้อ", "--phrase", "เสื่อ",
        )
        missing, present, tone = result["phrase_checks"]
        self.assertEqual(missing["missing_words"], ["นับแถว"])
        self.assertEqual(present["missing_words"], [])
        self.assertEqual(tone["missing_words"], ["เสื่อ"])
        self.assertEqual(result["warnings"], [])

    def test_thai_queries_inside_compounds(self):
        result = self.run_check(
            "--locale", "th", "--keywords", "นับแถวถักไหมพรม",
            "--phrase", "นับแถว ถัก ไหมพรม", "--phrase", "นับแถวถักไหมพรม",
        )
        embedded, exact = result["phrase_checks"]
        self.assertEqual(embedded["missing_words"], [])
        self.assertCountEqual(embedded["embedded_words"], ["นับแถว", "ถัก", "ไหมพรม"])
        self.assertEqual(exact["missing_words"], [])
        self.assertNotIn("embedded_words", exact)
        self.assertEqual(result["fields"]["keywords"]["used"], 45)

    def test_thai_matches_preserve_marks_and_keyword_boundaries(self):
        result = self.run_check(
            "--keywords", "นับ,แถวถักไหมพรม,พรุ่งนี้,knitting",
            "--phrase", "นับแถว knit พรุ่ง พรุง",
        )
        phrase = result["phrase_checks"][0]
        self.assertCountEqual(phrase["missing_words"], ["นับแถว", "knit", "พรุง"])
        self.assertEqual(phrase["embedded_words"], ["พรุ่ง"])

    def test_thai_substring_cannot_end_before_a_tone_mark(self):
        partial = self.run_check("--keywords", "ที่อยู่", "--phrase", "ที")
        self.assertEqual(partial["phrase_checks"][0]["missing_words"], ["ที"])
        later = self.run_check("--keywords", "ที่อยู่ทีวี", "--phrase", "ที")
        self.assertEqual(later["phrase_checks"][0]["embedded_words"], ["ที"])

    def test_marks_do_not_join_entries_or_start_words(self):
        result = self.run_check(
            "--keywords", "कि,ताब,कहानी", "--phrase", "किताब", "--phrase", "\u0301कहानी",
        )
        self.assertEqual(result["phrase_checks"][0]["missing_words"], ["किताब"])
        self.assertEqual(result["phrase_checks"][1]["missing_words"], [])

    def test_plural_duplicates_and_promotional_terms_are_advice(self):
        result = self.run_check(
            "--subtitle", "Knitting row counter",
            "--keywords", "knittings,rows,counters,app,free,best",
        )
        self.assertEqual(result["errors"], [])
        warnings = " ".join(result["warnings"])
        for term in ("knittings", "rows", "counters", "app", "free", "best"):
            self.assertIn(term, warnings)

    def test_plural_pairs_work_in_either_order_and_within_keywords(self):
        result = self.run_check(
            "--locale", "en-GB", "--name", "Boxes", "--subtitle", "Stories",
            "--keywords", "box,story,brushes,brush,keys,key,quiz,quizzes,APP", "--phrase", "brushwork",
        )
        warnings = " ".join(result["warnings"])
        for term in ("boxes", "stories", "brushes", "keys", "quizzes", "app"):
            self.assertIn(term, warnings)
        self.assertEqual(result["phrase_checks"][0]["missing_words"], ["brushwork"])

    def test_english_advice_respects_locale_and_whole_words(self):
        result = self.run_check("--locale", "fr-CA", "--name", "Tour", "--keywords", "tours,app")
        self.assertEqual(result["warnings"], [])
        result = self.run_check("--name", "New", "--keywords", "news,apple,freestyle,bestseller,knit,knitting")
        self.assertEqual(result["warnings"], [])

    def test_visible_words_alone_do_not_trigger_keyword_advice(self):
        result = self.run_check("--name", "My Row", "--subtitle", "Rows for free", "--keywords", "stitch")
        self.assertEqual(result["warnings"], [])

    def test_japanese_terms_within_compounds(self):
        result = self.run_check(
            "--name", "Stitchlog 編み物カウンター",
            "--subtitle", "作品ごとに段数と模様の繰り返しを記録",
            "--keywords", "かぎ針編み,棒針編み,目数管理",
            "--phrase", "かぎ針", "--phrase", "段数", "--phrase", "編み物 カウンター 毛糸",
        )
        crochet, rows, mixed = result["phrase_checks"]
        self.assertEqual(crochet["missing_words"], [])
        self.assertEqual(crochet["embedded_words"], ["かぎ針"])
        self.assertEqual(rows["missing_words"], [])
        self.assertEqual(rows["embedded_words"], ["段数"])
        self.assertEqual(mixed["missing_words"], ["毛糸"])
        self.assertEqual(result["fields"]["keywords"]["used"], 41)

    def test_korean_matches_inside_compounds(self):
        result = self.run_check(
            "--locale", "ko-KR", "--name", "가계부", "--subtitle", "매일지출기록",
            "--keywords", "지출관리,예산계획", "--phrase", "지출 예산 가계부 저축",
        )
        phrase = result["phrase_checks"][0]
        self.assertCountEqual(phrase["embedded_words"], ["지출", "예산"])
        self.assertEqual(phrase["missing_words"], ["저축"])
        self.assertEqual(result["fields"]["keywords"]["used"], 25)

    def test_korean_matches_nfc_but_never_crosses_keyword_boundaries(self):
        result = self.run_check(
            "--keywords", "지출관리,예산계획", "--phrase", "지출 관리예산",
        )
        phrase = result["phrase_checks"][0]
        self.assertEqual(phrase["embedded_words"], ["지출"])
        self.assertEqual(phrase["missing_words"], ["관리예산"])

    def test_matching_never_joins_fields_or_entries_or_stems_english(self):
        result = self.run_check(
            "--locale", "ja", "--name", "編み物の段", "--subtitle", "数を記録",
            "--keywords", "かぎ,針編み,knitting", "--phrase", "段数 かぎ針 knit",
        )
        self.assertCountEqual(result["phrase_checks"][0]["missing_words"], ["段数", "かぎ針", "knit"])

    def test_embedded_match_preserves_unicode_and_exact_matches(self):
        result = self.run_check(
            "--keywords", "かき\u3099針編み,棒針編み", "--phrase", "かぎ針 棒針編み",
        )
        self.assertEqual(result["phrase_checks"][0]["missing_words"], [])
        self.assertEqual(result["phrase_checks"][0]["embedded_words"], ["かぎ針"])

    def test_partial_audit_omits_unsupplied_fields(self):
        result = self.run_check("--subtitle", "L’historique des rangs", "--phrase", "l'historique")
        self.assertEqual(list(result["fields"]), ["subtitle"])
        self.assertNotIn("budget_status", result["fields"]["subtitle"])
        self.assertEqual(result["phrase_checks"][0]["missing_words"], [])

    def test_complex_visible_text_calls_for_review(self):
        result = self.run_check("--name", "Knitting 🧶")
        self.assertTrue(result["warnings"])


if __name__ == "__main__":
    unittest.main()
