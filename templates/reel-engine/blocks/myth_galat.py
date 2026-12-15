"""Scene block: myth_galat — big bold myth buster + animated red strikethrough."""
import html
from helpers import add_sfx, kinetic_words, wrap_scene


def render(sid: str, cfg: dict, st: float, dur: float, ctx: dict) -> str:
    tweens = ctx["tweens"]
    sub = kinetic_words(sid, cfg.get("subtitle", ""), st + 0.72, 0.24, tweens)
    add_sfx(ctx, "swoosh_in", st, vol=0.42)
    add_sfx(ctx, "error", st + 0.45, vol=0.40)

    inner = f'''    <div class="big-galat">{html.escape(cfg.get("headline", "Galat."))}</div>
    <div class="strike-pill">
      <span>{html.escape(cfg.get("strike_text", ""))}</span>
      <div class="strike-bar"></div>
    </div>
    <div class="myth-sub">{sub}</div>'''

    tweens.append(f'tl.fromTo("#sc-{sid} .big-galat", {{opacity:0, scale:1.3, y:-20}}, {{opacity:1, scale:1, y:0, duration:0.35, ease:"back.out(2)"}}, {st + 0.05:.2f});')
    tweens.append(f'tl.fromTo("#sc-{sid} .strike-pill", {{opacity:0, y:16}}, {{opacity:1, y:0, duration:0.25}}, {st + 0.25:.2f});')
    tweens.append(f'tl.fromTo("#sc-{sid} .strike-bar", {{scaleX:0}}, {{scaleX:1, duration:0.32, ease:"power3.out"}}, {st + 0.45:.2f});')

    return wrap_scene(sid, st, dur, inner, tweens, enter="zoom")
