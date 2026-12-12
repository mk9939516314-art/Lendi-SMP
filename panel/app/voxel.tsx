"use client";
import React, { useEffect, useRef } from "react";

/* Interactive voxel wallpaper (all textures are procedurally generated here; no third-party assets).
   Procedural island, day/night cycle, drifting clouds, fireflies, tap particles, pointer + tilt parallax. */
export default function Voxel() {
  const host = useRef<HTMLDivElement>(null);
  useEffect(() => {
    let dead = false; let cleanup = () => {};
    (async () => {
      const T = await import("three"); if (dead || !host.current) return;
      const el = host.current; const coarse = matchMedia("(pointer:coarse)").matches; const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
      let renderer: any;
      try { renderer = new T.WebGLRenderer({ antialias: !coarse, alpha: false, powerPreference: "high-performance" }); } catch { return; }
      let pr = Math.min(devicePixelRatio || 1, coarse ? 1.5 : 2); renderer.setPixelRatio(pr); el.appendChild(renderer.domElement);
      renderer.domElement.style.cssText = "position:absolute;inset:0;width:100%;height:100%;display:block";
      const scene = new T.Scene(); const camera = new T.PerspectiveCamera(48, 1, 0.1, 400);
      // ---------- seeded noise
      const hash = (x: number, y: number) => { let h = x * 374761393 + y * 668265263; h = (h ^ (h >> 13)) * 1274126177; return ((h ^ (h >> 16)) >>> 0) / 4294967295; };
      const sm = (t: number) => t * t * (3 - 2 * t);
      const vn = (x: number, y: number) => { const xi = Math.floor(x), yi = Math.floor(y), xf = sm(x - xi), yf = sm(y - yi); const a = hash(xi, yi), b = hash(xi + 1, yi), c = hash(xi, yi + 1), d = hash(xi + 1, yi + 1); return a + (b - a) * xf + (c - a) * yf + (a - b - c + d) * xf * yf; };
      const fbm = (x: number, y: number) => vn(x, y) * .55 + vn(x * 2.1, y * 2.1) * .3 + vn(x * 4.3, y * 4.3) * .15;
      // ---------- pixel textures (16x16, nearest filtering)
      const tex = (fn: (x: number, y: number, r: () => number) => [number, number, number]) => {
        const c = document.createElement("canvas"); c.width = c.height = 16; const g = c.getContext("2d")!; let s = 1; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
        for (let y = 0; y < 16; y++) for (let x = 0; x < 16; x++) { const [R, G, B] = fn(x, y, r); g.fillStyle = `rgb(${R | 0},${G | 0},${B | 0})`; g.fillRect(x, y, 1, 1); }
        const t = new T.CanvasTexture(c); t.magFilter = T.NearestFilter; t.minFilter = T.NearestFilter; t.colorSpace = T.SRGBColorSpace; return t;
      };
      const jit = (b: number[], a: number, r: () => number): [number, number, number] => { const k = (r() - .5) * a; return [b[0] + k, b[1] + k, b[2] + k]; };
      const TX = {
        grassTop: tex((x, y, r) => jit([92, 160, 52], 38, r)), dirt: tex((x, y, r) => r() > .9 ? jit([84, 56, 32], 20, r) : jit([121, 85, 52], 26, r)),
        stone: tex((x, y, r) => jit([120, 122, 126], 36, r)), sand: tex((x, y, r) => jit([219, 200, 140], 22, r)), snow: tex((x, y, r) => jit([236, 243, 250], 14, r)),
        grassSide: tex((x, y, r) => y < 3 + (hash(x, 7) > .5 ? 1 : 0) ? jit([92, 160, 52], 34, r) : r() > .9 ? jit([84, 56, 32], 20, r) : jit([121, 85, 52], 26, r)),
        snowSide: tex((x, y, r) => y < 3 + (hash(x, 9) > .5 ? 1 : 0) ? jit([236, 243, 250], 12, r) : jit([120, 122, 126], 34, r)),
        log: tex((x, y, r) => x % 4 === 0 ? jit([70, 48, 26], 14, r) : jit([106, 76, 42], 18, r)), leaves: tex((x, y, r) => jit([44, 108, 36], 50, r)),
        water: tex((x, y, r) => jit([46, 110, 190], 24, r)),
      };
      const M = (m: any) => new T.MeshLambertMaterial({ map: m });
      const mat = { grass: [M(TX.grassSide), M(TX.grassSide), M(TX.grassTop), M(TX.dirt), M(TX.grassSide), M(TX.grassSide)], dirt: M(TX.dirt), stone: M(TX.stone), sand: M(TX.sand), snow: [M(TX.snowSide), M(TX.snowSide), M(TX.snow), M(TX.stone), M(TX.snowSide), M(TX.snowSide)], log: M(TX.log), leaves: M(TX.leaves) };
      // ---------- terrain
      const N = coarse ? 36 : 46, half = N / 2, WL = 5; const hs: number[][] = [];
      for (let x = 0; x < N; x++) { hs[x] = []; for (let z = 0; z < N; z++) { const dx = (x - half) / half, dz = (z - half) / half, rr = Math.sqrt(dx * dx + dz * dz); const f = Math.max(0, 1 - Math.pow(rr, 1.7)); hs[x][z] = Math.max(1, Math.floor(1.5 + f * (fbm(x * .08 + 3, z * .08 + 9) * 20 + 3))); } }
      const lists: Record<string, number[][]> = { grass: [], dirt: [], stone: [], sand: [], snow: [], log: [], leaves: [] };
      const get = (x: number, z: number) => (x < 0 || z < 0 || x >= N || z >= N) ? 0 : hs[x][z];
      for (let x = 0; x < N; x++) for (let z = 0; z < N; z++) { const h = hs[x][z]; const lo = Math.min(get(x - 1, z), get(x + 1, z), get(x, z - 1), get(x, z + 1));
        for (let y = Math.max(0, Math.min(lo, h - 1)); y < h; y++) { const top = y === h - 1; let k = "dirt"; if (top) { k = h <= WL + 1 ? "sand" : h >= 13 ? "snow" : h >= 10 ? "stone" : "grass"; } else if (y >= h - 3 && h < 10) k = "dirt"; else k = "stone"; lists[k].push([x - half, y, z - half]); } }
      const trees: number[][] = []; for (let i = 0; i < 40; i++) { const x = Math.floor(hash(i, 3) * N), z = Math.floor(hash(i, 11) * N); const h = hs[x][z]; if (h > WL + 1 && h < 9 && lists.grass.some(b => b[0] === x - half && b[2] === z - half && b[1] === h - 1)) trees.push([x - half, h, z - half]); }
      for (const [tx, ty, tz] of trees) { const th = 3 + Math.floor(hash(tx, tz) * 2); for (let y = 0; y < th; y++) lists.log.push([tx, ty + y, tz]); for (let dx = -2; dx <= 2; dx++) for (let dz = -2; dz <= 2; dz++) for (let dy = 0; dy < 3; dy++) { if (Math.abs(dx) + Math.abs(dz) + dy * 1.2 > 3.6) continue; if (dx === 0 && dz === 0 && dy < 1) continue; lists.leaves.push([tx + dx, ty + th - 1 + dy, tz + dz]); } }
      const box = new T.BoxGeometry(1, 1, 1); const dummy = new T.Object3D(); const meshes: any[] = [];
      for (const k of Object.keys(lists)) { const L = lists[k]; if (!L.length) continue; const im = new T.InstancedMesh(box, (mat as any)[k], L.length); L.forEach((p, i) => { dummy.position.set(p[0] + .5, p[1] + .5, p[2] + .5); dummy.updateMatrix(); im.setMatrixAt(i, dummy.matrix); }); im.instanceMatrix.needsUpdate = true; scene.add(im); meshes.push(im); }
      // water
      TX.water.wrapS = TX.water.wrapT = T.RepeatWrapping; TX.water.repeat.set(N, N);
      const water = new T.Mesh(new T.PlaneGeometry(N * 3, N * 3), new T.MeshLambertMaterial({ map: TX.water, transparent: true, opacity: .72 })); water.rotation.x = -Math.PI / 2; water.position.y = WL + .15; scene.add(water);
      // clouds
      const clouds: any[] = []; const cm = new T.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: .8 });
      for (let i = 0; i < 9; i++) { const g = new T.Group(); const n = 4 + Math.floor(hash(i, 5) * 5); for (let j = 0; j < n; j++) { const b = new T.Mesh(box, cm); b.scale.set(3 + hash(i, j) * 3, 1.2, 3 + hash(j, i) * 2); b.position.set(j * 2.6 - n, hash(j, i + 3) * .5, hash(i + 2, j) * 3 - 1); g.add(b); } g.position.set(hash(i, 1) * 120 - 60, 27 + hash(i, 2) * 6, hash(i, 9) * 80 - 40); clouds.push(g); scene.add(g); }
      // sun / moon / stars / fireflies
      const sun = new T.Mesh(box, new T.MeshBasicMaterial({ color: 0xfff2b0 })); sun.scale.set(6, 6, 1); scene.add(sun);
      const moon = new T.Mesh(box, new T.MeshBasicMaterial({ color: 0xe6edf5 })); moon.scale.set(4.5, 4.5, 1); scene.add(moon);
      const sp = new Float32Array(260 * 3); for (let i = 0; i < 260; i++) { const a = hash(i, 1) * Math.PI * 2, e = .15 + hash(i, 2) * 1.2, R = 150; sp.set([Math.cos(a) * Math.cos(e) * R, Math.sin(e) * R, Math.sin(a) * Math.cos(e) * R], i * 3); }
      const sg = new T.BufferGeometry(); sg.setAttribute("position", new T.BufferAttribute(sp, 3)); const stars = new T.Points(sg, new T.PointsMaterial({ color: 0xffffff, size: 1.6, sizeAttenuation: false, transparent: true, fog: false })); scene.add(stars);
      const FF = 70, fp = new Float32Array(FF * 3), fo: number[][] = []; for (let i = 0; i < FF; i++) { fo.push([hash(i, 4) * 40 - 20, 5 + hash(i, 6) * 9, hash(i, 8) * 40 - 20, hash(i, 10) * 6.28]); }
      const fg = new T.BufferGeometry(); fg.setAttribute("position", new T.BufferAttribute(fp, 3)); const flies = new T.Points(fg, new T.PointsMaterial({ color: 0xffe27a, size: coarse ? 4 : 3.2, sizeAttenuation: false, transparent: true, fog: false })); scene.add(flies);
      // tap particles
      const PN = 60, pm = new T.InstancedMesh(box, new T.MeshBasicMaterial({ color: 0xa8f06e }), PN); const pv: any[] = []; for (let i = 0; i < PN; i++) pv.push({ p: new T.Vector3(0, -50, 0), v: new T.Vector3(), l: 0 }); scene.add(pm);
      // lights
      const amb = new T.AmbientLight(0xffffff, .55), hemi = new T.HemisphereLight(0xbfd8ff, 0x3a2c1c, .5), dl = new T.DirectionalLight(0xffffff, 1.1); scene.add(amb, hemi, dl);
      // ---------- sky cycle
      const C = (h: number) => new T.Color(h); const KEYS = [[0, C(0x070b18), .35], [.2, C(0x1a2748), .45], [.28, C(0xf08a5a), .8], [.4, C(0x77bdf2), 1.15], [.62, C(0x77bdf2), 1.15], [.74, C(0xf0875a), .85], [.82, C(0x1a2040), .45], [1, C(0x070b18), .35]] as any[];
      const col = new T.Color(); let inten = 1;
      const sky = (t: number) => { for (let i = 0; i < KEYS.length - 1; i++) { const a = KEYS[i], b = KEYS[i + 1]; if (t >= a[0] && t <= b[0]) { const k = (t - a[0]) / (b[0] - a[0]); col.copy(a[1]).lerp(b[1], k); inten = a[2] + (b[2] - a[2]) * k; return; } } };
      scene.fog = new T.Fog(0x000000, 60, 150);
      // ---------- interaction
      const ptr = { x: 0, y: 0, tx: 0, ty: 0 }; let speed = 1, boost = 0;
      const mv = (e: PointerEvent) => { ptr.tx = (e.clientX / innerWidth - .5) * 2; ptr.ty = (e.clientY / innerHeight - .5) * 2; };
      const ori = (e: DeviceOrientationEvent) => { if (e.gamma == null || e.beta == null) return; ptr.tx = Math.max(-1, Math.min(1, e.gamma / 30)); ptr.ty = Math.max(-1, Math.min(1, (e.beta - 50) / 30)); };
      const ray = new T.Raycaster(), plane = new T.Plane(new T.Vector3(0, 1, 0), -WL), hit = new T.Vector3(); let pi = 0;
      const down = (e: PointerEvent) => { const tg = e.target as HTMLElement; if (tg.closest && tg.closest("button,a,input,textarea,select,[role=button],[role=switch],.sheet,.panel")) return; ray.setFromCamera(new T.Vector2(e.clientX / innerWidth * 2 - 1, -(e.clientY / innerHeight) * 2 + 1), camera); if (!ray.ray.intersectPlane(plane, hit)) return; boost = 1; for (let i = 0; i < 18; i++) { const q = pv[pi++ % PN]; q.p.copy(hit); q.v.set((Math.random() - .5) * 8, 6 + Math.random() * 6, (Math.random() - .5) * 8); q.l = 1.4; } };
      addEventListener("pointermove", mv, { passive: true }); addEventListener("pointerdown", down, { passive: true }); addEventListener("deviceorientation", ori as any, { passive: true });
      const size = () => { const w = el.clientWidth || innerWidth, h = el.clientHeight || innerHeight; renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix(); }; size(); const ro = new ResizeObserver(size); ro.observe(el);
      // ---------- loop
      let last = performance.now(), tsec = 50, raf = 0, slow = 0, acc = 0; const minDt = coarse ? 1 / 40 : 0; const look = new T.Vector3(0, 5, 0);
      const frame = (now: number) => {
        raf = requestAnimationFrame(frame); if (document.hidden) { last = now; return; }
        let dt = Math.min(.1, (now - last) / 1000); acc += dt; if (acc < minDt) return; dt = acc; acc = 0; last = now;
        if (dt > .034) slow++; else slow = Math.max(0, slow - 1); if (slow > 80 && pr > 1) { pr = 1; renderer.setPixelRatio(1); size(); slow = 0; }
        boost *= Math.pow(.2, dt); const sp2 = (1 + boost * 6) * speed; tsec += dt * sp2; const t = ((tsec / 150) % 1);
        ptr.x += (ptr.tx - ptr.x) * Math.min(1, dt * 3); ptr.y += (ptr.ty - ptr.y) * Math.min(1, dt * 3);
        sky(t); scene.background = col; (scene.fog as any).color.copy(col); hemi.intensity = .35 + inten * .35; amb.intensity = .3 + inten * .25; dl.intensity = inten * 1.1;
        const ang = t * Math.PI * 2; sun.position.set(Math.cos(ang) * 110, Math.sin(ang) * 90 - 6, -60); sun.lookAt(camera.position); moon.position.set(-Math.cos(ang) * 110, -Math.sin(ang) * 90 - 6, -60); moon.lookAt(camera.position);
        dl.position.set(sun.position.x, Math.max(20, sun.position.y), 30); dl.color.set(inten > .9 ? 0xfff6e0 : 0xffb98a);
        (stars.material as any).opacity = Math.max(0, Math.min(1, (.6 - inten) * 3)); (flies.material as any).opacity = Math.max(0, Math.min(1, (.8 - inten) * 2.5));
        const aspect = camera.aspect, R = (aspect < 1 ? 62 : 40), a = tsec * .012 + ptr.x * .5; camera.position.set(Math.sin(a) * R, 19 + ptr.y * -4 + (aspect < 1 ? 8 : 0), Math.cos(a) * R); look.set(0, 5 + ptr.y * 2, 0); camera.lookAt(look);
        for (const c of clouds) { c.position.x += dt * 1.6 * speed; if (c.position.x > 75) c.position.x = -75; }
        water.material.map!.offset.x += dt * .02; (cm as any).opacity = .35 + inten * .45;
        for (let i = 0; i < FF; i++) { const o = fo[i], tt = now * .0004 + o[3]; fp[i * 3] = o[0] + Math.sin(tt * 1.3) * 2; fp[i * 3 + 1] = o[1] + Math.sin(tt * 1.7) * 1.2; fp[i * 3 + 2] = o[2] + Math.cos(tt) * 2; } fg.attributes.position.needsUpdate = true;
        for (let i = 0; i < PN; i++) { const q = pv[i]; if (q.l > 0) { q.l -= dt; q.v.y -= 18 * dt; q.p.addScaledVector(q.v, dt); dummy.position.copy(q.p); dummy.scale.setScalar(.32 * Math.max(0, q.l)); } else { dummy.position.set(0, -80, 0); dummy.scale.setScalar(.001); } dummy.updateMatrix(); pm.setMatrixAt(i, dummy.matrix); } dummy.scale.setScalar(1); pm.instanceMatrix.needsUpdate = true;
        renderer.render(scene, camera);
      };
      if (still) { sky(.45); scene.background = col; frame(performance.now()); cancelAnimationFrame(raf); } else raf = requestAnimationFrame(frame);
      cleanup = () => { cancelAnimationFrame(raf); ro.disconnect(); removeEventListener("pointermove", mv); removeEventListener("pointerdown", down); removeEventListener("deviceorientation", ori as any); meshes.forEach(m => m.dispose?.()); renderer.dispose(); renderer.domElement.remove(); };
    })();
    return () => { dead = true; cleanup(); };
  }, []);
  return <div ref={host} className="world" aria-hidden="true" />;
}
