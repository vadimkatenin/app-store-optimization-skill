# One app, three App Store listings

[Back to the setup guide](../README.md) · [Run the local checker](../README.md#check-a-draft-locally)

Stitchlog is a fictional app for knitters and crocheters. A tap counts a row, round or stitch. The app tracks pattern repeats and saves each project's progress. There are no lessons, downloadable patterns or yarn sales.

These examples use the same iPhone feature set. The US example uses live search data. The French and Japanese examples are unmeasured hypotheses. Replace `/aso` with `$aso` to use a prompt in Codex.

Budget each locale separately. Aim for **95–100 UTF-8 bytes** including commas. Below 90, research another set of relevant phrases. At 90–94, see if another useful term fits. If the final draft falls short of 95, explain the gap. For example, a 93-byte Japanese field has seven bytes free. A comma and a three-character kana word need ten. Keep the word intact and save it for a future test.

## United States · English · en-US

```text
/aso Audit this US iPhone listing for a knitting and crochet counter that tracks pattern repeats across projects. Keep the name and subtitle. Check public searches with ASOcelot, reclaim duplicate words and explain which searches each addition covers.
Name — Stitchlog
Subtitle — Knitting row counter
Keywords — knitting,rows,counter,crochet, patterns,tracking
```

| Field | Current listing | Suggested listing |
| --- | --- | --- |
| Name | `Stitchlog` | `Stitchlog` |
| Subtitle | `Knitting row counter` | `Knitting row counter` |
| Keywords | `knitting,rows,counter,crochet, patterns,tracking` | `knit,crochet,stitch,pattern,tracker,round,progress,tally,wip,granny,square,amigurumi,loom,cable` |
| UTF-8 bytes | 48 | 95 |

With `--locale en-US`, the checker flags `knitting` and `counter` in both fields, the `row` / `rows` pair and the space before `patterns`. The new field keeps `knit` because the [search sample](#us-search-evidence) includes that exact form. Removing `tracking` is a judgment call. If “knitting project tracking” already brings relevant traffic, keep it and compare performance after release.

The [offline draft](../README.md#example-result) starts with editable visible fields. The [follow-up](../README.md#check-live-search-results) shows how the search results informed the keyword choices.

## Canada · French · fr-CA

```text
/aso Stitchlog counts knitting rows, crochet stitches and pattern repeats across projects. Draft Canadian French metadata for the Canadian iPhone storefront. Keep the brand. Explain the tradeoff between a row counter and a project tracker. Work offline.
```

| Field | Suggested text | Budget used |
| --- | --- | ---: |
| Name | `Stitchlog – Compteur de rangs` | 29 / 30 characters |
| Subtitle | `Suivez vos projets de tricot` | 28 / 30 characters |
| Keywords | `crochet,mailles,tours,répétitions,ouvrage,motif,progression,amigurumi,torsades,dentelle,carrés` | 97 / 100 bytes |

**First query to check** — `compteur de rangs tricot`. The visible fields already supply those words. The first five keywords used 43 bytes. A second pass added `motif` for pattern repeats, `progression` for resuming an unfinished piece and techniques like `torsades` and `dentelle` where knitters count rows. Try `compteur de tours crochet` and `compteur de mailles amigurumi` before targeting broader searches for designs.

The three accented letters in `répétitions` and `carrés` each use two bytes. The 84 letters and ten commas total 97 bytes.

## Japan · Japanese · ja

```text
/aso Stitchlog counts knitting rows, crochet stitches and pattern repeats across projects. Localize it for the Japanese iPhone storefront. Explain the choices in English. Keep the brand and show the exact UTF-8 budget. Work offline.
```

| Field | Suggested text | Budget used |
| --- | --- | ---: |
| Name | `Stitchlog 編み物カウンター` | 18 / 30 characters |
| Subtitle | `作品ごとに段数と模様の繰り返しを記録` | 18 / 30 characters |
| Keywords | `かぎ針編み,棒針編み,目数管理,あみぐるみ,輪編み,進捗管理,モチーフ編み` | 99 / 100 bytes |

**First query to check** — `編み物カウンター`. The first three entries used 41 bytes. The next pass considered crocheted toys (`あみぐるみ`), working in the round (`輪編み`), tracking progress (`進捗管理`) and counting repeated motifs (`モチーフ編み`). Try `あみぐるみ 段数 カウンター` to see whether people are looking for a counting tool or instructions.

The 31 Japanese characters use 93 bytes and six commas bring the total to 99. Try `--locale ja --phrase 'かぎ針' --phrase '段数'`. The checker finds `かぎ針` in `かぎ針編み` and `段数` in `作品ごとに段数と模様の繰り返しを記録`. Both appear under `embedded_words`. Check the meaning of each match before adding any separate keywords.

## What to verify next

For each storefront, look at the leading results for the primary phrase. If most are pattern catalogs or tutorials, try a more specific counting query. For an existing listing, save a dated baseline and recheck the same queries on the same platform after release. Search positions alone cannot establish which edit caused a change.

## US search evidence

The [offline draft](../README.md#example-result) left a question open. Should a row counter target people looking for a pattern tracker? The first five queries in the [follow-up prompt](../README.md#check-live-search-results) supported 41 bytes. A second pass identified seven more searches that fit how people count stitches, work through repeats and resume projects. Stitchlog is fictional, so the US iPhone searches used no target app ID.

### What the titles suggest

- **Progress tracking.** In the top ten for `knitting pattern tracker`, [Knit With Me: Project Tracker](https://apps.apple.com/us/app/id6443686048) and [Knitting Row Counter & Tracker](https://apps.apple.com/us/app/id6738736847) connect tracking to projects and counting. [InterTwined - Pattern Tracker](https://apps.apple.com/us/app/id6762224069) uses the phrase *Pattern Tracker* itself. These titles support testing `pattern` and `tracker` for an app that remembers repeats. They don’t establish what every searcher wants.
- **A shorter spelling.** Four of the first ten titles for `knitting row counter` use the standalone word `knit`, including *Easy Knit Row Counter* and *Knit Row Counter*. The name already uses `knitting`. Testing the shorter form costs five extra bytes including the comma.
- **A different word for counting.** The first two results for `crochet stitch tally` were [StitchTally: Row Counter](https://apps.apple.com/us/app/id6738016114) and [RowTally: Knit & Crochet](https://apps.apple.com/us/app/id6761712226). That makes `tally` worth testing alongside the visible `counter`.
- **Mixed intent.** The results for `crochet granny square tracker` included both [Granny Square Designer](https://apps.apple.com/us/app/id6752715938) and [Row & Loop: Crochet Counter](https://apps.apple.com/us/app/id6821441177). Stitchlog can count the rounds of a square. Leave design tools out of the listing.

### How the terms fit

Each row shows the words still needed after the name, subtitle and earlier rows. The row-counter phrase comes from the name in the README and from the subtitle in the audit.

| Measured phrase | Added to Keywords |
| --- | --- |
| `knitting row counter` | Already in the visible fields |
| `knit row counter` | `knit` |
| `crochet stitch counter` | `crochet`, `stitch` |
| `knitting pattern tracker` | `pattern`, `tracker` |
| `crochet round counter` | `round` |
| `knitting progress tracker` | `progress` |
| `crochet stitch tally` | `tally` |
| `knitting wip tracker` | `wip` |
| `crochet granny square tracker` | `granny`, `square` |
| `amigurumi crochet counter` | `amigurumi` |
| `loom knitting row counter` | `loom` |
| `cable knitting row counter` | `cable` |

These 12 searches account for all 14 keywords. ASOcelot checked the exact fields for both the README draft and the audit above. The effect on rankings has not been measured. Difficulty is ASOcelot’s estimate on a 0–100 scale. Result counts describe the returned set. Search frequency is unknown.

**Dated evidence · United States · iPhone**

- Search: “knitting row counter” (2026-12-30T18:03:01.826Z) — difficulty 59, results 192 · iTunes Search | Apple Ads popularity unavailable
- Search: “knit row counter” (2026-12-30T18:03:05.022Z) — difficulty 55, results 191 · iTunes Search | Apple Ads popularity unavailable
- Search: “crochet stitch counter” (2026-12-30T18:03:12.078Z) — difficulty 59, results 193 · iTunes Search | Apple Ads popularity unavailable
- Search: “knitting pattern tracker” (2026-12-30T18:03:12.159Z) — difficulty 61, results 191 · iTunes Search | Apple Ads popularity unavailable
- Search: “crochet round counter” (2026-12-30T18:03:15.539Z) — difficulty 62, results 191 · iTunes Search | Apple Ads popularity unavailable
- Search: “knitting progress tracker” (2026-12-31T07:35:50.142Z) — difficulty 66, results 187 · iTunes Search | Apple Ads popularity unavailable
- Search: “crochet stitch tally” (2026-12-31T07:35:57.629Z) — difficulty 58, results 196 · iTunes Search | Apple Ads popularity unavailable
- Search: “knitting wip tracker” (2026-12-31T07:36:01.464Z) — difficulty 66, results 190 · iTunes Search | Apple Ads popularity unavailable
- Search: “crochet granny square tracker” (2026-12-31T07:36:29.736Z) — difficulty 56, results 192 · iTunes Search | Apple Ads popularity unavailable
- Search: “amigurumi crochet counter” (2026-12-31T07:36:33.647Z) — difficulty 47, results 198 · iTunes Search | Apple Ads popularity unavailable
- Search: “loom knitting row counter” (2026-12-31T07:36:36.996Z) — difficulty 59, results 186 · iTunes Search | Apple Ads popularity unavailable
- Search: “cable knitting row counter” (2026-12-31T07:36:40.872Z) — difficulty 61, results 195 · iTunes Search | Apple Ads popularity unavailable
