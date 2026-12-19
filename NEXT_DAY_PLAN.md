# Next-Day Action Plan — 2026-12-20 (Sunday)

## Global Rules & Targets
- **YouTube Cadence:** **1 Short/day + 3 long-form videos/week** per channel (7 channels).
- **Language:** **100% Global English** across all YouTube titles, descriptions, scripts, captions, and all 9 Facebook Pages (including `Wealth Wise` / `WealthWise`).
- **Branding:** Channel/brand logo watermark on every upcoming Short, long-form video, Reel, and social graphic.
- **Peak IST Windows:** **9:30 AM, 1:30 PM, 6:30 PM, and 9:30 PM IST** (YouTube) and **9:30 AM – 10:30 AM IST** (Instagram Morning Prayer).
- **Safety:** Do not edit, delete, or upload on social platforms without explicit user approval.

---

## Priority Automation & Queue Fixes (Do First Tomorrow Morning)
1. **Fix `REACTION Video` Webhook (`01a28e07-e593-76b1-ab39-10193528bb02`):**
   - Two live runs failed today (`17:52` & `18:24 IST`) with `ZodError` (`videoUrl`/`title` undefined). Ensure the webhook caller sends valid JSON `{ videoUrl, title, description, tags }` or add a guard step for empty pings.
2. **Stop Duplicate / Uncleaned Uploads from Google Drive (`01a28e37` & `01a28db7`):**
   - **YouTube Drive Folder (`1qt0UVmpeC21AfTdVQEdD4kD7ND51SGeO`):** Strip `X shares · Y comments`, `X views · Y reactions`, `#reels`, and `ReCode Mind` from all **98/100** raw filenames before `01a28e37` runs.
   - **Instagram Drive Folder (`1Z2AJhpg6TxTGnB01sf7H3TwWiF6oeRw6`):** Remove duplicate clips (like `"6 Ethics of Life"`, posted twice today) and off-niche dating/breakup clips (`Blossom Heart` scrapes); keep only faith/prayer/gratitude Reels with clean captions.
3. **Fix `WealthWise` AI Prompt Language (`01a28d5a-6125-7daf-9642-c0c7afbcbd9c`):**
   - Update `WealthWise` Facebook Page prompt from Hinglish to **Global English** so tomorrow's 09:00, 14:00, and 20:00 IST posts match the Global English rule.
4. **Prevent Duplicate Draft/Live AI Posts on FB (`01a28d5a`):**
   - Ensure distinct angles across the 3 daily slots (e.g., `Miko` and `FootballFifa` repeated the same question between test/live runs).

---

## Per-Channel Next-Day Schedule & Specific Fixes (`2026-12-20`)

### 1. Instagram `@suraj_suman_suraj` (`17841435220041258`)
- **Schedule:** **9:30 AM – 10:00 AM IST** (Sunday Morning Prayer — historically top slot: Dec 13 Sunday prayer hit **711 likes / 63 comments**).
- **Format:** 25–30s vertical Prayer Reel with `@suraj_suman_suraj` logo overlay + sunrise/calm visuals.
- **0–3s Hook:** `"Sunday Morning Prayer 🙏 Stop scrolling and receive God's peace today"`
- **Caption & CTA:** `"Sunday morning prayer. 🙏 May peace, wisdom, and blessings surround your week ahead.\n\nType 'Amen' in the comments 🙏✨\n\n#MorningPrayer #SundayPrayer #DailyPrayer #FaithInGod #TrustGod #GratefulThankfulBlessed"`
- **Rule:** Skip generic quote cards and relationship Reels (which averaged ~2.9 likes); remove literal `"` quotes from bio when updating profile.

### 2. `surajsumansuraj` (`@surajsumansuraj-f5b`)
- **9:30 AM IST — Short:** `"3 Psychology Tricks That Change How People Treat You"` (25–40s, Global English, 0–3s visual hook, logo overlay, custom thumbnail).
- **Metadata Fix (seek approval):** Add Global English channel description + clean titles on `m5fT1w1B0i0` and `YKqQ_rAbQtg` (remove `ReCode Mind` and `42 shares · 159 comments`).

### 3. `Surajthoughts` (`@surajthoughts`)
- **1:30 PM IST — Short:** `"Stop Waiting for Motivation (Use the 5-Second Rule)"` (25–35s, Global English audio instead of Hindi, 0–3s hook, brand logo, custom thumbnail).
- **Metadata Fix (seek approval):** Replace Indian stock-market channel keywords with mindset/psychology keywords; add channel bio; rename `#motivation #changeyourmindsetchangeyourlife #shorts` (`sLI_F450pDI`).

### 4. `Wild Wonder's Daily` (`@wildwondersdaily_suraj`)
- **1:30 PM IST — Short:** `"Why Mountain Goats Climb 160-Foot Vertical Dams"` (30–40s, start at `0:00` with cliff-ledge shot to fix 7s drop-off, fast cuts every 2–3s, Global English, brand logo).
- **Metadata Fix (seek approval):** Trim trailing space in `"Wild Wonder's Daily "` and expand 1-line bio. Prep Long-Form #1 (`5–7 min`) for `2026-12-21`.

### 5. `Wealth Wise` (`@wealthwise_suraj`)
- **6:30 PM IST — Short:** `"Looking Rich vs. Being Rich: The Silent Wealth Trap"` (35–45s, **Global English** remake—no Hindi/Hinglish, custom thumbnail, brand logo).
- **Metadata Fix (seek approval):** Expand channel description with Global English personal finance keywords. Prep Long-Form #1 (`5–7 min`) on `"5 Psychological Money Traps Keeping Smart People Broke"` for `2026-12-21`.

### 6. `UnsolvedScience_Suraj` (`@unsolvedscience_suraj`)
- **6:30 PM IST — Short:** `"Why You Hear Your Name When Nobody Is There"` (35–45s, follow-up to top-performing 7-view brain illusion Short `fZZgn7Poyug`, custom thumbnail, brand logo).
- **9:30 PM IST — Long-Form #2 of Week (6–8 min):** `"5 Creepy Tricks Your Brain Plays on You in the Dark"` (0–15s cold-open hook, pattern interrupts every 25s, custom thumbnail, no `"Why 99% Miss This:"` prefix).
- **Metadata Fix (seek approval):** Fix wrong `"AnimationRelates"` channel bio copy inside `IItfP8Dde1g` description.

### 7. `The Wealth Lab` (`@thewealthlab-suraj`)
- **6:30 PM IST — Short:** `"The $600/Month Car Payment Trap (Real 30-Year Math)"` (35s, `$600 vs $600,000` visual hook at `0:00`, custom thumbnail, brand logo, spoken subscribe CTA).
- **Metadata Fix (seek approval):** Fix email typo `kingsuajsuman@gmail.com` → `kingsurajsuman@gmail.com` in channel bio; fix truncated title on `9qKuws6Vmcw`. Prep Long-Form #3 (`6–8 min`) on `"Where to Keep Cash Instead of a 0.01% Bank"` for `2026-12-21`.

### 8. `fifalife` (`@fifalife-suraj`)
- **9:30 PM IST — Short:** `"3 Reasons PSG Dominated Back-to-Back Champions Leagues"` (35–40s, building on 12-view top performer `mo6r1Yyit5Q`, custom thumbnail, `fifalife` logo, Global English).
- **Metadata Fix (seek approval):** Expand 2-word `"love football"` bio + add football/Champions League channel keywords; clean up Nov 3 raw transcript titles & add custom thumbnails across all 7 videos. Prep Long-Form #1 (`5–7 min`) for `2026-12-21`.
