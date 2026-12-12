"use client";
import React, { useCallback, useEffect, useRef, useState } from "react";

type A = any;
let toastFn: (m: string, e?: boolean) => void = () => {};
async function call(route: string, body?: A, method?: string): Promise<A> {
  const r = await fetch("/api/" + route, { method: method || (body ? "POST" : "GET"), headers: { "Content-Type": "application/json" }, body: body ? JSON.stringify(body) : undefined });
  const j = await r.json().catch(() => ({})); if (!r.ok) throw new Error(j.error || r.statusText); return j;
}
const act = async (route: string, body?: A, ok?: string, method?: string) => { try { const j = await call(route, body, method); if (ok) toastFn(ok); return j; } catch (e: any) { toastFn(e.message, true); throw e; } };
const fmt = (n: number) => !n ? "0 B" : n < 1024 ? n + " B" : n < 1048576 ? (n / 1024).toFixed(1) + " KB" : n < 1073741824 ? (n / 1048576).toFixed(1) + " MB" : (n / 1073741824).toFixed(2) + " GB";
const upt = (ms: number) => { const s = Math.floor(ms / 1000); return `${Math.floor(s / 3600)}h ${Math.floor(s % 3600 / 60)}m ${s % 60}s`; };

function Btn({ c, onClick, children, cls = "", disabled }: A) {
  const ref = useRef<HTMLButtonElement>(null);
  return <button ref={ref} disabled={disabled} className={`btn ${c || ""} ${cls}`} onClick={e => {
    const b = ref.current!, r = b.getBoundingClientRect(), d = document.createElement("span"); d.className = "rip";
    d.style.cssText = `width:30px;height:30px;left:${e.clientX - r.left - 15}px;top:${e.clientY - r.top - 15}px`; b.appendChild(d); setTimeout(() => d.remove(), 600); onClick && onClick(e);
  }}>{children}</button>;
}
const Sw = ({ on, set }: A) => <div className={"sw " + (on ? "on" : "")} onClick={() => set(!on)} />;
const Spark = ({ data, color = "#4ade80" }: A) => {
  const w = 300, h = 60, mx = Math.max(1, ...data), pts = data.map((v: number, i: number) => `${(i / Math.max(1, data.length - 1)) * w},${h - (v / mx) * (h - 6) - 3}`).join(" ");
  return <svg className="spark" viewBox={`0 0 ${w} ${h}`} preserveAspectRatio="none"><defs><linearGradient id={"g" + color} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={color} stopOpacity=".5" /><stop offset="1" stopColor={color} stopOpacity="0" /></linearGradient></defs>{data.length > 1 && <><polygon points={`0,${h} ${pts} ${w},${h}`} fill={`url(#g${color})`} /><polyline points={pts} fill="none" stroke={color} strokeWidth="2" /></>}</svg>;
};

const TABS: [string, string, string, string][] = [
  ["overview", "🏠", "Overview", "overview"], ["console", "💻", "Console", "console"], ["files", "📁", "Files", "files"], ["players", "👥", "Players", "players"],
  ["plugins", "🧩", "Plugins", "plugins"], ["mods", "⚙️", "Mods", "mods"], ["modpacks", "📦", "Modpacks", "modpacks"], ["worlds", "🌍", "Worlds", "worlds"],
  ["properties", "🛠️", "Properties", "properties"], ["startup", "🚀", "Startup", "startup"], ["backups", "💾", "Backups", "backups"], ["settings", "⚡", "Settings", "settings"],
];

export default function Page() {
  const [auth, setAuth] = useState<boolean | null>(null);
  const [toasts, setToasts] = useState<A[]>([]);
  useEffect(() => { toastFn = (m, e) => { const id = Math.random(); setToasts(t => [...t, { id, m, e }]); setTimeout(() => setToasts(t => t.filter(x => x.id !== id)), 4200); }; call("me").then(j => setAuth(j.authed)).catch(() => setAuth(false)); }, []);
  return <>
    <div className="bg" /><div className="blob b1" /><div className="blob b2" /><div className="blob b3" />
    {Array.from({ length: 14 }).map((_, i) => <div key={i} className="cube" style={{ left: `${(i * 73) % 100}%`, animationDuration: `${18 + (i * 7) % 22}s`, animationDelay: `-${(i * 5) % 20}s`, opacity: .15 + (i % 4) * .08 }} />)}
    {auth === null ? null : !auth ? <Login done={() => setAuth(true)} /> : <App out={() => { call("logout", {}); setAuth(false); }} />}
    <div className="toasts">{toasts.map(t => <div key={t.id} className={"toast " + (t.e ? "e" : "")}>{t.e ? "❌ " : "✅ "}{t.m}</div>)}</div>
  </>;
}

function Login({ done }: A) {
  const [p, setP] = useState(""); const [err, setErr] = useState("");
  const go = async () => { try { await call("login", { password: p }); done(); } catch (e: any) { setErr(e.message); } };
  return <div className="login"><div className="glass"><div className="px logo" style={{ fontSize: 18, marginBottom: 6 }}>LENDI PANEL</div><div className="sub" style={{ marginBottom: 22 }}>Minecraft server control • API + SSH</div>
    <input type="password" placeholder="Password" value={p} onChange={e => setP(e.target.value)} onKeyDown={e => e.key === "Enter" && go()} autoFocus />
    <div style={{ height: 12 }} /><Btn c="g" onClick={go} cls="">⛏️ Enter</Btn>{err && <div style={{ color: "var(--red)", marginTop: 12, fontSize: 13 }}>{err}</div>}</div></div>;
}

