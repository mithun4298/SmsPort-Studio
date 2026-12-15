"""Scene block: kinetic_stat — dramatic dark/contrast hero stat slam with animated bar."""
import html
from helpers import add_sfx, kinetic_words, wrap_scene


def render(sid: str, cfg: dict, st: float, dur: float, ctx: dict) -> str:
    tweens = ctx["tweens"]
    kicker = html.escape(cfg.get("tag", "REALITY CHECK"))
    stat = html.escape(cfg.get("stat", "78%"))
    pct = max(5, min(100, int(cfg.get("percent", 78))))
    cap = kinetic_words(f"{sid}c", cfg.get("title", ""), st + 0.45, 0.22, tweens)

    add_sfx(ctx, "pop", st + 0.18, vol=0.55)
    add_sfx(ctx, "tick", st + 0.55, vol=0.45)

    inner = f'''    <div class="ks-hero">
      <div class="ks-kicker">{kicker}</div>
      <div class="ks-num">{stat}</div>
      <div class="ks-bar"><div class="ks-bar-fill"></div></div>
      <div class="ks-cap">{cap}</div>
    </div>'''

    tweens.append(f'tl.fromTo("#sc-{sid} .ks-hero", {{opacity:0, scale:0.9}}, {{opacity:1, scale:1, duration:0.38, ease:"power3.out"}}, {st + 0.08:.2f});')
    tweens.append(f'tl.fromTo("#sc-{sid} .ks-num", {{opacity:0, scale:0.55}}, {{opacity:1, scale:1, duration:0.42, ease:"back.out(1.9)"}}, {st + 0.18:.2f});')
    tweens.append(f'tl.fromTo("#sc-{sid} .ks-bar-fill", {{width:"0%"}}, {{width:"{pct}%", duration:0.85, ease:"power2.out"}}, {st + 0.42:.2f});')

    return wrap_scene(sid, st, dur, inner, tweens, enter="zoom")
