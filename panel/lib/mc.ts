import { Client } from "ssh2";
import net from "net";

export const ENV = () => ({
  panel: process.env.PANEL_URL || "https://panel.skilloraclouds.com",
  key: (process.env.PANEL_KEY || "").trim(),
  sid: process.env.SERVER_ID || "a8cf0a4a",
  host: process.env.SFTP_HOST || "paid40.skilloraclouds.com",
  port: Number(process.env.SFTP_PORT || 2022),
  user: process.env.SFTP_USER || "redshotog.a8cf0a4a",
  gport: Number(process.env.GAME_PORT || 20055),
});

const to = (ms: number) => AbortSignal.timeout(ms);

export async function api(path: string, method = "GET", body?: any, raw?: string, ms = 20000): Promise<any> {
  const e = ENV();
  if (!e.key) throw new Error("PANEL_KEY is not set");
  const r = await fetch(`${e.panel}/api/client${path}`, {
    method, signal: to(ms),
    headers: { Authorization: "Bearer " + e.key, Accept: "application/json", "Content-Type": raw !== undefined ? "text/plain" : "application/json", "User-Agent": "lendi-panel/1" },
    body: raw !== undefined ? raw : body !== undefined ? JSON.stringify(body) : undefined,
  });
  const t = await r.text();
  if (!r.ok) throw new Error(`API ${r.status}: ${t.slice(0, 200)}`);
  try { return JSON.parse(t); } catch { return t; }
}
export const sp = (p: string) => `/servers/${ENV().sid}${p}`;
const q = (s: string) => encodeURIComponent(s);

function tcp(host: string, port: number, ms = 5000): Promise<boolean> {
  return new Promise(res => {
    const s = new net.Socket(); let done = false;
    const f = (v: boolean) => { if (!done) { done = true; s.destroy(); res(v); } };
    s.setTimeout(ms); s.once("connect", () => f(true)); s.once("timeout", () => f(false)); s.once("error", () => f(false));
    s.connect(port, host);
  });
}

function pem(): string {
  const raw = (process.env.SFTP_KEY || "").replace(/\\n/g, "\n");
  const m = raw.match(/-----BEGIN ([A-Z ]+)-----([\s\S]*?)-----END \1-----/);
  let kind: string, body: string;
  if (m) { kind = m[1]; body = m[2].replace(/\s+/g, ""); }
  else if (raw.trim().startsWith("b3BlbnNzaC1rZXk")) { kind = "OPENSSH PRIVATE KEY"; body = raw.replace(/\s+/g, ""); }
  else throw new Error("SFTP_KEY is missing or malformed");
  return `-----BEGIN ${kind}-----\n${body.match(/.{1,70}/g)!.join("\n")}\n-----END ${kind}-----\n`;
}

export async function withSftp<T>(fn: (s: any) => Promise<T>): Promise<T> {
  const e = ENV();
  return new Promise<T>((resolve, reject) => {
    const c = new Client(); let fin = false;
    const end = (err?: any, v?: T) => { if (fin) return; fin = true; try { c.end(); } catch {} err ? reject(err) : resolve(v as T); };
    const timer = setTimeout(() => end(new Error("SFTP timeout")), 45000);
    c.on("ready", () => c.sftp(async (err, s) => {
      if (err) return end(err);
      try { const v = await fn(s); clearTimeout(timer); end(undefined, v); } catch (x) { clearTimeout(timer); end(x); }
    })).on("error", x => { clearTimeout(timer); end(x); });
    try { c.connect({ host: e.host, port: e.port, username: e.user, privateKey: pem(), readyTimeout: 15000 }); } catch (x) { end(x); }
  });
}
const P = <T,>(f: (cb: (e: any, v?: T) => void) => void) => new Promise<T>((res, rej) => f((e, v) => (e ? rej(e) : res(v as T))));

export async function health() {
  const e = ENV(); const out: any = { time: Date.now() };
  const t0 = Date.now();
  try { const r = await api(sp("/resources"), "GET", undefined, undefined, 8000); out.api = { ok: true, ms: Date.now() - t0 }; out.state = r.attributes.current_state; out.res = r.attributes.resources; }
  catch (x: any) { out.api = { ok: false, err: String(x.message).slice(0, 160) }; }
  const [ssh, game, panel] = await Promise.all([tcp(e.host, e.port), tcp(e.host, e.gport), tcp(new URL(e.panel).hostname, 443)]);
  out.ports = { ssh, game, panel };
  out.ssh = { ok: false };
  if (ssh) { const t1 = Date.now(); try { await withSftp(async s => { await P(cb => s.readdir("/", cb)); }); out.ssh = { ok: true, ms: Date.now() - t1 }; } catch (x: any) { out.ssh = { ok: false, err: String(x.message).slice(0, 120) }; } }
  const a = out.api.ok, s = out.ssh.ok;
  out.features = { overview: a, console: a, power: a, files: a || s, plugins: a || s, mods: a || s, worlds: a || s, properties: a || s, players: a || s, startup: a, backups: a, settings: a, modpacks: a || s };
  return out;
}

// ---------- unified filesystem (API first, SFTP fallback)
let prefer: "api" | "sftp" = "api";
async function either<T>(fa: () => Promise<T>, fs: () => Promise<T>): Promise<T> {
  const order = prefer === "api" ? [fa, fs] : [fs, fa]; let last: any;
  for (const f of order) { try { const v = await f(); prefer = f === fa ? "api" : "sftp"; return v; } catch (x) { last = x; } }
  throw last;
}
export const via = () => prefer;
const norm = (p: string) => ("/" + p).replace(/\/+/g, "/");

