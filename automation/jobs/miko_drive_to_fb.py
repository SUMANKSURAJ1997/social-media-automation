"""Post oldest Google Drive video with Miko logo as a native video upload to Miko Facebook Page."""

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
    meta_post_facebook_video,
)
from automation.config import FB_PAGE_MIKO, GDRIVE_MIKO_VIDEOS_FOLDER_ID


def build_title_and_description(filename: str | None) -> tuple[str, str]:
    """Clean filename into an engaging title and description for Miko Facebook Page."""
    clean = re.sub(r"\.[^/.]+$", "", filename or "New Miko Video").strip()
    clean = re.sub(
        r"^\d+(\.\d+)?[KM]?\s*(views|shares)\s*·\s*\d+(\.\d+)?[KM]?\s*(reactions|comments)\s*",
        "",
        clean,
        flags=re.IGNORECASE,
    )
    clean = re.sub(r"\s+", " ", clean).strip() or "New Miko Video"
    title = f"{clean[:92]}..." if len(clean) > 95 else clean
    description = (
        f"{clean}\n\n"
        "Watch till the end! What would you do? Comment below!\n"
        "Follow Miko for more daily videos!\n\n"
        "#miko #anime #whatif #entertainment #reels"
    )
    return title, description


def main() -> None:
    """Execute the Miko Drive -> Facebook native video upload job."""
    files = drive_list_videos(GDRIVE_MIKO_VIDEOS_FOLDER_ID, page_size=20)
    if not files:
        print(json.dumps({"skipped": True, "reason": "no-videos-in-drive-folder"}))
        return

    chosen = files[0]
    title, description = build_title_and_description(chosen.get("name"))

    with tempfile.TemporaryDirectory() as tmpdir:
        local_path = os.path.join(tmpdir, chosen.get("name") or f"{chosen['id']}.mp4")
        drive_download_file(chosen["id"], local_path)
        branded_path = os.path.join(tmpdir, "miko_branded.mp4")
        overlay_logo_on_video(local_path, "miko", branded_path)

        fb_res = meta_post_facebook_video(
            page_id=FB_PAGE_MIKO,
            title=title,
            description=description,
            file_path=branded_path,
        )

    drive_mark_uploaded(chosen["id"])
    print(
        json.dumps(
            {
                "posted": True,
                "scheduledDeleteAfterHours": 1,
                "fileId": chosen["id"],
                "fileName": chosen.get("name"),
                "title": title,
                "facebookResult": fb_res,
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
