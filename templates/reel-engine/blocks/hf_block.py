"""Scene block: hf_block — embed any installed official HyperFrames block from templates/hf-catalog/."""
import html
import json
import pathlib
import re
import shutil

CATALOG_DIR = pathlib.Path(__file__).resolve().parents[2] / "hf-catalog"


def _ensure_catalog_assets(demo: pathlib.Path, ctx: dict) -> None:
    if ctx.get("_hf_assets_copied"):
        return
    src_assets = CATALOG_DIR / "assets"
    dst_assets = demo / "assets"
    if src_assets.exists():
        for item in src_assets.rglob("*"):
            if item.is_file():
                rel = item.relative_to(src_assets)
                target = dst_assets / rel
                if not target.exists():
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(item, target)
    for top_sub in ("lib", "models"):
        s = CATALOG_DIR / top_sub
        d = demo / top_sub
        if s.exists():
            shutil.copytree(s, d, dirs_exist_ok=True)
    for extra_sub in ("assets", "lib"):
        s = CATALOG_DIR / "compositions" / extra_sub
        d = demo / "compositions" / extra_sub
        if s.exists():
            shutil.copytree(s, d, dirs_exist_ok=True)
    ctx["_hf_assets_copied"] = True


def render(sid: str, cfg: dict, st: float, dur: float, ctx: dict) -> str:
    comp = str(cfg.get("composition", "notification-cascade")).removesuffix(".html")
    flat_html = CATALOG_DIR / "compositions" / f"{comp}.html"
    sub_dir = CATALOG_DIR / "compositions" / comp

    video_dir = pathlib.Path(ctx["video_dir"])
    demo = video_dir / "demo"
    _ensure_catalog_assets(demo, ctx)

    if flat_html.is_file():
        src_html = flat_html
        rel_src = f"compositions/{comp}.html"
        dst_html = demo / rel_src
        dst_html.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_html, dst_html)
    elif sub_dir.is_dir():
        cand = next((p for p in (sub_dir / f"{comp}.html", sub_dir / "index.html") if p.is_file()), None)
        if not cand:
            raise FileNotFoundError(f"No HTML entry inside {sub_dir}")
        src_html = cand
        rel_src = f"compositions/{comp}/{cand.name}"
        shutil.copytree(sub_dir, demo / "compositions" / comp, dirs_exist_ok=True)
    else:
        raise FileNotFoundError(
            f"HyperFrames catalog item '{comp}' not found in {CATALOG_DIR / 'compositions'}. "
            f"Run: npx hyperframes add {comp} --dir=templates/hf-catalog --no-clipboard"
        )

    raw_text = src_html.read_text(encoding="utf-8")
    vars_dict = dict(cfg.get("vars") or {})
    if '"brandLogo"' in raw_text and "brandLogo" not in vars_dict:
        vars_dict["brandLogo"] = "assets/logo-wide.png"

    comp_id = re.sub(r"[^a-zA-Z0-9_-]", "-", f"{comp}-{sid}")
    attr_vars = html.escape(json.dumps(vars_dict, ensure_ascii=False), quote=True) if vars_dict else ""
    vars_part = f' data-variable-values="{attr_vars}"' if attr_vars else ""

    return (
        f'\n  <div id="sc-{sid}" class="clip" data-composition-id="{comp_id}" '
        f'data-composition-src="{rel_src}" data-start="{st:.2f}" '
        f'data-duration="{dur:.2f}" data-width="1080" data-height="1920" '
        f'data-track-index="1"{vars_part}></div>'
    )
