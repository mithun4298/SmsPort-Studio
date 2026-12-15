"""Shared helpers for modular reel-engine scene blocks."""
import html
import re

TOKEN_RE = re.compile(r"\[(red|em|accent):([^\]]+)\]|(\S+)")


def kinetic_words(prefix: str, text: str, start_t: float, step_s: float, tweens: list[str]) -> str:
    """Turn '[red:calls miss?]' or '[em:SMSPort]' text into staggered GSAP word spans."""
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


def wrap_scene(sid: str, st: float, dur: float, inner_html: str, tweens: list[str], enter: str = "up", extra_cls: str = "") -> str:
    """Wrap scene body in .clip.scene with clean GSAP enter & exit tweens."""
    end = st + dur
    if enter == "right":
        tweens.append(f'tl.fromTo("#sc-{sid}", {{opacity:0, x:50}}, {{opacity:1, x:0, duration:0.26, ease:"power3.out"}}, {st:.2f});')
    elif enter == "zoom":
        tweens.append(f'tl.fromTo("#sc-{sid}", {{opacity:0, scale:1.05}}, {{opacity:1, scale:1, duration:0.26, ease:"power3.out"}}, {st:.2f});')
    else:
        tweens.append(f'tl.fromTo("#sc-{sid}", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:0.25, ease:"power3.out"}}, {st:.2f});')
    tweens.append(f'tl.to("#sc-{sid}", {{opacity:0, scale:0.97, duration:0.18}}, {end - 0.18:.2f});')

    cls = f"clip scene {extra_cls}".strip()
    return (
        f'\n  <div id="sc-{sid}" class="{cls}" data-start="{st:.2f}" '
        f'data-duration="{dur:.2f}" data-track-index="1">\n{inner_html}\n  </div>'
    )
