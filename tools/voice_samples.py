"""Voice comparison: same intro line in different voices and styles."""
import asyncio, pathlib
import edge_tts

OUT = pathlib.Path(__file__).parent.parent / "voices" / "samples" / "compare"
OUT.mkdir(parents=True, exist_ok=True)

HINDI = ("नमस्ते! आज मैं आपको दिखाऊँगा कि SMSPort के Live Chat से customers को "
         "जल्दी और आसानी से reply कैसे करते हैं। चलिए, शुरू करते हैं।")
HINGLISH = ("Namaste! Aaj main aapko dikhaunga ki SMSPort ke Live Chat se customers ko "
            "jaldi aur aasaani se reply kaise karte hain. Chaliye, shuru karte hain.")

SAMPLES = [
    ("1-madhur-current",          "hi-IN-MadhurNeural",             HINDI,    "-4%", "+0Hz"),
    ("2-madhur-confident",        "hi-IN-MadhurNeural",             HINDI,    "+6%", "-6Hz"),
    ("3-andrew-hindi",            "en-US-AndrewMultilingualNeural", HINDI,    "+0%", "+0Hz"),
    ("4-andrew-hindi-deeper",     "en-US-AndrewMultilingualNeural", HINDI,    "+4%", "-4Hz"),
    ("5-brian-hindi",             "en-US-BrianMultilingualNeural",  HINDI,    "+0%", "+0Hz"),
    ("6-prabhat-hinglish",        "en-IN-PrabhatNeural",            HINGLISH, "+2%", "-2Hz"),
]


async def main():
    for name, voice, text, rate, pitch in SAMPLES:
        await edge_tts.Communicate(text, voice, rate=rate, pitch=pitch).save(str(OUT / f"{name}.mp3"))
        print("made", name)


asyncio.run(main())
