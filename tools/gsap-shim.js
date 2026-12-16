// Minimal GSAP-compatible stand-in, ONLY for offline frame checks in this workspace.
// Supports timeline({paused}), set/to/fromTo, seek, duration; props: opacity,x,y,scale,rotation,--vars.
(function () {
  const EASE = {
    none: t => t, linear: t => t,
    "power1.out": t => 1 - (1 - t) ** 2, "power2.out": t => 1 - (1 - t) ** 3, "power3.out": t => 1 - (1 - t) ** 4,
    "power2.in": t => t ** 3, "sine.inOut": t => -(Math.cos(Math.PI * t) - 1) / 2,
    "power3.inOut": t => t < .5 ? 8 * t ** 4 : 1 - (-2 * t + 2) ** 4 / 2,
    "expo.out": t => t === 1 ? 1 : 1 - 2 ** (-10 * t),
  };
  function ease(n) {
    if (!n) return EASE["power1.out"];
    const m = /^back\.out\(([\d.]+)\)$/.exec(n);
    if (m) { const c1 = +m[1], c3 = c1 + 1; return t => 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2; }
    return EASE[n] || EASE["power1.out"];
  }
  const DEF = { opacity: 1, x: 0, y: 0, scale: 1, rotation: 0 };
  const SKIP = new Set(["duration", "ease", "delay"]);
  function els(t) { return typeof t === "string" ? [...document.querySelectorAll(t)] : (t && t.nodeType ? [t] : []); }
  function timeline() {
    const tw = []; let dur = 0;
    const add = (target, from, to, pos, d, e) => {
      for (const el of els(target)) for (const k in to) if (!SKIP.has(k)) {
        tw.push({ el, k, s: pos, d, e: ease(e), from: from && k in from ? from[k] : undefined, to: to[k] });
      }
      dur = Math.max(dur, pos + d);
    };
    const api = {
      set(t, v, p = 0) { add(t, null, v, p, 0); return api; },
      to(t, v, p = 0) { add(t, null, v, p, v.duration ?? .5, v.ease); return api; },
      fromTo(t, f, v, p = 0) { add(t, f, v, p, v.duration ?? .5, v.ease); return api; },
      duration() { return dur; },
      seek(time) {
        const groups = new Map();
        for (const w of tw) { const key = w.el; if (!groups.has(key)) groups.set(key, {}); (groups.get(key)[w.k] ||= []).push(w); }
        for (const [el, props] of groups) {
          const st = {};
          for (const k in props) {
            const list = props[k].slice().sort((a, b) => a.s - b.s);
            let prev = list[0].from ?? DEF[k] ?? 0, val = prev;
            for (const w of list) {
              const f = w.from ?? prev;
              if (time < w.s) { if (w === list[0]) val = f; break; }
              const p = w.d ? Math.min(1, (time - w.s) / w.d) : 1;
              val = f + (w.to - f) * w.e(p); prev = w.to;
              if (p < 1) break;
            }
            st[k] = val;
          }
          for (const k in st) if (k.startsWith("--")) el.style.setProperty(k, st[k]);
          if ("opacity" in st) el.style.opacity = st.opacity;
          if (["x", "y", "scale", "rotation"].some(k => k in st))
            el.style.transform = `translate(${st.x || 0}px,${st.y || 0}px) rotate(${st.rotation || 0}deg) scale(${st.scale ?? 1})`;
        }
        return api;
      },
    };
    return api;
  }
  window.gsap = { timeline };
})();
