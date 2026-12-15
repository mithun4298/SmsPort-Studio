"""Scene block: comment_cta — full green outro: brand line, comment box typing a keyword, guide-sent DM card, logo."""
import html
from helpers import add_sfx, kinetic_words, wrap_scene

CSS = """
<style>
.cc-bg { position:absolute; inset:0; z-index:0; background:linear-gradient(170deg,#047857 0%,#059669 45%,#10b981 100%); }
.cc-glow { position:absolute; left:140px; top:520px; width:800px; height:800px; border-radius:50%; background:radial-gradient(circle,rgba(255,255,255,.22),rgba(255,255,255,0) 65%); z-index:0; }
.cc-kick { font-size:34px; font-weight:800; color:#d1fae5; text-align:center; margin-bottom:14px; }
.cc-head { font-size:84px; font-weight:900; color:#fff; text-align:center; line-height:1.08; letter-spacing:-0.03em; max-width:900px; }
.cc-head .kw.it { color:#fef08a; }
.cc-head .kw.em { color:#fef08a; }
.cc-box { width:880px; margin-top:54px; background:#fff; border-radius:34px; padding:26px 28px; box-shadow:0 30px 70px rgba(2,44,34,.35); }
.cc-lbl { font-size:22px; font-weight:700; color:#64748b; margin-bottom:14px; }
.cc-input { display:flex; align-items:center; gap:16px; }
.cc-av { width:64px; height:64px; border-radius:50%; background:linear-gradient(135deg,#f97316,#db2777,#7c3aed); flex-shrink:0; }
.cc-field { flex:1; height:76px; border-radius:99px; border:3px solid #e2e8f0; display:flex; align-items:center; padding:0 26px; font-size:40px; font-weight:900; color:#0f172a; letter-spacing:0.04em; }
.cc-field .ch { display:inline-block; }
.cc-caret { width:4px; height:44px; background:#059669; margin-left:4px; }
.cc-post { font-size:30px; font-weight:800; color:#fff; background:#059669; padding:18px 28px; border-radius:99px; }
.cc-dm { width:880px; margin-top:22px; background:#ecfdf5; border:3px solid #6ee7b7; border-radius:30px; padding:22px 26px; display:flex; align-items:center; gap:20px; box-shadow:0 20px 50px rgba(2,44,34,.25); }
.cc-dm .ic { width:84px; height:84px; border-radius:22px; background:#059669; color:#fff; font-size:44px; display:flex; align-items:center; justify-content:center; flex-shrink:0; }
.cc-dm b { display:block; font-size:29px; color:#064e3b; }
.cc-dm span { display:block; font-size:22px; color:#047857; font-weight:700; margin-top:4px; }
.cc-brand { margin-top:50px; display:flex; flex-direction:column; align-items:center; gap:14px; }
.cc-brand img { height:84px; background:#fff; padding:16px 30px; border-radius:26px; box-shadow:0 16px 40px rgba(2,44,34,.3); }
.cc-brand span { font-size:34px; font-weight:800; color:#fff; }
.cc-ripple { position:absolute; width:120px; height:120px; border-radius:50%; border:6px solid #fef08a; right:30px; top:30px; }
</style>
"""


def render(sid: str, cfg: dict, st: float, dur: float, ctx: dict) -> str:
    tweens = ctx["tweens"]
    kick = html.escape(cfg.get("kicker", "Stop losing track of your leads."))
    head = kinetic_words(f"{sid}h", cfg.get("title", "Manage every [it:conversation.]"), st + 0.35, 0.16, tweens)
    word = cfg.get("keyword", "LEADS")
    t_type = st + float(cfg.get("type_at", max(1.6, dur * 0.45)))
    chars = []
    for i, ch in enumerate(word):
        chars.append(f'<span class="ch ccc{i}">{html.escape(ch)}</span>')
        tweens.append(f'tl.fromTo("#sc-{sid} .ccc{i}", {{opacity:0, y:10}}, {{opacity:1, y:0, duration:0.06}}, {t_type + i * 0.12:.2f});')
        add_sfx(ctx, "tick", t_type + i * 0.12, vol=0.35)
    t_post = t_type + len(word) * 0.12 + 0.25
    t_dm = t_post + 0.55

    tweens.append(f'tl.fromTo("#sc-{sid} .cc-bg", {{opacity:0}}, {{opacity:1, duration:0.25}}, {st:.2f});')
    tweens.append(f'tl.fromTo("#sc-{sid} .cc-glow", {{scale:0.85, opacity:0.6}}, {{scale:1.15, opacity:1, duration:{dur:.2f}, ease:"sine.inOut"}}, {st:.2f});')
    tweens.append(f'tl.fromTo("#sc-{sid} .cc-kick", {{opacity:0, y:-14}}, {{opacity:1, y:0, duration:0.3}}, {st + 0.1:.2f});')
    tweens.append(f'tl.fromTo("#sc-{sid} .cc-box", {{opacity:0, y:50}}, {{opacity:1, y:0, duration:0.35, ease:"back.out(1.4)"}}, {t_type - 0.45:.2f});')
    tweens.append(f'tl.fromTo("#sc-{sid} .cc-caret", {{opacity:1}}, {{opacity:0, duration:0.3, yoyo:true, repeat:{int(dur * 2)}, ease:"none"}}, {st:.2f});')
    tweens.append(f'tl.to("#sc-{sid} .cc-post", {{scale:0.88, duration:0.08, yoyo:true, repeat:1}}, {t_post:.2f});')
    tweens.append(f'tl.fromTo("#sc-{sid} .cc-ripple", {{opacity:0.9, scale:0.3}}, {{opacity:0, scale:1.6, duration:0.5}}, {t_post:.2f});')
    tweens.append(f'tl.fromTo("#sc-{sid} .cc-dm", {{opacity:0, y:30, scale:0.94}}, {{opacity:1, y:0, scale:1, duration:0.35, ease:"back.out(1.7)"}}, {t_dm:.2f});')
    tweens.append(f'tl.fromTo("#sc-{sid} .cc-brand", {{opacity:0, y:30}}, {{opacity:1, y:0, duration:0.35}}, {st + 0.9:.2f});')
    add_sfx(ctx, "swoosh_in", st, vol=0.5)
    add_sfx(ctx, "click", t_post, vol=0.55)
    add_sfx(ctx, "ding", t_dm, vol=0.5)

    website = html.escape(cfg.get("website", ctx["brand"]["website"]))
    inner = f'''{CSS}
    <div class="scene-backdrop cc-bg"><div class="cc-glow"></div></div>
    <div class="cc-kick">{kick}</div>
    <div class="cc-head">{head}</div>
    <div class="cc-box">
      <div class="cc-lbl">{html.escape(cfg.get("box_label", "Add a comment…"))}</div>
      <div class="cc-input"><div class="cc-av"></div><div class="cc-field">{"".join(chars)}<div class="cc-caret"></div></div>
        <div class="cc-post" style="position:relative">Post<div class="cc-ripple" style="right:-10px;top:-20px"></div></div></div>
    </div>
    <div class="cc-dm"><div class="ic">📘</div><div><b>{html.escape(cfg.get("dm_title", "Free WhatsApp Lead Management Guide"))}</b>
      <span>{html.escape(cfg.get("dm_sub", "Sent to your DMs ✓"))}</span></div></div>
    <div class="cc-brand"><img src="assets/logo-wide.png" alt="SMSPort" /><span>{website}</span></div>'''
    return wrap_scene(sid, st, dur, inner, tweens, enter=cfg.get("enter", "zoom"))
