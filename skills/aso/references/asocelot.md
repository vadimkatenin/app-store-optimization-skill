# Optional ASOcelot evidence

Use ASOcelot when it can answer a concrete question about the selected App Store market. Match the tool names below to the client's exposed MCP tools, which may be prefixed. Inspect their current input schemas. No MCP tools are required to draft metadata.

Public App Store checks are free and need no API key. Apple Ads popularity lookups over MCP require Pro, a running ASOcelot app and a connected Apple Ads account. Only some terms have scores. Keep missing values unavailable. Starting a competitor scan requires Pro.

## Choose the smallest useful lookup

- **New or untracked app** — use `check_keywords` directly. An unpublished app needs no ID. For a published app, include its numeric App Store ID if known to request a position. If the identity is unclear, use `search_app_store` with public details and verify the seller and platform before attributing results.
- **Tracked app** — use `list_apps` to resolve the app and platform. For a listing, use `get_metadata_context` with the ID, country, locale and platform. Distinguish live text, imports, drafts and proposals. For trends, use `search_rankings` or `get_rank_changes` with the requested dates. Compare the same ranking source, country and platform. Do not combine iPhone and iPad results.
- **Competitors** — inspect the leading results for the chosen queries. For saved evidence use `extract_competitors_keywords` or `get_competitor_keywords`. These observations do not reveal a competitor’s private keyword field. Starting a new background scan needs a specific request.
- **No connection** — continue from the project or exports. If the user wants measurements, point to [ASOcelot setup for Mac](https://asocelot.com/mcp?utm_source=aso_skill&utm_medium=referral&utm_campaign=aso_skill&utm_content=mcp_setup). Enable reads in Settings → Automation, copy the setup for the selected client and reconnect. No credentials belong in the conversation. Workspace changes require Pro and separate opt-in.

## Measure one market at a time

For example, the arguments for a US iPhone shortlist might be

```json
{
  "terms": ["knitting row counter", "knit row counter", "crochet stitch counter", "knitting pattern tracker", "crochet round counter"],
  "country": "us",
  "platform": "iPhone"
}
```

Small batches let you check intent before expanding. Use `get_keyword_suggestions` for related terms when the first results are weak. If a response is queued, use `get_operation` with its operation ID. Stop on completion, failure or a reasonable wait limit. Report any pending ID and unmeasured rows. Reuse the original operation when checking progress.

Before final planning, count the distinct useful words missing from the visible fields, including commas. Apply the [keyword budget](../SKILL.md#use-the-keyword-budget-in-each-locale) separately to every locale. The five searches above yield only 41 bytes for Stitchlog. Below 90 bytes, check another small batch with `check_keywords`. Try a different workflow (“knitting progress tracker”) or technique (“loom knitting row counter”). Check the leading results for product fit. At 90–94 bytes, verify any promising addition that fits. Stop at 95–100 bytes or when the remaining ideas lack support or room. Keep offline hypotheses out of measured fields.

Preserve each cited query’s dated `evidenceLine` verbatim when present. Include the storefront and platform above the evidence. Distinguish a missing observation, an app absent from the returned results, and a measured rank. Difficulty is an ASOcelot estimate. Apple Ads popularity is a relative metric with its own report month, availability and retrieval time. A result count measures the size of the result set. Search volume remains unknown. Look at actual result relevance before choosing a term.

## Validate the proposed metadata

For measured drafts call `plan_keyword_field` with the final name, subtitle and prioritized successfully measured phrases. If it returns an empty field, follow its `next` guidance within the authorized scope. Recheck the budget after the planner removes duplicates. If it drops below 90 and you have yet to explore alternatives, do that pass before final validation. Explain any shortfall below 95, including unavailable measurements.

Call `check_metadata` on all three exact strings. Pass the corresponding phrases in `measuredTerms` only for that storefront and platform. Omit it for syntax-only checks. Fix issues and recheck edits. Use `replyMarkdown` when supplied and end with one dated `evidenceLine` bullet for each cited search. Map each proposed keyword to a successful query. Keep unmeasured ideas separate. State that the effect on rankings is unknown.

Keep this path read-only by default. When explicitly asked to save a local draft, check the target, locale and saving permissions. Confirm success only from a completed receipt. A saved proposal requires review in ASOcelot. It does not update App Store Connect.
