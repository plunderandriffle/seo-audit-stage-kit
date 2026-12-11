# BUILD-PROMPT — SEO Audit Stage

> **Receiving Muse — view `screenshots/` FIRST** (captions in `screenshots/README.md`) before building, and match your build to those real captures: layout, tabs/flows, states, and mobile shape. The screenshots are the visual spec; the text files are the functional spec.

**Kit version 1.0.0 · For the receiving agent. Paste this whole file as the build prompt; run Step 0 + Step 1 first, in order, before any build step.**

You are building a copy of the **SEO Audit Stage** for its new owner, in their Muse, on their account. The kit's files are your spec: `SCHEMA.md`, `EXECUTOR.md`, `KEYS.md`, `skills/` (bundled core skills — install them first), `README.md` (what the Space does).

Ground rules that do not bend:
- Nothing publishes, sends, or spends without the new owner's explicit approval for that specific item. Silence is not acceptance.
- Never invent a metric, testimonial, review, quote, or result. Verified facts only: every audit finding carries measured evidence from the scanner or Places; anything a source does not return is "not measured", never filled in. Anything unverified is labeled Unverified.
- Keys are names-only in this kit. Every value enters only through the new owner's secure entry — never chat, never a file, never memory.
- Queue + write-back architecture: the Space holds no keys and runs no inference. It queues jobs; the owner's Muse executor runs the seo-gaps scanner + Google Places enrichment through its own skills/connectors and writes results back through the Space's record* actions. No keys, endpoints, or secrets inside the Space.
- Outreach drafts never auto-send. A send exists only after the owner's per-item Approve & Send tap.

---

# Step 0 + Step 1 — the Onboarding Audit (canonical text, verbatim)

# Onboarding Audit — drop-in for every replication kit's BUILD-PROMPT
## Dave's order, 2026-11-27 · Goes in as Step 0 + Step 1, before any build step

The receiving Muse runs this audit FIRST, in the recipient's own Muse, in one
sitting. It answers two questions with evidence, not assumptions: **which skills
does this kit need vs which do I already have**, and **which keys does this kit
need vs which are already connected**. Then it walks the user through only the
gaps, one at a time, with `skip` always allowed.

---

## Step 0 — Skills audit (need vs have)

1. Read the kit manifest's skills list: core (the Space cannot run without them)
   and supporting (better with them; each carries a named fallback).
2. Check what is already here: search the skill catalog (`muse.skill_search`)
   for each named skill and check the local skills library. A skill counts as
   HAVE only when it is discoverable by name — "probably installed" is not a state.
3. Show the user ONE short table before installing anything:

   | Skill | Role | Status |
   |---|---|---|
   | … | core / supporting | Have ✓ / Missing — bundled in kit / Missing — fallback: … |

4. Install the missing bundled skills from the kit's `skills/` folders, then
   re-verify each is discoverable. A core skill that is still not discoverable
   after install is a STOP: report it, do not build around it.
5. A missing supporting skill never blocks: record which fallback will run.

## Step 1 — Keys walkthrough (need vs have, one at a time)

For each row of the kit's KEYS checklist, in required-first order:

1. **Check first, ask second.** Check whether the service is already connected
   (connector status / saved-or-not read-back). Already connected + verified =
   mark Connected ✓ and move on — never re-ask for a key the user already has.
2. **Learn first.** One line on what this key unlocks in THIS Space, in plain
   language, before any ask.
3. **Required or optional, said out loud.** Optional keys are offered, never
   pushed; declining one names what lane stays off, nothing more.
4. **Where they get their own.** The official site + the exact page, from the
   KEYS row — never a search guess, never the original owner's key.
5. **Secure entry only.** The key goes into the secure entry card / the
   service's own connect flow. Never in chat, never in a file, never in memory
   or Mnemos. Before the first key ask, say this once, plainly: where keys are
   stored, that read-back only ever shows saved-or-not, and that they can
   delete a key anytime.
6. **Verify, then move on.** Run the KEYS row's named verification call. Pass =
   Connected ✓. Fail = suspect our side first (storage format, request shape),
   fix and retry once; still failing = mark Unverified with the real error and
   continue — one bad key never blocks the rest of the walkthrough.
