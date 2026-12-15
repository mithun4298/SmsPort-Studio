"""Scene block: twist_banner — diagonal pattern-interrupt ribbon over dark rotating sunburst."""
import html
from helpers import add_sfx, kinetic_words, wrap_scene


def render(sid: str, cfg: dict, st: float, dur: float, ctx: dict) -> str:
    tweens = ctx["tweens"]
    kicker_html = ""
    if cfg.get("kicker"):
        kicker_html = f'<div class="tb-kicker">{html.escape(cfg["kicker"])}</div>'
        tweens.append(f'tl.fromTo("#sc-{sid} .tb-kicker", {{opacity:0, y:-16}}, {{opacity:1, y:0, duration:0.28}}, {st + 0.06:.2f});')

    word = html.escape(cfg.get("word", "TWIST"))
    sub_html = ""
    if cfg.get("subtitle"):
        sub_kw = kinetic_words(f"{sid}t", cfg["subtitle"], st + 0.55, 0.22, tweens)
        sub_html = f'<div class="tb-sub">{sub_kw}</div>'

    add_sfx(ctx, "swoosh_in", st + 0.05, vol=0.60)
    add_sfx(ctx, "pop", st + 0.25, vol=0.50)

    inner = f'''    {kicker_html}
    <div class="tb-tape"><span class="tb-word">{word}</span></div>
    {sub_html}'''

    tweens.append(
        f'tl.fromTo("#sc-{sid} .tb-tape", {{opacity:0, scaleX:0.65, rotation:-11}}, '
        f'{{opacity:1, scaleX:1, rotation:-5, duration:0.38, ease:"back.out(1.6)"}}, {st + 0.12:.2f});'
    )
    tweens.append(
        f'tl.fromTo("#sc-{sid} .tb-word", {{opacity:0, scale:0.65}}, '
        f'{{opacity:1, scale:1, duration:0.32, ease:"back.out(2.0)"}}, {st + 0.24:.2f});'
    )

    return wrap_scene(sid, st, dur, inner, tweens, enter=cfg.get("enter", "zoom"))
