"""Daily 10:00 AM Progress Report & 10:00 PM Monetization Flowchart generator -> Google Drive."""

from __future__ import annotations

import json
import os
import re
import tempfile
import xml.etree.ElementTree as ET
from typing import Any

import requests
from PIL import Image, ImageDraw, ImageFont

from automation.clients import drive_get_or_create_folder, drive_upload_file, now_ist

DRIVE_FOLDER_NAME = "YouTube Progress & Flowcharts"

CHANNELS = [
    (
        "Wild Wonder's Daily",
        "@wildwondersdaily_suraj",
        "UCDjUnkht0HUXCnyEJghBgpA",
        "1:30 PM Short | 9:00 PM Long (Mon/Wed/Fri)",
        "Warm documentary storyteller + animal_life.jpg (top-left)",
        "Generic wildlife clips lack story -> 0-3s survival hook -> reveal -> opinion CTA",
    ),
    (
        "Wealth Wise",
        "@wealthwise_suraj",
        "UCj-N9ruZT-znTWPp1c_q6SQ",
        "6:00 PM Short | 8:30 PM Long (Mon/Wed/Fri)",
        "Confident finance mentor + wealthwise.jpg (top-left)",
        "Month-end salary/EMI stress -> spending trap -> 3-step Global English fix -> opinion CTA",
    ),
    (
        "surajsumansuraj",
        "@surajsumansuraj-f5b",
        "UCRxPzN4WtxHqeQw0I2hJaaw",
        "9:30 AM, 1:30 PM, 6:30 PM, 9:30 PM (Auto) | 6:30 PM Long (Mon/Thu)",
        "Warm Hindi narrator (hi-IN-MadhurNeural) + shared logo (top-left)",
        "Daily discipline fails -> willpower trap -> 3 practical steps -> Hindi opinion CTA",
    ),
    (
        "UnsolvedScience_Suraj",
        "@unsolvedscience_suraj",
        "UCBtsvnUdmNA2JZHCq5Fhy5Q",
        "6:30 PM Short | 9:30 PM Long (Tue/Thu/Sat)",
        "Curious suspense narrator + unsolved_science.jpg (top-left)",
        "Science feels boring -> mind-bending mystery -> 2 theories -> opinion CTA",
    ),
    (
        "Surajthoughts",
        "@surajthoughts",
        "UCRgsMbrQxx5taF40M9tONiA",
        "5:00 PM Short | 5:30 PM Long (Tue/Fri)",
        "Grounded personal voice (en-US-AndrewNeural) + shared logo (top-left)",
        "Self-doubt & comparison -> highlight-reel trap -> 3 mindset resets -> opinion CTA",
    ),
    (
        "fifalife",
        "@fifalife-suraj",
        "UCtA_SV-25hvz4p0P-YD2wPA",
        "8:00 PM Short | 9:30 PM Long (Tue/Thu/Sat)",
        "Fast-paced football analyst + football_fifa.jpg (top-left)",
        "No time for 15-min recaps -> 0-3s match stat -> tactical breakdown -> opinion CTA",
    ),
    (
        "The Wealth Lab",
        "@thewealthlab-suraj",
        "UCsvHrr4kuqFmlO4v7MwydCA",
        "7:00 PM Short | 9:00 PM Long (Mon/Wed/Fri)",
        "Crisp data strategist + the_wealth_lab.jpg (top-left)",
        "Compounding confusion -> fee/debt trap -> real math breakdown -> opinion CTA",
    ),
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept-Language": "en-US,en;q=0.9",
}


def _parse_human_count(raw: str) -> int | None:
    m = re.search(r"([0-9]+(?:\.[0-9]+)?)\s*([KMB]?)", raw.replace(",", ""), re.IGNORECASE)
    if not m:
        return None
    val = float(m.group(1))
    suffix = m.group(2).upper()
    mult = {"": 1, "K": 1_000, "M": 1_000_000, "B": 1_000_000_000}.get(suffix, 1)
    return int(val * mult)


