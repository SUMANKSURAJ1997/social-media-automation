"""Publish 3x daily AI + Logo photo posts to all 7 Facebook Pages."""

from __future__ import annotations

import json
import os

from automation.clients import (
    generate_ai_text,
    meta_post_facebook_photo,
    now_ist,
)
from automation.config import FB_ALL_PAGES, FB_CARD_BASE_URL

SLOTS = {
    9: "9:00 AM IST Morning Post",
    14: "2:00 PM IST Afternoon Post",
    20: "8:00 PM IST Evening Post",
}


def main() -> None:
    """Execute the daily 7-page Facebook photo post job."""
    ist_now = now_ist()
    slot_hour = min(SLOTS.keys(), key=lambda h: abs(h - ist_now.hour))
    slot_label = SLOTS[slot_hour]
    date_str = ist_now.strftime("%Y-%m-%d")

    results = []
    for page in FB_ALL_PAGES:
        fallback = (
            f"{page['name']} — {slot_label}\n\n"
            f"Daily insight from {page['name']}. What is your take on this today?\n\n"
            f"#{page['slug'].replace('-', '')} #daily #learning #growth"
        )
        prompt = (
            f"Write an original, engaging Facebook photo caption for the Page '{page['name']}'. "
            f"Niche: {page['niche']} Date: {date_str}, Slot: {slot_label}. "
            "Include: (1) a strong hook, (2) 2-3 concise sentences of value, "
            "(3) a short question to spark comments, and (4) 3-4 relevant hashtags. "
            "Keep it under 110 words. Return only the ready-to-publish caption text."
        )
        caption = generate_ai_text(prompt, fallback)
        local_logo = os.path.join("assets", "logos", page["image_file"])
        if os.path.exists(local_logo):
            fb_res = meta_post_facebook_photo(page["id"], caption, file_path=local_logo)
        else:
            image_url = f"{FB_CARD_BASE_URL}/{page['image_file']}"
            fb_res = meta_post_facebook_photo(page["id"], caption, image_url=image_url)
        results.append({"page": page["name"], "pageId": page["id"], "result": fb_res})

    print(json.dumps({"posted": True, "slot": slot_label, "count": len(results), "results": results}))


if __name__ == "__main__":
    main()
