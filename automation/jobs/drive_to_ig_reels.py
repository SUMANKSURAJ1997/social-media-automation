"""Post oldest Google Drive Reel (<50MB preferred) to @suraj_suman_suraj Instagram, then delete from Drive."""

from __future__ import annotations

import json
import os
import re
import tempfile

from automation.branding import overlay_logo_on_video
from automation.clients import (
    drive_download_file,
    drive_list_videos,
    drive_mark_uploaded,
    drive_share_public,
    drive_upload_file,
    meta_publish_instagram_reel,
)
from automation.config import GDRIVE_IG_REELS_FOLDER_ID, IG_ACCOUNT_ID


def build_clean_caption(filename: str | None) -> str:
    """Clean filename into an uplifting prayer Reel caption."""
    text = re.sub(r"\.[^/.]+$", "", filename or "Morning Prayer 🙏")
    text = re.sub(
        r"^\d+(\.\d+)?[KM]?\s*views\s*·\s*\d+(\.\d+)?[KM]?\s*reactions\s*",
        "",
        text,
        flags=re.IGNORECASE,
    )
    text = re.sub(r"\s*Blossom\s*Heart(\s*on\s*Reels)?\s*$", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*Bloss[oa]?\s*$", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*Bl\.?\s*$", "", text, flags=re.IGNORECASE)
    text = text.strip() or "Morning Prayer 🙏"

    default_tags = "#gratefulthankfulblessed #FaithInGod #DailyPrayer #MorningPrayer #TrustGod #reels"
    if re.search(r"#\w+", text):
        return f"{text}\n\nType 'Amen' in the comments 🙏✨"
    return f"{text}\n\nType 'Amen' in the comments 🙏✨\n\n{default_tags}"


def main() -> None:
    """Execute the Drive -> Instagram Reels job."""
    files = drive_list_videos(GDRIVE_IG_REELS_FOLDER_ID, page_size=20)
    if not files:
        print(json.dumps({"skipped": True, "reason": "no-videos-in-drive-folder"}))
        return

    chosen = next(
        (f for f in files if int(f.get("size") or 0) < 50 * 1024 * 1024),
        files[0],
    )
    caption = build_clean_caption(chosen.get("name"))
    temp_drive_id: str | None = None
    with tempfile.TemporaryDirectory() as tmpdir:
        local_path = os.path.join(tmpdir, chosen.get("name") or f"{chosen['id']}.mp4")
        drive_download_file(chosen["id"], local_path)
        branded_path = os.path.join(tmpdir, "branded_reel.mp4")
        overlay_logo_on_video(local_path, "suraj_suman_suraj", branded_path)
        temp_drive_id = drive_upload_file(
            branded_path,
            name=f"_branded_{chosen['id']}.mp4",
            folder_id=GDRIVE_IG_REELS_FOLDER_ID,
        )
        video_url = drive_share_public(temp_drive_id)
        try:
            ig_res = meta_publish_instagram_reel(IG_ACCOUNT_ID, video_url, caption)
        finally:
            if temp_drive_id:
                try:
                    drive_mark_uploaded(temp_drive_id)
                except Exception:
                    pass
    drive_mark_uploaded(chosen["id"])

    print(
        json.dumps(
            {
                "posted": True,
                "scheduledDeleteAfterHours": 1,
                "fileId": chosen["id"],
                "fileName": chosen.get("name"),
                "caption": caption,
                "instagramResult": ig_res,
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