function App({ out }: A) {
  const [tab, setTab] = useState("overview"); const [h, setH] = useState<A>(null); const [loading, setLoading] = useState(true);
  const poll = useCallback(async () => { try { setH(await call("health")); } catch (e: any) { if (/Login/.test(e.message)) location.reload(); } setLoading(false); }, []);
  useEffect(() => { poll(); const i = setInterval(poll, 8000); return () => clearInterval(i); }, [poll]);
  const f = h?.features || {}; const P = (ok: boolean, label: string, ms?: number, tip?: string) => <div className={"pill " + (ok ? "ok" : "bad")} title={tip}><span className="dot" />{label}{ok && ms ? <span style={{ opacity: .6 }}>{ms}ms</span> : ""}</div>;
  return <>
    <div className="top glass"><div className="px logo">⛏ LENDI PANEL</div>
      <div className="pills">
        {h ? <>
          {P(h.api.ok, h.api.ok ? "API LIVE" : "API DOWN", h.api.ms, h.api.err)}
          {P(h.ssh.ok, h.ssh.ok ? "SSH LIVE" : "SSH DOWN", h.ssh.ms, h.ssh.err || (h.ports.ssh ? "" : "port 2022 closed"))}
          {P(h.ports.game, h.ports.game ? "GAME PORT OPEN" : "GAME PORT CLOSED")}
          {P(h.ports.panel, "HOST PANEL")}
          <div className={"pill " + (h.state === "running" ? "ok" : "bad")}><span className="dot" />{(h.state || "unknown").toUpperCase()}</div>
        </> : <div className="pill">checking…</div>}
        <Btn s onClick={poll} cls="s">↻</Btn><Btn cls="s" onClick={out}>Logout</Btn></div></div>
    {h && !h.api.ok && !h.ssh.ok && <div className="glass card" style={{ margin: "0 18px 16px", borderColor: "#f8717166", animation: "in .5s" }}>⚠️ Host node abhi unreachable (maintenance?). Panel auto-check karta rahega — jaise hi API ya SSH aayega, related features khud enable ho jaayenge.</div>}
    <div className="wrap">
      <div className="side glass">{TABS.map(([k, ic, nm, ft]) => { const on = loading || f[ft]; return <div key={k} className={"tab " + (tab === k ? "on " : "") + (on ? "" : "off")} onClick={() => on ? setTab(k) : toastFn(nm + " abhi available nahi (API/SSH down)", true)}><span>{ic}</span>{nm}</div>; })}</div>
      <div className="main" key={tab}>
        {tab === "overview" && <Overview h={h} />}{tab === "console" && <Console />}{tab === "files" && <Files />}{tab === "players" && <Players />}
        {tab === "plugins" && <Plugins kind="plugins" />}{tab === "mods" && <Plugins kind="mods" />}{tab === "modpacks" && <Modrinth type="modpack" />}
        {tab === "worlds" && <Worlds />}{tab === "properties" && <Props />}{tab === "startup" && <Startup />}{tab === "backups" && <Backups />}{tab === "settings" && <Settings />}
      </div></div></>;
}

function Overview({ h }: A) {
  const [hist, setHist] = useState<A>({ cpu: [], mem: [], rx: [] }); const [sv, setSv] = useState<A>(null);
  useEffect(() => { call("server").then(setSv).catch(() => {}); }, []);
  useEffect(() => { const r = h?.res; if (!r) return; setHist((x: A) => ({ cpu: [...x.cpu, r.cpu_absolute].slice(-40), mem: [...x.mem, r.memory_bytes / 1048576].slice(-40), rx: [...x.rx, r.network_rx_bytes / 1024].slice(-40) })); }, [h]);
  const r = h?.res; const lim = sv?.limits || {}; const memPct = r && lim.memory ? Math.min(100, r.memory_bytes / 1048576 / lim.memory * 100) : 0; const dPct = r && lim.disk ? Math.min(100, r.disk_bytes / 1048576 / lim.disk * 100) : 0;
  const pw = (s: string, t: string, c: string, ic: string) => <Btn c={c} onClick={() => confirm(s + "?") && act("power", { signal: s }, s + " bheja")}>{ic} {t}</Btn>;
  return <><h2 className="px">OVERVIEW</h2>
    <div className="glass card" style={{ marginBottom: 16 }}><div className="row"><div><div className="big">{sv?.name || "Server"}</div><div className="sub">{sv?.node} • {sv?.relationships?.allocations?.data?.[0]?.attributes?.ip_alias || "paid34.skilloraclouds.com"}:{sv?.relationships?.allocations?.data?.[0]?.attributes?.port || 25589} • Bedrock 25618</div></div><div className="sp" />
      {pw("start", "Start", "g", "▶")}{pw("restart", "Restart", "y", "↻")}{pw("stop", "Stop", "r", "■")}{pw("kill", "Kill", "r", "☠")}</div></div>
    {!r ? <div className="grid"><div className="skel" /><div className="skel" /><div className="skel" /><div className="skel" /></div> :
      <div className="grid">
        <div className="glass card hov"><h3>CPU</h3><div className="big">{r.cpu_absolute.toFixed(1)}%</div><Spark data={hist.cpu} color="#22d3ee" /></div>
        <div className="glass card hov"><h3>Memory</h3><div className="big">{fmt(r.memory_bytes)}</div><div className="sub">of {lim.memory ? lim.memory + " MB" : "∞"}</div><div className="bar"><i style={{ width: memPct + "%" }} /></div><Spark data={hist.mem} /></div>
        <div className="glass card hov"><h3>Disk</h3><div className="big">{fmt(r.disk_bytes)}</div><div className="sub">of {lim.disk ? lim.disk + " MB" : "∞"}</div><div className="bar"><i style={{ width: dPct + "%" }} /></div></div>
        <div className="glass card hov"><h3>Network</h3><div className="big">↓ {fmt(r.network_rx_bytes)}</div><div className="sub">↑ {fmt(r.network_tx_bytes)}</div><Spark data={hist.rx} color="#fbbf24" /></div>
        <div className="glass card hov"><h3>Uptime</h3><div className="big">{upt(r.uptime)}</div><div className="sub">state: {h.state}</div></div>
      </div>}
    <div className="glass card" style={{ marginTop: 16 }}><h3>Feature availability</h3><div className="row">{Object.entries(h?.features || {}).map(([k, v]: A) => <span key={k} className={"tag " + (v ? "" : "x")}>{v ? "✔" : "✖"} {k}</span>)}</div></div></>;
}

