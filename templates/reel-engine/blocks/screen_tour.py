"""Scene block: screen_tour — real product screenshots in a browser window, cut together with flash or
slide transitions, a Ken Burns camera per shot, cursor clicks, label chips and toast pop-ups.

cfg:
  title:     optional kinetic headline above the window
  window_h:  window height (default 1100)
  shots: [ {
    img:    path relative to the reel folder (any browser-readable image)
    size:   [w, h] natural pixel size of the image (default [1440, 900])
    url:    URL bar text for this shot
    label:  big chip text shown at the bottom
    weight: share of scene time (default 1)
    from / to: [cx, cy, w] camera, all as fractions of the image (w = visible width fraction)
    click:  [fx, fy, at]  cursor click at image fraction, at = fraction of the shot's time
    toast:  {text, at, color}  pop-up card over the window
    enter:  "flash" | "slide" | "cut"
  } ]
"""
import html
import pathlib
import shutil

from helpers import add_sfx, kinetic_words, wrap_scene

CSS = """
<style>
.st-head { text-align:center; margin-bottom:26px; max-width:940px; }
.st-head .h-line { font-size:64px; font-weight:900; letter-spacing:-0.03em; line-height:1.1; }
.st-win { width:960px; background:#fff; border-radius:40px; box-shadow:0 40px 90px rgba(15,23,42,.32); overflow:hidden; position:relative; }
.st-bar { height:92px; background:#f1f5f9; display:flex; align-items:center; gap:18px; padding:0 26px; border-bottom:2px solid #e2e8f0; position:relative; z-index:3; }
.st-dots { display:flex; gap:10px; }
.st-dots i { width:18px; height:18px; border-radius:50%; display:block; }
.st-url { flex:1; height:58px; border-radius:99px; background:#fff; border:2px solid #e2e8f0; position:relative; overflow:hidden; }
.st-url span { position:absolute; left:24px; top:0; line-height:54px; font-size:30px; font-weight:700; color:#0f172a; white-space:nowrap; opacity:0; }
.st-url span b { color:#059669; font-weight:700; }
.st-view { position:relative; overflow:hidden; background:#f8fafc; }
.st-shot { position:absolute; left:0; top:0; opacity:0; }
.st-shot img { position:absolute; left:0; top:0; display:block; }
.st-cursor { position:absolute; width:44px; height:60px; z-index:6; left:0; top:0; opacity:0; }
.st-cursor svg { width:100%; height:100%; filter:drop-shadow(0 3px 4px rgba(0,0,0,.4)); }
.st-ripple { position:absolute; width:90px; height:90px; margin:-45px 0 0 -45px; border-radius:50%; border:6px solid #10b981; z-index:5; opacity:0; }
.st-flash { position:absolute; inset:0; background:#fff; z-index:7; opacity:0; }
.st-chip { position:absolute; left:0; right:0; text-align:center; z-index:8; opacity:0; }
.st-chip span { display:inline-block; background:#0f172a; color:#fff; font-size:46px; font-weight:900; padding:20px 42px; border-radius:99px;
  box-shadow:0 18px 44px rgba(15,23,42,.4); letter-spacing:-0.01em; }
.st-chip span em { font-style:normal; color:#34d399; }
.st-toast { position:absolute; left:50%; width:720px; margin-left:-360px; z-index:9; opacity:0; background:#fff; border-radius:30px; padding:24px 30px;
  display:flex; align-items:center; gap:22px; box-shadow:0 26px 60px rgba(15,23,42,.35); border:3px solid #6ee7b7; }
.st-toast .ic { width:76px; height:76px; border-radius:22px; background:#059669; color:#fff; font-size:42px; font-weight:900; display:flex; align-items:center; justify-content:center; flex-shrink:0; }
.st-toast b { font-size:34px; color:#064e3b; display:block; }
.st-toast small { font-size:24px; color:#047857; font-weight:700; display:block; margin-top:4px; }
</style>
"""

CURSOR_SVG = ('<svg viewBox="0 0 22 30"><path d="M1 1 L1 25 L7 19 L11.5 29 L15.5 27.2 L11 17.5 L19.5 17.5 Z" '
              'fill="#fff" stroke="#0f172a" stroke-width="2" stroke-linejoin="round"/></svg>')


def _copy_asset(ctx: dict, rel: str) -> str:
    vd = pathlib.Path(ctx["video_dir"])
    src = vd / rel
    dst = vd / "demo" / "assets" / "media" / src.name
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.exists():
        shutil.copy(src, dst)
    return f"assets/media/{src.name}"


