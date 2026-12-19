"""Publish 4x daily AI psychology posts to Psychology Simplified Facebook Page."""

from __future__ import annotations

import json
import os

from automation.clients import generate_ai_text, meta_post_facebook_photo, meta_post_facebook_text, now_ist
from automation.config import FB_PAGE_PSYCHOLOGY_SIMPLIFIED

SLOTS = {
    9: "9:00 AM Morning Mindset & Motivation",
    13: "1:00 PM Focus, Habits & Decision-Making",
    18: "6:00 PM Social Psychology & Relationships",
    21: "9:00 PM Night Reflection, Memory & Sleep Science",
}


def main() -> None:
    """Execute the daily Psychology Simplified Facebook post job."""
    ist_now = now_ist()
    slot_hour = min(SLOTS.keys(), key=lambda h: abs(h - ist_now.hour))
    slot_label = SLOTS[slot_hour]
    date_str = ist_now.strftime("%Y-%m-%d")

    fallback = (
        "Why do we remember unfinished tasks better than completed ones?\n\n"
        "In psychology, this is known as the Zeigarnik Effect: your brain keeps open loops active "
        "in working memory until you either finish them or write them down.\n\n"
        "Takeaway: Brain-dump your top 3 tasks before bed to sleep deeper.\n"
        "Which unfinished task is on your mind right now?\n\n"
        "#PsychologySimplified #CognitiveBias #Mindset #Habits"
    )
    prompt = (
        f"Write an original, engaging, scientifically grounded psychology post for the Facebook Page "
        f"'Psychology Simplified' for {date_str} ({slot_label}). "
        "Include: (1) a curiosity-sparking hook, (2) a clear 2-3 sentence explanation of a real "
        "psychological concept or cognitive bias, (3) one practical takeaway, "
        "(4) a short question to encourage comments, and (5) 3-5 relevant hashtags. "
        "Keep it under 140 words. Return only the ready-to-publish Facebook post text."
    )
    post_text = generate_ai_text(prompt, fallback)
    local_logo = os.path.join("assets", "logos", "psychology_simplified.jpg")
    if os.path.exists(local_logo):
        res = meta_post_facebook_photo(FB_PAGE_PSYCHOLOGY_SIMPLIFIED, post_text, file_path=local_logo)
    else:
        res = meta_post_facebook_text(FB_PAGE_PSYCHOLOGY_SIMPLIFIED, post_text)
    print(json.dumps({"posted": True, "slot": slot_label, "date": date_str, "result": res}))


if __name__ == "__main__":
    main()