function Console() {
  const [lines, setLines] = useState<string[]>([]); const [mode, setMode] = useState("…"); const [st, setSt] = useState<A>(null); const [status, setStatus] = useState("");
  const [c, setC] = useState(""); const [hist, setHist] = useState<string[]>([]); const [hi, setHi] = useState(-1); const [auto, setAuto] = useState(true); const [flt, setFlt] = useState(""); const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    let es: EventSource | null = null, dead = false, t: any;
    const open = () => {
      if (dead) return; es = new EventSource("/api/stream");
      es.addEventListener("mode", (e: any) => setMode(JSON.parse(e.data)));
      es.addEventListener("line", (e: any) => setLines(l => [...l, JSON.parse(e.data)].slice(-1500)));
      es.addEventListener("snap", (e: any) => setLines(JSON.parse(e.data).split("\n")));
      es.addEventListener("stats", (e: any) => setSt(JSON.parse(e.data)));
      es.addEventListener("status", (e: any) => setStatus(JSON.parse(e.data)));
      es.onerror = () => { es?.close(); t = setTimeout(open, 1200); };
    };
    if (auto) open(); return () => { dead = true; es?.close(); clearTimeout(t); };
  }, [auto]);
  useEffect(() => { ref.current && auto && (ref.current.scrollTop = ref.current.scrollHeight); }, [lines, auto]);
  const send = async (x = c) => { if (!x.trim()) return; setHist(h => [x, ...h]); setHi(-1); setC(""); await act("cmd", { command: x }).catch(() => {}); };
  const col = (l: string) => /ERROR|Exception|SEVERE/.test(l) ? "e" : /WARN/.test(l) ? "w" : /joined|left the game|Done \(/.test(l) ? "i" : "";
  const quick = ["list", "save-all", "tps", "plugins", "whitelist reload", "say Server restart hone wala hai!", "time set day", "weather clear"];
  const shown = flt ? lines.filter(l => l.toLowerCase().includes(flt.toLowerCase())) : lines;
  return <><h2 className="px">CONSOLE <span className={"tag " + (mode === "websocket" ? "" : "y")} style={{ fontFamily: "Inter" }}>{mode === "websocket" ? "● LIVE websocket" : mode === "polling" ? "● live (log poll)" : "connecting…"}</span> {status && <span className="tag" style={{ fontFamily: "Inter" }}>{status}</span>}</h2>
    {st && <div className="row" style={{ marginBottom: 10 }}><span className="pill">CPU {st.cpu_absolute?.toFixed(1)}%</span><span className="pill">RAM {fmt(st.memory_bytes)}</span><span className="pill">↓ {fmt(st.network?.rx_bytes || 0)}</span><span className="pill">↑ {fmt(st.network?.tx_bytes || 0)}</span><span className="pill">{upt(st.uptime || 0)}</span></div>}
    <div className="term glass" ref={ref}>{shown.map((l, i) => <div key={i} className={col(l)}>{l}</div>)}</div>
    <div className="row" style={{ marginTop: 12 }}><input className="mono" style={{ fontSize: 18 }} placeholder="Command likho… (↑ history)" value={c} onChange={e => setC(e.target.value)} onKeyDown={e => { if (e.key === "Enter") send(); if (e.key === "ArrowUp") { const n = Math.min(hi + 1, hist.length - 1); setHi(n); setC(hist[n] || ""); } if (e.key === "ArrowDown") { const n = Math.max(hi - 1, -1); setHi(n); setC(hist[n] || ""); } }} /><Btn c="g" onClick={() => send()}>Send</Btn></div>
    <div className="row" style={{ marginTop: 10 }}><input placeholder="🔎 log filter" style={{ maxWidth: 220 }} value={flt} onChange={e => setFlt(e.target.value)} /><Btn cls="s" onClick={() => setLines([])}>Clear</Btn><Btn cls="s" onClick={() => { const b = new Blob([lines.join("\n")]); const a = document.createElement("a"); a.href = URL.createObjectURL(b); a.download = "console.log"; a.click(); }}>⬇ Save log</Btn><span className="row"><Sw on={auto} set={setAuto} /><span className="sub">Live / autoscroll</span></span></div>
    <div className="row" style={{ marginTop: 10 }}>{quick.map(q => <Btn key={q} cls="s" onClick={() => send(q)}>{q}</Btn>)}</div></>;
}

