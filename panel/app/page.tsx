"use client";
import React, { useCallback, useEffect, useRef, useState } from "react";
import dynamic from "next/dynamic";
const World = dynamic(() => import("./voxel"), { ssr: false });
import { Icon, Logo, Btn, Switch, Spark, Xp, Overlays, Sheet, Head, toast, confirmDlg, promptDlg } from "./ui";

type A = any;
async function call(route: string, body?: A): Promise<A> {
  const r = await fetch("/api/" + route, { method: body ? "POST" : "GET", headers: { "Content-Type": "application/json" }, body: body ? JSON.stringify(body) : undefined });
  const j = await r.json().catch(() => ({})); if (!r.ok) throw new Error(j.error || r.statusText); return j;
}
const act = async (route: string, body?: A, ok?: string) => { try { const j = await call(route, body); if (ok) toast(ok); return j; } catch (e: any) { toast(e.message, true); throw e; } };
const fmt = (n: number) => !n ? "0 B" : n < 1024 ? n + " B" : n < 1048576 ? (n / 1024).toFixed(1) + " KB" : n < 1073741824 ? (n / 1048576).toFixed(1) + " MB" : (n / 1073741824).toFixed(2) + " GB";
const upt = (ms: number) => { const s = Math.floor(ms / 1000), d = Math.floor(s / 86400); return `${d ? d + "d " : ""}${Math.floor(s % 86400 / 3600)}h ${Math.floor(s % 3600 / 60)}m`; };

const TABS: [string, string, string][] = [
  ["overview", "Overview", "overview"], ["console", "Console", "console"], ["files", "Files", "files"], ["players", "Players", "players"], ["plugins", "Plugins", "plugins"],
  ["mods", "Mods", "mods"], ["modpacks", "Modpacks", "modpacks"], ["worlds", "Worlds", "worlds"], ["properties", "Properties", "properties"], ["startup", "Startup", "startup"], ["backups", "Backups", "backups"], ["settings", "Settings", "settings"],
];

export default function Page() {
  const [auth, setAuth] = useState<boolean | null>(null);
  useEffect(() => { call("me").then(j => setAuth(j.authed)).catch(() => setAuth(false)); }, []);
  return <>
    <div className="app"><World />
      {auth === null ? null : !auth ? <div className="scroll full"><Login done={() => setAuth(true)} /></div> : <App out={async () => { await call("logout", {}); setAuth(false); }} />}
    </div>
    <Overlays />
  </>;
}

function Login({ done }: A) {
  const [p, setP] = useState(""); const [err, setErr] = useState(""); const [b, setB] = useState(false);
  const go = async () => { setB(true); try { await call("login", { password: p }); done(); } catch (e: any) { setErr(e.message); } setB(false); };
  return <main className="login"><form className="panel" onSubmit={e => { e.preventDefault(); go(); }}>
    <div style={{ display: "grid", placeItems: "center", marginBottom: 14 }}><Logo s={56} /></div>
    <div className="pix" style={{ fontSize: 28, fontWeight: 700 }}>Lendi Panel</div><p className="mut" style={{ margin: "6px 0 26px" }}>Sign in to manage your server.</p>
    <input type="password" placeholder="Password" aria-label="Password" value={p} onChange={e => setP(e.target.value)} autoFocus autoComplete="current-password" />
    <div style={{ height: 14 }} /><Btn c="pr" type="submit" disabled={b || !p}>Sign in</Btn>
    <p style={{ color: "#ff9a93", marginTop: 14, minHeight: 20, fontSize: 13 }}>{err}</p></form></main>;
}

function App({ out }: A) {
  const [tab, setTab] = useState("overview"); const [h, setH] = useState<A>(null); const [loading, setLoading] = useState(true);
  const poll = useCallback(async () => { try { setH(await call("health")); } catch (e: any) { if (/Sign in/.test(e.message)) location.reload(); } setLoading(false); }, []);
  useEffect(() => { poll(); const i = setInterval(poll, 8000); return () => clearInterval(i); }, [poll]);
  const f = h?.features || {};
  const [mob, setMob] = useState(false); const [more, setMore] = useState(false);
  useEffect(() => { const m = window.matchMedia("(max-width:900px)"); const u = () => setMob(m.matches); u(); m.addEventListener("change", u); return () => m.removeEventListener("change", u); }, []);
  const go = (k: string, nm: string, ft: string) => { if (f[ft] || loading) { setTab(k); setMore(false); } else toast(nm + " needs the API or SSH, which are currently unreachable.", true); };
  const item = (k: string, nm: string, ft: string) => { const ok = loading || f[ft]; return <div key={k} role="button" tabIndex={0} className={"navi " + (tab === k ? "on " : "") + (ok ? "" : "off")} onClick={() => go(k, nm, ft)} onKeyDown={e => e.key === "Enter" && go(k, nm, ft)}><span className="slot"><Icon n={k} /></span><span>{nm}</span></div>; };
  const chip = (ok: boolean, label: string, ms?: number, tip?: string) => <div className={"chip " + (ok ? "ok" : "err")} title={tip}><span className="sq" /><span>{label}</span>{ok && ms ? <span className="lbl dim">{ms} ms</span> : null}</div>;
  const state = h?.state;
  return <>
    <header className="top"><div className="brand"><Logo /><span className="nm">Lendi Panel</span></div>
      <div className="status">{h ? <>
        {chip(h.api.ok, "API", h.api.ms, h.api.err)}{chip(h.ssh.ok, "SSH", h.ssh.ms, h.ssh.err || (h.ports.ssh ? "" : "Port 2022 unreachable"))}{chip(h.ports.game, "Game")}
        <div className={"chip " + (state === "running" ? "ok" : "err")}><span className="sq" /><span className="lbl" style={{ textTransform: "capitalize" }}>{state || "Unknown"}</span></div></> : <div className="chip"><span className="sq" />Checking</div>}
        <span className="hide-m"><Btn c="gh" sm ico title="Refresh status" onClick={poll}><Icon n="refresh" /></Btn></span><Btn c="gh" sm ico title="Sign out" onClick={out}><Icon n="logout" /></Btn></div></header>
    <div className="body">
      <nav className="nav panel" aria-label="Sections">{(mob ? TABS.slice(0, 4) : TABS).map(([k, nm, ft]) => item(k, nm, ft))}
        {mob && <div role="button" tabIndex={0} className={"navi " + (TABS.slice(4).some(t => t[0] === tab) ? "on" : "")} onClick={() => setMore(true)}><span className="slot"><Icon n="plus" /></span><span>More</span></div>}</nav>
      <div className="scroll"><main className="view" key={tab}>
        {tab === "overview" && <Overview h={h} />}{tab === "console" && <Console />}{tab === "files" && <Files />}{tab === "players" && <Players />}
        {tab === "plugins" && <Plugins kind="plugins" />}{tab === "mods" && <Plugins kind="mods" />}{tab === "modpacks" && <Modrinth type="modpack" />}
        {tab === "worlds" && <Worlds />}{tab === "properties" && <Props />}{tab === "startup" && <Startup />}{tab === "backups" && <Backups />}{tab === "settings" && <Settings />}
      </main></div></div>
    {more && <Sheet onClose={() => setMore(false)} small><h3 className="lab">All sections</h3><div className="moregrid">{TABS.map(([k, nm, ft]) => { const ok = loading || f[ft]; return <button key={k} className={"mi " + (tab === k ? "on " : "") + (ok ? "" : "off")} onClick={() => go(k, nm, ft)}><span className="slot"><Icon n={k} /></span>{nm}</button>; })}</div></Sheet>}</>;
}

