"""Upload a reaction video URL to YouTube (@surajthoughts) and Facebook Page (SurajSuman)."""

from __future__ import annotations

import json
import os
import tempfile

import requests

from automation.branding import overlay_logo_on_video
from automation.clients import meta_post_facebook_video, youtube_upload_video
from automation.config import FB_PAGE_SURAJSUMAN_REACTION
from automation.history import compute_sha256, is_duplicate_sha256, record_account_upload

ACCOUNT_SLUG = "surajthoughts"


def main() -> None:
    """Download video URL and publish to YouTube (@surajthoughts) + Facebook (SurajSuman)."""
    video_url = os.environ["VIDEO_URL"].strip()
    title = os.environ["VIDEO_TITLE"].strip()
    description = os.environ.get("VIDEO_DESCRIPTION", "").strip() or (
        "Daily dose of motivation and mindset. "
        "Subscribe to @surajthoughts and follow @SurajSuman! #motivation #mindset #shorts"
    )
    raw_tags = os.environ.get("VIDEO_TAGS", "motivation,mindset,shorts,surajthoughts")
    tags = [t.strip() for t in raw_tags.split(",") if t.strip()]

    with tempfile.TemporaryDirectory() as tmpdir:
        local_path = os.path.join(tmpdir, "reaction_video.mp4")
        with requests.get(video_url, stream=True, timeout=180) as resp:
            resp.raise_for_status()
            with open(local_path, "wb") as fh:
                for chunk in resp.iter_content(chunk_size=1024 * 1024):
                    if chunk:
                        fh.write(chunk)

        sha256_hex = compute_sha256(local_path)
        if is_duplicate_sha256(ACCOUNT_SLUG, sha256_hex):
            print(json.dumps({"skipped": True, "reason": "duplicate-sha256", "title": title}))
            return

        branded_path = os.path.join(tmpdir, "branded_reaction.mp4")
        overlay_logo_on_video(local_path, "surajthoughts", branded_path)

        yt_res = youtube_upload_video(
            file_path=branded_path,
            title=title,
            description=description,
            default_language="en",
            tags=tags,
            refresh_token_env="GOOGLE_YT_SURAJTHOUGHTS_REFRESH_TOKEN",
            expected_channel_id="UCRgsMbrQxx5taF40M9tONiA",
        )
        fb_res: dict[str, object] | None = None
        if os.environ.get("YOUTUBE_ONLY", "").lower() != "true":
            try:
                fb_res = meta_post_facebook_video(
                    page_id=FB_PAGE_SURAJSUMAN_REACTION,
                    title=title,
                    description=description,
                    file_path=branded_path,
                )
            except Exception as exc:
                fb_res = {"skipped": True, "error": str(exc)}

    record_account_upload(ACCOUNT_SLUG, None, title, sha256_hex, title)

    print(
        json.dumps(
            {
                "uploaded": True,
                "youtubeId": yt_res.get("id"),
                "facebookResult": fb_res,
            }
        )
    )


if __name__ == "__main__":
    main()