function Files() {
  const [dir, setDir] = useState("/"); const [fl, setFl] = useState<A[] | null>(null); const [ed, setEd] = useState<A>(null); const [sel, setSel] = useState<Set<string>>(new Set()); const [via, setVia] = useState(""); const up = useRef<HTMLInputElement>(null);
  const load = useCallback(async (d = dir) => { setFl(null); try { const j = await call("ls?dir=" + encodeURIComponent(d)); setFl(j.files); setVia(j.via); setSel(new Set()); } catch (e: any) { toastFn(e.message, true); setFl([]); } }, [dir]);
  useEffect(() => { load(); }, [dir]);
  const path = (n: string) => (dir === "/" ? "" : dir) + "/" + n; const crumbs = dir.split("/").filter(Boolean);
  const open = async (f: A) => { if (f.dir) return setDir(path(f.name)); if (f.size > 2e6) return toastFn("Badi file – download karo", true); try { const j = await call("read?file=" + encodeURIComponent(path(f.name))); setEd({ name: f.name, file: path(f.name), text: j.text }); } catch (e: any) { toastFn(e.message, true); } };
  const upl = async (fs: FileList) => { for (const f of Array.from(fs)) {
    const b64 = (b: Blob) => new Promise<string>(r => { const rd = new FileReader(); rd.onload = () => r((rd.result as string).split(",")[1]); rd.readAsDataURL(b); });
    try {
      if (f.size <= 3.2e6) await call("upload", { file: path(f.name), b64: await b64(f) });
      else { const CH = 2.5e6; for (let o = 0, n = 0; o < f.size; o += CH, n++) { toastFn(`${f.name}: ${Math.min(100, Math.round(o / f.size * 100))}%`); await call("upload-chunk", { file: path(f.name), first: n === 0, b64: await b64(f.slice(o, o + CH)) }); } }
      toastFn(f.name + " upload ho gayi");
    } catch (e: any) {
      try { const u = (await call("upload-url")).attributes.url; const fd = new FormData(); fd.append("files", f, f.name); const r = await fetch(u + "&directory=" + encodeURIComponent(dir), { method: "POST", body: fd }); if (!r.ok) throw new Error("direct upload " + r.status); toastFn(f.name + " upload ho gayi (direct)"); }
      catch (e2: any) { toastFn(f.name + ": " + e.message, true); }
    } } load(); };
  return <><h2 className="px">FILES <span className="tag y" style={{ fontFamily: "Inter" }}>via {via || "…"}</span></h2>
    <div className="glass card"><div className="row" style={{ marginBottom: 12 }}>
      <span className="row" style={{ gap: 4 }}><Btn cls="s" onClick={() => setDir("/")}>🏠</Btn>{crumbs.map((c, i) => <Btn key={i} cls="s" onClick={() => setDir("/" + crumbs.slice(0, i + 1).join("/"))}>{c}</Btn>)}</span><div className="sp" />
      <Btn cls="s" onClick={() => { const n = prompt("Naya folder"); n && act("mkdir", { path: path(n) }, "Folder bana").then(() => load()); }}>＋ Folder</Btn>
      <Btn cls="s" onClick={() => { const n = prompt("Nayi file"); n && act("write", { file: path(n), text: "" }, "File bani").then(() => load()); }}>＋ File</Btn>
      <Btn cls="s" onClick={() => up.current?.click()}>⬆ Upload</Btn><input ref={up} type="file" multiple hidden onChange={e => e.target.files && upl(e.target.files)} />
      <Btn cls="s" onClick={() => { const u = prompt("File URL (jar/zip)"); u && act("pull", { url: u, dir }, "Download ho gaya").then(() => load()); }}>🔗 Pull URL</Btn>
      {sel.size > 0 && <><Btn cls="s r" c="r" onClick={() => confirm(sel.size + " delete?") && act("delete", { paths: [...sel].map(path) }, "Delete ho gaya").then(() => load())}>🗑 Delete ({sel.size})</Btn><Btn cls="s" onClick={() => act("compress", { root: dir, files: [...sel] }, "Zip ban gayi").then(() => load())}>🗜 Zip</Btn></>}</div>
      {!fl ? <div className="skel" /> : <table><thead><tr><th /><th>Name</th><th>Size</th><th>Modified</th><th /></tr></thead><tbody>
        {dir !== "/" && <tr><td /><td><div className="fi" onClick={() => setDir("/" + crumbs.slice(0, -1).join("/"))}>⬆ ..</div></td><td /><td /><td /></tr>}
        {fl.map(f => <tr key={f.name}><td><input type="checkbox" style={{ width: 16 }} checked={sel.has(f.name)} onChange={e => { const s = new Set(sel); e.target.checked ? s.add(f.name) : s.delete(f.name); setSel(s); }} /></td>
          <td><div className="fi" onClick={() => open(f)}>{f.dir ? "📁" : /\.jar/.test(f.name) ? "🧩" : /\.(zip|gz)$/.test(f.name) ? "🗜" : /\.(ya?ml|json|properties|txt|log|toml)$/.test(f.name) ? "📝" : "📄"} {f.name}</div></td>
          <td>{f.dir ? "—" : fmt(f.size)}</td><td className="sub">{f.mtime ? new Date(f.mtime).toLocaleString() : ""}</td>
          <td><div className="row" style={{ gap: 4 }}>{!f.dir && <a className="btn s" href={"/api/download?file=" + encodeURIComponent(path(f.name))}>⬇</a>}{/\.zip$/.test(f.name) && <Btn cls="s" onClick={() => act("decompress", { root: dir, file: f.name }, "Unzip ho gaya").then(() => load())}>📤</Btn>}<Btn cls="s" onClick={() => { const n = prompt("Naya naam", f.name); n && n !== f.name && act("rename", { from: path(f.name), to: path(n) }, "Rename ho gaya").then(() => load()); }}>✏️</Btn></div></td></tr>)}</tbody></table>}</div>
    {ed && <div className="mod" onClick={() => setEd(null)}><div className="glass" onClick={e => e.stopPropagation()}><div className="row" style={{ marginBottom: 10 }}><b>📝 {ed.file}</b><div className="sp" /><Btn c="g" onClick={() => act("write", { file: ed.file, text: ed.text }, "Save ho gaya")}>💾 Save</Btn><Btn onClick={() => setEd(null)}>Close</Btn></div><textarea className="ed" value={ed.text} onChange={e => setEd({ ...ed, text: e.target.value })} onKeyDown={e => { if ((e.ctrlKey || e.metaKey) && e.key === "s") { e.preventDefault(); act("write", { file: ed.file, text: ed.text }, "Save ho gaya"); } }} /></div></div>}</>;
}