function Overview({ h }: A) {
  const [hist, setHist] = useState<A>({ cpu: [], mem: [], rx: [] }); const [sv, setSv] = useState<A>(null);
  useEffect(() => { call("server").then(setSv).catch(() => {}); }, []);
  useEffect(() => { const r = h?.res; if (!r) return; setHist((x: A) => ({ cpu: [...x.cpu, r.cpu_absolute].slice(-40), mem: [...x.mem, r.memory_bytes / 1048576].slice(-40), rx: [...x.rx, r.network_rx_bytes / 1024].slice(-40) })); }, [h]);
  const r = h?.res; const lim = sv?.limits || {}; const mp = r && lim.memory ? r.memory_bytes / 1048576 / lim.memory * 100 : 0; const dp = r && lim.disk ? r.disk_bytes / 1048576 / lim.disk * 100 : 0;
  const alloc = sv?.relationships?.allocations?.data?.[0]?.attributes;
  const pw = async (s: string, t: string, c: string, ic: string) => { if (await confirmDlg(`${t} the server?`, c === "dn", t)) act("power", { signal: s }, `${t} signal sent.`); };
  const down = h && !h.api.ok && !h.ssh.ok;
  return <><Head t={sv?.name || "Overview"} d={sv ? `${sv.node || ""} · ${alloc?.ip_alias || "paid34.skilloraclouds.com"}:${alloc?.port || 25589} · Bedrock port 25618` : "Live status of your server."} />
    {down && <div className="warnbar"><Icon n="alert" /><div><b>The host node is unreachable.</b> It may be under maintenance. Status refreshes every few seconds, and features unlock automatically as soon as the API or SSH responds.</div></div>}
    <div className="panel pad" style={{ marginBottom: 16 }}><div className="row"><h3 className="lab" style={{ margin: 0 }}>Power</h3><div className="sp" /><div className="power">
      <Btn c="pr" onClick={() => pw("start", "Start", "pr", "play")}><Icon n="play" />Start</Btn><Btn c="wn" onClick={() => pw("restart", "Restart", "wn", "restart")}><Icon n="restart" />Restart</Btn><Btn c="dn" onClick={() => pw("stop", "Stop", "dn", "stop")}><Icon n="stop" />Stop</Btn><Btn c="gh" onClick={() => pw("kill", "Force kill", "dn", "kill")}><Icon n="kill" />Kill</Btn></div></div></div>
    {!r ? <div className="grid">{[0, 1, 2, 3].map(i => <div key={i} className="skel tall" />)}</div> :
      <div className="grid">
        <div className="panel pad lift"><h3 className="lab">CPU</h3><div className="stat">{r.cpu_absolute.toFixed(1)}<small>%</small></div><Spark data={hist.cpu} color="#4dd2c4" /></div>
        <div className="panel pad lift"><h3 className="lab">Memory</h3><div className="stat">{fmt(r.memory_bytes)}</div><div className="mut" style={{ fontSize: 13, marginTop: 4 }}>of {lim.memory ? fmt(lim.memory * 1048576) : "unlimited"}</div><Xp v={mp} /></div>
        <div className="panel pad lift"><h3 className="lab">Disk</h3><div className="stat">{fmt(r.disk_bytes)}</div><div className="mut" style={{ fontSize: 13, marginTop: 4 }}>of {lim.disk ? fmt(lim.disk * 1048576) : "unlimited"}</div><Xp v={dp} /></div>
        <div className="panel pad lift"><h3 className="lab">Network</h3><div className="stat">{fmt(r.network_rx_bytes)}<small>in</small></div><div className="mut" style={{ fontSize: 13, marginTop: 4 }}>{fmt(r.network_tx_bytes)} out</div><Spark data={hist.rx} color="#f0b73e" /></div>
        <div className="panel pad lift"><h3 className="lab">Uptime</h3><div className="stat">{upt(r.uptime)}</div><div className="mut" style={{ fontSize: 13, marginTop: 4, textTransform: "capitalize" }}>{h.state}</div></div>
      </div>}
    <div className="panel pad" style={{ marginTop: 16 }}><h3 className="lab">Feature availability</h3><div className="row">{Object.entries(h?.features || {}).map(([k, v]: A) => <span key={k} className={"tag " + (v ? "ok" : "err")} style={{ textTransform: "capitalize" }}>{k}</span>)}</div></div></>;
}

