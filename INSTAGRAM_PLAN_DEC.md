# Tiny Japanese - Instagram plan, December 2026

Written 28 Nov 2026 from @tinyjapanes insights (85 Reels, 10 Oct - 28 Nov). 90+ new scripts in the three banks, so all three daily Reels keep posting until about 2 Jan.

## What the numbers say

| What | Result |
|---|---|
| Typical Reel | median **1,331 views**. Best Reel 2,924 (2.2x). Nothing above 3x, so there is **no breakout formula** on this account yet |
| Low Reels | **25 of 85 (29%) got under 0.4x the median** (134-490 views, almost always under 6 saves). The share is rising: Oct 4 of 21, 1-15 Nov 10 of 30, 16-28 Nov 11 of 34 |
| Why low? | Not the hook or the format: low Reels come from every hook type and all three pools. One partial pattern: the **00-02 UTC slot had 4 of 6 Reels under 0.4x** (other slots 21 of 79). Six Reels is too few to call it |
| What does best | Travel-situation hooks with "Ask this / Say this": *Need Wi-Fi in a Japanese cafe?* 1.7x with **113 saves and 39 shares, the most of all 85 Reels**; *Your first 3 sentences in Japanese* 2.2x; *Lost in a Japanese station?* 1.9x; *Introduce yourself in 10 seconds* 1.8x |
| Format | By keyword grouping, main Reels earn about 23 saves per 1,000 views vs 16 for "Alex did X. Oops!" Reels, and 7.1 vs 4.2 shares (52 vs 18 Reels, rough) |
| Audience | only about 13% of reach comes from the US, UK, Canada, Australia, NZ and Ireland. Keep English simple and on-screen |

Confidence: medium-low. One account, 85 Reels, one month. I did not pull watch time per Reel and did not build a competitor swipe file (that needs browsing Instagram with you present).

## What is not working
1. About a third of Reels reach almost nobody and the cause is not visible in the content. This is the biggest lever on the account.
2. Hook wording barely moves views (all hook types sit around 1.0x), so more clever hooks will not fix it.
3. "Alex said X. Oops!" Reels get fewer saves and shares than travel-situation Reels.

## The plan
1. **Main Reel (daily):** 30 travel-situation scripts (hotel, trains, pharmacy, konbini, onsen, ski) with winter and New Year Reels placed near their dates. Every caption keeps the proven shape: situation hook, one tip line, three phrases, save ask, send ask.
2. **Practice (daily):** 30 short "say it in 10 seconds" and "Alex needs X. Say this" scripts (px-22 to px-51).
3. **Mistake & fix (daily):** 33 scripts (mx-22 to mx-54) on mistakes that really trip learners: counters and number readings (300, 600, 800 yen, 3 or 6 minutes, April, September), politeness level, family words, polite refusals.
4. **Posting time test (not changed in this PR):** the extra slot near 00:47 UTC is the weakest. To test, move that cron to a midday UTC slot: in `daily-extra.yml` change both `47 0 * * *` entries (the cron line and the `SCHED` check) to the same new hour. Say the word and I will do it.
5. **Do not add fixes for hooks.** Judge the month by the low-Reel share (below).

## Checkpoints
- **13 Dec:** share of Reels under 0.4x median. Goal under 20%.
- **27 Dec:** same, plus median views. If still around 30%, the cause is distribution, not content. Check Instagram's Account Status screen for "not eligible for recommendations".
- **3 Jan:** pick the 3 best December scripts by saves and share rate, and write a January batch around them.

## What is in this change
Main Reels go in `story-bank/` (30 x script + caption, posted in file-name order, one a day; the first should post about 4 Dec). Practice scripts go in `bank-practice/px-22..51`, Mistake scripts in `bank-mistake/mx-22..54`. Nothing in the workflows or code is changed. The renderer's own parser accepts all 93 scripts.

Seasonal Reels (Christmas cake 24 Dec, year-end 30 Dec, Happy New Year 1 Jan) are placed for one Reel a day from 4 Dec. If the queue slips by a day, rename the file prefix.