def _fetch_channel_stats(
    name: str,
    handle: str,
    cid: str,
    upload_time: str,
    voice_char: str,
    structure_cta: str,
) -> dict[str, Any]:
    subs: int | None = None
    subs_label = "Hidden / N/A"
    try:
        html = requests.get(f"https://www.youtube.com/{handle}", headers=HEADERS, timeout=20).text
        sub_m = re.search(
            r'"subscriberCountText":\{"(?:accessibility":\{"accessibilityData":\{"label":"[^"]*"\}\},"simpleText|simpleText)":"([^"]+)"',
            html,
        )
        if not sub_m:
            sub_m = re.search(r"([0-9.,]+[KMB]?\s+subscribers?)", html, re.IGNORECASE)
        if sub_m:
            subs_label = sub_m.group(1)
            subs = _parse_human_count(subs_label)
    except Exception:
        pass

    feed_count = 0
    feed_views = 0
    latest_ist = "N/A"
    try:
        xml_text = requests.get(
            f"https://www.youtube.com/feeds/videos.xml?channel_id={cid}",
            headers=HEADERS,
            timeout=20,
        ).text
        root = ET.fromstring(xml_text)
        ns = {
            "a": "http://www.w3.org/2005/Atom",
            "media": "http://search.yahoo.com/mrss/",
        }
        entries = root.findall("a:entry", ns)
        feed_count = len(entries)
        for idx, e in enumerate(entries):
            stats = e.find("media:group/media:community/media:statistics", ns)
            if stats is not None:
                feed_views += int(stats.attrib.get("views", "0"))
            if idx == 0:
                latest_ist = e.findtext("a:published", "", ns)[:16].replace("T", " ") + " UTC"
    except Exception:
        pass

    subs_val = subs if subs is not None else 0
    subs_left_1k = max(0, 1000 - subs_val) if subs is not None else 1000
    subs_left_500 = max(0, 500 - subs_val) if subs is not None else 500

    if subs is not None and subs >= 1000:
        eta = "Eligible on Subs (check 4,000h / 10M Shorts in Studio)"
    elif feed_views >= 100_000:
        eta = "~3-6 weeks (push 1,000 subs + 4,000h)"
    elif subs_val >= 50:
        eta = "~3-5 months (at 1 Short/day + 3 Long/wk)"
    elif subs_val >= 10:
        eta = "~4-7 months (at 1 Short/day + 3 Long/wk)"
    else:
        eta = "~6-10 months (build base + custom thumbnails)"

    return {
        "name": name,
        "handle": handle,
        "upload_time": upload_time,
        "voice_char": voice_char,
        "structure_cta": structure_cta,
        "subs": subs,
        "subs_label": subs_label,
        "subs_left_1k": subs_left_1k,
        "subs_left_500": subs_left_500,
        "feed_count": feed_count,
        "feed_views": feed_views,
        "latest_upload": latest_ist,
        "eta": eta,
    }


def _collect_all_stats() -> list[dict[str, Any]]:
    return [_fetch_channel_stats(n, h, c, ut, vc, sc) for n, h, c, ut, vc, sc in CHANNELS]


def build_progress_markdown(rows: list[dict[str, Any]], date_str: str, time_str: str) -> str:
    """Build the 10:00 AM daily progress & monetization report in Markdown."""
    lines = [
        f"# Daily YouTube 7-Channel Progress & Monetization Report — {date_str}",
        "",
        f"**Generated:** {date_str} {time_str} IST  ",
        "**YPP Monetization Targets:** `1,000 subscribers` + (`4,000 public watch hours` in 12 months **OR** `10M Shorts views` in 90 days)  ",
        "**Fan Funding Tier:** `500 subscribers` + (`3,000 watch hours` **OR** `3M Shorts views`)",
        "",
        "| Channel | Handle | Subs | Left for 500 | Left for 1,000 | Feed Videos | Recent Feed Views | Est. Time to Monetize | Best Upload Timing (IST) |",
        "| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- | :--- |",
    ]
    for r in rows:
        subs_disp = str(r["subs"]) if r["subs"] is not None else "Hidden"
        lines.append(
            f"| **{r['name']}** | `{r['handle']}` | {subs_disp} | {r['subs_left_500']} | {r['subs_left_1k']} | {r['feed_count']} | {r['feed_views']:,} | {r['eta']} | {r['upload_time']} |"
        )
    lines.extend(["", "## Per-Channel Voice, Character, Audience Problem, Structure & CTA"])
    for r in rows:
        lines.extend(
            [
                f"### {r['name']} (`{r['handle']}`)",
                f"- **Constant Voice & Character (Top-Left Logo):** {r['voice_char']}",
                f"- **Audience Problem -> Structure -> Opinion CTA:** {r['structure_cta']}",
            ]
        )
    lines.extend(
        [
            "",
            "## YouTube Feb 2027 Policy & Anti-AI-Flagging Checklist",
            "- Keep **top-left circular logo** (`20:20`) on every Short and long video.",
            "- Use **real human voiceover** (or natural human-paced narration) + **real-world/documentary visuals** so YouTube does not auto-flag videos as synthetic/AI.",
            "- End every video with an **opinion question CTA** to boost real comments and watch time.",
        ]
    )
    return "\n".join(lines) + "\n"


def build_flowchart_markdown(rows: list[dict[str, Any]], date_str: str, time_str: str) -> str:
    """Build a Mermaid flowchart of all channels, criteria left, and ETA to monetize."""
    lines = [
        f"# YouTube Monetization Flowchart — {date_str} ({time_str} IST)",
        "",
        "```mermaid",
        "flowchart TD",
        '    ROOT["YouTube Monetization Goal<br/>1,000 Subs + 4,000h Watch (or 10M Shorts Views)"]',
    ]
    for idx, r in enumerate(rows):
        node = f"CH{idx}"
        subs_disp = f"{r['subs']} subs" if r["subs"] is not None else "Subs hidden"
        lines.append(
            f'    ROOT --> {node}["{r["name"]} ({r["handle"]})<br/>Current: {subs_disp} | {r["feed_views"]:,} feed views<br/>Left: {r["subs_left_1k"]} subs + watch hrs<br/>ETA: {r["eta"]}"]'
        )
    lines.append("```")
    return "\n".join(lines) + "\n"


