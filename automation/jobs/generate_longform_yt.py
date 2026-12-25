"""Generate and upload structured long-form YouTube videos for surajsumansuraj & Surajthoughts."""

from __future__ import annotations

import json
import os
import tempfile

import requests

from automation.clients import now_ist, verify_youtube_channel, youtube_service, youtube_upload_video
from automation.history import compute_sha256, is_duplicate_sha256, load_account_history, record_account_upload
from automation.longform_episodes import EXTRA_EPISODES
from automation.longform_generator import build_longform_video

CHANNEL_CONFIGS = {
    "surajsumansuraj_f5b": {
        "brand_slug": "surajsumansuraj",
        "voice": "hi-IN-MadhurNeural",
        "lang": "hi",
        "token_env": "GOOGLE_YT_SURAJ_F5B_REFRESH_TOKEN",
        "expected_channel_id": "UCRxPzN4WtxHqeQw0I2hJaaw",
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
        "expected_channel_id": "UCRgsMbrQxx5taF40M9tONiA",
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
    "wild_wonders": {
        "brand_slug": "animal_life",
        "voice": "en-US-GuyNeural",
        "lang": "en",
        "token_env": "GOOGLE_YT_WILDWONDERS_REFRESH_TOKEN",
        "expected_channel_id": "UCDjUnkht0HUXCnyEJghBgpA",
        "tags": ["wildlife", "nature", "animals", "documentary", "wildwondersdaily"],
        "episodes": [
            {
                "title": "How Extreme Mountain Animals Survive Vertical Cliffs and Freezing Storms",
                "description": (
                    "Ever wonder how mountain goats and snow leopards survive 160-foot vertical cliffs where one slip is fatal? "
                    "Discover the biology and survival engineering behind nature's toughest climbers.\n\n"
                    "Which animal's survival skill amazes you most? Share your opinion in the comments!\n\n"
                    "#wildlife #nature #animals #wildwondersdaily"
                ),
                "sections": [
                    {
                        "heading": "Hook: Survival on a Two-Inch Ledge",
                        "on_screen": "Mountain goats climb near-vertical dams and cliffs with zero safety gear.",
                        "image_query": "mountain goat cliff rock",
                        "narration": (
                            "Most wildlife clips look impressive for five seconds, but the real story is how these animals "
                            "survive places where humans cannot even stand. High in the Rockies and Himalayas, mountain goats "
                            "walk calmly across two-inch rock ledges above thousand-foot drops."
                        ),
                    },
                    {
                        "heading": "The Adaptation: Split Rubber-Like Hooves",
                        "on_screen": "Two independent toes grip tiny rock cracks like natural climbing shoes.",
                        "image_query": "alpine mountain peaks snow",
                        "narration": (
                            "Their secret is specialized hoof anatomy. Each hoof has two flexible toes that spread apart "
                            "and wrap around microscopic rock edges, while a soft inner pad acts like high-friction rubber."
                        ),
                    },
                    {
                        "heading": "Predator & Prey: Snow Leopard Precision",
                        "on_screen": "A 50-foot leap and a tail built for mid-air balance.",
                        "image_query": "snow leopard wildlife mountain",
                        "narration": (
                            "Right behind them is the snow leopard, using a thick tail nearly as long as its body "
                            "as a counterbalance while sprinting across steep, icy ridges at high altitude."
                        ),
                    },
                    {
                        "heading": "Your Opinion? (Comment Below)",
                        "on_screen": "Which mountain animal has the smartest survival adaptation? Comment below!",
                        "image_query": "eagle flying mountain valley",
                        "narration": (
                            "Nature solves impossible engineering problems every single day. "
                            "Which wild animal's survival skill amazes you the most? Drop your opinion in the comments "
                            "and subscribe to Wild Wonder's Daily for more real wildlife stories."
                        ),
                    },
                ],
            },
        ],
    },
    "wealth_wise": {
        "brand_slug": "wealthwise",
        "voice": "en-US-AndrewNeural",
        "lang": "en",
        "token_env": "GOOGLE_YT_WEALTHWISE_REFRESH_TOKEN",
        "expected_channel_id": "UCj-N9ruZT-znTWPp1c_q6SQ",
        "tags": ["personalfinance", "savingmoney", "moneymindset", "wealthwise", "investing"],
        "episodes": [
            {
                "title": "5 Psychological Money Traps Quietly Keeping Smart People Broke",
                "description": (
                    "Earning more money doesn't automatically build savings if hidden psychological traps drain your paycheck. "
                    "Here are 5 practical money habits in plain English to stop month-end stress.\n\n"
                    "Which money trap do you see most often? Share your view in the comments!\n\n"
                    "#personalfinance #moneymindset #wealthwise"
                ),
                "sections": [
                    {
                        "heading": "Hook: Why Higher Income Still Leaves Zero Savings",
                        "on_screen": "When your income rises, lifestyle creep quietly rises right beside it.",
                        "image_query": "wallet money budget desk",
                        "narration": (
                            "Have you noticed how people who earn twice as much as they did five years ago still feel "
                            "just as stressed before payday? The problem is rarely income alone — it's five silent "
                            "psychological traps that drain your bank account before you notice."
                        ),
                    },
                    {
                        "heading": "Trap 1 & 2: Frictionless Payments & False Discounts",
                        "on_screen": "Tap-to-pay removes spending pain; '50% off' still costs 100% of what you didn't need.",
                        "image_query": "smartphone contactless payment store",
                        "narration": (
                            "First, digital tap-to-pay removes the physical feeling of handing over cash, making small "
                            "impulse buys effortless. Second, fake urgency sales trick your brain into thinking you saved "
                            "money on things you never planned to buy."
                        ),
                    },
                    {
                        "heading": "The Fix: Pay Yourself First Automation",
                        "on_screen": "Move 20% to savings on payday before spending a single dollar.",
                        "image_query": "piggy bank savings jar coins",
                        "narration": (
                            "The simplest fix is automatic transfer on payday. Move your savings first, and live freely "
                            "on whatever remains without guilt or complex spreadsheets."
                        ),
                    },
                    {
                        "heading": "Your Opinion? (Comment Below)",
                        "on_screen": "Which expense drains your monthly budget fastest? Comment below!",
                        "image_query": "financial chart growth notebook",
                        "narration": (
                            "Building wealth is mostly behavior, not complex math. "
                            "Which monthly expense is the hardest for you to cut back on? Share your opinion below "
                            "and subscribe to Wealth Wise for practical weekly breakdowns."
                        ),
                    },
                ],
            },
        ],
    },
    "unsolved_science": {
        "brand_slug": "unsolved_science",
        "voice": "en-US-AndrewNeural",
        "lang": "en",
        "token_env": "GOOGLE_YT_UNSOLVED_REFRESH_TOKEN",
        "expected_channel_id": "UCBtsvnUdmNA2JZHCq5Fhy5Q",
        "tags": ["science", "neuroscience", "space", "mystery", "unsolvedscience"],
        "episodes": [
            {
                "title": "5 Weird Tricks Your Brain Plays on You in Total Darkness",
                "description": (
                    "Ever heard your name in fan noise or seen faint shapes in a pitch-dark room? "
                    "Science explains why your brain invents sights and sounds when sensory input drops.\n\n"
                    "Have you ever experienced this in the dark? Tell us in the comments!\n\n"
                    "#science #neuroscience #unsolvedscience #mystery"
                ),
                "sections": [
                    {
                        "heading": "Hook: Why Darkness Makes Your Brain Hallucinate",
                        "on_screen": "When your eyes get zero light, your visual cortex starts guessing.",
                        "image_query": "night forest darkness stars",
                        "narration": (
                            "Stand in a pitch-black room for ten minutes and something strange happens: your brain "
                            "begins generating faint flashes, shadows, or even sounds like your own name in white noise. "
                            "You aren't imagining things — it's real neuroscience."
                        ),
                    },
                    {
                        "heading": "The Science: Pattern-Seeking Under Low Input",
                        "on_screen": "Your brain prefers a false alarm over missing a real threat.",
                        "image_query": "human brain neuron science",
                        "narration": (
                            "Called pareidolia and sensory deprivation adaptation, your brain is wired to predict "
                            "faces and voices out of random noise. Evolution favored ancestors who heard a rustle "
                            "and assumed danger over those who ignored it."
                        ),
                    },
                    {
                        "heading": "Your Opinion? (Comment Below)",
                        "on_screen": "Have you ever heard your name in shower or fan noise? Share below!",
                        "image_query": "deep space nebula galaxy",
                        "narration": (
                            "Your brain is constantly filling in blanks behind the scenes. "
                            "Have you ever experienced an eerie trick in total darkness or white noise? "
                            "Share your story in the comments and subscribe to UnsolvedScience_Suraj."
                        ),
                    },
                ],
            },
        ],
    },
    "fifalife": {
        "brand_slug": "football_fifa",
        "voice": "en-US-GuyNeural",
        "lang": "en",
        "token_env": "GOOGLE_YT_FIFALIFE_REFRESH_TOKEN",
        "expected_channel_id": "UCtA_SV-25hvz4p0P-YD2wPA",
        "tags": ["football", "soccer", "championsleague", "worldcup", "fifalife"],
        "episodes": [
            {
                "title": "Why One Tactical Switch Changes Entire Champions League Knockout Ties",
                "description": (
                    "Forget 15-minute highlights — here is how modern managers invert fullbacks and press triggers "
                    "to flip knockout matches in minutes.\n\n"
                    "Who is the smartest tactical manager in football right now? Drop your opinion below!\n\n"
                    "#football #championsleague #tactics #fifalife"
                ),
                "sections": [
                    {
                        "heading": "Hook: How Matches Are Won Before Half-Time",
                        "on_screen": "One midfield overload can neutralize a world-class attack.",
                        "image_query": "football stadium night pitch",
                        "narration": (
                            "When a knockout tie suddenly flips in twenty minutes, fans often blame fitness or luck. "
                            "Look closer at the touchline and you'll usually spot one subtle tactical adjustment "
                            "creating an extra man in midfield."
                        ),
                    },
                    {
                        "heading": "The Breakdown: Inverted Fullbacks & Press Traps",
                        "on_screen": "Stepping a defender into midfield locks down counter-attacks.",
                        "image_query": "soccer ball grass pitch",
                        "narration": (
                            "By tucking one fullback inside next to the holding midfielder, teams build a three-versus-two "
                            "central advantage, cutting off passing lanes before the opponent's wingers ever touch the ball."
                        ),
                    },
                    {
                        "heading": "Your Opinion? (Comment Below)",
                        "on_screen": "Which club plays the smartest tactics this season? Comment below!",
                        "image_query": "soccer trophy stadium lights",
                        "narration": (
                            "Tactics decide margins at the highest level. "
                            "Who do you think is the sharpest tactical manager in world football right now? "
                            "Drop your opinion in the comments and subscribe to fifalife."
                        ),
                    },
                ],
            },
        ],
    },
    "the_wealth_lab": {
        "brand_slug": "the_wealth_lab",
        "voice": "en-US-AndrewNeural",
        "lang": "en",
        "token_env": "GOOGLE_YT_WEALTHLAB_REFRESH_TOKEN",
        "expected_channel_id": "UCsvHrr4kuqFmlO4v7MwydCA",
        "tags": ["investing", "compounding", "indexfunds", "thewealthlab", "personalfinance"],
        "episodes": [
            {
                "title": "The First $100K Math: Why Compounding Feels Slow at First (And Explodes Later)",
                "description": (
                    "Why does saving your first $100,000 feel painfully slow while the next $100,000 arrives in half the time? "
                    "Here is the exact compounding math every long-term investor should understand.\n\n"
                    "What investing milestone are you aiming for next? Share your view below!\n\n"
                    "#investing #compounding #thewealthlab #finance"
                ),
                "sections": [
                    {
                        "heading": "Hook: Why Early Investing Feels Broken",
                        "on_screen": "In years 1 to 5, your contributions do 85% of the heavy lifting.",
                        "image_query": "stock market chart financial data",
                        "narration": (
                            "Most beginners quit investing in year two or three because their portfolio barely seems "
                            "to move. The math isn't broken — compounding is back-loaded, and the first milestone "
                            "is always the hardest climb."
                        ),
                    },
                    {
                        "heading": "The Math: Contributions vs Compounding Engine",
                        "on_screen": "At 8% annual return, $100K generates $8,000/year on its own.",
                        "image_query": "calculator financial planning desk",
                        "narration": (
                            "When you start with ten thousand dollars, an eight percent return adds only eight hundred "
                            "dollars a year. Once you cross one hundred thousand, that exact same return adds eight thousand "
                            "dollars automatically — and keeps accelerating."
                        ),
                    },
                    {
                        "heading": "Your Opinion? (Comment Below)",
                        "on_screen": "Which investing habit helped you stay consistent? Share below!",
                        "image_query": "city skyline sunset finance",
                        "narration": (
                            "Time and low fees beat chasing hype every single decade. "
                            "What is the biggest lesson you've learned about compounding so far? "
                            "Share your opinion in the comments and subscribe to The Wealth Lab."
                        ),
                    },
                ],
            },
        ],
    },
}


def generate_dynamic_episode(
    account_slug: str,
    cfg: dict[str, object],
    used_titles: set[str],
) -> dict[str, object] | None:
    """Generate a fresh structured episode via Gemini API if GEMINI_API_KEY is configured."""
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None
    lang_label = "Hindi (conversational Roman-script Hinglish narration)" if cfg["lang"] == "hi" else "Global English"
    prompt = (
        f"Create 1 original YouTube long-form video script JSON for channel '{account_slug}' in {lang_label}. "
        f"Do NOT repeat any of these titles: {sorted(used_titles)[-10:]}. "
        "Structure: Hook (audience's common problem) -> Why it happens -> 2-3 clear steps -> Opinion CTA. "
        'Return ONLY valid JSON: {"title": "...", "description": "...", "sections": ['
        '{"heading": "...", "on_screen": "...", "image_query": "2-4 english photo keywords", "narration": "..."}]}'
    )
    try:
        resp = requests.post(
            "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent",
            params={"key": api_key},
            json={
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"responseMimeType": "application/json"},
            },
            timeout=45,
        )
        resp.raise_for_status()
        text = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
        ep = json.loads(text)
        if ep.get("title") and ep.get("sections") and ep["title"].strip().lower() not in used_titles:
            return ep
    except Exception:
        return None
    return None


def main() -> None:
    """Generate and upload the next unseen long-form episode for the requested channel."""
    account_slug = os.environ["ACCOUNT_SLUG"].strip()
    cfg = CHANNEL_CONFIGS[account_slug]
    expected_channel_id = str(cfg.get("expected_channel_id") or "").strip()
    if expected_channel_id:
        yt = youtube_service(str(cfg["token_env"]))
        verified = verify_youtube_channel(yt, expected_channel_id, account_slug)
        print(json.dumps({"verified_channel": verified, "account": account_slug}))
    all_episodes = list(cfg["episodes"]) + EXTRA_EPISODES.get(account_slug, [])
    history = load_account_history(account_slug)
    used_titles = {str(r.get("title", "")).strip().lower() for r in history}

    episode = next(
        (ep for ep in all_episodes if ep["title"].strip().lower() not in used_titles),
        None,
    )
    if not episode:
        episode = generate_dynamic_episode(account_slug, cfg, used_titles)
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
            lang=str(cfg["lang"]),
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
            expected_channel_id=expected_channel_id or None,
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