function Console() {
  const [lines, setLines] = useState<string[]>([]); const [mode, setMode] = useState(""); const [st, setSt] = useState<A>(null); const [status, setStatus] = useState("");
  const [c, setC] = useState(""); const [hist, setHist] = useState<string[]>([]); const [hi, setHi] = useState(-1); const [live, setLive] = useState(true); const [flt, setFlt] = useState(""); const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    let es: EventSource | null = null, dead = false, t: any;
    const open = () => { if (dead) return; es = new EventSource("/api/stream");
      es.addEventListener("mode", (e: any) => setMode(JSON.parse(e.data))); es.addEventListener("line", (e: any) => setLines(l => [...l, JSON.parse(e.data)].slice(-1500)));
      es.addEventListener("snap", (e: any) => setLines(JSON.parse(e.data).split("\n"))); es.addEventListener("stats", (e: any) => setSt(JSON.parse(e.data))); es.addEventListener("status", (e: any) => setStatus(JSON.parse(e.data)));
      es.onerror = () => { es?.close(); t = setTimeout(open, 1200); }; };
    if (live) open(); return () => { dead = true; es?.close(); clearTimeout(t); };
  }, [live]);
  useEffect(() => { ref.current && live && (ref.current.scrollTop = ref.current.scrollHeight); }, [lines, live]);
  const send = async (x = c) => { if (!x.trim()) return; setHist(h => [x, ...h]); setHi(-1); setC(""); await act("cmd", { command: x }).catch(() => {}); };
  const col = (l: string) => /ERROR|Exception|SEVERE/.test(l) ? "e" : /WARN/.test(l) ? "w" : /joined|left the game|Done \(/.test(l) ? "i" : "";
  const quick = ["list", "save-all", "tps", "plugins", "whitelist reload", "time set day", "weather clear"];
  const shown = flt ? lines.filter(l => l.toLowerCase().includes(flt.toLowerCase())) : lines;
  return <><Head t="Console" d="Live server output and command input." right={<div className="row">{mode && <span className={"tag " + (mode === "websocket" ? "ok" : "warn")}>{mode === "websocket" ? "Live" : "Polling"}</span>}{status && <span className="tag" style={{ textTransform: "capitalize" }}>{status}</span>}</div>} />
    {st && <div className="row" style={{ marginBottom: 12 }}><span className="tag">CPU {st.cpu_absolute?.toFixed(1)}%</span><span className="tag">RAM {fmt(st.memory_bytes)}</span><span className="tag">Up {upt(st.uptime || 0)}</span></div>}
    <div className="term" ref={ref} role="log">{shown.length ? shown.map((l, i) => <div key={i} className={col(l)}>{l}</div>) : <span className="dim">Waiting for output…</span>}</div>
    <div className="row nw" style={{ marginTop: 12 }}><input className="mono" placeholder="Type a command and press Enter" aria-label="Command" value={c} onChange={e => setC(e.target.value)} onKeyDown={e => { if (e.key === "Enter") send(); if (e.key === "ArrowUp") { const n = Math.min(hi + 1, hist.length - 1); setHi(n); setC(hist[n] || ""); } if (e.key === "ArrowDown") { const n = Math.max(hi - 1, -1); setHi(n); setC(hist[n] || ""); } }} /><Btn c="pr" onClick={() => send()}>Send</Btn></div>
    <div className="row" style={{ marginTop: 12 }}><input placeholder="Filter output" aria-label="Filter output" style={{ maxWidth: 220 }} value={flt} onChange={e => setFlt(e.target.value)} /><Btn sm c="gh" onClick={() => setLines([])}>Clear</Btn><Btn sm c="gh" onClick={() => { const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([lines.join("\n")])); a.download = "console.log"; a.click(); }}><Icon n="download" />Save log</Btn><div className="row"><Switch on={live} set={setLive} label="Live updates" /><span className="mut" style={{ fontSize: 13 }}>Live updates</span></div></div>
    <div className="row" style={{ marginTop: 12 }}>{quick.map(q => <Btn key={q} sm c="gh" onClick={() => send(q)}>{q}</Btn>)}</div></>;
}