function Players() {
  const [d, setD] = useState<A>(null); const [n, setN] = useState("");
  const load = useCallback(async (post = false) => { try { setD(await call("players", post ? {} : undefined)); } catch (e: any) { toastFn(e.message, true); } }, []);
  useEffect(() => { load(); }, [load]);
  const run = async (c: string) => { await act("cmd", { command: c }, c).catch(() => {}); setTimeout(() => load(), 1500); };
  const head = (nm: string) => <img className="head" src={`https://minotar.net/helm/${nm}/32`} alt="" />;
  const isOp = (nm: string) => d?.ops?.some((o: A) => o.name?.toLowerCase() === nm.toLowerCase());
  return <><h2 className="px">PLAYERS</h2>
    <div className="glass card" style={{ marginBottom: 16 }}><div className="row"><input placeholder="Player name" value={n} onChange={e => setN(e.target.value)} style={{ maxWidth: 260 }} />
      {[["op", "op", "g"], ["deop", "deop", ""], ["whitelist add", "WL +", ""], ["whitelist remove", "WL −", ""], ["ban", "Ban", "r"], ["pardon", "Pardon", ""], ["kick", "Kick", "y"]].map(([c, l, k]) => <Btn key={c} c={k} cls="s" onClick={() => n && run(`${c} ${n}`)}>{l}</Btn>)}<Btn cls="s" onClick={() => load(true)}>↻ Online refresh</Btn></div></div>
    {!d ? <div className="skel" /> : <div className="grid" style={{ gridTemplateColumns: "repeat(auto-fit,minmax(300px,1fr))" }}>
      <div className="glass card"><h3>Online {d.online.length}/{d.max || "?"}</h3>{d.online.length ? d.online.map((p: string) => <div key={p} className="row" style={{ marginBottom: 8 }}>{head(p)}<b>{p}</b>{isOp(p) && <span className="tag y">OP</span>}<div className="sp" /><Btn cls="s" onClick={() => run("kick " + p)}>Kick</Btn><Btn cls="s r" c="r" onClick={() => run("ban " + p)}>Ban</Btn></div>) : <div className="sub">Koi online nahi (ya refresh dabao)</div>}</div>
      <div className="glass card"><h3>Operators ({d.ops.length})</h3>{d.ops.map((o: A) => <div key={o.uuid} className="row" style={{ marginBottom: 8 }}>{head(o.name)}{o.name}<span className="tag">L{o.level}</span><div className="sp" /><Btn cls="s" onClick={() => run("deop " + o.name)}>deop</Btn></div>)}</div>
      <div className="glass card"><h3>Whitelist ({d.whitelist.length})</h3>{d.whitelist.map((o: A) => <div key={o.uuid} className="row" style={{ marginBottom: 8 }}>{head(o.name)}{o.name}<div className="sp" /><Btn cls="s" onClick={() => run("whitelist remove " + o.name)}>remove</Btn></div>)}{!d.whitelist.length && <div className="sub">Khaali</div>}</div>
      <div className="glass card"><h3>Banned ({d.bans.length})</h3>{d.bans.map((o: A) => <div key={o.uuid} className="row" style={{ marginBottom: 8 }}>{head(o.name)}{o.name}<span className="sub">{o.reason}</span><div className="sp" /><Btn cls="s" onClick={() => run("pardon " + o.name)}>pardon</Btn></div>)}{!d.bans.length && <div className="sub">Koi nahi</div>}</div>
      <div className="glass card" style={{ gridColumn: "1/-1" }}><h3>Known players ({d.cache.length})</h3><div className="row">{d.cache.map((o: A) => <div key={o.uuid} className="pill" style={{ cursor: "pointer" }} onClick={() => setN(o.name)}>{head(o.name)}{o.name}</div>)}</div></div></div>}</>;
}

function Plugins({ kind }: A) {
  const [d, setD] = useState<A>(null); const [s, setS] = useState(false);
  const load = useCallback(async () => { try { setD(await call("plugins?dir=" + kind)); } catch (e: any) { toastFn(e.message, true); } }, [kind]);
  useEffect(() => { load(); }, [load]);
  return <><h2 className="px">{kind.toUpperCase()}</h2>
    <div className="glass card" style={{ marginBottom: 16 }}><div className="row"><span className="tag">{d?.items.filter((i: A) => i.enabled).length ?? 0} enabled</span><span className="tag x">{d?.items.filter((i: A) => !i.enabled).length ?? 0} disabled</span><div className="sp" /><Btn c="g" onClick={() => setS(true)}>🔍 Modrinth se install</Btn><Btn onClick={() => act("cmd", { command: "reload confirm" }, "Reload bheja")}>Reload</Btn><Btn c="y" onClick={() => confirm("Restart?") && act("power", { signal: "restart" }, "Restart")}>Restart</Btn></div></div>
    <div className="glass card">{!d ? <div className="skel" /> : <table><thead><tr><th>Name</th><th>Size</th><th>Status</th><th /></tr></thead><tbody>{d.items.map((i: A) => <tr key={i.name}><td>🧩 {i.name.replace(/\.off$/, "")}</td><td>{fmt(i.size)}</td><td><Sw on={i.enabled} set={() => act("toggle", { file: d.dir + "/" + i.name }, "Toggle ho gaya (restart chahiye)").then(load)} /></td>
      <td><Btn cls="s r" c="r" onClick={() => confirm(i.name + " delete?") && act("delete", { paths: [d.dir + "/" + i.name] }, "Delete").then(load)}>🗑</Btn></td></tr>)}{!d.items.length && <tr><td colSpan={4} className="sub">Kuch nahi mila</td></tr>}</tbody></table>}</div>
    {s && <div className="mod" onClick={() => { setS(false); load(); }}><div className="glass" onClick={e => e.stopPropagation()}><Modrinth type={kind === "mods" ? "mod" : "plugin"} /></div></div>}</>;
}

