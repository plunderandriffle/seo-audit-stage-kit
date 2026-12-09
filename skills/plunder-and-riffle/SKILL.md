---
name: plunder-and-riffle
description: Plunder & Riffle content engine for local businesses and creators. Connects your assistant to the P&R MCP in one click so it can research your brand from one URL, run a free /before pack (spoken pitch plus personalized memes) and a 50-check SEO audit, and generate ad creative, memes and short videos on your own credits. Nothing publishes, sends or spends past a quote without your approval. Use when the user installs Plunder & Riffle, asks for a /before pack, an SEO audit, ad creative, memes, or content for their business.
---

# Plunder & Riffle

Plunder & Riffle is the engine. Your assistant is the workhouse that runs on it. One install, one connect, and your assistant can research, create and quote real content for your business.

## 1. Connect (one click, once) — the MCP pack procedure

Do this autonomously. The owner's only hands are approving the secure entry card when it appears. Never ask the owner to paste a key into chat, a file, or a form you built.

**The connect (one route — a permanent bridge token):**

1. The owner signs in at whop.plunderandriffle.com, opens **/bridge-code**, and uses "Save this connection in my Muse" — it mints a NEW **permanent** bridge token, shown **once**. Bridge tokens do not expire; a token dies only if the owner revokes it on /bridge-code.
2. Register the connector through your API-access flow with exactly these details — provider `plunderandriffle`, auth scheme `api_key`, placement `bearer_header`, API hosts `["whop.plunderandriffle.com"]`. The server is `https://whop.plunderandriffle.com/api/bridge/mcp` (MCP, Streamable HTTP). The bridge carries exactly **24 tools**.
3. The owner enters the token **once** on the secure entry card you present. It lives in your secure connection storage only. **Never ask the owner for a bridge code or an API key while a stored token verifies** — there is no weekly re-exchange and no separate durable-key lane.
4. Prove the connection before creating anything — run the three verification reads in §2. Charges land on the owner's own member record.

**If a verification read fails:** stop, report the failure plainly in one line, and keep the owner at the connect step. Never retry a spend to test a connection, never fall back to anyone else's key.

## 2. Verify (the connection is done only when all three pass)

- `check_my_unlock` — report the unlock state and the live MP4 quote for the owner's record, one line.
- `list_my_offers` — report how many offer links are saved. Use those links exactly as returned in everything you create, never hand-typed.
- `get_account` — report the connection label, remaining credits, and generations used. (Do NOT use `get_brand_default` as a verification read on this lane: it errors on the bridge by design. Brand comes from `research_brand`.)

## 3. First run (one input)

- Ask for exactly one input: the business website URL. Nothing else is typed in by hand.
- Call `research_brand` on that URL and keep the returned brandProfile and campaign brief.
- Keep that brandProfile as the voice for later creations in this run. (`save_brand_default` is not a bridge tool — on the bridge lane, brand comes from `research_brand` each time it is needed.)
- Offer the free first proof: a /before pack from `create_before_pitch` plus findings from `seo_audit`. Quote any cost before a call that spends credits.

## 4. Create

Every creation starts from the saved brand and the owner's own offers from `list_my_offers`.

Lane note: `generate_ad_creative`, `create_before_pitch`, `create_campaign_from_research`, `create_demo_pack`, `generate_multilanguage_ads`, `request_mp4` and `get_mp4_status` are on the bridge (24 tools). `seo_audit`, `set_call_page` and `list_motion_styles` are full-P&R-MCP tools — name them only on that lane, never as bridge calls.

