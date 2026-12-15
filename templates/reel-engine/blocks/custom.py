"""Scene block: custom — inject one-off HTML/GSAP snippet for bespoke animations."""
import pathlib
from helpers import add_sfx, kinetic_words, wrap_scene


def render(sid: str, cfg: dict, st: float, dur: float, ctx: dict) -> str:
    tweens = ctx["tweens"]
    head_html = ""
    if cfg.get("title"):
        head_html = f'    <div class="head-stack"><div class="h-line">{kinetic_words(sid, cfg["title"], st + 0.05, 0.24, tweens)}</div></div>\n'

    body = cfg.get("html", "")
    if cfg.get("html_file"):
        body = (pathlib.Path(ctx["video_dir"]) / cfg["html_file"]).read_text(encoding="utf-8")

    for s in cfg.get("sfx", []):
        add_sfx(ctx, s["name"], st + float(s.get("offset", 0)), float(s.get("vol", 0.45)))

    for tw in cfg.get("tweens", []):
        tweens.append(tw.format(sid=sid, st=st, dur=dur))

    return wrap_scene(sid, st, dur, head_html + body, tweens, enter=cfg.get("enter", "up"))
