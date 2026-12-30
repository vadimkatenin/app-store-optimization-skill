# One app, three App Store listings

[Back to the setup guide](../README.md) · [Run the local checker](../README.md#check-a-draft-locally)

Stitchlog is a fictional app for knitters and crocheters. A tap counts a row, round or stitch. The app tracks pattern repeats and saves each project's progress. There are no lessons, downloadable patterns or yarn sales.

These examples use the same iPhone feature set. The US example uses live search data. The French and Japanese examples are unmeasured hypotheses. Replace `/aso` with `$aso` to use a prompt in Codex.

## United States · English · en-US

```text
/aso Audit this US iPhone listing for a knitting and crochet counter. Keep the name and subtitle. Which keyword bytes could I reclaim? Suggest a cleaner field and tell me which searches to test.
Name — Stitchlog
Subtitle — Knitting row counter
Keywords — knitting,rows,counter,crochet, patterns,tracking
```

| Field | Current listing | Suggested listing |
| --- | --- | --- |
| Name | `Stitchlog` | `Stitchlog` |
| Subtitle | `Knitting row counter` | `Knitting row counter` |
| Keywords | `knitting,rows,counter,crochet, patterns,tracking` | `knit,crochet,stitch,pattern,tracker,round` |
| UTF-8 bytes | 48 | 41 |

With `--locale en-US`, the checker flags `knitting` and `counter` in both fields, the `row` / `rows` pair and the space before `patterns`. The new field keeps `knit` because the [search sample](#us-search-evidence) includes that exact form. Removing `tracking` is a judgment call. If “knitting project tracking” already brings relevant traffic, keep it and compare performance after release.

The [offline draft](../README.md#example-result) starts with editable visible fields. The [follow-up](../README.md#check-live-search-results) shows how the search results informed the keyword choices.

## Canada · French · fr-CA

```text
/aso Stitchlog counts knitting rows, crochet stitches and pattern repeats across projects. Draft Canadian French metadata for the Canadian iPhone storefront. Keep the brand. Explain the tradeoff between a row counter and a project tracker.
```

| Field | Suggested text | Budget used |
| --- | --- | ---: |
| Name | `Stitchlog – Compteur de rangs` | 29 / 30 characters |
| Subtitle | `Suivez vos projets de tricot` | 28 / 30 characters |
| Keywords | `crochet,mailles,tours,répétitions,ouvrage` | 43 / 100 bytes |

**First query to check** — `compteur de rangs tricot`. Counting rows is the most specific action. The subtitle tells someone juggling two projects why they might choose this counter. The two accented letters in `répétitions` each use two UTF-8 bytes.

## Japan · Japanese · ja

```text
/aso Stitchlog counts knitting rows, crochet stitches and pattern repeats across projects. Localize it for the Japanese iPhone storefront. Explain the choices in English. Keep the brand and show the exact UTF-8 budget.
```

| Field | Suggested text | Budget used |
| --- | --- | ---: |
| Name | `Stitchlog 編み物カウンター` | 18 / 30 characters |
| Subtitle | `作品ごとに段数と模様の繰り返しを記録` | 18 / 30 characters |
| Keywords | `かぎ針編み,棒針編み,目数管理` | 41 / 100 bytes |

**First query to check** — `編み物カウンター`. The name focuses on the counter. The keyword field separates crochet and knitting. Its 13 Japanese characters take 39 bytes, plus two commas. Try `--locale ja --phrase 'かぎ針' --phrase '段数'`. The checker finds `かぎ針` in `かぎ針編み` and `段数` in `作品ごとに段数と模様の繰り返しを記録`. Both appear under `embedded_words`. Check the meaning of each match before adding any separate keywords.

## What to verify next

For each storefront, look at the leading results for the primary phrase. If most are pattern catalogs or tutorials, try a more specific counting query. For an existing listing, save a dated baseline and recheck the same queries on the same platform after release. Search positions alone cannot establish which edit caused a change.

## US search evidence

The [offline draft](../README.md#example-result) left a question open. Should a row counter target people looking for a pattern tracker? We checked the five public queries from the [follow-up prompt](../README.md#check-live-search-results) in the US iPhone store. Stitchlog is fictional, so the search used no target app ID.

### What the titles suggest

- **Progress tracking.** In the top ten for `knitting pattern tracker`, [Knit With Me: Project Tracker](https://apps.apple.com/us/app/id6443686048) and [Knitting Row Counter & Tracker](https://apps.apple.com/us/app/id6738736847) connect tracking to projects and counting. [InterTwined - Pattern Tracker](https://apps.apple.com/us/app/id6762224069) uses the phrase *Pattern Tracker* itself. These titles support testing `pattern` and `tracker` for an app that remembers repeats. They don’t establish what every searcher wants.
- **A shorter spelling.** Four of the first ten titles for `knitting row counter` use the standalone word `knit`, including *Easy Knit Row Counter* and *Knit Row Counter*. The name already uses `knitting`. Testing the shorter form costs five extra bytes including the comma.
- **A useful boundary.** Stitchlog counts stitches and rounds. A user looking for downloadable patterns would leave empty-handed. Keep the visible promise focused on counting and test the more ambiguous terms in Keywords.

### How the terms fit

Each row shows the words still needed after the name, subtitle and earlier rows. The row-counter phrase comes from the name in the README and from the subtitle in the audit.

| Measured phrase | Added to Keywords |
| --- | --- |
| `knitting row counter` | Already in the visible fields |
| `knit row counter` | `knit` |
| `crochet stitch counter` | `crochet`, `stitch` |
| `knitting pattern tracker` | `pattern`, `tracker` |
| `crochet round counter` | `round` |

ASOcelot checked the exact fields against this sample. The effect on rankings has not been measured. Difficulty is ASOcelot’s estimate on a 0–100 scale. Result counts describe the returned set. Search frequency is unknown.

**Dated evidence · United States · iPhone**

- Search: “knitting row counter” (2026-12-30T18:03:01.826Z) — difficulty 59, results 192 · iTunes Search | Apple Ads popularity unavailable
- Search: “knit row counter” (2026-12-30T18:03:05.022Z) — difficulty 55, results 191 · iTunes Search | Apple Ads popularity unavailable
- Search: “crochet stitch counter” (2026-12-30T18:03:12.078Z) — difficulty 59, results 193 · iTunes Search | Apple Ads popularity unavailable
- Search: “knitting pattern tracker” (2026-12-30T18:03:12.159Z) — difficulty 61, results 191 · iTunes Search | Apple Ads popularity unavailable
- Search: “crochet round counter” (2026-12-30T18:03:15.539Z) — difficulty 62, results 191 · iTunes Search | Apple Ads popularity unavailable
