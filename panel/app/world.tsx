"use client";
import React, { useMemo } from "react";

// Original pixel-art landscape (own design): parallax hills, trees, pond, cabin, floating islands, birds, a fox. Pure SVG, GPU-friendly animations.
function rng(seed: number) { let s = seed; return () => (s = (s * 1664525 + 1013904223) % 4294967296) / 4294967296; }
const W = 160, H = 90;
export default function World() {
  const sc = useMemo(() => {
    const r = rng(7); const out: React.ReactNode[] = []; let k = 0; const R = (x: number, y: number, w: number, h: number, f: string, c?: string) => out.push(<rect key={k++} x={x} y={y} width={w} height={h} fill={f} className={c} />);
    const ridge = (base: number, amp: number, step: number, fill: string, seed: number) => { const q = rng(seed); let h = base; for (let x = 0; x < W; x += step) { h += Math.round((q() - .5) * amp); h = Math.max(base - amp * 2, Math.min(base + amp * 2, h)); R(x, h, step, H - h, fill); } };
    for (let i = 0; i < 46; i++) R(Math.floor(r() * W) + .3, Math.floor(r() * 40) + .3, .4, .4, i % 5 ? "#fff" : "#bfe", "tw" + (i % 3));
    R(126, 9, 7, 7, "#e9eef2"); R(128, 11, 2, 2, "#cfd6dc"); R(131, 13, 1, 1, "#cfd6dc"); R(125, 8, 9, 9, "rgba(233,238,242,.08)");
    return { stars: out.splice(0), ridge, R, r };
  }, []);
  const layers = useMemo(() => {
    const L: React.ReactNode[][] = [[], [], [], []]; let k = 0;
    const mk = (i: number) => (x: number, y: number, w: number, h: number, f: string, c?: string) => L[i].push(<rect key={k++} x={x} y={y} width={w} height={h} fill={f} className={c} />);
    const q = rng(11);
    const ridge = (i: number, base: number, amp: number, step: number, fill: string) => { const R = mk(i); let h = base; for (let x = 0; x < W; x += step) { h += Math.round((q() - .5) * amp); h = Math.max(base - amp * 2, Math.min(base + amp * 2, h)); R(x, h, step, H - h, fill); } };
    ridge(0, 52, 5, 2, "#10263a"); ridge(1, 60, 4, 2, "#0e3a35");
    // ground
    const G = mk(2); let gh = 70; const tops: number[] = [];
    for (let x = 0; x < W; x++) { if (x % 3 === 0) gh = Math.max(66, Math.min(74, gh + Math.round((q() - .5) * 3))); tops.push(gh); G(x, gh, 1, 2, "#5aa832"); G(x, gh + 2, 1, 1, "#3f8222"); G(x, gh + 3, 1, H - gh, "#6e4a2a"); if (q() > .93) G(x, gh + 4 + Math.floor(q() * 8), 1, 1, "#85603a"); if (q() > .97) G(x, gh + 6 + Math.floor(q() * 8), 1, 1, "#4a3019"); }
    const T = mk(3); const tree = (x: number, big: boolean) => { const y = tops[x] ?? 70; const th = big ? 8 : 5, lw = big ? 9 : 7; T(x, y - th, 2, th, "#5b3d22"); for (let j = 0; j < 3; j++) { const w = lw - j * 2; T(x + 1 - Math.floor(w / 2), y - th - 2 * (j + 1) + 1, w, 2, j % 2 ? "#3f8a2a" : "#2f6b1f"); } T(x + 1 - 1, y - th - 8, 3, 2, "#4a9a30"); };
    const pine = (x: number) => { const y = tops[x] ?? 70; T(x, y - 4, 1, 4, "#5b3d22"); for (let j = 0; j < 5; j++) T(x - (4 - j) + (j ? 0 : 0) - (j ? 0 : -1), y - 5 - j * 2, 1 + (4 - j) * 2 - (j === 0 ? 2 : 0), 2, j % 2 ? "#2a6a3a" : "#1f5530"); };
    [8, 22, 46, 61, 101, 118, 140, 152].forEach((x, i) => (i % 2 ? pine(x) : tree(x, i % 3 === 0)));
    // cabin
    const cx = 80, cy = tops[cx] ?? 70; T(cx, cy - 9, 15, 9, "#8a5a32"); for (let i = 0; i < 9; i += 2) T(cx, cy - 9 + i, 15, 1, "#6e4626"); T(cx - 1, cy - 11, 17, 2, "#5a2f1c"); T(cx + 1, cy - 13, 13, 2, "#6e3a22"); T(cx + 3, cy - 15, 9, 2, "#7d4428"); T(cx + 10, cy - 7, 3, 3, "#ffd36a"); T(cx + 2, cy - 7, 3, 7, "#3a2412"); T(cx + 11, cy - 18, 2, 4, "#555"); 
    return { L, tops };
  }, []);
  return <div className="world" aria-hidden="true">
    <svg viewBox={`0 0 ${W} ${H}`} preserveAspectRatio="xMidYMax slice" shapeRendering="crispEdges">
      <g>{sc.stars}</g>
      <g className="far">{layers.L[0]}</g><g className="mid">{layers.L[1]}</g>
      <g className="isl" style={{ animationDelay: "-3s" }}><rect x="20" y="30" width="14" height="2" fill="#5aa832" /><rect x="21" y="32" width="12" height="3" fill="#6e4a2a" /><rect x="23" y="35" width="8" height="2" fill="#5b3d22" /><rect x="26" y="37" width="3" height="2" fill="#4a3019" /><rect x="24" y="25" width="2" height="5" fill="#5b3d22" /><rect x="22" y="23" width="6" height="3" fill="#3f8a2a" /></g>
      <g className="isl" style={{ animationDelay: "-9s" }}><rect x="104" y="22" width="10" height="2" fill="#5aa832" /><rect x="105" y="24" width="8" height="3" fill="#6e4a2a" /><rect x="107" y="27" width="4" height="2" fill="#4a3019" /><rect x="108" y="19" width="2" height="3" fill="#ffd36a" /></g>
      <g>{layers.L[2]}</g>
      <rect x="40" y="72" width="22" height="3" fill="#2b6cb0" /><rect x="41" y="75" width="20" height="2" fill="#1f4f86" /><rect className="shim" x="45" y="72" width="4" height="1" fill="#8cc8ff" /><rect className="shim s2" x="54" y="73" width="3" height="1" fill="#8cc8ff" />
      <g>{layers.L[3]}</g>
      <g className="fox"><rect x="0" y="-5" width="6" height="3" fill="#e07a2f" /><rect x="5" y="-6" width="3" height="3" fill="#e07a2f" /><rect x="7" y="-7" width="1" height="1" fill="#e07a2f" /><rect x="5" y="-7" width="1" height="1" fill="#e07a2f" /><rect x="8" y="-5" width="1" height="1" fill="#2b1a10" /><rect x="-3" y="-5" width="3" height="2" fill="#e07a2f" /><rect x="-4" y="-5" width="1" height="2" fill="#fff" /><rect x="1" y="-2" width="1" height="2" fill="#7a3d12" /><rect x="4" y="-2" width="1" height="2" fill="#7a3d12" /><rect x="5" y="-4" width="2" height="1" fill="#fff" /></g>
      <g className="bird b1"><rect x="0" y="0" width="3" height="2" fill="#dfe8f0" /><rect className="wing" x="0" y="-2" width="3" height="1" fill="#aab8c6" /><rect x="3" y="0" width="1" height="1" fill="#f0b73e" /></g>
      <g className="bird b2"><rect x="0" y="0" width="3" height="2" fill="#dfe8f0" /><rect className="wing" x="0" y="-2" width="3" height="1" fill="#aab8c6" /><rect x="3" y="0" width="1" height="1" fill="#f0b73e" /></g>
      {[[30, 60], [70, 55], [112, 62], [140, 58], [92, 50], [14, 56]].map(([x, y], i) => <rect key={i} className={"ff f" + (i % 3)} x={x} y={y} width="1" height="1" fill="#ffe27a" />)}
    </svg></div>;
}
