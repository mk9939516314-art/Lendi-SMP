"use client";
import React, { useEffect, useRef } from "react";

/* Full-bleed wallpaper with smooth pointer / device-tilt parallax and a slow drift. Portrait image on phones, wide image on desktops. */
export default function Wallpaper() {
  const layer = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const el = layer.current; if (!el) return; if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    let tx = 0, ty = 0, x = 0, y = 0, raf = 0, last = performance.now();
    const mv = (e: PointerEvent) => { tx = (e.clientX / innerWidth - .5) * 2; ty = (e.clientY / innerHeight - .5) * 2; };
    const ori = (e: DeviceOrientationEvent) => { if (e.gamma == null || e.beta == null) return; tx = Math.max(-1, Math.min(1, e.gamma / 25)); ty = Math.max(-1, Math.min(1, (e.beta - 45) / 25)); };
    const loop = (now: number) => { raf = requestAnimationFrame(loop); const dt = Math.min(.05, (now - last) / 1000); last = now; if (document.hidden) return;
      x += (tx - x) * Math.min(1, dt * 4); y += (ty - y) * Math.min(1, dt * 4);
      el.style.transform = `translate3d(${(-x * 18).toFixed(2)}px,${(-y * 14).toFixed(2)}px,0) scale(1.08)`; };
    addEventListener("pointermove", mv, { passive: true }); addEventListener("deviceorientation", ori as any, { passive: true }); raf = requestAnimationFrame(loop);
    return () => { cancelAnimationFrame(raf); removeEventListener("pointermove", mv); removeEventListener("deviceorientation", ori as any); };
  }, []);
  return <div className="world" aria-hidden="true"><div className="wp-layer" ref={layer}><div className="wp-drift">
    <picture><source media="(max-width: 900px)" srcSet="/bg/tall.webp" /><img src="/bg/wide.webp" alt="" decoding="async" fetchPriority="high" draggable={false} /></picture></div></div></div>;
}
