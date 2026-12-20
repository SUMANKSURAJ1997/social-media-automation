"""Generate and upload structured long-form YouTube videos for surajsumansuraj & Surajthoughts."""

from __future__ import annotations

import json
import os
import tempfile

from automation.clients import now_ist, youtube_upload_video
from automation.history import compute_sha256, is_duplicate_sha256, load_account_history, record_account_upload
from automation.longform_generator import build_longform_video

CHANNEL_CONFIGS = {
    "surajsumansuraj_f5b": {
        "brand_slug": "surajsumansuraj",
        "voice": "hi-IN-MadhurNeural",
        "lang": "hi",
        "token_env": "GOOGLE_YT_SURAJ_F5B_REFRESH_TOKEN",
        "tags": ["surajsumansuraj", "hindi", "psychology", "discipline", "selfimprovement"],
        "episodes": [
            {
                "title": "Discipline Nahi, System Banaiye: Roz Subah Plan Fail Kyun Hota Hai?",
                "description": (
                    "Roz subah bada plan banate ho lekin raat tak kaam adhura reh jaata hai? "
                    "Is video mein jaaniye 3 practical psychology rules jo bina motivation ke aapko consistent rakhte hain.\n\n"
                    "Aapke hisaab se sabse mushkil step kaunsa hai? Comment mein apni raye zaroor batayein!\n\n"
                    "#surajsumansuraj #psychology #discipline #hindi"
                ),
                "sections": [
                    {
                        "heading": "Hook: Roz Plan Fail Kyun Hota Hai?",
                        "on_screen": "Subah 100% josh, shaam tak zero action — asli wajah willpower ki kami nahi hai.",
                        "image_query": "morning sunrise desk notebook focus",
                        "narration": (
                            "Kya aap bhi roz subah uthkar ek bada plan banate hain, lekin raat hote hote "
                            "lagta hai ki aaj bhi kuch khaas nahi ho paaya? Zyadatar log sochte hain ki unmein "
                            "discipline ya willpower ki kami hai. Lekin psychology kehti hai ki problem aapki "
                            "willpower mein nahi, balki aapke daily system mein hai. Aaj ke is video mein hum "
                            "dekhenge ki bina motivation ka intezar kiye aap roz consistent kaise reh sakte hain."
                        ),
                    },
                    {
                        "heading": "Problem: Motivation Trap",
                        "on_screen": "Motivation sirf 10 minute tikta hai; decision fatigue aapka din kha jaata hai.",
                        "image_query": "person thinking stressed office desk",
                        "narration": (
                            "Sabse pehli galti yeh hoti hai ki hum kaam shuru karne ke liye sahi mood ka "
                            "intezar karte hain. Jab aapka dimag subah se chhote chhote decisions leta hai, "
                            "toh shaam tak decision fatigue ho jaati hai. Isiliye shaam ko aap phone scroll "
                            "karne lagte hain aur zaroori kaam kal par tal dete hain."
                        ),
                    },
                    {
                        "heading": "Step 1: 2-Minute Entry Rule",
                        "on_screen": "Kisi bhi mushkil kaam ko sirf 2 minute ke liye shuru karein.",
                        "image_query": "clock stopwatch timer minimal",
                        "narration": (
                            "Pehla rule hai two-minute entry rule. Apne dimag ko yeh mat boliye ki aapko "
                            "do ghante padhna ya kaam karna hai. Sirf yeh boliye ki main sirf do minute "
                            "shuru karunga. Ek baar friction toot jaaye, toh dimag khud flow mein aa jaata hai."
                        ),
                    },
                    {
                        "heading": "Step 2: Environment Design",
                        "on_screen": "Phone ko doosre kamre mein rakhein; sahi kaam ko aasaan banayein.",
                        "image_query": "clean minimalist workspace laptop",
                        "narration": (
                            "Doosra rule hai environment design. Agar aapka phone table par rakha hai, toh "
                            "aapka focus har paanch minute mein tootega. Kaam shuru karne se pehle phone "
                            "doosre kamre mein rakhein aur sirf wahi cheezein saamne rakhein jo us kaam ke liye zaroori hain."
                        ),
                    },
                    {
                        "heading": "Step 3: Night Review Habit",
                        "on_screen": "Sone se pehle kal ke sirf 3 zaroori kaam likh kar soyein.",
                        "image_query": "writing journal pen night lamp",
                        "narration": (
                            "Teesra aur sabse powerful rule hai night review. Sone se pehle agle din ke sirf "
                            "teen sabse zaroori kaam kagaz par likh lein. Subah uthte hi aapko sochna nahi "
                            "padega ki shuru kahan se karna hai."
                        ),
                    },
                    {
                        "heading": "Aapki Raye? (Comment Below)",
                        "on_screen": "In 3 steps me se aap aaj kaunsa step try karenge? Comment me batayein!",
                        "image_query": "mountain summit sunrise success",
                        "narration": (
                            "Toh yaad rakhiye, consistency bade plans se nahi, chhote aur aasaan systems se aati hai. "
                            "Ab aap batayein — in teen steps mein se aapko sabse mushkil kya lagta hai aur aaj raat "
                            "aap kaunsa rule try karne wale hain? Comment mein apni raye zaroor likhein aur channel ko subscribe karein."
                        ),
                    },
                ],
            },
            {
                "title": "Overthinking Band Karne Ka Sabse Practical Psychological Tarika",
                "description": (
                    "Kya aapka dimag bhi raat ko purani baatein aur future ki tension ghumata rehta hai? "
                    "Jaaniye 3 proven mental shifts jo overthinking ko turant shant karte hain.\n\n"
                    "Aap sabse zyada kis baat par overthink karte hain? Comment mein share karein!\n\n"
                    "#surajsumansuraj #overthinking #mindset #hindi"
                ),
                "sections": [
                    {
                        "heading": "Hook: Raat Ko Dimag Kyun Nahi Rukta?",
                        "on_screen": "Sote waqt purani galtiyan aur kal ki tension — dimag ko shant kaise karein?",
                        "image_query": "night sky stars calm lake",
                        "narration": (
                            "Kya aapke saath bhi aisa hota hai ki din bhar sab theek chalta hai, lekin raat ko "
                            "bistar par jaate hi dimag purani baatein aur future ki tension ghumana shuru kar deta hai? "
                            "Overthinking ko sirf 'mat socho' bolkar nahi roka ja sakta. Aaj hum 3 practical "
                            "psychological tarike samjhenge jo turant kaam karte hain."
                        ),
                    },
                    {
                        "heading": "Problem: Open Loops in Brain",
                        "on_screen": "Adhoori baatein aur bina likhe hue darr dimag ko loop mein phansa dete hain.",
                        "image_query": "maze puzzle thinking mind",
                        "narration": (
                            "Psychology mein ise Zeigarnik Effect kehte hain. Jab koi sawal ya kaam dimag mein "
                            "adhoora rehta hai, toh brain use baar baar yaad dilata hai taaki aap use bhool na jayein. "
                            "Isiliye bina likhe hui chinta raat ko sabse zyada pareshan karti hai."
                        ),
                    },
                    {
                        "heading": "Fix 1: Brain Dump on Paper",
                        "on_screen": "Jo dimag mein chal raha hai, use 3 minute mein kagaz par utaar dein.",
                        "image_query": "notebook pen writing calm",
                        "narration": (
                            "Pehla tarika hai brain dump. Ek notebook lein aur teen minute mein jo bhi tension "
                            "dimag mein chal rahi hai use bina soche likh dein. Jaise hi dimag dekhta hai ki baat "
                            "record ho gayi hai, uska alarm bajna band ho jaata hai."
                        ),
                    },
                    {
                        "heading": "Fix 2: Control vs No-Control Filter",
                        "on_screen": "Kya yeh mere control mein hai? Agar nahi, toh energy bachayein.",
                        "image_query": "compass direction map",
                        "narration": (
                            "Doosra tarika hai control filter. Apni har chinta ko do hisson mein baantein: "
                            "pehla, jise aap aaj action lekar badal sakte hain; aur doosra, jo aapke haath mein nahi hai. "
                            "Jo control mein nahi hai us par sochna sirf energy barbaad karna hai."
                        ),
                    },
                    {
                        "heading": "Fix 3: 5-Minute Action Shift",
                        "on_screen": "Sochne se darr badhta hai; chhote action se confidence aata hai.",
                        "image_query": "running morning trail sunlight",
                        "narration": (
                            "Teesra tarika hai action shift. Overthinking hamesha inaction se badhti hai. "
                            "Kisi bhi samasya par ek chhota step — chahe ek call karna ho ya ek page padhna — "
                            "turant aapke dimag ko problem-solving mode mein le aata hai."
                        ),
                    },
                    {
                        "heading": "Aapka Opinion Kya Hai?",
                        "on_screen": "Aapka dimag sabse zyada kab overthink karta hai? Comment mein likhein!",
                        "image_query": "peaceful sunrise forest",
                        "narration": (
                            "Yaad rakhiye, aapka dimag aapka dushman nahi hai — use bas sahi direction chahiye. "
                            "Comment mein batayein ki aapka dimag sabse zyada kis waqt overthink karta hai, "
                            "aur aise hi practical Hindi videos ke liye subscribe zaroor karein."
                        ),
                    },
                ],
            },
        ],
    },
    "surajthoughts": {
        "brand_slug": "surajthoughts",
        "voice": "en-US-AndrewNeural",
        "lang": "en",
        "token_env": "GOOGLE_YT_SURAJTHOUGHTS_REFRESH_TOKEN",
        "tags": ["surajthoughts", "mindset", "motivation", "habits", "selfimprovement"],
        "episodes": [
            {
                "title": "Stop Waiting for Motivation: The 3-Step System That Actually Builds Consistency",
                "description": (
                    "Tired of starting strong on Monday and losing momentum by Wednesday? "
                    "Here is the 3-step mindset and habit framework that removes friction so you show up even on low-energy days.\n\n"
                    "Which step do you struggle with most? Share your honest thoughts in the comments!\n\n"
                    "#surajthoughts #mindset #consistency #habits"
                ),
                "sections": [
                    {
                        "heading": "Hook: Why Monday Plans Collapse by Wednesday",
                        "on_screen": "You don't have a laziness problem — you have a friction problem.",
                        "image_query": "runner starting line morning",
                        "narration": (
                            "Have you ever noticed how easy it feels to plan your whole life at midnight, "
                            "only to ignore every single task the next afternoon? Most people blame laziness "
                            "or lack of motivation. The real reason is much simpler: you built a routine for "
                            "your best day, not your average tired day. In the next few minutes, let's fix that."
                        ),
                    },
                    {
                        "heading": "The Problem: The Motivation Illusion",
                        "on_screen": "Action creates motivation — motivation rarely creates action.",
                        "image_query": "busy city street time lapse",
                        "narration": (
                            "We are taught to wait until we feel inspired before we start. But psychology shows "
                            "the exact opposite happens: momentum and clarity show up after you begin, not before. "
                            "When a task looks too big, your brain treats it as a threat and pushes you toward easy distractions."
                        ),
                    },
                    {
                        "heading": "Step 1: Shrink the Starting Line",
                        "on_screen": "Make your daily minimum so small you cannot say no.",
                        "image_query": "minimalist desk notebook coffee",
                        "narration": (
                            "First, shrink the starting line. Instead of committing to an hour-long workout "
                            "or two hours of deep study, set a non-negotiable minimum of five minutes. "
                            "On hard days, five minutes keeps the identity alive; on good days, you will naturally keep going."
                        ),
                    },
                    {
                        "heading": "Step 2: Remove the First 10 Seconds of Friction",
                        "on_screen": "Prepare tonight so tomorrow's choice is effortless.",
                        "image_query": "organized desk laptop clean",
                        "narration": (
                            "Second, eliminate the first ten seconds of friction. Lay out your gear, open the document, "
                            "or place your book on your desk the night before. Every small obstacle you remove "
                            "doubles the chance you will follow through."
                        ),
                    },
                    {
                        "heading": "Step 3: Track Streaks Without Perfection",
                        "on_screen": "Never miss twice — one off day never breaks a habit.",
                        "image_query": "mountain hiker trail sunrise",
                        "narration": (
                            "Third, follow the 'never miss twice' rule. Life happens, and you will miss a day. "
                            "What ruins progress isn't the first missed day — it's letting guilt turn one day into two weeks. "
                            "Reset immediately the very next day."
                        ),
                    },
                    {
                        "heading": "What's Your Take? (Comment Below)",
                        "on_screen": "Which of these 3 steps will you test this week? Share below!",
                        "image_query": "golden hour horizon inspiration",
                        "narration": (
                            "Consistency isn't about being superhuman; it's about making the right action the easiest choice. "
                            "Tell me in the comments which of these three steps you're going to apply this week, "
                            "and subscribe to Surajthoughts for more grounded mindset breakdowns."
                        ),
                    },
                ],
            },
            {
                "title": "Why Comparing Yourself to Others Quietly Destroys Your Focus (And How to Reset)",
                "description": (
                    "Social media makes everyone else look ten steps ahead. "
                    "Learn how comparison drains your mental energy and 3 grounded shifts to reclaim your focus.\n\n"
                    "Do you agree with this mindset shift? Share your honest opinion below!\n\n"
                    "#surajthoughts #focus #mindset #selfgrowth"
                ),
                "sections": [
                    {
                        "heading": "Hook: The Hidden Cost of Constant Comparison",
                        "on_screen": "Scrolling other people's highlight reels steals energy from your own path.",
                        "image_query": "person looking out window city",
                        "narration": (
                            "Every time you open your phone and see someone younger, faster, or seemingly more successful, "
                            "something subtle happens: your own progress suddenly feels worthless. Comparison doesn't push "
                            "you forward — it quietly convinces you that you're already too late."
                        ),
                    },
                    {
                        "heading": "Problem: Highlight Reel vs Behind-the-Scenes",
                        "on_screen": "You compare your messy middle to everyone else's edited final chapter.",
                        "image_query": "camera lens photography studio",
                        "narration": (
                            "The trap is simple: you see every doubt, mistake, and slow day in your own life, "
                            "while you only see the polished final results of strangers online. That uneven scoreboard "
                            "guarantees you will feel behind even when you are improving."
                        ),
                    },
                    {
                        "heading": "Shift 1: Measure Against 30 Days Ago",
                        "on_screen": "Your only fair benchmark is who you were last month.",
                        "image_query": "calendar journal planning desk",
                        "narration": (
                            "First, change your scoreboard. At the end of each week, write down one skill, habit, or "
                            "lesson you know today that you didn't know thirty days ago. Real confidence comes from measurable personal growth."
                        ),
                    },
                    {
                        "heading": "Shift 2: Audit Your Input Diet",
                        "on_screen": "Mute accounts that trigger anxiety; follow builders who teach process.",
                        "image_query": "headphones music focus desk",
                        "narration": (
                            "Second, audit what you consume in the first thirty minutes of your morning. "
                            "If certain feeds leave you anxious instead of curious, mute them for one week and watch how quickly your focus returns."
                        ),
                    },
                    {
                        "heading": "Shift 3: Build One Small Proof Daily",
                        "on_screen": "Confidence is built by keeping one small promise to yourself every day.",
                        "image_query": "sunrise ocean waves calm",
                        "narration": (
                            "Third, stack small daily proof. When you keep one promise to yourself every single day — "
                            "whether it's twenty minutes of learning or finishing a tough task — nobody else's timeline can rattle you."
                        ),
                    },
                    {
                        "heading": "Your Opinion? (Comment Below)",
                        "on_screen": "What helps you stay focused on your own lane? Let us know below!",
                        "image_query": "forest path sunlight morning",
                        "narration": (
                            "Your pace is yours for a reason. Drop your honest thought in the comments: what is the biggest "
                            "distraction pulling you into comparison right now? Subscribe to Surajthoughts for more weekly mindset resets."
                        ),
                    },
                ],
            },
        ],
    },
}


