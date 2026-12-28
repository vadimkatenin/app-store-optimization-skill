"""Keep the published examples and the installed skill in sync."""

import json
from pathlib import Path
import re
import shlex
import subprocess
import sys
import unittest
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
    def test_localized_budgets(self):
        pattern = r"^\| (Name|Subtitle|Keywords) \| \x60([^\x60]+)\x60 \| (\d+) / (\d+) (characters|bytes) \|$"
        for document, count in [(README, 1), (EXAMPLES, 2)]:
            rows = re.findall(pattern, document.read_text(encoding="utf-8"), re.MULTILINE)
            self.assertEqual(len(rows), 3 * count, document)
            for start in range(0, len(rows), 3):
                listing = rows[start:start + 3]
                with self.subTest(name=listing[0][1]):
                    self.assertEqual([row[0] for row in listing], ["Name", "Subtitle", "Keywords"])
                    report = check(*(row[1] for row in listing))
                    self.assertEqual(report["errors"] + report["warnings"], [])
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
        self.assertEqual(len(before["warnings"]), 2)
        self.assertEqual(after["errors"] + after["warnings"], [])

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
                self.assertEqual(json.loads(result.stdout)["warnings"], [])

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

    def test_artwork(self):
        for asset in [ROOT / "docs/cover.svg", SKILL / "assets/aso.svg"]:
            root = ET.parse(asset).getroot()
            self.assertEqual(root.tag, "{http://www.w3.org/2000/svg}svg")
            self.assertIn("viewBox", root.attrib)