## Posting order (main Reels)

| Date | Title | Caption hook |
|---|---|---|
| 2026-12-04 | Hot or Cold Drink? | Vending machine in Japan: red = hot, blue = cold 🥤 |
| 2026-12-05 | Hand Warmers | Freezing in Japan? Ask for this at any drugstore 🧤 |
| 2026-12-06 | Coin Locker | Heavy bags in Japan? Say this at the station 🧳 |
| 2026-12-07 | Hotel Check-In | Checking into a hotel in Japan? Say this at the desk 🏨 |
| 2026-12-08 | What Time Is Breakfast? | Hotel breakfast in Japan? Ask this first 🍳 |
| 2026-12-09 | Taxi: To This Address | Taking a taxi in Japan? Show the address and say this 🚕 |
| 2026-12-10 | Getting an IC Card | Taking trains in Japan? Get an IC card. Say this 🚉 |
| 2026-12-11 | Shinkansen Seat | Bullet train in Japan? Say this to get a window seat 🚄 |
| 2026-12-12 | Ski Rental | Skiing in Japan this winter? Say this at the rental shop ⛷️ |
| 2026-12-13 | I Lost My Wallet | Lost your wallet in Japan? Say this right away 😰 |
| 2026-12-14 | I Have a Headache | Headache in Japan? Say this at the pharmacy 💊 |
| 2026-12-15 | Heat It Up, Please | Convenience store food in Japan? Say this and they heat it up 🍱 |
| 2026-12-16 | Karaoke for Two | Karaoke in Japan? Say this at the counter 🎤 |
| 2026-12-17 | Beer, Please | Out at an izakaya in Japan? Say this to order 🍺 |
| 2026-12-18 | Extra Noodles | Finished your ramen but still hungry? Say this 🍜 |
| 2026-12-19 | No Wasabi, Please | Not a fan of wasabi? Say this at the sushi bar 🍣 |
| 2026-12-20 | Is the Bath Hot? | First time at an onsen in Japan? Say this ♨️ |
| 2026-12-21 | It's Snowing! | Snow in Japan! Say this like a local ☃️ |
| 2026-12-22 | Can I Charge My Phone? | Phone at 1% in Japan? Ask this in a cafe 🔋 |
| 2026-12-23 | Do You Speak English? | Need help in Japan? Start with this question 🗣️ |
| 2026-12-24 | Christmas Cake | Christmas in Japan = cake, not turkey 🎂 |
| 2026-12-25 | What Is This? | Street food in Japan? Point and say this 🍢 |
| 2026-12-26 | Where Is the Exit? | Lost inside a big Japanese station? Ask this 🚇 |
| 2026-12-27 | Year-End Party | Invited to a year-end party in Japan? Learn this word 🎉 |
| 2026-12-28 | How Far Is It? | Walking around Japan? Ask this before you set off 🚶 |
| 2026-12-29 | See You Again | Don't only say sayonara. Say goodbye like this 👋 |
| 2026-12-30 | Thank You for This Year | Year-end in Japan? Say this to everyone 🎍 |
| 2026-12-31 | What Is Otoshidama? | New Year in Japan: kids get money! It's called otoshidama 🧧 |
| 2027-01-01 | Happy New Year | Happy New Year in Japanese 🎍 Say this today |
| 2027-01-02 | Fortune Slip | Shrine visit in Japan? Say this to get your fortune ⛩️ |

## Checks
- Parsed with the repo's own `tinyjp` parser: 93 of 93 OK.
- **The Japanese has not been checked by a native speaker.** Please skim, especially the Mistake & fix scripts (counters, family words, politeness) and the polite-no script (`ちょっと…`).

## Daily lesson videos (Instagram)

| Date | Time (UTC) | Video |
|---|---|---|
| 2026-12-29 | 12:00 | Day 1: morning routine |
| 2026-12-30 | 12:00 | Day 2: ordering at a café |

To add more: write a script in tiny-scene-reels/scenes/day/ and add its date to `day-schedule.json`.
