"""Scene block: drip_timeline — animated trigger pill, laser beams & sequential follow-up steps."""
import html
from helpers import add_sfx, kinetic_words, wrap_scene


def render(sid: str, cfg: dict, st: float, dur: float, ctx: dict) -> str:
    tweens = ctx["tweens"]
    head = kinetic_words(f"{sid}h", cfg.get("title", ""), st + 0.05, 0.22, tweens)
    trig = html.escape(cfg.get("trigger", "⚡ New Lead Captured"))
    steps = cfg.get("steps", [])[:3]

    parts = [f'<div class="dt-trigger">{trig}</div>']
    tweens.append(f'tl.fromTo("#sc-{sid} .dt-trigger", {{opacity:0, scale:0.8}}, {{opacity:1, scale:1, duration:0.32, ease:"back.out(1.7)"}}, {st + 0.20:.2f});')
    add_sfx(ctx, "switch", st + 0.22, vol=0.45)

    for idx, s in enumerate(steps, start=1):
        t_beam = st + 0.55 + (idx - 1) * 0.72
        t_step = t_beam + 0.16
        add_sfx(ctx, "tick", t_step + 0.06, vol=0.44)

        tm = html.escape(s.get("time", "0s"))
        ttl = html.escape(s.get("title", ""))
        sub = html.escape(s.get("sub", ""))
        parts.append(f'<div class="dt-beam db{idx}"></div>')
        parts.append(f'''      <div class="dt-step ds{idx}">
        <div class="dt-time">{tm}</div>
        <div class="dt-txt"><b>{ttl}</b><span>{sub}</span></div>
        <div class="dt-ok dk{idx}">✓</div>
      </div>''')
        tweens.append(f'tl.fromTo("#sc-{sid} .db{idx}", {{scaleY:0, opacity:0}}, {{scaleY:1, opacity:1, duration:0.20}}, {t_beam:.2f});')
        tweens.append(f'tl.fromTo("#sc-{sid} .ds{idx}", {{opacity:0, y:22, scale:0.95}}, {{opacity:1, y:0, scale:1, duration:0.32, ease:"back.out(1.6)"}}, {t_step:.2f});')
        tweens.append(f'tl.fromTo("#sc-{sid} .dk{idx}", {{scale:0}}, {{scale:1, duration:0.24, ease:"back.out(2.1)"}}, {t_step + 0.18:.2f});')

    inner = f'''    <div class="head-stack"><div class="h-line">{head}</div></div>
    <div class="dt-stack">{"".join(parts)}</div>'''

    return wrap_scene(sid, st, dur, inner, tweens, enter="right")
