"""1-Command 9:16 Reel Generator: Sarvam TTS (cached) -> modular engine -> HyperFrames MP4.

Usage:
  python tools/make_reel.py videos/whatsapp-bulk-reel/reel.json
  python tools/make_reel.py videos/whatsapp-bulk-reel/reel.json --draft
"""
import argparse
import asyncio
import hashlib
import json
import os
import pathlib
import subprocess
import sys

STUDIO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(STUDIO / "tools"))
sys.path.insert(0, str(STUDIO / "templates" / "reel-engine"))

import engine  # noqa: E402
import tts_sarvam  # noqa: E402


def generate_voices(reel_path: pathlib.Path, skip_voice: bool = False) -> None:
    video_dir = reel_path.parent
    spec = json.loads(reel_path.read_text(encoding="utf-8"))
    brand = json.loads((STUDIO / "brand" / "brand.json").read_text(encoding="utf-8"))
    v_cfg = {**brand["voice"], **(spec.get("voice") or {})}

    voice_dir = video_dir / "voice"
    voice_dir.mkdir(exist_ok=True)
    cache_file = voice_dir / "cache.json"
    cache = json.loads(cache_file.read_text(encoding="utf-8")) if cache_file.exists() else {}

    timings = {}
    for sc in spec["scenes"]:
        sid = sc["id"]
        tts_text = sc["tts"]
        mp3 = voice_dir / f"{sid}.mp3"

        sig_payload = json.dumps({
            "tts": tts_text,
            "provider": v_cfg.get("provider", "sarvam"),
            "speaker": v_cfg["speaker"],
            "model": v_cfg["model"],
            "pace": v_cfg.get("pace", 1),
            "pitch": v_cfg.get("pitch"),
            "loudness": v_cfg.get("loudness"),
            "speech_sample_rate": v_cfg.get("speech_sample_rate", 24000),
        }, sort_keys=True)
        sig = hashlib.sha1(sig_payload.encode("utf-8")).hexdigest()[:12]

        if not skip_voice and (not mp3.exists() or cache.get(sid) != sig):
            if v_cfg.get("provider") == "edge":
                import tts_hi
                asyncio.run(tts_hi.synthesize(tts_text, mp3))
            else:
                tts_sarvam.synthesize(
                    tts_text,
                    mp3,
                    speaker=v_cfg["speaker"],
                    model=v_cfg["model"],
                    language_code=v_cfg.get("language_code", "hi-IN"),
                    pace=float(v_cfg.get("pace", 1)),
                    pitch=float(v_cfg["pitch"]) if v_cfg.get("pitch") is not None else None,
                    loudness=float(v_cfg["loudness"]) if v_cfg.get("loudness") is not None else None,
                    speech_sample_rate=int(v_cfg.get("speech_sample_rate", 24000)),
                    trim=True,
                )
            cache[sid] = sig
            print(f"Voice [new]    {sid:14s} {tts_sarvam.audio_duration(mp3):.2f}s")
        else:
            print(f"Voice [cached] {sid:14s} {tts_sarvam.audio_duration(mp3):.2f}s")

        timings[sid] = {"audio": f"voice/{mp3.name}", "duration": tts_sarvam.audio_duration(mp3)}

    cache_file.write_text(json.dumps(cache, indent=2), encoding="utf-8")
    (video_dir / "timings.json").write_text(json.dumps(timings, indent=2), encoding="utf-8")


def render_mp4(reel_path: pathlib.Path, out_mp4: pathlib.Path, draft: bool = False) -> None:
    demo = reel_path.parent / "demo"
    env = {**os.environ, "DO_NOT_TRACK": "1", "HYPERFRAMES_NO_TELEMETRY": "1"}
    quality = "draft" if draft else "looks"
    cmd = ["npx.cmd" if os.name == "nt" else "npx", "hyperframes", "render", "-q", quality, "-o", str(out_mp4)]
    subprocess.run(cmd, cwd=str(demo), env=env, check=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("reel_json", help="Path to reel.json")
    parser.add_argument("--draft", action="store_true", help="Fast draft render")
    parser.add_argument("--skip-voice", action="store_true", help="Reuse existing voice/*.mp3")
    parser.add_argument("--no-render", action="store_true", help="Build HTML only")
    parser.add_argument("--out", help="Output MP4 path (default: output/<folder>.mp4)")
    args = parser.parse_args()

    reel_path = pathlib.Path(args.reel_json).resolve()
    out_mp4 = pathlib.Path(args.out).resolve() if args.out else (STUDIO / "output" / f"{reel_path.parent.name}.mp4")
    out_mp4.parent.mkdir(parents=True, exist_ok=True)

    generate_voices(reel_path, skip_voice=args.skip_voice)
    engine.build(reel_path)
    if not args.no_render:
        render_mp4(reel_path, out_mp4, draft=args.draft)
        print("Rendered ->", out_mp4)


if __name__ == "__main__":
    main()
