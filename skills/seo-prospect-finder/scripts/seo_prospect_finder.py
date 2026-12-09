#!/usr/bin/env python3
"""SEO prospect finder — the finder layer on top of the seo-gaps audit engine.

Takes ONE input file: a list of businesses (CSV or JSON) with
name, city, website (website may be blank). For every business WITH a
website it runs the existing seo-gaps scanner
(~/workspace/custom-skills/seo-gaps/scripts/seo_gap_scan.py) as a
subprocess and reads its audit JSON — the checks, scoring and findings
are the factory engine's, unchanged; this script never re-implements
or re-scores them. Businesses with NO website are carried as Tier 0
(no scan possible — and no scan needed: no website is the biggest gap).

Ranking (house rule, Grand Openings opportunity order):
  1. Tier 0 — no website — first.
  2. Scan-failed — the fetch/scan failed, so the opportunity is
     UNKNOWN. Reported as failed, never scored as zero, never ranked
     as if it were a bad site. Sits between Tier 0 and scored sites
     so a human retries it instead of losing it.
  3. Scored sites — lowest seo-gaps score first (worst SEO = biggest
     opportunity). Ties: independents ahead of chains.

Chain detection is a HEURISTIC, labeled as such in every output:
  * the business name matches a built-in list of well-known national
    chains / franchises (word-boundary match), or
  * the name carries a store-number marker ("#1234"), or
  * two or more rows in the SAME input share a normalized business
    name or the same registrable domain (multi-location signal).
A heuristic flag is a sorting hint, never a claim about ownership.

Honesty rules (inherited from seo-gaps):
  * Every gap quoted comes from the scanner's measured findings[].
  * Limited-mode scans are flagged; their score covers only the
    checks the engine could run, and not_measured is carried through.
  * The outreach angle is built ONLY from the #1 measured finding
    (or, for Tier 0, from the input fact that there is no website).
    No invented traffic, rankings, or numbers, ever.

Usage:
  python3 seo_prospect_finder.py prospects.csv [--out PREFIX]
                                 [--scanner PATH] [--timeout SECONDS]
Outputs <PREFIX>.md and <PREFIX>.json (default PREFIX: prospect-sheet).
Stdlib only.
"""
import csv
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse

DEFAULT_SCANNER = os.path.expanduser(
    "~/workspace/custom-skills/seo-gaps/scripts/seo_gap_scan.py")

# Well-known national chains / franchises commonly seen in local
# prospect lists. A name match is a heuristic signal only.
KNOWN_CHAINS = [
    "mcdonald's", "mcdonalds", "burger king", "wendy's", "wendys",
    "taco bell", "kfc", "subway", "domino's", "dominos", "pizza hut",
    "papa john's", "papa johns", "little caesars", "chick-fil-a",
    "starbucks", "dunkin'", "dunkin", "chipotle", "panera",
    "applebee's", "applebees", "olive garden", "chili's", "chilis",
    "denny's", "dennys", "ihop", "waffle house", "sonic drive-in",
    "dairy queen", "jimmy john's", "jimmy johns", "jersey mike's",
    "jersey mikes", "firehouse subs", "five guys", "wingstop",
    "Popeyes", "popeyes", "arby's", "arbys", "hardee's", "hardees",
    "culver's", "culvers", "zaxby's", "zaxbys", "bojangles",
    "cvs", "walgreens", "rite aid", "walmart", "target", "dollar general",
    "dollar tree", "family dollar", "7-eleven", "7 eleven", "circle k",
    "shell", "bp", "exxon", "chevron", "marathon", "speedway",
    "home depot", "lowe's", "lowes", "ace hardware", "menards",
    "best buy", "staples", "office depot", "petco", "petsmart",
    "planet fitness", "anytime fitness", "orange theory", "orangetheory",
    "la fitness", "gold's gym", "golds gym", "ymca",
    "great clips", "supercuts", "sport clips", "fantastic sams",
    "jiffy lube", "midas", "meineke", "firestone", "discount tire",
    "u-haul", "uhaul", "h&r block", "hr block", "jackson hewitt",
    "liberty tax", "kumon", "mathnasium", "sylvan learning",
    "marriott", "hilton", "holiday inn", "best western", "comfort inn",
    "la quinta", "motel 6", "super 8", "days inn", "hampton inn",
    "keller williams", "re/max", "remax", "coldwell banker", "century 21",
    "state farm", "allstate", "geico", "progressive", "farmers insurance",
    "edward jones", "wells fargo", "bank of america", "chase bank",
    "truist", "fifth third", "regions bank", "pnc bank",
    "ups store", "the ups store", "fedex office", "mailboxes etc",
]

STORE_NUMBER_RE = re.compile(r"#\s*\d{2,}")
GENERIC_SUFFIXES = ("llc", "inc", "co", "corp", "company", "ltd", "llp")


