"""Download CC0 royalty-free music library (OpenLo-Fi) and UI SFX (Kenney) into brand/audio/.

Sources (both CC0 1.0 Universal, no attribution required):
- Music: btahir/open-lofi (v1.0.0 release, 166 tracks organized across 10 categories)
- UI SFX: Calinou/kenney-interface-sounds (Kenney Interface Sounds CC0 pack)
"""
import argparse
import json
import pathlib
import shutil
import subprocess
import tempfile
import urllib.request
import zipfile

STUDIO = pathlib.Path(__file__).resolve().parents[1]
AUDIO_DIR = STUDIO / "brand" / "audio"
MUSIC_DIR = AUDIO_DIR / "music"
SFX_DIR = AUDIO_DIR / "sfx"
MUSIC_DIR.mkdir(parents=True, exist_ok=True)
SFX_DIR.mkdir(parents=True, exist_ok=True)

FFMPEG = shutil.which("ffmpeg") or str(
    pathlib.Path.home() / "AppData/Local/Microsoft/WinGet/Links/ffmpeg.exe"
)
FFPROBE = shutil.which("ffprobe") or str(
    pathlib.Path.home() / "AppData/Local/Microsoft/WinGet/Links/ffprobe.exe"
)


def probe_audio(path: pathlib.Path) -> dict:
    out = subprocess.check_output(
        [FFPROBE, "-v", "error", "-show_entries", "format=duration,size:stream=sample_rate",
         "-of", "json", str(path)],
        text=True,
    )
    info = json.loads(out)
    fmt = info.get("format", {})
    st = (info.get("streams") or [{}])[0]
    return {
        "duration": round(float(fmt.get("duration", 0)), 2),
        "size_kb": round(int(fmt.get("size", 0)) / 1024, 1),
        "sample_rate": st.get("sample_rate"),
    }


def fetch_sfx() -> list[dict]:
    repo_info = json.loads(
        urllib.request.urlopen("https://api.github.com/repos/Calinou/kenney-interface-sounds").read()
    )
    branch = repo_info.get("default_branch", "master")
    base = f"https://raw.githubusercontent.com/Calinou/kenney-interface-sounds/{branch}/addons/kenney_interface_sounds"

    picks = {
        "pop.mp3": "drop_003.wav",
        "pop_soft.mp3": "drop_002.wav",
        "pluck.mp3": "pluck_001.wav",
        "click.mp3": "click_002.wav",
        "tick.mp3": "tick_001.wav",
        "switch.mp3": "switch_002.wav",
        "toggle.mp3": "toggle_002.wav",
        "swoosh_in.mp3": "maximize_006.wav",
        "swoosh_out.mp3": "minimize_006.wav",
        "open.mp3": "open_002.wav",
        "close.mp3": "close_002.wav",
        "scroll.mp3": "scroll_002.wav",
        "ding.mp3": "glass_004.wav",
        "confirm.mp3": "confirmation_002.wav",
        "error.mp3": "error_004.wav",
    }

    report = []
    for out_name, src_wav in picks.items():
        url = f"{base}/{src_wav}"
        raw_wav = urllib.request.urlopen(url).read()
        tmp_wav = SFX_DIR / f"_tmp_{src_wav}"
        tmp_wav.write_bytes(raw_wav)
        out_mp3 = SFX_DIR / out_name
        subprocess.run(
            [FFMPEG, "-y", "-v", "error", "-i", str(tmp_wav),
             "-af", "loudnorm=I=-14:TP=-1.5:LRA=7",
             "-ar", "44100", "-ac", "2", "-b:a", "192k", str(out_mp3)],
            check=True,
        )
        tmp_wav.unlink(missing_ok=True)
        report.append({"file": f"sfx/{out_name}", "source": src_wav, **probe_audio(out_mp3)})
        print("SFX:", out_name, "<-", src_wav)
    return report


def fetch_all_music() -> dict:
    cat_url = "https://raw.githubusercontent.com/btahir/open-lofi/main/catalog.json"
    zip_url = "https://github.com/btahir/open-lofi/releases/download/v1.0.0/openlofi.zip"

    catalog = json.loads(urllib.request.urlopen(cat_url).read())
    cat_by_file = {t["filename"]: t["category"] for t in catalog["tracks"]}
    title_by_file = {t["filename"]: t["title"] for t in catalog["tracks"]}

    # Clean up old flat test files in music/ before categorized extraction
    for old_mp3 in MUSIC_DIR.glob("*.mp3"):
        old_mp3.unlink()

    extracted = []
    with tempfile.TemporaryDirectory() as tmpdir:
        zip_path = pathlib.Path(tmpdir) / "openlofi.zip"
        print("Downloading openlofi.zip (~554 MB)...")
        urllib.request.urlretrieve(zip_url, zip_path)
        print("Extracting tracks by category...")
        with zipfile.ZipFile(zip_path) as zf:
            for member in zf.namelist():
                if not member.lower().endswith(".mp3"):
                    continue
                fname = pathlib.Path(member).name
                category = cat_by_file.get(fname, "misc")
                dest_dir = MUSIC_DIR / category
                dest_dir.mkdir(parents=True, exist_ok=True)
                dest = dest_dir / fname
                with zf.open(member) as src, open(dest, "wb") as dst:
                    shutil.copyfileobj(src, dst)
                extracted.append({
                    "title": title_by_file.get(fname, fname),
                    "category": category,
                    "file": f"music/{category}/{fname}",
                })

    (MUSIC_DIR / ".gitkeep").touch()
    print(f"Extracted {len(extracted)} CC0 music tracks across {len(catalog['categories'])} categories.")
    return {"categories": catalog["categories"], "tracks": extracted}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sfx-only", action="store_true")
    parser.add_argument("--music-only", action="store_true")
    args = parser.parse_args()

    manifest_path = AUDIO_DIR / "manifest.json"
    existing = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}

    sfx_rep = existing.get("sfx", []) if args.music_only else fetch_sfx()
    music_rep = existing.get("music", {}) if args.sfx_only else fetch_all_music()

    manifest = {"license": "CC0-1.0", "sfx": sfx_rep, "music": music_rep}
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print("Updated manifest ->", manifest_path)


if __name__ == "__main__":
    main()
