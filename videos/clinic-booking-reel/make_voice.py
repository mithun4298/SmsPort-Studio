"""Generate punchy Hindi voice-over (hi-IN-SwaraNeural) + WordBoundary timings
for the 9:16 SMSPort Clinic Appointment Booking Marketing Reel.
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
        "tts": "क्या आपके क्लिनिक में भी कॉल मिस होने से मरीज़ छूट जाते हैं?",
        "chunks": ["Clinic में Calls Miss?", "Patients छूट जाते हैं?"],
    },
    {
        "id": "bot_start",
        "tts": "अब एसएमएस पोर्ट के व्हाट्सऐप बॉट से हर मरीज़ खुद अपॉइंटमेंट बुक करेगा!",
        "chunks": ["SMSPort WhatsApp Bot", "24×7 Self Booking!"],
    },
    {
        "id": "slot_click",
        "tts": "बस एक टैप में डॉक्टर चुनें, टाइम स्लॉट सिलेक्ट करें — बिना किसी स्टाफ के!",
        "chunks": ["1-Tap Doctor & Slot", "बिना किसी Staff के!"],
    },
    {
        "id": "confirm",
        "tts": "तुरंत व्हाट्सऐप पर कन्फर्मेशन टिकट और ऑटोमैटिक रिमाइंडर भी मिल जाता है!",
        "chunks": ["Instant Confirmation ✅", "Auto Reminder Sent! 🔔"],
    },
    {
        "id": "platform",
        "tts": "और हर बुकिंग सीधे आपके एसएमएस पोर्ट प्लेटफॉर्म के लाइव डैशबोर्ड और चैट में दिखती है!",
        "chunks": ["Live on SMSPort Platform", "Auto-Synced Dashboard!"],
    },
    {
        "id": "stats",
        "tts": "जीरो मिस्ड लीड्स, नब्बे प्रतिशत बेहतर अटेंडेंस, और स्टाफ के समय की भारी बचत!",
        "chunks": ["0 Missed Bookings", "80% Staff Time Saved!"],
    },
    {
        "id": "cta",
        "tts": "अपने क्लिनिक को चौबीसों घंटे स्मार्ट बनाएं — आज ही एसएमएस पोर्ट से जुड़ें!",
        "chunks": ["24×7 Smart Clinic", "SMSPort · smsport.in"],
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
