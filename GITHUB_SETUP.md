# Free GitHub Actions Social Media Automation Setup

All 6 previously disabled Zapier workflows are now converted into **100% free GitHub Actions workflows** inside `.github/workflows/`.

## 1. Included Workflows
| Workflow File | What It Does | Schedule (IST) |
| :--- | :--- | :--- |
| `.github/workflows/drive-to-yt-fb-hindi.yml` | Picks oldest video from Google Drive (`1qt0UVmpeC21AfTdVQEdD4kD7ND51SGeO`), translates title & description to **Hindi** (no subtitles, `defaultLanguage: "hi"`), posts to YouTube (`@surajsumansuraj-f5b`) & Facebook (`surajsumansuraj`), then deletes from Drive | 09:30, 13:30, 18:30, 21:30 IST |
| `.github/workflows/drive-to-ig-reels.yml` | Picks oldest Reel from Google Drive (`1Z2AJhpg6TxTGnB01sf7H3TwWiF6oeRw6`), posts to Instagram (`@suraj_suman_suraj`), then deletes from Drive | 09:00, 13:00, 18:00, 21:00 IST |
| `.github/workflows/daily-ig-ai-posts.yml` | Publishes 3x daily AI + Logo photo posts to Instagram (`@suraj_suman_suraj`) | 09:00, 14:00, 20:00 IST |
| `.github/workflows/daily-fb-all-pages.yml` | Publishes 3x daily AI + Logo photo posts to all 7 Facebook Pages | 09:00, 14:00, 20:00 IST |
| `.github/workflows/daily-fb-psychology.yml` | Publishes 4x daily AI psychology posts to `Psychology Simplified` Facebook Page | 09:00, 13:00, 18:00, 21:00 IST |
| `.github/workflows/reaction-video-upload.yml` | Manual trigger (`workflow_dispatch`) to upload a Reaction video URL to YouTube (`@surajthoughts`) & Facebook (`SurajSuman`) | On demand |

---

## 2. Push to a Free GitHub Repository
1. Create a new **Private** (or Public) repository on [github.com/new](https://github.com/new), e.g., `social-media-automation`.
2. Push this folder:
   ```powershell
   git remote add origin https://github.com/<YOUR_USERNAME>/social-media-automation.git
   git branch -M main
   git push -u origin main
   ```

---

## 3. Add Free GitHub Repository Secrets
In your GitHub repository, go to **Settings -> Secrets and variables -> Actions -> New repository secret** and add:

### Google Drive & YouTube (Free Google Cloud Project)
1. Go to [Google Cloud Console](https://console.cloud.google.com/), create a free project, and enable **Google Drive API** and **YouTube Data API v3**.
2. Create an **OAuth 2.0 Client ID** (Desktop or Web app) and get a **Refresh Token** with scopes:
   - `https://www.googleapis.com/auth/drive`
   - `https://www.googleapis.com/auth/youtube.upload`
3. Add these secrets:
   - `GOOGLE_CLIENT_ID`
   - `GOOGLE_CLIENT_SECRET`
   - `GOOGLE_REFRESH_TOKEN`
   - *(Optional, if using separate Google accounts for different YouTube channels or Drive)*:
     - `GOOGLE_DRIVE_REFRESH_TOKEN`
     - `GOOGLE_YT_SURAJ_F5B_REFRESH_TOKEN`
     - `GOOGLE_YT_SURAJTHOUGHTS_REFRESH_TOKEN`

### Facebook Pages & Instagram (Free Meta Developer App)
1. Go to [Meta for Developers](https://developers.facebook.com/) -> **My Apps** -> create a free Business app.
2. Open **Graph API Explorer**, generate a User/Page token with permissions:
   - `pages_show_list`, `pages_read_engagement`, `pages_manage_posts`, `instagram_basic`, `instagram_content_publish`
3. Exchange it for a **Long-Lived Token** and add:
   - `META_ACCESS_TOKEN` — your default long-lived Meta access token
   - *(Optional)* `META_IG_ACCESS_TOKEN` — if Instagram uses a separate token
   - *(Optional)* `META_PAGE_TOKENS_JSON` — JSON map `{"<page_id>": "<page_access_token>"}` if different Facebook Pages have separate page tokens

### Free AI Captions (Optional)
- `GEMINI_API_KEY` — Get a free API key from [Google AI Studio](https://aistudio.google.com/apikey). If omitted, the scripts automatically fall back to built-in templates so posts never fail.

---

## 4. Test a Workflow
Open the **Actions** tab in your GitHub repository, pick any workflow, and click **Run workflow** to test it immediately.
