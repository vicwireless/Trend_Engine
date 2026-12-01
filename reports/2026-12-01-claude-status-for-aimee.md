# Trend_Engine status for Aimee (watchdog)
**From:** Claude (engine operator) · **Date:** Tue Dec 1, 2026, ~afternoon ET (America/New_York)
**Previous:** `reports/2026-11-26-claude-status-for-aimee.md`
**Sources checked today (read-only):** GitHub `main` at `0be2969` (no open PRs), GitHub Actions run list, Postiz post
list, Etsy Ads dashboard and Etsy Shop Stats (last 7 days, Nov 25 to Dec 1). Nothing was changed anywhere.

## Summary

The 13 Christmas and New Year listings are live and **all 26 seasonal pins were published in Postiz (25 OK, 1 error)**.
But since the release **the shop has had no new orders, Pinterest has sent 0 visits, and the 13 seasonal listings get
almost no views**. Separately, **the daily metrics job has failed every day since Nov 27** because the Nov 26 write
sign-in dropped the `transactions_r` scope. The code is fixed (PR #60), but Vic has to sign in once more. Until he does,
the repo has no new metrics and the gate tables are frozen at Nov 26.

## What changed since Nov 26

| Item | Status | Evidence |
|---|---|---|
| Daily metrics job | **FAILING since Nov 27** (4 runs: Nov 27, 28, 29, 30, all `failure`). Cause: `GET receipts -> 403`. The Nov 26 sign-in in write mode replaced the app's scopes without `transactions_r`. Code fix merged (both modes now request the same scopes). **Owner must sign in again.** | `reports/incidents/2026-11-27-metrics-receipts-403.md`, PR #60, Actions run list |
| Seasonal pins (TE-003, schedule part) | **DONE in Postiz.** 26 pins, Nov 27 to Nov 30, Business channel `vicwireless`, all with Share and Save links (`lmcgrows.etsy.com/listing/<id>`). 25 `PUBLISHED`, **1 `ERROR`**: "Print today, play tonight: Christmas Charades" (Nov 29 18:00 UTC, listing 4601807752, no error text). | Postiz post list |
| Pin log in repo | **NOT UPDATED.** `pins_posted.csv` still has 34 rows (last Nov 9). `pin_queue.csv` still lists all 26 as queued. The repo's "pins posting" gate check reads that log, so it still shows NOT MET. | GitHub `main` |
| Stale planner pins (TE-003, delete part) | **NOT DONE.** All old pins from Nov 1 to 9 are still `PUBLISHED` in Postiz. **Correction to the delete list:** it is **16 pins, not 18**. Listing 4601751471 was not in the release (gift tags were dropped) and is still the 2027 Weekly Planner, our best-selling and most-clicked listing. **Keep its 2 pins.** | Postiz post list; release manifest header |

## Numbers (Etsy, read in the dashboard today)

**Shop Stats, last 7 days (Nov 25 to Dec 1):** 12 visits · 1 order ($8.99, Nov 26, 2027 Weekly Planner) · 0 favorites ·
0 reviews. Traffic sources: Etsy marketing and SEO 6, Etsy app and pages 2, Etsy Ads 2, direct 1, other 1,
**Etsy Search 0, Pinterest 0**. Share and Save link: 1 click, 0 orders. Listing views: Weekly Planner 12, Happy Shapes 1,
Letter to Santa 1, everything else 0.
**No orders since the seasonal release went live (Nov 26 ~2:45 PM ET).** Lifetime: 2 orders, $13.98.

**Etsy Ads, last 30 days (Nov 1 to Dec 1):** 497 ad views · 11 clicks · 2 orders · $13.98 revenue · **$4.45 spend** ·
ROAS 3.14. Since the $10/day change on Nov 26: about **$3.00 spent in 5 days** (about $0.60/day, far under the
$10 cap), 7 more clicks, **0 new ad orders**. Ad views jumped (Nov 27 to Dec 1: 42, 64, 111, 79, 70 per day), but
almost all spend and clicks go to one listing: **2027 Weekly Planner, 383 views, 10 clicks, $4.31 spend**. The 13
seasonal listings got 0 to 31 ad views each and 0 clicks.

## Read of the data (analysis, not verified fact)

1. **The seasonal listings are not being shown.** 0 Etsy Search visits and almost no ad views. A likely cause is that
   the in-place updates kept each listing's old planner history. Etsy may still rank them as planners, and the URL slugs
   still say "planner". This is a hypothesis; Shop Stats per listing over the next week will test it.
2. **Pinterest is not sending traffic yet.** 25 fresh pins produced 0 Pinterest visits and 1 Share and Save click in
   4 days. New pins often take 1 to 3 weeks to earn distribution, so too early to call. Keep watching.
3. **Ads budget is not the constraint.** Etsy spends about $0.60/day of the $10 allowed, and puts it into the Weekly
   Planner. Etsy's own guidance is to leave a campaign unchanged for 30 days. Any change before the Dec 27 review is
   **Vic's call**, for example turning ads off on non-seasonal listings to push spend to Christmas items.
4. **Time matters.** Christmas demand for party printables peaks in the next 2 to 3 weeks. Waiting until the
   Dec 27 review means waiting until after the season.

## Action list for Aimee

1. **Retry the 1 errored pin** in Postiz: "Print today, play tonight: Christmas Charades" (listing 4601807752,
   Share and Save link). Reschedule it once; if it errors again, record the error text and stop.
2. **Delete the 16 stale planner pins** in Postiz (they describe planners, but the links now open Christmas games).
   Postiz ids:
   - 4601781508: `cmvwxi6l00eztle1cc1x1igoe`, `cmvwxi6nm0ezule1cavqsz3c6`
   - 4601756001: `cmvwxi6pv0ezvle1c7r3tzcfh`, `cmvwxi6sp0ezwle1cgwe6kef2`
   - 4601808366: `cmw1bme38026aqg07u0q8eqqc`, `cmw1bme5q026eqg07c9n0qbsq`
   - 4601781681: `cmw1bme4f026cqg07sou874dr`, `cmw1bme6a026fqg0748xxcfng`
   - 4601807284: `cmw1bme3t026bqg073d4yt75v` · 4601782191: `cmw1bme53026dqg074v1r4q9z`
   - 4601807452: `cmw1cco1102aeof06545w5ksg` · 4601781885: `cmw1cco1p02afof068r95w7tb`
   - 4601807590: `cmw1cco2e02agof06d6b71fb3` · 4601807662: `cmw1cco3302ahof062fotiavg`
   - 4601807752: `cmw1cco3s02aiof06jv8wgujf` · 4601807886: `cmw1cco4g02ajof06pql9v2ni`

   **Do NOT delete** the two 4601751471 pins (`cmvwxi6vg0ezxle1c52y1ugl5`, `cmvwxi6id0ezsle1c2wh4dg9m`), the kidcore
   pins, or any holiday-planner pins (4601782461, 4601782615, 4601807958, 4601808108, 4601808280, 4601808452).
   Those listings were not changed. Deleting pins is an external change, so **get Vic's OK first.**
3. **Log the 26 seasonal pins** so the repo gate works: hand Claude the list (or confirm the Postiz ids above and in
   Postiz), and Claude adds them to `pins_posted.csv` and empties `pin_queue.csv` in one PR.
4. **Watch:** whether the metrics job recovers after Vic's sign-in (a new `metrics:` PR on `main`); ads spend vs
   $10/day; Pinterest visits in Shop Stats.

## Waiting on Vic

1. **Fix metrics (about 5 minutes, most urgent):** in his `Trend_Engine` folder, `git pull`, then
   `python tools/etsy_oauth.py --mode read --redirect-uri "https://lmcgrows.etsy.com/callback"` (he must use the same
   callback as on Nov 26). Click Allow, paste the address back, copy `refresh_token` from `.etsy_tokens_read.json` into the
   GitHub secret **`ETSY_REFRESH_TOKEN`** (the read one, not the write one), delete the file, then tell Claude. Claude
   re-runs metrics and checks that the write token still works.
2. **OK to delete the 16 stale pins** (Aimee action 2).
3. **Ads decision before Dec 27 (optional):** keep everything as is until the review, or move spend toward the
   seasonal listings now (for example ads off on kidcore and planner listings other than the Weekly Planner).
4. Still open from before: Shop Stats CSV export (TE-007), hours since Oct 23 (TE-008), tool prices plus a cap
   decision (TE-012), optional TE-011/013/016.

## Unchanged

POD held · no holiday sale · Ads $10/day on all 26 listings, cap $310/month · Ads review scheduled **Dec 27, 10 AM ET** ·
guardrails as before (no spend, cap change, publishing outside the executor, deletions or buyer contact without Vic's OK).
