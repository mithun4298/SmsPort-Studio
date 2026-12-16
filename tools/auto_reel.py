"""Zero-Coding-Token 9:16 Reel Generator: topic + preset -> Sarvam LLM script -> lint -> make_reel.py.

Usage:
  python tools/auto_reel.py --topic "Clinic appointment reminders" --name clinic-demo
  python tools/auto_reel.py --topic "Website & app dev agency" --preset digital-agency-3d --name web-agency --draft
  python tools/auto_reel.py --preset whatsapp-bot-demo --name my-bot --template-only
"""
import argparse
import json
import pathlib
import re
import subprocess
import sys

from sarvamai import SarvamAI

STUDIO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(STUDIO / "tools"))
import reel_lint  # noqa: E402
import tts_sarvam  # noqa: E402

PRESETS_DIR = STUDIO / "templates" / "reel-engine" / "presets"


def _extract_json(text: str) -> dict:
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip(), flags=re.M | re.S)
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("LLM did not return a JSON object.")
    return json.loads(cleaned[start : end + 1])


def generate_spec(topic: str, preset_data: dict, theme_override: str | None) -> dict:
    api_key = tts_sarvam.load_api_key()
    client = SarvamAI(api_subscription_key=api_key)

    template_obj = {k: v for k, v in preset_data.items() if k not in ("preset_name", "description", "required_beats")}
    if theme_override:
        template_obj["theme"] = theme_override

    system_msg = (
        "You write high-converting 9:16 Hinglish marketing reel specs for SMSPort Studio. "
        "Return ONLY valid JSON matching the exact scene structure and keys of the reference template. "
        "Rules:\n"
        "1. Keep exact 'block', 'mood', 'style', 'composition', 'enter' values from the template.\n"
        "2. MUST rewrite ALL copy (titles, subtitles, messages, alerts, items, metrics, vars) to 100% NEW text about the given Topic — NEVER copy example text from the template!\n"
        "3. Use crisp Latin Hinglish on screen (use [em:...], [red:...], [it:...] tags ONLY in 'title', 'subtitle', 'bottom_caption', 'top_title' — NEVER inside 'messages', 'alerts', 'chips', 'vars'; headlines <= 10 words; <= 3 items in cards; no 'Part 1/5' or 'Step 1').\n"
        "4. Write every scene's 'tts' field in natural spoken Devanagari Hindi tailored to the Topic (spell acronyms phonetically like 'सीआरएम', 'व्हाट्सएप', 'एसएमएसपोर्ट डॉट इन' so TTS pronounces clearly)."
    )
    user_msg = (
        f"Topic: {topic}\n\n"
        f"Template JSON to adapt (preserve schema & blocks, customize all copy + tts):\n"
        f"{json.dumps(template_obj, ensure_ascii=False, indent=2)}"
    )

    resp = client.chat.completions(
        model="sarvam-105b-conversations",
        messages=[{"role": "system", "content": system_msg}, {"role": "user", "content": user_msg}],
    )
    return _extract_json(resp.choices[0].message.content)


def main() -> None:
    presets = sorted(p.stem for p in PRESETS_DIR.glob("*.json"))
    parser = argparse.ArgumentParser()
    parser.add_argument("--topic", default="", help="Video topic / target business angle")
    parser.add_argument("--name", required=True, help="Output folder slug under videos/<name>/")
    parser.add_argument("--preset", default="whatsapp-bot-demo", choices=presets, help="Starter preset")
    parser.add_argument("--theme", help="Optional theme override (tech-grid, emerald-kinetic, mint, paper-kit, dark-neon)")
    parser.add_argument("--template-only", action="store_true", help="Copy preset skeleton without calling LLM")
    parser.add_argument("--no-render", action="store_true", help="Generate reel.json only (skip MP4 render)")
    parser.add_argument("--draft", action="store_true", help="Render in fast draft quality")
    args = parser.parse_args()

    preset_data = json.loads((PRESETS_DIR / f"{args.preset}.json").read_text(encoding="utf-8"))
    out_dir = STUDIO / "videos" / args.name
    out_dir.mkdir(parents=True, exist_ok=True)
    reel_path = out_dir / "reel.json"

    if args.template_only or not args.topic.strip():
        spec = {k: v for k, v in preset_data.items() if k not in ("preset_name", "description", "required_beats")}
        if args.theme:
            spec["theme"] = args.theme
        if "scenes" not in spec:
            raise SystemExit(f"Preset '{args.preset}' has 'required_beats' only; choose one of whatsapp-bot-demo, digital-agency-3d, client-roi-proof for --template-only.")
    else:
        spec = generate_spec(args.topic.strip(), preset_data, args.theme)

    reel_path.write_text(json.dumps(spec, indent=2, ensure_ascii=False), encoding="utf-8")
    warnings = reel_lint.lint_spec(reel_path)
    for w in warnings:
        print(f"[LINT WARN] {w}")
    print("Generated & linted ->", reel_path)

    if not args.no_render:
        cmd = [sys.executable, str(STUDIO / "tools" / "make_reel.py"), str(reel_path)]
        if args.draft:
            cmd.append("--draft")
        subprocess.run(cmd, check=True)


if __name__ == "__main__":
    main()
