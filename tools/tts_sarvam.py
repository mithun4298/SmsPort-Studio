"""SMSPort Studio Sarvam Bulbul TTS helper (reads SARVAM_API_KEY from env / .env).

Usage:
  python tools/tts_sarvam.py <text-file-utf8> <out.mp3> [speaker]
"""
import os
import pathlib
import shutil
import subprocess
import sys
from sarvamai import SarvamAI

DEFAULT_SPEAKER = "ritu_mr_insurance"
DEFAULT_MODEL = "bulbul:v4-flash"
FFMPEG = shutil.which("ffmpeg") or str(
    pathlib.Path.home() / "AppData/Local/Microsoft/WinGet/Links/ffmpeg.exe"
)
FFPROBE = shutil.which("ffprobe") or str(
    pathlib.Path.home() / "AppData/Local/Microsoft/WinGet/Links/ffprobe.exe"
)


def load_api_key() -> str:
    env_path = pathlib.Path(__file__).resolve().parents[1] / ".env"
    if env_path.exists():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
    key = os.environ.get("SARVAM_API_KEY", "").strip()
    if not key:
        raise SystemExit("SARVAM_API_KEY is missing in environment or .env")
    return key


def audio_duration(path: pathlib.Path) -> float:
    out = subprocess.run(
        [FFPROBE, "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(out.stdout.strip())


def trim_edges(path: pathlib.Path) -> None:
    """Trim leading/trailing dead silence for snappy Reels pacing."""
    tmp = path.with_suffix(".trim.mp3")
    subprocess.run(
        [FFMPEG, "-y", "-v", "error", "-i", str(path),
         "-af", "silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.04,"
                "areverse,silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.06,areverse",
         "-b:a", "128k", str(tmp)],
        check=True,
    )
    tmp.replace(path)


def estimate_word_timings(text: str, duration_s: float, lead_pad: float = 0.04) -> list[dict]:
    """Compute smooth proportional word start/end offsets across a short beat clip."""
    words = text.split()
    if not words:
        return []
    weights = [max(2, len(w)) for w in words]
    total_w = sum(weights)
    usable = max(0.25, duration_s - lead_pad * 2)
    cur = lead_pad
    out = []
    for w, wt in zip(words, weights):
        span = usable * (wt / total_w)
        out.append({"word": w, "start": round(cur, 3), "end": round(cur + span, 3)})
        cur += span
    return out


def synthesize(
    text: str,
    out: pathlib.Path,
    *,
    speaker: str = DEFAULT_SPEAKER,
    model: str = DEFAULT_MODEL,
    language_code: str = "hi-IN",
    pace: float = 1.0,
    pitch: float | None = None,
    loudness: float | None = None,
    speech_sample_rate: int = 24000,
    trim: bool = True,
) -> pathlib.Path:
    """Synthesize speech via Sarvam SDK text_to_speech.convert_stream and save MP3."""
    api_key = load_api_key()
    out.parent.mkdir(parents=True, exist_ok=True)
    client = SarvamAI(api_subscription_key=api_key)
    kwargs = {
        "text": text,
        "language_code": language_code,
        "speaker": speaker,
        "model": model,
        "pace": pace,
        "speech_sample_rate": speech_sample_rate,
        "output_audio_codec": "mp3",
        "output_audio_bitrate": "128k",
    }
    if pitch is not None:
        kwargs["pitch"] = pitch
    if loudness is not None:
        kwargs["loudness"] = loudness

    stream = client.text_to_speech.convert_stream(**kwargs)
    with open(out, "wb") as f:
        for chunk in stream:
            if chunk:
                f.write(chunk)
    if trim:
        trim_edges(out)
    return out


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit("Usage: python tools/tts_sarvam.py <text-file-utf8> <out.mp3> [speaker]")
    txt = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8").strip()
    spk = sys.argv[3] if len(sys.argv) > 3 else DEFAULT_SPEAKER
    out_file = pathlib.Path(sys.argv[2])
    synthesize(txt, out_file, speaker=spk)
    print(f"Saved: {out_file} ({audio_duration(out_file):.2f}s)")