def normalize_name(name):
    n = re.sub(r"[^a-z0-9 ]", " ", (name or "").lower())
    words = [w for w in n.split() if w not in GENERIC_SUFFIXES]
    return " ".join(words).strip()


def registrable_domain(url):
    if not url:
        return ""
    host = urlparse(url if "://" in url else "https://" + url).netloc.lower()
    host = host.split(":")[0]
    if host.startswith("www."):
        host = host[4:]
    parts = host.split(".")
    return ".".join(parts[-2:]) if len(parts) >= 2 else host


def chain_signals(name, all_names_norm, all_domains, own_domain):
    """Return list of heuristic signal strings (empty = looks independent)."""
    signals = []
    low = (name or "").lower()
    for chain in KNOWN_CHAINS:
        if re.search(r"(?<![a-z0-9])" + re.escape(chain) + r"(?![a-z0-9])", low):
            signals.append("name matches known chain/franchise list: '%s'" % chain)
            break
    if STORE_NUMBER_RE.search(name or ""):
        signals.append("name carries a store-number marker (#…)")
    norm = normalize_name(name)
    if norm and all_names_norm.count(norm) > 1:
        signals.append("same business name appears %d times in this input "
                       "(multi-location signal)" % all_names_norm.count(norm))
    if own_domain and all_domains.count(own_domain) > 1:
        signals.append("website domain %s is shared by %d rows in this input "
                       "(multi-location signal)"
                       % (own_domain, all_domains.count(own_domain)))
    return signals


def load_input(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        if path.lower().endswith(".json"):
            data = json.load(f)
            rows = data if isinstance(data, list) else data.get("businesses", [])
        else:
            rows = list(csv.DictReader(f))
    out = []
    for r in rows:
        out.append({
            "name": (r.get("name") or "").strip(),
            "city": (r.get("city") or "").strip(),
            "website": (r.get("website") or r.get("url") or "").strip(),
        })
    return [r for r in out if r["name"]]


def run_scan(scanner, biz, timeout):
    url = biz["website"]
    if "://" not in url:
        url = "https://" + url
    cmd = [sys.executable, scanner, url, "--name", biz["name"]]
    if biz["city"]:
        cmd += ["--location", biz["city"]]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": "scan timed out after %ds" % timeout}
    try:
        data = json.loads(p.stdout)
    except Exception:
        return {"ok": False,
                "error": "scanner produced no JSON (exit %d): %s"
                         % (p.returncode, (p.stderr or p.stdout or "")[:300])}
    if "error" in data and "scores" not in data:
        return {"ok": False, "error": str(data["error"])}
    return {"ok": True, "scan": data}


SEVERITY_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}


def top_gaps(scan, n=3):
    findings = sorted(scan.get("findings", []),
                      key=lambda f: SEVERITY_ORDER.get(
                          str(f.get("severity", "")).lower(), 5))
    gaps = []
    for f in findings[:n]:
        ev = f.get("evidence")
        if isinstance(ev, list):
            ev = "; ".join(str(x) for x in ev)
        elif ev is not None and not isinstance(ev, str):
            ev = str(ev)
        gaps.append({
            "severity": f.get("severity"),
            "title": f.get("title"),
            "evidence": ev,
            "fix": f.get("fix") or f.get("action"),
            "effort": f.get("effort"),
        })
    return gaps


