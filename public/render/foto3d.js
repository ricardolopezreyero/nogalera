/* La Nogalera · motor de render fotorrealista (WebGL con three.js). Lee las mismas escenas que render3d.js
   (prismas [puntos xy, z, alto, color, grupo, material] y luces) y las convierte en materiales físicos con texturas
   procedurales, follaje de hojas reales para los nogales, cielo físico con sol, sombras suaves, oclusión ambiental,
   bloom y mapeo tonal de cámara. Uso: const F = new Foto3D(canvas); await F.cargar(escena); F.render({cam, hora, w, h}) → dataURL. */
import * as THREE from "three";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { GTAOPass } from "three/addons/postprocessing/GTAOPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { SMAAPass } from "three/addons/postprocessing/SMAAPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { ShaderPass } from "three/addons/postprocessing/ShaderPass.js";
import { Sky } from "three/addons/objects/Sky.js";
import * as BGU from "three/addons/utils/BufferGeometryUtils.js";

/* ---------- horas: sol, cielo, exposición ---------- */
const HORAS = {
  dia:       { sol: [-0.3, -0.62, 0.72], int: 4.0, colSol: 0xfff4e6, hemi: [0xbfd8f2, 0x8a7a5a, 0.6], turb: 2.0, ray: 0.9, mie: 0.0025, mieG: 0.78, expo: 0.72, env: 0.06, bloom: [0.05, 0.4, 1.0], bruma: 0.0012, noche: false, pl: 0, emis: 0 },
  tarde:     { sol: [-0.6, -0.58, 0.48], int: 3.6, colSol: 0xffe2b8, hemi: [0xb9d0ec, 0x8a7a5a, 0.55], turb: 3, ray: 1.3, mie: 0.004, mieG: 0.8, expo: 0.78, env: 0.07, bloom: [0.07, 0.4, 1.0], bruma: 0.0015, noche: false, pl: 0, emis: 0 },
  atardecer: { sol: [-0.9, -0.32, 0.2], int: 2.8, colSol: 0xffb978, hemi: [0x7f93b8, 0x6e5a44, 0.45], turb: 9, ray: 3.0, mie: 0.02, mieG: 0.9, expo: 0.85, env: 0.07, bloom: [0.15, 0.5, 0.9], bruma: 0.002, noche: false, pl: 1.5, emis: 1.2 },
  noche:     { sol: [-0.3, -0.4, 0.87], int: 0.6, colSol: 0x8aa0ff, hemi: [0x1c2a4a, 0x0c0f16, 0.5], turb: 2, ray: 0.5, mie: 0.001, mieG: 0.7, expo: 1.3, env: 0.15, bloom: [0.3, 0.6, 0.75], bruma: 0.0025, noche: true, pl: 8.0, emis: 1.4 }
};
/* Sol real para Torreón (25.54° N, 103.4° O, UTC−6) en el marco del modelo (el eje u del plano está girado 31.7° respecto al este).
   sol(hora, dia) → { elev, az, S:[x,y,z] }; luzSolar(hora, dia, ajustes) → parámetros continuos de cielo, sol, ambiente, noche. */
const LAT = 25.54, LON = -103.4, TZ = -6, GIRO = 31.7;
const HORA_PRESET = { dia: 13.0, tarde: 17.5, atardecer: 19.15, noche: 21.5, amanecer: 7.2, manana: 10.0 };
/* salida y puesta del sol (elevación −0.8°, borde del disco con refracción) para un día del año */
export function horasSol(dia) {
  let salida = null, puesta = null;
  for (let t = 0; t <= 24; t += 1 / 60) { const e = sol(t, dia).elev; if (salida === null && t < 12 && e > -0.8) salida = t; if (puesta === null && t > 12 && e < -0.8) puesta = t; }
  return { salida: salida === null ? 6.5 : salida, puesta: puesta === null ? 18.5 : puesta };
}
/* presets de hora relativos al sol real de la fecha: "atardecer" siempre es justo antes de la puesta, en cualquier mes */
export function horaPreset(nombre, dia) {
  if (typeof nombre === "number") return nombre; const h = horasSol(dia || 285);
  const t = { amanecer: h.salida + 0.3, manana: h.salida + 3.2, dia: 13.0, mediodia: 13.0, tarde: h.puesta - 2.4, atardecer: h.puesta - 0.6, crepusculo: h.puesta + 0.45, noche: h.puesta + 3.0 }[nombre];
  return t === undefined ? (HORA_PRESET[nombre] !== undefined ? HORA_PRESET[nombre] : 13) : Math.round(t * 60) / 60;
}
export function sol(hora, dia) {
  const rad = Math.PI / 180; dia = dia || 285;
  const B = 360 / 365 * (dia - 81) * rad, eot = 9.87 * Math.sin(2 * B) - 7.53 * Math.cos(B) - 1.5 * Math.sin(B);     // ecuación del tiempo (min)
  const decl = 23.44 * rad * Math.sin(360 / 365 * (dia - 81) * rad);
  const tsol = hora + (LON - TZ * 15) / 15 + eot / 60, H = (tsol - 12) * 15 * rad, phi = LAT * rad;
  const sinh = Math.sin(phi) * Math.sin(decl) + Math.cos(phi) * Math.cos(decl) * Math.cos(H), elev = Math.asin(Math.max(-1, Math.min(1, sinh)));
  let az = Math.acos(Math.max(-1, Math.min(1, (Math.sin(decl) - sinh * Math.sin(phi)) / (Math.cos(elev) * Math.cos(phi))))); if (H > 0) az = 2 * Math.PI - az;
  const azm = az + GIRO * rad; return { elev: elev / rad, az: az / rad, S: [Math.sin(azm) * Math.cos(elev), Math.cos(azm) * Math.cos(elev), Math.sin(elev)] };
}
function lerpC(a, b, t) { return new THREE.Color(a).lerp(new THREE.Color(b), Math.max(0, Math.min(1, t))); }
export function luzSolar(hora, dia, aj) {
  aj = aj || {}; const p = sol(hora, dia), e = p.elev, sm = (a, b, x) => Math.max(0, Math.min(1, (x - a) / (b - a)));
  const diaF = sm(-6, 4, e), bajo = 1 - sm(2, 28, e), noche = 1 - sm(-10, -3, e), crep = sm(-8, -1, e) * (1 - sm(-1, 6, e));
  const colSol = lerpC(0xff8a3c, 0xfff4e6, sm(-2, 30, e)); const colCielo = lerpC(0x1a2444, lerpC(0xe8a070, 0xbfd8f2, sm(-2, 18, e)), sm(-9, -2, e));
  const H = {
    sol: noche > 0.5 ? [-0.3, -0.4, 0.87] : p.S, elev: e, az: p.az, hora, dia, nocheF: noche,
    cieloSol: (() => { const el = Math.max(e, 0.6) * Math.PI / 180, azm = (p.az + GIRO) * Math.PI / 180; return [Math.sin(azm) * Math.cos(el), Math.cos(azm) * Math.cos(el), Math.sin(el)]; })(),
    cieloBrillo: e >= 0.6 ? 1 : Math.max(0.012, Math.exp((e - 0.6) * 0.3)),
    int: (noche > 0.5 ? 0.95 * (1 - 0.4 * noche) : 4.2 * sm(-1, 9, e) * (0.75 + 0.25 * sm(10, 35, e))) * (aj.sol === undefined ? 1 : aj.sol),
    colSol: noche > 0.5 ? 0x8aa0ff : colSol.getHex(), hemi: [colCielo.getHex(), lerpC(0x161a26, 0x8a7a5a, diaF).getHex(), 0.42 + 0.23 * diaF],
    turb: 2 + 7 * bajo * diaF + 1.5 * (1 - diaF), ray: 0.9 + 2.2 * bajo, mie: 0.0025 + 0.02 * bajo * diaF, mieG: 0.78 + 0.14 * bajo,
    expo: (0.72 + 0.6 * bajo * diaF + 0.6 * noche + 1.2 * sm(0, 6, -e) * (1 - noche)) * (aj.expo === undefined ? 1 : aj.expo), env: 0.06 + 0.1 * noche,   // en el crepúsculo la cámara abre más (como el ojo)
    bloom: [0.05 + 0.1 * bajo + 0.2 * noche, 0.4 + 0.2 * noche, 1.0 - 0.1 * bajo - 0.2 * noche], bruma: (0.0012 + 0.001 * bajo + 0.0012 * noche) * (aj.bruma === undefined ? 1 : aj.bruma),
    noche: noche > 0.5, luces: Math.max(noche, crep * 0.8, aj.luces || 0), pl: 2.4, emis: 0.8, crep, nubesCol: noche > 0.5 ? 0x24304a : lerpC(0xffb088, 0xffffff, sm(-1, 14, e)).getHex(), nubesOp: 0.95 - 0.45 * noche,
    sierrasCol: lerpC(0x141a28, lerpC(0x8a7a8c, 0x6b7689, sm(0, 15, e)), sm(-8, -2, e)).getHex(), nieblaCol: lerpC(0x0a1226, lerpC(0xe8c9a8, 0xdbe6f0, sm(0, 15, e)), sm(-8, -2, e)).getHex()
  };
  return H;
}
/* La misma luz que luzSolar, pero continua al cruzar el crepúsculo (luzSolar cambia de golpe del sol a la luna y el color de las nubes):
   sirve para animar el paso de una hora a otra. En las horas de los botones (mañana, mediodía, tarde, atardecer, noche) da lo mismo que luzSolar. */
export function luzSuave(hora, dia, aj) {
  const h = ((hora % 24) + 24) % 24, H = luzSolar(h, dia, aj), n = H.nocheF, sm = (a, b, x) => Math.max(0, Math.min(1, (x - a) / (b - a)));
  if (n > 0.5) H.int *= sm(0.5, 0.95, n);                                           // la luna sube poco a poco
  H.nubesCol = lerpC(lerpC(0xffb088, 0xffffff, sm(-1, 14, H.elev)).getHex(), 0x24304a, sm(0.25, 0.85, n)).getHex();
  return H;
}
const COPAS = new Set(["#4f8f3c", "#5a9a44", "#467f36", "#5f9e4b", "#7fae5a", "#9bbf6a", "#6a9c4e"]);
const ARBUSTOS = new Set(["#6f9a4a", "#5f8c42", "#8aa85e", "#4f7d3a"]);