def render_flowchart_png(rows: list[dict[str, Any]], out_png: str, date_str: str, time_str: str) -> str:
    """Render a clean visual flowchart PNG showing all 9 channels, criteria left, and ETA."""
    w = 1400
    card_h = 105
    header_h = 150
    h = header_h + len(rows) * (card_h + 18) + 40

    img = Image.new("RGB", (w, h), (15, 23, 42))
    draw = ImageDraw.Draw(img)

    try:
        f_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 34)
        f_sub = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
        f_card_b = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
        f_card = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 19)
    except OSError:
        f_title = f_sub = f_card_b = f_card = ImageFont.load_default()

    # Root goal box
    draw.rounded_rectangle((60, 24, w - 60, 122), radius=14, fill=(30, 58, 138), outline=(96, 165, 250), width=2)
    draw.text((90, 38), f"YouTube Monetization Roadmap ({date_str} • {time_str} IST)", font=f_title, fill=(255, 255, 255))
    draw.text(
        (90, 84),
        "Target: 1,000 Subscribers + 4,000 Watch Hours (or 10M Shorts Views)  |  Fan Tier: 500 Subs + 3,000h",
        font=f_sub,
        fill=(191, 219, 254),
    )

    # Vertical trunk line
    trunk_x = 95
    y_cur = header_h
    draw.line((trunk_x, 122, trunk_x, h - 75), fill=(96, 165, 250), width=3)

    for r in rows:
        mid_y = y_cur + card_h // 2
        draw.line((trunk_x, mid_y, 145, mid_y), fill=(96, 165, 250), width=3)

        subs_val = r["subs"] or 0
        pct = min(100, int((subs_val / 1000) * 100)) if r["subs"] is not None else 0
        border = (34, 197, 94) if subs_val >= 1000 else (234, 179, 8) if subs_val >= 50 else (56, 189, 248)

        draw.rounded_rectangle((145, y_cur, w - 60, y_cur + card_h), radius=12, fill=(30, 41, 59), outline=border, width=2)
        subs_disp = f"{r['subs']} subs" if r["subs"] is not None else "Subs hidden"
        draw.text((170, y_cur + 14), f"{r['name']}  ({r['handle']})", font=f_card_b, fill=(248, 250, 252))
        draw.text(
            (170, y_cur + 46),
            f"Current: {subs_disp} ({pct}% of 1K)  |  Feed Views: {r['feed_views']:,}  |  Criteria Left: {r['subs_left_1k']} subs + watch hrs",
            font=f_card,
            fill=(203, 213, 225),
        )
        draw.text((170, y_cur + 74), f"Estimated Time to Monetize: {r['eta']}", font=f_card, fill=(134, 239, 172))
        y_cur += card_h + 18

    img.save(out_png, format="PNG")
    return out_png


def main() -> None:
    """Run 'report' (10 AM) or 'flowchart' (10 PM) and upload to Google Drive."""
    mode = os.environ.get("RUN_MODE", "report").strip().lower()
    now = now_ist()
    date_str = now.strftime("%Y-%m-%d")
    time_str = now.strftime("%H:%M")

    rows = _collect_all_stats()
    folder_id = drive_get_or_create_folder(DRIVE_FOLDER_NAME)
    uploaded: list[dict[str, str]] = []

    with tempfile.TemporaryDirectory() as tmpdir:
        if mode in {"report", "both"}:
            md_text = build_progress_markdown(rows, date_str, time_str)
            md_name = f"YouTube_Progress_Report_{date_str}.md"
            md_path = os.path.join(tmpdir, md_name)
            with open(md_path, "w", encoding="utf-8") as fh:
                fh.write(md_text)
            file_id = drive_upload_file(md_path, md_name, folder_id, mime_type="text/markdown")
            uploaded.append({"type": "progress_report_md", "name": md_name, "drive_id": file_id})

        if mode in {"flowchart", "both"}:
            png_name = f"YouTube_Monetization_Flowchart_{date_str}.png"
            png_path = os.path.join(tmpdir, png_name)
            render_flowchart_png(rows, png_path, date_str, time_str)
            png_id = drive_upload_file(png_path, png_name, folder_id, mime_type="image/png")
            uploaded.append({"type": "flowchart_png", "name": png_name, "drive_id": png_id})

            fc_md_name = f"YouTube_Monetization_Flowchart_{date_str}.md"
            fc_md_path = os.path.join(tmpdir, fc_md_name)
            with open(fc_md_path, "w", encoding="utf-8") as fh:
                fh.write(build_flowchart_markdown(rows, date_str, time_str))
            fc_id = drive_upload_file(fc_md_path, fc_md_name, folder_id, mime_type="text/markdown")
            uploaded.append({"type": "flowchart_md", "name": fc_md_name, "drive_id": fc_id})

    print(
        json.dumps(
            {
                "mode": mode,
                "date_ist": f"{date_str} {time_str} IST",
                "drive_folder": DRIVE_FOLDER_NAME,
                "drive_folder_id": folder_id,
                "uploaded": uploaded,
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
