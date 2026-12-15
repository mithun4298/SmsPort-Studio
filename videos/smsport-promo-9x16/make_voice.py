"""Generate punchy Hindi voice-over (female, hi-IN-SwaraNeural) + WordBoundary timings
for a fast-paced 9:16 SMSPort marketing reel.
"""
import asyncio
import json
import pathlib
import shutil
import subprocess

import edge_tts

VOICE = "hi-IN-SwaraNeural"
RATE = "+18%"
PITCH = "+3Hz"
FFPROBE = shutil.which("ffprobe") or str(
    pathlib.Path.home() / "AppData/Local/Microsoft/WinGet/Links/ffprobe.exe"
)

ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "voice"
OUT.mkdir(exist_ok=True)

SCENES = [
    {
        "id": "hook",
        "tts": "कस्टमर्स से जुड़ना मुश्किल लग रहा है?",
        "chunks": ["कस्टमर्स से जुड़ना", "मुश्किल लग रहा है?"],
    },
    {
        "id": "intro",
        "tts": "मिलिए एसएमएस पोर्ट से! ऑल इन वन व्हाट्सऐप प्लेटफॉर्म।",
        "chunks": ["मिलिए SMSPort से!", "All-in-One Platform"],
    },
    {
        "id": "whatis",
        "tts": "ऑफिशियल व्हाट्सऐप एपीआई से पाएं प्रोफेशनल एंगेजमेंट।",
        "chunks": ["Official WhatsApp API", "प्रोफेशनल एंगेजमेंट"],
    },
    {
        "id": "bulk",
        "tts": "एक क्लिक में हज़ारों कस्टमर्स को ऑफर्स और अपडेट्स भेजें!",
        "chunks": ["1 Click में हज़ारों को", "Offers और Updates!"],
    },
    {
        "id": "chatbot",
        "tts": "ऑटो रिप्लाई और स्मार्ट चैटबॉट से चौबीसों घंटे तुरंत जवाब!",
        "chunks": ["Auto Reply & Chatbot", "24×7 तुरंत जवाब!"],
    },
    {
        "id": "inbox",
        "tts": "टीम इनबॉक्स से पूरी टीम एक साथ चैट्स मैनेज करे।",
        "chunks": ["Shared Team Inbox", "पूरी Team एक साथ"],
    },
    {
        "id": "integrations",
        "tts": "अपने सीआरएम, ईआरपी और वेबसाइट से आसानी से जोड़ें।",
        "chunks": ["CRM, ERP & Website", "आसान Integration"],
    },
    {
        "id": "benefits",
        "tts": "ज़्यादा एंगेजमेंट, ज़्यादा सेल्स, और तेज़ बिज़नेस ग्रोथ!",
        "chunks": ["ज़्यादा Sales", "तेज़ Business Growth!"],
    },
    {
        "id": "industries",
        "tts": "रिटेल, क्लिनिक, एजुकेशन या रियल एस्टेट — हर बिज़नेस के लिए परफेक्ट!",
        "chunks": ["Retail · Clinic · Edu", "हर Business के लिए Perfect!"],
    },
    {
        "id": "cta",
        "tts": "आज ही शुरू करें! एसएमएस पोर्ट से व्हाट्सऐप पर बिज़नेस बढ़ाएं।",
        "chunks": ["आज ही शुरू करें!", "SMSPort · smsport.in"],
    },
]


def duration(path: pathlib.Path) -> float:
    out = subprocess.run(
        [FFPROBE, "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(out.stdout.strip())


async def make(scene: dict, retries: int = 3) -> dict:
    path = OUT / f"{scene['id']}.mp3"
    words = []
    for attempt in range(retries):
        try:
            words = []
            comm = edge_tts.Communicate(
                scene["tts"], VOICE, rate=RATE, pitch=PITCH, boundary="WordBoundary"
            )
            with open(path, "wb") as f:
                async for chunk in comm.stream():
                    if chunk["type"] == "audio":
                        f.write(chunk["data"])
                    elif chunk["type"] == "WordBoundary":
                        words.append({
                            "text": chunk["text"],
                            "start": round(chunk["offset"] / 1e7, 3),
                            "end": round((chunk["offset"] + chunk["duration"]) / 1e7, 3),
                        })
            break
        except Exception:
            if attempt == retries - 1:
                raise
            await asyncio.sleep(5)
    return {**scene, "audio": f"voice/{path.name}", "duration": duration(path), "words": words}


async def main() -> None:
    results = [await make(s) for s in SCENES]
    (ROOT / "scenes.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    for r in results:
        print(f"{r['id']:13s} {r['duration']:5.2f}s  ({len(r['words'])} words)")
    print("total voice:", round(sum(r["duration"] for r in results), 2), "s")


if __name__ == "__main__":
    asyncio.run(main())