function Modrinth({ type }: A) {
  const [q, setQ] = useState(""); const [r, setR] = useState<A[]>([]); const [busy, setBusy] = useState(""); const [mc, setMc] = useState("");
  const go = async () => { try { setR((await call(`search?type=${type}&q=${encodeURIComponent(q)}`)).hits || []); } catch (e: any) { toastFn(e.message, true); } };
  useEffect(() => { go(); }, []);
  return <><h2 className="px">{type === "modpack" ? "MODPACKS" : type === "mod" ? "MOD SEARCH" : "PLUGIN SEARCH"}</h2><div className="row" style={{ marginBottom: 14 }}><input placeholder="Search Modrinth…" value={q} onChange={e => setQ(e.target.value)} onKeyDown={e => e.key === "Enter" && go()} /><input placeholder="MC version (optional, e.g. 1.21.4)" style={{ maxWidth: 240 }} value={mc} onChange={e => setMc(e.target.value)} /><Btn c="g" onClick={go}>Search</Btn></div>
    {type === "modpack" && <div className="sub" style={{ marginBottom: 10 }}>Modpack .mrpack file /modpacks folder me aati hai. Files tab se unzip/use karo.</div>}
    <div className="grid" style={{ gridTemplateColumns: "repeat(auto-fill,minmax(280px,1fr))" }}>{r.map(p => <div key={p.project_id} className="glass card hov"><div className="row" style={{ flexWrap: "nowrap" }}>{p.icon_url && <img src={p.icon_url} width={44} height={44} style={{ borderRadius: 10 }} alt="" />}<div><b>{p.title}</b><div className="sub">⬇ {p.downloads?.toLocaleString()} • {p.author}</div></div></div><div className="sub" style={{ margin: "10px 0", minHeight: 36 }}>{p.description}</div>
      <Btn c="g" cls="s" disabled={busy === p.project_id} onClick={async () => { setBusy(p.project_id); try { const j = await act("install", { id: p.project_id, type, mc }, "Installed"); toastFn(`${j.file} → ${j.dir}`); } catch {} setBusy(""); }}>{busy === p.project_id ? "…" : "⬇ Install"}</Btn></div>)}</div></>;
}

function Worlds() {
  const [ws, setWs] = useState<A[] | null>(null); const [sz, setSz] = useState<A>({}); const [out, setOut] = useState(""); const [f, setF] = useState<A>({ name: "", env: "normal", type: "normal", seed: "", gen: "" }); const [imp, setImp] = useState(""); const [clone, setClone] = useState<A>({ a: "", b: "" }); const [bord, setBord] = useState("2000"); const [gr, setGr] = useState<A>({});
  const load = () => call("worlds").then(j => setWs(j.worlds)).catch(e => { toastFn(e.message, true); setWs([]); }); useEffect(() => { load(); }, []);
  const run = (c: string, m?: string) => act("cmd", { command: c }, m || c);
  const mv = async (c: string) => { try { const j = await call("mvlist", { command: c }); setOut(j.log); } catch (e: any) { toastFn(e.message, true); } };
  const rules = ["keepInventory", "doDaylightCycle", "doWeatherCycle", "doMobSpawning", "mobGriefing", "doFireTick", "pvp", "doImmediateRespawn", "naturalRegeneration", "showDeathMessages", "announceAdvancements", "doInsomnia", "fallDamage", "fireDamage", "drowningDamage", "doEntityDrops", "doMobLoot", "doTileDrops", "commandBlockOutput", "doPatrolSpawning", "doTraderSpawning", "freezeDamage", "forgiveDeadPlayers", "universalAnger"];
  return <><h2 className="px">WORLDS</h2>
    <div className="glass card" style={{ marginBottom: 16 }}><h3>Folders mein worlds ({ws?.length ?? "…"})</h3>{!ws ? <div className="skel" /> : <div className="grid" style={{ gridTemplateColumns: "repeat(auto-fill,minmax(270px,1fr))" }}>{ws.map(w => { const key = w.path; return <div key={key} className="glass card hov" style={{ padding: 14 }}><div className="row"><b>🌍 {w.name}</b><span className="tag y">{w.kind}</span></div><div className="sub" style={{ margin: "6px 0 10px" }}>{w.path}{sz[key] != null ? " • " + fmt(sz[key]) : ""}</div><div className="row" style={{ gap: 6 }}>
      <Btn cls="s" onClick={async () => { setSz((x: A) => ({ ...x, [key]: null })); try { const j = await call("size?dir=" + encodeURIComponent(w.path)); setSz((x: A) => ({ ...x, [key]: j.bytes })); } catch (e: any) { toastFn(e.message, true); } }}>📏 Size</Btn>
      <Btn cls="s" onClick={() => act("compress", { root: w.path.slice(0, w.path.lastIndexOf("/")) || "/", files: [w.name] }, "Zip ban rahi hai (Files me dikhegi)")}>🗜 Zip backup</Btn>
      <Btn cls="s" onClick={() => run(`mvtp ${w.name}`)}>⤴ TP me</Btn><Btn cls="s" onClick={() => run(`mv load ${w.name}`)}>Load</Btn><Btn cls="s" onClick={() => run(`mv unload ${w.name}`)}>Unload</Btn>
      <Btn cls="s r" c="r" onClick={() => confirm(w.name + " folder DELETE? (pehle unload karo)") && confirm("Pakka? wapas nahi aayega") && act("delete", { paths: [w.path] }, "Delete ho gaya").then(load)}>🗑</Btn></div></div>; })}</div>}</div>
    <div className="grid" style={{ gridTemplateColumns: "repeat(auto-fit,minmax(320px,1fr))" }}>
      <div className="glass card"><h3>Multiverse</h3><div className="row"><Btn cls="s" onClick={() => mv("mv list")}>mv list</Btn><Btn cls="s" onClick={() => run("save-all", "save-all")}>save-all</Btn><Btn cls="s" onClick={() => mv("mv who")}>mv who</Btn><Btn cls="s" onClick={() => mv("mv info")}>mv info</Btn></div>{out && <pre className="mono" style={{ fontSize: 16, marginTop: 10, maxHeight: 200, overflow: "auto", whiteSpace: "pre-wrap" }}>{out}</pre>}</div>
      <div className="glass card"><h3>Create world</h3><input placeholder="naam" value={f.name} onChange={e => setF({ ...f, name: e.target.value })} /><div className="row" style={{ margin: "8px 0" }}><select value={f.env} onChange={e => setF({ ...f, env: e.target.value })}>{["normal", "nether", "end"].map(x => <option key={x}>{x}</option>)}</select><select value={f.type} onChange={e => setF({ ...f, type: e.target.value })}>{["normal", "flat", "large_biomes", "amplified"].map(x => <option key={x}>{x}</option>)}</select></div><div className="row"><input placeholder="seed (optional)" value={f.seed} onChange={e => setF({ ...f, seed: e.target.value })} /><input placeholder="generator (VoidGen…)" value={f.gen} onChange={e => setF({ ...f, gen: e.target.value })} /></div><div style={{ height: 8 }} /><Btn c="g" onClick={() => f.name && run(`mv create ${f.name} ${f.env} -t ${f.type}${f.seed ? " -s " + f.seed : ""}${f.gen ? " -g " + f.gen : ""}`).then(() => setTimeout(load, 4000))}>＋ Create</Btn></div>
      <div className="glass card"><h3>Import / Clone / Remove</h3><div className="row"><input placeholder="folder naam" value={imp} onChange={e => setImp(e.target.value)} /><Btn cls="s" onClick={() => imp && run(`mv import ${imp} normal`)}>Import</Btn></div><div className="row" style={{ marginTop: 8 }}><input placeholder="source" value={clone.a} onChange={e => setClone({ ...clone, a: e.target.value })} /><input placeholder="naya naam" value={clone.b} onChange={e => setClone({ ...clone, b: e.target.value })} /><Btn cls="s" onClick={() => clone.a && clone.b && run(`mv clone ${clone.a} ${clone.b}`)}>Clone</Btn></div><div className="row" style={{ marginTop: 8 }}><Btn cls="s" onClick={() => imp && run(`mv remove ${imp}`)}>mv remove</Btn><Btn cls="s r" c="r" onClick={() => imp && confirm(imp + " mv delete?") && run(`mv delete ${imp}`).then(() => run("mv confirm"))}>mv delete</Btn></div></div>
      <div className="glass card"><h3>Time / Weather / Difficulty</h3><div className="row">{["day", "noon", "night", "midnight"].map(t => <Btn key={t} cls="s" onClick={() => run("time set " + t)}>{t}</Btn>)}{["clear", "rain", "thunder"].map(t => <Btn key={t} cls="s" onClick={() => run("weather " + t)}>{t}</Btn>)}</div><div className="row" style={{ marginTop: 8 }}>{["peaceful", "easy", "normal", "hard"].map(t => <Btn key={t} cls="s" onClick={() => run("difficulty " + t)}>{t}</Btn>)}</div></div>
      <div className="glass card"><h3>Spawn / Border / Seed</h3><div className="row"><Btn cls="s" onClick={() => run("setworldspawn")}>setworldspawn (mere pos)</Btn><Btn cls="s" onClick={() => run("seed")}>seed</Btn></div><div className="row" style={{ marginTop: 8 }}><input value={bord} onChange={e => setBord(e.target.value)} style={{ maxWidth: 110 }} /><Btn cls="s" onClick={() => run("worldborder set " + bord)}>Border set</Btn><Btn cls="s" onClick={() => run("worldborder get")}>get</Btn></div></div>
      <div className="glass card" style={{ gridColumn: "1/-1" }}><h3>Gamerules</h3><div className="row">{rules.map(r => <div key={r} className="row" style={{ gap: 6, background: "#0004", padding: "5px 10px", borderRadius: 10 }}><span className="sub" style={{ color: "#fff" }}>{r}</span><Sw on={gr[r] === true} set={(v: boolean) => { setGr({ ...gr, [r]: v }); run(`gamerule ${r} ${v}`); }} /></div>)}</div><div className="sub" style={{ marginTop: 8 }}>Toggle turant gamerule command bhejta hai (jis world me console chalti hai uske liye).</div></div></div></>;
}