function Files() {
  const [dir, setDir] = useState("/"); const [fl, setFl] = useState<A[] | null>(null); const [ed, setEd] = useState<A>(null); const [sel, setSel] = useState<Set<string>>(new Set()); const [via, setVia] = useState(""); const up = useRef<HTMLInputElement>(null);
  const load = useCallback(async (d = dir) => { setFl(null); try { const j = await call("ls?dir=" + encodeURIComponent(d)); setFl(j.files); setVia(j.via); setSel(new Set()); } catch (e: any) { toast(e.message, true); setFl([]); } }, [dir]);
  useEffect(() => { load(); }, [dir]);
  const path = (n: string) => (dir === "/" ? "" : dir) + "/" + n; const crumbs = dir.split("/").filter(Boolean);
  const open = async (f: A) => { if (f.dir) return setDir(path(f.name)); if (f.size > 2e6) return toast("This file is larger than 2 MB. Download it instead.", true); try { const j = await call("read?file=" + encodeURIComponent(path(f.name))); setEd({ file: path(f.name), text: j.text }); } catch (e: any) { toast(e.message, true); } };
  const b64 = (b: Blob) => new Promise<string>(r => { const rd = new FileReader(); rd.onload = () => r((rd.result as string).split(",")[1]); rd.readAsDataURL(b); });
  const upl = async (fs: FileList) => { for (const f of Array.from(fs)) { try {
    if (f.size <= 3.2e6) await call("upload", { file: path(f.name), b64: await b64(f) });
    else { const CH = 2.5e6; for (let o = 0, n = 0; o < f.size; o += CH, n++) { toast(`Uploading ${f.name} (${Math.min(99, Math.round(o / f.size * 100))}%)`); await call("upload-chunk", { file: path(f.name), first: n === 0, b64: await b64(f.slice(o, o + CH)) }); } }
    toast(`${f.name} uploaded.`);
  } catch (e: any) { try { const u = (await call("upload-url")).attributes.url; const fd = new FormData(); fd.append("files", f, f.name); const r = await fetch(u + "&directory=" + encodeURIComponent(dir), { method: "POST", body: fd }); if (!r.ok) throw new Error("Direct upload failed (" + r.status + ")"); toast(`${f.name} uploaded.`); } catch { toast(`${f.name}: ${e.message}`, true); } } } load(); };
  const save = () => act("write", { file: ed.file, text: ed.text }, "File saved.");
  return <><Head t="Files" d="Browse, edit and upload server files." right={<span className="tag warn">via {via || "…"}</span>} />
    <div className="panel pad"><div className="row" style={{ marginBottom: 14 }}>
      <div className="crumbs"><button onClick={() => setDir("/")}>root</button>{crumbs.map((c, i) => <React.Fragment key={i}><span>/</span><button onClick={() => setDir("/" + crumbs.slice(0, i + 1).join("/"))}>{c}</button></React.Fragment>)}</div><div className="sp" />
      <Btn sm c="gh" onClick={async () => { const n = await promptDlg("New folder name"); n && act("mkdir", { path: path(n) }, "Folder created.").then(() => load()); }}><Icon n="folder" />Folder</Btn>
      <Btn sm c="gh" onClick={async () => { const n = await promptDlg("New file name"); n && act("write", { file: path(n), text: "" }, "File created.").then(() => load()); }}><Icon n="plus" />File</Btn>
      <Btn sm c="gh" onClick={() => up.current?.click()}><Icon n="upload" />Upload</Btn><input ref={up} type="file" multiple hidden onChange={e => e.target.files && upl(e.target.files)} />
      <Btn sm c="gh" onClick={async () => { const u = await promptDlg("File URL (jar, zip, …)"); u && act("pull", { url: u, dir }, "Downloaded to server.").then(() => load()); }}><Icon n="link" />From URL</Btn>
      {sel.size > 0 && <><Btn sm c="dn" onClick={async () => (await confirmDlg(`Delete ${sel.size} item(s)? This cannot be undone.`, true, "Delete")) && act("delete", { paths: [...sel].map(path) }, "Deleted.").then(() => load())}><Icon n="trash" />Delete {sel.size}</Btn><Btn sm c="gh" onClick={() => act("compress", { root: dir, files: [...sel] }, "Archive created.").then(() => load())}><Icon n="zip" />Archive</Btn></>}</div>
      {!fl ? <div className="skel" /> : <div className="tw"><table><thead><tr><th style={{ width: 36 }} /><th>Name</th><th>Size</th><th className="hide-s">Modified</th><th /></tr></thead><tbody>
        {dir !== "/" && <tr><td /><td><span className="link" onClick={() => setDir("/" + crumbs.slice(0, -1).join("/"))}><Icon n="up" />Parent folder</span></td><td /><td className="hide-s" /><td /></tr>}
        {fl.map(f => <tr key={f.name}><td><input type="checkbox" aria-label={"Select " + f.name} checked={sel.has(f.name)} onChange={e => { const s = new Set(sel); e.target.checked ? s.add(f.name) : s.delete(f.name); setSel(s); }} /></td>
          <td><span className="link" onClick={() => open(f)}><Icon n={f.dir ? "folder" : /\.(zip|gz|tar)/.test(f.name) ? "zip" : "file"} />{f.name}</span></td><td className="mut">{f.dir ? "" : fmt(f.size)}</td><td className="mut hide-s">{f.mtime ? new Date(f.mtime).toLocaleString() : ""}</td>
          <td><div className="row nw" style={{ gap: 4, justifyContent: "flex-end" }}>{!f.dir && <Btn sm ico c="gh" title="Download" href={"/api/download?file=" + encodeURIComponent(path(f.name))}><Icon n="download" /></Btn>}{/\.zip$/.test(f.name) && <Btn sm ico c="gh" title="Extract" onClick={() => act("decompress", { root: dir, file: f.name }, "Extracted.").then(() => load())}><Icon n="zip" /></Btn>}<Btn sm ico c="gh" title="Rename" onClick={async () => { const n = await promptDlg("Rename to", f.name); n && n !== f.name && act("rename", { from: path(f.name), to: path(n) }, "Renamed.").then(() => load()); }}><Icon n="edit" /></Btn></div></td></tr>)}
        {!fl.length && <tr><td colSpan={5} className="mut">This folder is empty.</td></tr>}</tbody></table></div>}</div>
    {ed && <Sheet onClose={() => setEd(null)}><div className="row" style={{ marginBottom: 12 }}><b className="mono" style={{ fontSize: 13 }}>{ed.file}</b><div className="sp" /><Btn c="pr" onClick={save}><Icon n="save" />Save</Btn><Btn c="gh" onClick={() => setEd(null)}>Close</Btn></div><textarea className="editor" spellCheck={false} value={ed.text} onChange={e => setEd({ ...ed, text: e.target.value })} onKeyDown={e => { if ((e.ctrlKey || e.metaKey) && e.key === "s") { e.preventDefault(); save(); } }} /></Sheet>}</>;
}

