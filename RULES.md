# YouTube Channel Growth & Daily Audit Rules

These rules apply uniformly to **all** connected YouTube accounts, including any new accounts added in the future.

## 0. Monetization Groups (Zero-Investment Sprint to Jan 31, 2027)
Group all accounts in every daily report and `NEXT_DAY_PLAN.md` by realistic monetization chance by **January 31, 2027**:
- **Group 1 — High Chance (`tier1_high`, Primary Focus):** `Wild Wonder's Daily` (`@wildwondersdaily_suraj`) and `UnsolvedScience_Suraj` (`@unsolvedscience_suraj`).
- **Group 2 — Medium Chance (`tier2_medium`, Fix Blockers):** `Wealth Wise` (`@wealthwise_suraj`), `surajsumansuraj` (`@surajsumansuraj-f5b`), and `Surajthoughts` (`@surajthoughts`).
- **Group 3 — Early Stage (`tier3_early`, Post-Jan 2027):** `fifalife` (`@fifalife-suraj`), `The Wealth Lab` (`@thewealthlab-suraj`), plus Facebook/Instagram cross-posting support (`@suraj_suman_suraj`, `Psychology Simplified`, `Miko`).
- Keep all workflows and recommendations **zero-investment (\$0)** using local scripts, YouTube RSS, GitHub Actions free tier, and Meta Graph API.

## 1. Dynamic Account Discovery
- On every daily check, discover all connected YouTube accounts dynamically via Zapier (`list_zapier_connections` with `selected_api: "YouTubeV4CLIAPI"`).
- Never skip an account or hardcode a fixed account list. Any newly connected YouTube account automatically follows these same rules.
- If any connection is marked stale or expired, flag it clearly in the daily report so the user can reconnect it.

## 2. Daily Metrics to Check (Per Account)
For each connected YouTube account (using its `connection_id`):
1. **Channel Overview**: Total subscribers, total views, video count (`youtube_find_channel`).
2. **Recent Videos**: Latest uploaded videos and their view counts (`youtube_find_video`).
3. **Views & Retention Analytics**: Pull YouTube Analytics reports (`youtube_get_report`) for the last 7 days and 28 days (views, estimated minutes watched, average view duration, average view percentage / retention, and top/bottom performing videos).
4. **Trend Comparison**: Compare today's metrics against the most recent prior report in `reports/` (if available).

## 3. Next-Day Plan & Result-Driven Adjustments (Per Account)
For every account, use today's views and retention results to adjust tomorrow's plan:
- **Evaluate Yesterday's Plan**: Check `NEXT_DAY_PLAN.md` (if it exists) and compare what was planned vs. what happened in today's results.
- **Titles & Thumbnails (CTR / Views)**: Flag recent videos with below-average views and specify exact title/thumbnail changes for tomorrow.
- **Hooks & Pacing (Retention)**: Flag videos with low average view duration or retention percentage and specify concrete fixes for the next upload (e.g., stronger 0–15s hook, cutting slow intros, pattern interrupts, end-screen/playlist linking).
- **Content Double-Down**: Highlight the top-performing video/topic and specify 1–2 follow-up video ideas or Shorts spin-offs to schedule next.
- **Next-Day Schedule & Posting Changes**: Set the exact next-day posting time, format, and priority action items for each account based on audience activity.
- **Content Cadence & Audience Language**: Target **1 Short per day** and **3 long-form videos per week** per channel, adapting topics and formats to audience performance and using **Global English** across titles, descriptions, and scripts.
- **Branding & Logo Requirement**: Every uploaded YouTube video, Short, and social/Facebook post across all accounts must include the channel/brand logo.

## 4. Safety & Output Format
- **Read-only audit**: Do not automatically edit video titles, thumbnails, or upload videos without explicit user approval.
- **Daily Report & Next-Day Plan**:
  - Save the full multi-channel report to `C:\Users\KINGSURAJSUMAN\.gemini\antigravity\scratch\youtube-channel-growth\reports\YYYY-MM-DD.md` (using the current local date).
  - Save/overwrite the rolling next-day action plan to `C:\Users\KINGSURAJSUMAN\.gemini\antigravity\scratch\youtube-channel-growth\NEXT_DAY_PLAN.md` so tomorrow's 9:00 PM run can evaluate it and adapt.
- Include a concise executive summary across all accounts at the top of the report, followed by a dedicated section (Results + Next-Day Plan) for each account.

## 5. Instagram Growth & Daily Audit (`@suraj_suman_suraj`)
- On every daily check, also discover connected Instagram Business accounts (`list_zapier_connections` with `selected_api: "InstagramBusinessCLIAPI"`) and pull profile stats and recent media for `@suraj_suman_suraj` (`17841435220041258`).
- Track likes, comments, and posting times, prioritizing the **Daily Morning Prayer** series in the **9:30 AM – 10:30 AM IST** window, with `"Type 'Amen' in the comments 🙏"` CTAs, clean faith hashtags, and channel/brand logo branding.
- Include a dedicated Instagram section (Results + Next-Day Prayer Reel Plan) in the daily report and `NEXT_DAY_PLAN.md`.