export async function list(dir: string) {
  dir = norm(dir);
  return either(async () => {
    const r = await api(sp(`/files/list?directory=${q(dir)}`));
    return r.data.map((d: any) => ({ name: d.attributes.name, dir: !d.attributes.is_file, size: d.attributes.size, mtime: d.attributes.modified_at }));
  }, () => withSftp(async s => {
    const l: any[] = await P(cb => s.readdir(dir, cb));
    return l.map(a => ({ name: a.filename, dir: a.attrs.isDirectory(), size: a.attrs.size, mtime: new Date(a.attrs.mtime * 1000).toISOString() }));
  })).then((l: any[]) => l.sort((a, b) => (b.dir as any) - (a.dir as any) || a.name.localeCompare(b.name)));
}
export async function readBuf(p: string): Promise<Buffer> {
  p = norm(p);
  return either(async () => {
    const e = ENV(); const r = await fetch(`${e.panel}/api/client${sp("/files/contents?file=" + q(p))}`, { headers: { Authorization: "Bearer " + e.key }, signal: to(30000) });
    if (!r.ok) throw new Error("API " + r.status); return Buffer.from(await r.arrayBuffer());
  }, () => withSftp(async s => { const chunks: Buffer[] = []; await new Promise<void>((res, rej) => { const st = s.createReadStream(p); st.on("data", (c: Buffer) => chunks.push(c)); st.on("end", res); st.on("error", rej); }); return Buffer.concat(chunks); }));
}
export const read = async (p: string) => (await readBuf(p)).toString("utf8");
export async function write(p: string, data: Buffer | string) {
  p = norm(p); const buf = Buffer.isBuffer(data) ? data : Buffer.from(data);
  return either(async () => {
    const e = ENV(); const r = await fetch(`${e.panel}/api/client${sp("/files/write?file=" + q(p))}`, { method: "POST", headers: { Authorization: "Bearer " + e.key, "Content-Type": "text/plain" }, body: new Uint8Array(buf), signal: to(60000) });
    if (!r.ok) throw new Error("API " + r.status); return true;
  }, () => withSftp(async s => { await new Promise<void>((res, rej) => { const st = s.createWriteStream(p); st.on("close", res); st.on("error", rej); st.end(buf); }); return true; }));
}
const split = (p: string) => { p = norm(p); const i = p.lastIndexOf("/"); return [p.slice(0, i) || "/", p.slice(i + 1)]; };
export async function del(paths: string[]) {
  return either(async () => {
    const [root] = split(paths[0]); await api(sp("/files/delete"), "POST", { root, files: paths.map(x => split(x)[1]) }); return true;
  }, () => withSftp(async s => {
    const rm = async (p: string) => { const st: any = await P(cb => s.stat(p, cb)); if (st.isDirectory()) { const l: any[] = await P(cb => s.readdir(p, cb)); for (const f of l) await rm(p + "/" + f.filename); await P(cb => s.rmdir(p, cb)); } else await P(cb => s.unlink(p, cb)); };
    for (const p of paths) await rm(norm(p)); return true;
  }));
}
export async function rename(from: string, to2: string) {
  from = norm(from); to2 = norm(to2);
  return either(async () => { const [root, f] = split(from); await api(sp("/files/rename"), "PUT", { root, files: [{ from: f, to: to2.startsWith(root + "/") ? to2.slice(root.length + 1) : to2 }] }); return true; },
    () => withSftp(async s => { await P(cb => s.rename(from, to2, cb)); return true; }));
}
export async function mkdir(p: string) {
  const [root, name] = split(p);
  return either(async () => { await api(sp("/files/create-folder"), "POST", { root, name }); return true; }, () => withSftp(async s => { await P(cb => s.mkdir(norm(p), cb)); return true; }));
}
export async function pull(url: string, dir: string, filename?: string) {
  try { await api(sp("/files/pull"), "POST", { url, directory: norm(dir), filename, use_header: false, foreground: true }, undefined, 120000); return "api"; }
  catch (x) {
    const r = await fetch(url, { signal: to(40000), headers: { "User-Agent": "lendi-panel/1" } }); if (!r.ok) throw new Error("download " + r.status);
    const b = Buffer.from(await r.arrayBuffer()); const name = filename || decodeURIComponent(new URL(url).pathname.split("/").pop() || "file");
    await write(norm(dir) + "/" + name, b); return "sftp";
  }
}
export const cmd = (c: string) => api(sp("/command"), "POST", { command: c });
export const power = (signal: string) => api(sp("/power"), "POST", { signal });
export async function logTail(n = 300): Promise<string> {
  try { const t = await read("/logs/latest.log"); return t.split("\n").slice(-n).join("\n"); } catch (x: any) { return "[log unavailable: " + x.message + "]"; }
}

export async function appendSftp(p: string, buf: Buffer, first: boolean) {
  p = norm(p);
  return withSftp(async s => { await new Promise<void>((res, rej) => { const st = s.createWriteStream(p, { flags: first ? "w" : "a" }); st.on("close", res); st.on("error", rej); st.end(buf); }); return true; });
}
export async function sizeOf(dir: string, cap = 600): Promise<number> {
  let calls = 0; const walk = async (d: string): Promise<number> => {
    if (calls++ > cap) return 0; let t = 0; const l = await list(d);
    for (const f of l) t += f.dir ? await walk(d.replace(/\/$/, "") + "/" + f.name) : f.size; return t;
  }; return walk(dir);
}
