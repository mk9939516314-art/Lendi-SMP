import WebSocket from "ws";
import { api, sp, ENV, logTail } from "./mc";

const strip = (s: string) => s.replace(/\u001b\[[0-9;?]*[ -\/]*[@-~]/g, "").replace(/\r/g, "");
/** SSE: wings websocket se real live console + stats; fail ho to log-polling fallback. ~55s baad band (client reconnect). */
export function liveStream(): Response {
  const enc = new TextEncoder(); let stop = false;
  const stream = new ReadableStream({
    async start(ctl) {
      const send = (ev: string, d: any) => { if (!stop) try { ctl.enqueue(enc.encode(`event: ${ev}\ndata: ${JSON.stringify(d)}\n\n`)); } catch { stop = true; } };
      const deadline = Date.now() + 55000; let ws: WebSocket | null = null; let wsAlive = false;
      try {
        const r = await api(sp("/websocket"), "GET", undefined, undefined, 8000);
        ws = new WebSocket(r.data.socket, { headers: { Origin: ENV().panel }, handshakeTimeout: 8000 });
        const auth = async (fresh?: boolean) => { const t = fresh ? (await api(sp("/websocket"))).data.token : r.data.token; ws!.send(JSON.stringify({ event: "auth", args: [t] })); };
        ws.on("open", () => auth().catch(() => {}));
        ws.on("message", (m: any) => {
          let j: any; try { j = JSON.parse(m.toString()); } catch { return; }
          const a = j.args || [];
          if (j.event === "auth success") { wsAlive = true; send("mode", "websocket"); ws!.send(JSON.stringify({ event: "send logs", args: [null] })); ws!.send(JSON.stringify({ event: "send stats", args: [null] })); }
          else if (j.event === "console output" || j.event === "install output") send("line", strip(String(a[0])));
          else if (j.event === "stats") { try { send("stats", JSON.parse(a[0])); } catch {} }
          else if (j.event === "status") send("status", a[0]);
          else if (j.event === "token expiring") auth(true).catch(() => {});
          else if (j.event === "token expired" || j.event === "jwt error") { wsAlive = false; }
        });
        ws.on("error", () => { wsAlive = false; }); ws.on("close", () => { wsAlive = false; });
        const t0 = Date.now(); while (!wsAlive && Date.now() - t0 < 9000) await new Promise(r => setTimeout(r, 200));
      } catch { wsAlive = false; }
      if (!wsAlive) { try { ws?.terminate(); } catch {} send("mode", "polling"); }
      let last = "";
      while (!stop && Date.now() < deadline) {
        if (!wsAlive) { const l = await logTail(250); if (l !== last) { last = l; send("snap", strip(l)); } }
        else send("ping", Date.now());
        await new Promise(r => setTimeout(r, wsAlive ? 5000 : 1500));
      }
      try { ws?.close(); } catch {} try { ctl.close(); } catch {}
    },
    cancel() { stop = true; },
  });
  return new Response(stream, { headers: { "Content-Type": "text/event-stream", "Cache-Control": "no-cache, no-transform", Connection: "keep-alive", "X-Accel-Buffering": "no" } });
}
