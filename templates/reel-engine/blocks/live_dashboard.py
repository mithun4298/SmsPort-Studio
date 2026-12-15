"""Scene block: live_dashboard — rising progress bars, stepped counters, and synced row."""
import html
from helpers import add_sfx, kinetic_words, wrap_scene


def render(sid: str, cfg: dict, st: float, dur: float, ctx: dict) -> str:
    tweens = ctx["tweens"]
    head = kinetic_words(sid, cfg.get("title", "[em:Live] on [em:SMSPort] Dashboard"), st + 0.05, 0.24, tweens)

    metrics = cfg.get("metrics", [])[:3]
    rows_html = []
    for idx, m in enumerate(metrics, start=1):
        steps = m.get("steps", ["0", "50%", "100%"])
        s0, s1, s2 = html.escape(str(steps[0])), html.escape(str(steps[1])), html.escape(str(steps[2]))
        fill_cls = "rc-fill blue" if m.get("color") == "blue" else "rc-fill"
        pct = m.get("pct", "92%")
        rows_html.append(f'''      <div class="rc-metric">
        <div class="rc-lbl">
          <span>{html.escape(m.get("label", "Metric"))}</span>
          <b class="cnt-box"><i class="cn step-a c{idx}a">{s0}</i><i class="cn step-b c{idx}b">{s1}</i><i class="cn step-c c{idx}c">{s2}</i></b>
        </div>
        <div class="rc-track"><div class="{fill_cls} rf{idx}"></div></div>
      </div>''')
        off = 0.55 + (idx - 1) * 0.42
        add_sfx(ctx, "tick", st + off, vol=0.40)
        tweens.append(f'tl.fromTo("#sc-{sid} .rf{idx}", {{width:"0%"}}, {{width:"{pct}", duration:0.78, ease:"power2.out"}}, {st + off:.2f});')
        tweens.append(f'tl.to("#sc-{sid} .c{idx}a", {{opacity:0, duration:0.05}}, {st + off + 0.20:.2f});')
        tweens.append(f'tl.fromTo("#sc-{sid} .c{idx}b", {{opacity:0}}, {{opacity:1, duration:0.05}}, {st + off + 0.22:.2f});')
        tweens.append(f'tl.to("#sc-{sid} .c{idx}b", {{opacity:0, duration:0.05}}, {st + off + 0.54:.2f});')
        tweens.append(f'tl.fromTo("#sc-{sid} .c{idx}c", {{opacity:0, scale:1.18}}, {{opacity:1, scale:1, duration:0.20, ease:"back.out(1.8)"}}, {st + off + 0.56:.2f});')

    sync = cfg.get("sync_row", {"title": "Campaign #1", "sub": "Delivered instantly", "badge": "✓ Live"})
    add_sfx(ctx, "ding", st + 1.95, vol=0.35)

    inner = f'''    <div class="head-stack"><div class="h-line">{head}</div></div>
    <div class="rep-card">
      <div class="rc-top"><span>{html.escape(cfg.get("card_title", "Today's Report"))}</span><em>{html.escape(cfg.get("badge", "Live Sync"))}</em></div>
{"".join(rows_html)}
      <div class="rc-sync-row">
        <div><b>{html.escape(sync.get("title", ""))}</b><span>{html.escape(sync.get("sub", ""))}</span></div>
        <em>{html.escape(sync.get("badge", "✓ Live"))}</em>
      </div>
    </div>'''

    tweens.append(f'tl.fromTo("#sc-{sid} .rep-card", {{opacity:0, y:30}}, {{opacity:1, y:0, duration:0.35}}, {st + 0.2:.2f});')
    tweens.append(f'tl.fromTo("#sc-{sid} .rc-sync-row", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:0.35, ease:"back.out(1.6)"}}, {st + 1.90:.2f});')
    tweens.append(f'tl.to("#sc-{sid} .rep-card", {{y:-10, duration:{max(0.4, dur - 2.3):.2f}, ease:"sine.inOut"}}, {st + 2.15:.2f});')

    return wrap_scene(sid, st, dur, inner, tweens, enter="right")