def outreach_angle(biz, tier, scan, gaps):
    """One line, built ONLY from a measured finding or the Tier 0 input fact."""
    if tier == "tier0":
        return ("No website at all — nothing of their own for Google or AI "
                "search to find; the first website is the whole opportunity.")
    if tier == "scan_failed":
        return ("Site could not be scanned — check the site by hand before "
                "any outreach; no angle until something is measured.")
    if gaps:
        g = gaps[0]
        ev = (g.get("evidence") or "").strip()
        ev = re.sub(r"\s+", " ", ev)
        if len(ev) > 140:
            ev = ev[:137] + "..."
        return "Lead gap: %s%s" % (g["title"], (" — " + ev) if ev else "")
    return ("Scanned clean on the measured checks — no honest gap angle; "
            "not a prospect on SEO evidence.")


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    opts = {}
    i = 1
    while i < len(argv):
        if argv[i].startswith("--") and i + 1 < len(argv):
            opts[argv[i][2:]] = argv[i + 1]
            i += 2
        else:
            i += 1
    if not args:
        print(json.dumps({"error": "usage: seo_prospect_finder.py "
                                   "<prospects.csv|prospects.json> [--out PREFIX]"}))
        return 2
    scanner = opts.get("scanner", DEFAULT_SCANNER)
    timeout = int(opts.get("timeout", "180"))
    prefix = opts.get("out", "prospect-sheet")

    businesses = load_input(args[0])
    names_norm = [normalize_name(b["name"]) for b in businesses]
    domains = [registrable_domain(b["website"]) for b in businesses]

    # Scan all businesses that have a website, in parallel (subprocesses).
    scan_results = {}
    with ThreadPoolExecutor(max_workers=3) as ex:
        futs = {}
        for idx, b in enumerate(businesses):
            if b["website"]:
                futs[ex.submit(run_scan, scanner, b, timeout)] = idx
        for fut, idx in futs.items():
            scan_results[idx] = fut.result()

    prospects = []
    for idx, b in enumerate(businesses):
        signals = chain_signals(b["name"], names_norm, domains, domains[idx])
        p = {
            "name": b["name"], "city": b["city"], "website": b["website"],
            "chain_likely": bool(signals),
            "chain_signals": signals,
            "chain_note": ("heuristic only — a sorting hint, not a verified "
                           "ownership fact") if signals else
                          "no chain signal from the heuristic",
        }
        if not b["website"]:
            p.update({"tier": "tier0", "tier_label": "Tier 0 — no website",
                      "score": None, "grade": None, "limited": False,
                      "top_gaps": [], "not_measured": [],
                      "scan_error": None})
        else:
            res = scan_results[idx]
            if not res["ok"]:
                p.update({"tier": "scan_failed",
                          "tier_label": "Scan failed — opportunity unknown",
                          "score": None, "grade": None, "limited": False,
                          "top_gaps": [], "not_measured": [],
                          "scan_error": res["error"]})
            else:
                scan = res["scan"]
                gaps = top_gaps(scan)
                p.update({"tier": "scored", "tier_label": "Scored",
                          "score": scan.get("scores", {}).get("overall"),
                          "grade": scan.get("grade"),
                          "limited": bool(scan.get("limited")),
                          "limited_reason": scan.get("limited_reason"),
                          "final_url": scan.get("final_url"),
                          "top_gaps": gaps,
                          "not_measured": scan.get("not_measured", []),
                          "scan_error": None})
                p["_scan"] = scan
        p["outreach_angle"] = outreach_angle(
            b, p["tier"], p.get("_scan"), p["top_gaps"])
        prospects.append(p)

    def sort_key(p):
        tier_rank = {"tier0": 0, "scan_failed": 1, "scored": 2}[p["tier"]]
        score = p["score"] if p["score"] is not None else 0
        chain_rank = 1 if p["chain_likely"] else 0  # independents first on ties
        return (tier_rank, score, chain_rank, p["name"].lower())

    prospects.sort(key=sort_key)
    for i, p in enumerate(prospects, 1):
        p["rank"] = i
        p.pop("_scan", None)

    sheet = {
        "generated_from": os.path.basename(args[0]),
        "engine": "seo-gaps seo_gap_scan.py (SEO Audit Factory engine port), "
                  "invoked per site — checks/scores/findings unchanged",
        "ranking": "Tier 0 (no website) first; scan-failed next (unknown, "
                   "never scored); then lowest score first; independents "
                   "ahead of chains on ties (chain = heuristic)",
        "count": len(prospects),
        "prospects": prospects,
    }
    with open(prefix + ".json", "w", encoding="utf-8") as f:
        json.dump(sheet, f, indent=1)

    lines = ["# SEO Prospect Sheet", "",
             "Ranked by opportunity: **Tier 0 (no website) first**, then "
             "scan-failed (unknown — retry by hand), then **lowest SEO "
             "score first**. Independents sit ahead of chains on ties "
             "(chain flags are a heuristic, not verified ownership).", "",
             "Scores and gaps are the seo-gaps engine's measured output. "
             "Anything the engine could not measure is labeled "
             "not_measured — nothing here is estimated or invented.", ""]
    for p in prospects:
        head = "%d. %s" % (p["rank"], p["name"])
        if p["city"]:
            head += " — %s" % p["city"]
        lines.append("## " + head)
        lines.append("- Website: %s" % (p["website"] or "**(none — Tier 0)**"))
        if p["tier"] == "tier0":
            lines.append("- Tier: **Tier 0 — no website** (not scanned; "
                         "there is nothing to scan)")
        elif p["tier"] == "scan_failed":
            lines.append("- Tier: **Scan failed** — %s. Not scored; do not "
                         "treat as a zero." % p["scan_error"])
        else:
            lim = ""
            if p["limited"]:
                lim = " — LIMITED scan (partial checks only)"
                if p.get("limited_reason"):
                    lim += ": %s" % p["limited_reason"]
            lines.append("- Score: **%s / 100 (grade %s)**%s"
                         % (p["score"], p["grade"], lim))
        lines.append("- Chain (heuristic): %s%s"
                     % ("likely chain/franchise" if p["chain_likely"]
                        else "looks independent",
                        (" — " + "; ".join(p["chain_signals"]))
                        if p["chain_signals"] else ""))
        if p["top_gaps"]:
            lines.append("- Top gaps (measured):")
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

    print(json.dumps({"ok": True, "count": len(prospects),
                      "out_md": prefix + ".md", "out_json": prefix + ".json",
                      "tiers": {t: sum(1 for p in prospects if p["tier"] == t)
                                for t in ("tier0", "scan_failed", "scored")}}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