/* ---------- texturas procedurales ---------- */
function lienzo(n) { const c = document.createElement("canvas"); c.width = c.height = n; return [c, c.getContext("2d", { willReadFrequently: true })]; }
let semilla = 7;
function rnd() { semilla = (semilla * 1103515245 + 12345) & 0x7fffffff; return semilla / 0x7fffffff; }
function ruido(ctx, n, fuerza, escala, base) {
  // ruido de valor en varias octavas sobre la imagen (modula luminancia)
  const img = ctx.getImageData(0, 0, n, n), d = img.data;
  const oct = [];
  for (let o = 0; o < 4; o++) { const s = Math.max(2, Math.round(escala / Math.pow(2, o))), g = new Float32Array(s * s); for (let i = 0; i < s * s; i++) g[i] = rnd(); oct.push([s, g]); }
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    let v = 0, amp = 1, tot = 0;
    for (const [s, g] of oct) {
      const fx = x / n * s, fy = y / n * s, x0 = Math.floor(fx) % s, y0 = Math.floor(fy) % s, x1 = (x0 + 1) % s, y1 = (y0 + 1) % s, tx = fx - Math.floor(fx), ty = fy - Math.floor(fy);
      const sx = tx * tx * (3 - 2 * tx), sy = ty * ty * (3 - 2 * ty);
      const a = g[y0 * s + x0] * (1 - sx) + g[y0 * s + x1] * sx, b = g[y1 * s + x0] * (1 - sx) + g[y1 * s + x1] * sx;
      v += (a * (1 - sy) + b * sy) * amp; tot += amp; amp *= 0.5;
    }
    v = v / tot - 0.5; const i = (y * n + x) * 4, k = 1 + v * fuerza * 2 + (base || 0);
    d[i] = Math.max(0, Math.min(255, d[i] * k)); d[i + 1] = Math.max(0, Math.min(255, d[i + 1] * k)); d[i + 2] = Math.max(0, Math.min(255, d[i + 2] * k));
  }
  ctx.putImageData(img, 0, 0);
}
function normalDe(c, n, fuerza) {
  // mapa de normales a partir de la luminancia (Sobel)
  const ctx = c.getContext("2d"), src = ctx.getImageData(0, 0, n, n).data, [c2, x2] = lienzo(n), out = x2.createImageData(n, n), d = out.data;
  const L = (x, y) => { x = (x + n) % n; y = (y + n) % n; const i = (y * n + x) * 4; return (src[i] * 0.3 + src[i + 1] * 0.59 + src[i + 2] * 0.11) / 255; };
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    const dx = (L(x + 1, y) - L(x - 1, y)) * fuerza, dy = (L(x, y + 1) - L(x, y - 1)) * fuerza, l = Math.hypot(dx, dy, 1), i = (y * n + x) * 4;
    d[i] = (-dx / l * 0.5 + 0.5) * 255; d[i + 1] = (-dy / l * 0.5 + 0.5) * 255; d[i + 2] = (1 / l * 0.5 + 0.5) * 255; d[i + 3] = 255;
  }
  x2.putImageData(out, 0, 0); return c2;
}
function grietas(x, n, cuantas, color, ancho) {
  for (let k = 0; k < cuantas; k++) {
    let px = rnd() * n, py = rnd() * n, a = rnd() * 6.28; x.strokeStyle = color; x.lineWidth = ancho * (0.6 + rnd()); x.beginPath(); x.moveTo(px, py);
    for (let j = 0; j < 12 + rnd() * 20; j++) { a += (rnd() - 0.5) * 1.2; px += Math.cos(a) * n * 0.012; py += Math.sin(a) * n * 0.012; x.lineTo(px, py); if (rnd() < 0.12) { x.stroke(); x.beginPath(); x.moveTo(px, py); } }
    x.stroke();
  }
}
function manchas(x, n, cuantas, color, rmin, rmax) {
  for (let k = 0; k < cuantas; k++) { const g = x.createRadialGradient(0, 0, 0, 0, 0, 1); g.addColorStop(0, color); g.addColorStop(1, "rgba(0,0,0,0)"); x.save(); x.translate(rnd() * n, rnd() * n); const r = rmin + rnd() * (rmax - rmin); x.scale(r, r * (0.5 + rnd())); x.rotate(rnd() * 3); x.fillStyle = g; x.fillRect(-1, -1, 2, 2); x.restore(); }
}
function rugoso(c, n, base, amp) {
  // mapa de rugosidad a partir de la luminancia (lo claro es un poco más liso)
  const src = c.getContext("2d").getImageData(0, 0, n, n).data, [c2, x2] = lienzo(n), out = x2.createImageData(n, n), d = out.data;
  for (let i = 0; i < n * n; i++) { const L = (src[i * 4] * 0.3 + src[i * 4 + 1] * 0.59 + src[i * 4 + 2] * 0.11) / 255; const v = Math.max(0, Math.min(255, (base - amp * (L - 0.5)) * 255)); d[i * 4] = d[i * 4 + 1] = d[i * 4 + 2] = v; d[i * 4 + 3] = 255; }
  x2.putImageData(out, 0, 0); return c2;
}
function tex(c, metros, srgb) {
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1 / metros, 1 / metros); t.anisotropy = 8;
  if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t;
}
const TEX = {};
function texturas() {
  let c, x, n;
  // pasto: capas de briznas, calvas secas y trébol más oscuro
  n = 2048; [c, x] = lienzo(n); x.fillStyle = "#5e8a3c"; x.fillRect(0, 0, n, n); ruido(x, n, 0.32, 200); ruido(x, n, 0.18, 24);
  manchas(x, n, 40, "rgba(150,140,70,0.35)", 60, 200); manchas(x, n, 60, "rgba(30,70,25,0.3)", 40, 140);
  for (let i = 0; i < 90000; i++) { x.strokeStyle = `hsla(${80 + rnd() * 35},${35 + rnd() * 30}%,${20 + rnd() * 30}%,0.6)`; x.lineWidth = 1 + rnd() * 1.5; const px = rnd() * n, py = rnd() * n, l = 4 + rnd() * 12, a = -1.2 - rnd() * 0.8; x.beginPath(); x.moveTo(px, py); x.lineTo(px + Math.cos(a) * l, py + Math.sin(a) * l); x.stroke(); }
  TEX.pasto = [tex(c, 3, true), tex(normalDe(c, n, 1.4), 3)];
  // asfalto: agregado, grietas, parches y manchas de aceite
  n = 2048; [c, x] = lienzo(n); x.fillStyle = "#4a4a48"; x.fillRect(0, 0, n, n); ruido(x, n, 0.2, 240); ruido(x, n, 0.1, 30);
  for (let i = 0; i < 120000; i++) { const g = 120 + rnd() * 110; x.fillStyle = `rgba(${g},${g},${g - 8},${0.08 + rnd() * 0.16})`; x.fillRect(rnd() * n, rnd() * n, 1 + rnd(), 1 + rnd()); }
  manchas(x, n, 25, "rgba(20,20,20,0.35)", 60, 220); manchas(x, n, 12, "rgba(90,90,88,0.3)", 120, 400);
  x.fillStyle = "rgba(60,60,58,0.5)"; for (let k = 0; k < 4; k++) x.fillRect(rnd() * n, rnd() * n, 200 + rnd() * 400, 120 + rnd() * 300);
  grietas(x, n, 14, "rgba(25,25,25,0.8)", 2.2); grietas(x, n, 30, "rgba(35,35,35,0.5)", 1.2);
  TEX.asfalto = [tex(c, 4, true), tex(normalDe(c, n, 0.7), 4), tex(rugoso(c, n, 0.95, 0.25), 4)];
  // concreto / banqueta: agregado fino, juntas cada 1.5 m, manchas de humedad y grietas finas
  n = 2048; [c, x] = lienzo(n); x.fillStyle = "#c6c2b8"; x.fillRect(0, 0, n, n); ruido(x, n, 0.12, 160); ruido(x, n, 0.06, 20);
  for (let i = 0; i < 70000; i++) { const g = 150 + rnd() * 90; x.fillStyle = `rgba(${g},${g - 4},${g - 12},${0.1 + rnd() * 0.15})`; x.fillRect(rnd() * n, rnd() * n, 1 + rnd() * 2, 1 + rnd() * 2); }
  manchas(x, n, 30, "rgba(90,85,75,0.22)", 80, 300); grietas(x, n, 10, "rgba(70,66,60,0.45)", 1.0);
  x.strokeStyle = "rgba(60,58,54,0.6)"; x.lineWidth = 4; for (let k = 0; k <= 4; k++) { x.beginPath(); x.moveTo(k * n / 4, 0); x.lineTo(k * n / 4, n); x.moveTo(0, k * n / 4); x.lineTo(n, k * n / 4); x.stroke(); }
  x.strokeStyle = "rgba(255,255,255,0.25)"; x.lineWidth = 2; for (let k = 0; k <= 4; k++) { x.beginPath(); x.moveTo(k * n / 4 + 3, 0); x.lineTo(k * n / 4 + 3, n); x.moveTo(0, k * n / 4 + 3); x.lineTo(n, k * n / 4 + 3); x.stroke(); }
  TEX.concreto = [tex(c, 6, true), tex(normalDe(c, n, 1.0), 6), tex(rugoso(c, n, 0.9, 0.2), 6)];
  // adoquín / andador: piezas 30 × 15 con bisel y variación
  n = 1024; [c, x] = lienzo(n); x.fillStyle = "#b9b3a8"; x.fillRect(0, 0, n, n);
  const pw = n / 8, ph = n / 16;
  for (let j = 0; j < 16; j++) for (let i = -1; i < 9; i++) { const ox = (j % 2) * pw / 2; x.fillStyle = `hsl(${30 + rnd() * 14},${8 + rnd() * 10}%,${68 + rnd() * 14}%)`; x.fillRect(i * pw + ox + 3, j * ph + 3, pw - 6, ph - 6); x.fillStyle = "rgba(255,255,255,0.18)"; x.fillRect(i * pw + ox + 3, j * ph + 3, pw - 6, 2); }
  ruido(x, n, 0.12, 80); manchas(x, n, 12, "rgba(80,75,65,0.2)", 60, 200); TEX.adoquin = [tex(c, 2.4, true), tex(normalDe(c, n, 1.3), 2.4), tex(rugoso(c, n, 0.85, 0.2), 2.4)];
  // tierra / huerta: terrones, piedritas y surcos
  n = 2048; [c, x] = lienzo(n); x.fillStyle = "#b5a480"; x.fillRect(0, 0, n, n); ruido(x, n, 0.3, 120); ruido(x, n, 0.18, 14);
  for (let i = 0; i < 50000; i++) { const g = 90 + rnd() * 120; x.fillStyle = `rgba(${g + 20},${g},${g - 30},${0.25 + rnd() * 0.4})`; x.fillRect(rnd() * n, rnd() * n, 1 + rnd() * 3, 1 + rnd() * 3); }
  manchas(x, n, 40, "rgba(80,65,40,0.3)", 50, 260); manchas(x, n, 30, "rgba(220,205,170,0.25)", 50, 200);
  TEX.tierra = [tex(c, 8, true), tex(normalDe(c, n, 0.9), 8)];
  // aplanado de muro: ruido muy fino
  n = 1024; [c, x] = lienzo(n); x.fillStyle = "#ffffff"; x.fillRect(0, 0, n, n); ruido(x, n, 0.07, 120); ruido(x, n, 0.05, 12);
  for (let i = 0; i < 30000; i++) { x.fillStyle = `rgba(0,0,0,${0.03 + rnd() * 0.06})`; x.fillRect(rnd() * n, rnd() * n, 1, 1); }
  for (let k = 0; k < 60; k++) { x.strokeStyle = `rgba(0,0,0,${0.02 + rnd() * 0.03})`; x.lineWidth = 6 + rnd() * 14; x.beginPath(); const px = rnd() * n, py = rnd() * n; x.moveTo(px, py); x.quadraticCurveTo(px + 100, py + (rnd() - 0.5) * 60, px + 220, py + (rnd() - 0.5) * 40); x.stroke(); }   // llana
  TEX.aplanado = [tex(c, 2.5, true), tex(normalDe(c, n, 0.5), 2.5), tex(rugoso(c, n, 0.88, 0.12), 2.5)];
  // ladrillo: 24 × 6 cm con junta clara
  n = 1024; [c, x] = lienzo(n); x.fillStyle = "#d9d2c6"; x.fillRect(0, 0, n, n);
  const bw = n / 5, bh = n / 20;
  for (let j = 0; j < 20; j++) for (let i = -1; i < 6; i++) { const ox = (j % 2) * bw / 2; x.fillStyle = `hsl(${12 + rnd() * 10},${48 + rnd() * 14}%,${38 + rnd() * 12}%)`; x.fillRect(i * bw + ox + 3, j * bh + 3, bw - 6, bh - 6); }
  ruido(x, n, 0.12, 100); manchas(x, n, 10, "rgba(40,20,10,0.25)", 60, 200); TEX.ladrillo = [tex(c, 1.2, true), tex(normalDe(c, n, 2.0), 1.2), tex(rugoso(c, n, 0.95, 0.15), 1.2)];
  // madera: veta
  n = 512; [c, x] = lienzo(n); x.fillStyle = "#9a6a3a"; x.fillRect(0, 0, n, n);
  for (let k = 0; k < 140; k++) { x.strokeStyle = `rgba(${40 + rnd() * 50 | 0},${20 + rnd() * 30 | 0},${5 + rnd() * 15 | 0},${0.12 + rnd() * 0.25})`; x.lineWidth = 1 + rnd() * 3; x.beginPath(); const y0 = rnd() * n; x.moveTo(0, y0); x.bezierCurveTo(n * 0.3, y0 + (rnd() - 0.5) * 30, n * 0.7, y0 + (rnd() - 0.5) * 30, n, y0 + (rnd() - 0.5) * 10); x.stroke(); }
  ruido(x, n, 0.1, 30); TEX.madera = [tex(c, 1.5, true), tex(normalDe(c, n, 0.5), 1.5)];
  // corteza
  n = 512; [c, x] = lienzo(n); x.fillStyle = "#8a7560"; x.fillRect(0, 0, n, n);
  for (let k = 0; k < 400; k++) { x.strokeStyle = `rgba(${20 + rnd() * 40 | 0},${12 + rnd() * 25 | 0},${5 + rnd() * 10 | 0},${0.2 + rnd() * 0.5})`; x.lineWidth = 1 + rnd() * 4; x.beginPath(); const x0 = rnd() * n; x.moveTo(x0, 0); x.lineTo(x0 + (rnd() - 0.5) * 40, n); x.stroke(); }
  ruido(x, n, 0.25, 40); TEX.corteza = [tex(c, 1.2, true), tex(normalDe(c, n, 2.0), 1.2)];
  // cantera: sillares
  n = 1024; [c, x] = lienzo(n); x.fillStyle = "#bfae8c"; x.fillRect(0, 0, n, n);
  for (let j = 0; j < 8; j++) for (let i = -1; i < 5; i++) { const ox = (j % 2) * n / 8; x.fillStyle = `hsl(${38 + rnd() * 8},${22 + rnd() * 10}%,${62 + rnd() * 10}%)`; x.fillRect(i * n / 4 + ox + 3, j * n / 8 + 3, n / 4 - 6, n / 8 - 6); }
  ruido(x, n, 0.14, 80); TEX.cantera = [tex(c, 2.0, true), tex(normalDe(c, n, 1.0), 2.0)];
  // hoja: ramillete de hojas compuestas de nogal pecanero (alfa)
  n = 512; [c, x] = lienzo(n); x.clearRect(0, 0, n, n);
  for (let r = 0; r < 7; r++) {
    const ang = -Math.PI / 2 + (r - 3) * 0.5 + (rnd() - 0.5) * 0.3, L = n * (0.4 + rnd() * 0.1), cx = n / 2 + (rnd() - 0.5) * 60, cy = n * 0.6 + (rnd() - 0.5) * 60;
    x.save(); x.translate(cx, cy); x.rotate(ang);
    x.strokeStyle = "rgba(70,60,30,0.9)"; x.lineWidth = 3; x.beginPath(); x.moveTo(0, 0); x.lineTo(L, 0); x.stroke();
    const nf = 9 + Math.floor(rnd() * 4);
    for (let k = 0; k < nf; k++) {
      const t = (k + 1) / (nf + 1), px = t * L, lado = k % 2 ? 1 : -1, lh = n * (0.075 + rnd() * 0.03) * (1 - 0.3 * t), lw = lh * 0.3;
      const g = `hsl(${95 + rnd() * 25},${36 + rnd() * 20}%,${24 + rnd() * 14}%)`;
      x.save(); x.translate(px, 0); x.rotate(lado * (0.9 + rnd() * 0.4)); x.fillStyle = g; x.beginPath(); x.ellipse(lh * 0.55, 0, lh * 0.55, lw, 0, 0, Math.PI * 2); x.fill();
      x.strokeStyle = "rgba(255,255,255,0.18)"; x.lineWidth = 1; x.beginPath(); x.moveTo(0, 0); x.lineTo(lh, 0); x.stroke(); x.restore();
    }
    x.save(); x.translate(L, 0); x.rotate(0); x.fillStyle = `hsl(${100 + rnd() * 20},${45}%,${32}%)`; x.beginPath(); x.ellipse(n * 0.03, 0, n * 0.035, n * 0.015, 0, 0, Math.PI * 2); x.fill(); x.restore();
    x.restore();
  }
  TEX.hoja = new THREE.CanvasTexture(c); TEX.hoja.colorSpace = THREE.SRGBColorSpace; TEX.hoja.anisotropy = 8;
  // brizna: un manojo de hojas de pasto (alfa)
  n = 256; [c, x] = lienzo(n); x.clearRect(0, 0, n, n);
  for (let k = 0; k < 26; k++) {
    const x0 = n * (0.3 + rnd() * 0.4), h = n * (0.45 + rnd() * 0.5), dx = (rnd() - 0.5) * n * 0.5, wdt = 2 + rnd() * 3;
    x.strokeStyle = `hsl(${85 + rnd() * 30},${40 + rnd() * 25}%,${22 + rnd() * 22}%)`; x.lineWidth = wdt; x.lineCap = "round";
    x.beginPath(); x.moveTo(x0, n); x.quadraticCurveTo(x0 + dx * 0.3, n - h * 0.6, x0 + dx, n - h); x.stroke();
  }
  TEX.brizna = new THREE.CanvasTexture(c); TEX.brizna.colorSpace = THREE.SRGBColorSpace;
  // nubes: cúmulos dispersos por ruido con umbral, con base sombreada y bordes suaves; textura RGBA directa (sin alfa premultiplicado del canvas)
  const nw = 1536, nh = 1536; const dd = new Uint8Array(nw * nh * 4); const oct = []; for (let o = 0; o < 5; o++) { const sN = 6 << o, g = new Float32Array(sN * sN); for (let i = 0; i < sN * sN; i++) g[i] = rnd(); oct.push([sN, g]); }
  const val = (fx, fy) => { let v = 0, amp = 1, tot = 0; for (const [sN, g] of oct) { const X = fx * sN, Y = fy * sN, x0 = ((Math.floor(X) % sN) + sN) % sN, y0 = ((Math.floor(Y) % sN) + sN) % sN, x1 = (x0 + 1) % sN, y1 = (y0 + 1) % sN, tx = X - Math.floor(X), ty = Y - Math.floor(Y), sx = tx * tx * (3 - 2 * tx), sy = ty * ty * (3 - 2 * ty); const a = g[y0 * sN + x0] * (1 - sx) + g[y0 * sN + x1] * sx, b = g[y1 * sN + x0] * (1 - sx) + g[y1 * sN + x1] * sx; v += (a * (1 - sy) + b * sy) * amp; tot += amp; amp *= 0.55; } return v / tot; };
  for (let y = 0; y < nh; y++) for (let xx = 0; xx < nw; xx++) {
    const v = val(xx / nw, y / nh);                                       // alt = 1 arriba (fila 0 del DataTexture es el borde inferior de la textura → uv.y 0 = horizonte)
    const dens = Math.max(0, Math.min(1, (v - 0.3) * 2.2));   // densidad continua (textura repetible); la cobertura se decide en el shader con un umbral suave
    const espesor = Math.max(0, v - 0.5) * 6; const lum = Math.round(255 - 70 * Math.min(1, espesor) + 25 * Math.max(0, Math.min(1, (val(xx / nw + 0.004, y / nh + 0.004) - v) * 14)));
    const i = (y * nw + xx) * 4; dd[i] = Math.min(255, lum); dd[i + 1] = Math.min(255, lum); dd[i + 2] = Math.min(255, lum + 4); dd[i + 3] = Math.round(dens * 255);
  }
  TEX.nubes = new THREE.DataTexture(dd, nw, nh, THREE.RGBAFormat); TEX.nubes.colorSpace = THREE.SRGBColorSpace; TEX.nubes.wrapS = THREE.RepeatWrapping; TEX.nubes.magFilter = THREE.LinearFilter; TEX.nubes.minFilter = THREE.LinearMipmapLinearFilter; TEX.nubes.generateMipmaps = true; TEX.nubes.needsUpdate = true;
}

