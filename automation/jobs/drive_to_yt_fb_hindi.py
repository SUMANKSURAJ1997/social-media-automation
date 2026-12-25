"""Post oldest Google Drive video to YouTube (@surajsumansuraj-f5b) & Facebook (surajsumansuraj) in Hindi (no subtitles)."""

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
    translate_to_hindi,
    youtube_upload_video,
)
from automation.config import (
    FB_PAGE_SURAJSUMANSURAJ,
    GDRIVE_SURAJ_VIDEOS_FOLDER_ID,
)
from automation.history import (
    compute_sha256,
    is_duplicate_file_meta,
    is_duplicate_sha256,
    record_account_upload,
)

ACCOUNT_SLUG = "surajsumansuraj_f5b"


def build_hindi_title_and_description(filename: str | None) -> tuple[str, str]:
    """Clean filename, translate to Hindi, and build Hindi YouTube/Facebook metadata (no subtitles)."""
    clean = re.sub(r"\.[^/.]+$", "", filename or "New Video").strip()
    clean = re.sub(
        r"^\d+(\.\d+)?[KM]?\s*(views|shares|likes|reactions|comments)(\s*·\s*\d+(\.\d+)?[KM]?\s*(views|shares|likes|reactions|comments))*\s*",
        "",
        clean,
        flags=re.IGNORECASE,
    )
    clean = re.sub(r"#\S+", "", clean)
    clean = re.sub(r"\bReCod[e]?(\s*Mind)?\s*$", "", clean, flags=re.IGNORECASE)
    clean = re.sub(r"\s+", " ", clean).strip() or "नया वीडियो"
    hindi_core = translate_to_hindi(clean)
    title = f"{hindi_core[:92]}..." if len(hindi_core) > 95 else hindi_core
    description = (
        f"{hindi_core}\n\n"
        "@surajsumansuraj-f5b को सब्सक्राइब करें और कमेंट में अपनी राय बताएं!\n\n"
        "#surajsumansuraj #shorts #hindi"
    )
    return title, description


def main() -> None:
    """Execute the Drive -> YouTube & Facebook Hindi upload job."""
    files = drive_list_videos(GDRIVE_SURAJ_VIDEOS_FOLDER_ID, page_size=20)
    pending = [f for f in files if not is_duplicate_file_meta(ACCOUNT_SLUG, f.get("id"), f.get("name"))]
    if not pending:
        print(json.dumps({"skipped": True, "reason": "no-new-videos-in-drive-folder"}))
        return

    chosen = pending[0]
    title, description = build_hindi_title_and_description(chosen.get("name"))

    with tempfile.TemporaryDirectory() as tmpdir:
        local_path = os.path.join(tmpdir, chosen.get("name") or f"{chosen['id']}.mp4")
        drive_download_file(chosen["id"], local_path)
        sha256_hex = compute_sha256(local_path)
        if is_duplicate_sha256(ACCOUNT_SLUG, sha256_hex):
            drive_mark_uploaded(chosen["id"])
            print(json.dumps({"skipped": True, "reason": "duplicate-sha256", "fileId": chosen["id"]}))
            return
        branded_path = os.path.join(tmpdir, "branded.mp4")
        overlay_logo_on_video(local_path, "surajsumansuraj", branded_path)

        yt_res = youtube_upload_video(
            file_path=branded_path,
            title=title,
            description=description,
            default_language="hi",
            tags=["surajsumansuraj", "hindi", "shorts", "viral"],
            refresh_token_env="GOOGLE_YT_SURAJ_F5B_REFRESH_TOKEN",
            expected_channel_id="UCRxPzN4WtxHqeQw0I2hJaaw",
        )
        fb_res: dict[str, object] | None = None
        if os.environ.get("YOUTUBE_ONLY", "").lower() != "true":
            try:
                fb_res = meta_post_facebook_video(
                    page_id=FB_PAGE_SURAJSUMANSURAJ,
                    title=title,
                    description=description,
                    file_path=branded_path,
                )
            except Exception as exc:
                fb_res = {"skipped": True, "error": str(exc)}

    record_account_upload(ACCOUNT_SLUG, chosen["id"], chosen.get("name"), sha256_hex, title)
    drive_mark_uploaded(chosen["id"])
    print(
        json.dumps(
            {
                "posted": True,
                "scheduledDeleteAfterHours": 1,
                "fileId": chosen["id"],
                "fileName": chosen.get("name"),
                "title": title,
                "youtubeId": yt_res.get("id"),
                "facebookResult": fb_res,
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
