"""Publish 3x daily AI + Logo photo posts to Instagram (@suraj_suman_suraj)."""

from __future__ import annotations

import json

from automation.clients import (
    generate_ai_text,
    meta_publish_instagram_photo,
    now_ist,
)
from automation.config import IG_ACCOUNT_ID, IG_CARD_IMAGE_URL

SLOTS = {
    9: "9:00 AM IST Morning Prayer & Gratitude",
    14: "2:00 PM IST Afternoon Life Lesson & Mindset",
    20: "8:00 PM IST Evening Faith & Reflection",
}

FALLBACKS = {
    9: (
        "Start today with a grateful heart. 🙏\n"
        "Even small steps taken in faith open doors you haven't seen yet.\n\n"
        "Type 'Amen' in the comments ✨\n\n"
        "#gratefulthankfulblessed #faith #dailyinspiration #morningprayer #motivation"
    ),
    14: (
        "Calm mind, steady focus, strong spirit. ✨\n"
        "Let go of what drains your peace and invest your energy in what helps you grow.\n\n"
        "What are you grateful for today?\n\n"
        "#mindset #gratitude #dailyinspiration #lifelessons #motivation"
    ),
    20: (
        "End your day in peace and gratitude. 🌙🙏\n"
        "Every challenge today taught you resilience; tomorrow brings fresh grace.\n\n"
        "Type 'Amen' in the comments ✨\n\n"
        "#eveningprayer #faith #gratefulthankfulblessed #blessed #dailyinspiration"
    ),
}


def main() -> None:
    """Execute the daily Instagram AI + Logo post job."""
    ist_now = now_ist()
    slot_hour = min(SLOTS.keys(), key=lambda h: abs(h - ist_now.hour))
    slot_label = SLOTS[slot_hour]
    date_str = ist_now.strftime("%Y-%m-%d")

    prompt = (
        f"Write an inspiring, heartfelt Instagram caption for @suraj_suman_suraj "
        f"(Bhushan Mani Suraj) for date {date_str} and slot '{slot_label}'. "
        "Focus on gratitude, morning/evening prayer, faith, or practical life lessons. "
        "Include: (1) an emotional hook, (2) 2-3 short uplifting lines, "
        "(3) a CTA like \"Type 'Amen' in the comments\" or a reflective question, and "
        "(4) 5-7 relevant hashtags (#gratefulthankfulblessed #faith #dailyinspiration #motivation #reels). "
        "Keep it under 100 words. Return only the ready-to-publish caption."
    )
    caption = generate_ai_text(prompt, FALLBACKS[slot_hour])
    res = meta_publish_instagram_photo(IG_ACCOUNT_ID, IG_CARD_IMAGE_URL, caption)
    print(json.dumps({"posted": True, "slot": slot_label, "date": date_str, "result": res}))


if __name__ == "__main__":
    main()
