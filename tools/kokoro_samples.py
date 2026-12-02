"""Kokoro (free, runs locally) Hindi male voice samples."""
import pathlib
import soundfile as sf
from kokoro_onnx import Kokoro

K = pathlib.Path(__file__).parent.parent / "models" / "kokoro"
OUT = pathlib.Path(__file__).parent.parent / "voices" / "samples" / "kokoro"
OUT.mkdir(parents=True, exist_ok=True)

kokoro = Kokoro(str(K / "kokoro-v1.0.int8.onnx"), str(K / "voices-v1.0.bin"))
print("Hindi voices:", [v for v in kokoro.get_voices() if v.startswith("h")])

TEXT = ("नमस्ते दोस्तों! आज मैं आपको दिखाता हूँ कि SMSPort के Live Chat से customers को "
        "एकदम fast reply कैसे करते हैं। बहुत आसान है, चलिए देखते हैं!")

for voice in ("hm_omega", "hm_psi"):
    for speed in (1.0, 1.12):
        samples, rate = kokoro.create(TEXT, voice=voice, speed=speed, lang="hi")
        name = f"K-{voice}-{'normal' if speed == 1.0 else 'fast'}.wav"
        sf.write(OUT / name, samples, rate)
        print("made", name, f"{len(samples) / rate:.1f}s")
