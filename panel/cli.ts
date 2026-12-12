// GitHub Actions / local CLI: panel ka poora backend seedha chalata hai (Vercel ki zaroorat nahi).
// env: BATCH='{"wait":true,"steps":[{"route":"health"},{"route":"cmd","body":{"command":"list"}}]}'
import { NextRequest } from "next/server";
import { GET, POST } from "./app/api/[...p]/route";
import * as M from "./lib/mc";
process.env.ADMIN_TOKEN = process.env.ADMIN_TOKEN || "cli-" + Math.random();
const B = JSON.parse(process.env.BATCH || '{"steps":[{"route":"health"}]}');
async function call(route: string, body?: any) {
  const rq = new NextRequest("http://cli/api/" + route, { method: body ? "POST" : "GET", headers: { authorization: "Bearer " + process.env.ADMIN_TOKEN, "content-type": "application/json" }, body: body ? JSON.stringify(body) : undefined });
  const r = await (body ? POST : GET)(rq, { params: Promise.resolve({ p: route.split("?")[0].split("/") }) } as any);
  return { status: r.status, data: await r.json().catch(() => null) };
}
(async () => {
  if (B.wait) {
    const t0 = Date.now(), lim = (B.waitMinutes || 330) * 60000; let n = 0;
    for (;;) { n++; const h = await M.health(); const ok = h.api?.ok || h.ssh?.ok;
      console.log(`poll#${n} +${Math.round((Date.now() - t0) / 1000)}s api=${h.api?.ok} ssh=${h.ssh?.ok} game=${h.ports?.game} state=${h.state}`);
      if (ok) break; if (Date.now() - t0 > lim) { console.log("TIMEOUT"); process.exit(2); } await new Promise(r => setTimeout(r, 60000)); }
  }
  let bad = 0;
  for (const s of B.steps) {
    console.log("\n>>>", s.route, s.body ? JSON.stringify(s.body).slice(0, 300) : "");
    try { const r = await call(s.route, s.body); if (r.status >= 400) bad++; console.log(r.status, JSON.stringify(r.data, null, 1).slice(0, B.max || 6000)); } catch (e: any) { bad++; console.log("EXC", e.message); }
  }
  console.log("\nDONE failed_steps=" + bad);
})();
