"""Generate the Hindi voice-over (male, hi-IN-MadhurNeural), one clip per scene,
plus sentence timings for subtitles. Writes voice/sceneN.mp3 and scenes.json."""
import asyncio, json, subprocess, pathlib

import edge_tts

# Same voice as tools/tts_hi.py (chosen "T3": young, confident).
VOICE = "hi-IN-MadhurNeural"
RATE = "+12%"
PITCH = "+3Hz"
OUT = pathlib.Path(__file__).parent / "voice"
OUT.mkdir(exist_ok=True)

SCENES = [
    {"id": "intro", "text": "नमस्ते! इस वीडियो में हम देखेंगे कि SMSPort के Live Chat से अपने customers को reply कैसे करें।"},
    {"id": "inbox", "text": "सबसे पहले बाईं तरफ़ के menu में Live Chat खोलिए। यहाँ आपकी सारी chats दिखती हैं। ऊपर के filters से आप Open, Pending या Unread chats अलग से देख सकते हैं।"},
    {"id": "thread", "text": "अब किसी भी chat पर click कीजिए। बीच में पूरी बातचीत दिखेगी, और दाईं तरफ़ customer की details, जैसे phone number, tags और lists।"},
    {"id": "reply", "text": "जवाब देने के लिए नीचे message box में लिखिए और हरे send button को दबाइए। ध्यान रखें, customer के आख़िरी message के चौबीस घंटे के अंदर ही आप normal message भेज सकते हैं।"},
    {"id": "media", "text": "Photo, video, document या audio भेजने के लिए paperclip icon दबाइए, और जो भेजना है उसे चुनिए।"},
    {"id": "template", "text": "चौबीस घंटे के बाद customer से बात करनी हो, तो template भेजिए। पहला icon दबाइए, template चुनिए, preview देखिए और Send Message पर click कीजिए।"},
    {"id": "assign", "text": "Chat किसी team member को देने के लिए Unassigned पर click कीजिए। Assign to me चुनिए, या list से किसी member का नाम।"},
    {"id": "outro", "text": "बस इतना ही! अब आप SMSPort Live Chat से अपने customers को तेज़ी से जवाब दे सकते हैं। धन्यवाद।"},
]


def duration(path: pathlib.Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(out.stdout.strip())


async def make(scene: dict) -> dict:
    path = OUT / f"{scene['id']}.mp3"
    comm = edge_tts.Communicate(scene["text"], VOICE, rate=RATE, pitch=PITCH, boundary="SentenceBoundary")
    sentences = []
    with open(path, "wb") as f:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "SentenceBoundary":
                # offsets are in 100-nanosecond units
                sentences.append({
                    "text": chunk["text"],
                    "start": chunk["offset"] / 1e7,
                    "end": (chunk["offset"] + chunk["duration"]) / 1e7,
                })
    return {**scene, "audio": f"voice/{path.name}", "duration": duration(path), "sentences": sentences}


async def main():
    results = [await make(s) for s in SCENES]
    (pathlib.Path(__file__).parent / "scenes.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    for r in results:
        print(f"{r['id']:9s} {r['duration']:5.1f}s  {len(r['sentences'])} sentences")
    print("total", round(sum(r["duration"] for r in results), 1), "s")


asyncio.run(main())