function Players() {
  const [d, setD] = useState<A>(null); const [n, setN] = useState("");
  const load = useCallback(async (post = false) => { try { setD(await (post ? call("players", {}) : call("players"))); } catch (e: any) { toast(e.message, true); } }, []);
  useEffect(() => { load(); }, [load]);
  const run = async (c: string) => { await act("cmd", { command: c }, `Ran: ${c}`).catch(() => {}); setTimeout(() => load(), 1500); };
  const av = (nm: string) => <img className="avatar" src={`https://minotar.net/helm/${nm}/32`} alt="" loading="lazy" />;
  const isOp = (nm: string) => d?.ops?.some((o: A) => o.name?.toLowerCase() === nm.toLowerCase());
  const list = (items: A[], act2?: (o: A) => React.ReactNode, empty = "None") => items.length ? items.map((o: A) => <div key={o.uuid || o} className="row nw" style={{ marginBottom: 8 }}>{av(o.name || o)}<span style={{ fontWeight: 500 }}>{o.name || o}</span>{o.level && <span className="tag">Level {o.level}</span>}<div className="sp" />{act2 && act2(o)}</div>) : <p className="mut">{empty}</p>;
  return <><Head t="Players" d="Operators, whitelist, bans and who is online." />
    <div className="panel pad" style={{ marginBottom: 16 }}><div className="row"><input placeholder="Player name" aria-label="Player name" value={n} onChange={e => setN(e.target.value)} style={{ maxWidth: 260 }} />
      {([["op", "Op", "pr"], ["deop", "Deop", "gh"], ["whitelist add", "Whitelist", "gh"], ["whitelist remove", "Unwhitelist", "gh"], ["kick", "Kick", "wn"], ["ban", "Ban", "dn"], ["pardon", "Pardon", "gh"]] as A[]).map(([c, l, k]) => <Btn key={c} sm c={k} onClick={() => n && run(`${c} ${n}`)}>{l}</Btn>)}<Btn sm c="gh" onClick={() => load(true)}><Icon n="refresh" />Refresh online</Btn></div></div>
    {!d ? <div className="skel" /> : <div className="grid g2">
      <div className="panel pad"><h3 className="lab">Online ({d.online.length}{d.max ? "/" + d.max : ""})</h3>{list(d.online.map((x: string) => ({ name: x })), o => <><Btn sm c="gh" onClick={() => run("kick " + o.name)}>Kick</Btn><Btn sm c="dn" onClick={() => run("ban " + o.name)}>Ban</Btn></>, "No one is online, or press Refresh online.")}</div>
      <div className="panel pad"><h3 className="lab">Operators ({d.ops.length})</h3>{list(d.ops, o => <Btn sm c="gh" onClick={() => run("deop " + o.name)}>Deop</Btn>)}</div>
      <div className="panel pad"><h3 className="lab">Whitelist ({d.whitelist.length})</h3>{list(d.whitelist, o => <Btn sm c="gh" onClick={() => run("whitelist remove " + o.name)}>Remove</Btn>, "The whitelist is empty.")}</div>
      <div className="panel pad"><h3 className="lab">Banned ({d.bans.length})</h3>{list(d.bans, o => <Btn sm c="gh" onClick={() => run("pardon " + o.name)}>Pardon</Btn>, "No banned players.")}</div>
      <div className="panel pad" style={{ gridColumn: "1/-1" }}><h3 className="lab">Known players ({d.cache.length})</h3><div className="row">{d.cache.map((o: A) => <button key={o.uuid} className="chip" style={{ cursor: "pointer", color: "var(--tx)" }} onClick={() => setN(o.name)}>{av(o.name)}{o.name}</button>)}</div></div></div>}</>;
}

function Plugins({ kind }: A) {
  const [d, setD] = useState<A>(null); const [s, setS] = useState(false);
  const load = useCallback(async () => { try { setD(await call("plugins?dir=" + kind)); } catch (e: any) { toast(e.message, true); } }, [kind]);
  useEffect(() => { load(); }, [load]); const T = kind === "mods" ? "Mods" : "Plugins";
  return <><Head t={T} d={`Enable, disable or remove ${kind}. Changes apply after a restart.`} right={<div className="row"><Btn c="pr" onClick={() => setS(true)}><Icon n="search" />Browse Modrinth</Btn><Btn c="wn" onClick={async () => (await confirmDlg("Restart the server now?", false, "Restart")) && act("power", { signal: "restart" }, "Restart signal sent.")}><Icon n="restart" />Restart</Btn></div>} />
    <div className="row" style={{ marginBottom: 14 }}><span className="tag ok">{d?.items.filter((i: A) => i.enabled).length ?? 0} enabled</span><span className="tag err">{d?.items.filter((i: A) => !i.enabled).length ?? 0} disabled</span></div>
    <div className="panel pad">{!d ? <div className="skel" /> : <div className="tw"><table><thead><tr><th>Name</th><th>Size</th><th>Enabled</th><th /></tr></thead><tbody>{d.items.map((i: A) => <tr key={i.name}><td><span style={{ display: "inline-flex", gap: 9, alignItems: "center" }}><Icon n="plugins" />{i.name.replace(/\.off$/, "")}</span></td><td className="mut">{fmt(i.size)}</td>
      <td><Switch on={i.enabled} label={"Toggle " + i.name} set={() => act("toggle", { file: d.dir + "/" + i.name }, "Updated. Restart to apply.").then(load)} /></td>
      <td style={{ textAlign: "right" }}><Btn sm ico c="dn" title="Delete" onClick={async () => (await confirmDlg(`Delete ${i.name}?`, true, "Delete")) && act("delete", { paths: [d.dir + "/" + i.name] }, "Deleted.").then(load)}><Icon n="trash" /></Btn></td></tr>)}{!d.items.length && <tr><td colSpan={4} className="mut">Nothing installed.</td></tr>}</tbody></table></div>}</div>
    {s && <Sheet onClose={() => { setS(false); load(); }}><Modrinth type={kind === "mods" ? "mod" : "plugin"} /></Sheet>}</>;
}

function Modrinth({ type }: A) {
  const [q, setQ] = useState(""); const [r, setR] = useState<A[]>([]); const [busy, setBusy] = useState(""); const [mc, setMc] = useState(""); const [ld, setLd] = useState(true);
  const go = async () => { setLd(true); try { setR((await call(`search?type=${type}&q=${encodeURIComponent(q)}`)).hits || []); } catch (e: any) { toast(e.message, true); } setLd(false); };
  useEffect(() => { go(); }, []);
  return <><Head t={type === "modpack" ? "Modpacks" : type === "mod" ? "Find mods" : "Find plugins"} d={type === "modpack" ? "Modpack files are saved to /modpacks. Extract or import them from the Files tab." : "Search Modrinth and install directly onto the server."} />
    <div className="row nw" style={{ marginBottom: 16 }}><input placeholder="Search Modrinth" aria-label="Search" value={q} onChange={e => setQ(e.target.value)} onKeyDown={e => e.key === "Enter" && go()} /><input placeholder="Game version (optional)" aria-label="Game version" style={{ maxWidth: 210 }} value={mc} onChange={e => setMc(e.target.value)} /><Btn c="pr" onClick={go}><Icon n="search" />Search</Btn></div>
    {ld ? <div className="grid"><div className="skel" /><div className="skel" /><div className="skel" /></div> : <div className="grid">{r.map(p => <div key={p.project_id} className="panel pad lift col"><div className="row nw">{p.icon_url ? <img src={p.icon_url} width={44} height={44} style={{ borderRadius: 4, border: "2px solid #0a0a0a" }} alt="" /> : <div className="avatar" style={{ width: 44, height: 44 }} />}<div style={{ minWidth: 0 }}><b>{p.title}</b><div className="mut" style={{ fontSize: 12 }}>{p.downloads?.toLocaleString()} downloads · {p.author}</div></div></div>
      <p className="mut" style={{ fontSize: 13, flex: 1 }}>{p.description}</p>
      <Btn c="pr" sm disabled={busy === p.project_id} onClick={async () => { setBusy(p.project_id); try { const j = await act("install", { id: p.project_id, type, mc }); toast(`${j.file} installed to ${j.dir}`); } catch {} setBusy(""); }}><Icon n="download" />{busy === p.project_id ? "Installing…" : "Install"}</Btn></div>)}{!r.length && <p className="mut">No results.</p>}</div>}</>;
}

