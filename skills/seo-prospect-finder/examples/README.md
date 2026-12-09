# Grand Openings import test — 2026-11-24

`grand-openings-import-prospect-sheet.md` / `.json` (+ `-input.json`,
the mapped finder input) were produced by
`scripts/grand_openings_import.py` reading the real current Grand
Openings list (`RANKING-LATEST.md`, dated 2026-11-24) and its
per-business scan reports. **Nothing was rescanned** — all 12 scored
rows reuse the pipeline's own seo-gaps reports, labeled with report
file + scan date. 16 prospects imported: 4 Tier 0 (Burning Rice,
Landie Beauty Supply, Starry Eyes Bar, Surge St. Pete), then scored
lowest-first: Lucia's Curated Fashion 26/F (LIMITED), Palmetto Moon
26/F (LIMITED), HTeaO 67/D, Play It Again Sports 70/C, Ultimate
Comics 72/C, Giggle Town 73/C, Randy's Pizza 77/C, Aloha Aesthetics
& Wellness 78/C, Phase Three Brewing 78/C, JP Notary 81/B, Joe I.
Zaid & Associates 86/B, Knightdale Pawn 87/B. Ranking prose and scan
reports agreed on every score (no discrepancy notes). Dedupe was
proven separately on a synthetic ranking file with a duplicated
entry: 17 parsed → 16 kept, the duplicate named in the output.

Disclosure: Lucia's imported 26/F is the pipeline's LIMITED scan
(bot protection challenged the crawler) — it differs from the 70/C
full scan in the finder test below because they are different scans
on different dates. The import label states the source and date;
that is the honest number for the Grand Openings list.

# Test run — what was actually measured

Input: `test-prospects.csv` (8 real businesses, Raleigh / Wake Forest /
Durham / North Wilkesboro NC). Output: `test-prospect-sheet.md` +
`test-prospect-sheet.json`, generated 2026-11-24 by running the finder,
which ran the seo-gaps engine per website. Nothing was contacted or sent.

## Results as measured (final run)
| Rank | Business | Result |
|---|---|---|
| 1 | The Charm Bar (North Wilkesboro) | Tier 0 — no website in the input, not scanned |
| 2 | Poole's Diner (Raleigh) | Scan FAILED — scanner timed out at 180s; reported as failed, not scored |
| 3 | Domino's Pizza (Raleigh) | 56/D — LIMITED scan (dominos.com serves a JS shell; raw HTML had 0 words) |
| 4 | Domino's Pizza (Durham) | 56/D — LIMITED, same corporate homepage scanned again |
| 5 | Randy's Pizza (Raleigh) | 58/D — LIMITED scan |
| 6 | Bida Manda (Raleigh) | 65/D — full scan |
| 7 | Lucia's Curated Fashion (Wake Forest) | 70/C — full scan; top finding: homepage marked `noindex` (critical) |
| 8 | Angus Barn (Raleigh) | 71/C — full scan (matches the known 71/C demo audit of this site) |

Chain heuristic fired only on the two Domino's rows, with all three
signals listed (known-chain name match, duplicate name in input,
shared domain). Every other business read as independent.

## Disclosures
- **Tier 0 row:** The Charm Bar was entered with a blank website to
  exercise the Tier 0 path, exactly as an operator list from Grand
  Openings would carry a business with no recorded site. (The business
  does have a web presence in reality — thecharmbarcompany.com; the
  row tests finder behavior, and the sheet claims nothing beyond
  "no website in this input".)
- **Poole's Diner** also failed a plain curl check (no response in
  15s) before the scan; the scanner's 180s timeout is a second,
  independent failure. The site may be slow, blocking, or down —
  the sheet says only that the scan failed, which is all that was
  measured.
- **Scores move between runs.** Lucia's scored 73/C in the first test
  run and 70/C in the second; TTFB-driven performance checks vary per
  fetch. These are single lab-style fetches, not Google field data —
  same caveat the seo-gaps engine prints on every scan.
- The two Domino's rows scan the same corporate homepage, so their
  identical 56/D is expected, not a copy error.
