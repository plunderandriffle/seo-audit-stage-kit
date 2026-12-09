---
name: seo-prospect-finder
description: "SEO Prospect Finder — find the businesses whose sites should rank better: batch-run the seo-gaps scanner over a list of businesses and rank the results by opportunity. Use when building a prospect list for SEO / AI-visibility outreach or triaging a batch of businesses."
---

# SEO Prospect Finder — find the businesses whose sites SHOULD rank better

The finder layer on top of the **seo-gaps** audit engine
(`~/workspace/custom-skills/seo-gaps/`). seo-gaps answers "what's wrong
with this one site?"; this skill answers "of these 50 businesses, who
do we call first?" — it batch-runs the seo-gaps scanner and ranks the
results by opportunity, the Grand Openings order Dave set 2026-11-23.

Use when: building a prospect list for SEO / AI-visibility outreach,
working a metro or trade list, or triaging a batch of businesses
before running full audits on the best targets.

## Hard rules
- **The seo-gaps engine is the only scorer.** This finder invokes
  `seo_gap_scan.py` per site and reads its JSON — checks, scores and
  findings pass through unchanged. Never fork, re-implement, adjust,
  or hand-edit a score. If the engine's number looks wrong, run the
  seo-gaps skill on that site and report what it says.
- **Measured evidence only.** Every gap and every outreach angle comes
  from the scanner's measured `findings[]` (or, for Tier 0, from the
  input fact that the business has no website). Never invent traffic,
  rankings, backlinks, or "you're losing $X" claims — the scan cannot
  see them.
- **A failed scan is a failed scan.** It is reported as
  `scan_failed` with the error, ranked in its own band, and NEVER
  scored as zero or ranked as if it were the worst site.
- **Limited-mode scans stay labeled.** The engine's `limited` flag and
  `not_measured[]` list ride through to the sheet; a limited score
  covers only the checks that could run.
- **Chain flags are a heuristic.** Say "likely chain (heuristic)"
  wherever the flag is used. It is a sorting hint, never a verified
  ownership fact, and never a line in outreach copy.
- **This skill finds and ranks. It never contacts anyone.** Outreach
  stays behind Dave's approval gates; the sheet's "outreach angle" is
  a draft hook for a human-approved Pitch the Fix, not a sent message.

## Input — ONE file
CSV or JSON, one row per business:
```
name,city,website
Angus Barn,Raleigh NC,https://www.angusbarn.com
Lucia's Curated Fashion,Wake Forest NC,
```
`website` may be blank — that is a **Tier 0** prospect (no website),
carried without a scan. JSON form: a list of
`{"name": ..., "city": ..., "website": ...}` objects (`url` accepted
as an alias for `website`).

