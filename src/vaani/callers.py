"""Simulated callers: they mix languages, mishear, ramble and get misrecognised."""
from __future__ import annotations

import random

from .agent import Agent, Reply
from .store import Store

OPENING = {
    "en": {"complaint": ["There is no water at my place", "I want to make a complaint", "The road is full of potholes", "Garbage is lying everywhere"],
           "status": ["What is the status of my complaint ticket", "I want to track my ticket"], "scheme": ["Can my father get a pension", "Tell me about the pension scheme"]},
    "hi": {"complaint": ["हमारे यहाँ पानी नहीं आ रहा", "मुझे शिकायत करनी है", "सड़क टूटी हुई है", "बिजली तीन दिन से नहीं है"],
           "status": ["मेरी टिकट की स्थिति बताइए", "टिकट का स्टेटस क्या है"], "scheme": ["पेंशन योजना के बारे में बताइए", "क्या पिताजी को पेंशन मिलेगी"]},
    "hi-Latn": {"complaint": ["Hamare yahan paani nahi aa raha", "Mujhe complaint karni hai", "Bijli chali gayi hai kal se", "Kachra koi utha nahi raha hai"],
                "status": ["Mera ticket ka status kya hai", "Ticket track karna hai mujhe"], "scheme": ["Pension yojana ke baare mein batao", "Kya papa ko pension mil sakti hai"]},
    "ta": {"complaint": ["எங்கள் பகுதியில் தண்ணீர் வரவில்லை", "ஒரு புகார் கொடுக்க வேண்டும்", "சாலை மோசமாக உள்ளது"],
           "status": ["என் டிக்கெட் நிலை என்ன"], "scheme": ["ஓய்வூதியம் பற்றி சொல்லுங்கள்", "பென்ஷன் கிடைக்குமா"]},
    "bn": {"complaint": ["আমাদের এখানে জল আসছে না", "আমি একটা অভিযোগ করতে চাই", "রাস্তা ভেঙে গেছে"],
           "status": ["আমার টিকিট এর অবস্থা কী"], "scheme": ["পেনশন সম্পর্কে বলুন", "বাবা কি পেনশন পাবেন"]},
}
CATEGORY = {"en": "water", "hi": "पानी", "hi-Latn": "paani ki problem hai", "ta": "தண்ணீர்", "bn": "জল"}
YES = {"en": "yes please", "hi": "हाँ कर दीजिए", "hi-Latn": "haan kar do", "ta": "ஆம்", "bn": "হ্যাঁ"}
NUMBER = {"en": "it is {}", "hi": "{} है", "hi-Latn": "{} hai", "ta": "{}", "bn": "{}"}
FILLER = {"en": ["um", "actually", "listen"], "hi": ["अच्छा", "वो"], "hi-Latn": ["arre", "matlab"], "ta": ["அது"], "bn": ["মানে"]}
DIGITS = {"hi": "०१२३४५६७८९", "bn": "০১২৩৪৫৬৭৮৯", "ta": "௦௧௨௩௪௫௬௭௮௯"}


def garble(text: str, rate: float, rng: random.Random) -> str:
    """What a speech recogniser might return. Numbers are left alone, because a wrong number is undetectable."""
    out = []
    for word in text.split():
        if any(c.isdigit() for c in word):
            out.append(word)
            continue
        if rng.random() < rate * 0.3:
            continue
        if len(word) > 3 and rng.random() < rate:
            i = rng.randrange(1, len(word) - 1)
            word = rng.choice([word[:i] + word[i + 1:], word[:i] + word[i + 1] + word[i] + word[i + 2:], word[:i] + word[i] + word[i:]])
        out.append(word)
    return " ".join(out)


def call(language: str, task: str, rng: random.Random, noise: float = 0.0, fuzzy: bool = True, limit: int = 9) -> tuple[str, int]:
    """Play one call. Returns (result, turns): done, wrong, handoff or stuck."""
    store = Store()
    agent = Agent(store, fuzzy=fuzzy)
    ward, age, income = rng.randint(1, 200), rng.randint(40, 90), rng.choice([90_000, 150_000, 200_000, 350_000])
    ticket = store.add("road", 7)

    def number(value: int) -> str:
        text = str(value)
        if language in DIGITS and rng.random() < 0.4:
            text = "".join(DIGITS[language][int(c)] for c in text)
        if value == 200_000 and language in ("en", "hi-Latn") and rng.random() < 0.5:
            text = "2 lakh"
        return NUMBER[language].format(text)

    answers = {"ask_category": lambda: CATEGORY[language], "ask_area": lambda: number(ward), "confirm": lambda: YES[language],
               "ask_ticket": lambda: number(ticket), "no_ticket": lambda: number(ticket), "ask_age": lambda: number(age), "ask_income": lambda: number(income)}
    try:
        reply: Reply = agent.greet()
        for turn in range(1, limit + 1):
            said = answers.get(reply.key, lambda: rng.choice(OPENING[language][task]))()
            if rng.random() < 0.25:
                said = f"{rng.choice(FILLER[language])} {said}"
            reply = agent.turn(garble(said, noise, rng))
            if reply.handoff:
                return "handoff", turn
            if reply.done:
                if task == "complaint":
                    row = store.get(ticket + 1)
                    right = reply.key == "registered" and row is not None and row[1] == ward
                elif task == "status":
                    right = reply.key == "status"
                else:
                    right = reply.key == ("eligible" if age >= 60 and income <= 200_000 else "not_eligible")
                return ("done" if right else "wrong"), turn
        return "stuck", limit
    finally:
        store.close()
