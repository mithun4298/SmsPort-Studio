"""Create clean transparent-background PNGs (trimmed to tight subject bounds)
from white-background portrait & logo assets, plus a subtle upbeat background beat.
"""
from collections import deque
import pathlib
import shutil
import subprocess
import numpy as np

STUDIO = pathlib.Path(__file__).resolve().parents[2]
ROOT = pathlib.Path(__file__).parent
POSES_DIR = ROOT / "poses"
POSES_DIR.mkdir(exist_ok=True)
ASSETS = ROOT / "demo" / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)
ARTIFACTS = pathlib.Path(r"C:\Users\mithu\.gemini\antigravity\brain\ca2e4642-e876-4050-a52d-fb5f0a052bde")

FFMPEG = shutil.which("ffmpeg") or str(
    pathlib.Path.home() / "AppData/Local/Microsoft/WinGet/Links/ffmpeg.exe"
)
FFPROBE = shutil.which("ffprobe") or str(
    pathlib.Path.home() / "AppData/Local/Microsoft/WinGet/Links/ffprobe.exe"
)


def image_dims(path: pathlib.Path) -> tuple[int, int]:
    out = subprocess.run(
        [FFPROBE, "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    w, h = out.split(",")
    return int(w), int(h)


def decode_rgba(path: pathlib.Path, max_w: int = 0) -> np.ndarray:
    w, h = image_dims(path)
    vf = []
    if max_w and w > max_w:
        nh = round(h * (max_w / w))
        if nh % 2:
            nh += 1
        w, h = max_w, nh
        vf = ["-vf", f"scale={w}:{h}:flags=lanczos"]
    proc = subprocess.run(
        [FFMPEG, "-v", "error", "-i", str(path), *vf,
         "-f", "rawvideo", "-pix_fmt", "rgba", "-"],
        capture_output=True, check=True,
    )
    return np.frombuffer(proc.stdout, dtype=np.uint8).reshape((h, w, 4)).copy()


def encode_rgba(arr: np.ndarray, out: pathlib.Path) -> None:
    h, w, _ = arr.shape
    subprocess.run(
        [FFMPEG, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgba",
         "-s", f"{w}x{h}", "-i", "-", "-frames:v", "1", str(out)],
        input=arr.tobytes(), check=True,
    )


def remove_edge_white(arr: np.ndarray, thresh: int = 232, feather_thresh: int = 185) -> np.ndarray:
    """Flood-fill near-white background connected to outer edges and defringe 2px hair halo."""
    h, w, _ = arr.shape
    rgb = arr[:, :, :3].astype(np.int16)
    is_bg = (rgb[:, :, 0] >= thresh) & (rgb[:, :, 1] >= thresh) & (rgb[:, :, 2] >= thresh)
    spread = rgb.max(axis=2) - rgb.min(axis=2)
    is_bg &= spread <= 24

    visited = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if is_bg[y, x] and not visited[y, x]:
                visited[y, x] = True
                q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if is_bg[y, x] and not visited[y, x]:
                visited[y, x] = True
                q.append((y, x))

    while q:
        cy, cx = q.popleft()
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ny, nx = cy + dy, cx + dx
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and is_bg[ny, nx]:
                visited[ny, nx] = True
                q.append((ny, nx))

    out = arr.copy()
    out[visited, 3] = 0

    # 2px defringe pass to eliminate bright white matte on dark backgrounds
    ring1 = np.zeros((h, w), dtype=bool)
    ring1[1:, :] |= visited[:-1, :]
    ring1[:-1, :] |= visited[1:, :]
    ring1[:, 1:] |= visited[:, :-1]
    ring1[:, :-1] |= visited[:, 1:]
    ring1 &= ~visited

    ring2 = np.zeros((h, w), dtype=bool)
    ring2[1:, :] |= ring1[:-1, :]
    ring2[:-1, :] |= ring1[1:, :]
    ring2[:, 1:] |= ring1[:, :-1]
    ring2[:, :-1] |= ring1[:, 1:]
    ring2 &= ~(visited | ring1)

    lum = rgb.mean(axis=2)
    for mask, weight in ((ring1, 1.0), (ring2, 0.5)):
        fringe_light = mask & (lum >= feather_thresh) & (spread <= 36)
        alpha_scale = np.clip((242.0 - lum) / max(1.0, 242.0 - feather_thresh), 0.0, 1.0)
        new_alpha = out[fringe_light, 3] * (1.0 - weight + weight * alpha_scale[fringe_light])
        out[fringe_light, 3] = new_alpha.astype(np.uint8)
        # Darken residual white matte color slightly where semi-transparent
        darken = fringe_light & (out[:, :, 3] < 210)
        out[darken, :3] = (out[darken, :3].astype(np.float32) * 0.65).astype(np.uint8)
    return out


def trim_alpha(arr: np.ndarray, pad: int = 8) -> np.ndarray:
    """Crop transparent margins around subject so CSS positioning is predictable."""
    ys, xs = np.where(arr[:, :, 3] > 8)
    if len(ys) == 0:
        return arr
    h, w, _ = arr.shape
    y0 = max(0, int(ys.min()) - pad)
    y1 = min(h, int(ys.max()) + 1 + pad)
    x0 = max(0, int(xs.min()) - pad)
    x1 = min(w, int(xs.max()) + 1 + pad)
    return arr[y0:y1, x0:x1].copy()


def generate_bg_beat(out_mp3: pathlib.Path, duration_s: float = 52.0) -> None:
    """Synthesize a clean, warm 116-BPM upbeat tech/corporate promo bed."""
    sr = 44100
    n = int(sr * duration_s)
    t = np.arange(n, dtype=np.float32) / sr
    bpm = 116.0
    beat_len = 60.0 / bpm  # ~0.5172s
    bar_len = beat_len * 4

    # Warm uplifting progression: Fmaj7 -> G6 -> Em7 -> Am7 (frequencies in Hz)
    chords = [
        [174.61, 220.00, 261.63, 329.63],  # Fmaj7
        [196.00, 246.94, 293.66, 329.63],  # G6
        [164.81, 196.00, 246.94, 293.66],  # Em7
        [220.00, 261.63, 329.63, 392.00],  # Am7
    ]
    roots = [87.31, 98.00, 82.41, 110.00]

    mix = np.zeros(n, dtype=np.float32)
    bar_idx = (t / bar_len).astype(np.int32) % len(chords)
    bar_phase = (t % bar_len) / bar_len

    # Smooth chord pad + subtle arpeggio pluck on 8th notes
    pad_env = np.sin(np.pi * np.clip(bar_phase, 0.0, 1.0)) ** 0.35
    for idx_c, notes in enumerate(chords):
        mask = bar_idx == idx_c
        if not np.any(mask):
            continue
        tm = t[mask]
        chord_sig = np.zeros_like(tm)
        for f in notes:
            chord_sig += 0.22 * np.sin(2 * np.pi * f * tm) + 0.06 * np.sin(2 * np.pi * (f * 2.0) * tm)
        # Warm sub-bass pulsing on quarter beats
        beat_ph = (tm % beat_len) / beat_len
        bass_env = np.exp(-4.5 * beat_ph)
        bass_sig = 0.35 * np.sin(2 * np.pi * roots[idx_c] * tm) * bass_env
        mix[mask] += chord_sig * pad_env[mask] * 0.55 + bass_sig

    # Soft muted kick on beats 1, 2, 3, 4 + gentle crisp hi-hat on off-beats
    beat_pos = (t % beat_len) / beat_len
    kick_env = np.exp(-26.0 * beat_pos)
    kick_freq = 48.0 + 72.0 * np.exp(-45.0 * beat_pos)
    kick = 0.55 * np.sin(2 * np.pi * kick_freq * (t % beat_len)) * kick_env

    # Soft shaker on 8th off-beats
    eighth = beat_len / 2.0
    eighth_idx = (t / eighth).astype(np.int32) % 2
    eighth_ph = (t % eighth) / eighth
    rng = np.random.default_rng(42)
    noise = rng.normal(0.0, 1.0, n).astype(np.float32)
    # High-pass feel via first difference
    hp_noise = np.diff(noise, prepend=0.0)
    hat_env = np.where(eighth_idx == 1, np.exp(-38.0 * eighth_ph), np.exp(-60.0 * eighth_ph) * 0.35)
    hat = 0.06 * hp_noise * hat_env

    mix = mix + kick + hat
    # Fade in 0.5s, fade out 1.5s, normalize softly
    fade_in = np.clip(t / 0.5, 0.0, 1.0)
    fade_out = np.clip((duration_s - t) / 1.5, 0.0, 1.0)
    mix = mix * fade_in * fade_out
    peak = float(np.max(np.abs(mix))) or 1.0
    mix = (mix / peak * 0.72).astype(np.float32)

    subprocess.run(
        [FFMPEG, "-y", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1",
         "-i", "-", "-af", "lowpass=f=4800", "-b:a", "192k", str(out_mp3)],
        input=mix.tobytes(), check=True,
    )


def main() -> None:
    # Copy newly generated poses into poses/ for safekeeping
    ok_src = ARTIFACTS / "pose_ok_1797143067951.jpg"
    pt_src = ARTIFACTS / "pose_pointing_v2_1797143117341.jpg"
    shutil.copy(ok_src, POSES_DIR / "pose-ok.jpg")
    shutil.copy(pt_src, POSES_DIR / "pose-pointing.jpg")

    # 1. Confident pose (from avatars)
    c_arr = decode_rgba(STUDIO / "avatars" / "Confident Business Casual Portrait.png", max_w=900)
    encode_rgba(trim_alpha(remove_edge_white(c_arr, thresh=240, feather_thresh=215)), ASSETS / "pose-confident.png")

    # 2. Pointing pose (trimmed)
    p_arr = decode_rgba(POSES_DIR / "pose-pointing.jpg", max_w=1080)
    encode_rgba(trim_alpha(remove_edge_white(p_arr, thresh=240, feather_thresh=215)), ASSETS / "pose-pointing.png")

    # 3. OK gesture pose (trimmed)
    o_arr = decode_rgba(POSES_DIR / "pose-ok.jpg", max_w=900)
    encode_rgba(trim_alpha(remove_edge_white(o_arr, thresh=240, feather_thresh=215)), ASSETS / "pose-ok.png")

    # 4. Brand Ambassador portrait (office)
    a_arr = decode_rgba(STUDIO / "avatars" / "SMSPort Brand Ambassador Portrait.png", max_w=900)
    encode_rgba(a_arr, ASSETS / "ambassador.png")

    # 5. Logos (trimmed)
    l1 = decode_rgba(STUDIO / "brand" / "SMSPort Gradient Logo with Paper Plane.png", max_w=900)
    encode_rgba(trim_alpha(remove_edge_white(l1, thresh=240, feather_thresh=215)), ASSETS / "logo-stacked.png")

    l2 = decode_rgba(STUDIO / "brand" / "Glossy Green and Blue SMSPort Logo.png", max_w=900)
    encode_rgba(trim_alpha(remove_edge_white(l2, thresh=240, feather_thresh=215)), ASSETS / "logo-wide.png")

    l3 = decode_rgba(STUDIO / "brand" / "Glossy Green and Blue SP Emblem.png", max_w=600)
    encode_rgba(trim_alpha(remove_edge_white(l3, thresh=240, feather_thresh=215)), ASSETS / "sp-emblem.png")

    # 6. Font + GSAP + upbeat music bed
    fonts_dir = ASSETS / "fonts"
    fonts_dir.mkdir(exist_ok=True)
    shutil.copy(pathlib.Path(r"C:\Windows\Fonts\Nirmala.ttc"), fonts_dir / "Nirmala.ttc")

    js_dir = ASSETS / "js"
    js_dir.mkdir(exist_ok=True)
    gsap_src = STUDIO / "node_modules" / "hyperframes" / "dist" / "vendor" / "npm" / "gsap@3.15.0" / "dist" / "gsap.min.js"
    shutil.copy(gsap_src, js_dir / "gsap.min.js")

    generate_bg_beat(ASSETS / "bg-beat.mp3", duration_s=52.0)
    print("All trimmed pose cutouts, logos, and upbeat bg-beat.mp3 ready in", ASSETS)


if __name__ == "__main__":
    main()
