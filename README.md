# ![App Store Optimization for Claude Code and Codex](docs/cover.svg)

**Turn the features you ship into a localized App Store listing.** Run `/aso` in Claude Code or `$aso` in Codex. Start with an iPhone, iPad or Mac project, an existing listing or a short product brief.

The skill drafts a name, subtitle and keyword field, checks the exact text and explains which searches each field supports. You can work from the project alone or check live App Store results with [ASOcelot](#check-live-search-results).

[Install](#install) · [Try it](#try-it) · [Examples in three markets](docs/examples.md) · [Local checker](#check-a-draft-locally) · [Skill source](skills/aso/SKILL.md)

## Install

From the project you want to work on, run the [Skills CLI](https://github.com/vercel-labs/skills) with Node.js and npm.

```sh
npx skills add vadimkatenin/app-store-optimization-skill --skill aso -a claude-code codex --copy
```

Keep one agent name to install for just that client, or add `-g` for all projects. Start a new session after installation. If the repository is private, your Git client needs access. You can also install from a local checkout.

<details>
<summary>Install manually or from a local checkout</summary>

Copy the entire [skills/aso](skills/aso) directory into the appropriate location. Review any existing `aso` folder before replacing it.

| Client | Current project | All projects |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/aso/` | `~/.claude/skills/aso/` |
| [Codex](https://developers.openai.com/codex/skills/) | `.agents/skills/aso/` | `~/.agents/skills/aso/` |

The installed directory should contain `SKILL.md`, `agents/`, `assets/`, `references/` and `scripts/`. The metadata checker uses Python 3.9+ with the standard library. Drafting still works without it.

If you have a local checkout, you can also replace the repository name in the install command with the path to that checkout. With `--copy`, run the command again to pick up changes.

</details>

## Try it

**Claude Code** · Draft from a repository

```text
/aso Inspect this project's release features. Draft a US iPhone listing in English. Keep the brand and show which features support each target search.
```

**Codex** · Audit an existing localization

```text
$aso Audit our Canadian French listing for iPad. Keep the name, flag wasted keyword bytes and suggest one better subtitle. Work offline.
```

### Example result

Try this prompt in an empty project. Stitchlog is a fictional app.

```text
/aso Stitchlog counts knitting rows and crochet stitches with a tap, tracks pattern repeats and remembers multiple projects. Draft a US iPhone listing in English. Work offline.
```

One possible result

| Field | Suggested text | Budget used |
| --- | --- | ---: |
| Name | `Stitchlog Knitting Row Counter` | 30 / 30 characters |
| Subtitle | `Track repeats across projects` | 29 / 30 characters |
| Keywords | `crochet,stitch,pattern,tally,rounds` | 35 / 100 bytes |

The name covers **knitting row counter**. Adding `crochet` and `stitch` covers the words in **crochet stitch counter** without spending bytes on `counter` twice. A search for **knitting tutorials** would bring people looking for lessons the app doesn't offer.

These are search hypotheses. [Compare French and Japanese drafts and see a before-and-after audit](docs/examples.md).

## Check live search results

With [ASOcelot for Mac](https://asocelot.com/mcp), you can test public queries before launch. For an existing app, supply its numeric App Store ID to check its position. Tracked apps can also use saved ranking history.

1. Install [ASOcelot from the Mac App Store](https://apps.apple.com/app/asocelot-aso-keyword-tracker/id6827191780?mt=12).
2. In **Settings → Automation**, enable MCP reads and copy the setup for your client.
3. Reconnect the client and ask it to compare search intent.

```text
$aso Use ASOcelot to compare “knitting row counter” and “crochet stitch counter” in the US iPhone store. Which results solve the same problem as my app? Cite the dates and keep the workspace read-only.
```

Public searches and workspace reads are free. Competitor scans and workspace changes require Pro. Changes also need an explicit opt-in. See the [MCP workflow](skills/aso/references/asocelot.md) for tool selection and handling missing data.

## Check a draft locally

From the root of this repository, run

```sh
python3 skills/aso/scripts/check_metadata.py \
  --name 'Stitchlog Knitting Row Counter' \
  --subtitle 'Track repeats across projects' \
  --keywords 'crochet,stitch,pattern,tally,rounds' \
  --phrase 'crochet stitch counter' \
  --phrase 'knitting tutorials'
```

The [checker](skills/aso/scripts/check_metadata.py) prints JSON with field lengths, repeated words, formatting warnings and words missing from each phrase. Supply a single field for a partial check. An error returns exit code 1. A warning alone returns 0.

The keyword budget counts the raw UTF-8 bytes, including separators. Name and subtitle counts use NFC-normalized Unicode code points. Verify emoji and complex scripts in App Store Connect. Literal word matching cannot predict indexing, ranking or downloads.

[Apple’s name and subtitle limits](https://developer.apple.com/help/app-store-connect/reference/app-information/app-information/) · [Keyword field reference](https://developer.apple.com/help/app-store-connect/reference/app-information/platform-version-information/) · [App Store search guidance](https://developer.apple.com/app-store/search/)

## Privacy and permissions

The checker runs locally without network requests or telemetry. Your coding assistant handles the project context under its own settings. In offline mode the skill needs no external ASO service. Live lookups send the selected search terms and market to Apple through ASOcelot.

Drafts stay in the conversation by default. Installing this skill leaves MCP configuration, tracking settings and App Store Connect untouched.

## Development

Both clients use the same [skill folder](skills/aso). Run the offline tests from the repository root.

```sh
python3 -B -m unittest discover -s tests -v
```