7. **Skip is a complete answer.** A skipped key is recorded as Skipped, the
   lanes that need it stay visibly off, and the user is never nagged about it
   again in this onboarding.

## Setup report (ends onboarding, gates the build)

Before Step 2 (the build) starts, give the user the report and wait for their go:

- **Skills:** have / installed now / missing-with-fallback (from the Step 0 table)
- **Keys:** connected + verified / skipped / unverified-with-reason
- **Lanes that will be off** because of a skip or a missing supporting skill
- Anything Unverified, labeled as such — never presented as ready

Rules that bind the whole audit: names and purposes only, never a key value;
nothing publishes, sends, or spends without the new owner's per-item approval;
the audit is Muse's labor — the user's only hands are pasting their own keys
into secure entry and tapping go on the setup report.


---

# Step 2 — Build the Space

1. **Install the bundled skills first** (Step 0 already verified them). Core: `plunder-and-riffle`, `seo-gaps` (the 50-check factory scanner — Technical 14 / Content 11 / AI Readiness 9 / Local 8 / Performance 8, factory-format findings), `replicate-space`, `space_build_brief`, `design-engine`. Supporting — also bundled in full in `skills/` (each with fallback): `seo-prospect-finder` (fallback: audits from direct input only — the Finder lane stays off), `gpt-researcher` (fallback: scanner + Places facts alone).
2. **Create the Space** named "SEO Audit Stage" on the P&R master Design Engine contract (paper #FBFAF7, ink #1E2B24, green #234434 as the ONE accent, Cormorant Garamond display + DM Sans body, 16px cards, approval/preview card + live stat tiles + empty state patterns, one obvious next tap). Run the gates: two-pass critique, screenshot 5-width finish gate, WCAG checklist, axe-core on the rendered page.
3. **Build the data model** exactly as `SCHEMA.md` — businesses, audits, claim_checklists, jobs, finder_runs, finder_results, outreach_drafts, video_reviews, the replication table, and the replication tables with this kit's manifest stored at build time.
4. **Build the action surface** — the full in-Space action list in `SCHEMA.md`, with the 5 gateway actions (`queue_audit`, `get_audit`, `queue_video_review`, `get_video_reviews`, `generate_fix_prompt`) exposed as the gateway subset. Home screen: ONE input only (business name + city, OR a website URL, one field). The Run button reads "Run audit — 1 credit · your BYOK key": audit generation is a P&R call on the user's already-saved BYOK / P&R key at 1 credit per call, charged at claim and auto-refunded on failure — there is NO key-connection step, record, or gate in the Space. First queue dispatches the executor on submission.
5. **Wire the executor** exactly as `EXECUTOR.md` (30-minute cadence backstop, owner `space:seo-audit-stage`, `drainExecutorQueue`; run-on-submission dispatch is primary). A Space whose executor is not wired is a dead Space — do not report done, and run one live proof audit (real business input in -> real scored audit read back on the Space's own record).
6. **Wire the Replicate button**: header, top-right, labeled **⧉ Replicate**, mobile-visible (header wraps, never clipped). Panel renders ONLY from the stored replication manifest (skills, KEYS rows names-only, actions, schema summary, executor note, giver/receiver how-to) and carries **Copy Build Prompt** (this file, verbatim) and **Give to Muse** (`queueReplicationKit`). Write-back accepts only an https kit-page URL. Zero "Download Kit" wording anywhere.
7. **One verification per lane, live, before you report:** queue one audit and read the finished audit (score, grade, findings, enrichment) back · generate one fix prompt from that audit and read it back · queue one video review and read its status back · run one Finder search (or record its supporting-skill fallback as the lane off) · queue one replication kit job and read its status back. Report each with its read-back, not your intention.
8. **Setup report (close):** skills have / installed / missing-with-fallback · keys connected / skipped / unverified · lanes that stay off · every verification above with its result · anything Unverified, labeled. Then stop — git, kit page, and Whop are separate owner-approved steps after an independent Second Check.
