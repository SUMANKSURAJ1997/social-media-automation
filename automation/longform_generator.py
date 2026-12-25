"""Generate structured 3-5 minute realistic long-form videos with top-left circular logo."""

from __future__ import annotations

import asyncio
import os
import subprocess
import tempfile
import time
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


_VOICE_FALLBACKS: dict[str, list[str]] = {
    "hi": ["hi-IN-MadhurNeural", "hi-IN-SwaraNeural", "en-IN-PrabhatNeural"],
    "en": ["en-US-AndrewNeural", "en-US-GuyNeural", "en-US-JennyNeural"],
}


async def _run_edge_tts(text: str, voice: str, out_mp3: str, rate: str, pitch: str) -> None:
    """Invoke edge-tts and verify non-empty MP3 output."""
    communicate = edge_tts.Communicate(text, voice=voice, rate=rate, pitch=pitch)
    await communicate.save(out_mp3)
    if not os.path.exists(out_mp3) or os.path.getsize(out_mp3) < 1024:
        raise RuntimeError(f"edge-tts produced empty audio for voice={voice}")


def _synthesize_voice_with_fallback(text: str, voice: str, lang: str, out_mp3: str) -> None:
    """Synthesize narration audio via edge-tts with retries, alternate voices, and gTTS fallback."""
    lang_code = "hi" if str(lang).lower().startswith("hi") else "en"
    voice_pool: list[str] = [voice]
    for candidate in _VOICE_FALLBACKS[lang_code]:
        if candidate not in voice_pool:
            voice_pool.append(candidate)

    attempts: list[tuple[str, str, str]] = [
        (voice_pool[0], "-4%", "-2Hz"),
        (voice_pool[0], "+0%", "+0Hz"),
    ]
    for alt_voice in voice_pool[1:]:
        attempts.append((alt_voice, "+0%", "+0Hz"))

    last_exc: Exception | None = None
    for idx, (cand_voice, rate, pitch) in enumerate(attempts):
        try:
            if os.path.exists(out_mp3):
                os.remove(out_mp3)
            asyncio.run(_run_edge_tts(text, cand_voice, out_mp3, rate, pitch))
            return
        except Exception as exc:
            last_exc = exc
            delay = min(12.0, 2.0 * (2**idx))
            print(
                f"[TTS retry {idx + 1}/{len(attempts)}] voice={cand_voice} rate={rate} failed: {exc}; "
                f"retrying in {delay:.1f}s..."
            )
            time.sleep(delay)

    # Last resort: gTTS over HTTPS so CI runners do not abort on Edge WebSocket 1006 blocks.
    try:
        from gtts import gTTS  # noqa: PLC0415

        if os.path.exists(out_mp3):
            os.remove(out_mp3)
        gTTS(text=text, lang=lang_code, slow=False).save(out_mp3)
        if os.path.exists(out_mp3) and os.path.getsize(out_mp3) >= 1024:
            print(f"[TTS fallback] Synthesized segment with gTTS lang={lang_code}")
            return
    except Exception as gtts_exc:
        raise RuntimeError(
            f"All TTS backends failed (edge-tts last={last_exc}; gTTS={gtts_exc})"
        ) from gtts_exc

    raise RuntimeError(f"All TTS backends produced empty audio (edge-tts last={last_exc})")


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
    lang: str = "en",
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
            _synthesize_voice_with_fallback(sec["narration"], voice, lang, audio_path)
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
