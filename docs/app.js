// Demo page for dubai-sunlight. Generic home, no real building. Source: Taza (https://taza.ae), dubai-sunlight
import { sunPosition, dubaiClearSky, wallIrradiance, sunReach, sunTimes, directionName, dubaiTime } from "./sunlight.js";

const $ = (id) => document.getElementById(id);
const NS = "http://www.w3.org/2000/svg";
const el = (tag, attrs = {}, parent) => {
  const e = document.createElementNS(NS, tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  if (parent) parent.appendChild(e);
  return e;
};
const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const R_DIAL = 150;
const ICON_PLAY = '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M8 5.5v13l11-6.5z" fill="currentColor"/></svg>';
const ICON_PAUSE = '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><rect x="6.5" y="5.5" width="4" height="13" rx="1" fill="currentColor"/><rect x="13.5" y="5.5" width="4" height="13" rx="1" fill="currentColor"/></svg>';
const SCALE = 9.5; // px per metre in the plan
const T0 = 300, T1 = 1230, STEP = 5; // 05:00 to 20:30, every 5 minutes
const YEAR = new Date().getUTCFullYear();

// A generic flat, local frame in metres (x right, y down; the front faces "up").
const HW = 6, HD = 5;
const ROOMS = [
  { name: "Living room", x0: -HW, x1: 1, y0: -HD, y1: 0 },
  { name: "Kitchen", x0: 1, x1: HW, y0: -HD, y1: 0 },
  { name: "Bedroom", x0: -HW, x1: 0, y0: 0, y1: HD },
  { name: "Bedroom 2", x0: 0, x1: HW, y0: 0, y1: HD },
];
// side: 0 front, 1 right, 2 back, 3 left. a, b: window ends in local metres.
const WINDOWS = [
  { room: 0, side: 0, a: [-5.3, -HD], b: [0.3, -HD], balcony: true },
  { room: 0, side: 3, a: [-HW, -4.2], b: [-HW, -0.8] },
  { room: 1, side: 0, a: [1.8, -HD], b: [5.2, -HD] },
  { room: 1, side: 1, a: [HW, -4.2], b: [HW, -0.8] },
  { room: 2, side: 2, a: [-5.2, HD], b: [-0.8, HD] },
  { room: 2, side: 3, a: [-HW, 0.8], b: [-HW, 4.2] },
  { room: 3, side: 2, a: [0.8, HD], b: [5.2, HD] },
  { room: 3, side: 1, a: [HW, 0.8], b: [HW, 4.2] },
];
const SIDES = [
  { key: "front", label: "Front", rooms: "living room and kitchen, balcony" },
  { key: "right", label: "Right side", rooms: "kitchen and bedroom 2" },
  { key: "back", label: "Back", rooms: "both bedrooms" },
  { key: "left", label: "Left side", rooms: "living room and bedroom" },
];
const NORMAL = [[0, -1], [1, 0], [0, 1], [-1, 0]];

const state = { month: 1, t: 960, facing: 247, sill: 0.9, head: 2.4, balcony: 2, playing: false };
let day = null; // cached sun samples for the chosen month

// ---------- state in the address ----------
function readHash() {
  const h = new URLSearchParams(location.hash.slice(1));
  const num = (k, lo, hi) => { const v = parseFloat(h.get(k)); return isFinite(v) && v >= lo && v <= hi ? v : null; };
  const now = new Date(Date.now() + 4 * 3600000);
  state.month = num("m", 1, 12) ?? now.getUTCMonth() + 1;
  let t = num("t", T0, T1);
  if (t === null) {
    const nowMin = now.getUTCHours() * 60 + now.getUTCMinutes();
    const st = sunTimes(YEAR, state.month, 15);
    t = nowMin > st.sunriseMin + 30 && nowMin < st.sunsetMin - 20 ? nowMin : 930;
  }
  state.t = Math.round(t / STEP) * STEP;
  state.facing = num("f", 0, 359) ?? 247;
  state.sill = num("s", 0, 2) ?? 0.9;
  state.head = num("h", 1.8, 3.5) ?? 2.4;
  state.balcony = num("b", 0, 4) ?? 2;
}
let hashTimer = 0;
function writeHash() {
  clearTimeout(hashTimer);
  hashTimer = setTimeout(() => {
    history.replaceState(null, "", `#m=${state.month}&t=${state.t}&f=${Math.round(state.facing)}&s=${state.sill}&h=${state.head}&b=${state.balcony}`);
  }, 250);
}

// ---------- sun samples for a month (15th) ----------
function computeDay() {
  const samples = [];
  for (let t = T0; t <= T1; t += STEP) {
    const when = dubaiTime(YEAR, state.month, 15, 0, t);
    const p = sunPosition(when);
    const sky = p.altitude > 0 ? dubaiClearSky(p.zenith, state.month, p.distanceAu) : { dni: 0, dhi: 0, ghi: 0 };
    samples.push({ t, alt: p.altitude, az: p.azimuth, sky });
  }
  day = { month: state.month, samples, times: sunTimes(YEAR, state.month, 15) };
}
function sampleAt(t) {
  const i = Math.max(0, Math.min(day.samples.length - 1, Math.round((t - T0) / STEP)));
  return day.samples[i];
}
function sideAz(side) { return (state.facing + side * 90) % 360; }
function sideSun(s, side) {
  return wallIrradiance(s.alt, s.az, sideAz(side), s.sky.dni, s.sky.dhi, s.sky.ghi);
}

// ---------- drawing helpers ----------
const polar = (alt, az, r = R_DIAL) => {
  const rr = r * Math.max(0, 90 - alt) / 90;
  return [rr * Math.sin(az * Math.PI / 180), -rr * Math.cos(az * Math.PI / 180)];
};
function heat(w) { // W/m2 -> colour from cool wall to sun orange
  const k = Math.max(0, Math.min(1, w / 750));
  const a = [93, 128, 158], b = [255, 196, 120], c = [255, 110, 52];
  const mix = (p, q, u) => p.map((v, i) => Math.round(v + (q[i] - v) * u));
  const rgb = k < 0.5 ? mix(a, b, k * 2) : mix(b, c, (k - 0.5) * 2);
  return `rgb(${rgb.join(",")})`;
}
const fmt = (min) => `${String(Math.floor(min / 60)).padStart(2, "0")}:${String(Math.round(min % 60)).padStart(2, "0")}`;

function drawStatic() {
  const ticks = $("ticks");
  for (let d = 0; d < 360; d += 5) {
    const major = d % 90 === 0, mid = d % 22.5 === 0;
    const r1 = R_DIAL, r0 = R_DIAL - (major ? 10 : mid ? 7 : 3);
    const s = Math.sin(d * Math.PI / 180), c = -Math.cos(d * Math.PI / 180);
    el("line", { x1: r0 * s, y1: r0 * c, x2: r1 * s, y2: r1 * c, class: "tick" + (major ? " major" : "") }, ticks);
  }
  [["N", 0], ["E", 90], ["S", 180], ["W", 270]].forEach(([t, d]) => {
    const [x, y] = [128 * Math.sin(d * Math.PI / 180), -128 * Math.cos(d * Math.PI / 180)];
    const e = el("text", { x, y, class: "cardinal" + (t === "N" ? " n" : "") }, ticks); e.textContent = t;
  });
  [["NE", 45], ["SE", 135], ["SW", 225], ["NW", 315]].forEach(([t, d]) => {
    const [x, y] = [130 * Math.sin(d * Math.PI / 180), -130 * Math.cos(d * Math.PI / 180)];
    const e = el("text", { x, y, class: "minor-label" }, ticks); e.textContent = t;
  });
  // altitude ring labels
  [[60, 50], [30, 100]].forEach(([alt, r]) => {
    const e = el("text", { x: 3, y: -r + 7, class: "minor-label", "text-anchor": "start" }, ticks); e.textContent = alt + "°";
  });
}

function pathD(month) {
  let d = "";
  for (let t = 240; t <= 1260; t += 5) {
    const p = sunPosition(dubaiTime(YEAR, month, 15, 0, t));
    if (p.altitude <= 0) continue;
    const [x, y] = polar(p.altitude, p.azimuth);
    d += (d ? "L" : "M") + x.toFixed(1) + "," + y.toFixed(1);
  }
  return d;
}
function drawPaths() {
  const g = $("paths"); g.textContent = "";
  for (const [m, lab] of [[6, "21 Jun"], [12, "21 Dec"]]) {
    if (m === state.month) continue;
    let d = "", first = null;
    for (let t = 240; t <= 1260; t += 5) {
      const p = sunPosition(dubaiTime(YEAR, m, 21, 0, t));
      if (p.altitude <= 0) continue;
      const [x, y] = polar(p.altitude, p.azimuth);
      if (!first) first = [x, y];
      d += (d ? "L" : "M") + x.toFixed(1) + "," + y.toFixed(1);
    }
    el("path", { d, class: "path-ref" }, g);
  }
  el("path", { d: pathD(state.month), class: "path-now" }, g);
  for (let h = 6; h <= 19; h++) {
    const p = sunPosition(dubaiTime(YEAR, state.month, 15, h, 0));
    if (p.altitude <= 1) continue;
    const [x, y] = polar(p.altitude, p.azimuth);
    el("circle", { cx: x, cy: y, r: h % 3 === 0 ? 2.4 : 1.4, class: "hour-dot" }, g);
    if (h % 3 === 0) {
      const [lx, ly] = polar(p.altitude, p.azimuth, R_DIAL + 0.0001);
      const n = Math.hypot(lx, ly) || 1, r = Math.hypot(x, y);
      const off = r > 118 ? -12 : 11; // low sun: label inside the dial, clear of the ring
      if (r + off < 84) continue;     // would sit on the home: keep the dot only
      const e = el("text", { x: x + lx / n * off, y: y + ly / n * off, class: "hour-label" }, g);
      e.textContent = h < 12 ? h + "am" : h === 12 ? "noon" : (h - 12) + "pm";
    }
  }
  // fade a fixed compass label when an hour label sits on top of it
  const hours = [...g.querySelectorAll(".hour-label")].map((t) => [+t.getAttribute("x"), +t.getAttribute("y")]);
  document.querySelectorAll("#ticks .minor-label, #ticks .cardinal").forEach((t) => {
    const x = +t.getAttribute("x"), y = +t.getAttribute("y");
    t.classList.toggle("hidden", hours.some(([hx, hy]) => Math.abs(hx - x) < 20 && Math.abs(hy - y) < 11));
  });
}

function drawRose() {
  const g = $("rose"); g.textContent = "";
  const tot = new Array(16).fill(0);
  for (const s of day.samples) {
    if (s.alt <= 0) continue;
    for (let i = 0; i < 16; i++) tot[i] += wallIrradiance(s.alt, s.az, i * 22.5, s.sky.dni, s.sky.dhi, s.sky.ghi).total * STEP / 60 / 1000;
  }
  const lo = Math.min(...tot), hi = Math.max(...tot);
  for (let i = 0; i < 16; i++) {
    const a0 = (i * 22.5 - 8.5) * Math.PI / 180, a1 = (i * 22.5 + 8.5) * Math.PI / 180;
    const u = (tot[i] - lo) / Math.max(0.01, hi - lo);
    const r0 = R_DIAL + 5, r1 = r0 + 4 + 28 * u;
    const p = (r, a) => `${(r * Math.sin(a)).toFixed(1)},${(-r * Math.cos(a)).toFixed(1)}`;
    el("path", { d: `M${p(r0, a0)}A${r0},${r0} 0 0 1 ${p(r0, a1)}L${p(r1, a1)}A${r1},${r1} 0 0 0 ${p(r1, a0)}Z`,
      fill: heat(150 + 600 * u), opacity: (0.35 + 0.6 * u).toFixed(2) }, g).appendChild(
      Object.assign(document.createElementNS(NS, "title"), { textContent: `${directionName(i * 22.5)}-facing wall: ${tot[i].toFixed(1)} kWh/m² on a cloudless day` }));
  }
  day.rose = tot;
}

function drawHome(s) {
  const g = $("home"); g.textContent = "";
  g.setAttribute("transform", `rotate(${state.facing})`);
  const S = SCALE, defs = el("defs", {}, g);
  // balcony in front of the living room
  if (state.balcony > 0) el("rect", { x: -HW * S, y: (-HD - state.balcony) * S, width: 7 * S, height: state.balcony * S, rx: 2, class: "balcony" }, g);
  ROOMS.forEach((r, i) => {
    const cp = el("clipPath", { id: "room" + i }, defs);
    el("rect", { x: r.x0 * S, y: r.y0 * S, width: (r.x1 - r.x0) * S, height: (r.y1 - r.y0) * S }, cp);
    el("rect", { x: r.x0 * S, y: r.y0 * S, width: (r.x1 - r.x0) * S, height: (r.y1 - r.y0) * S, class: "floor" }, g);
  });
  // sun patches on the floor
  const rel = (s.az - state.facing) * Math.PI / 180;
  const ray = [-Math.sin(rel), Math.cos(rel)]; // horizontal direction the light travels, local frame
  const reach = {};
  if (s.alt > 0) {
    for (const w of WINDOWS) {
      const r = sunReach(s.alt, s.az, sideAz(w.side), { sill: state.sill, head: state.head, overhang: w.balcony ? state.balcony : 0 });
      if (!r.inRoom) continue;
      const n = NORMAL[w.side];
      const cosd = -(ray[0] * n[0] + ray[1] * n[1]); // > 0 when light goes inward
      if (cosd <= 0.02) continue;
      const near = Math.min(r.near, 40) / cosd, far = Math.min(r.far, 40) / cosd;
      const P = (pt, d) => `${((pt[0] + ray[0] * d) * S).toFixed(1)},${((pt[1] + ray[1] * d) * S).toFixed(1)}`;
      const gid = "pg" + WINDOWS.indexOf(w), mid = [(w.a[0] + w.b[0]) / 2, (w.a[1] + w.b[1]) / 2];
      const lg = el("linearGradient", { id: gid, gradientUnits: "userSpaceOnUse",
        x1: (mid[0] + ray[0] * near) * S, y1: (mid[1] + ray[1] * near) * S, x2: (mid[0] + ray[0] * far) * S, y2: (mid[1] + ray[1] * far) * S }, defs);
      el("stop", { offset: 0, "stop-color": "#ffd58a", "stop-opacity": 0.9 }, lg);
      el("stop", { offset: 1, "stop-color": "#ff9a4d", "stop-opacity": 0.38 }, lg);
      el("polygon", { points: [P(w.a, near), P(w.b, near), P(w.b, far), P(w.a, far)].join(" "), class: "patch", fill: `url(#${gid})`, "clip-path": `url(#room${w.room})` }, g);
      const depth = w.side % 2 === 0 ? (ROOMS[w.room].y1 - ROOMS[w.room].y0) : (ROOMS[w.room].x1 - ROOMS[w.room].x0);
      reach[w.side] = Math.max(reach[w.side] || 0, Math.min(r.far, depth));
    }
  }
  ROOMS.forEach((r) => el("rect", { x: r.x0 * S, y: r.y0 * S, width: (r.x1 - r.x0) * S, height: (r.y1 - r.y0) * S, class: "room-line" }, g));
  el("rect", { x: -HW * S, y: -HD * S, width: 2 * HW * S, height: 2 * HD * S, rx: 1.5, class: "outer" }, g);
  // windows coloured by the sun on their side
  const sideW = [0, 1, 2, 3].map((k) => s.alt > 0 ? sideSun(s, k) : { beam: 0, total: 0 });
  for (const w of WINDOWS) {
    const b = sideW[w.side].beam;
    const line = { x1: w.a[0] * S, y1: w.a[1] * S, x2: w.b[0] * S, y2: w.b[1] * S };
    if (b > 0) el("line", { ...line, class: "glow", stroke: heat(b), opacity: Math.min(0.9, 0.25 + b / 700) }, g);
    el("line", { ...line, class: "window", stroke: b > 0 ? heat(b) : "#8fb2c8" }, g);
  }
  // labels, kept upright
  ROOMS.forEach((r) => {
    const cx = (r.x0 + r.x1) / 2 * S, cy = (r.y0 + r.y1) / 2 * S;
    const t = el("text", { x: cx, y: cy, class: "room-label", transform: `rotate(${-state.facing} ${cx} ${cy})` }, g);
    t.textContent = r.name;
  });
  SIDES.forEach((sd, k) => {
    const n = NORMAL[k], off = k === 0 ? HD + state.balcony + 1.4 : (k % 2 ? HW + 1.6 : HD + 1.4);
    const cx = n[0] * off * S, cy = n[1] * off * S;
    const t = el("text", { x: cx, y: cy, class: "side-tag", fill: sideW[k].beam > 0 ? heat(sideW[k].beam) : "#9dbccb",
      transform: `rotate(${-state.facing} ${cx} ${cy})` }, g);
    t.textContent = directionName(sideAz(k));
  });
  return { sideW, reach };
}

function drawSun(s) {
  const sun = $("sun"), ray = $("sunray");
  ray.textContent = "";
  if (s.alt <= 0) { sun.style.opacity = 0; return; }
  const [x, y] = polar(s.alt, s.az);
  sun.style.opacity = 1;
  sun.setAttribute("transform", `translate(${x.toFixed(1)},${y.toFixed(1)})`);
  document.querySelectorAll("#paths .hour-label").forEach((t) => {
    t.classList.toggle("hidden", Math.hypot(+t.getAttribute("x") - x, +t.getAttribute("y") - y) < 20);
  });
  el("line", { x1: x, y1: y, x2: 0, y2: 0, class: "ray" }, ray);
}

function skyColours(s) {
  const a = s.alt;
  let top, bottom;
  if (a <= -4) { top = "#0b1a33"; bottom = "#123553"; }
  else if (a < 8) { top = "#1a2f55"; bottom = "#7a4d5e"; } // dawn, dusk
  else if (a < 25) { top = "#163d66"; bottom = "#356f8c"; }
  else { top = "#134473"; bottom = "#2a7895"; }
  document.body.style.setProperty("--sky-top", top);
  document.body.style.setProperty("--sky-bottom", bottom);
}

// ---------- side cards ----------
function buildSides() {
  const box = $("sides"); box.textContent = "";
  SIDES.forEach((sd, k) => {
    const card = document.createElement("article");
    card.className = "side"; card.id = "side" + k;
    card.innerHTML = `<div class="side-top"><h3></h3><span class="now"></span></div><p class="spans"></p><p class="energy"></p>
      <svg class="ribbon" viewBox="0 0 300 26" preserveAspectRatio="none" aria-hidden="true"></svg>`;
    box.appendChild(card);
  });
}
function spansFor(side) {
  const spans = []; let cur = null; let kwh = 0, pm = 0, mins = 0;
  for (const s of day.samples) {
    const w = s.alt > 0 ? sideSun(s, side) : { beam: 0, total: 0 };
    kwh += w.total * STEP / 60 / 1000;
    if (s.t >= 900) pm += w.total * STEP / 60 / 1000;
    if (w.beam > 0) { mins += STEP; if (!cur) { cur = [s.t, s.t + STEP]; spans.push(cur); } else cur[1] = s.t + STEP; }
    else cur = null;
  }
  return { spans, kwh, pm, mins };
}
function updateSides(s, sideW, reach) {
  SIDES.forEach((sd, k) => {
    const card = $("side" + k);
    const az = sideAz(k);
    const st = day.sideStats[k];
    card.classList.toggle("lit", sideW[k].beam > 0);
    card.querySelector("h3").innerHTML = `${sd.label} faces ${directionName(az)}<small>${Math.round(az)}° · ${sd.rooms}</small>`;
    const now = card.querySelector(".now");
    if (sideW[k].beam > 0) { now.className = "now"; now.style.color = heat(sideW[k].beam); now.textContent = `${Math.round(sideW[k].total)} W/m²`; }
    else { now.className = "now shade"; now.style.color = ""; now.textContent = s.alt > 0 ? "in shade" : "night"; }
    const spanTxt = st.spans.length ? st.spans.map(([a, b]) => `${fmt(a)}–${fmt(b)}`).join(" and ") : "never";
    card.querySelector(".spans").innerHTML = `Direct sun: <b>${spanTxt}</b>${st.mins ? ` <span class="nw">(${(st.mins / 60).toFixed(1)} h)</span>` : ""}`;
    let reachTxt = "";
    if (reach[k] !== undefined) reachTxt = ` · now reaches <b>${reach[k].toFixed(1)} m</b> into the rooms`;
    card.querySelector(".energy").innerHTML = `Cloudless day: <b>${st.kwh.toFixed(1)} kWh/m²</b>, ${st.pm.toFixed(1)} after 3 pm${reachTxt}`;
    // ribbon
    const rb = card.querySelector(".ribbon"); rb.textContent = "";
    const X = (t) => (t - T0) / (T1 - T0) * 300;
    el("rect", { x: 0, y: 2, width: 300, height: 12, rx: 3, class: "rb-bg" }, rb);
    for (const smp of day.samples) {
      if (smp.alt <= 0) continue;
      const w = sideSun(smp, k);
      if (w.beam <= 0) continue;
      el("rect", { x: X(smp.t), y: 2, width: 300 / ((T1 - T0) / STEP) + 0.4, height: 12, fill: heat(w.beam) }, rb);
    }
    for (const h of [6, 9, 12, 15, 18]) {
      const e = el("text", { x: X(h * 60), y: 24, class: "rb-axis", "text-anchor": "middle" }, rb);
      e.textContent = h === 12 ? "12" : String(h);
    }
    el("line", { x1: X(state.t), x2: X(state.t), y1: 0, y2: 16, class: "rb-now" }, rb);
  });
}

// ---------- main render ----------
function render(full) {
  if (!day || day.month !== state.month) { computeDay(); full = true; }
  if (full) {
    drawPaths(); drawRose();
    day.sideStats = [0, 1, 2, 3].map(spansFor);
  }
  const s = sampleAt(state.t);
  drawSun(s);
  skyColours(s);
  const { sideW, reach } = drawHome(s);
  updateSides(s, sideW, reach);
  $("timeOut").textContent = fmt(state.t);
  $("time").value = state.t;
  $("facing").value = Math.round(state.facing);
  $("faceOut").textContent = `${directionName(state.facing)} · ${Math.round(state.facing)}°`;
  $("dayOut").textContent = `15 ${MONTHS[state.month - 1]} · sunrise ${fmt(day.times.sunriseMin)} · sunset ${fmt(day.times.sunsetMin)}`;
  document.querySelectorAll("#months button").forEach((b, i) => b.setAttribute("aria-checked", String(i + 1 === state.month)));
  const ro = $("readout");
  if (s.alt > 0) {
    const best = sideW.map((w, k) => [w.total, k]).filter(([, k]) => sideW[k].beam > 0).sort((a, b) => b[0] - a[0])[0];
    ro.innerHTML = `Sun <b>${Math.round(s.alt)}°</b> high in the <b>${directionName(s.az)}</b> (${Math.round(s.az)}°)` +
      (best ? `<br><span class="muted">strongest on the ${SIDES[best[1]].label.toLowerCase()}: ${Math.round(best[0])} W/m², cloudless</span>` : "");
  } else {
    ro.innerHTML = `The sun is down<br><span class="muted">sunrise ${fmt(day.times.sunriseMin)}, sunset ${fmt(day.times.sunsetMin)}</span>`;
  }
  writeHash();
}

// ---------- controls ----------
function setupControls() {
  const months = $("months");
  MONTHS.forEach((m, i) => {
    const b = document.createElement("button");
    b.type = "button"; b.textContent = m[0]; b.setAttribute("role", "radio"); b.setAttribute("aria-label", m); b.title = m;
    b.onclick = () => { state.month = i + 1; render(true); };
    months.appendChild(b);
  });
  $("time").oninput = (e) => { state.t = +e.target.value; render(); };
  $("facing").oninput = (e) => { state.facing = +e.target.value; render(true); };
  $("ccw").onclick = () => { state.facing = Math.round((state.facing - 22.5 + 360) % 360); render(true); };
  $("cw").onclick = () => { state.facing = Math.round((state.facing + 22.5) % 360); render(true); };
  for (const [id, key] of [["sill", "sill"], ["head", "head"], ["balcony", "balcony"]]) {
    $(id).value = String(state[key]);
    $(id).onchange = (e) => { state[key] = +e.target.value; render(); };
  }
  // play the day
  let last = 0;
  const tick = (ts) => {
    if (!state.playing) return;
    if (last) state.t += (ts - last) / 1000 * 90; // 90 minutes a second
    last = ts;
    if (state.t > T1) state.t = T0;
    const keep = state.t; state.t = Math.round(state.t / STEP) * STEP; render(); state.t = keep;
    requestAnimationFrame(tick);
  };
  $("play").onclick = () => {
    state.playing = !state.playing; last = 0;
    $("play").setAttribute("aria-pressed", String(state.playing));
    $("play").innerHTML = state.playing ? ICON_PAUSE : ICON_PLAY;
    $("play").setAttribute("aria-label", state.playing ? "Pause" : "Play the day");
    if (state.playing) requestAnimationFrame(tick); else { state.t = Math.round(state.t / STEP) * STEP; render(); }
  };
  // drag to turn the home
  const svg = $("svg");
  let drag = null;
  const angleOf = (e) => {
    const r = svg.getBoundingClientRect();
    return Math.atan2(e.clientX - (r.left + r.width / 2), -(e.clientY - (r.top + r.height / 2))) * 180 / Math.PI;
  };
  svg.addEventListener("pointerdown", (e) => {
    drag = { a: angleOf(e), f: state.facing }; svg.setPointerCapture(e.pointerId); svg.classList.add("dragging");
  });
  svg.addEventListener("pointermove", (e) => {
    if (!drag) return;
    state.facing = ((drag.f + angleOf(e) - drag.a) % 360 + 360) % 360;
    render(true);
  });
  const end = () => { drag = null; svg.classList.remove("dragging"); };
  svg.addEventListener("pointerup", end); svg.addEventListener("pointercancel", end);
  window.addEventListener("hashchange", () => { readHash(); render(true); });
}

readHash();
drawStatic();
setupControls();
buildSides();
render(true);
