#!/usr/bin/env python3
"""Grand Openings import for the SEO Prospect Finder.

Reads Dave's Grand Openings prospect list DIRECTLY from its source of
truth and maps it into the finder:

  Source of truth (maintained daily by the grand-openings-check cron):
    ~/workspace/goals/grand-openings-outreach/hidden_files/seo-reports/
      RANKING-LATEST.md   — the curated, ranked prospect list
                            (Tier 0 no-website first, then scanned
                            sites, lowest score first)
      <slug>.json         — the full seo_gap_scan.py report the
                            pipeline already ran per business
                            (input_url, scores, grade, findings,
                            not_measured) — REUSED, never rescanned
      <slug>-gmb.md       — GMB notes (not imported; GMB is not an
                            seo-gaps measurement)

Mapping: name / city come from RANKING-LATEST.md; website, score,
grade, limited flag, top gaps and not_measured come from the matching
<slug>.json scan report when one exists. Tier 0 entries (no website)
stay Tier 0. If a scanned entry has no matching report file, its
score/grade are carried from the ranking prose and labeled
"ranking-only — findings not carried"; no gaps are invented for it.

Dedupe: the Grand Openings pipeline already dedupes by Facebook event
ID (seen.json) before a business reaches the ranking. This import adds
a second guard so a business can never be double-counted in the
sheet: rows are collapsed on (normalized name + city), and scanned
rows also collapse on (normalized name + registrable domain). The
first occurrence wins (the ranking is already opportunity-ordered);
every dropped duplicate is named in the output.

Honesty rules (inherited from the finder / seo-gaps):
  * Scores pass through unchanged from the Grand Openings scan
    reports; each score is labeled with its source and scan date.
  * If the ranking prose score and the scan report disagree, the
    scan report (primary evidence) is used and the disagreement is
    noted on the prospect's row.
  * Nothing is rescanned, contacted, or sent. Read-only import.

Usage:
  python3 grand_openings_import.py [--out PREFIX]
      [--ranking PATH] [--reports-dir PATH]
Outputs <PREFIX>.md, <PREFIX>.json and <PREFIX>-input.json (the
mapped finder input: name/city/website rows).
Stdlib only.
"""
import datetime
import importlib.util
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FINDER_PATH = os.path.join(HERE, "seo_prospect_finder.py")
DEFAULT_REPORTS_DIR = os.path.expanduser(
    "~/workspace/goals/grand-openings-outreach/hidden_files/seo-reports")
DEFAULT_RANKING = os.path.join(DEFAULT_REPORTS_DIR, "RANKING-LATEST.md")

_spec = importlib.util.spec_from_file_location("seo_prospect_finder",
                                               FINDER_PATH)
finder = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(finder)


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")


def squashed(text):
    return re.sub(r"[^a-z0-9]", "", (text or "").lower())


def parse_ranking(path):
    """Parse RANKING-LATEST.md into raw prospect entries.

    Returns (entries, ranking_date). Each entry: go_rank (its number
    in the file), name, city, section ('tier0'|'scanned'), prose
    (the full entry line), prose_score, prose_grade, prose_limited.
    """
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    ranking_date = None
    m = re.search(r"(\d{4}-\d{2}-\d{2})", lines[0]) if lines else None
    if m:
        ranking_date = m.group(1)
    entries = []
    section = None
    for line in lines:
        if line.startswith("## "):
            low = line.lower()
            if "tier 0" in low:
                section = "tier0"
            elif "scanned" in low:
                section = "scanned"
            else:
                section = None
            continue
        if section is None:
            continue
        m = re.match(r"^(\d+)\.\s+(.*)$", line.strip())
        if not m:
            continue
        prose = m.group(2).strip()
        parts = [p.strip() for p in prose.split(" — ")]
        name = parts[0] if parts else prose
        city = ""
        if len(parts) > 1:
            city = re.sub(r"\s*\([^)]*\)\s*$", "", parts[1]).strip()
        score = grade = None
        sm = re.search(r"Overall\s+(\d+)\s*/\s*([A-F])", prose)
        if sm:
            score, grade = int(sm.group(1)), sm.group(2)
        entries.append({
            "go_rank": int(m.group(1)),
            "name": name,
            "city": city,
            "section": section,
            "prose": prose,
            "prose_score": score,
            "prose_grade": grade,
            "prose_limited": "LIMITED" in prose.upper(),
        })
    return entries, ranking_date


GENERIC_NAME_WORDS = {"the", "and", "company", "co", "corp", "inc",
                      "llc", "llp", "ltd", "associates", "group"}


