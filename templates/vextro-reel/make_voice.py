"""Generate Sarvam AI (bulbul:v4-flash / ritu_hi_social) per-beat voice clips
and proportional word timings for the Vextro-style 9:16 SMSPort reel.
"""
import json
import pathlib
import sys

STUDIO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(STUDIO / "tools"))
import tts_sarvam  # noqa: E402

ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "voice"
OUT.mkdir(exist_ok=True)

BRAND = json.loads((STUDIO / "brand" / "brand.json").read_text(encoding="utf-8"))
V = BRAND["voice"]

# Each beat is one crisp spoken phrase + matching Hinglish on-screen line.
BEATS = [
    {
        "id": "hook_1",
        "tts": "क्या आपके क्लिनिक में भी कॉल मिस होने से मरीज़ छूट जाते हैं?",
        "display": "Clinic mein calls miss hone se patients chhoot jaate hain?",
    },
    {
        "id": "hook_2",
        "tts": "सब यही कहते हैं — और स्टाफ रखना पड़ेगा!",
        "display": "Sab yahi kehte hain: aur staff rakhna padega!",
    },
    {
        "id": "myth",
        "tts": "गलत! प्रॉब्लम स्टाफ की नहीं, मैनुअल सिस्टम की है।",
        "display": "Galat. Problem staff ki nahi, manual system ki hai.",
    },
    {
        "id": "mistakes_1",
        "tts": "असली वजह — तीन गलतियाँ। पहली, बिज़ी रिसेप्शन पर कॉल्स मिस होना।",
        "display": "Asli wajah: 3 galtiyan. 01 Busy reception par calls miss.",
    },
    {
        "id": "mistakes_2",
        "tts": "दूसरी, हर बुकिंग की मैनुअल कन्फर्मेशन।",
        "display": "02 Har booking ki manual confirmation.",
    },
    {
        "id": "mistakes_3",
        "tts": "तीसरी, समय पर रिमाइंडर ना जाने से पेशेंट्स का ना आना।",
        "display": "03 Reminder na jaane se patient no-shows.",
    },
    {
        "id": "solution",
        "tts": "सही तरीका देखो। ये है एसएमएस पोर्ट का ऑफिशियल व्हाट्सऐप एपीआई।",
        "display": "Sahi tarika dekho. Official WhatsApp Business API.",
    },
    {
        "id": "bot_flow",
        "tts": "मरीज़ व्हाट्सऐप पर खुद डॉक्टर और स्लॉट चुनता है — एक टैप में बुकिंग कन्फर्म!",
        "display": "Patient khud doctor aur slot choose kare — 1-tap confirm!",
    },
    {
        "id": "live_report",
        "tts": "और एसएमएस पोर्ट डैशबोर्ड पर लाइव दिखता है — कितने बुक हुए, कितने कन्फर्म हुए!",
        "display": "Live SMSPort report: Booked, Confirmed aur Reminders!",
    },
    {
        "id": "rule",
        "tts": "सिंपल रूल — ऑफिशियल बॉट, ऑटो बुकिंग और टाइम पर रिमाइंडर।",
        "display": "Simple rule: Official Bot + Auto Booking + Reminders.",
    },
    {
        "id": "cta",
        "tts": "क्लिनिक चलाना अब आसान है! अभी एसएमएस पोर्ट डॉट इन चेक करें और फॉलो कर लें।",
        "display": "Clinic chalana ab smart hai. Follow karo, smsport.in!",
    },
]


def main() -> None:
    results = []
    for b in BEATS:
        mp3 = OUT / f"{b['id']}.mp3"
        tts_sarvam.synthesize(
            b["tts"],
            mp3,
            speaker=V["speaker"],
            model=V["model"],
            language_code=V.get("language_code", "hi-IN"),
            pace=float(V.get("pace", 1)),
            pitch=float(V["pitch"]) if V.get("pitch") is not None else None,
            loudness=float(V["loudness"]) if V.get("loudness") is not None else None,
            speech_sample_rate=int(V.get("speech_sample_rate", 24000)),
            trim=True,
        )
        dur = tts_sarvam.audio_duration(mp3)
        words = tts_sarvam.estimate_word_timings(b["display"], dur)
        results.append({**b, "audio": f"voice/{mp3.name}", "duration": dur, "words": words})
        print(f"{b['id']:13s} {dur:5.2f}s  ({len(words)} words)")

    (ROOT / "scenes.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print("Total Sarvam voice:", round(sum(r["duration"] for r in results), 2), "s")


if __name__ == "__main__":
    main()