def _fmt_label(text: str) -> str:
    # "[em:AI] Bot Builder" -> green accent
    out = html.escape(text)
    while "[em:" in out:
        a = out.index("[em:")
        b = out.index("]", a)
        out = out[:a] + f"<em>{out[a + 4:b]}</em>" + out[b + 1:]
    return out


def render(sid: str, cfg: dict, st: float, dur: float, ctx: dict) -> str:
    tweens = ctx["tweens"]
    win_w = 960
    view_h = int(cfg.get("window_h", 1100)) - 92
    shots = cfg["shots"]
    total_w = sum(float(s.get("weight", 1)) for s in shots)
    t = st + 0.12
    span = dur - 0.3
    html_shots, urls, chips, toasts, ripples = [], [], [], [], []

    tweens.append(f'tl.fromTo("#sc-{sid} .st-win", {{opacity:0, y:70, scale:0.95}}, {{opacity:1, y:0, scale:1, duration:0.38, ease:"power3.out"}}, {st:.2f});')
    tweens.append(f'tl.set("#sc-{sid} .st-cursor", {{x:{win_w * 0.7:.0f}, y:{view_h * 0.8:.0f}}}, {st:.2f});')
    cursor_on = False

    for i, s in enumerate(shots):
        sd = span * float(s.get("weight", 1)) / total_w
        t0, t1 = t, t + sd
        iw, ih = s.get("size", [1440, 900])
        src = _copy_asset(ctx, s["img"])

        def cam(c):
            cx, cy, w = c
            sc = win_w / (w * iw)
            x = win_w / 2 - cx * iw * sc
            y = view_h / 2 - cy * ih * sc
            x = min(0.0, max(win_w - iw * sc, x))
            y = min(0.0, max(view_h - ih * sc, y))
            return round(x, 1), round(y, 1), round(sc, 4)

        a = cam(s.get("from", [0.5, 0.5, 1.0]))
        b = cam(s.get("to", s.get("from", [0.5, 0.5, 0.9])))
        patches = "".join(
            f'<div style="position:absolute;left:{pt["x"] * iw:.0f}px;top:{pt["y"] * ih:.0f}px;width:{pt["w"] * iw:.0f}px;height:{pt["h"] * ih:.0f}px;'
            f'background:{pt.get("bg", "#fff")};color:{pt.get("color", "#0f172a")};font-size:{pt.get("size", 20)}px;font-weight:{pt.get("weight", 500)};'
            f'display:flex;align-items:center;white-space:nowrap;font-family:Inter,Arial,sans-serif">{html.escape(pt.get("text", ""))}</div>'
            for pt in s.get("patches", [])
        )
        html_shots.append(f'<div class="st-shot sts{i}" style="width:{win_w}px;height:{view_h}px"><div class="st-img" style="position:absolute;left:0;top:0;width:{iw}px;height:{ih}px;transform-origin:0 0"><img src="{src}" style="width:{iw}px;height:{ih}px" />{patches}</div></div>')
        tweens.append(f'tl.fromTo("#sc-{sid} .sts{i} .st-img", {{x:{a[0]}, y:{a[1]}, scale:{a[2]}}}, {{x:{b[0]}, y:{b[1]}, scale:{b[2]}, duration:{sd:.2f}, ease:"power2.inOut"}}, {t0:.2f});')

        enter = s.get("enter", "flash" if i else "cut")
        if enter == "slide":
            tweens.append(f'tl.fromTo("#sc-{sid} .sts{i}", {{opacity:1, x:{win_w}}}, {{opacity:1, x:0, duration:0.32, ease:"power3.out", immediateRender:false}}, {t0 - 0.05:.2f});')
            add_sfx(ctx, "swoosh_in", t0 - 0.05, vol=0.4)
        else:
            tweens.append(f'tl.fromTo("#sc-{sid} .sts{i}", {{opacity:0}}, {{opacity:1, duration:0.05}}, {t0:.2f});')
            if enter == "flash":
                tweens.append(f'tl.fromTo("#sc-{sid} .st-flash", {{opacity:0.9}}, {{opacity:0, duration:0.22, immediateRender:false}}, {t0:.2f});')
                add_sfx(ctx, "swoosh_out", t0, vol=0.38)
        if i < len(shots) - 1:
            tweens.append(f'tl.to("#sc-{sid} .sts{i}", {{opacity:0, duration:0.05}}, {t1 + 0.25:.2f});')

        # URL text per shot
        url = s.get("url")
        if url:
            urls.append(f'<span class="stu{i}">🔒 {html.escape(url).replace("smsport.in", "<b>smsport.in</b>", 1)}</span>')
            tweens.append(f'tl.fromTo("#sc-{sid} .stu{i}", {{opacity:0}}, {{opacity:1, duration:0.05}}, {t0:.2f});')
            if i < len(shots) - 1:
                tweens.append(f'tl.to("#sc-{sid} .stu{i}", {{opacity:0, duration:0.05}}, {t1:.2f});')

        if s.get("label"):
            chips.append(f'<div class="st-chip stc{i}" style="top:{view_h - 140}px"><span>{_fmt_label(s["label"])}</span></div>')
            tweens.append(f'tl.fromTo("#sc-{sid} .stc{i}", {{opacity:0, y:30, scale:0.88}}, {{opacity:1, y:0, scale:1, duration:0.24, ease:"back.out(1.8)"}}, {t0 + 0.08:.2f});')
            if i < len(shots) - 1:
                tweens.append(f'tl.to("#sc-{sid} .stc{i}", {{opacity:0, duration:0.1}}, {t1:.2f});')
            add_sfx(ctx, "pop", t0 + 0.08, vol=0.4)

        if s.get("click"):
            fx, fy, at = s["click"]
            tc = t0 + sd * float(at)
            # where is that image point on screen at click time? interpolate camera linearly (close enough)
            k = (tc - t0) / sd
            x = a[0] + (b[0] - a[0]) * k
            y = a[1] + (b[1] - a[1]) * k
            sc = a[2] + (b[2] - a[2]) * k
            px, py = x + fx * iw * sc, y + fy * ih * sc
            if not cursor_on:
                tweens.append(f'tl.to("#sc-{sid} .st-cursor", {{opacity:1, duration:0.15}}, {t0:.2f});')
                cursor_on = True
            tweens.append(f'tl.to("#sc-{sid} .st-cursor", {{x:{px:.0f}, y:{py:.0f}, duration:0.45, ease:"power2.inOut"}}, {max(t0, tc - 0.5):.2f});')
            tweens.append(f'tl.to("#sc-{sid} .st-cursor", {{scale:0.82, duration:0.07, yoyo:true, repeat:1}}, {tc:.2f});')
            ripples.append(f'<div class="st-ripple str{i}" style="left:{px:.0f}px;top:{py:.0f}px"></div>')
            tweens.append(f'tl.fromTo("#sc-{sid} .str{i}", {{opacity:0.95, scale:0.3}}, {{opacity:0, scale:1.7, duration:0.45, immediateRender:false}}, {tc:.2f});')
            add_sfx(ctx, "click", tc, vol=0.55)

        if not s.get("click") and cursor_on:
            tweens.append(f'tl.to("#sc-{sid} .st-cursor", {{opacity:0, duration:0.1}}, {t0:.2f});')
            cursor_on = False

        if s.get("toast"):
            to = s["toast"]
            tt = t0 + sd * float(to.get("at", 0.5))
            toasts.append(
                f'<div class="st-toast stt{i}" style="top:{int(to.get("y", view_h * 0.38))}px"><div class="ic">{html.escape(to.get("icon", "✓"))}</div>'
                f'<div><b>{html.escape(to["text"])}</b><small>{html.escape(to.get("sub", ""))}</small></div></div>'
            )
            tweens.append(f'tl.fromTo("#sc-{sid} .stt{i}", {{opacity:0, y:40, scale:0.9}}, {{opacity:1, y:0, scale:1, duration:0.3, ease:"back.out(1.7)"}}, {tt:.2f});')
            tweens.append(f'tl.to("#sc-{sid} .stt{i}", {{opacity:0, y:-20, duration:0.15}}, {t1 - 0.05:.2f});')
            add_sfx(ctx, to.get("sfx", "confirm"), tt, vol=0.5)
        t = t1

    head = ""
    if cfg.get("title"):
        head = f'<div class="st-head"><div class="h-line">{kinetic_words(f"{sid}h", cfg["title"], st + 0.05, 0.12, tweens)}</div></div>'

    inner = f'''{CSS}
    {head}
    <div class="st-win" style="height:{view_h + 92}px">
      <div class="st-bar"><div class="st-dots"><i style="background:#ef4444"></i><i style="background:#f59e0b"></i><i style="background:#10b981"></i></div>
        <div class="st-url">{"".join(urls)}</div></div>
      <div class="st-view" style="height:{view_h}px">
        {"".join(html_shots)}
        {"".join(ripples)}
        <div class="st-cursor">{CURSOR_SVG}</div>
        {"".join(chips)}
        {"".join(toasts)}
        <div class="st-flash"></div>
      </div>
    </div>'''
    return wrap_scene(sid, st, dur, inner, tweens, enter=cfg.get("enter", "up"))