def name_tokens(name):
    cleaned = (name or "").lower().replace("'", "").replace("’", "")
    toks = [t for t in re.split(r"[^a-z0-9]+", cleaned) if t]
    return [t for t in toks if t not in GENERIC_NAME_WORDS and len(t) > 1] \
        or toks


def resolve_scan_file(entry, scan_files, used):
    """Find the pipeline's scan JSON for a ranking entry.

    scan_files: dict slug -> path for every *.json report in the
    reports dir (excluding _places helper files). The pipeline's
    slugs are hand-made and inconsistent (lucias, jpnotary,
    joe-zaid-pasadena, phase-three-chicago), so matching is layered:
    exact slug candidates first, then a unique token-overlap match
    (business-name words found in the slug), then a unique
    squashed-prefix match. Ambiguous or weak matches return None —
    an unmatched scan is reported, never guessed.
    """
    name_slug = slugify(entry["name"].replace("'", "").replace("’", ""))
    city_slug = slugify(entry["city"])
    candidates = []
    if city_slug:
        candidates.append(name_slug + "-" + city_slug)
    candidates.append(name_slug)
    if city_slug:
        candidates.append(squashed(entry["name"]) + squashed(entry["city"]))
    candidates.append(squashed(entry["name"]))
    for cand in candidates:
        if cand in scan_files and cand not in used:
            return scan_files[cand]

    toks = name_tokens(entry["name"])
    if not toks:
        return None
    scored = []
    for slug in scan_files:
        if slug in used:
            continue
        slug_toks = set(slug.split("-"))
        overlap = sum(1 for t in toks if t in slug_toks)
        scored.append((overlap, slug))
    scored.sort(reverse=True)
    if scored and scored[0][0] >= 2 and toks[0] in scored[0][1].split("-") \
            and (len(scored) == 1 or scored[0][0] > scored[1][0]):
        return scan_files[scored[0][1]]

    sq_name = squashed(entry["name"])
    prefix_hits = [s for s in scan_files
                   if s not in used and len(s) >= 4
                   and (sq_name.startswith(squashed(s))
                        or squashed(s).startswith(sq_name))]
    if len(prefix_hits) == 1:
        return scan_files[prefix_hits[0]]
    return None


