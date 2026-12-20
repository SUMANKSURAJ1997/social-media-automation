"""Generate structured 3-5 minute realistic long-form videos with top-left circular logo."""

from __future__ import annotations

import asyncio
import os
import subprocess
import tempfile
from typing import Any

import edge_tts
import requests
from PIL import Image, ImageDraw, ImageFont

from automation.branding import make_circular_logo_png, resolve_logo_path

HEADERS = {"User-Agent": "SocialMediaAutomation/1.0 (https://github.com/SUMANKSURAJ1997)"}


def fetch_wikimedia_images(queries: list[str], dest_dir: str) -> list[str]:
    """Fetch real public photography from Wikimedia Commons (no API key required)."""
    paths: list[str] = []
    for idx, query in enumerate(queries):
        try:
            resp = requests.get(
                "https://commons.wikimedia.org/w/api.php",
                params={
                    "action": "query",
                    "generator": "search",
                    "gsrsearch": f"{query} filetype:bitmap",
                    "gsrnamespace": "6",
                    "gsrlimit": "3",
                    "prop": "imageinfo",
                    "iiprop": "url|mime",
                    "iiurlwidth": "1280",
                    "format": "json",
                },
                headers=HEADERS,
                timeout=20,
            )
            resp.raise_for_status()
            pages = resp.json().get("query", {}).get("pages", {})
            for page in pages.values():
                info = (page.get("imageinfo") or [{}])[0]
                img_url = info.get("thumburl") or info.get("url")
                mime = info.get("mime", "")
                if not img_url or "jpeg" not in mime and "png" not in mime:
                    continue
                img_resp = requests.get(img_url, headers=HEADERS, timeout=25)
                if img_resp.ok and len(img_resp.content) > 15_000:
                    out = os.path.join(dest_dir, f"bg_{idx}.jpg")
                    with open(out, "wb") as fh:
                        fh.write(img_resp.content)
                    paths.append(out)
                    break
        except Exception:
            continue
    return paths


def _build_slide_image(
    bg_path: str | None,
    heading: str,
    body: str,
    out_path: str,
    accent_rgb: tuple[int, int, int] = (218, 165, 32),
) -> str:
    """Render a 1280x720 clean documentary slide over real photography (or dark gradient)."""
    w, h = 1280, 720
    if bg_path and os.path.exists(bg_path):
        with Image.open(bg_path) as raw:
            base = raw.convert("RGB")
            scale = max(w / base.width, h / base.height)
            resized = base.resize(
                (int(base.width * scale), int(base.height * scale)),
                Image.Resampling.LANCZOS,
            )
            left = (resized.width - w) // 2
            top = (resized.height - h) // 2
            canvas = resized.crop((left, top, left + w, top + h)).convert("RGBA")
    else:
        canvas = Image.new("RGBA", (w, h), (18, 24, 38, 255))

    overlay = Image.new("RGBA", (w, h), (10, 14, 24, 155))
    canvas = Image.alpha_composite(canvas, overlay).convert("RGB")
    draw = ImageDraw.Draw(canvas)

    try:
        font_head = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 44)
        font_body = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 30)
    except OSError:
        font_head = ImageFont.load_default()
        font_body = ImageFont.load_default()

    draw.rectangle((80, 210, 92, 500), fill=accent_rgb)
    draw.text((120, 215), heading[:55], font=font_head, fill=(255, 255, 255))

    words = body.split()
    lines: list[str] = []
    cur = ""
    for word in words:
        test = f"{cur} {word}".strip()
        if len(test) <= 46:
            cur = test
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)

    y = 295
    for line in lines[:5]:
        draw.text((120, y), line, font=font_body, fill=(230, 236, 245))
        y += 46

    canvas.save(out_path, format="JPEG", quality=92)
    return out_path


async def _synthesize_voice(text: str, voice: str, out_mp3: str) -> None:
    """Synthesize natural, realistic-paced narration audio with edge-tts."""
    communicate = edge_tts.Communicate(text, voice=voice, rate="-4%", pitch="-2Hz")
    await communicate.save(out_mp3)


def _audio_duration_seconds(audio_path: str) -> float:
    """Return audio duration in seconds using ffprobe."""
    res = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            audio_path,
        ],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    return max(3.0, float(res.stdout.strip()))


def build_longform_video(
    account_slug: str,
    voice: str,
    sections: list[dict[str, Any]],
    output_mp4: str,
) -> str:
    """Build a 1280x720 long-form MP4 with real photo slides, narration, and top-left circular logo."""
    with tempfile.TemporaryDirectory() as tmpdir:
        queries = [s["image_query"] for s in sections]
        bg_paths = fetch_wikimedia_images(queries, tmpdir)

        logo_src = resolve_logo_path(account_slug, tmpdir)
        circle_png = make_circular_logo_png(
            logo_src, os.path.join(tmpdir, "top_left_logo.png"), size=110
        )

        segment_paths: list[str] = []
        for idx, sec in enumerate(sections):
            audio_path = os.path.join(tmpdir, f"seg_{idx}.mp3")
            asyncio.run(_synthesize_voice(sec["narration"], voice, audio_path))
            dur = _audio_duration_seconds(audio_path)

            bg = bg_paths[idx] if idx < len(bg_paths) else (bg_paths[0] if bg_paths else None)
            slide_path = os.path.join(tmpdir, f"slide_{idx}.jpg")
            _build_slide_image(bg, sec["heading"], sec["on_screen"], slide_path)

            seg_mp4 = os.path.join(tmpdir, f"seg_{idx}.mp4")
            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-loop",
                    "1",
                    "-t",
                    f"{dur:.2f}",
                    "-i",
                    slide_path,
                    "-i",
                    audio_path,
                    "-vf",
                    "scale=1280:720,format=yuv420p",
                    "-c:v",
                    "libx264",
                    "-preset",
                    "veryfast",
                    "-crf",
                    "23",
                    "-c:a",
                    "aac",
                    "-b:a",
                    "160k",
                    "-shortest",
                    seg_mp4,
                ],
                check=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            segment_paths.append(seg_mp4)

        concat_txt = os.path.join(tmpdir, "concat.txt")
        with open(concat_txt, "w", encoding="utf-8") as fh:
            for sp in segment_paths:
                fh.write(f"file '{sp}'\n")

        merged_mp4 = os.path.join(tmpdir, "merged.mp4")
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                concat_txt,
                "-c",
                "copy",
                merged_mp4,
            ],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

        # Stamp circular logo onto top-left corner (20:20)
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-i",
                merged_mp4,
                "-i",
                circle_png,
                "-filter_complex",
                "[1:v]format=rgba,colorchannelmixer=aa=0.92[wm];[0:v][wm]overlay=20:20",
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-crf",
                "23",
                "-c:a",
                "copy",
                "-movflags",
                "+faststart",
                output_mp4,
            ],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
    return output_mp4
