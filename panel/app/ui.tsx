"use client";
import React, { useEffect, useRef, useState } from "react";
type A = any;

const P: Record<string, string> = {
  overview: "M3 3h7v7H3z M14 3h7v7h-7z M14 14h7v7h-7z M3 14h7v7H3z",
  console: "M3 5h18v14H3z M7 10l3 2-3 2 M12 15h5",
  files: "M3 6h7l2 2h9v11H3z",
  players: "M8 4h8v8H8z M4 20v-3h16v3",
  plugins: "M4 8l8-4 8 4v8l-8 4-8-4z M4 8l8 4 8-4 M12 12v8",
  mods: "M7 7h10v10H7z M10 10h4v4h-4z M9 3v4 M15 3v4 M9 17v4 M15 17v4 M3 9h4 M3 15h4 M17 9h4 M17 15h4",
  modpacks: "M12 3l9 5-9 5-9-5z M3 12l9 5 9-5 M3 16l9 5 9-5",
  worlds: "M12 3a9 9 0 100 18 9 9 0 000-18z M3 12h18 M12 3c3 3 3 15 0 18 M12 3c-3 3-3 15 0 18",
  properties: "M4 7h9 M17 7h3 M4 17h3 M11 17h9 M15 4v6 M9 14v6",
  startup: "M5 4h14v16H5z M10 8l6 4-6 4z",
  backups: "M3 4h18v4H3z M5 8v12h14V8 M10 12h4",
  settings: "M12 9a3 3 0 100 6 3 3 0 000-6z M12 2v3 M12 19v3 M2 12h3 M19 12h3 M5 5l2 2 M17 17l2 2 M5 19l2-2 M17 7l2-2",
  play: "M7 5l12 7-12 7z", stop: "M6 6h12v12H6z", restart: "M20 12a8 8 0 11-3-6.2 M20 4v5h-5", kill: "M6 6l12 12 M18 6L6 18",
  trash: "M4 7h16 M9 7V4h6v3 M6 7l1 13h10l1-13", edit: "M4 20h4L19 9l-4-4L4 16z", download: "M12 4v11 M7 11l5 5 5-5 M4 20h16", upload: "M12 16V5 M7 9l5-5 5 5 M4 20h16",
  search: "M11 4a7 7 0 100 14 7 7 0 000-14z M20 20l-4-4", refresh: "M20 12a8 8 0 11-3-6.2 M20 4v5h-5", lock: "M6 11h12v9H6z M8 11V8a4 4 0 018 0v3",
  file: "M6 3h8l4 4v14H6z M14 3v4h4", folder: "M3 6h7l2 2h9v11H3z", zip: "M6 3h12v18H6z M12 3v4 M12 9v2 M12 13v2", plus: "M12 5v14 M5 12h14",
  link: "M10 14a4 4 0 005.6 0l3-3a4 4 0 00-5.6-5.6l-1 1 M14 10a4 4 0 00-5.6 0l-3 3a4 4 0 005.6 5.6l1-1", close: "M6 6l12 12 M18 6L6 18",
  check: "M4 12l5 5 11-11", alert: "M12 3l10 18H2z M12 10v5 M12 18v1", up: "M12 19V5 M6 11l6-6 6 6", save: "M5 3h12l2 2v16H5z M8 3v6h8V3 M8 21v-7h8v7",
  logout: "M10 4H5v16h5 M15 8l4 4-4 4 M9 12h10", ruler: "M3 8h18v8H3z M7 8v4 M11 8v3 M15 8v4 M19 8v3", pin: "M12 21s-7-6-7-12a7 7 0 0114 0c0 6-7 12-7 12z M12 7a2 2 0 100 4 2 2 0 000-4z",
};
export const Icon = ({ n, cls = "" }: { n: string; cls?: string }) => <svg className={"ic " + cls} viewBox="0 0 24 24" aria-hidden="true">{(P[n] || "").split(" M").map((d, i) => <path key={i} d={(i ? "M" : "") + d} />)}</svg>;

export const Logo = ({ s = 30 }: { s?: number }) => <svg width={s} height={s} viewBox="0 0 32 32" aria-hidden="true" style={{ imageRendering: "pixelated" }}>
  <polygon points="16,2 30,9 16,16 2,9" fill="#6cbf3a" /><polygon points="2,9 16,16 16,30 2,23" fill="#7a5230" /><polygon points="30,9 16,16 16,30 30,23" fill="#5b3d22" />
  <polygon points="2,9 16,16 16,19 2,12" fill="#4c8f26" /><polygon points="30,9 16,16 16,19 30,12" fill="#3f7d20" />
  <rect x="6" y="19" width="3" height="3" fill="#8e6338" /><rect x="10" y="24" width="3" height="3" fill="#8e6338" /><rect x="22" y="20" width="3" height="3" fill="#7a5230" /><rect x="19" y="25" width="3" height="3" fill="#4a3019" />
  <polygon points="16,2 30,9 16,16 2,9" fill="none" stroke="#0a0a0a" strokeWidth="1" /></svg>;