def main(argv):
    opts = {}
    i = 1
    while i < len(argv):
        if argv[i].startswith("--") and i + 1 < len(argv):
            opts[argv[i][2:]] = argv[i + 1]
            i += 2
        else:
            i += 1
    ranking_path = opts.get("ranking", DEFAULT_RANKING)
    reports_dir = opts.get("reports-dir", DEFAULT_REPORTS_DIR)
    prefix = opts.get("out", "grand-openings-prospect-sheet")

    if not os.path.exists(ranking_path):
        print(json.dumps({"error": "Grand Openings ranking file not found: "
                                   + ranking_path}))
        return 2

    scan_files = {}
    for fn in sorted(os.listdir(reports_dir)):
        if fn.endswith(".json") and not fn.startswith("_"):
            scan_files[fn[:-5]] = os.path.join(reports_dir, fn)

    entries, ranking_date = parse_ranking(ranking_path)

    # --- Map entries to finder prospects, reusing pipeline scans ---
    mapped_input = []
    prospects = []
    used_scans = set()
    for e in entries:
        scan_path = resolve_scan_file(e, scan_files, used_scans)
        if scan_path:
            used_scans.add(os.path.basename(scan_path)[:-5])
        scan = None
        scan_date = None
        if scan_path:
            try:
                with open(scan_path, encoding="utf-8") as f:
                    scan = json.load(f)
                scan_date = datetime.date.fromtimestamp(
                    os.path.getmtime(scan_path)).isoformat()
            except Exception:
                scan = None
        website = ""
        if scan:
            website = scan.get("input_url") or scan.get("final_url") or ""
        mapped_input.append({"name": e["name"], "city": e["city"],
                             "website": website})
        prospects.append({"_entry": e, "_scan": scan,
                          "_scan_file": os.path.basename(scan_path)
                          if scan_path else None,
                          "_scan_date": scan_date,
                          "website": website})

    # --- Dedupe: never double-count a Grand Openings business ---
    seen_keys = {}
    kept, dropped = [], []
    for p in prospects:
        e = p["_entry"]
        keys = [("name+city", finder.normalize_name(e["name"]),
                 re.sub(r"\s+", " ", e["city"].lower()).strip())]
        dom = finder.registrable_domain(p["website"])
        if dom:
            keys.append(("name+domain", finder.normalize_name(e["name"]), dom))
        hit = None
        for kind, a, b in keys:
            if (kind, a, b) in seen_keys:
                hit = seen_keys[(kind, a, b)]
                break
        if hit is not None:
            dropped.append({"name": e["name"], "city": e["city"],
                            "duplicate_of": hit})
            continue
        for kind, a, b in keys:
            seen_keys[(kind, a, b)] = e["name"]
        kept.append(p)
    prospects = kept

    # --- Build finder prospect rows (scores reused, sources labeled) ---
    names_norm = [finder.normalize_name(p["_entry"]["name"]) for p in prospects]
    domains = [finder.registrable_domain(p["website"]) for p in prospects]
    out_prospects = []
    for idx, p in enumerate(prospects):
        e, scan = p["_entry"], p["_scan"]
        signals = finder.chain_signals(e["name"], names_norm, domains,
                                       domains[idx])
        row = {
            "name": e["name"], "city": e["city"], "website": p["website"],
            "chain_likely": bool(signals),
            "chain_signals": signals,
            "chain_note": ("heuristic only — a sorting hint, not a verified "
                           "ownership fact") if signals else
                          "no chain signal from the heuristic",
            "source": "grand-openings",
            "go_rank": e["go_rank"],
        }
        if e["section"] == "tier0":
            row.update({"tier": "tier0", "tier_label": "Tier 0 — no website",
                        "score": None, "grade": None, "limited": False,
                        "top_gaps": [], "not_measured": [],
                        "scan_error": None,
                        "score_source": "Grand Openings ranking %s — no "
                                        "website found by the pipeline; "
                                        "nothing to scan" % ranking_date})
        elif scan is not None:
            gaps = finder.top_gaps(scan)
            jscore = scan.get("scores", {}).get("overall")
            note = None
            if e["prose_score"] is not None and jscore is not None \
                    and e["prose_score"] != jscore:
                note = ("ranking prose says %s/%s; scan report says %s/%s "
                        "— scan report (primary evidence) used"
                        % (e["prose_score"], e["prose_grade"],
                           jscore, scan.get("grade")))
            row.update({"tier": "scored", "tier_label": "Scored",
                        "score": jscore, "grade": scan.get("grade"),
                        "limited": bool(scan.get("limited")),
                        "limited_reason": scan.get("limited_reason"),
                        "final_url": scan.get("final_url"),
                        "top_gaps": gaps,
                        "not_measured": scan.get("not_measured", []),
                        "scan_error": None,
                        "score_source": "Grand Openings auto SEO report "
                                        "(%s, scan date %s) — reused, not "
                                        "rescanned"
                                        % (p["_scan_file"], p["_scan_date"]),
                        "score_note": note})
        elif e["prose_score"] is not None:
            row.update({"tier": "scored", "tier_label": "Scored",
                        "score": e["prose_score"], "grade": e["prose_grade"],
                        "limited": bool(e["prose_limited"]),
                        "limited_reason": None, "final_url": p["website"],
                        "top_gaps": [], "not_measured": [],
                        "scan_error": None,
                        "score_source": "Grand Openings ranking %s prose "
                                        "only — no scan report file found; "
                                        "findings not carried, none invented"
                                        % ranking_date})
        else:
            row.update({"tier": "scan_failed",
                        "tier_label": "Scan failed — opportunity unknown",
                        "score": None, "grade": None, "limited": False,
                        "top_gaps": [], "not_measured": [],
                        "scan_error": "listed as scanned in the Grand "
                                      "Openings ranking but no score in the "
                                      "prose and no scan report file found",
                        "score_source": "none found in Grand Openings "
                                        "sources"})
        if row["tier"] == "scored" and not row["top_gaps"] \
                and row.get("score_source", "").find("prose only") >= 0:
            row["outreach_angle"] = (
                "Score carried from the Grand Openings ranking (%s/%s, %s); "
                "run the finder on this site for measured gap detail before "
                "any outreach." % (row["score"], row["grade"], ranking_date))
        else:
            row["outreach_angle"] = finder.outreach_angle(
                {"name": e["name"]}, row["tier"], scan, row["top_gaps"])
        out_prospects.append(row)

    def sort_key(p):
        tier_rank = {"tier0": 0, "scan_failed": 1, "scored": 2}[p["tier"]]
        score = p["score"] if p["score"] is not None else 0
        chain_rank = 1 if p["chain_likely"] else 0
        return (tier_rank, score, chain_rank, p["name"].lower())

    out_prospects.sort(key=sort_key)
    for i, p in enumerate(out_prospects, 1):
        p["rank"] = i

    sheet = {
        "generated_from": "Grand Openings import — %s + per-business scan "
                          "reports in %s"
                          % (os.path.basename(ranking_path), reports_dir),
        "ranking_file_date": ranking_date,
        "engine": "seo-gaps seo_gap_scan.py — scores/findings REUSED from "
                  "the Grand Openings pipeline's own scan reports, passed "
                  "through unchanged; nothing was rescanned",
        "ranking": "Tier 0 (no website) first; unknown next (never "
                   "scored); then lowest score first; independents ahead "
                   "of chains on ties (chain = heuristic)",
        "count": len(out_prospects),
        "duplicates_dropped": dropped,
        "prospects": out_prospects,
    }
    with open(prefix + ".json", "w", encoding="utf-8") as f:
        json.dump(sheet, f, indent=1)
    with open(prefix + "-input.json", "w", encoding="utf-8") as f:
        json.dump(mapped_input, f, indent=1)

    lines = ["# SEO Prospect Sheet — Grand Openings import", "",
             "Imported read-only from the Grand Openings prospect list "
             "(%s, dated %s). **Scores were reused from the pipeline's "
             "own seo-gaps scan reports — nothing was rescanned.** Each "
             "row names its score source and scan date. Ranked by "
             "opportunity: **Tier 0 (no website) first**, then unknown "
             "(never scored), then **lowest score first**; independents "
             "ahead of chains on ties (chain flags are a heuristic)."
             % (os.path.basename(ranking_path), ranking_date), ""]
    if dropped:
        lines.append("Duplicates dropped by the import dedupe (%d): %s"
                     % (len(dropped),
                        "; ".join("%s (%s) — duplicate of %s"
                                  % (d["name"], d["city"], d["duplicate_of"])
                                  for d in dropped)))
        lines.append("")
    for p in out_prospects:
        head = "%d. %s" % (p["rank"], p["name"])
        if p["city"]:
            head += " — %s" % p["city"]
        lines.append("## " + head)
        lines.append("- Website: %s" % (
            p["website"] or ("**(none — Tier 0)**" if p["tier"] == "tier0"
                             else "not recorded in Grand Openings sources")))
        if p["tier"] == "tier0":
            lines.append("- Tier: **Tier 0 — no website** (Grand Openings "
                         "pipeline found no website; nothing to scan)")
        elif p["tier"] == "scan_failed":
            lines.append("- Tier: **Unknown** — %s. Not scored; do not "
                         "treat as a zero." % p["scan_error"])
        else:
            lim = ""
            if p["limited"]:
                lim = " — LIMITED scan (partial checks only)"
                if p.get("limited_reason"):
                    lim += ": %s" % p["limited_reason"]
            lines.append("- Score: **%s / 100 (grade %s)**%s"
                         % (p["score"], p["grade"], lim))
        lines.append("- Score source: %s" % p["score_source"])
        if p.get("score_note"):
            lines.append("- Score note: %s" % p["score_note"])
        lines.append("- Chain (heuristic): %s%s"
                     % ("likely chain/franchise" if p["chain_likely"]
                        else "looks independent",
                        (" — " + "; ".join(p["chain_signals"]))
                        if p["chain_signals"] else ""))
        if p["top_gaps"]:
            lines.append("- Top gaps (measured, from the Grand Openings "
                         "scan report):")
            for g in p["top_gaps"]:
                lines.append("  - [%s] %s — %s (fix: %s; effort: %s)"
                             % (str(g["severity"]).upper(), g["title"],
                                g["evidence"], g["fix"], g["effort"]))
        if p["tier"] == "scored" and p["not_measured"]:
            lines.append("- Not measured (%d): %s"
                         % (len(p["not_measured"]),
                            ", ".join(nm["id"] for nm in p["not_measured"][:8])
                            + ("…" if len(p["not_measured"]) > 8 else "")))
        lines.append("- Outreach angle: %s" % p["outreach_angle"])
        lines.append("")
    with open(prefix + ".md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(json.dumps({"ok": True, "count": len(out_prospects),
                      "entries_parsed": len(entries),
                      "duplicates_dropped": len(dropped),
                      "out_md": prefix + ".md", "out_json": prefix + ".json",
                      "out_input": prefix + "-input.json",
                      "tiers": {t: sum(1 for p in out_prospects
                                        if p["tier"] == t)
                                for t in ("tier0", "scan_failed", "scored")},
                      "scores_reused_from_reports":
                          sum(1 for p in out_prospects
                              if "auto SEO report" in p["score_source"])}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