function Props() {
  const [v, setV] = useState<A>(null); const [o, setO] = useState<A>({}); const [f, setF] = useState("");
  useEffect(() => { call("props").then(j => { setV(j.values); setO(j.values); }).catch(e => toastFn(e.message, true)); }, []);
  if (!v) return <div className="skel" />;
  const keys = Object.keys(v).filter(k => k.includes(f)); const dirty = Object.keys(o).filter(k => o[k] !== v[k]);
  return <><h2 className="px">SERVER.PROPERTIES</h2><div className="row" style={{ marginBottom: 14 }}><input placeholder="Filter…" value={f} onChange={e => setF(e.target.value)} style={{ maxWidth: 260 }} /><div className="sp" /><Btn c="g" disabled={!dirty.length} onClick={() => act("props", { values: Object.fromEntries(dirty.map(k => [k, o[k]])) }, "Saved – restart chahiye").then(() => setV({ ...o }))}>💾 Save ({dirty.length})</Btn></div>
    <div className="grid" style={{ gridTemplateColumns: "repeat(auto-fill,minmax(300px,1fr))" }}>{keys.map(k => <div key={k} className="glass card" style={{ padding: 14, borderColor: o[k] !== v[k] ? "var(--gold)" : undefined }}><div className="sub" style={{ marginBottom: 6, color: "#fff" }}>{k}</div>
      {o[k] === "true" || o[k] === "false" ? <div className="row"><Sw on={o[k] === "true"} set={(x: boolean) => setO({ ...o, [k]: String(x) })} /><span className="sub">{o[k]}</span></div> : <input value={o[k]} onChange={e => setO({ ...o, [k]: e.target.value })} />}</div>)}</div></>;
}

