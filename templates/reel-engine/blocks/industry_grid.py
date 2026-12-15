"""Scene block: industry_grid — 2x3 animated category/feature grid."""
import html
from helpers import add_sfx, kinetic_words, wrap_scene


def render(sid: str, cfg: dict, st: float, dur: float, ctx: dict) -> str:
    tweens = ctx["tweens"]
    head = kinetic_words(sid, cfg.get("title", "Har [em:Business] ke liye Perfect"), st + 0.05, 0.24, tweens)

    tiles = cfg.get("tiles", [])[:6]
    tiles_html = []
    for idx, t in enumerate(tiles, start=1):
        hot = " hot" if t.get("hot") else ""
        tiles_html.append(f'''      <div class="ind-tile{hot} it{idx}">
        <div class="ind-ico">{html.escape(t.get("icon", "✨"))}</div>
        <b>{html.escape(t.get("label", ""))}</b>
      </div>''')
        when = st + 0.35 + (idx - 1) * 0.28
        if idx in (1, 3, 5):
            add_sfx(ctx, "pop_soft", when, vol=0.35)
        tweens.append(f'tl.fromTo("#sc-{sid} .it{idx}", {{opacity:0, scale:0.78, y:24}}, {{opacity:1, scale:1, y:0, duration:0.30, ease:"back.out(1.7)"}}, {when:.2f});')

    inner = f'''    <div class="head-stack"><div class="h-line">{head}</div></div>
    <div class="ind-grid">
{"".join(tiles_html)}
    </div>'''
    return wrap_scene(sid, st, dur, inner, tweens, enter=cfg.get("enter", "right"))
