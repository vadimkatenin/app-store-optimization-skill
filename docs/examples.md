# One app, three App Store listings

[Back to the setup guide](../README.md) · [Run the local checker](../README.md#check-a-draft-locally)

Stitchlog is a fictional app for knitters and crocheters. A tap counts a row or stitch. The app tracks pattern repeats and saves each project's progress. There are no lessons, downloadable patterns or yarn sales.

These examples use the same iPhone feature set. Each market gets its own search hypothesis. Replace `/aso` with `$aso` to use a prompt in Codex.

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
| Keywords | `knitting,rows,counter,crochet, patterns,tracking` | `crochet,stitch,pattern,tally,rounds` |
| UTF-8 bytes | 48 | 35 |

The checker flags the repeated words `knitting` and `counter`, plus the space before `patterns`. We can also drop the plural `rows` because the subtitle already uses `row`. Removing `tracking` is a judgment call. If “knitting project tracking” already brings relevant traffic, keep it and compare performance after release.

The [main example](../README.md#example-result) shows how the draft changes when the name and subtitle are editable too.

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

**First query to check** — `編み物カウンター`. The name focuses on the counter. The keyword field separates crochet and knitting. Its 13 Japanese characters take 39 bytes, plus two commas. A space-based word check can miss useful matches inside Japanese compound words.

## What to verify next

For each storefront, look at the leading results for the primary phrase. If most are pattern catalogs or tutorials, try a more specific counting query. For an existing listing, save a dated baseline and recheck the same queries on the same platform after release. Search positions alone cannot establish which edit caused a change.
