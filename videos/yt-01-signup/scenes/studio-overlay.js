// SMSPort Studio overlay, injected into every page of the recording (real site and scene cards).
// Draws on a layer outside <body>, so the camera (a transform on <body>) never scales it:
//   window.__studio.camera(rect | null, scale, ms)   zoom/pan the page so rect sits at screen centre
//   window.__studio.cursor(x, y, ms) / hideCursor()   fake mouse pointer (headless video has none)
//   window.__studio.ripple(x, y)                       green click ripple (also used where we must NOT click)
//   window.__studio.callout(id, html, {x, y, w, tone, from}) / hide(id)
//   window.__studio.hideToasts()                       hides the site's "new app update" toast
(() => {
  if (window.__studio) return;
  const W = 1920, H = 1080;
  const css = `
  @font-face { font-family: 'Studio Jakarta'; src: url('https://studio.local/fonts/PlusJakartaSans.ttf'); font-weight: 200 800; }
  #studio-layer { position: fixed; inset: 0; z-index: 2147483647; pointer-events: none; font-family: 'Studio Jakarta', 'Segoe UI', sans-serif; }
  #studio-layer * { box-sizing: border-box; }
  #studio-pill { position: absolute; left: 36px; top: 30px; height: 58px; padding: 10px 22px; background: rgba(255,255,255,.96);
    border-radius: 999px; box-shadow: 0 8px 28px rgba(2,6,23,.28); display: flex; align-items: center; }
  #studio-pill img { height: 38px; display: block; }
  #studio-cursor { position: absolute; left: 0; top: 0; width: 34px; height: 42px; opacity: 0; transition-property: transform, opacity;
    transition-timing-function: cubic-bezier(.45,.05,.25,1); filter: drop-shadow(0 3px 6px rgba(0,0,0,.45)); }
  .studio-ripple { position: absolute; width: 90px; height: 90px; margin: -45px 0 0 -45px; border-radius: 50%;
    border: 5px solid #10b981; background: rgba(16,185,129,.28); transform: scale(.2); opacity: 1;
    transition: transform .6s cubic-bezier(.2,.7,.3,1), opacity .6s ease-out; }
  .studio-callout { position: absolute; background: #fff; color: #0f172a; border-radius: 22px; padding: 22px 26px;
    box-shadow: 0 18px 50px rgba(2,6,23,.35); border: 2px solid #d1fae5; font-size: 27px; line-height: 1.35; font-weight: 600;
    opacity: 0; transform: translateY(18px) scale(.97); transition: opacity .45s ease, transform .55s cubic-bezier(.2,.8,.2,1); }
  .studio-callout.show { opacity: 1; transform: none; }
  .studio-callout .k { display: inline-block; font-size: 18px; font-weight: 800; letter-spacing: .08em; text-transform: uppercase;
    color: #059669; background: #e6f9ef; border-radius: 999px; padding: 5px 14px; margin-bottom: 10px; }
  .studio-callout.red { border-color: #fecaca; } .studio-callout.red .k { color: #b91c1c; background: #fee2e2; }
  .studio-callout.amber { border-color: #fde68a; } .studio-callout.amber .k { color: #b45309; background: #fef3c7; }
  .studio-callout em { font-style: normal; color: #059669; } .studio-callout b.r { color: #dc2626; }
  .studio-callout .muted { color: #475569; font-weight: 500; font-size: 23px; }
  `;
  const layer = document.createElement('div');
  layer.id = 'studio-layer';
  layer.innerHTML = `<style>${css}</style>
    <div id="studio-pill"><img src="https://studio.local/assets/logo-wide.png" alt="SMSPort"></div>
    <svg id="studio-cursor" viewBox="0 0 34 42"><path d="M3 2 L3 33 L11 25.5 L16.5 38 L22 35.6 L16.6 23.4 L27.5 23 Z" fill="#fff" stroke="#0f172a" stroke-width="2.4" stroke-linejoin="round"/></svg>`;
  const mount = () => { if (!layer.isConnected) document.documentElement.appendChild(layer); };
  if (document.documentElement) mount();
  document.addEventListener('DOMContentLoaded', mount);
  // The site can pop an "app update" toast at any time: keep it hidden.
  setInterval(() => { try { window.__studio.hideToasts(); } catch {} }, 300);
  const $ = (s) => layer.querySelector(s);

  let cam = { tx: 0, ty: 0, s: 1 };
  let cur = { x: W * 0.62, y: H * 0.7 };
  const callouts = {};

  window.__studio = {
    camera(rect, s = 1, ms = 900) {
      const b = document.body;
      document.documentElement.style.overflow = 'hidden'; // a scaled body must not create scrollbars
      b.style.transformOrigin = '0 0';
      b.style.transition = `transform ${ms}ms cubic-bezier(.45,.05,.25,1)`;
      let tx = 0, ty = 0;
      if (rect && s > 1) {
        // rect is in screen coords under the current camera; convert to page coords.
        const cx = (rect.x + rect.w / 2 - cam.tx) / cam.s, cy = (rect.y + rect.h / 2 - cam.ty) / cam.s;
        tx = Math.min(0, Math.max(W - W * s, W / 2 - s * cx));
        ty = Math.min(0, Math.max(H - H * s, H / 2 - s * cy));
      } else s = 1;
      cam = { tx, ty, s };
      b.style.transform = s === 1 ? 'none' : `translate(${tx}px, ${ty}px) scale(${s})`;
    },
    cursor(x, y, ms = 700) {
      const c = $('#studio-cursor');
      c.style.transitionDuration = '0ms';
      c.style.transform = `translate(${cur.x - 3}px, ${cur.y - 2}px)`;
      void c.offsetWidth;
      c.style.transitionDuration = `${ms}ms, 250ms`;
      c.style.opacity = '1';
      c.style.transform = `translate(${x - 3}px, ${y - 2}px)`;
      cur = { x, y };
    },
    hideCursor() { $('#studio-cursor').style.opacity = '0'; },
    ripple(x, y) {
      const r = document.createElement('div');
      r.className = 'studio-ripple';
      r.style.left = `${x}px`; r.style.top = `${y}px`;
      layer.appendChild(r);
      requestAnimationFrame(() => requestAnimationFrame(() => { r.style.transform = 'scale(1.25)'; r.style.opacity = '0'; }));
      setTimeout(() => r.remove(), 900);
    },
    callout(id, html, { x = 1240, y = 300, w = 560, tone = '' } = {}) {
      let el = callouts[id];
      if (!el) { el = document.createElement('div'); callouts[id] = el; layer.appendChild(el); }
      el.className = `studio-callout ${tone}`;
      Object.assign(el.style, { left: `${x}px`, top: `${y}px`, width: `${w}px` });
      el.innerHTML = html;
      requestAnimationFrame(() => requestAnimationFrame(() => el.classList.add('show')));
    },
    hide(id) { const el = callouts[id]; if (el) el.classList.remove('show'); },
    hideAll() { Object.values(callouts).forEach((el) => el.classList.remove('show')); },
    hideToasts() {
      const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      while (walk.nextNode()) {
        if (/new app update/i.test(walk.currentNode.textContent)) {
          let el = walk.currentNode.parentElement;
          while (el && el !== document.body && getComputedStyle(el).position !== 'fixed') el = el.parentElement;
          (el && el !== document.body ? el : walk.currentNode.parentElement).style.display = 'none';
        }
      }
    },
    pill(show = true) { $('#studio-pill').style.display = show ? '' : 'none'; },
    // Stand-in for a native <select> popup (headless video does not paint it). Same options as the page.
    dropdown(rect, options, { active = -1 } = {}) {
      let dd = $('#studio-dd');
      if (!dd) { dd = document.createElement('div'); dd.id = 'studio-dd'; layer.appendChild(dd); }
      const rowH = Math.max(40, rect.h * 0.95);
      Object.assign(dd.style, { position: 'absolute', left: `${rect.x}px`, top: `${rect.y + rect.h + 6}px`, width: `${rect.w}px`,
        background: '#fff', borderRadius: '14px', boxShadow: '0 18px 50px rgba(2,6,23,.35)', border: '1px solid #cbd5e1', overflow: 'hidden',
        fontFamily: "'Segoe UI', sans-serif", fontSize: `${Math.round(rect.h * 0.4)}px`, color: '#0f172a', opacity: '1' });
      dd.innerHTML = options.map((o, i) => `<div data-i="${i}" style="height:${rowH}px;display:flex;align-items:center;padding:0 ${rect.h * 0.4}px;${i === active ? 'background:#d1fae5;font-weight:600' : ''}">${o}</div>`).join('');
      return [...dd.children].map((el) => { const r = el.getBoundingClientRect(); return { x: r.x, y: r.y, w: r.width, h: r.height }; });
    },
    dropdownClose() { const dd = $('#studio-dd'); if (dd) dd.remove(); },
  };
})();
