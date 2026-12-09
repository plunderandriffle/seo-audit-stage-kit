# EXECUTOR — SEO Audit Stage

One executor cron: `seo-audit-stage-executor`, owner `space:seo-audit-stage`, every 30 minutes. Its scheduled action is `drainExecutorQueue` on the Space slug `seo-audit-stage` (space_action execution, empty args), timezone America/New_York. A replicated Space without this executor is a dead Space — wire it in the same build.

Cron definition (from the house cron file `seo-audit-stage-executor__interval@30m.md`):

- id: `seo-audit-stage-executor`
- enabled: true
- owner: `space:seo-audit-stage`
- execution: kind `space_action`, slug `seo-audit-stage`, action `drainExecutorQueue`, args {}
- mode: task
- schedule: kind interval, timezone America/New_York, every 30m
- delivery: []

How the lane actually runs (from the Space's own record): jobs start on submission — every job-creating action dispatches the executor immediately after inserting its job, so audits, finder searches, video reviews, report shares, expert reports, and replication kits normally start at once. This 30-minute cron is BACKSTOP ONLY: `drainExecutorQueue` sweeps anything a submission dispatch missed or deduped against a running executor. Jobs drain FIFO across all kinds (audit, soft_close, replication_kit, finder, outreach_draft, outreach_send, find_accounts, video_review, report_share, expert_report) and the executor writes results back through the record* actions. Outreach sends exist only as `outreach_send` jobs created by the owner's per-item Approve & Send tap — the executor never sends a draft on its own.

Per audit job, the executor: resolves the one input, enriches the business from Google Places (anything Places does not return is stored null and rendered "not measured" — never invented), runs the seo-gaps 50-check scanner (verified facts and measured evidence only; limited mode when a site blocks the fetch), settles the 1-credit BYOK charge at claim on the user's existing saved P&R key and the auto-refund on failure, and writes the result back via `recordAuditResult` (failures via `recordJobFailure` with the exact reason). If the user's existing key is unavailable at run time, the job fails with the plain reason and the credit refunds — never substitute a house key.

Transient errors: wait ~60s, retry up to 3x; a recovered call counts as success; never blindly retry a write whose outcome is unknown — read back first. (Standard retry, from the cron file: if any Space action call fails with a transient error — "space worker overloaded", "space worker closed", a timeout, or a provider 5xx — wait about 60 seconds and retry the same call, up to 3 attempts total; only if all attempts fail is that step blocked — note the exact error in the run log/report and move on to the next independent step instead of aborting the whole run.)

Replication kit jobs: they queue in the Space and are assembled by the owner's Muse via queue + write-back (see BUILD-PROMPT.md Step 2, item 6).
