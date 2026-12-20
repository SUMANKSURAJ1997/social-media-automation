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
        "voice": "hi-IN-MadhurNeural",
        "lang": "hi",
        "token_env": "GOOGLE_YT_SURAJTHOUGHTS_REFRESH_TOKEN",
        "tags": ["surajthoughts", "hindi", "mindset", "motivation", "consistency"],
        "episodes": [
            {
                "title": "Motivation Ka Intezar Band Karein: Roz Consistent Rehne Ka 3-Step Hindi System",
                "description": (
                    "Monday ko josh aur Wednesday tak sab band? Is video mein jaaniye 3 practical mindset shifts "
                    "jo bina motivation ke aapko roz consistent rakhte hain.\n\n"
                    "In 3 steps mein se aapko sabse zyada kis mein dikkat aati hai? Comment mein apni raye batayein!\n\n"
                    "#surajthoughts #mindset #consistency #hindi"
                ),
                "sections": [
                    {
                        "heading": "Hook: Monday Ka Josh Wednesday Tak Khatam Kyun?",
                        "on_screen": "Aap lazy nahi hain — aapka starting system galat hai.",
                        "image_query": "runner starting line morning",
                        "narration": (
                            "Kya aapne kabhi notice kiya hai ki raat ko hum poori zindagi badalne ka plan "
                            "bana lete hain, lekin agle din dopahar tak ek bhi kaam shuru nahi hota? "
                            "Zyadatar log khud ko lazy bolte hain. Lekin asli wajah bahut simple hai: "
                            "aapne apna routine apne sabse energetic din ke hisaab se banaya hai, thake hue din ke hisaab se nahi. "
                            "Aaj ke is video mein hum is problem ko jad se solve karenge."
                        ),
                    },
                    {
                        "heading": "Problem: Motivation Ka Dhokha",
                        "on_screen": "Action se motivation aata hai — motivation se action nahi.",
                        "image_query": "busy city street time lapse",
                        "narration": (
                            "Humein sikhaya gaya hai ki pehle mood aayega, tab kaam karenge. Lekin asliyat "
                            "bilkul ulti hai: clarity aur confidence kaam shuru karne ke baad aate hain, pehle nahi. "
                            "Jab goal bahut bada lagta hai, toh aapka dimag use khatra samajhkar aapko phone aur distraction ki taraf bhej deta hai."
                        ),
                    },
                    {
                        "heading": "Step 1: Starting Line Chhoti Karein",
                        "on_screen": "Apna daily minimum itna chhota rakhein ki mana karna mushkil ho.",
                        "image_query": "minimalist desk notebook coffee",
                        "narration": (
                            "Pehla step hai starting line chhoti karna. Do ghante padhne ya ek ghanta workout "
                            "karne ki jagah apna daily minimum sirf paanch minute rakhein. Bure din mein "
                            "paanch minute aapki aadat zinda rakhega, aur acche din mein aap khud aage badh jayenge."
                        ),
                    },
                    {
                        "heading": "Step 2: Pehle 10 Second Ka Friction Hatayein",
                        "on_screen": "Raat ko hi sab tayyar rakhein taaki subah sochna na pade.",
                        "image_query": "organized desk laptop clean",
                        "narration": (
                            "Doosra step hai pehle das second ka friction hatana. Apni kitaab, laptop ya workout "
                            "kapde raat ko hi saamne rakhein. Jitna kam sochna padega, kaam hone ka chance utna hi double ho jayega."
                        ),
                    },
                    {
                        "heading": "Step 3: Never Miss Twice Rule",
                        "on_screen": "Ek din chhoot jaaye toh chalega, lagatar do din kabhi mat chhodein.",
                        "image_query": "mountain hiker trail sunrise",
                        "narration": (
                            "Teesra rule hai never miss twice. Zindagi mein kabhi na kabhi ek din zaroor chhootega. "
                            "Progress pehle chhoote hue din se nahi rukti, balki guilt mein aakar doosra aur teesra din "
                            "chhodne se rukti hai. Agle hi din turant reset karein."
                        ),
                    },
                    {
                        "heading": "Aapki Raye? (Comment Below)",
                        "on_screen": "Is hafte aap kaunsa step try karenge? Comment mein apni raye likhein!",
                        "image_query": "golden hour horizon inspiration",
                        "narration": (
                            "Consistency kisi superhuman power se nahi, balki sahi kaam ko aasaan banane se aati hai. "
                            "Comment mein batayein ki is hafte aap in teeno mein se kaunsa step try karne wale hain, "
                            "aur aise hi grounded Hindi mindset videos ke liye Surajthoughts ko subscribe zaroor karein."
                        ),
                    },
                ],
            },
            {
                "title": "Doosron Se Compare Karna Aapke Focus Ko Kaise Barbaad Karta Hai? (3 Hindi Resets)",
                "description": (
                    "Social media dekhkar lagta hai ki sab aage nikal gaye aur aap peeche reh gaye? "
                    "Jaaniye comparison trap se bahar nikalne ke 3 practical Hindi tarike.\n\n"
                    "Kya aap bhi is mindset shift se sehmat hain? Comment mein apni raye zaroor batayein!\n\n"
                    "#surajthoughts #focus #mindset #hindi"
                ),
                "sections": [
                    {
                        "heading": "Hook: Comparison Ki Chhupi Hui Keemat",
                        "on_screen": "Doosron ki highlight reel dekhkar apna din barbaad na karein.",
                        "image_query": "person looking out window city",
                        "narration": (
                            "Har baar jab aap phone kholte hain aur kisi ko khud se aage ya zyada successful dekhte hain, "
                            "toh aapki apni mehnat achanak bekaar lagne lagti hai. Comparison aapko aage nahi badhata — "
                            "woh chupchaap aapke dimag mein yeh daal deta hai ki ab bahut der ho chuki hai."
                        ),
                    },
                    {
                        "heading": "Problem: Apna Sangharsh vs Doosron Ka Result",
                        "on_screen": "Aap apni mehnat ke beech ke din ko doosron ke final result se compare karte hain.",
                        "image_query": "camera lens photography studio",
                        "narration": (
                            "Asli trap yeh hai ki aap apni har galti aur thakaan dekhte hain, jabki internet par "
                            "logon ke sirf edited aur best moments dikhte hain. Is galat comparison se aap "
                            "behtar hote hue bhi hamesha peeche mehsoos karte hain."
                        ),
                    },
                    {
                        "heading": "Reset 1: 30 Din Pehle Wale Khud Se Compare Karein",
                        "on_screen": "Aapka asli competition pichle mahine wala aap khud hai.",
                        "image_query": "calendar journal planning desk",
                        "narration": (
                            "Pehla reset hai apna scoreboard badalna. Har Sunday ek line likhein ki aapne pichle "
                            "tees din mein kaunsi ek nayi skill ya aadat seekhi. Asli confidence apni growth dekhkar aata hai."
                        ),
                    },
                    {
                        "heading": "Reset 2: Subah Ka Content Diet Check Karein",
                        "on_screen": "Jo accounts anxiety dein unhe mute karein; jo process sikhayein unhe follow karein.",
                        "image_query": "headphones music focus desk",
                        "narration": (
                            "Doosra reset hai apne subah ke pehle tees minute bachana. Jo bhi accounts aapko "
                            "inspire karne ke bajay tension dete hain, unhe ek hafte ke liye mute karke dekhein — "
                            "aapka focus turant wapas aayega."
                        ),
                    },
                    {
                        "heading": "Reset 3: Roz Khud Se Ek Chhota Wada Nibhayein",
                        "on_screen": "Confidence roz khud se kiya ek chhota wada poora karne se banta hai.",
                        "image_query": "sunrise ocean waves calm",
                        "narration": (
                            "Teesra reset hai daily proof banana. Jab aap roz khud se kiya ek chhota wada poora karte hain — "
                            "chahe bees minute seekhna ho ya ek kaam khatam karna — toh kisi aur ki speed se aapko farak nahi padta."
                        ),
                    },
                    {
                        "heading": "Aapki Raye? (Comment Below)",
                        "on_screen": "Focus banaye rakhne ke liye aap kya karte hain? Comment mein batayein!",
                        "image_query": "forest path sunlight morning",
                        "narration": (
                            "Aapki raftaar aapki apni hai. Comment mein apni raye likhein ki aapko sabse zyada "
                            "kis cheez se comparison hota hai, aur Surajthoughts ko subscribe karna na bhulein."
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
