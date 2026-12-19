"""Sync new YouTube videos from @MikoIf as native video uploads (not link posts) to Miko Facebook Page."""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
import xml.etree.ElementTree as ET

import requests

from automation.branding import overlay_logo_on_video
from automation.clients import GRAPH_API_BASE, _meta_page_token, meta_post_facebook_video

MIKO_YT_CHANNEL_ID = "UClyTaG_r431PZoQstNv1uQQ"
MIKO_FB_PAGE_ID = "1531122606742642"
STATE_FILE = ".cache/miko_seen_ids.json"


def fetch_latest_youtube_videos(channel_id: str, limit: int = 5) -> list[dict[str, str]]:
    """Fetch recent videos from a YouTube channel's public RSS feed."""
    url = f"https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}"
    resp = requests.get(url, timeout=30)
    resp.raise_for_status()
    root = ET.fromstring(resp.text)
    ns = {
        "atom": "http://www.w3.org/2005/Atom",
        "yt": "http://www.youtube.com/xml/schemas/2015",
        "media": "http://search.yahoo.com/mrss/",
    }
    videos: list[dict[str, str]] = []
    for entry in root.findall("atom:entry", ns)[:limit]:
        vid = entry.findtext("yt:videoId", default="", namespaces=ns).strip()
        title = entry.findtext("atom:title", default="", namespaces=ns).strip()
        desc = entry.findtext("media:group/media:description", default="", namespaces=ns).strip()
        if vid and title:
            videos.append(
                {
                    "id": vid,
                    "title": title,
                    "description": desc,
                    "url": f"https://www.youtube.com/watch?v={vid}",
                }
            )
    return videos


def fetch_recent_fb_titles(page_id: str) -> set[str]:
    """Fetch recent video titles already posted on the Facebook Page to prevent duplicates."""
    token = _meta_page_token(page_id)
    resp = requests.get(
        f"{GRAPH_API_BASE}/{page_id}/videos",
        params={"fields": "title", "limit": "30", "access_token": token},
        timeout=30,
    )
    if not resp.ok:
        return set()
    return {
        str(item.get("title", "")).strip().lower()
        for item in resp.json().get("data", [])
        if item.get("title")
    }


def load_seen_ids() -> list[str]:
    """Load previously uploaded YouTube video IDs from cache."""
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, "r", encoding="utf-8") as fh:
                data = json.load(fh)
                if isinstance(data, list):
                    return [str(x) for x in data]
        except Exception:
            pass
    return []


def save_seen_ids(ids: list[str]) -> None:
    """Persist uploaded YouTube video IDs to cache."""
    os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
    with open(STATE_FILE, "w", encoding="utf-8") as fh:
        json.dump(ids[-100:], fh)


def download_youtube_mp4(video_url: str, dest_path: str) -> str:
    """Download a public YouTube video as MP4 using yt-dlp."""
    cmd = [
        "yt-dlp",
        "-f",
        "best[ext=mp4]/bestvideo[ext=mp4]+bestaudio[ext=m4a]/best",
        "--merge-output-format",
        "mp4",
        "-o",
        dest_path,
        video_url,
    ]
    subprocess.run(cmd, check=True)
    return dest_path


def main() -> None:
    """Check @MikoIf for a new video and upload it natively with Miko logo to Miko Facebook Page."""
    yt_videos = fetch_latest_youtube_videos(MIKO_YT_CHANNEL_ID, limit=5)
    if not yt_videos:
        print(json.dumps({"skipped": True, "reason": "no-youtube-videos-found"}))
        return

    seen_ids = load_seen_ids()
    seen_set = set(seen_ids)
    fb_titles = fetch_recent_fb_titles(MIKO_FB_PAGE_ID)

    # Pick oldest unposted among the recent feed entries so uploads stay in order
    candidates = [
        v
        for v in reversed(yt_videos)
        if v["id"] not in seen_set and v["title"].strip().lower() not in fb_titles
    ]
    if not candidates:
        print(json.dumps({"skipped": True, "reason": "all-recent-videos-already-uploaded"}))
        return

    chosen = candidates[0]
    raw_desc = chosen["description"]
    first_para = raw_desc.split("\n\n")[0].strip() if raw_desc else ""
    snippet = f"{first_para[:257]}..." if len(first_para) > 260 else first_para
    fb_desc = f"{chosen['title']}\n\n{snippet}".strip() if snippet else f"{chosen['title']}\n\nWatch now!"

    with tempfile.TemporaryDirectory() as tmpdir:
        raw_mp4 = os.path.join(tmpdir, f"{chosen['id']}.mp4")
        branded_mp4 = os.path.join(tmpdir, f"{chosen['id']}_branded.mp4")
        download_youtube_mp4(chosen["url"], raw_mp4)
        overlay_logo_on_video(raw_mp4, "miko", branded_mp4)
        fb_res = meta_post_facebook_video(
            page_id=MIKO_FB_PAGE_ID,
            title=chosen["title"],
            description=fb_desc,
            file_path=branded_mp4,
        )

    seen_ids.append(chosen["id"])
    save_seen_ids(seen_ids)
    print(
        json.dumps(
            {
                "uploaded": True,
                "videoId": chosen["id"],
                "title": chosen["title"],
                "facebookResult": fb_res,
            }
        )
    )


if __name__ == "__main__":
    main()