export function Btn({ c = "", sm, ico, onClick, children, disabled, title, href, type }: A) {
  const cls = `btn ${c} ${sm ? "sm" : ""} ${ico ? "ico" : ""}`;
  if (href) return <a className={cls} href={href} title={title} aria-label={title}>{children}</a>;
  return <button type={type || "button"} className={cls} disabled={disabled} title={title} aria-label={title} onClick={onClick}>{children}</button>;
}
export const Switch = ({ on, set, label }: A) => <div role="switch" aria-checked={on} aria-label={label} tabIndex={0} className={"switch " + (on ? "on" : "")} onClick={() => set(!on)} onKeyDown={e => (e.key === " " || e.key === "Enter") && (e.preventDefault(), set(!on))} />;
export const Spark = ({ data, color = "#6cbf3a" }: A) => {
  const w = 300, h = 54, mx = Math.max(1, ...data), pts = data.map((v: number, i: number) => `${(i / Math.max(1, data.length - 1)) * w},${h - (v / mx) * (h - 6) - 3}`).join(" ");
  const id = "sp" + color.slice(1);
  return <svg className="spark" viewBox={`0 0 ${w} ${h}`} preserveAspectRatio="none" aria-hidden="true"><defs><linearGradient id={id} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={color} stopOpacity=".35" /><stop offset="1" stopColor={color} stopOpacity="0" /></linearGradient></defs>
    {data.length > 1 && <><polygon points={`0,${h} ${pts} ${w},${h}`} fill={`url(#${id})`} /><polyline points={pts} fill="none" stroke={color} strokeWidth="2" vectorEffect="non-scaling-stroke" /></>}</svg>;
};
export const Xp = ({ v }: { v: number }) => <div className="xp" role="progressbar" aria-valuenow={Math.round(v)} aria-valuemin={0} aria-valuemax={100}><i style={{ width: Math.max(0, Math.min(100, v)) + "%" }} /></div>;

// ---- toasts & dialogs (global, no browser alert/confirm)
let toastSet: (m: string, e?: boolean) => void = () => {}; let dlgSet: (d: A) => void = () => {};
export const toast = (m: string, e?: boolean) => toastSet(m, e);
export const confirmDlg = (message: string, danger = false, okLabel = "Confirm") => new Promise<boolean>(res => dlgSet({ kind: "confirm", message, danger, okLabel, res }));
export const promptDlg = (message: string, def = "") => new Promise<string | null>(res => dlgSet({ kind: "prompt", message, def, res }));
export function Overlays() {
  const [ts, setTs] = useState<A[]>([]); const [d, setD] = useState<A>(null); const [v, setV] = useState("");
  useEffect(() => { toastSet = (m, e) => { const id = Math.random(); setTs(t => [...t, { id, m, e }].slice(-4)); setTimeout(() => setTs(t => t.filter(x => x.id !== id)), 4600); }; dlgSet = x => { setV(x.def || ""); setD(x); }; }, []);
  const close = (r: any) => { d?.res(r); setD(null); };
  useEffect(() => { if (!d) return; const k = (e: KeyboardEvent) => e.key === "Escape" && close(d.kind === "confirm" ? false : null); addEventListener("keydown", k); return () => removeEventListener("keydown", k); }, [d]);
  return <>
    <div className="toasts" aria-live="polite">{ts.map(t => <div key={t.id} className={"toast " + (t.e ? "e" : "")}><div className="slot"><Icon n={t.e ? "alert" : "check"} /></div><div><b>{t.e ? "Action failed" : "Done"}</b><span>{t.m}</span></div></div>)}</div>
    {d && <div className="scrim" onClick={() => close(d.kind === "confirm" ? false : null)}><div className="sheet sm" role="dialog" aria-modal="true" onClick={e => e.stopPropagation()}>
      <p style={{ marginBottom: 16, fontWeight: 500 }}>{d.message}</p>
      {d.kind === "prompt" && <input autoFocus value={v} onChange={e => setV(e.target.value)} onKeyDown={e => e.key === "Enter" && close(v)} style={{ marginBottom: 16 }} />}
      <div className="row" style={{ justifyContent: "flex-end" }}><Btn c="gh" onClick={() => close(d.kind === "confirm" ? false : null)}>Cancel</Btn><Btn c={d.danger ? "dn" : "pr"} onClick={() => close(d.kind === "confirm" ? true : v)}>{d.kind === "confirm" ? d.okLabel : "OK"}</Btn></div></div></div>}
  </>;
}
export function Sheet({ onClose, children, small }: A) {
  useEffect(() => { const k = (e: KeyboardEvent) => e.key === "Escape" && onClose(); addEventListener("keydown", k); return () => removeEventListener("keydown", k); }, [onClose]);
  return <div className="scrim" onClick={onClose}><div className={"sheet " + (small ? "sm" : "")} role="dialog" aria-modal="true" onClick={e => e.stopPropagation()}>{children}</div></div>;
}
export const Head = ({ t, d, right }: { t: string; d?: string; right?: React.ReactNode }) => <div className="head row" style={{ alignItems: "flex-end" }}><div><h1>{t}</h1>{d && <p>{d}</p>}</div><div className="sp" />{right}</div>;
