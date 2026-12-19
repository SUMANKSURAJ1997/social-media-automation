"""Logo resolution and video/image watermark helpers."""

from __future__ import annotations

import os
import subprocess
import tempfile

import requests
from PIL import Image, ImageDraw

from automation.config import FB_CARD_BASE_URL, IG_CARD_IMAGE_URL

LOGO_DIR = os.path.join("assets", "logos")


def resolve_logo_path(slug: str, work_dir: str) -> str:
    """Return local logo path for an account slug, falling back to the shared default logo."""
    candidate = os.path.join(LOGO_DIR, f"{slug}.jpg")
    if os.path.exists(candidate):
        return candidate

    fallback_url = (
        f"{FB_CARD_BASE_URL}/miko.jpg" if slug == "miko" else IG_CARD_IMAGE_URL
    )
    dest = os.path.join(work_dir, f"{slug}_fallback.jpg")
    resp = requests.get(fallback_url, timeout=60)
    resp.raise_for_status()
    with open(dest, "wb") as fh:
        fh.write(resp.content)
    return dest


def make_circular_logo_png(logo_path: str, out_png: str, size: int = 160) -> str:
    """Convert a square/rectangular logo into a transparent circular PNG watermark."""
    with Image.open(logo_path) as img:
        img = img.convert("RGBA")
        side = min(img.size)
        left = (img.width - side) // 2
        top = (img.height - side) // 2
        cropped = img.crop((left, top, left + side, top + side)).resize(
            (size, size), Image.Resampling.LANCZOS
        )

        mask = Image.new("L", (size, size), 0)
        draw = ImageDraw.Draw(mask)
        draw.ellipse((0, 0, size - 1, size - 1), fill=255)
        cropped.putalpha(mask)
        cropped.save(out_png, format="PNG")
    return out_png


def overlay_logo_on_video(
    video_path: str,
    slug: str,
    output_path: str,
) -> str:
    """Overlay the account's circular logo onto the top-right corner of a video/Short."""
    with tempfile.TemporaryDirectory() as tmpdir:
        logo_src = resolve_logo_path(slug, tmpdir)
        circle_png = make_circular_logo_png(
            logo_src, os.path.join(tmpdir, "watermark.png"), size=160
        )
        cmd = [
            "ffmpeg",
            "-y",
            "-i",
            video_path,
            "-i",
            circle_png,
            "-filter_complex",
            "[1:v][0:v]scale2ref=w='max(72,min(150,main_w*0.14))':h=ow/mdar[wm][base];"
            "[wm]format=rgba,colorchannelmixer=aa=0.90[wm_a];"
            "[base][wm_a]overlay=W-w-20:20",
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
            output_path,
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return output_path
