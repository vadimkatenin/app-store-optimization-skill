# ![App Store Optimization for Claude Code and Codex](docs/cover.svg)

**Turn your app’s source code into a localized App Store listing.**

Run `/aso` in Claude Code or `$aso` in Codex. The skill reads your iPhone, iPad or Mac project, checks which features ship and drafts a name, subtitle and keyword field. It shows which features support each search term and how many bytes the keywords use.

Start offline with a project, a listing or a short brief. On Mac, [check live search results](#check-live-search-results) for free with ASOcelot. Public searches need no API key. The skill labels unmeasured ideas as hypotheses and leaves missing metrics unavailable.

[Install](#install) · [Try it](#try-it) · [Examples in three markets](docs/examples.md) · [Local checker](#check-a-draft-locally) · [Skill source](skills/aso/SKILL.md)

## Install

With access to this repository, run the [Skills CLI](https://github.com/vercel-labs/skills) from your project using Node.js and npm. You can also install from a local checkout below.

```sh
npx skills add vadimkatenin/app-store-optimization-skill --skill aso -a claude-code codex --copy
```

Keep one agent name to install for just that client, or add `-g` for all projects. Start a new session after installation.

<details>
<summary>Install manually or from a local checkout</summary>

Copy the entire [skills/aso](skills/aso) directory into the appropriate location. Review any existing `aso` folder before replacing it.

| Client | Current project | All projects |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/aso/` | `~/.claude/skills/aso/` |
| [Codex](https://developers.openai.com/codex/skills/) | `.agents/skills/aso/` | `~/.agents/skills/aso/` |

The installed directory should contain `SKILL.md`, `LICENSE`, `agents/`, `assets/`, `references/` and `scripts/`. The metadata checker uses Python 3.9+ with the standard library. Drafting still works without it.

If you have a local checkout, you can also replace the repository name in the install command with the path to that checkout. With `--copy`, run the command again to pick up changes.

</details>

## Try it

### Step 1 · Draft from your project

Open your app repository and try the first prompt. No ASOcelot setup is required. Every example below starts with `/aso` for Claude Code. In Codex, replace that prefix with `$aso`.

```text
/aso Inspect this project's release features. Draft a US iPhone listing in English. Keep the brand, show which files support each claim and flag anything you couldn't verify.
```

**No project handy?** Try this offline brief in an empty folder.

```text
/aso Stitchlog counts knitting rows, crochet rounds and stitches. It tracks pattern repeats across projects. It has no pattern library. Draft a US iPhone listing in English. Explain which searches fit and what you'd leave out. Work offline.
```

### Example result

Here’s one offline draft for the fictional Stitchlog app. Treat the keywords as **unverified search hypotheses**.

| Field | Suggested text | Budget used |
| --- | --- | ---: |
| Name | `Stitchlog Knitting Row Counter` | 30 / 30 characters |
| Subtitle | `Track repeats across projects` | 29 / 30 characters |
| Keywords | `crochet,stitch,round,knit,tally,tracker,amigurumi` | 49 / 100 bytes |

The name describes the main action. The subtitle tells knitters they can switch between projects. Try `knit` for “knit row counter”, `tally` for counting stitches and `tracker` for project progress. The name already supplies `counter`.

`amigurumi` is a narrower bet. People crocheting toys count rounds, but some may want toy designs. We also held back `pattern` until we could check whether people searching for a pattern tracker expect a library.

[See a US listing audit and drafts for Canada and Japan](docs/examples.md).

## Check live search results

### Step 2 · Test the assumption with ASOcelot on Mac

I’m Vadim Katenin, the developer of both this skill and [ASOcelot for Mac](https://asocelot.com/mcp?utm_source=github&utm_medium=referral&utm_campaign=aso_skill&utm_content=readme). This step is optional. You can compare public results before launch. To check a published app’s position, supply its numeric App Store ID.

1. Install [ASOcelot from the Mac App Store](https://apps.apple.com/app/apple-store/id6827191780?pt=120500132&ct=aso_skill_readme&mt=8).
2. In **Settings → Automation**, enable MCP reads and copy the setup for your client.
3. Reconnect the client. In the same Stitchlog conversation, try this follow-up.

```text
/aso Use ASOcelot to check “knitting row counter”, “knit row counter”, “crochet stitch counter”, “knitting pattern tracker” and “crochet round counter” in the US iPhone store. Do the leading results suggest a library or a counting tool? Revisit the keyword field, cite the dates and keep the workspace read-only.
```

**What changed after looking at the results?** In the [US iPhone sample](docs/examples.md#us-search-evidence), the top ten for `knitting pattern tracker` included both *Knit With Me: Project Tracker* and *Knitting Row Counter & Tracker*. That gives us a reason to try `pattern` and `tracker` together. Stitchlog tracks progress through repeats. We’d still leave out `download` because the app offers no designs to download.

Several row counters also used the shorter spelling `knit` in their titles. We kept `knit` and `tracker`, added `pattern` and set aside `tally` and `amigurumi` because neither appeared in the five queries we checked. Both remain candidates for a separate test. Keeping the name and subtitle, we’d try this **41-byte keyword field**.

```text
knit,crochet,stitch,pattern,tracker,round
```

The results suggest how people might use these words. Search frequency and the effect on rankings remain unknown.

**Free** — Public keyword checks, live search results and MCP workspace reads. Public searches need no Apple Ads or App Store Connect key.

**Pro** — Apple Ads popularity lookups through MCP require Pro, a running ASOcelot app and a connected Apple Ads account. Apple only reports some terms. Competitor scans and workspace changes also require Pro. Changes need a separate opt-in.

See the [MCP workflow](skills/aso/references/asocelot.md) for tool selection and handling missing data.

## Check a draft locally

From the root of this repository, run

```sh
python3 skills/aso/scripts/check_metadata.py \
  --locale en-US \
  --name 'Stitchlog Knitting Row Counter' \
  --subtitle 'Track repeats across projects' \
  --keywords 'knit,crochet,stitch,pattern,tracker,round' \
  --phrase 'knit row counter' \
  --phrase 'crochet stitch counter' \
  --phrase 'knitting tutorials'
```

The [checker](skills/aso/scripts/check_metadata.py) prints JSON with field lengths, repeated words, formatting warnings and words missing from each phrase. Supply a single field for a partial check. An error returns exit code 1. A warning alone returns 0.

Pass the listing’s locale with `--locale` (default `en`). English checks flag likely regular plurals, filler and promotional terms for review. For example, `free` might describe a price or be part of a meaningful phrase like “gluten free”. The checker never removes words.

For every locale, the checker reports Han, kana, Hangul and Thai substrings inside a single word as `embedded_words`. For example, it finds Korean `지출` within `지출관리` and Thai `นับแถว` within `นับแถวถักไหมพรม`. Check the meaning in context. English `knit` still matches only as a whole word.

The keyword budget counts the raw UTF-8 bytes, including separators. Name and subtitle counts use NFC-normalized Unicode code points. Verify emoji and complex scripts in App Store Connect. Literal word matching cannot predict indexing, ranking or downloads.

[Apple’s name and subtitle limits](https://developer.apple.com/help/app-store-connect/reference/app-information/app-information/) · [Keyword field reference](https://developer.apple.com/help/app-store-connect/reference/app-information/platform-version-information/) · [App Store search guidance](https://developer.apple.com/app-store/search/) · [Apple’s metadata guidelines](https://developer.apple.com/app-store/review/guidelines/#accurate-metadata)

## Privacy and permissions

The checker runs locally without network requests or telemetry. Your coding assistant handles the project context under its own settings. In offline mode the skill needs no external ASO service. Live lookups send the selected search terms and market to Apple through ASOcelot.

The ASOcelot setup links use fixed UTM tags to distinguish the README, skill replies and setup guide. The Mac App Store link uses Apple’s `aso_skill_readme` campaign. These labels contain no user IDs, project data or search terms.

Drafts stay in the conversation by default. Installing this skill leaves MCP configuration, tracking settings and App Store Connect untouched.

## Development

Both clients use the same [skill folder](skills/aso). Run the offline tests from the repository root.

```sh
python3 -B -m unittest discover -s tests -v
```

## License

The skill, checker, documentation and examples are available under the [MIT License](LICENSE). ASOcelot for Mac is a separate product with its own terms.