/* ---------- geometría: prismas → caras con UV planar, acumuladas en búferes que crecen ---------- */
function col(s) { return [parseInt(s.slice(1, 3), 16), parseInt(s.slice(3, 5), 16), parseInt(s.slice(5, 7), 16), s.length > 7 ? parseInt(s.slice(7, 9), 16) / 255 : 1]; }
class Buf {
  constructor(T, n) { this.T = T; this.a = new T(n || 1024); this.n = 0; }
  cabe(k) { if (this.n + k > this.a.length) { const b = new this.T(Math.max(this.a.length * 2, this.n + k)); b.set(this.a.subarray(0, this.n)); this.a = b; } }
  fin() { return this.a.slice(0, this.n); }
}
/* Malla: acumula prismas (posición, normal en Int8, UV, color en Uint8) y entrega una sola BufferGeometry. */
class Malla {
  constructor() { this.pos = new Buf(Float32Array, 2048); this.nor = new Buf(Int8Array, 2048); this.uv = new Buf(Float32Array, 1024); this.col = new Buf(Uint8Array, 2048); this.idx = new Buf(Uint32Array, 2048); this.nv = 0; }
  v(x, y, z, nx, ny, nz, u, w, c) {
    const P = this.pos, N = this.nor, U = this.uv, C = this.col;
    P.cabe(3); P.a[P.n++] = x; P.a[P.n++] = y; P.a[P.n++] = z;
    N.cabe(3); N.a[N.n++] = Math.round(nx * 127); N.a[N.n++] = Math.round(ny * 127); N.a[N.n++] = Math.round(nz * 127);
    U.cabe(2); U.a[U.n++] = u; U.a[U.n++] = w;
    C.cabe(3); C.a[C.n++] = c[0]; C.a[C.n++] = c[1]; C.a[C.n++] = c[2];
    return this.nv++;
  }
  tri(a, b, c) { const I = this.idx; I.cabe(3); I.a[I.n++] = a; I.a[I.n++] = b; I.a[I.n++] = c; }
  prisma(pts, z0, h, c, sinBase) {
    const n = pts.length; if (n < 3) return;
    let area = 0; for (let i = 0; i < n; i++) { const a = pts[i], b = pts[(i + 1) % n]; area += a[0] * b[1] - b[0] * a[1]; }
    if (area < 0) pts = pts.slice().reverse();
    let tri = null, convexo = true;
    if (n > 4) for (let i = 0; i < n && convexo; i++) { const a = pts[i], b = pts[(i + 1) % n], d = pts[(i + 2) % n]; if ((b[0] - a[0]) * (d[1] - b[1]) - (b[1] - a[1]) * (d[0] - b[0]) < -1e-9) convexo = false; }
    if (!convexo) tri = THREE.ShapeUtils.triangulateShape(pts.map(p => new THREE.Vector2(p[0], p[1])), []);
    let base = this.nv;
    for (const p of pts) this.v(p[0], p[1], z0 + h, 0, 0, 1, p[0], p[1], c);
    if (tri) for (const t of tri) this.tri(base + t[0], base + t[1], base + t[2]); else for (let i = 1; i < n - 1; i++) this.tri(base, base + i, base + i + 1);
    if (!sinBase) {
      base = this.nv; for (const p of pts) this.v(p[0], p[1], z0, 0, 0, -1, p[0], p[1], c);
      if (tri) for (const t of tri) this.tri(base + t[2], base + t[1], base + t[0]); else for (let i = 1; i < n - 1; i++) this.tri(base, base + i + 1, base + i);
    }
    let s = 0;
    for (let i = 0; i < n; i++) {
      const a = pts[i], b = pts[(i + 1) % n], dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1, nx = dy / l, ny = -dx / l;
      base = this.nv;
      this.v(a[0], a[1], z0, nx, ny, 0, s, z0, c); this.v(b[0], b[1], z0, nx, ny, 0, s + l, z0, c); this.v(b[0], b[1], z0 + h, nx, ny, 0, s + l, z0 + h, c); this.v(a[0], a[1], z0 + h, nx, ny, 0, s, z0 + h, c);
      this.tri(base, base + 1, base + 2); this.tri(base, base + 2, base + 3); s += l;
    }
  }
  geo() {
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(this.pos.fin(), 3)); g.setAttribute("normal", new THREE.BufferAttribute(this.nor.fin(), 3, true));
    g.setAttribute("uv", new THREE.BufferAttribute(this.uv.fin(), 2)); g.setAttribute("color", new THREE.BufferAttribute(this.col.fin(), 3, true));
    g.setIndex(new THREE.BufferAttribute(this.nv > 65535 ? this.idx.fin() : new Uint16Array(this.idx.a.subarray(0, this.idx.n)), 1));
    g.computeBoundingSphere(); g.computeBoundingBox(); return g;
  }
}
function centroRadio(pts) {
  let cx = 0, cy = 0; for (const p of pts) { cx += p[0]; cy += p[1]; } cx /= pts.length; cy /= pts.length;
  let r = 0; for (const p of pts) r += Math.hypot(p[0] - cx, p[1] - cy); return [cx, cy, r / pts.length];
}

function enPoligono(x, y, P) {
  let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) { const a = P[i], b = P[j]; if ((a[1] > y) !== (b[1] > y) && x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]) c = !c; } return c;
}
/* ---------- clasificación de materiales ---------- */
const MAT_EXPL = { aplanado: "aplanado", ladrillo: "ladrillo", ladrillo_liso: "ladrillo_liso", cantera: "cantera", concreto_liso: "concreto_liso", metal: "metal", acero: "acero", madera: "madera",
  vidrio: "vidrio", vidrio_lejos: "vidrio_lejos", luz: "luz", int: "interior", tela: "tela", piso: "piso", luz_int: "luz_int", azotea: "azotea", plastico: "plastico", panel: "panel", tierra: "tierra", adoquin: "adoquin", teja: "teja", lona: "lona", tartan: "tartan" };
const SUELOS = new Set(["pasto", "asfalto", "tierra", "adoquin", "concreto", "grava", "azotea", "piso", "tartan"]);
function clase(p) {
  const [pts, z, h, c, g, mat] = p;
  if (mat && MAT_EXPL[mat] && !(mat === "tierra" && g === "suelo")) return MAT_EXPL[mat];
  const [r, gg, b, a] = col(c), hex = c.slice(0, 7), [, , rad] = centroRadio(pts);
  if (g === "luz" && (hex === "#e6e6e6" || hex === "#eaeaea")) return "luz";
  if (g === "arboles") return rad > 0.9 ? "copa" : "corteza";
  if (g === "plantas") return rad > 0.22 ? (rad > 0.9 ? "copa" : "arbusto") : "corteza";
  if (a < 1) return "vidrio";
  if (g === "suelo" || mat === "suelo") {
    if (hex === "#86b35f" || hex === "#7aa855") return "pasto";
    if (hex === "#5c5c5c" || hex === "#5a5a5a") return "asfalto";
    if (hex === "#c9b89a" || hex === "#d8cdb3") return "tierra";
    if (hex === "#dad7d0" || hex === "#d0cdc5" || hex === "#e2ded4") return "adoquin";
    if (hex === "#c6c2b9" || hex === "#c3bfb6" || hex === "#a9a59d" || hex === "#a8a49c") return "concreto";
    if (hex === "#b9b3a8") return "grava";
    return "mate";
  }
  if (hex === "#b3563f") return "ladrillo";
  if (hex === "#d6c6a4" || hex === "#bda98a") return "cantera";
  if (hex === "#8a5a2c" || hex === "#9a6a3a" || hex === "#5a4632" || hex === "#a97a4e" || hex === "#7a5a3a" || hex === "#95642f") return "madera";
  if (hex === "#33363a" || hex === "#3a3a3a" || hex === "#2a2a2a" || hex === "#3b3b3b" || hex === "#222222" || hex === "#1e1e1e" || hex === "#2b2b2b") return "metal";
  if (hex === "#b3bac1" || hex === "#c9c9c9" || hex === "#d8d8d8" || hex === "#8a8a8a") return "acero";
  if (g === "autos") return "auto";
  if (g === "muebles") return "mueble";
  if (g === "casa" || g === "edif") return (hex === "#55534f" || hex === "#9a9a9a") ? "concreto_liso" : "aplanado";
  return "mate";
}
/* color de vértice (0–255, lineal) de un prisma según su clase: el material lleva la textura y el vértice el tono */
const _c = new THREE.Color();
function tinte(k, hex) {
  _c.set(hex);
  if (k === "pasto") _c.multiplyScalar(1.2); else if (k === "asfalto") _c.set(0x9a9a98); else if (k === "tartan") _c.multiplyScalar(1.15); else if (k === "tierra" || k === "adoquin" || k === "concreto") _c.multiplyScalar(1.05);
  else if (k === "ladrillo") _c.set(0xffffff); else if (k === "cantera") _c.multiplyScalar(1.1); else if (k === "madera") _c.multiplyScalar(1.15); else if (k === "corteza") _c.multiplyScalar(1.7);
  else if (k === "vidrio") _c.multiplyScalar(0.8); else if (k === "arbusto" || k === "copa") _c.multiplyScalar(0.5);
  return [Math.min(255, Math.round(_c.r * 255)), Math.min(255, Math.round(_c.g * 255)), Math.min(255, Math.round(_c.b * 255))];
}
/* Lee una escena de /datos/escenas/: junta sus partes y le cuelga los tipos de casa y las variantes de nogal que usa (se leen una sola vez).
   op.detalle === false deja las partes de detalle sin leer (quedan en d.partes_det para irlas agregando con F.agregar); op.avance(hechas, total). */
const COMUN = {};
export async function leerEscena(id, op) {
  op = op || {}; const base = op.base || "/datos/escenas/"; let hechas = 0, total = 1;
  const J = (f) => fetch(base + f).then(r => { if (!r.ok) throw new Error(f + ": " + r.status); return r.json(); }).then(x => { hechas++; if (op.avance) op.avance(hechas, total); return x; });
  const d = await J(id + ".json"); d.id = id;
  const usa = d.usa || [], partes = d.partes || [], det = op.detalle === false ? [] : (d.partes_det || []); total = 1 + usa.length + partes.length + det.length;
  const junta = (q) => { for (const k in q) d[k] = (d[k] || []).concat(q[k]); };
  const [com, ps, ds] = await Promise.all([Promise.all(usa.map(u => (COMUN[u] = COMUN[u] || J(u + ".json")))), Promise.all(partes.map(J)), Promise.all(det.map(J))]);
  usa.forEach((u, i) => { if (u === "casas") d.tipos = com[i]; if (u === "nogales") d.nogales = com[i]; });
  ps.forEach(junta); ds.forEach(junta); if (op.detalle !== false) d.partes_det = [];
  return d;
}
const CEL_BASE = 192, CEL_DET = 64;      // celdas de la geometría fija (m): la base siempre se dibuja (con recorte por cámara); el detalle sólo cerca