Where lists come from: Grand Openings runs (use the import below —
don't hand-copy), Google Places pulls, trade/metro lists, Dave's own
notes. The finder does not scrape directories itself — feed it a list.

## Grand Openings import — `--from-grand-openings`
```
python3 ~/workspace/custom-skills/seo-prospect-finder/scripts/grand_openings_import.py [--out PREFIX]
```
Reads the Grand Openings prospect list **directly from its source of
truth** — no hand-built CSV:
`~/workspace/goals/grand-openings-outreach/hidden_files/seo-reports/RANKING-LATEST.md`
(the curated ranked list the daily grand-openings-check cron
maintains) joined with the per-business scan reports
(`<slug>.json`) in the same folder.

- **Mapping:** name + city from the ranking file; website, score,
  grade, limited flag, top gaps and not_measured from the business's
  existing scan report. Tier 0 entries (pipeline found no website)
  stay Tier 0. The mapped finder input is written to
  `<PREFIX>-input.json` alongside the sheet.
- **Scores are reused, never rescanned.** Each row's `score_source`
  names the report file and its scan date. If the ranking prose and
  the scan report ever disagree, the scan report (primary evidence)
  wins and the disagreement is printed on the row. A scanned entry
  with no matching report file carries its ranking-prose score
  labeled "prose only — findings not carried"; no gaps are invented.
  (So an imported score can differ from a fresh finder scan of the
  same site — e.g. a LIMITED pipeline scan vs a later full scan.
  The label says which one you're looking at.)
- **Dedupe:** the pipeline already dedupes by Facebook event ID
  (seen.json); the import adds a second guard — rows collapse on
  normalized name+city, and on name+domain for scanned rows, first
  (best-ranked) occurrence wins, and every dropped duplicate is
  named in the sheet header and the JSON's `duplicates_dropped`.
- **Read-only.** The import never writes to the Grand Openings
  folder, never touches the cron, and never rescans. GMB notes
  (`<slug>-gmb.md`) are not imported — GMB is not an seo-gaps
  measurement.

## Content enrichment — crawl-first (adopted 2026-11-24, Dave's order)
Scoring is the seo-gaps scanner's alone (above). When a sheet or a follow-on report needs a prospect site's readable content (own-words services, menu, about), fetch the known URLs with `python3 ~/workspace/tools/crawl-first/crawl_first_fetch.py <url> [...]` — Crawl4AI first (free), Exa `web_fetch_exa` only on failure, per-URL source + cost in its `manifest.json`. Never call Exa fetch directly for a known URL, and never let fetched content alter a score. See `~/workspace/tools/crawl-first/README.md`.

## Run it (mechanical, ~10–20s per scanned site, 3 in parallel)
```
python3 ~/workspace/custom-skills/seo-prospect-finder/scripts/seo_prospect_finder.py <prospects.csv|prospects.json> [--out PREFIX] [--timeout 180]
```
Stdlib-only Python; no keys, no installs. Writes `<PREFIX>.md` (the
ranked prospect sheet) and `<PREFIX>.json` (same data, machine form).
Default PREFIX is `prospect-sheet` in the working directory.

## Ranking — opportunity order
1. **Tier 0 — no website** — first. No site at all is the largest gap
   there is; nothing to scan.
2. **Scan failed** — fetch/scan error, opportunity unknown. Own band,
   error shown, never scored. Retry these by hand or re-run.
3. **Scored** — lowest seo-gaps overall score first (worst SEO =
   biggest opportunity). **Ties: independents ahead of chains.**

Within Tier 0: independents first, then name.

## Chain heuristic (labeled, explainable)
A business is flagged `chain_likely` when ANY of these fire — the
sheet lists which ones, verbatim:
- name matches a built-in list of well-known national chains /
  franchises (word-boundary match against ~150 names in the script),
- name carries a store-number marker (`#1234`),
- the same normalized business name appears 2+ times in the input,
- the same registrable website domain is shared by 2+ rows in the
  input (multi-location signal).
Misses and false positives are both possible — a local business named
like a chain, or a franchise whose owner is genuinely local. When a
flag decides who gets called, verify by hand before treating it as
fact; the flag only orders the sheet.

## Output — the prospect sheet
Per business, in rank order:
- rank, name, city, website (or "none — Tier 0")
- score + grade from seo-gaps (scored tier only; `LIMITED` flagged)
- chain flag + the exact heuristic signals that fired
- **top 3 gaps** in plain language — the engine's top findings by
  severity, with measured evidence, fix, and effort
- `not_measured` count + check ids (scored tier)
- **one-line outreach angle** — built ONLY from the #1 measured
  finding (title + evidence), or for Tier 0 from the no-website fact.
  If a site scanned clean, the angle honestly says so and the
  business is not a prospect on SEO evidence.

## Then what
- Work the sheet top-down: run the full seo-gaps report (or the SEO
  Audit Factory) on the targets Dave picks, then Pitch the Fix.
- The sheet is an internal working document. Sending anything to a
  business — sheet, report, or the angle as a message — needs Dave's
  approval for that item, as always.
- Re-run after fixes ship: a prospect whose score jumped is a
  follow-up story, not a cold prospect.

## What this finder cannot see
Same blind spots as seo-gaps, inherited honestly: rankings, traffic,
backlinks, Google Business Profile state, rendered-DOM content, and
whether AI engines name the business. A low score means the site's
measured on-page/technical house is weak — it does not prove the
business is invisible, and the sheet never claims it does.