function Worlds() {
  const [ws, setWs] = useState<A[] | null>(null); const [sz, setSz] = useState<A>({}); const [out, setOut] = useState(""); const [f, setF] = useState<A>({ name: "", env: "normal", type: "normal", seed: "", gen: "" }); const [imp, setImp] = useState(""); const [cl, setCl] = useState<A>({ a: "", b: "" }); const [bord, setBord] = useState("2000"); const [gr, setGr] = useState<A>({});
  const load = () => call("worlds").then(j => setWs(j.worlds)).catch(e => { toast(e.message, true); setWs([]); }); useEffect(() => { load(); }, []);
  const run = (c: string) => act("cmd", { command: c }, `Ran: ${c}`);
  const mv = async (c: string) => { try { setOut((await call("mvlist", { command: c })).log); } catch (e: any) { toast(e.message, true); } };
  const rules = ["keepInventory", "doDaylightCycle", "doWeatherCycle", "doMobSpawning", "mobGriefing", "doFireTick", "pvp", "doImmediateRespawn", "naturalRegeneration", "showDeathMessages", "announceAdvancements", "doInsomnia", "fallDamage", "fireDamage", "drowningDamage", "doEntityDrops", "doMobLoot", "doTileDrops", "commandBlockOutput", "doPatrolSpawning", "doTraderSpawning", "freezeDamage", "forgiveDeadPlayers", "universalAnger"];
  return <><Head t="Worlds" d="Manage world folders and Multiverse worlds, time, weather and game rules." />
    <div className="panel pad" style={{ marginBottom: 16 }}><h3 className="lab">World folders ({ws?.length ?? "…"})</h3>{!ws ? <div className="skel" /> : <div className="grid">{ws.map(w => <div key={w.path} className="panel pad lift"><div className="row nw"><Icon n="worlds" /><b>{w.name}</b><span className="tag" style={{ marginLeft: "auto" }}>{w.kind}</span></div><div className="mut mono" style={{ fontSize: 12, margin: "8px 0 12px", wordBreak: "break-all" }}>{w.path}{sz[w.path] != null ? " · " + fmt(sz[w.path]) : ""}</div><div className="row" style={{ gap: 6 }}>
      <Btn sm c="gh" onClick={async () => { try { const j = await call("size?dir=" + encodeURIComponent(w.path)); setSz((x: A) => ({ ...x, [w.path]: j.bytes })); } catch (e: any) { toast(e.message, true); } }}><Icon n="ruler" />Size</Btn>
      <Btn sm c="gh" onClick={() => act("compress", { root: w.path.slice(0, w.path.lastIndexOf("/")) || "/", files: [w.name] }, "Archive is being created.")}><Icon n="zip" />Archive</Btn>
      <Btn sm c="gh" onClick={() => run(`mv load ${w.name}`)}>Load</Btn><Btn sm c="gh" onClick={() => run(`mv unload ${w.name}`)}>Unload</Btn>
      <Btn sm ico c="dn" title="Delete folder" onClick={async () => (await confirmDlg(`Delete the folder ${w.name}? Unload it first. This cannot be undone.`, true, "Delete")) && act("delete", { paths: [w.path] }, "Deleted.").then(load)}><Icon n="trash" /></Btn></div></div>)}{!ws.length && <p className="mut">No world folders found.</p>}</div>}</div>
    <div className="grid g2">
      <div className="panel pad"><h3 className="lab">Multiverse</h3><div className="row">{["mv list", "mv who", "mv info"].map(c => <Btn key={c} sm c="gh" onClick={() => mv(c)}>{c}</Btn>)}<Btn sm c="gh" onClick={() => run("save-all")}>save-all</Btn></div>{out && <pre className="term mono" style={{ height: "auto", maxHeight: 220, marginTop: 12 }}>{out}</pre>}</div>
      <div className="panel pad"><h3 className="lab">Create world</h3><div className="col"><input placeholder="World name" aria-label="World name" value={f.name} onChange={e => setF({ ...f, name: e.target.value })} /><div className="row nw"><select aria-label="Environment" value={f.env} onChange={e => setF({ ...f, env: e.target.value })}>{["normal", "nether", "end"].map(x => <option key={x}>{x}</option>)}</select><select aria-label="World type" value={f.type} onChange={e => setF({ ...f, type: e.target.value })}>{["normal", "flat", "large_biomes", "amplified"].map(x => <option key={x}>{x}</option>)}</select></div><div className="row nw"><input placeholder="Seed (optional)" aria-label="Seed" value={f.seed} onChange={e => setF({ ...f, seed: e.target.value })} /><input placeholder="Generator (optional)" aria-label="Generator" value={f.gen} onChange={e => setF({ ...f, gen: e.target.value })} /></div><div><Btn c="pr" onClick={() => f.name && run(`mv create ${f.name} ${f.env} -t ${f.type}${f.seed ? " -s " + f.seed : ""}${f.gen ? " -g " + f.gen : ""}`).then(() => setTimeout(load, 4000))}><Icon n="plus" />Create</Btn></div></div></div>
      <div className="panel pad"><h3 className="lab">Import, clone, remove</h3><div className="col"><div className="row nw"><input placeholder="Folder name" aria-label="Folder name" value={imp} onChange={e => setImp(e.target.value)} /><Btn sm c="gh" onClick={() => imp && run(`mv import ${imp} normal`)}>Import</Btn></div><div className="row nw"><input placeholder="Source" aria-label="Source world" value={cl.a} onChange={e => setCl({ ...cl, a: e.target.value })} /><input placeholder="New name" aria-label="New world name" value={cl.b} onChange={e => setCl({ ...cl, b: e.target.value })} /><Btn sm c="gh" onClick={() => cl.a && cl.b && run(`mv clone ${cl.a} ${cl.b}`)}>Clone</Btn></div><div className="row"><Btn sm c="gh" onClick={() => imp && run(`mv remove ${imp}`)}>Unregister</Btn><Btn sm c="dn" onClick={async () => imp && (await confirmDlg(`Delete world ${imp} completely?`, true, "Delete")) && run(`mv delete ${imp}`).then(() => run("mv confirm"))}>Delete world</Btn></div></div></div>
      <div className="panel pad"><h3 className="lab">Time, weather, difficulty</h3><div className="col"><div className="row">{["day", "noon", "night", "midnight"].map(t => <Btn key={t} sm c="gh" onClick={() => run("time set " + t)}>{t}</Btn>)}</div><div className="row">{["clear", "rain", "thunder"].map(t => <Btn key={t} sm c="gh" onClick={() => run("weather " + t)}>{t}</Btn>)}</div><div className="row">{["peaceful", "easy", "normal", "hard"].map(t => <Btn key={t} sm c="gh" onClick={() => run("difficulty " + t)}>{t}</Btn>)}</div></div></div>
      <div className="panel pad"><h3 className="lab">Spawn, border, seed</h3><div className="col"><div className="row"><Btn sm c="gh" onClick={() => run("setworldspawn")}>Set world spawn</Btn><Btn sm c="gh" onClick={() => run("seed")}>Show seed</Btn></div><div className="row nw"><input value={bord} aria-label="Border size" onChange={e => setBord(e.target.value)} style={{ maxWidth: 120 }} /><Btn sm c="gh" onClick={() => run("worldborder set " + bord)}>Set border</Btn><Btn sm c="gh" onClick={() => run("worldborder get")}>Get</Btn></div></div></div>
      <div className="panel pad" style={{ gridColumn: "1/-1" }}><h3 className="lab">Game rules</h3><div className="grid" style={{ gridTemplateColumns: "repeat(auto-fill,minmax(230px,1fr))", gap: 10 }}>{rules.map(r => <div key={r} className="row nw" style={{ justifyContent: "space-between", padding: "8px 12px", background: "rgba(0,0,0,.3)", borderRadius: 4, border: "1px solid var(--line)" }}><span style={{ fontSize: 13 }}>{r}</span><Switch on={gr[r] === true} label={r} set={(v: boolean) => { setGr({ ...gr, [r]: v }); run(`gamerule ${r} ${v}`); }} /></div>)}</div><p className="mut" style={{ fontSize: 12, marginTop: 10 }}>Each toggle sends the command immediately and applies to the world the console runs in.</p></div></div></>;
}