export class Foto3D {
  constructor(canvas, op) {
    this.cv = canvas;
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: !(op && op.antialias === false), preserveDrawingBuffer: true, powerPreference: "high-performance" });
    this.renderer.shadowMap.enabled = true; this.renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping; this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    if (!Object.keys(TEX).length) texturas();
    this.pmrem = new THREE.PMREMGenerator(this.renderer);
    this.opciones = { gente: true, autos: true, ao: true, sombras: 4096, nueces: true, pasto: true };
    this.tiempo = { value: 0 };                 // reloj del viento (hojas)
    /* radios de detalle (m) en tiempo real; `calidad` los escala. En foto se usan los de FOTO. */
    this.RT = { casa: 80, det: 115, ramas: 100, hojasA: 40, hojasB: 125, lejos: 260, mata: 62, pasto: 24, luces: 12, sombra: 105 };
    this.FOTO = { casa: 230, det: 420, ramas: 420, hojasA: 0, hojasB: 0, hojas: 260, lejos: 900, pasto: 0, luces: 64, sombra: 0 };
    this.calidad = 1;
  }
  /* materiales: uno por clase; el color va en los vértices */
  material(k) {
    this._mats = this._mats || {}; if (this._mats[k]) return this._mats[k];
    let m; const T = this.tiempo;
    const std = (o) => new THREE.MeshStandardMaterial(Object.assign({ color: 0xffffff, vertexColors: true, roughness: 0.9, metalness: 0 }, o));
    const t = (k2) => Object.assign({ map: TEX[k2][0], normalMap: TEX[k2][1] }, TEX[k2][2] ? { roughnessMap: TEX[k2][2] } : {});
    const inyectar = (mat, tipo) => {
      mat.onBeforeCompile = (sh) => {
        sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vWp;").replace("#include <worldpos_vertex>", "#include <worldpos_vertex>\n#ifdef USE_INSTANCING\nvWp = (modelMatrix * instanceMatrix * vec4(transformed, 1.0)).xyz;\n#else\nvWp = (modelMatrix * vec4(transformed, 1.0)).xyz;\n#endif");
        const extra = tipo === "suelo" ? "diffuseColor.rgb *= 0.8 + 0.4 * fbm(vWp.xy * 0.035); diffuseColor.rgb *= 0.92 + 0.16 * fbm(vWp.xy * 0.5 + 7.0);"
          : tipo === "verde" ? "diffuseColor.rgb *= 0.55 + 0.9 * fbm(vWp.xy * 1.3 + vWp.z * 0.9); diffuseColor.rgb *= 0.8 + 0.4 * fbm(vWp.xy * 5.0 + vWp.z * 4.0);"
          : tipo === "emite" ? "#ifdef USE_COLOR\n totalEmissiveRadiance *= vColor.rgb;\n#endif"
          : "float mugre = smoothstep(-0.35, 1.1, vWp.z); diffuseColor.rgb *= mix(0.7, 1.0, mugre); diffuseColor.rgb *= 0.94 + 0.12 * fbm(vec2(vWp.x + vWp.y, vWp.z) * 0.9); diffuseColor.rgb *= 1.0 - 0.1 * smoothstep(0.62, 0.95, fbm(vec2((vWp.x + vWp.y) * 2.5, vWp.z * 0.12)));";
        sh.fragmentShader = sh.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vWp;\nfloat hash2(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }\nfloat vnoise(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(hash2(i), hash2(i+vec2(1.0,0.0)), f.x), mix(hash2(i+vec2(0.0,1.0)), hash2(i+vec2(1.0,1.0)), f.x), f.y); }\nfloat fbm(vec2 p){ return 0.5*vnoise(p) + 0.25*vnoise(p*2.1) + 0.125*vnoise(p*4.3) + 0.0625*vnoise(p*8.7); }")
          .replace(tipo === "emite" ? "#include <emissivemap_fragment>" : "#include <map_fragment>", (tipo === "emite" ? "#include <emissivemap_fragment>\n" : "#include <map_fragment>\n") + extra);
      };
      return mat;
    };
    switch (k) {
      case "pasto": m = inyectar(std(Object.assign(t("pasto"), { roughness: 1 })), "suelo"); break;
      case "asfalto": m = inyectar(std(Object.assign(t("asfalto"), { roughness: 0.95 })), "suelo"); break;
      case "tartan": m = inyectar(std({ roughness: 0.88, normalMap: TEX.asfalto[1] }), "suelo"); break;      // la pista: tartán rojo con el grano del asfalto
      case "tierra": case "grava": m = inyectar(std(Object.assign(t("tierra"), { roughness: 1 })), "suelo"); break;
      case "adoquin": m = inyectar(std(Object.assign(t("adoquin"), { roughness: 0.85 })), "suelo"); break;
      case "concreto": case "azotea": m = inyectar(std(Object.assign(t("concreto"), { roughness: 0.9 })), "suelo"); break;
      case "ladrillo": m = inyectar(std(Object.assign(t("ladrillo"), { roughness: 0.95 })), "muro"); break;
      case "ladrillo_liso": case "teja": m = inyectar(std(Object.assign(t("aplanado"), { roughness: 0.95 })), "muro"); break;
      case "cantera": m = inyectar(std(Object.assign(t("cantera"), { roughness: 0.9 })), "muro"); break;
      case "madera": case "piso": m = std(Object.assign(t("madera"), { roughness: k === "piso" ? 0.45 : 0.6 })); if (k === "piso") m.userData.dentro = true; break;
      case "corteza": m = std(Object.assign(t("corteza"), { roughness: 1 })); break;
      case "aplanado": m = inyectar(std(Object.assign(t("aplanado"), { roughness: 0.85 })), "muro"); break;
      case "concreto_liso": m = inyectar(std(Object.assign(t("aplanado"), { roughness: 0.7 })), "muro"); break;
      case "interior": m = inyectar(std({ roughness: 0.95, emissive: 0xffd2a0, emissiveIntensity: 0 }), "emite"); m.userData.interior = 1; break;
      case "tela": m = inyectar(std({ roughness: 1, side: THREE.DoubleSide, emissive: 0xffd2a0, emissiveIntensity: 0 }), "emite"); m.userData.interior = 0.6; break;
      case "mueble": m = std({ roughness: 0.8 }); m.userData.dentro = true; break;
      case "lona": m = std({ roughness: 1, side: THREE.DoubleSide, transparent: true, opacity: 0.93 }); break;
      case "luz_int": m = inyectar(new THREE.MeshStandardMaterial({ color: 0xffffff, vertexColors: true, emissive: 0xffe2b0, emissiveIntensity: 0, roughness: 0.6 }), "emite"); m.userData.luzInt = true; break;
      case "metal": m = std({ roughness: 0.45, metalness: 0.6 }); break;
      case "acero": m = std({ roughness: 0.35, metalness: 0.8 }); break;
      case "plastico": m = std({ roughness: 0.5 }); break;
      case "panel": m = new THREE.MeshPhysicalMaterial({ color: 0xffffff, vertexColors: true, roughness: 0.12, metalness: 0.3, clearcoat: 1, clearcoatRoughness: 0.05, envMapIntensity: 2 }); break;
      case "auto": m = new THREE.MeshPhysicalMaterial({ color: 0xffffff, vertexColors: true, roughness: 0.25, metalness: 0.5, clearcoat: 1, clearcoatRoughness: 0.08 }); break;
      case "vidrio": m = new THREE.MeshPhysicalMaterial({ color: 0xffffff, vertexColors: true, roughness: 0.03, metalness: 0.38, transparent: true, opacity: 0.5, envMapIntensity: 3.4, side: THREE.DoubleSide, depthWrite: false, clearcoat: 1, clearcoatRoughness: 0.02 }); m.userData.vidrio = true; break;
      case "vidrio_lejos": m = inyectar(new THREE.MeshPhysicalMaterial({ color: 0x4a6072, vertexColors: true, roughness: 0.05, metalness: 0.6, envMapIntensity: 2.6, clearcoat: 1, clearcoatRoughness: 0.02, emissive: 0xffd2a0, emissiveIntensity: 0 }), "emite"); m.userData.vidrioLejos = true; break;
      case "luz": m = new THREE.MeshStandardMaterial({ color: 0xffffff, vertexColors: true, emissive: 0xfff1cc, emissiveIntensity: 1.4, roughness: 0.6 }); m.userData.luz = true; break;
      case "arbusto": case "copa": m = inyectar(std({ roughness: 1 }), "verde"); break;
      default: m = std({});
    }
    m.userData.clase = k; this._mats[k] = m; return m;
  }
  sombrea(k) { return !(k === "vidrio" || k === "interior" || k === "tela" || k === "luz_int" || k === "mueble" || k === "piso" || SUELOS.has(k)); }
  /* ---------- carga ---------- */
  async cargar(esc) {
    this.esc = esc; this.luces = (esc.luces || []).slice(); this.lamparas = []; this.pastos = []; this.duros = new Map(); this.clusters = []; this.detalles = []; this.verdes = []; this.matas = [];
    this.scene = new THREE.Scene(); this.H = null; this.hojasMesh = null; this.nuecesMesh = null; this.lejosMesh = null; this.pastoMesh = null; this._lodPos = null;
    this.agregar(esc.prismas || []);
    this.tipos(esc.tipos || {}, esc.inst || []);
    this.arboles(esc.nogales || [], esc.arboles || []);
    for (const c of (esc.copas || [])) this.clusters.push([c[0], c[1], c[2], c[3], c[4], c[5], c[6].slice(0, 7), true]);
    this.ramas(esc.ramas || []); this.suelo(); this.rotulos(esc.rotulos || []); this.faros(esc.faros || []); return this;
  }
  /* geometría fija: se reparte en celdas (base de 192 m, detalle de 64 m) y por clase de material. Se puede llamar varias veces (partes). */
  agregar(prismas) {
    const cubos = new Map(), hayArboles = (this.esc.arboles || []).length > 0 || (this.esc.copas || []).length > 0;
    for (const p of prismas) {
      const g = p[4];
      if (g === "gente" && !this.opciones.gente) continue;
      if (g === "autos" && !this.opciones.autos) continue;
      if (g === "arboles_lod") { if (hayArboles) continue; p[4] = "arboles"; }
      if (g === "arboles" && (this.esc.arboles || []).length && p[5] === "tronco") continue;      // el tronco de maqueta de un nogal instanciado
      const k = clase(p), [cx, cy, rad] = centroRadio(p[0]);
      if (k === "pasto") this.pastos.push([p[0], p[1] + p[2]]);
      else if (SUELOS.has(k) && g === "suelo" && p[1] + p[2] > -0.5 && rad < 800) {             // piso duro (banqueta, asfalto, pista…): ahí no crece pasto aunque haya jardín debajo
        let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for (const q of p[0]) { x0 = Math.min(x0, q[0]); x1 = Math.max(x1, q[0]); y0 = Math.min(y0, q[1]); y1 = Math.max(y1, q[1]); }
        const d = [x0, x1, y0, y1, p[1] + p[2], p[0].length === 4 && (Math.abs(p[0][0][0] - p[0][1][0]) < 0.01 || Math.abs(p[0][0][1] - p[0][1][1]) < 0.01) ? null : p[0]];
        for (let gx = Math.floor(x0 / 8); gx <= Math.floor(x1 / 8); gx++) for (let gy = Math.floor(y0 / 8); gy <= Math.floor(y1 / 8); gy++) { const kk = gx + "|" + gy; let L = this.duros.get(kk); if (!L) { L = []; this.duros.set(kk, L); } L.push(d); }
      }
      if (k === "copa" || k === "arbusto") { this.clusters.push([cx, cy, p[1] + p[2] / 2, rad, rad, p[2] / 2, p[3].slice(0, 7), rad >= 0.9]); this.matas.push(this.clusters[this.clusters.length - 1]); if (k === "arbusto") continue; }
      if (g === "luz" && (p[3] === "#e6e6e6" || p[3] === "#eaeaea") && p[0].length === 4) this.lamparas.push([cx, cy, p[1] - 0.15]);
      const verde = k === "copa" || k === "arbusto";
      const det = !SUELOS.has(k) && (g === "gente" || g === "plantas" || g === "muebles" || (rad < 1.0 && p[2] < 2.6)) && k !== "luz" && g !== "luz";
      const cel = det || verde ? CEL_DET : CEL_BASE, key = (verde ? "v" : det ? "d" : "b") + "|" + Math.floor(cx / cel) + "|" + Math.floor(cy / cel) + "|" + k;
      let M = cubos.get(key); if (!M) { M = { m: new Malla(), k, det, verde, cx: (Math.floor(cx / cel) + 0.5) * cel, cy: (Math.floor(cy / cel) + 0.5) * cel }; cubos.set(key, M); }
      M.m.prisma(p[0], p[1], p[2], tinte(k, p[3].slice(0, 7)), SUELOS.has(k) && p[2] < 0.2);
    }
    for (const M of cubos.values()) {
      const mesh = new THREE.Mesh(M.m.geo(), this.material(M.k));
      mesh.castShadow = this.sombrea(M.k) && !M.verde; mesh.receiveShadow = true; if (M.k === "vidrio") mesh.renderOrder = 10;
      mesh.userData = { cx: M.cx, cy: M.cy }; this.scene.add(mesh);
      if (M.verde) this.verdes.push(mesh); else if (M.det) this.detalles.push(mesh);
    }
    this._lodPos = null;
  }
  /* casas (y cualquier pieza repetida): cada tipo se arma una vez, con detalle completo (lod0) y cascarón (lod1), y se dibuja por instancias */
  tipos(tipos, inst) {
    this.T = {}; this.inst = inst;
    const M4 = new THREE.Matrix4(), q = new THREE.Quaternion(), eje = new THREE.Vector3(0, 0, 1), pos = new THREE.Vector3(), uno = new THREE.Vector3(1, 1, 1), colI = new THREE.Color();
    const porTipo = {}; inst.forEach((it, i) => (porTipo[it[0]] = porTipo[it[0]] || []).push(i));
    for (const nombre in porTipo) {
      const t = tipos[nombre]; if (!t) continue; const n = porTipo[nombre].length, T = this.T[nombre] = { idx: porTipo[nombre], lod0: [], lod1: [], n };
      for (const lod of ["lod0", "lod1"]) {
        const porClase = {};
        for (const p of (t[lod] || [])) {
          const k = clase(p);
          if (k === "copa" || k === "arbusto") { if (lod === "lod0") { T.plantas = T.plantas || []; const [cx, cy, rad] = centroRadio(p[0]); T.plantas.push([cx, cy, p[1] + p[2] / 2, rad, rad, p[2] / 2, p[3].slice(0, 7)]); } continue; }
          (porClase[k] = porClase[k] || new Malla()).prisma(p[0], p[1], p[2], tinte(k, p[3].slice(0, 7)), false);
        }
        for (const k in porClase) {
          const im = new THREE.InstancedMesh(porClase[k].geo(), this.material(k), n);
          im.castShadow = this.sombrea(k) && k !== "arbusto"; im.receiveShadow = true; im.frustumCulled = false; im.count = 0; if (k === "vidrio") im.renderOrder = 10;
          if (k === "interior" || k === "tela" || k === "luz_int" || k === "vidrio_lejos") im.userData.variar = true;
          this.scene.add(im); T[lod].push(im);
        }
      }
      // matrices de todas las instancias del tipo (se reparten entre lod0 y lod1 en cada actualización)
      T.mat = porTipo[nombre].map(i => { const it = inst[i]; q.setFromAxisAngle(eje, it[3] || 0); pos.set(it[1], it[2], it[4] || 0); return new THREE.Matrix4().compose(pos, q, uno); });
      T.brillo = porTipo[nombre].map(i => { const h = Math.abs(Math.sin(inst[i][1] * 12.9898 + inst[i][2] * 78.233 + 0.9) * 43758.5453) % 1; return h < 0.18 ? 0.1 : 0.5 + 0.5 * ((h * 7.3) % 1); });   // de noche, no todas las casas están encendidas
      for (const i of porTipo[nombre]) {
        const it = inst[i], c = Math.cos(it[3] || 0), s = Math.sin(it[3] || 0);
        for (const l of (t.luces || [])) this.luces.push([it[1] + l[0] * c - l[1] * s, it[2] + l[0] * s + l[1] * c, l[2], l[3], l[4]]);
        for (const pl of (T.plantas || [])) { this.clusters.push([it[1] + pl[0] * c - pl[1] * s, it[2] + pl[0] * s + pl[1] * c, pl[2], pl[3], pl[4], pl[5], pl[6], false]); this.matas.push(this.clusters[this.clusters.length - 1]); }
      }
    }
  }
  /* nogales: unas cuantas variantes generadas por semilla; cada árbol es una instancia girada y escalada. Ramas siempre cerca; hojas en tres
     niveles (tarjetas densas, tarjetas grandes y un volumen de copa a lo lejos). Para la foto, las hojas las pone follaje() por distancia. */
  arboles(vars, lista) {
    this.A = []; this.arb = lista; if (!lista.length) return;
    const q = new THREE.Quaternion(), eje = new THREE.Vector3(0, 0, 1), pos = new THREE.Vector3(), esc = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0), dir = new THREE.Vector3(), mid = new THREE.Vector3();
    const porVar = {}; lista.forEach((a, i) => (porVar[a[0]] = porVar[a[0]] || []).push(i));
    const matHoja = this.matHoja(), matLejos = this.material("copa"), matCorteza = this.material("corteza");
    for (const v in porVar) {
      const V = vars[v]; if (!V) continue; const idx = porVar[v], n = idx.length;
      // ramas: cilindros orientados, corteza con el encalado en el color del vértice
      const geos = [];
      for (const [x0, y0, z0, x1, y1, z1, r0, r1, c] of V.ramas) {
        dir.set(x1 - x0, y1 - y0, z1 - z0); const L = dir.length(); if (L < 0.01) continue; dir.divideScalar(L);
        const seg = r0 > 0.12 ? 8 : (r0 > 0.06 ? 6 : 4), g = new THREE.CylinderGeometry(r1, r0, L, seg, 1, true); q.setFromUnitVectors(up, dir); g.applyQuaternion(q); mid.set((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); g.translate(mid.x, mid.y, mid.z);
        const uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * Math.max(0.3, r0 * 6), uv.getY(i) * L);
        const cal = c === "#e9e7e0", tc = cal ? [3.3, 3.25, 3.1] : (() => { const t = tinte("corteza", c); return [t[0] / 255, t[1] / 255, t[2] / 255]; })();
        const colA = new Float32Array(uv.count * 3); for (let i = 0; i < uv.count; i++) colA.set(tc, i * 3); g.setAttribute("color", new THREE.BufferAttribute(colA, 3)); geos.push(g);
      }
      const gR = BGU.mergeGeometries(geos, false); geos.forEach(g => g.dispose());
      const ramas = new THREE.InstancedMesh(gR, matCorteza, n); ramas.castShadow = true; ramas.receiveShadow = true; ramas.frustumCulled = false; ramas.count = 0; this.scene.add(ramas);
      // hojas en tiempo real
      const hA = new THREE.InstancedMesh(this.geoHojas(V.copas, 0.3, 1.3), matHoja, n), hB = new THREE.InstancedMesh(this.geoHojas(V.copas, 0.042, 3.1), matHoja, n);
      for (const h of [hA, hB]) { h.castShadow = h === hA; h.receiveShadow = true; h.frustumCulled = false; h.count = 0; h.customDepthMaterial = this.matHojaProf(); this.scene.add(h); }
      // copa lejana: pocos elipsoides de baja resolución y el tronco
      const gl = [], grupos = this.agrupa(V.copas, 2);
      for (const c of grupos) { const g = new THREE.IcosahedronGeometry(1, 1); g.scale(c[3] * 1.05, c[4] * 1.05, c[5] * 1.05); g.translate(c[0], c[1], c[2]); const t = tinte("copa", c[6]), ca = new Float32Array(g.attributes.position.count * 3); for (let i = 0; i < ca.length; i += 3) { ca[i] = t[0] / 255 * 1.25; ca[i + 1] = t[1] / 255 * 1.25; ca[i + 2] = t[2] / 255 * 1.25; } g.setAttribute("color", new THREE.BufferAttribute(ca, 3)); g.deleteAttribute("uv"); gl.push(g.toNonIndexed ? g : g); }
      const tr = new THREE.CylinderGeometry(0.2, 0.28, 3.2, 6, 1, true); tr.rotateX(Math.PI / 2); tr.translate(0, 0, 1.3); { const ca = new Float32Array(tr.attributes.position.count * 3).fill(0.42); tr.setAttribute("color", new THREE.BufferAttribute(ca, 3)); tr.deleteAttribute("uv"); } gl.push(tr);
      const gL = BGU.mergeGeometries(gl.map(g => g.index ? g.toNonIndexed() : g), false); gL.computeVertexNormals();
      const lejos = new THREE.InstancedMesh(gL, matLejos, n); lejos.castShadow = true; lejos.receiveShadow = true; lejos.frustumCulled = false; lejos.count = 0; this.scene.add(lejos);
      // sombra de las copas a media distancia: el mismo volumen, invisible, sólo para el mapa de sombras (las tarjetas grandes no proyectan)
      let bx0 = 1e9, bx1 = -1e9, by0 = 1e9, by1 = -1e9, bz0 = 1e9, bz1 = -1e9; for (const c of V.copas) { bx0 = Math.min(bx0, c[0] - c[3]); bx1 = Math.max(bx1, c[0] + c[3]); by0 = Math.min(by0, c[1] - c[4]); by1 = Math.max(by1, c[1] + c[4]); bz0 = Math.min(bz0, c[2] - c[5]); bz1 = Math.max(bz1, c[2] + c[5]); }
      const g2 = new THREE.IcosahedronGeometry(1, 0); g2.scale((bx1 - bx0) / 2 * 0.92, (by1 - by0) / 2 * 0.92, (bz1 - bz0) / 2 * 0.9); g2.translate((bx0 + bx1) / 2, (by0 + by1) / 2, (bz0 + bz1) / 2); g2.deleteAttribute("uv");
      { const t = tinte("copa", (V.copas[0] || [0, 0, 0, 0, 0, 0, "#4f8f3c"])[6].slice(0, 7)), ca = new Float32Array(g2.attributes.position.count * 3); for (let i = 0; i < ca.length; i += 3) { ca[i] = t[0] / 255 * 1.25; ca[i + 1] = t[1] / 255 * 1.25; ca[i + 2] = t[2] / 255 * 1.25; } g2.setAttribute("color", new THREE.BufferAttribute(ca, 3)); g2.computeVertexNormals(); }
      const lejos2 = new THREE.InstancedMesh(g2, matLejos, n); lejos2.castShadow = false; lejos2.receiveShadow = true; lejos2.frustumCulled = false; lejos2.count = 0; this.scene.add(lejos2);
      const sp = new THREE.InstancedMesh(gL, this._matSombra || (this._matSombra = new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false })), n); sp.castShadow = true; sp.frustumCulled = false; sp.count = 0; this.scene.add(sp);
      const mats = idx.map(i => { const a = lista[i]; q.setFromAxisAngle(eje, a[3] || 0); pos.set(a[1], a[2], a[5] || 0); const k = a[4] || 1; esc.set(k, k, k); return new THREE.Matrix4().compose(pos, q, esc); });
      const tono = idx.map(i => { const h = Math.abs(Math.sin(lista[i][1] * 3.17 + lista[i][2] * 9.31) * 9973.1) % 1; return new THREE.Color().setHSL(0.27 + (h - 0.5) * 0.05, 0.5, 0.5).multiplyScalar(1.55 + (h * 3.7 % 1) * 0.5); });
      this.A.push({ idx, ramas, hA, hB, lejos, lejos2, sp, mats, tono, copas: V.copas });
    }
  }
  /* arbustos, setos y arbolitos en tiempo real: una mata de tarjetas de hojas (esfera unitaria) por racimo cercano, escalada a su tamaño */
  matasRT(ex, ey, R) {
    if (!this.mataMesh) {
      const g = this.geoHojas([[0, 0, 0, 1, 1, 1, "#ffffff"]], 0.26, 1.85), n = 4000;
      this.mataMesh = new THREE.InstancedMesh(g, this.matHoja(), n); this.mataMesh.castShadow = true; this.mataMesh.receiveShadow = true; this.mataMesh.frustumCulled = false; this.mataMesh.customDepthMaterial = this.matHojaProf(); this.mataMesh.count = 0; this.scene.add(this.mataMesh);
    }
    const im = this.mataMesh, M = new THREE.Matrix4(), q = new THREE.Quaternion(), p = new THREE.Vector3(), s = new THREE.Vector3(), c = new THREE.Color(), eje = new THREE.Vector3(0, 0, 1); let n = 0;
    if (R > 0) for (const m of this.matas) {
      if (n >= 4000) break; const d = Math.hypot(m[0] - ex, m[1] - ey); if (d > (m[7] ? R + CEL_DET * 1.45 : R)) continue;
      p.set(m[0], m[1], m[2]); q.setFromAxisAngle(eje, (m[0] * 3.1 + m[1] * 1.7) % 6.28); s.set(m[3] * 1.1, m[4] * 1.1, m[5] * 1.15); M.compose(p, q, s); im.setMatrixAt(n, M);
      im.setColorAt(n, c.set(m[6]).multiplyScalar(1.5)); n++;
    }
    im.count = n; im.visible = n > 0; im.instanceMatrix.needsUpdate = true; if (im.instanceColor) im.instanceColor.needsUpdate = true;
  }
  agrupa(copas, n) {
    // reduce los racimos de una copa a n elipsoides (por sector de azimut) para la copa lejana
    const G = []; for (let s = 0; s < n; s++) G.push([]);
    let cx = 0, cy = 0; for (const c of copas) { cx += c[0]; cy += c[1]; } cx /= copas.length || 1; cy /= copas.length || 1;
    for (const c of copas) { const a = Math.atan2(c[1] - cy, c[0] - cx) + Math.PI; G[Math.min(n - 1, Math.floor(a / (2 * Math.PI) * n))].push(c); }
    return G.filter(g => g.length).map(g => {
      let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9, z0 = 1e9, z1 = -1e9;
      for (const c of g) { x0 = Math.min(x0, c[0] - c[3]); x1 = Math.max(x1, c[0] + c[3]); y0 = Math.min(y0, c[1] - c[4]); y1 = Math.max(y1, c[1] + c[4]); z0 = Math.min(z0, c[2] - c[5]); z1 = Math.max(z1, c[2] + c[5]); }
      return [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, (x1 - x0) / 2 * 0.95, (y1 - y0) / 2 * 0.95, (z1 - z0) / 2 * 0.9, g[0][6].slice(0, 7)];
    });
  }
  matHoja() {
    if (this._matHoja) return this._matHoja;
    const m = new THREE.MeshStandardMaterial({ map: TEX.hoja, alphaTest: 0.5, side: THREE.DoubleSide, roughness: 0.8, metalness: 0, color: 0xffffff, vertexColors: true, emissive: 0x2a4a14, emissiveIntensity: 0.18 });
    m.userData.hoja = true; const T = this.tiempo;
    m.onBeforeCompile = (sh) => { sh.uniforms.uT = T; sh.vertexShader = "uniform float uT;\n" + sh.vertexShader.replace("#include <begin_vertex>", "#include <begin_vertex>\n  { float f = position.x * 0.9 + position.y * 1.3 + position.z * 0.7; transformed.x += 0.035 * sin(uT * 1.6 + f); transformed.y += 0.03 * sin(uT * 1.3 + f * 1.7); transformed.z += 0.02 * sin(uT * 2.1 + f * 0.6); }"); };
    return (this._matHoja = m);
  }
  matHojaProf() { return this._matHojaProf || (this._matHojaProf = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: TEX.hoja, alphaTest: 0.5, side: THREE.DoubleSide })); }
  geoHojas(copas, dens, tamK) {
    // tarjetas de hojas (dos planos cruzados) dentro de cada racimo de la variante, en una sola geometría
    const P = [], N = [], U = [], C = [], I = []; let nv = 0; const e = new THREE.Euler(), q = new THREE.Quaternion(), v = new THREE.Vector3(), nrm = new THREE.Vector3(), base = new THREE.Color(), cc = new THREE.Color();
    const quad = [[-0.5, -0.5, 0], [0.5, -0.5, 0], [0.5, 0.5, 0], [-0.5, 0.5, 0]], uvq = [[0, 0], [1, 0], [1, 1], [0, 1]];
    for (const c of copas) {
      const vol = 4.19 * c[3] * c[4] * c[5], n = Math.max(2, Math.round(vol * 30 * dens)), rm = (c[3] + c[4] + c[5]) / 3, tam = Math.min(1.0, Math.max(0.45, rm * 0.55)) * tamK; base.set(c[6].slice(0, 7));
      for (let k = 0; k < n; k++) {
        const u = rnd(), w0 = rnd(), w = Math.cbrt(rnd()) * 0.92 + 0.08, th = u * Math.PI * 2, ph = Math.acos(2 * w0 - 1);
        const px = c[0] + c[3] * w * Math.sin(ph) * Math.cos(th), py = c[1] + c[4] * w * Math.sin(ph) * Math.sin(th), pz = c[2] + c[5] * w * Math.cos(ph);
        e.set(rnd() * 0.8 - 0.4 + (rnd() < 0.5 ? 0 : Math.PI / 2), rnd() * 0.6 - 0.3, rnd() * Math.PI * 2); q.setFromEuler(e); const t = tam * (0.75 + rnd() * 0.5);
        cc.copy(base).multiplyScalar(0.62).offsetHSL((rnd() - 0.5) * 0.03, (rnd() - 0.5) * 0.1, (rnd() - 0.5) * 0.12);
        for (let pl = 0; pl < 2; pl++) {
          nrm.set(pl ? 1 : 0, 0, pl ? 0 : 1).applyQuaternion(q);
          for (let j = 0; j < 4; j++) { v.set(pl ? 0 : quad[j][0], quad[j][1], pl ? quad[j][0] : 0).multiplyScalar(t).applyQuaternion(q); P.push(px + v.x, py + v.y, pz + v.z); N.push(nrm.x, nrm.y, nrm.z); U.push(uvq[j][0], uvq[j][1]); C.push(cc.r, cc.g, cc.b); }
          I.push(nv, nv + 1, nv + 2, nv, nv + 2, nv + 3); nv += 4;
        }
      }
    }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(N, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(U, 2)); g.setAttribute("color", new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); return g;
  }
  /* reparte instancias y enciende o apaga el detalle según la distancia al ojo. modo: "rt" (tiempo real) o "foto" */
  lod(ex, ey, ez, modo) {
    const R = modo === "foto" ? this.FOTO : this.RT, q = modo === "foto" ? 1 : this.calidad, alto = Math.max(0, ez - 12);
    const rCasa = Math.max(0, R.casa * q - alto * 0.6), rDet = Math.max(0, R.det * q - alto * 0.8), rRam = R.ramas * q, rA = Math.max(0, R.hojasA * q - alto), rB = Math.max(0, R.hojasB * q - alto * 0.5);
    this._lodPos = [ex, ey, ez, modo];
    for (const m of this.detalles) m.visible = Math.hypot(m.userData.cx - ex, m.userData.cy - ey) < rDet + CEL_DET * 0.75;
    const rMata = modo === "foto" ? 0 : Math.max(0, R.mata * q - alto);
    for (const m of this.verdes) { const d = Math.hypot(m.userData.cx - ex, m.userData.cy - ey); m.visible = modo !== "foto" && d > rMata + CEL_DET * 0.72; }
    this.matasRT(ex, ey, rMata);
    const blanco = new THREE.Color(1, 1, 1), c = new THREE.Color();
    for (const nombre in this.T) {
      const T = this.T[nombre]; let n0 = 0, n1 = 0; const cerca = [], lejos = [];
      T.idx.forEach((i, j) => { const it = this.inst[i]; (Math.hypot(it[1] - ex, it[2] - ey) < rCasa ? cerca : lejos).push(j); });
      for (const [lista, meshes] of [[cerca, T.lod0], [lejos, T.lod1]]) for (const im of meshes) {
        lista.forEach((j, k) => { im.setMatrixAt(k, T.mat[j]); if (im.userData.variar) im.setColorAt(k, c.setScalar(1 - (1 - T.brillo[j]) * (this.nocheMez || 0))); });
        im.count = lista.length; im.instanceMatrix.needsUpdate = true; if (im.instanceColor) im.instanceColor.needsUpdate = true; im.visible = lista.length > 0;
      }
    }
    for (const A of (this.A || [])) {
      const g = { ramas: [], hA: [], hB: [], lejos: [], lejos2: [], sp: [] }, rS = (this._ext || 110) * 1.5, rL = modo === "foto" ? R.lejos : R.lejos * q + alto * 0.5;
      A.idx.forEach((i, j) => { const a = this.arb[i], d = Math.hypot(a[1] - ex, a[2] - ey); if (d < rRam) g.ramas.push(j);
        if (modo === "foto") { if (d >= R.hojas) (d < rL ? g.lejos : g.lejos2).push(j); return; }
        if (d < rA) g.hA.push(j); else if (d < rB) { g.hB.push(j); if (d < rS) g.sp.push(j); } else if (d < rL) g.lejos.push(j); else g.lejos2.push(j); });
      A.lejos.castShadow = modo === "foto" || ez > 45;
      for (const k of ["ramas", "hA", "hB", "lejos", "lejos2", "sp"]) {
        const im = A[k]; g[k].forEach((j, n) => { im.setMatrixAt(n, A.mats[j]); if (k !== "ramas" && k !== "sp") im.setColorAt(n, k === "lejos" || k === "lejos2" ? c.copy(A.tono[j]).multiplyScalar(0.34) : A.tono[j]); });
        im.count = g[k].length; im.instanceMatrix.needsUpdate = true; if (im.instanceColor) im.instanceColor.needsUpdate = true; im.visible = g[k].length > 0;
      }
    }
  }
  ramas(lista) {
    // ramas inclinadas del generador de nogales: cilindros orientados, agrupados por color (corteza / encalado)
    if (!lista.length) return;
    const por = {}; const up = new THREE.Vector3(0, 1, 0), dir = new THREE.Vector3(), q = new THREE.Quaternion(), mid = new THREE.Vector3();
    for (const [x0, y0, z0, x1, y1, z1, r0, r1, col] of lista) {
      dir.set(x1 - x0, y1 - y0, z1 - z0); const L = dir.length(); if (L < 0.01) continue; dir.divideScalar(L);
      const seg = r0 > 0.12 ? 8 : (r0 > 0.06 ? 6 : 4);
      const g = new THREE.CylinderGeometry(r1, r0, L, seg, 1, true); q.setFromUnitVectors(up, dir); g.applyQuaternion(q); mid.set((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); g.translate(mid.x, mid.y, mid.z);
      const uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * Math.max(0.3, r0 * 6), uv.getY(i) * L);
      const cal = col === "#e9e7e0", t = tinte("corteza", col), tc = cal ? [3.3, 3.25, 3.1] : [t[0] / 255, t[1] / 255, t[2] / 255];
      const ca = new Float32Array(uv.count * 3); for (let i = 0; i < uv.count; i++) ca.set(tc, i * 3); g.setAttribute("color", new THREE.BufferAttribute(ca, 3));
      (por.todo = por.todo || []).push(g);
    }
    for (const col in por) {
      const geo = BGU.mergeGeometries(por[col], false); por[col].forEach(g => g.dispose());
      const mesh = new THREE.Mesh(geo, this.material("corteza")); mesh.castShadow = true; mesh.receiveShadow = true; this.scene.add(mesh);
    }
    this.nRamas = lista.length;
  }
  follaje(cam) {
    // tarjetas de hojas instanciadas dentro de cada cluster; la densidad depende de la distancia al ojo (se rehace en cada render)
    if (this.hojasMesh) { this.scene.remove(this.hojasMesh); this.hojasMesh.geometry.dispose(); this.hojasMesh = null; }
    if (this.nuecesMesh) { this.scene.remove(this.nuecesMesh); this.nuecesMesh.geometry.dispose(); this.nuecesMesh = null; }
    const sa = Math.sin(cam.az), ca = Math.cos(cam.az), ce = Math.cos(cam.el), se = Math.sin(cam.el);
    const ex = cam.cx - sa * ce * cam.dist, ey = cam.cy - ca * ce * cam.dist, ez = cam.cz + se * cam.dist;
    const cl = (this.clusters || []).slice(), rH = this.FOTO.hojas;
    for (const A of (this.A || [])) for (const i of A.idx) {
      const a = this.arb[i]; if (Math.hypot(a[1] - ex, a[2] - ey) >= rH) continue; const c = Math.cos(a[3] || 0), s = Math.sin(a[3] || 0), k = a[4] || 1;
      for (const cp of A.copas) cl.push([a[1] + (cp[0] * c - cp[1] * s) * k, a[2] + (cp[0] * s + cp[1] * c) * k, (a[5] || 0) + cp[2] * k, cp[3] * k, cp[4] * k, cp[5] * k, cp[6].slice(0, 7), true]);
    }
    if (!cl.length) return;
    const dens = d => d < 50 ? 1 : d < 120 ? 0.6 : d < 300 ? 0.3 : d < 800 ? 0.12 : 0.05;
    const plano = new THREE.PlaneGeometry(1, 1), p2 = plano.clone().rotateY(Math.PI / 2), geo = BGU.mergeGeometries([plano, p2], false);
    const info = []; let total = 0;
    for (const c of cl) {
      const d = Math.hypot(c[0] - ex, c[1] - ey, c[2] - ez); const vol = 4.19 * c[3] * c[4] * c[5];
      const n = Math.max(3, Math.round(vol * (c[7] ? 30 : 60) * dens(d))); info.push([c, n, d]); total += n;
    }
    const tope = 1100000, f = total > tope ? tope / total : 1;
    const cuenta = info.reduce((s_, i) => s_ + Math.max(3, Math.round(i[1] * f)), 0);
    const mat = new THREE.MeshStandardMaterial({ map: TEX.hoja, alphaTest: 0.5, side: THREE.DoubleSide, roughness: 0.8, metalness: 0, color: 0xffffff, emissive: 0x2a4a14, emissiveIntensity: 0.18 }); mat.userData.hoja = true;
    const im = new THREE.InstancedMesh(geo, mat, cuenta); im.castShadow = true; im.receiveShadow = true; im.frustumCulled = false;
    im.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: TEX.hoja, alphaTest: 0.5, side: THREE.DoubleSide });
    const M = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), sv = new THREE.Vector3(), pos = new THREE.Vector3(), col = new THREE.Color();
    let i = 0; const nuez = [];
    for (const [c, n0, d] of info) {
      const n = Math.max(3, Math.round(n0 * f)), base = new THREE.Color(c[6]); const rm = (c[3] + c[4] + c[5]) / 3;
      const tam = (c[7] ? Math.min(1.0, Math.max(0.45, rm * 0.55)) : Math.max(0.3, rm * 0.8)) * Math.min(2.5, 1 / Math.sqrt(Math.max(0.05, f * dens(d))));
      for (let k = 0; k < n; k++) {
        const u = rnd(), v = rnd(), w = Math.cbrt(rnd()) * 0.92 + 0.08, th = u * Math.PI * 2, ph = Math.acos(2 * v - 1);
        pos.set(c[0] + c[3] * w * Math.sin(ph) * Math.cos(th), c[1] + c[4] * w * Math.sin(ph) * Math.sin(th), c[2] + c[5] * w * Math.cos(ph));
        e.set(rnd() * 0.8 - 0.4 + (rnd() < 0.5 ? 0 : Math.PI / 2), rnd() * 0.6 - 0.3, rnd() * Math.PI * 2); q.setFromEuler(e);
        const t = tam * (0.75 + rnd() * 0.5); sv.set(t, t, t); M.compose(pos, q, sv); im.setMatrixAt(i, M);
        col.copy(base).multiplyScalar(1.2).offsetHSL((rnd() - 0.5) * 0.03, (rnd() - 0.5) * 0.1, (rnd() - 0.5) * 0.14); im.setColorAt(i, col); i++;
        if (c[7] && this.opciones.nueces && d < 90 && k % 4 === 0 && w > 0.75) nuez.push(pos.x, pos.y, pos.z);
      }
    }
    im.count = i; im.instanceMatrix.needsUpdate = true; if (im.instanceColor) im.instanceColor.needsUpdate = true; this.scene.add(im); this.hojasMesh = im; this.nHojas = i;
    // copas lejanas (más de 250 m): además de las pocas tarjetas, un volumen opaco de copa para que desde el aire se lea la masa verde
    if (this.lejosMesh) { this.scene.remove(this.lejosMesh); this.lejosMesh = null; }
    const lejos = info.filter(k => k[2] > 250 && k[0][7]);
    if (lejos.length) {
      const gL = new THREE.IcosahedronGeometry(1, 0), mL = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 1, flatShading: true });
      const lm = new THREE.InstancedMesh(gL, mL, lejos.length); lm.castShadow = true; lm.receiveShadow = true;
      lejos.forEach(([c], idx) => { pos.set(c[0], c[1], c[2]); e.set(rnd() * 3, rnd() * 3, rnd() * 3); q.setFromEuler(e); sv.set(c[3] * 0.9, c[4] * 0.9, c[5] * 0.9); M.compose(pos, q, sv); lm.setMatrixAt(idx, M); col.set(c[6]).multiplyScalar(0.85).offsetHSL((rnd() - 0.5) * 0.03, 0, (rnd() - 0.5) * 0.1); lm.setColorAt(idx, col); });
      lm.instanceMatrix.needsUpdate = true; if (lm.instanceColor) lm.instanceColor.needsUpdate = true; this.scene.add(lm); this.lejosMesh = lm;
    }
    if (nuez.length) {
      // nueces: racimos de 2 o 3 frutos (3.5 cm, cáscara verde) cerca de la cámara
      const geoN = new THREE.SphereGeometry(0.018, 6, 5); geoN.scale(1, 1, 1.5); const matN = new THREE.MeshStandardMaterial({ color: 0x7a8a3a, roughness: 0.8 });
      const cnt = Math.min(260000, nuez.length), nz = new THREE.InstancedMesh(geoN, matN, cnt); let j = 0;
      for (let k = 0; k < cnt / 3 && j < cnt; k++) {
        const nr = 2 + (rnd() < 0.5 ? 1 : 0);
        for (let qn = 0; qn < nr && j < cnt; qn++) { pos.set(nuez[k * 3] + (rnd() - 0.5) * 0.06, nuez[k * 3 + 1] + (rnd() - 0.5) * 0.06, nuez[k * 3 + 2] - qn * 0.03); e.set(rnd() * 0.5, rnd() * 0.5, rnd() * 6.28); q.setFromEuler(e); const t = 0.9 + rnd() * 0.4; sv.set(t, t, t); M.compose(pos, q, sv); nz.setMatrixAt(j, M); col.setHSL(0.2 + rnd() * 0.05, 0.35 + rnd() * 0.2, 0.3 + rnd() * 0.15); nz.setColorAt(j, col); j++; }
      }
      nz.count = j; nz.instanceMatrix.needsUpdate = true; if (nz.instanceColor) nz.instanceColor.needsUpdate = true; this.scene.add(nz); this.nuecesMesh = nz; this.nNueces = j;
    }
  }
  horizonte() {
    // sierras lejanas en dos capas (perfil por ruido; más altas al sur y al poniente, como en Torreón) y domo de nubes
    const vn = (t) => { const i = Math.floor(t), f = t - i, sm = f * f * (3 - 2 * f); const hsh = (k) => { const x = Math.sin(k * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }; return hsh(i) * (1 - sm) + hsh(i + 1) * sm; };
    const perfil = (a, semilla, base, amp) => { const t = a / 360; const v = 0.5 * vn(t * 9 + semilla) + 0.3 * vn(t * 23 + semilla * 3) + 0.15 * vn(t * 61 + semilla * 7) + 0.05 * vn(t * 150 + semilla); const k = a * Math.PI / 180; return base + amp * Math.max(0.05, v - 0.25) * (1 + 0.8 * Math.max(0, -Math.cos(k + 0.5))); };
    this.sierras = [];
    for (const [R, semilla, base, amp, col] of [[11000, 1, 180, 900, 0x6b7689], [7500, 5, 120, 520, 0x74808f]]) {
      const n = 720, pos = [], idx = [];
      for (let i = 0; i <= n; i++) { const a = i * 360 / n, k = a * Math.PI / 180, x = Math.cos(k) * R, y = Math.sin(k) * R; pos.push(x, y, -200, x, y, perfil(a, semilla, base, amp)); if (i < n) idx.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2); }
      const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
      const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: col, roughness: 1, side: THREE.DoubleSide, fog: false })); this.scene.add(m); this.sierras.push(m);
    }
    // capa de cúmulos: un plano a 1,800 m con la textura repetida (celdas de ~5 km, nubes de 600–1,500 m); la perspectiva real
    // los hace grandes sobre la cabeza y apretados hacia el horizonte. Cobertura por umbral suave, velo uniforme cuando está nublado,
    // desvanecido a lo lejos y color según la hora.
    const dg = new THREE.PlaneGeometry(60000, 60000, 1, 1); TEX.nubes.repeat.set(12, 12); TEX.nubes.wrapT = THREE.RepeatWrapping;
    const dm = new THREE.MeshBasicMaterial({ map: TEX.nubes, transparent: true, depthWrite: false, side: THREE.DoubleSide, fog: false, opacity: 1 });
    dm.userData.u = { uUmbral: { value: 0.5 }, uOp: { value: 0.95 }, uVelo: { value: 0 } };
    dm.onBeforeCompile = (sh) => {
      Object.assign(sh.uniforms, dm.userData.u);
      sh.vertexShader = "varying vec3 vNubeWp;\n" + sh.vertexShader.replace("#include <begin_vertex>", "#include <begin_vertex>\n  vNubeWp = (modelMatrix * vec4(position, 1.0)).xyz;");
      sh.fragmentShader = sh.fragmentShader.replace("uniform vec3 diffuse;", "uniform vec3 diffuse; uniform float uUmbral; uniform float uOp; uniform float uVelo; varying vec3 vNubeWp;")
        .replace("#include <map_fragment>", "#include <map_fragment>\n  float nubeA = max(smoothstep(uUmbral, uUmbral + 0.22, texture2D(map, vMapUv).a), uVelo);\n  float lejos = 1.0 - smoothstep(9000.0, 26000.0, length(vNubeWp.xy - cameraPosition.xy));\n  diffuseColor.a = nubeA * uOp * lejos;");
    };
    const nubes = new THREE.Mesh(dg, dm); nubes.position.z = 1800; nubes.renderOrder = -5; nubes.frustumCulled = false; this.scene.add(nubes); this.nubesMesh = nubes;
    // estrellas: puntos fijos en la bóveda, visibles solo de noche (opacidad según la hora)
    const ne = 2600, ep = new Float32Array(ne * 3), ec = new Float32Array(ne * 3);
    for (let i = 0; i < ne; i++) { const az = rnd() * Math.PI * 2, el = Math.asin(rnd()) * 0.98 + 0.02, R = 20000, b = 0.35 + 0.65 * Math.pow(rnd(), 2.5), t = rnd(); ep.set([Math.cos(az) * Math.cos(el) * R, Math.sin(az) * Math.cos(el) * R, Math.sin(el) * R], i * 3); ec.set([b * (t < 0.15 ? 1.0 : 0.9), b * 0.92, b * (t < 0.15 ? 0.75 : 1.0)], i * 3); }
    const eg = new THREE.BufferGeometry(); eg.setAttribute("position", new THREE.Float32BufferAttribute(ep, 3)); eg.setAttribute("color", new THREE.Float32BufferAttribute(ec, 3));
    const em = new THREE.PointsMaterial({ size: 2.2, sizeAttenuation: false, vertexColors: true, transparent: true, opacity: 0, depthWrite: false, fog: false });
    const estrellas = new THREE.Points(eg, em); estrellas.frustumCulled = false; estrellas.renderOrder = -6; this.scene.add(estrellas); this.estrellas = estrellas;
  }
  suelo() {
    this.horizonte();
    // el terreno hasta el horizonte, por debajo del suelo de la escena
    const z = (this.esc.suelo_z === undefined ? -0.32 : this.esc.suelo_z) - 0.75;
    const g = new THREE.PlaneGeometry(30000, 30000, 1, 1); g.translate(0, 0, z);
    const uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * 30000, uv.getY(i) * 30000);
    const tc = tinte("tierra", "#c4b48f"), ca = new Float32Array(uv.count * 3); for (let i = 0; i < uv.count; i++) ca.set([tc[0] / 255, tc[1] / 255, tc[2] / 255], i * 3); g.setAttribute("color", new THREE.BufferAttribute(ca, 3));
    const m = new THREE.Mesh(g, this.material("tierra")); m.receiveShadow = true; this.scene.add(m);
  }
  /* cielo, sol y luces según la hora */
  iluminar(hora, cam, dia, aj, modo) {
    aj = aj || this.ajustes || {}; const hN = horaPreset(hora, dia || this.dia || 285);
    const H = luzSolar(hN, dia || this.dia || 285, aj), scene = this.scene; this.horaNum = hN;
    if (this.luzGrupo) scene.remove(this.luzGrupo);
    const L = this.luzGrupo = new THREE.Group(); scene.add(L);
    const S = new THREE.Vector3(...H.sol).normalize();
    // cielo físico
    const sky = new Sky(); sky.scale.setScalar(50000); const u = sky.material.uniforms;
    // crepúsculo y noche: el cielo físico se apaga en cuanto el sol baja, así que se deja el sol en el horizonte (conserva el
    // resplandor del poniente) y se atenúa todo el cielo con un uniforme propio `brillo` que decae con la profundidad del sol
    u.brillo = { value: H.cieloBrillo };
    sky.material.fragmentShader = sky.material.fragmentShader.replace("uniform float showSunDisc;", "uniform float showSunDisc; uniform float brillo;").replace("gl_FragColor = vec4( texColor, 1.0 );", "gl_FragColor = vec4( texColor * brillo, 1.0 );");
    u.turbidity.value = H.turb; u.rayleigh.value = H.ray; u.mieCoefficient.value = H.mie; u.mieDirectionalG.value = H.mieG;
    const Sl = new THREE.Vector3(...H.cieloSol);
    u.sunPosition.value.set(Sl.x, Sl.z, -Sl.y); sky.rotation.x = Math.PI / 2;          // el cielo trabaja con +Y arriba; nuestro mundo es +Z arriba
    u.cloudCoverage.value = 0.0; u.showSunDisc.value = H.elev > -0.3 ? 1 : 0;
    if (this.nubesMesh) { const cob = aj.nubes === undefined ? 0.5 : aj.nubes, u = this.nubesMesh.material.userData.u; this.nubesMesh.material.color.set(H.nubesCol); u.uOp.value = H.nubesOp; u.uUmbral.value = 1.0 - 0.95 * cob; u.uVelo.value = 0.9 * Math.max(0, Math.min(1, (cob - 0.72) / 0.28)); this.nubesMesh.visible = cob > 0.02; this.nubesMesh.material.map.offset.set((aj.viento || 0) * 0.02, (aj.viento || 0) * 0.007); }
    if (this.estrellas) { this.estrellas.material.opacity = Math.max(0, Math.min(1, (H.nocheF - 0.25) / 0.6)) * (1 - 0.7 * (aj.nubes === undefined ? 0.5 : aj.nubes)); this.estrellas.visible = this.estrellas.material.opacity > 0.02; }
    if (this.sierras) this.sierras.forEach((m, i) => m.material.color.set(H.sierrasCol).lerp(new THREE.Color(H.nieblaCol), i ? 0.42 : 0.62));
    L.add(sky);
    const skyScene = new THREE.Scene(); skyScene.add(sky.clone()); skyScene.children[0].material = sky.material;
    const env = this.pmrem.fromScene(skyScene, 0, 1, 100000); scene.environment = env.texture; scene.environmentIntensity = H.env;
    scene.background = null;
    // sol
    const sol = new THREE.DirectionalLight(H.colSol, H.int); const foco = new THREE.Vector3(cam.cx, cam.cy, cam.cz);
    sol.position.copy(foco).addScaledVector(S, 800); sol.target.position.copy(foco); L.add(sol); L.add(sol.target);
    sol.castShadow = true; const ext = modo === "rt" || cam.fov ? Math.min(700, Math.max(this.RT.sombra, (cam.cz || 0) * 1.6 + 60)) : Math.min(700, Math.max(30, cam.dist * 1.6)); this.sol = sol; this._ext = ext;
    sol.shadow.mapSize.set(this.opciones.sombras, this.opciones.sombras); sol.shadow.camera.left = -ext; sol.shadow.camera.right = ext; sol.shadow.camera.top = ext; sol.shadow.camera.bottom = -ext;
    sol.shadow.camera.near = 1; sol.shadow.camera.far = 2000; sol.shadow.bias = -0.0003; sol.shadow.normalBias = 0.02 + ext / 4000; sol.shadow.radius = 4;
    const hemi = new THREE.HemisphereLight(H.hemi[0], H.hemi[1], H.hemi[2]); hemi.position.set(0, 0, 1); L.add(hemi);
    // luces de la escena (noche y atardecer): una alberca fija de focos que se acomoda en los puntos de luz más cercanos a la cámara
    this._modoLuz = modo || "foto"; this.pool = []; const nL = H.luces > 0.05 ? (modo === "rt" ? this.RT.luces : this.FOTO.luces) : 0;
    const nP = Math.max(nL, this._poolFijo && modo === "rt" ? this.RT.luces : 0);        // _poolFijo: los focos existen aunque sea de día (apagados), para no recompilar a media transición
    for (let i = 0; i < nP; i++) { const pl = new THREE.PointLight(0xffd9a0, 0, 20, 2); L.add(pl); this.pool.push(pl); }
    this._pl = H.pl; this._luces = H.luces;
    { const [ex, ey] = this.ojo(cam), d = Math.max(0.01, cam.dist), k = Math.min(1, 30 / d); this.acomodaLuces(ex + (cam.cx - ex) * k, ey + (cam.cy - ey) * k); }
    for (const k in this._mats) { const m = this._mats[k], u = m.userData; if (u.interior || u.dentro) m.color.setScalar(0.6 + 0.4 * H.luces);
      if (u.interior) m.emissiveIntensity = 0.95 * u.interior * H.luces; else if (u.luzInt) m.emissiveIntensity = 3.0 * H.luces; else if (u.vidrioLejos) m.emissiveIntensity = 1.5 * H.luces; else if (u.luz) m.emissiveIntensity = H.emis * H.luces; }
    this.nocheMez = H.luces; this._lodPos = null; this.noche(H.luces);
    if (this._env && this._env !== env) this._env.dispose();
    this._sky = sky; this._skyEsc = skyScene; this._env = env; this._hemi = hemi; this._aj = aj; this._dia = dia || this.dia || 285;
    const distRef = modo === "rt" || cam.fov ? Math.max(60, (cam.cz || 0) * 1.5) : Math.max(1, cam.dist);
    scene.fog = new THREE.FogExp2(H.nieblaCol, H.bruma * Math.min(1, 60 / distRef) * (this.esc.bruma && this.esc.bruma[1] ? 1 : 0.6)); this._brumaK = (this.esc.bruma && this.esc.bruma[1] ? 1 : 0.6);
    this.renderer.toneMappingExposure = H.expo; this.H = H;
  }
  acomodaLuces(cx, cy) {
    if (!this.pool || !this.pool.length) return; const H = this.H || { pl: 2.4, luces: 1 };
    const calle = (this.esc.luces || []).length ? [] : (this._faros && this._faros.length ? this._faros : this.lamparas.map(l => [l[0], l[1], l[2], 5.5, "#ffd9a0"]));
    const masCerca = (L, n) => L.map(l => [((l[0] - cx) * (l[0] - cx) + (l[1] - cy) * (l[1] - cy)) / (l[3] * l[3]), l]).sort((a, b) => a[0] - b[0]).slice(0, n);
    const nCalle = Math.min(calle.length, Math.ceil(this.pool.length / 2)), cerca = masCerca(calle, nCalle).concat(masCerca(this.luces, this.pool.length - nCalle));
    this.pool.forEach((pl, i) => { const c = cerca[i]; if (!c) { pl.intensity = 0; return; } const l = c[1]; pl.color.set(l[4] || 0xffd9a0); pl.intensity = (this._pl || 2.4) * l[3] * (this._luces || 1); pl.distance = l[3] * 12; pl.position.set(l[0], l[1], l[2]); });
    this._lucesPos = [cx, cy];
  }
  /* ---------- cambio de hora animado (recorrido 3D) ----------
     Mueve la hora sin rehacer la escena de luz: el sol y su color, el cielo, las nubes, las estrellas, la niebla, la exposición, las ventanas y las
     luminarias cambian en su sitio, así que se puede llamar en cada cuadro. `calido` (0 a 1) baña la escena de luz dorada a mitad del trayecto;
     `conAmbiente` rehace el reflejo del cielo (es lo caro: basta cada pocos cuadros). Antes de animar, `focosFijos(true)` deja los focos de noche
     creados y apagados para que encenderlos no detenga el cuadro; al terminar, `focosFijos(false)`. */
  horaSuave(hN, cam, calido, conAmbiente) {
    if (!this.luzGrupo || !this._sky || this._modoLuz !== "rt") return this.iluminar(hN, cam, this._dia, this._aj, "rt");
    const aj = this._aj || {}, H = luzSuave(hN, this._dia || 285, aj), u = this._sky.material.uniforms, c = Math.max(0, Math.min(1, calido || 0)), scene = this.scene, K = new THREE.Color(), W = new THREE.Color();
    const tibio = (hex, oro, k) => K.set(hex).lerp(W.set(oro), k * c);
    u.brillo.value = H.cieloBrillo; u.turbidity.value = H.turb + 2.5 * c; u.rayleigh.value = H.ray + 0.5 * c; u.mieCoefficient.value = H.mie + 0.006 * c; u.mieDirectionalG.value = H.mieG;
    const Sl = H.cieloSol; u.sunPosition.value.set(Sl[0], Sl[2], -Sl[1]); u.showSunDisc.value = H.elev > -0.3 ? 1 : 0;
    if (this.nubesMesh) { const cob = aj.nubes === undefined ? 0.5 : aj.nubes; this.nubesMesh.material.color.copy(tibio(H.nubesCol, 0xffc296, 0.4)); this.nubesMesh.material.userData.u.uOp.value = H.nubesOp; }
    if (this.estrellas) { this.estrellas.material.opacity = Math.max(0, Math.min(1, (H.nocheF - 0.25) / 0.6)) * (1 - 0.7 * (aj.nubes === undefined ? 0.5 : aj.nubes)); this.estrellas.visible = this.estrellas.material.opacity > 0.02; }
    const niebla = new THREE.Color().copy(tibio(H.nieblaCol, 0xf0c49a, 0.35));
    if (this.sierras) this.sierras.forEach((m, i) => m.material.color.set(H.sierrasCol).lerp(niebla, i ? 0.42 : 0.62));
    if (this.sol) { this.sol.color.copy(tibio(H.colSol, 0xffb060, 0.38)); this.sol.intensity = H.int; }
    if (this._hemi) { this._hemi.color.copy(tibio(H.hemi[0], 0xf2bd92, 0.3)); this._hemi.groundColor.set(H.hemi[1]); this._hemi.intensity = H.hemi[2]; }
    if (scene.fog) scene.fog.color.copy(niebla);
    this.renderer.toneMappingExposure = H.expo * (1 + 0.07 * c); scene.environmentIntensity = H.env * (1 + 0.5 * c);
    if (conAmbiente && this._skyEsc) { const v = this._env; this._env = this.pmrem.fromScene(this._skyEsc, 0, 1, 100000); scene.environment = this._env.texture; if (v) v.dispose(); }
    this.H = H; this.horaNum = ((hN % 24) + 24) % 24; this._pl = H.pl; this._luces = H.luces;
    if (this.pool && this.pool.length) { const p = this._lucesPos || this.ojo(cam); this.acomodaLuces(p[0], p[1]); }
    for (const k in this._mats) { const m = this._mats[k], d = m.userData; if (d.interior || d.dentro) m.color.setScalar(0.6 + 0.4 * H.luces);
      if (d.interior) m.emissiveIntensity = 0.95 * d.interior * H.luces; else if (d.luzInt) m.emissiveIntensity = 3.0 * H.luces; else if (d.vidrioLejos) m.emissiveIntensity = 1.5 * H.luces; else if (d.luz) m.emissiveIntensity = H.emis * H.luces; }
    this.nocheMez = H.luces; this.noche(H.luces);
  }
  focosFijos(si, cam) {
    if (!!this._poolFijo === !!si) return; this._poolFijo = !!si;
    const hay = this.pool && this.pool.length > 0, hace = si || (this.H && this.H.luces > 0.05);
    if (hay !== !!hace && this.luzGrupo) {                                           // crea o quita los focos sin tocar lo demás
      if (hace) { for (let i = 0; i < this.RT.luces; i++) { const pl = new THREE.PointLight(0xffd9a0, 0, 20, 2); this.luzGrupo.add(pl); this.pool.push(pl); } const p = this._lucesPos || this.ojo(cam); this.acomodaLuces(p[0], p[1]); }
      else { for (const pl of this.pool) this.luzGrupo.remove(pl); this.pool = []; }
    }
  }
  /* ---------- letreros con texto ----------
     [texto, x, y, z, ancho, alto, rumbo de la cara, estilo]: z es el borde de abajo; estilos: calle (placa verde de nomenclatura), lugar (placa café),
     carril (verde de señal), pista (roja), piso (pintado en el piso; el rumbo es hacia donde mira quien lo lee) y letras (letras sueltas que
     se encienden de noche: el nombre de la entrada). Un lienzo por texto y estilo, y todos sus planos en una sola malla. */
  rotulos(lista) {
    if (this.rotGrupo) this.scene.remove(this.rotGrupo); this.rotGrupo = new THREE.Group(); this.scene.add(this.rotGrupo); this._rotMats = [];
    const EST = { calle: { fondo: "#1d4a35", tinta: "#f6f3ea", marco: 1 }, lugar: { fondo: "#3b2f24", tinta: "#f3ead8", marco: 1 }, carril: { fondo: "#12512c", tinta: "#ffffff" }, pista: { fondo: "#7a2f22", tinta: "#ffffff" }, piso: { tinta: "#f4f1ea" }, letras: { tinta: "#f8f1dc" } };
    const grupos = new Map();
    for (const r of lista) { const k = r[0] + "|" + r[7] + "|" + (r[4] / r[5]).toFixed(1); if (!grupos.has(k)) grupos.set(k, []); grupos.get(k).push(r); }
    for (const rs of grupos.values()) {
      const [txt, , , , an, al, , est] = rs[0], e = EST[est] || EST.calle, asp = an / al, Hc = est === "letras" ? 256 : 128, Wc = Math.max(64, Math.min(4096, Math.round(Hc * asp)));
      const cv = document.createElement("canvas"); cv.width = Wc; cv.height = Hc; const g = cv.getContext("2d"); g.clearRect(0, 0, Wc, Hc);
      if (e.fondo) { g.fillStyle = e.fondo; g.fillRect(0, 0, Wc, Hc); if (e.marco) { g.strokeStyle = e.tinta; g.lineWidth = Hc * 0.035; g.strokeRect(Hc * 0.07, Hc * 0.07, Wc - Hc * 0.14, Hc - Hc * 0.14); } }
      let px = Hc * (est === "letras" ? 0.98 : est === "piso" ? 0.92 : 0.6); const fuente = (p) => `${est === "letras" ? 600 : 700} ${p}px "Helvetica Neue", Helvetica, Arial, sans-serif`;
      try { g.letterSpacing = (est === "letras" ? px * 0.16 : px * 0.06) + "px"; } catch (_) { /* navegadores sin letterSpacing */ }
      g.font = fuente(px); const libre = Wc - Hc * (e.fondo ? 0.36 : 0.04), w = g.measureText(txt).width; if (w > libre) { px *= libre / w; try { g.letterSpacing = (est === "letras" ? px * 0.16 : px * 0.06) + "px"; } catch (_) { } g.font = fuente(px); }
      g.fillStyle = e.tinta; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(txt, Wc / 2 + (est === "letras" ? px * 0.08 : px * 0.03), Hc * (est === "letras" ? 0.54 : 0.53));
      const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
      const suelto = !e.fondo, mat = new THREE.MeshStandardMaterial({ map: tex, transparent: suelto, alphaTest: suelto ? 0.4 : 0, roughness: est === "letras" ? 0.35 : 0.7, metalness: est === "letras" ? 0.25 : 0, emissive: 0xffffff, emissiveMap: tex, emissiveIntensity: 0,
        side: est === "piso" ? THREE.DoubleSide : THREE.FrontSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 });
      mat.userData.rotulo = est; this._rotMats.push(mat);
      const pos = [], uv = [], nor = [], idx = [];
      for (const r of rs) {
        const [, x, y, z, a, h, az] = r, c = Math.cos(az), s = Math.sin(az), i0 = pos.length / 3;
        if (est === "piso") {                            // tendido en el piso: el renglón corre hacia la derecha de quien lo lee de frente
          const rx = s, ry = -c;
          for (const [du, dv] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { pos.push(x + rx * du * a / 2 + c * dv * h / 2, y + ry * du * a / 2 + s * dv * h / 2, z); nor.push(0, 0, 1); uv.push((du + 1) / 2, (dv + 1) / 2); }
        } else {                                         // de pie: la cara mira hacia `az`; a la derecha del que la ve queda (−sen az, cos az)·(−1)
          const rx = -s, ry = c;
          for (const [du, dv] of [[-1, 0], [1, 0], [1, 1], [-1, 1]]) { pos.push(x + rx * du * a / 2, y + ry * du * a / 2, z + dv * h); nor.push(c, s, 0); uv.push((du + 1) / 2, dv); }
        }
        idx.push(i0, i0 + 1, i0 + 2, i0, i0 + 2, i0 + 3);
      }
      const geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute("normal", new THREE.Float32BufferAttribute(nor, 3)); geo.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); geo.setIndex(idx);
      const m = new THREE.Mesh(geo, mat); m.receiveShadow = est !== "letras"; m.castShadow = false; this.rotGrupo.add(m);
    }
  }
  /* ---------- luminarias de noche ----------
     [x, y, z, tipo]: cada una deja su charco de luz en el piso (un plano con degradado, aditivo) y un halo en la cabeza; los focos de piso de los
     nogales encienden la copa. Así todo el fraccionamiento se ve alumbrado desde cualquier distancia; los focos de verdad (los que dan sombra y
     brillo a los materiales) son los más cercanos a la cámara (acomodaLuces). */
  faros(lista) {
    if (this.faroGrupo) this.scene.remove(this.faroGrupo); this.faroGrupo = new THREE.Group(); this.scene.add(this.faroGrupo); this._faros = []; this._faroMats = [];
    if (!lista.length) return;
    //            radio del charco, color, fuerza del foco, tamaño del halo
    const TIPO = { calle: [10, 0xffc27a, 5.5, 1.1], bulevar: [12.5, 0xffc885, 6.5, 1.3], acceso: [12, 0xffd49c, 4.2, 1.4], peatonal: [7, 0xffbd72, 3.2, 0.9], baliza: [3.0, 0xffb768, 1.3, 0.45],
      nogal: [3.2, 0xffbf7a, 2.4, 0], estac: [10, 0xffdcb0, 5.5, 1.1], cancha: [17, 0xf3f6ff, 8.5, 1.8], letrero: [3.6, 0xffe2bd, 2.6, 0.3], caseta: [9, 0xffe6c4, 4.5, 0] };
    const disco = (f) => { const cv = document.createElement("canvas"); cv.width = cv.height = 128; const g = cv.getContext("2d"), gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); f(gr); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t; };
    const texCharco = disco(gr => { gr.addColorStop(0, "rgba(255,255,255,0.95)"); gr.addColorStop(0.18, "rgba(255,255,255,0.62)"); gr.addColorStop(0.45, "rgba(255,255,255,0.22)"); gr.addColorStop(0.75, "rgba(255,255,255,0.05)"); gr.addColorStop(1, "rgba(255,255,255,0)"); });
    const texHalo = disco(gr => { gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(0.12, "rgba(255,255,255,0.85)"); gr.addColorStop(0.3, "rgba(255,255,255,0.25)"); gr.addColorStop(1, "rgba(255,255,255,0)"); });
    const validos = lista.filter(f => TIPO[f[3]]);
    // charcos de luz
    const mc = new THREE.MeshBasicMaterial({ map: texCharco, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -6 });
    const im = new THREE.InstancedMesh(new THREE.PlaneGeometry(2, 2), mc, validos.length), M4 = new THREE.Matrix4(), C = new THREE.Color();
    validos.forEach((f, i) => { const t = TIPO[f[3]]; M4.makeScale(t[0], t[0], 1); M4.setPosition(f[0], f[1], f[3] === "cancha" ? -0.22 : -0.305); im.setMatrixAt(i, M4); C.set(t[1]).multiplyScalar(f[3] === "baliza" || f[3] === "nogal" ? 0.7 : f[3] === "acceso" ? 0.38 : f[3] === "cancha" || f[3] === "caseta" ? 0.6 : 1); im.setColorAt(i, C); this._faros.push([f[0], f[1], Math.max(0.35, f[2]), t[2], "#" + new THREE.Color(t[1]).getHexString()]); });
    im.frustumCulled = false; im.renderOrder = 2; mc.userData.k = 0.8; this.faroGrupo.add(im); this._faroMats.push(mc);
    // halos en la cabeza de cada luminaria, por tamaño
    const porTam = new Map();
    for (const f of validos) { const t = TIPO[f[3]]; if (!t[3]) continue; if (!porTam.has(t[3])) porTam.set(t[3], []); porTam.get(t[3]).push(f); }
    for (const [tam, fs] of porTam) {
      const pos = new Float32Array(fs.length * 3), col = new Float32Array(fs.length * 3);
      fs.forEach((f, i) => { pos.set([f[0], f[1], f[2] - 0.02], i * 3); C.set(TIPO[f[3]][1]); col.set([C.r, C.g, C.b], i * 3); });
      const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(pos, 3)); g.setAttribute("color", new THREE.BufferAttribute(col, 3));
      const mp = new THREE.PointsMaterial({ size: tam, map: texHalo, vertexColors: true, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, sizeAttenuation: true, fog: false });
      const p = new THREE.Points(g, mp); p.frustumCulled = false; p.renderOrder = 3; mp.userData.k = 1.0; this.faroGrupo.add(p); this._faroMats.push(mp);
    }
    // nogales con foco de piso: la copa encendida por abajo
    const ng = validos.filter(f => f[3] === "nogal");
    if (ng.length) {
      const pos = new Float32Array(ng.length * 3); ng.forEach((f, i) => pos.set([f[0], f[1], 4.6], i * 3));
      const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
      const mp = new THREE.PointsMaterial({ size: 10, map: texCharco, color: 0xffb46a, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, sizeAttenuation: true, fog: false });
      const p = new THREE.Points(g, mp); p.frustumCulled = false; p.renderOrder = 3; mp.userData.k = 0.2; this.faroGrupo.add(p); this._faroMats.push(mp);
    }
    this.faroGrupo.visible = false;
  }
  /* enciende o apaga lo que sólo se ve de noche: charcos, halos y letreros (0 de día, 1 de noche) */
  noche(k) {
    if (this.faroGrupo) { this.faroGrupo.visible = k > 0.03; for (const m of (this._faroMats || [])) m.opacity = Math.min(1, m.userData.k * k); }
    for (const m of (this._rotMats || [])) { const e = m.userData.rotulo; m.emissiveIntensity = (e === "letras" ? 2.4 : e === "carril" ? 0.9 : e === "piso" ? 0.05 : 0.4) * k; }
  }
  estadistica() {
    const out = {}; this.scene.traverse(m => { if (!m.isMesh || !m.visible) return; let v = true, o = m; while (o) { if (!o.visible) v = false; o = o.parent; } if (!v) return;
      const g = m.geometry, t = (g.index ? g.index.count : g.attributes.position.count) / 3 * (m.isInstancedMesh ? m.count : 1), k = (m.isInstancedMesh ? "inst·" : "") + ((m.material.userData && (m.material.userData.clase || (m.material.userData.hoja ? "hoja" : ""))) || m.material.type);
      out[k] = out[k] || [0, 0]; out[k][0] += Math.round(t); out[k][1]++; });
    return out;
  }
  ojo(cam) { const sa = Math.sin(cam.az), ca = Math.cos(cam.az), ce = Math.cos(cam.el), se = Math.sin(cam.el); return [cam.cx - sa * ce * cam.dist, cam.cy - ca * ce * cam.dist, cam.cz + se * cam.dist]; }
  /* cámara con los mismos parámetros que render3d.js (az, el, zoom, dist, cx, cy, cz) */
  camara(c, w, h) {
    const sa = Math.sin(c.az), ca = Math.cos(c.az), se = Math.sin(c.el), ce = Math.cos(c.el), f = new THREE.Vector3(sa * ce, ca * ce, -se);
    const centro = new THREE.Vector3(c.cx, c.cy, c.cz), ojo = centro.clone().addScaledVector(f, -c.dist);
    const F = Math.min(w, h) / 32 * Math.pow(1.15, c.zoom) * c.dist, fov = c.fov || 2 * Math.atan(h / (2 * F)) * 180 / Math.PI;   // c.fov: campo vertical en grados (modo caminar)
    const cam = new THREE.PerspectiveCamera(fov, w / h, Math.max(0.2, c.dist / 400), 30000); cam.up.set(0, 0, 1); cam.position.copy(ojo); cam.lookAt(centro); cam.updateMatrixWorld(); return cam;
  }
  briznas(cam, radio, maximo) {
    // manojos de pasto instanciados en un radio alrededor del ojo, sólo sobre superficies de pasto (más densos cerca)
    if (this.pastoMesh) { this.scene.remove(this.pastoMesh); this.pastoMesh.geometry.dispose(); this.pastoMesh = null; }
    if (!this.opciones.pasto || !this.pastos.length) return;
    const sa = Math.sin(cam.az), ca = Math.cos(cam.az), ce = Math.cos(cam.el), se = Math.sin(cam.el);
    const ex = cam.cx - sa * ce * cam.dist, ey = cam.cy - ca * ce * cam.dist, ez = cam.cz + se * cam.dist;
    const R = radio || Math.min(90, Math.max(25, cam.dist * 1.2)); if (ez > 60) return;
    const plano = new THREE.PlaneGeometry(1, 1), p2 = plano.clone().rotateY(Math.PI / 2), p3 = plano.clone().rotateY(-Math.PI / 4), geo = BGU.mergeGeometries([plano, p2, p3], false); geo.translate(0, 0, 0.5);
    const mat = this._matBrizna || (this._matBrizna = new THREE.MeshStandardMaterial({ map: TEX.brizna, alphaTest: 0.45, side: THREE.DoubleSide, roughness: 0.9, color: 0xffffff })); mat.userData.hoja = true;
    const tope = maximo || 320000, pts = [];
    for (const [poly, z] of this.pastos) {
      let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for (const q of poly) { x0 = Math.min(x0, q[0]); x1 = Math.max(x1, q[0]); y0 = Math.min(y0, q[1]); y1 = Math.max(y1, q[1]); }
      if (x1 < ex - R || x0 > ex + R || y1 < ey - R || y0 > ey + R) continue;
      const area = (x1 - x0) * (y1 - y0); const n = Math.min(60000, Math.round(area * 1.6));
      const tri = THREE.ShapeUtils.triangulateShape(poly.map(q => new THREE.Vector2(q[0], q[1])), []);
      const areas = tri.map(t => { const a = poly[t[0]], b = poly[t[1]], c = poly[t[2]]; return Math.abs((b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])) / 2; }); const tot = areas.reduce((a, b) => a + b, 0) || 1;
      for (let k = 0; k < n; k++) {
        let u = rnd() * tot, ti = 0; while (ti < areas.length - 1 && u > areas[ti]) { u -= areas[ti]; ti++; }
        const a = poly[tri[ti][0]], b = poly[tri[ti][1]], c = poly[tri[ti][2]]; let r1 = rnd(), r2 = rnd(); if (r1 + r2 > 1) { r1 = 1 - r1; r2 = 1 - r2; }
        const px = a[0] + (b[0] - a[0]) * r1 + (c[0] - a[0]) * r2, py = a[1] + (b[1] - a[1]) * r1 + (c[1] - a[1]) * r2, d = Math.hypot(px - ex, py - ey);
        if (d > R || rnd() > Math.max(0.15, 1 - d / R)) continue;
        const L = this.duros.get(Math.floor(px / 8) + "|" + Math.floor(py / 8)); let tapado = false;
        if (L) for (const h of L) { if (px > h[0] && px < h[1] && py > h[2] && py < h[3] && h[4] >= z - 0.03 && (!h[5] || enPoligono(px, py, h[5]))) { tapado = true; break; } }
        if (tapado) continue;
        pts.push(px, py, z);
      }
      if (pts.length / 3 > tope) break;
    }
    const cnt = Math.min(tope, pts.length / 3); if (!cnt) return;
    const im = new THREE.InstancedMesh(geo, mat, cnt); im.castShadow = false; im.receiveShadow = true;
    const M = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), sc = new THREE.Vector3(), pos = new THREE.Vector3(), col = new THREE.Color();
    for (let i = 0; i < cnt; i++) {
      pos.set(pts[i * 3], pts[i * 3 + 1], pts[i * 3 + 2] - 0.02); e.set(Math.PI / 2 + (rnd() - 0.5) * 0.3, 0, rnd() * 6.28); q.setFromEuler(e);
      const t = 0.22 + rnd() * 0.18; sc.set(t * 1.3, t, t * 1.3); M.compose(pos, q, sc); im.setMatrixAt(i, M); col.setHSL(0.24 + rnd() * 0.04, 0.45 + rnd() * 0.2, 0.3 + rnd() * 0.15); im.setColorAt(i, col);
    }
    im.frustumCulled = false; im.instanceMatrix.needsUpdate = true; if (im.instanceColor) im.instanceColor.needsUpdate = true; this.scene.add(im); this.pastoMesh = im; this.nBriznas = cnt;
  }
  /* render a un tamaño dado; devuelve el canvas listo */
  render(o) {
    const w = o.w || 1920, h = o.h || 1080, cam = Object.assign({}, this.esc.cam, o.cam || {}), hora = o.hora !== undefined ? o.hora : (this.esc.hora || "dia");
    if (o.ajustes) this.ajustes = o.ajustes; if (o.dia) this.dia = o.dia;
    const [ex, ey, ez] = this.ojo(cam);
    this.iluminar(hora, cam, o.dia, o.ajustes, "foto"); this.lod(ex, ey, ez, "foto");
    this.briznas(cam); this.follaje(cam); const camera = this.camara(cam, w, h);
    this.renderer.setPixelRatio(1); this.renderer.setSize(w, h, false);
    const comp = new EffectComposer(this.renderer); comp.setSize(w, h);
    comp.addPass(new RenderPass(this.scene, camera));
    if (this.opciones.ao && !(o.ajustes && o.ajustes.ao === false)) {
      const ao = new GTAOPass(this.scene, camera, w, h); ao.output = GTAOPass.OUTPUT.Default; ao.blendIntensity = 0.9;
      ao.updateGtaoMaterial({ radius: Math.min(3, Math.max(0.4, cam.dist / 30)), distanceExponent: 1, thickness: 1, scale: 1, samples: 16, distanceFallOff: 1, screenSpaceRadius: false });
      ao.updatePdMaterial({ lumaPhi: 10, depthPhi: 2, normalPhi: 3, radius: 4, rings: 2, samples: 8 }); comp.addPass(ao);
    }
    const H = this.H, bloom = new UnrealBloomPass(new THREE.Vector2(w, h), H.bloom[0], H.bloom[1], H.bloom[2]); comp.addPass(bloom);
    comp.addPass(new OutputPass());
    const vin = new ShaderPass({ uniforms: { tDiffuse: { value: null }, f: { value: 0.28 } }, vertexShader: "varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }",
      fragmentShader: "uniform sampler2D tDiffuse; uniform float f; varying vec2 vUv; void main(){ vec4 c = texture2D(tDiffuse, vUv); float d = distance(vUv, vec2(0.5)); c.rgb *= 1.0 - f * smoothstep(0.35, 0.95, d); float l = dot(c.rgb, vec3(0.299, 0.587, 0.114)); c.rgb = mix(vec3(l), c.rgb, 1.1); c.rgb = (c.rgb - 0.5) * 1.06 + 0.5; gl_FragColor = c; }" }); comp.addPass(vin);
    comp.addPass(new SMAAPass(w, h));
    comp.render(); comp.dispose();
    return this.cv;
  }
  imagen(o) { this.render(o); return this.cv.toDataURL(o.tipo || "image/jpeg", o.calidad || 0.92); }
  /* cuadro en tiempo real (recorrido): sin posproceso; el detalle, las luces y el pasto siguen a la cámara. `ligero` espacia la sombra mientras hay movimiento */
  rapido(cam, w, h, ligero) {
    if (!this.H || this._modoLuz !== "rt") this.iluminar(this.horaNum !== undefined ? this.horaNum : (this.esc.hora || "dia"), cam, this.dia, this.ajustes, "rt");
    const [ex, ey, ez] = this.ojo(cam), L = this._lodPos;
    if (!L || L[3] !== "rt" || Math.hypot(L[0] - ex, L[1] - ey) > 7 || Math.abs(L[2] - ez) > 4) {
      this.lod(ex, ey, ez, "rt");
      for (const k of ["hojasMesh", "nuecesMesh", "lejosMesh"]) if (this[k]) { this.scene.remove(this[k]); this[k].geometry.dispose(); this[k] = null; }
    }
    if (this.pool && this.pool.length && (!this._lucesPos || Math.hypot(this._lucesPos[0] - ex, this._lucesPos[1] - ey) > 8)) this.acomodaLuces(ex, ey);
    const rp = this.RT.pasto * this.calidad;
    if (this.opciones.pasto && ez < 14 && (!this._pastoPos || Math.hypot(this._pastoPos[0] - ex, this._pastoPos[1] - ey) > rp * 0.45)) { this.briznas(cam, rp, 42000); this._pastoPos = [ex, ey]; }
    else if (ez >= 14 && this.pastoMesh) { this.scene.remove(this.pastoMesh); this.pastoMesh.geometry.dispose(); this.pastoMesh = null; this._pastoPos = null; }
    if (this.sol) {                                   // la sombra sigue al ojo
      const ext = Math.min(700, Math.max(this.RT.sombra * Math.max(0.6, this.calidad), ez * 1.6 + 60)), S = new THREE.Vector3(...this.H.sol).normalize(), sa = Math.sin(cam.az), ca = Math.cos(cam.az);
      const fx = ex + sa * ext * 0.45, fy = ey + ca * ext * 0.45, c = this.sol.shadow.camera, paso = ext * 2 / this.sol.shadow.mapSize.x * 8;
      const gx = Math.round(fx / paso) * paso, gy = Math.round(fy / paso) * paso;
      if (c.right !== ext) { c.left = -ext; c.right = ext; c.top = ext; c.bottom = -ext; c.updateProjectionMatrix(); this.sol.shadow.normalBias = 0.02 + ext / 4000; }
      this.sol.target.position.set(gx, gy, 0); this.sol.position.set(gx, gy, 0).addScaledVector(S, 800); this.sol.target.updateMatrixWorld();
    }
    this.tiempo.value = performance.now() / 1000;
    if (this.scene.fog) this.scene.fog.density = this.H.bruma * Math.min(1, 60 / Math.max(60, ez * 1.5)) * (this._brumaK || 0.6);
    const camera = this.camara(cam, w, h); this.renderer.setPixelRatio(1); if (this.cv.width !== w || this.cv.height !== h) this.renderer.setSize(w, h, false);
    this.renderer.shadowMap.autoUpdate = !ligero || (this._sombraCada = ((this._sombraCada || 0) + 1) % 3) === 0;
    this.renderer.render(this.scene, camera); this.renderer.shadowMap.autoUpdate = true;
    return this.renderer.info.render;
  }
  /* mapas de control para ControlNet: "depth" (cerca = blanco), "normal" (espacio de cámara) y "lineart" (bordes por profundidad y normales, negro sobre blanco) */
  pase(o, tipo) {
    const w = o.w || 1920, h = o.h || 1080, cam = Object.assign({}, this.esc.cam, o.cam || {}), camera = this.camara(cam, w, h), scene = this.scene;
    { const [ex, ey, ez] = this.ojo(cam); if (!this._lodPos || this._lodPos[3] !== "foto") this.lod(ex, ey, ez, "foto"); }
    if (!this.hojasMesh) this.follaje(cam);
    const r = this.renderer; r.setPixelRatio(1); r.setSize(w, h, false);
    const guardar = []; scene.traverse(m => { if (m.isMesh) guardar.push([m, m.material, m.visible]); });
    const fondo = scene.background, niebla = scene.fog, env = scene.environment; scene.fog = null; scene.environment = null;
    if (this.luzGrupo) this.luzGrupo.visible = false;
    const near = camera.near, far = Math.max(40, cam.dist * 2.5);
    const vtx = `varying float vz; varying vec3 vn; varying vec2 vUv;
void main() {
  vUv = uv;
#ifdef USE_INSTANCING
  mat4 mvm = modelViewMatrix * instanceMatrix;
#else
  mat4 mvm = modelViewMatrix;
#endif
  vec4 mv = mvm * vec4(position, 1.0);
  vn = normalize(mat3(mvm) * normal);
  vz = -mv.z;
  gl_Position = projectionMatrix * mv;
}`;
    const matDepth = (map) => new THREE.ShaderMaterial({ uniforms: { near: { value: near }, far: { value: far }, map: { value: map || null }, usaMapa: { value: map ? 1 : 0 } }, side: THREE.DoubleSide, vertexShader: vtx,
      fragmentShader: `uniform float near; uniform float far; uniform sampler2D map; uniform int usaMapa; varying float vz; varying vec3 vn; varying vec2 vUv;
void main() {
  if (usaMapa == 1 && texture2D(map, vUv).a < 0.5) discard;
  float d = clamp((vz - near) / (far - near), 0.0, 1.0);
  float v = 1.0 - pow(d, 0.6);
  gl_FragColor = vec4(v, v, v, 1.0);
}` });
    const matNormal = (map) => new THREE.ShaderMaterial({ uniforms: { map: { value: map || null }, usaMapa: { value: map ? 1 : 0 } }, side: THREE.DoubleSide, vertexShader: vtx,
      fragmentShader: `uniform sampler2D map; uniform int usaMapa; varying float vz; varying vec3 vn; varying vec2 vUv;
void main() {
  if (usaMapa == 1 && texture2D(map, vUv).a < 0.5) discard;
  vec3 n = normalize(vn);
  if (!gl_FrontFacing) n = -n;
  gl_FragColor = vec4(n * 0.5 + 0.5, 1.0);
}` });
    const mk = tipo === "normal" ? matNormal : matDepth;
    for (const [m, mat] of guardar) m.material = mk(mat && mat.userData && mat.userData.hoja ? mat.map : null);
    scene.background = new THREE.Color(tipo === "normal" ? 0x8080ff : 0x000000);
    r.toneMapping = THREE.NoToneMapping; r.render(scene, camera); r.toneMapping = THREE.ACESFilmicToneMapping;
    for (const [m, mat, vis] of guardar) { m.material = mat; m.visible = vis; }
    scene.background = fondo; scene.fog = niebla; scene.environment = env; if (this.luzGrupo) this.luzGrupo.visible = true;
    return this.cv;
  }
  lineart(o) {
    // bordes: discontinuidades de profundidad + de normales, con Sobel sobre los dos pases; negro sobre blanco
    const w = o.w || 1920, h = o.h || 1080, leer = () => { const c = document.createElement("canvas"); c.width = w; c.height = h; const x = c.getContext("2d", { willReadFrequently: true }); x.drawImage(this.cv, 0, 0); return x.getImageData(0, 0, w, h).data; };
    this.pase(o, "depth"); const D = leer(); this.pase(o, "normal"); const N = leer();
    const out = document.createElement("canvas"); out.width = w; out.height = h; const x = out.getContext("2d"); const img = x.createImageData(w, h), d = img.data;
    const at = (A, px, py, k) => A[((Math.max(0, Math.min(h - 1, py)) * w) + Math.max(0, Math.min(w - 1, px))) * 4 + k];
    for (let y = 0; y < h; y++) for (let xx = 0; xx < w; xx++) {
      let e = 0;
      const gd = Math.abs(at(D, xx + 1, y, 0) - at(D, xx - 1, y, 0)) + Math.abs(at(D, xx, y + 1, 0) - at(D, xx, y - 1, 0));
      let gn = 0; for (let k = 0; k < 3; k++) gn += Math.abs(at(N, xx + 1, y, k) - at(N, xx - 1, y, k)) + Math.abs(at(N, xx, y + 1, k) - at(N, xx, y - 1, k));
      e = Math.min(1, gd / 14 + gn / 90); const v = 255 - Math.round(255 * Math.pow(e, 0.8)); const i = (y * w + xx) * 4; d[i] = d[i + 1] = d[i + 2] = v; d[i + 3] = 255;
    }
    x.putImageData(img, 0, 0); return out;
  }
  control(o, tipo) { if (tipo === "lineart") return this.lineart(o).toDataURL("image/png"); this.pase(o, tipo); return this.cv.toDataURL("image/png"); }
}
export default Foto3D;
