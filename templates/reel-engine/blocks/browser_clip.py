"""Scene block: browser_clip — real screen-recorded footage in a browser window, with a camera that
zooms/pans to each field, a cursor with click ripples, and caption chips.

Footage comes from a capture script (e.g. videos/signup-reel/capture/capture.mjs) that writes an
mp4 plus a JSON of viewport size, event times and element boxes (CSS px of the recorded viewport).

cfg:
  video:        path (relative to the reel folder) of the mp4
  capture:      path of the capture JSON
  from_event / to_event: event names bounding the footage segment (or media_start / media_end seconds)
  url:          text shown in the URL bar (typed in if type_url is true)
  title:        optional kinetic headline above the window
  window_h:     window height in px (default 1180)
  zoom:         base zoom on top of fit-to-width (default 1.0)
  focus:        list of {event, zoom, chip, click(bool)} camera stops keyed on capture events
  chips_y:      y of the caption chip inside the window
"""
import html
import json
import pathlib
import shutil

from helpers import add_sfx, kinetic_words, wrap_scene

CSS = """
<style>
.bc-head { text-align:center; margin-bottom:26px; max-width:940px; }
.bc-head .h-line { font-size:66px; font-weight:900; letter-spacing:-0.03em; line-height:1.1; }
.bc-win { width:960px; background:#0f172a; border-radius:40px; padding:0; box-shadow:0 40px 90px rgba(15,23,42,.35); overflow:hidden; position:relative; }
.bc-bar { height:92px; background:#f1f5f9; display:flex; align-items:center; gap:18px; padding:0 26px; border-bottom:2px solid #e2e8f0; }
.bc-dots { display:flex; gap:10px; }
.bc-dots i { width:18px; height:18px; border-radius:50%; display:block; }
.bc-url { flex:1; height:58px; border-radius:99px; background:#fff; border:2px solid #e2e8f0; display:flex; align-items:center; gap:12px; padding:0 24px;
  font-size:30px; font-weight:700; color:#0f172a; overflow:hidden; white-space:nowrap; }
.bc-url .lock { color:#059669; font-size:26px; }
.bc-url .ch { display:inline-block; }
.bc-view { position:relative; overflow:hidden; background:#0b1220; }
.bc-cam { position:absolute; left:0; top:0; transform-origin:0 0; }
.bc-cam video { display:block; }
.bc-cursor { position:absolute; width:22px; height:30px; left:0; top:0; z-index:6; }
.bc-cursor svg { width:100%; height:100%; filter:drop-shadow(0 2px 3px rgba(0,0,0,.45)); }
.bc-ripple { position:absolute; width:44px; height:44px; margin:-22px 0 0 -22px; border-radius:50%; border:4px solid #10b981; z-index:5; opacity:0; }
.bc-hl { position:absolute; border:3px solid #10b981; border-radius:12px; box-shadow:0 0 0 6px rgba(16,185,129,.25); z-index:4; opacity:0; }
.bc-chip { position:absolute; left:50%; margin-left:-300px; width:600px; text-align:center; z-index:8; opacity:0; }
.bc-chip span { display:inline-block; background:#059669; color:#fff; font-size:40px; font-weight:800; padding:16px 34px; border-radius:99px;
  box-shadow:0 16px 40px rgba(5,150,105,.45); }
</style>
"""

CURSOR_SVG = ('<svg viewBox="0 0 22 30"><path d="M1 1 L1 25 L7 19 L11.5 29 L15.5 27.2 L11 17.5 L19.5 17.5 Z" '
              'fill="#fff" stroke="#0f172a" stroke-width="2" stroke-linejoin="round"/></svg>')


def _copy_asset(ctx: dict, rel: str) -> str:
    vd = pathlib.Path(ctx["video_dir"])
    src = vd / rel
    dst = vd / "demo" / "assets" / "media" / src.name
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.exists() and (not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime):
        shutil.copy(src, dst)
    return f"assets/media/{src.name}"