function Props() {
  const [v, setV] = useState<A>(null); const [o, setO] = useState<A>({}); const [f, setF] = useState("");
  useEffect(() => { call("props").then(j => { setV(j.values); setO(j.values); }).catch(e => toast(e.message, true)); }, []);
  if (!v) return <><Head t="Properties" /><div className="skel" /></>;
  const keys = Object.keys(v).filter(k => k.includes(f)); const dirty = Object.keys(o).filter(k => o[k] !== v[k]);
  return <><Head t="Properties" d="Edit server.properties. A backup copy is saved before every change." right={<Btn c="pr" disabled={!dirty.length} onClick={() => act("props", { values: Object.fromEntries(dirty.map(k => [k, o[k]])) }, "Saved. Restart to apply.").then(() => setV({ ...o }))}><Icon n="save" />Save{dirty.length ? ` (${dirty.length})` : ""}</Btn>} />
    <input placeholder="Filter properties" aria-label="Filter" value={f} onChange={e => setF(e.target.value)} style={{ maxWidth: 320, marginBottom: 16 }} />
    <div className="grid">{keys.map(k => <div key={k} className="panel pad" style={{ padding: 14, borderColor: o[k] !== v[k] ? "var(--warn)" : undefined }}><label className="mut mono" style={{ fontSize: 12, display: "block", marginBottom: 8 }}>{k}</label>
      {o[k] === "true" || o[k] === "false" ? <div className="row"><Switch on={o[k] === "true"} label={k} set={(x: boolean) => setO({ ...o, [k]: String(x) })} /><span className="mut" style={{ fontSize: 13 }}>{o[k]}</span></div> : <input aria-label={k} value={o[k]} onChange={e => setO({ ...o, [k]: e.target.value })} />}</div>)}</div></>;
}

function Startup() {
  const [d, setD] = useState<A>(null); const load = () => call("startup").then(setD).catch(e => toast(e.message, true)); useEffect(() => { load(); }, []);
  if (!d) return <><Head t="Startup" /><div className="skel" /></>; const m = d.meta || {};
  return <><Head t="Startup" d="Launch command and startup variables." />
    <div className="panel pad" style={{ marginBottom: 16 }}><h3 className="lab">Startup command</h3><div className="mono" style={{ fontSize: 13, wordBreak: "break-all", color: "#cfd8cb" }}>{m.raw_startup_command}</div><p className="mut" style={{ fontSize: 13, marginTop: 10 }}>Docker image: {m.docker_images ? Object.values(m.docker_images).join(", ") : "n/a"}</p></div>
    <div className="grid">{d.data.map((x: A) => <VarBox key={x.attributes.env_variable} a={x.attributes} reload={load} />)}</div></>;
}
function VarBox({ a, reload }: A) {
  const [v, setV] = useState(a.server_value ?? a.default_value ?? "");
  return <div className="panel pad col"><div><b>{a.name}</b><p className="mut" style={{ fontSize: 13 }}>{a.description}</p></div><input aria-label={a.name} value={v} disabled={!a.is_editable} onChange={e => setV(e.target.value)} /><div className="row"><span className="tag mono">{a.env_variable}</span><div className="sp" /><Btn sm c="pr" disabled={!a.is_editable} onClick={() => act("startup", { key: a.env_variable, value: v }, `${a.name} saved.`).then(reload)}>Save</Btn></div></div>;
}

