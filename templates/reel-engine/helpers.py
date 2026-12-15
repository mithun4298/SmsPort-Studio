"""Shared helpers for modular reel-engine scene blocks."""
import html
import re

TOKEN_RE = re.compile(r"\[(red|em|accent|it):([^\]]+)\]|(\S+)")


def kinetic_words(prefix: str, text: str, start_t: float, step_s: float, tweens: list[str]) -> str:
    """Turn '[red:...]', '[em:...]', or '[it:...]' text into staggered GSAP word spans."""
    spans = []
    idx = 0
    for m in TOKEN_RE.finditer(text):
        cls_tag, inner, plain = m.groups()
        if cls_tag:
            wcls = "em" if cls_tag == "accent" else cls_tag
            for sub in inner.split():
                wid = f"{prefix}-w{idx}"
                spans.append(f'<span id="{wid}" class="kw {wcls}">{html.escape(sub)}</span>')
                wt = start_t + idx * step_s
                tweens.append(
                    f'tl.fromTo("#{wid}", {{opacity:0, y:16, scale:0.94}}, '
                    f'{{opacity:1, y:0, scale:1, duration:0.24, ease:"power3.out"}}, {wt:.2f});'
                )
                idx += 1
        elif plain:
            wid = f"{prefix}-w{idx}"
            spans.append(f'<span id="{wid}" class="kw">{html.escape(plain)}</span>')
            wt = start_t + idx * step_s
            tweens.append(
                f'tl.fromTo("#{wid}", {{opacity:0, y:16, scale:0.94}}, '
                f'{{opacity:1, y:0, scale:1, duration:0.24, ease:"power3.out"}}, {wt:.2f});'
            )
            idx += 1
    return " ".join(spans)


def add_sfx(ctx: dict, name: str, when: float, vol: float = 0.45) -> None:
    """Schedule a UI SFX clip using its exact duration from brand/audio/manifest.json."""
    dur = ctx["sfx_durations"].get(name, 0.25)
    ctx["sfx_seq"] += 1
    idx = ctx["sfx_seq"]
    ctx["audio"].append(
        f'<audio id="sfx-{idx}" src="assets/sfx/{name}.mp3" '
        f'data-start="{when:.2f}" data-duration="{dur:.2f}" '
        f'data-volume="{vol}" data-track-index="4"></audio>'
    )


def apply_mood(scene_html: str, sid: str, mood: str, st: float, dur: float, tweens: list[str]) -> str:
    """Attach optional full-screen dark/night/sunburst mood backdrop cleanly to any rendered scene."""
    if mood not in ("night", "sunburst", "dark"):
        return scene_html
    scene_html = scene_html.replace('class="clip scene', f'class="clip scene mood-{mood}', 1)
    backdrop = '<div class="scene-backdrop">'
    if mood == "night":
        stars_pos = ((190, 260, 18), (690, 210, 22), (330, 480, 16), (140, 620, 14), (880, 710, 16))
        stars_svg = []
        for idx, (sx, sy, sz) in enumerate(stars_pos, start=1):
            stars_svg.append(
                f'<svg id="ns-{sid}-{idx}" class="night-star" style="left:{sx}px;top:{sy}px;width:{sz}px;height:{sz}px;" viewBox="0 0 24 24">'
                f'<path d="M12 0 L14.5 9.5 L24 12 L14.5 14.5 L12 24 L9.5 14.5 L0 12 L9.5 9.5 Z" fill="#c7d2fe"/></svg>'
            )
            tweens.append(f'tl.fromTo("#ns-{sid}-{idx}", {{opacity:0.35, scale:0.7}}, {{opacity:1, scale:1.15, duration:{max(0.4, dur * 0.45):.2f}, ease:"sine.inOut"}}, {st + idx * 0.15:.2f});')
        backdrop += (
            '<div class="night-moon">'
            '<svg viewBox="0 0 120 120" width="120" height="120">'
            '<path d="M78 14 A46 46 0 1 0 106 82 A36 36 0 1 1 78 14 Z" fill="#c7d2fe"/>'
            '</svg></div>'
            + "".join(stars_svg)
        )
        tweens.append(f'tl.fromTo("#sc-{sid} .night-moon", {{opacity:0, scale:0.6, rotation:-18}}, {{opacity:0.95, scale:1, rotation:0, duration:0.5, ease:"back.out(1.6)"}}, {st + 0.1:.2f});')
    elif mood == "sunburst":
        backdrop += '<div class="sunburst-rays"></div>'
        tweens.append(f'tl.fromTo("#sc-{sid} .sunburst-rays", {{opacity:0, scale:0.94, rotation:0}}, {{opacity:1, scale:1.08, rotation:14, duration:{max(0.5, dur - 0.1):.2f}, ease:"none"}}, {st:.2f});')
    backdrop += "</div>\n"
    return scene_html.replace('data-track-index="1">\n', f'data-track-index="1">\n{backdrop}', 1)


def wrap_scene(sid: str, st: float, dur: float, inner_html: str, tweens: list[str], enter: str = "up", extra_cls: str = "") -> str:
    """Wrap scene body in .clip.scene with varied GSAP enter & exit transitions."""
    end = st + dur
    if enter == "right":
        tweens.append(f'tl.fromTo("#sc-{sid}", {{opacity:0, x:90}}, {{opacity:1, x:0, duration:0.32, ease:"power3.out"}}, {st:.2f});')
    elif enter == "left":
        tweens.append(f'tl.fromTo("#sc-{sid}", {{opacity:0, x:-90}}, {{opacity:1, x:0, duration:0.32, ease:"power3.out"}}, {st:.2f});')
    elif enter == "drop":
        tweens.append(f'tl.fromTo("#sc-{sid}", {{opacity:0, y:-70, scale:1.04}}, {{opacity:1, y:0, scale:1, duration:0.34, ease:"back.out(1.3)"}}, {st:.2f});')
    elif enter == "cut":
        tweens.append(f'tl.fromTo("#sc-{sid}", {{opacity:0}}, {{opacity:1, duration:0.01}}, {st:.2f});')
    elif enter == "zoom":
        tweens.append(f'tl.fromTo("#sc-{sid}", {{opacity:0, scale:1.10}}, {{opacity:1, scale:1, duration:0.30, ease:"power3.out"}}, {st:.2f});')
    else:
        tweens.append(f'tl.fromTo("#sc-{sid}", {{opacity:0, y:56}}, {{opacity:1, y:0, duration:0.30, ease:"power3.out"}}, {st:.2f});')
    tweens.append(f'tl.to("#sc-{sid}", {{opacity:0, scale:0.96, duration:0.18}}, {end - 0.18:.2f});')

    cls = f"clip scene {extra_cls}".strip()
    return (
        f'\n  <div id="sc-{sid}" class="{cls}" data-start="{st:.2f}" '
        f'data-duration="{dur:.2f}" data-track-index="1">\n{inner_html}\n  </div>'
    )
