"""Keep the published examples and the installed skill in sync."""

import json
from pathlib import Path
import re
import shlex
import subprocess
import sys
import unittest
from urllib.parse import parse_qs, urlsplit
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/aso"
SCRIPT = SKILL / "scripts/check_metadata.py"
README = ROOT / "README.md"
EXAMPLES = ROOT / "docs/examples.md"
INSTRUCTIONS = SKILL / "SKILL.md"
sys.path.insert(0, str(SCRIPT.parent))
from check_metadata import check


class ExampleTests(unittest.TestCase):
    def assert_example_budget(self, report):
        keywords = report["fields"]["keywords"]
        size = len(keywords["value"].encode("utf-8"))
        self.assertTrue(95 <= size <= 100, keywords)
        self.assertEqual(keywords["budget_status"], "on_target")

    def test_localized_budgets(self):
        pattern = r"^\| (Name|Subtitle|Keywords) \| \x60([^\x60]+)\x60 \| (\d+) / (\d+) (characters|bytes) \|$"
        for document, locales in [(README, ["en-US"]), (EXAMPLES, ["fr-CA", "ja"])]:
            rows = re.findall(pattern, document.read_text(encoding="utf-8"), re.MULTILINE)
            self.assertEqual(len(rows), 3 * len(locales), document)
            for index, locale in enumerate(locales):
                start = 3 * index
                listing = rows[start:start + 3]
                with self.subTest(name=listing[0][1]):
                    self.assertEqual([row[0] for row in listing], ["Name", "Subtitle", "Keywords"])
                    report = check(*(row[1] for row in listing), locale=locale)
                    self.assertEqual(report["errors"] + report["warnings"], [])
                    self.assert_example_budget(report)
                    for field, _, used, limit, unit in listing:
                        actual = report["fields"][field.lower()]
                        self.assertEqual((int(used), int(limit)), (actual["used"], actual["limit"]))
                        self.assertEqual(unit, "bytes" if field == "Keywords" else "characters")

    def test_keyword_audit(self):
        example = EXAMPLES.read_text(encoding="utf-8")
        rows = re.findall(r"^\| (?:Name|Subtitle|Keywords) \| \x60([^\x60]+)\x60 \| \x60([^\x60]+)\x60 \|$", example, re.MULTILINE)
        self.assertEqual(len(rows), 3)
        before, after = [check(*values) for values in zip(*rows)]
        sizes = [report["fields"]["keywords"]["used"] for report in (before, after)]
        self.assertIn(f"| UTF-8 bytes | {sizes[0]} | {sizes[1]} |", example)
        self.assertEqual(before["errors"], [])
        warnings = " ".join(before["warnings"])
        for issue in ("spaces", "knitting", "counter", "row / rows"):
            self.assertIn(issue, warnings)
        self.assertEqual(after["errors"] + after["warnings"], [])
        self.assert_example_budget(after)

    def test_measured_search_example(self):
        readme = README.read_text(encoding="utf-8")
        examples = EXAMPLES.read_text(encoding="utf-8")
        phrases = re.findall(r"^- Search: “([^”]+)” \(\d{4}-\d\d-\d\dT[\d:.]+Z\)", examples, re.MULTILINE)
        workflow = (SKILL / "references/asocelot.md").read_text(encoding="utf-8")
        seed = json.loads(re.search(r"`{3}json\n(.*?)\n`{3}", workflow, re.DOTALL).group(1))["terms"]
        self.assertEqual(phrases[:5], seed)
        self.assertEqual(len(set(phrases)), len(phrases))
        self.assertEqual(len(phrases), 12)
        offline, live = readme.split("## Check live search results")
        name, subtitle, initial = re.findall(
            r"^\| (?:Name|Subtitle|Keywords) \| \x60([^\x60]+)\x60 \|", readme, re.MULTILINE
        )
        prompts = re.findall(r"^\s*([/$]aso .+)$", offline, re.MULTILINE)
        self.assertEqual(len(prompts), 2)
        self.assertTrue(all(p.startswith("/aso ") for p in prompts))
        self.assertNotIn("work offline", prompts[0].lower())
        self.assertIn("work offline", prompts[1].lower())
        self.assertTrue(all("ASOcelot" not in p for p in prompts))
        self.assertTrue({"knit", "tally", "tracker", "amigurumi"}.issubset(initial.split(",")))
        self.assertNotIn("pattern", initial.split(","))
        keywords = re.search(r"^\x60{3}text\n([a-z,]+)\n\x60{3}$", live, re.MULTILINE).group(1)
        report = check(name, subtitle, keywords, phrases)
        self.assertEqual(report["errors"] + report["warnings"], [])
        self.assert_example_budget(report)
        self.assertIn(f'**{report["fields"]["keywords"]["used"]}-byte keyword field**', live)
        self.assertTrue(all(not row["missing_words"] for row in report["phrase_checks"]))
        self.assertIn(f"--keywords '{keywords}'", live)
        self.assertIn(f"| `{keywords}` |", examples)
        self.assertIn(f"--keywords '{keywords}'", INSTRUCTIONS.read_text(encoding="utf-8"))
        used = set()
        for index, phrase in enumerate(phrases, start=1):
            self.assertIn(f"“{phrase}”", live)
            row = next(line for line in examples.splitlines() if line.startswith(f"| \x60{phrase}\x60 |"))
            added = set(re.findall(r"\x60([^\x60]+)\x60", row.split("|")[2]))
            missing = check(name, subtitle, phrases=[phrase])["phrase_checks"][0]["missing_words"]
            self.assertEqual(added, set(missing) - used)
            used.update(added)
            if index == len(seed):
                first_pass = check(keywords=",".join(sorted(used)))["fields"]["keywords"]
                self.assertEqual(first_pass["used"], 41)
                self.assertEqual(first_pass["budget_status"], "expand")
        self.assertEqual(len(used), 14)
        self.assertEqual(used, set(keywords.split(",")))

    def test_setup_links_identify_their_placement(self):
        placements = [
            (README, "github", "readme"),
            (INSTRUCTIONS, "aso_skill", "skill_reply"),
            (SKILL / "references/asocelot.md", "aso_skill", "mcp_setup"),
        ]
        for document, source, placement in placements:
            with self.subTest(document=document):
                links = re.findall(r"\]\((https://asocelot\.com/[^)]+)\)", document.read_text(encoding="utf-8"))
                self.assertTrue(links)
                for link in links:
                    url = urlsplit(link)
                    self.assertEqual(url.path, "/mcp")
                    self.assertEqual(parse_qs(url.query), {
                        "utm_source": [source], "utm_medium": ["referral"],
                        "utm_campaign": ["aso_skill"], "utm_content": [placement],
                    })

    def test_app_store_campaign(self):
        readme = README.read_text(encoding="utf-8")
        link, = re.findall(r"\]\((https://apps\.apple\.com/[^)]+)\)", readme)
        url = urlsplit(link)
        self.assertEqual(url.path, "/app/apple-store/id6827191780")
        self.assertEqual(parse_qs(url.query), {
            "pt": ["120500132"], "ct": ["aso_skill_readme"], "mt": ["8"],
        })

    def test_checker_commands(self):
        for document in (README, INSTRUCTIONS):
            with self.subTest(document=document):
                content = document.read_text(encoding="utf-8").replace("\\\n", "")
                commands = re.findall(r"^python3 .*check_metadata\.py .*$", content, re.MULTILINE)
                self.assertEqual(len(commands), 1)
                _, script, *args = shlex.split(commands[0])
                self.assertEqual((document.parent / script).resolve(), SCRIPT)
                result = subprocess.run(
                    [sys.executable, "-B", str(SCRIPT), *args],
                    capture_output=True, text=True, encoding="utf-8",
                )
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                report = json.loads(result.stdout)
                self.assertEqual(report["warnings"], [])
                self.assert_example_budget(report)

    def test_local_links(self):
        for document in [README, EXAMPLES, INSTRUCTIONS, SKILL / "references/asocelot.md"]:
            for link in re.findall(r"\]\(([^)]+)\)", document.read_text(encoding="utf-8")):
                if link.startswith("https://"):
                    continue
                with self.subTest(document=document, link=link):
                    name, _, fragment = link.partition("#")
                    target = (document.parent / name).resolve() if name else document
                    self.assertTrue(target.is_relative_to(ROOT) and target.exists())
                    if fragment:
                        headings = re.findall(r"^#+ (.+)$", target.read_text(encoding="utf-8"), re.MULTILINE)
                        self.assertIn(fragment, [h.lower().replace(" ", "-") for h in headings])

    def test_installed_skill_includes_the_repository_license(self):
        self.assertEqual((SKILL / "LICENSE").read_bytes(), (ROOT / "LICENSE").read_bytes())

    def test_artwork(self):
        for asset in [ROOT / "docs/cover.svg", SKILL / "assets/aso.svg"]:
            root = ET.parse(asset).getroot()
            self.assertEqual(root.tag, "{http://www.w3.org/2000/svg}svg")
            self.assertIn("viewBox", root.attrib)
