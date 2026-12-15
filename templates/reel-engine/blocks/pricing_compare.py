"""Scene block: pricing_compare — 2-column side-by-side comparison card."""
import html
from helpers import add_sfx, kinetic_words, wrap_scene


def render(sid: str, cfg: dict, st: float, dur: float, ctx: dict) -> str:
    tweens = ctx["tweens"]
    head = kinetic_words(sid, cfg.get("title", "Smart [em:Comparison]"), st + 0.05, 0.24, tweens)

    def col_html(col: dict, cls: str, idx: int) -> str:
        lis = "".join(f"<li>{html.escape(x)}</li>" for x in col.get("items", [])[:4])
        return f'''      <div class="cmp-col {cls} c{idx}">
        <span class="cmp-badge">{html.escape(col.get("badge", ""))}</span>
        <h3>{html.escape(col.get("title", ""))}</h3>
        <div class="cmp-price">{html.escape(col.get("price", ""))}</div>
        <ul class="cmp-items">{lis}</ul>
      </div>'''

    left = col_html(cfg.get("left", {}), "bad", 1)
    right = col_html(cfg.get("right", {}), "best", 2)

    add_sfx(ctx, "pop_soft", st + 0.45)
    add_sfx(ctx, "confirm", st + 1.15, vol=0.45)

    tweens.append(f'tl.fromTo("#sc-{sid} .c1", {{opacity:0, x:-40}}, {{opacity:1, x:0, duration:0.35, ease:"power3.out"}}, {st + 0.40:.2f});')
    tweens.append(f'tl.fromTo("#sc-{sid} .c2", {{opacity:0, x:40, scale:0.94}}, {{opacity:1, x:0, scale:1, duration:0.40, ease:"back.out(1.6)"}}, {st + 1.05:.2f});')
    tweens.append(f'tl.to("#sc-{sid} .c2", {{scale:1.03, duration:{max(0.4, dur - 1.7):.2f}, ease:"sine.inOut"}}, {st + 1.55:.2f});')

    inner = f'''    <div class="head-stack"><div class="h-line">{head}</div></div>
    <div class="cmp-grid">
{left}
{right}
    </div>'''
    return wrap_scene(sid, st, dur, inner, tweens, enter="zoom")