def main() -> None:
    """Generate and upload the next unseen long-form episode for the requested channel."""
    account_slug = os.environ["ACCOUNT_SLUG"].strip()
    cfg = CHANNEL_CONFIGS[account_slug]
    history = load_account_history(account_slug)
    used_titles = {str(r.get("title", "")).strip().lower() for r in history}

    episode = next(
        (ep for ep in cfg["episodes"] if ep["title"].strip().lower() not in used_titles),
        None,
    )
    if not episode:
        print(json.dumps({"skipped": True, "reason": "all-planned-episodes-uploaded", "account": account_slug}))
        return

    with tempfile.TemporaryDirectory() as tmpdir:
        out_mp4 = os.path.join(tmpdir, f"{account_slug}_longform.mp4")
        build_longform_video(
            account_slug=cfg["brand_slug"],
            voice=cfg["voice"],
            sections=episode["sections"],
            output_mp4=out_mp4,
        )
        sha256_hex = compute_sha256(out_mp4)
        if is_duplicate_sha256(account_slug, sha256_hex):
            print(json.dumps({"skipped": True, "reason": "duplicate-sha256", "title": episode["title"]}))
            return

        yt_res = youtube_upload_video(
            file_path=out_mp4,
            title=episode["title"],
            description=episode["description"],
            default_language=cfg["lang"],
            tags=cfg["tags"],
            refresh_token_env=cfg["token_env"],
        )

    record_account_upload(account_slug, None, episode["title"], sha256_hex, episode["title"])
    print(
        json.dumps(
            {
                "uploaded": True,
                "account": account_slug,
                "date_ist": now_ist().strftime("%Y-%m-%d %H:%M IST"),
                "title": episode["title"],
                "youtubeId": yt_res.get("id"),
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