function Startup() {
  const [d, setD] = useState<A>(null);
  const load = () => call("startup").then(setD).catch(e => toastFn(e.message, true)); useEffect(() => { load(); }, []);
  if (!d) return <div className="skel" />; const m = d.meta || {};
  return <><h2 className="px">STARTUP</h2><div className="glass card" style={{ marginBottom: 16 }}><h3>Startup command</h3><div className="mono" style={{ fontSize: 18, wordBreak: "break-all" }}>{m.raw_startup_command}</div><div className="sub" style={{ marginTop: 8 }}>Docker image: {m.docker_images ? Object.values(m.docker_images).join(", ") : ""}</div></div>
    <div className="grid" style={{ gridTemplateColumns: "repeat(auto-fill,minmax(300px,1fr))" }}>{d.data.map((x: A) => { const a = x.attributes; return <VarBox key={a.env_variable} a={a} reload={load} />; })}</div></>;
}
function VarBox({ a, reload }: A) {
  const [v, setV] = useState(a.server_value ?? a.default_value ?? ""); return <div className="glass card"><h3>{a.name}</h3><div className="sub" style={{ marginBottom: 8 }}>{a.description}</div><input value={v} disabled={!a.is_editable} onChange={e => setV(e.target.value)} /><div className="row" style={{ marginTop: 8 }}><span className="tag">{a.env_variable}</span><div className="sp" /><Btn c="g" cls="s" disabled={!a.is_editable} onClick={() => act("startup", { key: a.env_variable, value: v }, a.name + " saved").then(reload)}>Save</Btn></div></div>;
}

function Backups() {
  const [d, setD] = useState<A>(null); const load = () => call("backups").then(setD).catch(e => toastFn(e.message, true)); useEffect(() => { load(); }, []);
  return <><h2 className="px">BACKUPS</h2><div className="row" style={{ marginBottom: 14 }}><Btn c="g" onClick={() => act("backups", { action: "create", name: prompt("Backup naam (optional)") || "" }, "Backup shuru").then(() => setTimeout(load, 2000))}>＋ Create backup</Btn><span className="sub">{d?.meta?.backup_count ?? ""} / {d?.meta?.backup_limit ?? "?"}</span></div>
    <div className="glass card">{!d ? <div className="skel" /> : <table><thead><tr><th>Name</th><th>Size</th><th>Created</th><th /></tr></thead><tbody>{d.data.map((b: A) => { const a = b.attributes; return <tr key={a.uuid}><td>💾 {a.name} {a.is_locked && <span className="tag y">locked</span>} {!a.completed_at && <span className="tag">running…</span>}</td><td>{fmt(a.bytes)}</td><td className="sub">{new Date(a.created_at).toLocaleString()}</td><td><div className="row" style={{ gap: 4 }}>
      <Btn cls="s" onClick={async () => { const j = await act("backups", { action: "download", uuid: a.uuid }); window.open(j.attributes.url); }}>⬇</Btn><Btn cls="s y" c="y" onClick={() => confirm("Restore? Server stop hona chahiye.") && act("backups", { action: "restore", uuid: a.uuid, truncate: confirm("Pehle purani files delete karun? (OK = haan)") }, "Restore shuru")}>↺</Btn><Btn cls="s" onClick={() => act("backups", { action: "lock", uuid: a.uuid }, "Lock toggle").then(load)}>🔒</Btn><Btn cls="s r" c="r" onClick={() => confirm("Delete?") && act("backups", { action: "delete", uuid: a.uuid }, "Deleted").then(load)}>🗑</Btn></div></td></tr>; })}</tbody></table>}</div></>;
}

function Settings() {
  const [s, setS] = useState<A>(null); const [net, setNet] = useState<A>(null); const [sch, setSch] = useState<A>(null);
  useEffect(() => { call("settings").then(setS).catch(() => {}); call("network").then(setNet).catch(() => {}); call("schedules").then(setSch).catch(() => {}); }, []);
  if (!s) return <div className="skel" />;
  return <><h2 className="px">SETTINGS</h2><div className="grid" style={{ gridTemplateColumns: "repeat(auto-fit,minmax(320px,1fr))" }}>
    <div className="glass card"><h3>Server</h3><input value={s.name} onChange={e => setS({ ...s, name: e.target.value })} /><div style={{ height: 8 }} /><input value={s.description || ""} onChange={e => setS({ ...s, description: e.target.value })} placeholder="Description" /><div style={{ height: 10 }} /><Btn c="g" onClick={() => act("settings", { action: "rename", name: s.name, description: s.description || "" }, "Rename ho gaya")}>Save</Btn></div>
    <div className="glass card"><h3>SFTP</h3><div className="mono" style={{ fontSize: 18 }}>{s.sftp_details?.ip}:{s.sftp_details?.port}</div><div className="sub">User: {s.sftp_details?.username || "—"}</div></div>
    <div className="glass card"><h3>Limits</h3>{Object.entries(s.limits || {}).map(([k, v]: A) => <div key={k} className="row"><span className="sub">{k}</span><div className="sp" /><b>{String(v)}</b></div>)}</div>
    <div className="glass card"><h3>Network</h3>{(net?.data || []).map((x: A) => <div key={x.attributes.id} className="row"><span className="mono" style={{ fontSize: 18 }}>{x.attributes.ip_alias || x.attributes.ip}:{x.attributes.port}</span>{x.attributes.is_default && <span className="tag">primary</span>}</div>)}</div>
    <div className="glass card"><h3>Schedules</h3>{(sch?.data || []).map((x: A) => <div key={x.attributes.id} className="row"><b>{x.attributes.name}</b><span className="sub">{x.attributes.cron?.minute} {x.attributes.cron?.hour} {x.attributes.cron?.day_of_month} {x.attributes.cron?.month} {x.attributes.cron?.day_of_week}</span><span className={"tag " + (x.attributes.is_active ? "" : "x")}>{x.attributes.is_active ? "active" : "off"}</span></div>)}{!(sch?.data || []).length && <div className="sub">Koi schedule nahi</div>}</div>
    <div className="glass card" style={{ borderColor: "#f8717166" }}><h3>Danger zone</h3><Btn c="r" onClick={() => confirm("Reinstall? Files delete ho sakti hain!") && confirm("Pakka?") && act("settings", { action: "reinstall" }, "Reinstall shuru")}>♻ Reinstall server</Btn></div></div></>;
}
