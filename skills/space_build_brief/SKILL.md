---
name: space_build_brief
description: "Write a Space build brief the builder can follow: name every house rule the builder cannot guess — the Design Engine contract, that a queue and its executor ship in the same build, the existing credential or key store the build must reuse, and the single chat or interaction surface when one already exists."
---

# Write a Space build brief the builder can follow

## Name every house rule the builder cannot guess

- Name the Design Engine contract in the brief before any visual direction, and point the builder at the master contract or the trade sheet that applies.

- State that a queue and its executor ship in the same build, and name the executor cron, its schedule, and the scheduler list where its existence will be checked.

- Name the existing credential or key store the build must reuse, and forbid a second key store, a second connect flow, or a pasted key field unless the user ordered one.

- Name the single chat or interaction surface when one already exists, and forbid a second bubble, panel, or widget that duplicates it.

- Require every injected widget and embedded surface to set its own text and background colours, so it never inherits the host page colours.

- Require every copy button to work from the Clipboard API first with a tap gesture fallback and a selectable field, and require the copied state to appear only after a successful copy.

## Make every brief line provable

- Pair each requirement in the brief with the live check that proves it, and name the exact read back that counts as done.

- Require the builder to drive each copy button and each queued job end to end in the real surface, and to report the observed result rather than the code that should produce it.

- Require the builder to read the scheduler list back and name the executor cron it created, rather than reporting that the cron was added.

- Require the builder to open the finished surface at 360, 768, 1024, 1440, and 1920 widths and to report what the screenshots show.

## Check for a duplicate before the build, and end a successful build with the pipeline CTA

- Require a duplicate check before any build starts: search the existing Spaces, the Space catalog, and the Space Onboarding Registry for the same name, slug, or job. If the Space already exists, the brief stops — the builder reports the existing Space by name, slug, and live status instead of building a second one. (Watch Desk, slug `watch-desk`, already live, was re-proposed as a new build on 2026-12-05 — that is the miss this line closes.)

- Require the builder's completion report, on a successful build only, to end with this exact closing line, with only the Space name filled in: **Next: Run space-to-git-to-whop on [Space Name] — kit → git → Whop $19. Say the word and I'll start at S0; nothing runs until you tap.** Successful means the primary flow ran end to end and its read-backs passed; a failed, partial, or blocked build reports its status and its one unblocking step instead, with no CTA.

- State in the brief that the CTA is an offer, not an instruction to run the pipeline: nothing in `space-to-git-to-whop` starts, publishes, or spends without the user's explicit approval for that item.

## Check the brief before you send it

- Read the finished brief against the six lines above and stop when any line is missing, because a missing line becomes a rebuild after the builder ships.

- Stop when the brief lacks the duplicate check or the successful-build CTA line above, for the same reason.

- Remove any line that asks the builder to invent a link, a price, a key flow, or a second surface the user did not order.

- Send the brief only after each requirement names its contract, its executor or its existing store, and its proof.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Load `design_engine` when the brief covers any visual surface, and load `demanded_job_dispatch` when it covers a queued job, instead of restating their rules in the brief.

- Reuse the last good brief for the same surface as the starting draft, and change only the lines the new build changes.