function Backups() {
  const [d, setD] = useState<A>(null); const load = () => call("backups").then(setD).catch(e => toast(e.message, true)); useEffect(() => { load(); }, []);
  return <><Head t="Backups" d={d ? `${d.meta?.backup_count ?? d.data.length} of ${d.meta?.backup_limit ?? "unlimited"} backups used.` : "Create and restore server backups."} right={<Btn c="pr" onClick={async () => { const n = await promptDlg("Backup name (optional)"); n !== null && act("backups", { action: "create", name: n }, "Backup started.").then(() => setTimeout(load, 2000)); }}><Icon n="plus" />Create backup</Btn>} />
    <div className="panel pad">{!d ? <div className="skel" /> : <div className="tw"><table><thead><tr><th>Name</th><th>Size</th><th className="hide-s">Created</th><th /></tr></thead><tbody>{d.data.map((b: A) => { const a = b.attributes; return <tr key={a.uuid}><td><span style={{ display: "inline-flex", gap: 9, alignItems: "center" }}><Icon n="backups" />{a.name}</span> {a.is_locked && <span className="tag warn">Locked</span>} {!a.completed_at && <span className="tag">Running</span>}</td><td className="mut">{fmt(a.bytes)}</td><td className="mut hide-s">{new Date(a.created_at).toLocaleString()}</td>
      <td><div className="row nw" style={{ gap: 4, justifyContent: "flex-end" }}><Btn sm ico c="gh" title="Download" onClick={async () => { const j = await act("backups", { action: "download", uuid: a.uuid }); window.open(j.attributes.url); }}><Icon n="download" /></Btn><Btn sm ico c="wn" title="Restore" onClick={async () => { if (await confirmDlg("Restore this backup? The server must be stopped.", false, "Restore")) { const t = await confirmDlg("Delete existing files before restoring?", true, "Delete first"); act("backups", { action: "restore", uuid: a.uuid, truncate: t }, "Restore started."); } }}><Icon n="restart" /></Btn><Btn sm ico c="gh" title="Lock or unlock" onClick={() => act("backups", { action: "lock", uuid: a.uuid }, "Lock toggled.").then(load)}><Icon n="lock" /></Btn><Btn sm ico c="dn" title="Delete" onClick={async () => (await confirmDlg("Delete this backup?", true, "Delete")) && act("backups", { action: "delete", uuid: a.uuid }, "Deleted.").then(load)}><Icon n="trash" /></Btn></div></td></tr>; })}{!d.data.length && <tr><td colSpan={4} className="mut">No backups yet.</td></tr>}</tbody></table></div>}</div></>;
}

function Settings() {
  const [s, setS] = useState<A>(null); const [net, setNet] = useState<A>(null); const [sch, setSch] = useState<A>(null);
  useEffect(() => { call("settings").then(setS).catch(() => {}); call("network").then(setNet).catch(() => {}); call("schedules").then(setSch).catch(() => {}); }, []);
  if (!s) return <><Head t="Settings" /><div className="skel" /></>;
  return <><Head t="Settings" d="Server identity, connection details and limits." /><div className="grid g2">
    <div className="panel pad col"><h3 className="lab">Server</h3><input aria-label="Name" value={s.name} onChange={e => setS({ ...s, name: e.target.value })} /><input aria-label="Description" placeholder="Description" value={s.description || ""} onChange={e => setS({ ...s, description: e.target.value })} /><div><Btn c="pr" onClick={() => act("settings", { action: "rename", name: s.name, description: s.description || "" }, "Saved.")}>Save changes</Btn></div></div>
    <div className="panel pad"><h3 className="lab">SFTP</h3><div className="mono" style={{ fontSize: 15 }}>{s.sftp_details?.ip}:{s.sftp_details?.port}</div><p className="mut" style={{ fontSize: 13, marginTop: 6 }}>Username: {s.sftp_details?.username || "n/a"}</p></div>
    <div className="panel pad"><h3 className="lab">Limits</h3>{Object.entries(s.limits || {}).map(([k, v]: A) => <div key={k} className="row" style={{ justifyContent: "space-between", padding: "4px 0" }}><span className="mut" style={{ textTransform: "capitalize" }}>{k.replace(/_/g, " ")}</span><b>{String(v)}</b></div>)}</div>
    <div className="panel pad"><h3 className="lab">Network</h3>{(net?.data || []).map((x: A) => <div key={x.attributes.id} className="row"><span className="mono">{x.attributes.ip_alias || x.attributes.ip}:{x.attributes.port}</span>{x.attributes.is_default && <span className="tag ok">Primary</span>}</div>)}</div>
    <div className="panel pad"><h3 className="lab">Schedules</h3>{(sch?.data || []).map((x: A) => <div key={x.attributes.id} className="row" style={{ marginBottom: 6 }}><b>{x.attributes.name}</b><span className="mut mono" style={{ fontSize: 12 }}>{x.attributes.cron?.minute} {x.attributes.cron?.hour} {x.attributes.cron?.day_of_month} {x.attributes.cron?.month} {x.attributes.cron?.day_of_week}</span><span className={"tag " + (x.attributes.is_active ? "ok" : "")}>{x.attributes.is_active ? "Active" : "Off"}</span></div>)}{!(sch?.data || []).length && <p className="mut">No schedules.</p>}</div>
    <div className="panel pad" style={{ borderColor: "rgba(229,83,75,.4)" }}><h3 className="lab">Danger zone</h3><p className="mut" style={{ fontSize: 13, marginBottom: 12 }}>Reinstalling re-runs the server install script and can delete files.</p><Btn c="dn" onClick={async () => (await confirmDlg("Reinstall the server? Files may be deleted.", true, "Reinstall")) && (await confirmDlg("This is irreversible. Continue?", true, "Yes, reinstall")) && act("settings", { action: "reinstall" }, "Reinstall started.")}>Reinstall server</Btn></div></div></>;
}
