import { NextRequest, NextResponse } from "next/server";
import crypto from "crypto";
import * as M from "@/lib/mc";
import { liveStream } from "@/lib/stream";
export const runtime = "nodejs"; export const maxDuration = 60; export const dynamic = "force-dynamic";

const tokenOf = () => crypto.createHash("sha256").update((process.env.PANEL_PASSWORD || "") + ":lendi-panel").digest("hex");
const authed = (r: NextRequest) => {
  if (!process.env.PANEL_PASSWORD && !process.env.ADMIN_TOKEN) return false;
  const b = (r.headers.get("authorization") || "").replace("Bearer ", "");
  if (process.env.ADMIN_TOKEN && b === process.env.ADMIN_TOKEN) return true;
  return r.cookies.get("mcp")?.value === tokenOf();
};
const J = (d: any, s = 200) => NextResponse.json(d, { status: s });

async function handle(r: NextRequest, ctx: { params: Promise<{ p: string[] }> }) {
  const { p } = await ctx.params; const route = p.join("/"); const u = r.nextUrl.searchParams;
  const body = r.method === "POST" ? await r.json().catch(() => ({})) : {};
  try {
    if (route === "login") {
      if (!process.env.PANEL_PASSWORD || body.password !== process.env.PANEL_PASSWORD) return J({ error: "Incorrect password" }, 401);
      const res = J({ ok: true }); res.cookies.set("mcp", tokenOf(), { httpOnly: true, secure: true, sameSite: "lax", maxAge: 60 * 60 * 24 * 30, path: "/" }); return res;
    }
    if (route === "logout") { const res = J({ ok: true }); res.cookies.delete("mcp"); return res; }
    if (route === "me") return J({ authed: authed(r), configured: !!(process.env.PANEL_PASSWORD || process.env.ADMIN_TOKEN) });
    if (!authed(r)) return J({ error: "Sign in required" }, 401);
    const { api, sp } = M;
    switch (route) {
      case "stream": return liveStream();
      case "upload-chunk": await M.appendSftp(body.file, Buffer.from(body.b64, "base64"), !!body.first); return J({ ok: true });
      case "upload-url": return J(await api(sp("/files/upload")));
      case "size": return J({ bytes: await M.sizeOf(u.get("dir")!) });
      case "worlds": {
        const out: any[] = []; const root = await M.list("/").catch(() => []);
        for (const f of root) if (f.dir) { const sub = await M.list("/" + f.name).catch(() => [] as any[]); if (sub.some((x: any) => x.name === "level.dat") || sub.some((x: any) => x.name === "region")) out.push({ name: f.name, path: "/" + f.name, kind: "root" }); }
        const dims = await M.list("/world/dimensions/minecraft").catch(() => []); for (const f of dims) if (f.dir) out.push({ name: f.name, path: "/world/dimensions/minecraft/" + f.name, kind: "dimension" });
        const dims2 = await M.list("/world/dimensions").catch(() => []); for (const f of dims2) if (f.dir && f.name !== "minecraft") out.push({ name: f.name, path: "/world/dimensions/" + f.name, kind: "namespace" });
        return J({ worlds: out });
      }
      case "mvlist": { await M.cmd(body.command || "mv list"); await new Promise(x => setTimeout(x, 2200)); return J({ log: (await M.logTail(40)) }); }
      case "batch": {
        const res: any[] = []; for (const st of body.steps || []) { const rq = new NextRequest(new URL("/api/" + st.route, r.url), { method: st.body ? "POST" : "GET", headers: r.headers, body: st.body ? JSON.stringify(st.body) : undefined });
          const rr = await handle(rq, { params: Promise.resolve({ p: st.route.split("?")[0].split("/") }) }); res.push({ route: st.route, status: rr.status, data: await rr.json().catch(() => null) }); }
        return J({ results: res });
      }
      case "health": return J(await M.health());
      case "resources": return J((await api(sp("/resources"))).attributes);
      case "server": { const s = (await api(sp(""))).attributes; return J(s); }
      case "log": return J({ log: await M.logTail(Number(u.get("n") || 300)) });
      case "ls": return J({ files: await M.list(u.get("dir") || "/"), via: M.via() });
      case "read": { const b = await M.readBuf(u.get("file")!); if (b.length > 2_000_000) return J({ error: "File is larger than 2 MB. Download it instead." }, 413); return J({ text: b.toString("utf8") }); }
      case "download": { const b = await M.readBuf(u.get("file")!); const n = u.get("file")!.split("/").pop()!; return new NextResponse(new Uint8Array(b), { headers: { "Content-Disposition": `attachment; filename="${n}"`, "Content-Type": "application/octet-stream" } }); }
      case "write": await M.write(body.file, body.text); return J({ ok: true });
      case "upload": await M.write(body.file, Buffer.from(body.b64, "base64")); return J({ ok: true });
      case "delete": await M.del(body.paths); return J({ ok: true });
      case "rename": await M.rename(body.from, body.to); return J({ ok: true });
      case "mkdir": await M.mkdir(body.path); return J({ ok: true });
      case "pull": return J({ ok: true, via: await M.pull(body.url, body.dir, body.filename) });
      case "compress": return J(await api(sp("/files/compress"), "POST", { root: body.root, files: body.files }, undefined, 120000));
      case "decompress": await api(sp("/files/decompress"), "POST", { root: body.root, file: body.file }, undefined, 120000); return J({ ok: true });
      case "power": await M.power(body.signal); return J({ ok: true });
      case "cmd": await M.cmd(body.command); return J({ ok: true });
      case "props": {
        if (r.method === "POST") {
          const old = await M.read("/server.properties"); const m = body.values as Record<string, string>; const seen = new Set<string>();
          const out = old.split("\n").map(l => { const i = l.indexOf("="); if (l.startsWith("#") || i < 0) return l; const k = l.slice(0, i); if (k in m) { seen.add(k); return `${k}=${m[k]}`; } return l; });
          for (const k in m) if (!seen.has(k)) out.push(`${k}=${m[k]}`);
          await M.write("/server.properties.bak", old); await M.write("/server.properties", out.join("\n")); return J({ ok: true });
        }
        const t = await M.read("/server.properties"); const v: Record<string, string> = {};
        for (const l of t.split("\n")) { if (l.startsWith("#")) continue; const i = l.indexOf("="); if (i > 0) v[l.slice(0, i)] = l.slice(i + 1).trim(); }
        return J({ values: v });
      }
      case "plugins": {
        const dir = u.get("dir") === "mods" ? "/mods" : "/plugins"; const l = await M.list(dir).catch(() => []);
        return J({ items: l.filter((f: any) => !f.dir && /\.jar(\.off)?$/.test(f.name)).map((f: any) => ({ ...f, enabled: !f.name.endsWith(".off") })), dir });
      }
      case "toggle": { const f = body.file as string; await M.rename(f, f.endsWith(".off") ? f.slice(0, -4) : f + ".off"); return J({ ok: true }); }
      case "players": {
        const rd = async (f: string) => { try { return JSON.parse(await M.read(f)); } catch { return []; } };
        const [ops, wl, bans, cache] = await Promise.all([rd("/ops.json"), rd("/whitelist.json"), rd("/banned-players.json"), rd("/usercache.json")]);
        let online: string[] = [], max = 0;
        if (r.method === "POST") { await M.cmd("list"); await new Promise(x => setTimeout(x, 1800)); }
        const lg = await M.logTail(80); const m = [...lg.matchAll(/There are (\d+) of a max of (\d+) players online:?\s*(.*)/g)].pop();
        if (m) { max = +m[2]; online = m[3].split(",").map(s => s.trim()).filter(Boolean); }
        return J({ ops, whitelist: wl, bans, cache: cache.slice(0, 200), online, max });
      }
      case "startup": {
        if (r.method === "POST") { await api(sp("/startup/variable"), "PUT", { key: body.key, value: body.value }); return J({ ok: true }); }
        return J(await api(sp("/startup")));
      }
      case "backups": {
        if (r.method === "POST") {
          if (body.action === "create") return J(await api(sp("/backups"), "POST", { name: body.name || "", ignored: "", is_locked: false }));
          if (body.action === "delete") { await api(sp(`/backups/${body.uuid}`), "DELETE"); return J({ ok: true }); }
          if (body.action === "restore") { await api(sp(`/backups/${body.uuid}/restore`), "POST", { truncate: !!body.truncate }); return J({ ok: true }); }
          if (body.action === "download") return J(await api(sp(`/backups/${body.uuid}/download`)));
          if (body.action === "lock") { await api(sp(`/backups/${body.uuid}/lock`), "POST"); return J({ ok: true }); }
        }
        return J(await api(sp("/backups")));
      }
      case "network": return J(await api(sp("/network/allocations")));
      case "schedules": return J(await api(sp("/schedules")));
      case "settings": {
        if (r.method === "POST") {
          if (body.action === "rename") await api(sp("/settings/rename"), "POST", { name: body.name, description: body.description });
          if (body.action === "reinstall") await api(sp("/settings/reinstall"), "POST");
          return J({ ok: true });
        }
        return J((await api(sp(""))).attributes);
      }
      case "search": {
        const type = u.get("type") || "plugin"; const qq = u.get("q") || "";
        const facets = type === "modpack" ? [["project_type:modpack"]] : type === "mod" ? [["project_type:mod"]] : [["project_type:plugin"]];
        const res = await fetch(`https://api.modrinth.com/v2/search?limit=20&query=${encodeURIComponent(qq)}&facets=${encodeURIComponent(JSON.stringify(facets))}`, { headers: { "User-Agent": "lendi-panel/1" } });
        return J(await res.json());
      }
      case "install": {
        const vs = await (await fetch(`https://api.modrinth.com/v2/project/${body.id}/version`, { headers: { "User-Agent": "lendi-panel/1" } })).json();
        const pick = vs.find((v: any) => !body.mc || v.game_versions?.includes(body.mc)) || vs[0]; if (!pick) return J({ error: "No compatible version found" }, 404);
        const f = pick.files.find((x: any) => x.primary) || pick.files[0];
        const dir = body.type === "modpack" ? "/modpacks" : body.type === "mod" ? "/mods" : "/plugins";
        if (body.type === "modpack") await M.mkdir("/modpacks").catch(() => {});
        const via = await M.pull(f.url, dir, f.filename); return J({ ok: true, file: f.filename, dir, via, version: pick.version_number });
      }
      default: return J({ error: "route not found: " + route }, 404);
    }
  } catch (e: any) { return J({ error: String(e.message || e).slice(0, 400) }, 500); }
}
export const GET = handle, POST = handle;
