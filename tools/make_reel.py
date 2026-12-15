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
import reel_lint  # noqa: E402
import tts_sarvam  # noqa: E402


def resolve_scene_voice(sc: dict, spec: dict, brand: dict) -> dict:
    """Resolve per-scene voice parameters from brand defaults, mood dynamics, and overrides."""
    b_voice = brand["voice"]
    v_cfg = {**b_voice, **(spec.get("voice") or {})}
    auto_dyn = spec.get("auto_voice_dynamics", b_voice.get("auto_dynamics", True))
    presets = b_voice.get("mood_presets", {})

    if auto_dyn and presets:
        mood = sc.get("mood", "")
        block = sc.get("block", "")
        if mood in ("night", "dark") and "night" in presets:
            v_cfg.update(presets["night"])
        elif (mood == "sunburst" or any(k in block for k in ("hook", "twist", "cta")) or block in ("wa_chat_phone",)) and "punch" in presets:
            v_cfg.update(presets["punch"])

    if isinstance(sc.get("voice"), dict):
        v_cfg.update(sc["voice"])
    for key in ("speaker", "model", "language_code", "pace", "pitch", "loudness", "speech_sample_rate", "provider"):
        if key in sc and sc[key] is not None:
            v_cfg[key] = sc[key]
    return v_cfg


def generate_voices(reel_path: pathlib.Path, skip_voice: bool = False) -> None:
    video_dir = reel_path.parent
    spec = json.loads(reel_path.read_text(encoding="utf-8"))
    brand = json.loads((STUDIO / "brand" / "brand.json").read_text(encoding="utf-8"))

    voice_dir = video_dir / "voice"
    voice_dir.mkdir(exist_ok=True)
    cache_file = voice_dir / "cache.json"
    cache = json.loads(cache_file.read_text(encoding="utf-8")) if cache_file.exists() else {}

    timings = {}
    for sc in spec["scenes"]:
        sid = sc["id"]
        tts_text = sc["tts"]
        mp3 = voice_dir / f"{sid}.mp3"
        v_cfg = resolve_scene_voice(sc, spec, brand)

        sig_payload = json.dumps({
            "tts": tts_text,
            "provider": v_cfg.get("provider", "sarvam"),
            "speaker": v_cfg["speaker"],
            "model": v_cfg["model"],
            "language_code": v_cfg.get("language_code", "hi-IN"),
            "pace": float(v_cfg.get("pace", 1)),
            "pitch": float(v_cfg["pitch"]) if v_cfg.get("pitch") is not None else None,
            "loudness": float(v_cfg["loudness"]) if v_cfg.get("loudness") is not None else None,
            "speech_sample_rate": int(v_cfg.get("speech_sample_rate", 24000)),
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
            print(f"Voice [new]    {sid:14s} {tts_sarvam.audio_duration(mp3):.2f}s (pace={v_cfg.get('pace', 1)}, pitch={v_cfg.get('pitch')})")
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


def duck_mix_mp4(raw_mp4: pathlib.Path, music_src: pathlib.Path, out_mp4: pathlib.Path, spec: dict, brand: dict) -> None:
    """Layer music under HyperFrames voice+SFX with FFmpeg sidechain auto-ducking & lossless video copy."""
    a_cfg = brand["audio"]
    dur = tts_sarvam.audio_duration(raw_mp4)
    swell = float(spec.get("music_swell_volume", a_cfg.get("music_swell_volume", 0.28)))
    thresh = float(a_cfg.get("duck_threshold", 0.018))
    ratio = float(a_cfg.get("duck_ratio", 5.5))
    att = float(a_cfg.get("duck_attack_ms", 35))
    rel = float(a_cfg.get("duck_release_ms", 360))
    fade_out_st = max(0.0, dur - 1.2)

    filt = (
        f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={swell},"
        f"afade=t=in:st=0:d=0.25,afade=t=out:st={fade_out_st:.2f}:d=1.2[m_bed];"
        f"[0:a]asplit=2[fg][sc];"
        f"[m_bed][sc]sidechaincompress=threshold={thresh}:ratio={ratio}:attack={att}:release={rel}:knee=4[m_duck];"
        f"[fg][m_duck]amix=inputs=2:duration=first:normalize=0,volume=0.92,alimiter=limit=0.79:attack=3:release=50:level=0[aout]"
    )
    subprocess.run(
        [
            tts_sarvam.FFMPEG, "-y", "-v", "error",
            "-i", str(raw_mp4),
            "-stream_loop", "-1", "-i", str(music_src),
            "-filter_complex", filt,
            "-map", "0:v", "-map", "[aout]",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
            str(out_mp4),
        ],
        check=True,
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("reel_json", help="Path to reel.json")
    parser.add_argument("--draft", action="store_true", help="Fast draft render")
    parser.add_argument("--skip-voice", action="store_true", help="Reuse existing voice/*.mp3")
    parser.add_argument("--no-render", action="store_true", help="Build HTML only")
    parser.add_argument("--no-duck", action="store_true", help="Disable automatic music sidechain ducking")
    parser.add_argument("--allow-flat", action="store_true", help="Allow skipping dark contrast interrupt lint")
    parser.add_argument("--out", help="Output MP4 path (default: output/<folder>.mp4)")
    args = parser.parse_args()

    reel_path = pathlib.Path(args.reel_json).resolve()
    warnings = reel_lint.lint_spec(reel_path, allow_flat=args.allow_flat)
    for w in warnings:
        print(f"[LINT WARN] {w}")

    out_mp4 = pathlib.Path(args.out).resolve() if args.out else (STUDIO / "output" / f"{reel_path.parent.name}.mp4")
    out_mp4.parent.mkdir(parents=True, exist_ok=True)

    spec = json.loads(reel_path.read_text(encoding="utf-8"))
    brand = json.loads((STUDIO / "brand" / "brand.json").read_text(encoding="utf-8"))
    use_duck = (not args.no_duck) and bool(spec.get("auto_duck", brand["audio"].get("auto_duck", True)))

    generate_voices(reel_path, skip_voice=args.skip_voice)
    if not args.no_render:
        if use_duck:
            raw_mp4 = out_mp4.with_suffix(".raw.mp4")
            music_src = engine.resolve_music(spec.get("music"), brand)
            engine.build(reel_path, include_music=False)
            render_mp4(reel_path, raw_mp4, draft=args.draft)
            engine.build(reel_path, include_music=True)
            duck_mix_mp4(raw_mp4, music_src, out_mp4, spec, brand)
            raw_mp4.unlink(missing_ok=True)
        else:
            engine.build(reel_path, include_music=True)
            render_mp4(reel_path, out_mp4, draft=args.draft)

        has_contrast = any(sc.get("mood") in ("night", "sunburst", "dark") for sc in spec.get("scenes", []))
        stats = reel_lint.verify_mp4(out_mp4, expect_contrast_cuts=has_contrast)
        print("Rendered ->", out_mp4, f"| {stats['width']}x{stats['height']} | vol {stats['mean_volume_db']} dB (max {stats['max_volume_db']} dB) | cuts={stats['contrast_cuts']} | duck={use_duck}")
    else:
        engine.build(reel_path, include_music=True)


if __name__ == "__main__":
    main()
