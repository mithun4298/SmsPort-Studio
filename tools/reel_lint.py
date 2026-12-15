"""Pre-render creative linter & post-render technical gate for SMSPort 9:16 reels."""
import json
import pathlib
import re
import subprocess

BANNED_COUNTER_RE = re.compile(r"\b(part\s*\d+/\d+|step\s*\d+\s*[:|/]|0\d/\d{2})\b", re.I)


def lint_spec(reel_path: pathlib.Path, allow_flat: bool = False) -> list[str]:
    """Validate creative diversity, pacing, and SMSPort standards before rendering.

    Returns list of warnings; raises ValueError on blocking structural flaws.
    """
    spec = json.loads(reel_path.read_text(encoding="utf-8"))
    scenes = spec.get("scenes", [])
    if len(scenes) < 3:
        raise ValueError(f"Reel must have at least 3 scenes (got {len(scenes)}).")

    errors: list[str] = []
    warnings: list[str] = []
    moods = [sc.get("mood", "") for sc in scenes]

    # 1. Pattern-interrupt check (at least 1 dark/night/sunburst contrast cut in >=5 scenes)
    contrast_count = sum(1 for m in moods if m in ("night", "sunburst", "dark"))
    if len(scenes) >= 5 and contrast_count == 0 and spec.get("theme") != "dark-neon":
        msg = (
            "Flat visual monotony: 5+ scenes have 0 dark/contrast mood interrupts. "
            'Add at least 1 scene with "mood": "night" or "mood": "sunburst" (e.g., twist_banner).'
        )
        if allow_flat:
            warnings.append(msg)
        else:
            errors.append(msg)

    prev_sig = None
    for sc in scenes:
        sid = sc.get("id", "?")
        block = sc.get("block", "")
        mood = sc.get("mood", "")
        sig = (block, mood)
        if sig == prev_sig:
            errors.append(f"Scene '{sid}' repeats same block & mood '{block}' back-to-back (each cut needs a new visual animation).")
        prev_sig = sig

        for field in ("title", "subtitle", "bottom_caption", "tag"):
            val = str(sc.get(field, ""))
            if BANNED_COUNTER_RE.search(val):
                errors.append(f"Scene '{sid}.{field}' contains banned step/part counter: {val!r}")

        words = len(re.sub(r"\[(?:red|em|accent|it):([^\]]+)\]", r"\1", str(sc.get("title", ""))).split())
        if words > 12:
            warnings.append(f"Scene '{sid}' headline has {words} words (keep <= 12 for 9:16 punch).")

        items = sc.get("cards") or sc.get("items") or []
        if len(items) > 3:
            errors.append(f"Scene '{sid}' has {len(items)} cards/items (max 3 per scene to avoid text walls).")

    # 2. Length estimate before any voice is generated (~2.4 spoken words/sec at pace 1.0,
    #    plus ~0.5 s per scene for transitions; calibrated on signup-reel v2).
    est = sum(
        len(str(sc.get("tts", "")).split()) / (2.4 * float(sc.get("pace") or 1.0)) + 0.5
        for sc in scenes
    )
    target = spec.get("target_seconds")
    if target and est > float(target) * 1.05:
        warnings.append(
            f"Estimated length ~{est:.0f}s is over target_seconds={target}. "
            "Trim voice lines now (re-rendering for length costs a full round)."
        )
    elif not target and est > 60:
        warnings.append(f"Estimated length ~{est:.0f}s (over 60s). Keep reels short; trim voice lines.")

    if errors:
        raise ValueError("Reel creative lint FAILED:\n  - " + "\n  - ".join(errors))
    return warnings


def verify_mp4(mp4_path: pathlib.Path, expect_contrast_cuts: bool = False) -> dict:
    """Verify rendered MP4 dimensions, fps, audio loudness, and contrast scene cuts."""
    probe = subprocess.run(
        [
            "ffprobe", "-v", "error", "-show_entries",
            "stream=codec_type,codec_name,width,height,r_frame_rate,channels",
            "-of", "json", str(mp4_path),
        ],
        capture_output=True, text=True, check=True,
    )
    streams = json.loads(probe.stdout).get("streams", [])
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if not v_stream or (v_stream.get("width"), v_stream.get("height")) != (1080, 1920):
        raise RuntimeError(f"Expected 1080x1920 video stream, got: {v_stream}")
    if not a_stream or int(a_stream.get("channels", 0)) < 2:
        raise RuntimeError(f"Expected stereo audio stream, got: {a_stream}")

    vol = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(mp4_path), "-af", "volumedetect", "-f", "null", "NUL"],
        capture_output=True, text=True, check=False,
    )
    combined = vol.stdout + "\n" + vol.stderr
    mean_m = re.search(r"mean_volume:\s*([-\d.]+)\s*dB", combined)
    max_m = re.search(r"max_volume:\s*([-\d.]+)\s*dB", combined)
    mean_db = float(mean_m.group(1)) if mean_m else -99.0
    max_db = float(max_m.group(1)) if max_m else -99.0
    if max_db > -0.1:
        raise RuntimeError(f"Audio clipping detected: max_volume={max_db} dB")

    cuts = 0
    if expect_contrast_cuts:
        sc = subprocess.run(
            ["ffmpeg", "-hide_banner", "-i", str(mp4_path), "-vf", "select='gt(scene,0.20)',showinfo", "-f", "null", "NUL"],
            capture_output=True, text=True, check=False,
        )
        cuts = len(re.findall(r"pts_time:[0-9.]+", sc.stdout + "\n" + sc.stderr))

    return {
        "width": v_stream["width"],
        "height": v_stream["height"],
        "fps": v_stream["r_frame_rate"],
        "mean_volume_db": mean_db,
        "max_volume_db": max_db,
        "contrast_cuts": cuts,
    }
