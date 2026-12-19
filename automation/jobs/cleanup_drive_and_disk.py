"""Hourly cleanup: permanently delete Drive videos 1 hour after upload, empty Drive Trash, and clean local temp disk."""

from __future__ import annotations

import json
import os
import tempfile
import time

from automation.clients import drive_cleanup_uploaded_and_trash


def cleanup_local_temp_videos(max_age_hours: float = 1.0) -> int:
    """Delete any leftover .mp4 or .tmp video files older than max_age_hours in temp dir."""
    cutoff = time.time() - (max_age_hours * 3600)
    removed = 0
    tmp_root = tempfile.gettempdir()
    for entry in os.scandir(tmp_root):
        if not entry.is_file():
            continue
        if not entry.name.lower().endswith((".mp4", ".mov", ".tmp")):
            continue
        try:
            if entry.stat().st_mtime <= cutoff:
                os.remove(entry.path)
                removed += 1
        except OSError:
            pass
    return removed


def main() -> None:
    """Run Drive 1-hour delayed cleanup + Trash empty + local temp cleanup."""
    drive_res = drive_cleanup_uploaded_and_trash(max_age_hours=1.0)
    local_removed = cleanup_local_temp_videos(max_age_hours=1.0)
    print(
        json.dumps(
            {
                "drive": drive_res,
                "local_temp_removed": local_removed,
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
