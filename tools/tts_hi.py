"""SMSPort Studio Hindi voice helper: the one place the voice is configured.

Usage: python tools/tts_hi.py <text-file-utf8> <out.wav|out.mp3>

Chosen voice (2026-12-02): Microsoft neural "Madhur" (hi-IN-MadhurNeural),
young and confident, sample "T3": rate +12%, pitch +3Hz.

edge-tts uses Microsoft Edge's read-aloud service: free but unofficial and
rate-limited. Before publishing videos publicly, switch to the official
Azure Speech free tier (same voice), see docs/PLAYBOOK.md.

WAV output is 24 kHz mono 32-bit float (what Argo / most mixers expect).
"""
import asyncio
import pathlib
import shutil
import subprocess
import sys
import tempfile

import edge_tts

VOICE = "hi-IN-MadhurNeural"
RATE = "+12%"
PITCH = "+3Hz"
FFMPEG = shutil.which("ffmpeg") or str(
    pathlib.Path.home() / "AppData/Local/Microsoft/WinGet/Links/ffmpeg.exe")


async def synthesize(text: str, out: pathlib.Path, retries: int = 3) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        mp3 = pathlib.Path(tmp) / "voice.mp3"
        for attempt in range(retries):
            try:
                await edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH).save(str(mp3))
                break
            except Exception:  # service hiccup / rate limit: wait and retry
                if attempt == retries - 1:
                    raise
                await asyncio.sleep(6)
        if out.suffix.lower() == ".mp3":
            out.write_bytes(mp3.read_bytes())
        else:
            subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", str(mp3),
                            "-ar", "24000", "-ac", "1", "-c:a", "pcm_f32le", str(out)],
                           check=True)


if __name__ == "__main__":
    text = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8").strip()
    asyncio.run(synthesize(text, pathlib.Path(sys.argv[2])))