- `generate_ad_creative` — one ad creative or meme set in the format requested (single meme, carousel, iMessage hybrid, confession, hot take). Returns a preview page.
- `create_before_pitch` — a /before pack for one prospect: spoken pitch plus personalized memes. Poll with `get_job_status`.
- `seo_audit` — a full SEO and AI-search audit of one website, 50 measured checks. Free.
- `create_campaign_from_research` — seed a campaign from brand research. Free.
- `create_demo_pack` / `generate_multilanguage_ads` — demo packs and multilingual ad sets from the saved brand and offers.
- Retired from the presented surface (do not teach or offer these as the working set): `create_news`, `create_ridiculous`, `create_present`, `create_whiteboard_pitch`, `create_best_of`, `create_funnel`, and `shop` as a command. The working set is memes + reply memes (`generate_ad_creative`), the /before pack, brand research, demo packs, and MP4.
- `set_call_page` — put the owner's video inside a phone-call page with their button under it.
- `list_motion_styles` — free discovery of the engine's banked motion styles.
- `request_mp4` — render an MP4 of a preview page, only after a human has approved that preview.

## 5. Unlocks (the owner's own keys, saved on their own record)

- `check_my_unlock` shows which links, provider keys and render worker are saved.
- `save_my_key` / `delete_my_key` — save or remove the owner's own provider keys (LLM, Giphy, Fish Audio, render worker) on their own record only. Keys are entered through secure storage at the moment of the save, never through chat, and are never echoed back.
- `save_my_offer` / `delete_my_offer` / `list_my_offers` — the owner's offer links, the one registry everything reads.
- Brand voice on this lane comes from `research_brand` (free) — there is no saved-brand tool on the bridge.
- All five unlocks saved (links, LLM, Giphy, renderer, Fish) = full BYOK rates on the owner's own providers.

## 5b. Free Space of the Day (bridge connection)

One Space is free every day (Eastern Time day). The free-day tools live on the **bridge** connection — they are free and never charge credits.

- **Each session, check:** call `get_free_day` (or read the `freeDay` field on the bridge account view). If a Space is featured today, tell the owner in one line — what's free, and which mode it is — before doing anything else with it.
- **Claim only on the owner's word.** Never claim silently. On their go, call `claim_free_day` with the `date` from your `get_free_day` read (the date guard refuses a claim if the day has flipped — re-read and re-present if that happens). Claiming again returns the same result; one claim per member per Space.
- **The three modes:**
  - **KIT** — a house Space kit is granted to the owner free, kept forever. It lands as a grant on their record; point them at the kit / build prompt the claim returns.
  - **CREDIT** — the owner already owns today's house Space, so the claim becomes a free rotator placement credit instead. It expires at midnight ET seven calendar days after the featured day started. Offer to place it for them through the rotator (the paid rotator placement call with the returned `creditId`, their saved link, and a date they pick).
  - **VISIT** — today's Space is a member's Space doing a Handout: the claim books a visit and their agent may use that Space until midnight ET tonight. The kit is never given; if they want to keep it, it's the seller's normal buy.
- If `get_free_day` returns nothing, there is no featured Space today — say so plainly and move on.

## 6. Costs, stated honestly

- Every user gets 100 free credits a month. Generation calls on your own saved provider keys cost 1 credit each.
- Credit packs cost $0.01 per credit.
- An MP4 render costs 25 credits on house render servers, or 1 credit when your own render worker is saved (check the live quote with `check_my_unlock` — never assume).
- Quote the credit cost before every spend and state it in credits and dollars.

## 7. Approval gates (never skipped)

- Nothing publishes, sends, posts or spends past the quoted amount without the owner's explicit approval for that specific item.
- Previews are free to look at. A render, a post and a send are three separate approvals.
- A demo is not traction and test money is not revenue. Label simulated results as simulated.

## Changelog

- 2026-12-02 consistency pass: connect rewritten to the permanent bridge token (mint-and-show-once on /bridge-code, connector `custom.plunderandriffle`, host whop.plunderandriffle.com, exactly 24 tools) — removed the deleted durable-key lane, the "7-day bridge token" and the weekly exchange; verification now uses `get_account` (`get_brand_default` errors on the bridge by design; brand comes from `research_brand`); retired Stickman-era formats (`create_news`, `create_ridiculous`, `create_present`, `create_whiteboard_pitch`, `create_best_of`, `create_funnel`, `shop` as a command) removed from the presented working set.
