"""Modular 9:16 Reel Engine: builds demo/index.html from reel.json + theme + blocks."""
import importlib
import json
import pathlib
import shutil
import sys

ENGINE_DIR = pathlib.Path(__file__).parent
STUDIO = ENGINE_DIR.resolve().parents[1]
if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))

W, H = 1080, 1920
GAP = 0.14


def resolve_music(spec_music: str | None, brand: dict) -> pathlib.Path:
    """Resolve explicit music path, category name (picks first track), or brand default."""
    music_root = STUDIO / "brand" / "audio" / "music"
    if not spec_music:
        return STUDIO / brand["audio"]["music_default"]
    cand = pathlib.Path(spec_music)
    if cand.is_file():
        return cand
    rel = STUDIO / spec_music
    if rel.is_file():
        return rel
    in_music = music_root / spec_music
    if in_music.is_file():
        return in_music
    if in_music.is_dir():
        tracks = sorted(in_music.glob("*.mp3"))
        if tracks:
            return tracks[0]
    raise FileNotFoundError(f"Music not found: {spec_music}")


def build(reel_json_path: pathlib.Path, include_music: bool = True) -> pathlib.Path:
    reel_json_path = reel_json_path.resolve()
    video_dir = reel_json_path.parent
    spec = json.loads(reel_json_path.read_text(encoding="utf-8"))
    timings = json.loads((video_dir / "timings.json").read_text(encoding="utf-8"))
    brand = json.loads((STUDIO / "brand" / "brand.json").read_text(encoding="utf-8"))
    audio_manifest = json.loads((STUDIO / "brand" / "audio" / "manifest.json").read_text(encoding="utf-8"))

    sfx_durations = {
        pathlib.Path(item["file"]).stem: float(item["duration"])
        for item in audio_manifest.get("sfx", [])
    }

    theme_name = spec.get("theme", "mint")
    theme_css = (ENGINE_DIR / "themes" / f"{theme_name}.css").read_text(encoding="utf-8")
    base_css = (ENGINE_DIR / "base.css").read_text(encoding="utf-8")

    demo = video_dir / "demo"
    assets = demo / "assets"
    for sub in ("fonts", "js", "sfx", "music"):
        (assets / sub).mkdir(parents=True, exist_ok=True)
    (demo / "voice").mkdir(parents=True, exist_ok=True)

    # Clear old music in demo/assets/music so only chosen track lives there
    for old_m in (assets / "music").glob("*.mp3"):
        old_m.unlink()

    shutil.copy(STUDIO / brand["fonts"]["file"], assets / "fonts" / "PlusJakartaSans.ttf")
    serif_font = STUDIO / "brand" / "fonts" / "PlayfairDisplay-Italic.ttf"
    if serif_font.exists():
        shutil.copy(serif_font, assets / "fonts" / "PlayfairDisplay-Italic.ttf")
    shutil.copy(STUDIO / "brand" / "Glossy Green and Blue SMSPort Logo.png", assets / "logo-wide.png")
    logo_clean = STUDIO / "videos" / "smsport-promo-9x16" / "demo" / "assets" / "logo-wide.png"
    if logo_clean.exists():
        shutil.copy(logo_clean, assets / "logo-wide.png")

    shutil.copy(
        STUDIO / "node_modules" / "hyperframes" / "dist" / "vendor" / "npm" / "gsap@3.15.0" / "dist" / "gsap.min.js",
        assets / "js" / "gsap.min.js",
    )
    for sfx_file in (STUDIO / brand["audio"]["sfx_dir"]).glob("*.mp3"):
        shutil.copy(sfx_file, assets / "sfx" / sfx_file.name)

    music_src = resolve_music(spec.get("music"), brand)
    shutil.copy(music_src, assets / "music" / music_src.name)

    t = 0.25
    audio_html = []
    scenes_html = []
    tweens = []
    ctx = {
        "brand": brand,
        "tweens": tweens,
        "audio": audio_html,
        "sfx_durations": sfx_durations,
        "sfx_seq": 0,
        "video_dir": str(video_dir),
    }

    for idx, sc in enumerate(spec["scenes"]):
        sid = sc["id"]
        vinfo = timings[sid]
        shutil.copy(video_dir / vinfo["audio"], demo / vinfo["audio"])
        vo_dur = float(vinfo["duration"])
        is_last = idx == len(spec["scenes"]) - 1
        has_mood = sc.get("mood") in ("night", "sunburst", "dark")
        default_pad = 0.65 if is_last else (0.38 if has_mood else GAP)
        pad_after = float(sc.get("pad_after", default_pad))
        sc_dur = round(max(float(sc.get("min_duration", 0)), vo_dur + pad_after), 2)

        audio_html.append(
            f'<audio id="vo-{sid}" src="{vinfo["audio"]}" data-start="{t:.2f}" '
            f'data-duration="{vo_dur:.2f}" data-volume="1.05" data-track-index="2"></audio>'
        )

        block_mod = importlib.import_module(f"blocks.{sc['block']}")
        rendered = block_mod.render(sid, sc, round(t, 2), sc_dur, ctx)
        from helpers import apply_mood
        rendered = apply_mood(rendered, sid, sc.get("mood", ""), round(t, 2), sc_dur, tweens)
        scenes_html.append(rendered)
        t += sc_dur

    total = round(t + 0.35, 2)
    music_vol = float(spec.get("music_volume", brand["audio"]["music_volume"]))
    if include_music:
        music_track = (
            f'<audio id="bg-music" src="assets/music/{music_src.name}" data-start="0.00" '
            f'data-duration="{total:.2f}" data-volume="{music_vol}" '
            f'data-fade-in="0.3" data-fade-out="1.4" data-track-index="0"></audio>'
        )
        audio_html.insert(0, music_track)

    # Global background drift
    tweens.insert(0, f'tl.to("#bg-ring", {{scale:0.92, opacity:0.35, duration:{total / 2:.2f}, ease:"sine.inOut"}}, {total / 2:.2f});')
    tweens.insert(0, f'tl.fromTo("#bg-ring", {{scale:0.92, opacity:0.35}}, {{scale:1.08, opacity:0.58, duration:{total / 2:.2f}, ease:"sine.inOut"}}, 0);')
    tweens.insert(0, f'tl.fromTo("#orb-r", {{x:60, y:80}}, {{x:-80, y:-100, duration:{total:.2f}, ease:"sine.inOut"}}, 0);')
    tweens.insert(0, f'tl.fromTo("#orb-l", {{x:-60, y:-40}}, {{x:80, y:120, duration:{total:.2f}, ease:"sine.inOut"}}, 0);')

    html_doc = f'''<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="assets/js/gsap.min.js"></script>
    <style>
{theme_css}
{base_css}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="{W}" data-height="{H}" data-fps="30">
      <div class="grid-bg"></div>
      <div class="orb" id="orb-l"></div>
      <div class="orb" id="orb-r"></div>
      <div class="bg-ring" id="bg-ring"></div>
      <div class="brand-top-pill"><img src="assets/logo-wide.png" alt="SMSPort" /></div>
      {"".join(scenes_html)}
      {"".join(audio_html)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      {chr(10).join("      " + x for x in tweens)}
      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
'''
    out_html = demo / "index.html"
    out_html.write_text(html_doc, encoding="utf-8")
    print(f"Built {theme_name} reel ({total}s, {len(spec['scenes'])} blocks, {ctx['sfx_seq']} SFX) -> {out_html}")
    return out_html


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python templates/reel-engine/engine.py <path/to/reel.json>")
    build(pathlib.Path(sys.argv[1]))