def render(sid: str, cfg: dict, st: float, dur: float, ctx: dict) -> str:
    tweens = ctx["tweens"]
    vd = pathlib.Path(ctx["video_dir"])
    cap = json.loads((vd / cfg["capture"]).read_text(encoding="utf-8"))
    ev = {e["name"]: e for e in cap["events"]}
    VW, VH = cap["viewport"]["w"], cap["viewport"]["h"]

    m0 = float(cfg.get("media_start", ev[cfg["from_event"]]["t"] if "from_event" in cfg else 0.0))
    m0 = max(0.0, m0 + float(cfg.get("start_offset", 0)))
    m1 = float(cfg.get("media_end", ev[cfg["to_event"]]["t"] if "to_event" in cfg else cap["duration"]))
    m1 = min(cap["duration"], m1 + float(cfg.get("end_offset", 0)))
    lead = float(cfg.get("lead_in", 0.0))   # scene time before footage starts playing
    play = max(0.5, dur - lead - 0.12)
    rate = max(0.6, min(2.2, (m1 - m0) / play))
    seg_scene = (m1 - m0) / rate
    t_vid = st + lead

    def at(media_t: float) -> float:  # media time -> timeline time
        return t_vid + (media_t - m0) / rate

    win_w = 960
    view_h = int(cfg.get("window_h", 1180)) - 92
    s0 = win_w / VW * float(cfg.get("zoom", 1.0))
    vid_w, vid_h = VW, VH  # video element laid out in CSS px of the recording; camera scales it

    def cam(cx: float, cy: float, z: float) -> tuple[float, float, float]:
        sc = s0 * z
        x = win_w / 2 - cx * sc
        y = view_h / 2 - cy * sc
        # clamp so we never show beyond the recording edges
        x = min(0.0, max(win_w - VW * sc, x))
        y = min(0.0, max(view_h - VH * sc, y))
        return round(x, 1), round(y, 1), round(sc, 4)

    start_cy = float(cfg.get("start_cy", view_h / 2 / s0))
    x0, y0, sc0 = cam(VW / 2, start_cy, 1.0)
    tweens.append(f'tl.set("#sc-{sid} .bc-cam", {{x:{x0}, y:{y0}, scale:{sc0}}}, {st:.2f});')

    overlay = []
    cx_last, cy_last = VW * 0.55, start_cy
    tweens.append(f'tl.set("#sc-{sid} .bc-cursor", {{x:{cx_last:.1f}, y:{cy_last:.1f}, opacity:0}}, {st:.2f});')
    cursor_shown = False
    for i, f in enumerate(cfg.get("focus", [])):
        e = ev.get(f["event"])
        if not e:
            continue
        b = e.get("box") or (cap.get("boxes", {}).get(f.get("box_key", "")))
        t_ev = at(e["t"])
        if t_ev < st or t_ev > st + dur:
            continue
        z = float(f.get("zoom", 1.0))
        if b:
            bx, by = b["x"] + b["w"] / 2, b["y"] + b["h"] / 2
        else:
            bx, by = VW / 2, float(f.get("cy", start_cy))
        x, y, sc = cam(bx, by + float(f.get("dy", 0)), z)
        t_cam = max(st + 0.05, t_ev - 0.45)
        tweens.append(f'tl.to("#sc-{sid} .bc-cam", {{x:{x}, y:{y}, scale:{sc}, duration:0.45, ease:"power3.inOut"}}, {t_cam:.2f});')
        if b and f.get("click", True):
            px, py = b["x"] + min(b["w"] * 0.3, 60), b["y"] + b["h"] / 2
            if not cursor_shown:
                tweens.append(f'tl.to("#sc-{sid} .bc-cursor", {{opacity:1, duration:0.15}}, {t_cam:.2f});')
                cursor_shown = True
            tweens.append(f'tl.to("#sc-{sid} .bc-cursor", {{x:{px:.1f}, y:{py:.1f}, duration:0.4, ease:"power2.inOut"}}, {t_ev - 0.4:.2f});')
            if f.get("press", True):
                overlay.append(f'<div class="bc-ripple bcr{i}" style="left:{px:.1f}px;top:{py:.1f}px"></div>')
                tweens.append(f'tl.fromTo("#sc-{sid} .bcr{i}", {{opacity:0.95, scale:0.3}}, {{opacity:0, scale:1.6, duration:0.45, immediateRender:false}}, {t_ev:.2f});')
                tweens.append(f'tl.to("#sc-{sid} .bc-cursor", {{scale:0.82, duration:0.07, yoyo:true, repeat:1}}, {t_ev:.2f});')
                add_sfx(ctx, f.get("sfx", "click"), t_ev, vol=0.5)
            if f.get("highlight"):
                overlay.append(f'<div class="bc-hl bch{i}" style="left:{b["x"] - 4:.1f}px;top:{b["y"] - 4:.1f}px;width:{b["w"] + 8:.1f}px;height:{b["h"] + 8:.1f}px"></div>')
                tweens.append(f'tl.fromTo("#sc-{sid} .bch{i}", {{opacity:0}}, {{opacity:1, duration:0.2}}, {t_ev:.2f});')
                nxt = cfg["focus"][i + 1]["event"] if i + 1 < len(cfg["focus"]) else None
                t_off = at(ev[nxt]["t"]) - 0.1 if nxt and nxt in ev else st + dur - 0.3
                tweens.append(f'tl.to("#sc-{sid} .bch{i}", {{opacity:0, duration:0.15}}, {t_off:.2f});')
        if f.get("chip"):
            t_chip = t_ev + 0.05 - float(f.get("chip_lead", 0))
            tweens.append(f'tl.fromTo("#sc-{sid} .bcc{i}", {{opacity:0, y:24, scale:0.9}}, {{opacity:1, y:0, scale:1, duration:0.25, ease:"back.out(1.8)"}}, {t_chip:.2f});')
            nxt_t = st + dur - 0.25
            for g in cfg["focus"][i + 1:]:
                if g.get("chip") and g["event"] in ev:
                    nxt_t = at(ev[g["event"]]["t"]) - 0.2
                    break
            tweens.append(f'tl.to("#sc-{sid} .bcc{i}", {{opacity:0, y:-16, duration:0.18}}, {nxt_t:.2f});')
        if f.get("pop_sfx"):
            add_sfx(ctx, f["pop_sfx"], t_ev, vol=0.4)

    # optional typing sfx during typing ranges
    for rng in cfg.get("typing", []):
        a, b2 = ev.get(rng[0]), ev.get(rng[1])
        if a and b2:
            t = at(a["t"]) + 0.15
            while t < at(b2["t"]):
                add_sfx(ctx, "tick", t, vol=0.18)
                t += 0.16

    chips = "".join(
        f'<div class="bc-chip bcc{i}" style="top:{int(cfg.get("chips_y", view_h - 150))}px"><span>{html.escape(f["chip"])}</span></div>'
        for i, f in enumerate(cfg.get("focus", [])) if f.get("chip")
    )

    # URL bar
    url = cfg.get("url", "smsport.in")
    if cfg.get("type_url"):
        t_u = st + 0.15
        url_html = ""
        for k, ch in enumerate(url):
            url_html += f'<span class="ch bcu{k}">{html.escape(ch)}</span>'
            tweens.append(f'tl.fromTo("#sc-{sid} .bcu{k}", {{opacity:0}}, {{opacity:1, duration:0.01}}, {t_u + k * 0.045:.2f});')
            if k % 2 == 0:
                add_sfx(ctx, "tick", t_u + k * 0.045, vol=0.22)
    else:
        url_html = html.escape(url)

    src = _copy_asset(ctx, cfg["video"])
    head = ""
    if cfg.get("title"):
        head = f'<div class="bc-head"><div class="h-line">{kinetic_words(f"{sid}h", cfg["title"], st + 0.05, 0.12, tweens)}</div></div>'

    tweens.append(f'tl.fromTo("#sc-{sid} .bc-win", {{opacity:0, y:70, scale:0.95}}, {{opacity:1, y:0, scale:1, duration:0.4, ease:"power3.out"}}, {st:.2f});')
    if cfg.get("whoosh", True):
        add_sfx(ctx, "swoosh_in", st, vol=0.45)

    inner = f'''{CSS}
    {head}
    <div class="bc-win" style="height:{view_h + 92}px">
      <div class="bc-bar"><div class="bc-dots"><i style="background:#ef4444"></i><i style="background:#f59e0b"></i><i style="background:#10b981"></i></div>
        <div class="bc-url"><span class="lock">🔒</span><span>{url_html}</span></div></div>
      <div class="bc-view" style="height:{view_h}px">
        <div class="bc-cam" style="width:{vid_w}px;height:{vid_h}px">
          {f'<img src="{_copy_asset(ctx, cfg["hold_img"])}" style="position:absolute;left:0;top:0;width:{vid_w}px;height:{vid_h}px" />' if cfg.get("hold_img") else ""}
          <video id="vid-{sid}" src="{src}" muted playsinline style="position:relative;width:{vid_w}px;height:{vid_h}px"
            data-start="{t_vid:.2f}" data-duration="{seg_scene:.2f}" data-media-start="{m0:.2f}" data-playback-start="{m0:.2f}"
            data-playback-rate="{rate:.3f}" data-track-index="3"></video>
          {"".join(overlay)}
          <div class="bc-cursor">{CURSOR_SVG}</div>
        </div>
        {chips}
      </div>
    </div>'''
    return wrap_scene(sid, st, dur, inner, tweens, enter=cfg.get("enter", "up"))
