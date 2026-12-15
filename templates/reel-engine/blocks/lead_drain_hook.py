"""Scene block: lead_drain_hook — animated ticking delay clock, lead loss gauge & flipping badges."""
import html
from helpers import add_sfx, kinetic_words, wrap_scene


def render(sid: str, cfg: dict, st: float, dur: float, ctx: dict) -> str:
    tweens = ctx["tweens"]
    head = kinetic_words(f"{sid}a", cfg.get("title", ""), st + 0.05, 0.22, tweens)
    sub_html = ""
    if cfg.get("subtitle"):
        sub_kw = kinetic_words(f"{sid}b", cfg["subtitle"], st + 0.72, 0.22, tweens)
        sub_html = f'<div class="h-line l2">{sub_kw}</div>'

    clocks = cfg.get("clock_steps", ["⏱ 00:05", "⏱ 05:00", "⏱ 2 HRS"])[:3]
    clock_html = []
    for idx, ctext in enumerate(clocks, start=1):
        clock_html.append(f'<div class="ld-clock-step cs{idx}">{html.escape(ctext)}</div>')
        t_in = st + 0.25 + (idx - 1) * 0.75
        if idx == 1:
            tweens.append(f'tl.fromTo("#sc-{sid} .cs1", {{opacity:1}}, {{opacity:0, duration:0.15}}, {t_in + 0.65:.2f});')
        elif idx == 2:
            tweens.append(f'tl.fromTo("#sc-{sid} .cs2", {{opacity:0, y:14}}, {{opacity:1, y:0, duration:0.20}}, {t_in:.2f});')
            tweens.append(f'tl.to("#sc-{sid} .cs2", {{opacity:0, duration:0.15}}, {t_in + 0.65:.2f});')
        else:
            tweens.append(f'tl.fromTo("#sc-{sid} .cs3", {{opacity:0, scale:0.85}}, {{opacity:1, scale:1, duration:0.24, ease:"back.out(1.7)"}}, {t_in:.2f});')

    rows = cfg.get("leads", [])[:3]
    rows_html = []
    for idx, r in enumerate(rows, start=1):
        t_enter = st + 0.45 + (idx - 1) * 0.35
        t_flip = st + 1.55 + (idx - 1) * 0.42
        add_sfx(ctx, "pop_soft", t_enter, vol=0.42)
        add_sfx(ctx, "error" if idx == 1 else "tick", t_flip, vol=0.45)

        ini = html.escape(r.get("badge", "L"))
        name = html.escape(r.get("name", ""))
        query = html.escape(r.get("query", ""))
        wait_lbl = html.escape(r.get("wait", "Waiting..."))
        lost_lbl = html.escape(r.get("lost", "Lost ✕"))

        rows_html.append(f'''        <div class="ld-row lr{idx}">
          <div class="ld-ava">{ini}</div>
          <div class="ld-info"><b>{name}</b><span>{query}</span></div>
          <div class="ld-state">
            <div class="ld-pill wait lw{idx}">{wait_lbl}</div>
            <div class="ld-pill lost ll{idx}">{lost_lbl}</div>
          </div>
        </div>''')

        tweens.append(f'tl.fromTo("#sc-{sid} .lr{idx}", {{opacity:0, x:-32}}, {{opacity:1, x:0, duration:0.30, ease:"power3.out"}}, {t_enter:.2f});')
        tweens.append(f'tl.to("#sc-{sid} .lw{idx}", {{opacity:0, duration:0.16}}, {t_flip:.2f});')
        tweens.append(f'tl.fromTo("#sc-{sid} .ll{idx}", {{opacity:0, scale:0.75}}, {{opacity:1, scale:1, duration:0.24, ease:"back.out(1.8)"}}, {t_flip + 0.06:.2f});')

    label = html.escape(cfg.get("gauge_label", "Lead Conversion Chance"))
    add_sfx(ctx, "swoosh_in", st + 0.15, vol=0.45)

    inner = f'''    <div class="head-stack">
      <div class="h-line l1">{head}</div>
      {sub_html}
    </div>
    <div class="ld-card">
      <div class="ld-top">
        <div class="ld-label">{label}</div>
        <div class="ld-clock-box">{"".join(clock_html)}</div>
      </div>
      <div class="ld-gauge"><div class="ld-gauge-fill"></div></div>
      <div class="ld-rows">{"".join(rows_html)}</div>
    </div>'''

    tweens.append(f'tl.fromTo("#sc-{sid} .ld-card", {{opacity:0, y:36, scale:0.95}}, {{opacity:1, y:0, scale:1, duration:0.38, ease:"power3.out"}}, {st + 0.15:.2f});')
    tweens.append(f'tl.fromTo("#sc-{sid} .ld-gauge-fill", {{width:"96%"}}, {{width:"22%", duration:1.85, ease:"power2.inOut"}}, {st + 0.55:.2f});')

    return wrap_scene(sid, st, dur, inner, tweens, enter="up")
