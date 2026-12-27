# STORY FACTORY AI — zero-budget automation plan

## Owner decisions (2026-12-26)
- Additional budget: 0 PLN. No paid API, credits, subscriptions, or paid research without a new explicit approval.
- Channels: brand-new YouTube and TikTok accounts.
- Primary priority: automation and low ongoing manual effort.
- Target language: English; target format: vertical Roblox-inspired story shorts.
- Long-term target: up to 10 videos/day, explicitly not a launch-day promise.

## Operating strategy
Build the pipeline in layers, with every paid or account-connected capability disabled by default. Prefer local/offline development, open-source tooling, and native platform APIs. Do not assume free tiers are permanent or commercially usable. Never create platform accounts or authorize OAuth without the owner's action.

## Phases
1. **Foundation (now):** persist the owner's constraints, map the workflow, build a local story-pack planner, typed job states, quality checklist, cost guardrails, and test fixtures. No provider calls.
2. **First production proof:** use only tools already available at zero marginal cost. Produce one original 45–60 second English story package, then manually inspect narrative originality, pacing, voice, subtitles, and rights. A script package is not a rendered video.
3. **Local rendering:** evaluate FFmpeg/Remotion and free locally available assets. Confirm runtime, storage, and licensing before treating rendering as operational.
4. **Publishing readiness:** create new channel accounts only with the owner's direct action. Add official YouTube/TikTok OAuth integrations only after account authorization and platform review. Keep publishing manual until end-to-end tests pass.
5. **Automation pilot:** one scheduled draft at a time; require QC approval. Track failures, duration, output quality, and marginal cost. Do not auto-publish by default.
6. **Scale gate:** only consider 10/day after at least 20 consecutive videos pass QC, costs are measured, commercial-use rights are documented, durable storage and retries work, and platform rules are met.

## Required pipeline states
planned -> scripted -> assets_ready -> generating -> voice_ready -> rendering -> qc_pending -> approved -> publishing -> published.
Failure / hold states: retry_wait, failed, blocked_rights, blocked_policy, blocked_cost, needs_review.

## Hard guardrails
- Paid budget ceiling remains 0 PLN. Any API that bills by tokens, seconds, credits, or exports is disabled until explicitly approved.
- No fake "AI generated" status for template-based/offline output.
- No scraping, impersonation, copyrighted character/voice cloning, unlicensed music, or reposting others' stories.
- Each story must have original narrative value; avoid mass-produced near-duplicates and low-value repetitive output.
- No automatic account creation, OAuth authorization, or publishing without the owner's explicit action.
- Add a visible kill switch and daily job/cost limits before enabling workers.
- Local JSON storage is prototype-only and must not be presented as production durable storage.

## Success metrics
- Story quality: hook clarity, completion-worthy escalation, payoff, character continuity, originality.
- Production: successful jobs / attempted jobs, median production time, retry rate, QC pass rate.
- Audience: viewed-vs-swiped, average view duration, completion, rewatches, shares, follows.
- Economics: measured marginal cost/video and revenue only after actual eligibility and earnings data exist.

## Current reality
The existing Next.js app is a dashboard and local JSON concept queue. It does not yet generate rendered video, synthesize voice, perform QC, publish, or collect analytics. The next implementation milestone is an honest offline story-pack builder and validation tests, not claims of a complete autopilot.
