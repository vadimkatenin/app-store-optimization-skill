#!/usr/bin/env python3
"""Check literal Apple App Store metadata locally using only the standard library."""

import argparse
import json
import re
import sys
import unicodedata
from collections import Counter


def nfc(text):
    return unicodedata.normalize("NFC", text)


def words(text):
    """Compare whole words while preserving accents and internal apostrophes."""
    text = nfc(text).casefold().replace("’", "'")
    return re.findall(r"[^\W_]+(?:'[^\W_]+)*", text)


def regular_plural(word):
    """Suggest a common English spelling only when both forms occur."""
    if word == "quiz":
        return "quizzes"
    if re.search(r"[^aeiou]y$", word):
        return word[:-1] + "ies"
    if word.endswith(("s", "x", "z", "ch", "sh")):
        return word + "es"
    return word + "s"


def english_keyword_warnings(keywords, visible):
    """Flag likely waste in English keywords without rewriting the user's text."""
    warnings = []
    vocabulary = keywords | visible
    pairs = []
    for word in sorted(vocabulary):
        if not word.isascii() or not word.isalpha() or len(word) < 3:
            continue
        plural = regular_plural(word)
        if plural == "news":
            continue
        if plural in vocabulary and (word in keywords or plural in keywords):
            pairs.append(f"{word} / {plural}")
    if pairs:
        warnings.append("Possible singular/plural duplicates: " + ", ".join(pairs))

    generic = keywords & {"app", "apps", "game", "games", "the", "to", "and", "for"}
    if generic:
        warnings.append("Review generic words and filler: " + ", ".join(sorted(generic)))
    promotional = keywords & {"free", "best"}
    if promotional:
        warnings.append("Review possible price or promotional claims: " + ", ".join(sorted(promotional)))
    return warnings


def allows_embedded_match(token):
    """Allow literal matches inside words written in Han, kana or Hangul."""
    prefixes = (
        "CJK UNIFIED IDEOGRAPH", "CJK COMPATIBILITY IDEOGRAPH",
        "HIRAGANA", "KATAKANA", "HALFWIDTH KATAKANA",
        "HANGUL", "HALFWIDTH HANGUL",
    )
    return all(unicodedata.name(ch, "").startswith(prefixes) for ch in token)


def check_phrase(phrase, vocabulary):
    unmatched = set(words(phrase)) - vocabulary
    embedded = {
        token for token in unmatched
        if allows_embedded_match(token) and any(token in word for word in vocabulary)
    }
    result = {"phrase": phrase, "missing_words": sorted(unmatched - embedded)}
    if embedded:
        result["embedded_words"] = sorted(embedded)
    return result


def check(name=None, subtitle=None, keywords=None, phrases=(), locale="en"):
    """Report budgets and possible editorial issues for only the supplied fields."""
    fields = {}
    errors = []
    warnings = []
    all_words = set()

    for field, value in (("name", name), ("subtitle", subtitle), ("keywords", keywords)):
        if value is None:
            continue
        if len(value.splitlines()) > 1 or any(ch in value for ch in "\n\r\t"):
            errors.append(f"{field} must be one line without tabs")
        if value != value.strip():
            warnings.append(f"{field} contains leading or trailing whitespace")

        if field == "keywords":
            # Count exactly what would be pasted, including separators and combining marks.
            used, maximum, unit = len(value.encode("utf-8")), 100, "UTF-8 bytes"
            entries = value.split(",")
            if not all(entry.strip() for entry in entries):
                errors.append("Remove empty keyword entries")
            if any(entry.strip() != entry for entry in entries):
                warnings.append("Remove spaces around keyword separators")
            if any(separator in value for separator in ("，", "、", "،", "；", ";")):
                warnings.append("Use ASCII commas between keywords")
            short = [entry.strip() for entry in entries if 0 < len(nfc(entry.strip())) < 3]
            if short:
                warnings.append("Check entries shorter than three characters: " + ", ".join(short))
            counts = Counter(words(value))
            duplicates = sorted(word for word, count in counts.items() if count > 1)
            overlap = sorted(all_words.intersection(counts))
            if duplicates:
                warnings.append("Repeated keyword words: " + ", ".join(duplicates))
            if overlap:
                warnings.append("Also in the name or subtitle: " + ", ".join(overlap))
            if locale.lower().replace("_", "-").split("-")[0] == "en":
                warnings.extend(english_keyword_warnings(set(counts), all_words))
        else:
            used, maximum, unit = len(nfc(value)), 30, "NFC code points"
            if field == "name" and len(nfc(value.strip())) < 2:
                errors.append("Name must have at least two characters")
            if any(unicodedata.category(ch) in {"Mn", "Me", "Cf", "So", "Sk"} for ch in nfc(value)):
                warnings.append(f"Verify the {field} character count in App Store Connect")

        fields[field] = {"value": value, "used": used, "limit": maximum, "unit": unit}
        if used > maximum:
            errors.append(f"{field} exceeds the limit by {used - maximum} {unit}")
        all_words.update(words(value))

    report = {"fields": fields, "errors": errors, "warnings": warnings}
    if phrases:
        report["phrase_checks"] = [check_phrase(phrase, all_words) for phrase in phrases]
        report["scope"] = (
            "Literal matches only. Embedded Han, kana and Hangul matches need editorial review. "
            "Indexing and rank are unknown."
        )
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--name")
    parser.add_argument("--subtitle")
    parser.add_argument("--keywords", help="Exact comma-separated keyword field")
    parser.add_argument("--locale", default="en", help="Metadata locale, e.g. en-US or ja. English advice defaults on.")
    parser.add_argument("--phrase", action="append", default=[], help="Repeat for each target query")
    args = parser.parse_args()
    if args.name is None and args.subtitle is None and args.keywords is None:
        parser.error("Supply at least one of --name, --subtitle or --keywords")
    report = check(args.name, args.subtitle, args.keywords, args.phrase, locale=args.locale)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if report["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
