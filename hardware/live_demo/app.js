// Kibbly live feeder: the 3D dispenser follows the real motor.
//
// The STM32 sends its motor position in steps (lines P,<steps>) over the
// ST-LINK USB port. This page reads it with Web Serial and turns the 3D auger to exactly that angle
// (3200 steps = one turn). Kibble in the tube moves one pitch (40 mm) per turn, so it only moves when
// the real motor moves, falls out of the outlet into the bowl, and stops when the motor stops.

import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

// ------------------------------------------------------------------ model layout (from make_live_model.py)
const L = await (await fetch('./model/layout.json')).json();
const v3 = (a) => new THREE.Vector3(a[0], a[1], a[2]);
const O = v3(L.auger.origin);           // auger axis at the motor end of the auger
const A = v3(L.auger.axis);             // along the auger, towards the outlet
const U = v3(L.auger.up);               // up, the hopper side
const XL = v3(L.auger.open_side).negate(); // the model's own x axis (the tube is cut open on the other side)
const PITCH = L.auger.pitch;
const R_CORE = L.auger.core_d / 2, R_BORE = L.auger.bore_d / 2;
const FLIGHT_START = 25, FLIGHT_T = 3;
const INLET = L.inlet, OUTLET = L.outlet, HOP = L.hopper;
const STEPS_PER_TURN = L.steps_per_turn;
const G_PER_TURN = 20;                  // plan value from the auger volume (hardware/3d_models/auger/README.md)
const KIBBLE_PER_TURN = 30;             // pieces per pitch in the tube
const G_PER_KIBBLE = G_PER_TURN / 27;   // 27 pieces leave per turn (measured with ?bench=10): one turn shows 20 g
const BOWL = { c: v3(L.bowl.center), rb: L.bowl.bottom_d / 2, rt: L.bowl.top_d / 2, h: L.bowl.height };
const DISPLAY_DELAY_MS = 150;           // the 3D motor runs this far behind the real one, to stay smooth
const GRAVITY = 9810;                   // mm/s2
const DEBUG = new URLSearchParams(location.search).has('debug');

// ------------------------------------------------------------------ scene
const view = document.getElementById('view');
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
view.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0f1419);
scene.fog = new THREE.Fog(0x0f1419, 1400, 2600);

const camera = new THREE.PerspectiveCamera(38, window.innerWidth / window.innerHeight, 5, 5000);
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.maxPolarAngle = Math.PI * 0.49;

scene.add(new THREE.HemisphereLight(0xdfe8f0, 0x30363d, 1.1));
const sun = new THREE.DirectionalLight(0xffffff, 2.2);
sun.position.set(-200, 700, 500);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -450, right: 450, top: 450, bottom: -450, near: 10, far: 2000 });
scene.add(sun);
const fill = new THREE.DirectionalLight(0x9ec5ff, 0.6);
fill.position.set(400, 200, -300);
scene.add(fill);

const table = new THREE.Mesh(new THREE.CircleGeometry(900, 64), new THREE.MeshStandardMaterial({ color: 0x232a31, roughness: 0.95 }));
table.rotation.x = -Math.PI / 2;
table.receiveShadow = true;
scene.add(table);
const grid = new THREE.GridHelper(1600, 32, 0x2f3a45, 0x262f38);
grid.position.y = 0.2;
scene.add(grid);

// ------------------------------------------------------------------ load the feeder
const gltf = await new GLTFLoader().loadAsync('./model/feeder.glb');
const augerPivot = new THREE.Group();
augerPivot.position.copy(O);
scene.add(augerPivot);
const ghostParts = [], cutParts = [];
const meshes = [];
gltf.scene.traverse((o) => { if (o.isMesh) meshes.push(o); });
for (const m of meshes) {
  m.castShadow = m.receiveShadow = true;
  if (m.material) m.material.side = THREE.DoubleSide;
  const name = m.name || (m.parent && m.parent.name) || '';
  if (name.startsWith('Auger')) {
    m.removeFromParent();
    m.position.sub(O);
    augerPivot.add(m);
    m.material.metalness = 0.0;
    m.material.roughness = 0.5;
  } else if (name.startsWith('Tube') && name.includes('cutaway')) {
    cutParts.push(m);
  } else if (name.startsWith('Tube')) {
    m.material = new THREE.MeshStandardMaterial({ color: 0xb8c4cf, transparent: true, opacity: 0.12, depthWrite: false, side: THREE.DoubleSide });
    m.castShadow = false;
    ghostParts.push(m);
  }
}
scene.add(gltf.scene);
let xray = false;
function setXray(on) {
  xray = on;
  for (const m of cutParts) m.visible = !on;
  for (const m of ghostParts) m.material.opacity = on ? 0.32 : 0.12;
  document.getElementById('xray').textContent = on ? 'Cut open tube' : 'Clear tube';
}
setXray(false);

// labels
function label(text, pos) {
  const c = document.createElement('canvas');
  const ctx = c.getContext('2d');
  ctx.font = 'bold 34px -apple-system, Segoe UI, Arial';
  c.width = Math.ceil(ctx.measureText(text).width) + 36;
  c.height = 56;
  ctx.font = 'bold 34px -apple-system, Segoe UI, Arial';
  ctx.fillStyle = 'rgba(15,20,25,0.78)';
  ctx.beginPath();
  ctx.roundRect(0, 0, c.width, c.height, 14);
  ctx.fill();
  ctx.fillStyle = '#e6edf3';
  ctx.fillText(text, 18, 40);
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(c), depthTest: false }));
  s.scale.set(c.width * 0.3, c.height * 0.3, 1);
  s.position.copy(pos);
  s.renderOrder = 10;
  scene.add(s);
  return s;
}
const at = (z, y, x = 0) => O.clone().addScaledVector(A, z).addScaledVector(U, y).addScaledVector(XL, x);
[
  label('Hopper', at(65, 140)),
  label('Auger (40 mm pitch)', at(170, 62)),
  label('NEMA 17 motor', at(-30, 50)),
  label('Outlet', at(300, -20, 0).add(new THREE.Vector3(0, 0, 40))),
  label('Bowl on the 5 kg load cell', BOWL.c.clone().add(new THREE.Vector3(0, -22, 115))),
];

// ------------------------------------------------------------------ kibble
const MAX_KIBBLE = 3000;
const kibbleGeo = new THREE.SphereGeometry(1, 12, 8);
const kibbleMat = new THREE.MeshStandardMaterial({ roughness: 0.8, metalness: 0.0 });
const kibbleMesh = new THREE.InstancedMesh(kibbleGeo, kibbleMat, MAX_KIBBLE);
kibbleMesh.castShadow = true;
kibbleMesh.receiveShadow = true;
kibbleMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
scene.add(kibbleMesh);
const browns = [0x8b5a2b, 0x7a4a22, 0x9c6b3c, 0x6e4220, 0xa47243].map((c) => new THREE.Color(c));

const HOPPER = 0, SETTLE = 1, AUGER = 2, FALL = 3, BOWLED = 4, FREE = 5;
const kib = [];
for (let i = 0; i < MAX_KIBBLE; i++) {
  kib.push({ i, state: FREE, z: 0, psi: 0, r: 0, p: new THREE.Vector3(), v: new THREE.Vector3(), q: new THREE.Quaternion(),
             spin: new THREE.Vector3(), from: new THREE.Vector3(), t: 0, dropZ: 0,
             size: new THREE.Vector3(4.2 + Math.random() * 1.2, 2.6 + Math.random() * 0.8, 4.2 + Math.random() * 1.2) });
  kibbleMesh.setColorAt(i, browns[i % browns.length]);
}
const freeList = [];
for (let i = MAX_KIBBLE - 1; i >= 0; i--) freeList.push(i);
function take() { return freeList.length ? kib[freeList.pop()] : null; }
function release(k) { if (k.state !== FREE) { k.state = FREE; freeList.push(k.i); } }
const randomQuat = (q) => q.setFromEuler(new THREE.Euler(Math.random() * 6.3, Math.random() * 6.3, Math.random() * 6.3));

// auger geometry: where the flight is, for the angle theta the 3D auger has turned
let theta = 0;
const wrap = (x, m) => ((x % m) + m) % m;
function flightZ(psi) { return FLIGHT_START + PITCH * (psi + theta) / (2 * Math.PI); }
function slotOK(z, psi) {
  const rel = wrap(z - flightZ(psi), PITCH);
  return rel > FLIGHT_T + 4 && rel < PITCH - 4.5;
}
function augerPos(k, out) {
  return out.copy(O).addScaledVector(A, k.z)
    .addScaledVector(XL, k.r * Math.cos(k.psi)).addScaledVector(U, k.r * Math.sin(k.psi));
}
const tmp = new THREE.Vector3(), tmp2 = new THREE.Vector3();
function placeInAuger(z0, z1, tries = 30) {
  for (let n = 0; n < tries; n++) {
    const z = z0 + Math.random() * (z1 - z0);
    const psi = -Math.PI / 2 + (Math.random() * 2 - 1) * 1.15;
    const r = R_CORE + 5 + Math.random() * (R_BORE - R_CORE - 10);
    if (!slotOK(z, psi)) continue;
    const probe = { z, psi, r };
    augerPos(probe, tmp);
    let clear = true;
    for (const k of kib) {
      if ((k.state === AUGER || k.state === SETTLE) && Math.abs(k.z - z) < 9) {
        if (augerPos(k, tmp2).distanceToSquared(tmp) < 52) { clear = false; break; }
      }
    }
    if (clear) return probe;
  }
  return null;
}

// hopper: a pile of kibble, taken from the top as the auger pulls it in
function hopperPoint(y) {
  const f = (y - HOP.y0) / (HOP.y1 - HOP.y0);
  const w = HOP.w0 + (HOP.w1 - HOP.w0) * f, l = HOP.l0 + (HOP.l1 - HOP.l0) * f;
  const x = (Math.random() - 0.5) * (w - 10), z = HOP.zc + (Math.random() - 0.5) * (l - 10);
  return at(z, y, x);
}
const HOPPER_FULL = 560;
let hopperList = [];
function refillHopper() {
  for (const k of hopperList) release(k);
  hopperList = [];
  for (let i = 0; i < HOPPER_FULL; i++) {
    const k = take();
    if (!k) break;
    k.state = HOPPER;
    // fill upwards: more pieces fit higher up where the hopper is wider
    const y = 22 + Math.pow(i / HOPPER_FULL, 0.62) * 62 + Math.random() * 4;
    k.p.copy(hopperPoint(y));
    k.hy = y;
    randomQuat(k.q);
    hopperList.push(k);
  }
  hopperList.sort((a, b) => a.hy - b.hy);   // the last ones are on top
}
function fillAuger() {
  for (const k of kib) if (k.state === AUGER || k.state === SETTLE) release(k);
  const count = Math.round(KIBBLE_PER_TURN * (OUTLET[0] - FLIGHT_START) / PITCH);
  for (let i = 0; i < count; i++) {
    const s = placeInAuger(FLIGHT_START + 2, OUTLET[0] + 6);
    const k = s && take();
    if (!k) continue;
    Object.assign(k, s);
    k.state = AUGER;
    k.dropZ = OUTLET[0] + 8 + Math.random() * (OUTLET[1] - OUTLET[0] - 16);
    randomQuat(k.q);
  }
}

// bowl: a height map so the kibble piles up
const CELL = 8, NC = Math.ceil((BOWL.rt * 2) / CELL);
let heights;
function emptyBowl() {
  for (const k of kib) if (k.state === BOWLED || k.state === FALL) release(k);
  heights = new Float32Array(NC * NC).fill(BOWL.c.y);
  bowlCount = 0;
}
const cellOf = (x, z) => [Math.floor((x - BOWL.c.x + BOWL.rt) / CELL), Math.floor((z - BOWL.c.z + BOWL.rt) / CELL)];
const cellCenter = (i, j) => [BOWL.c.x - BOWL.rt + (i + 0.5) * CELL, BOWL.c.z - BOWL.rt + (j + 0.5) * CELL];
function insideBowl(i, j) {
  if (i < 0 || j < 0 || i >= NC || j >= NC) return false;
  const [x, z] = cellCenter(i, j);
  return Math.hypot(x - BOWL.c.x, z - BOWL.c.z) < BOWL.rb - 5;
}
function heightAt(x, z) {
  const [i, j] = cellOf(x, z);
  return insideBowl(i, j) ? heights[i * NC + j] : BOWL.c.y;
}
let bowlCount = 0;
function land(k) {
  let [i, j] = cellOf(k.p.x + (Math.random() - 0.5) * 22, k.p.z + (Math.random() - 0.5) * 22);
  if (!insideBowl(i, j)) [i, j] = cellOf(BOWL.c.x, BOWL.c.z);
  for (let step = 0; step < 10; step++) {     // roll down the pile
    let best = null, bestH = heights[i * NC + j] - 4.5;
    for (let di = -1; di <= 1; di++) for (let dj = -1; dj <= 1; dj++) {
      if ((di || dj) && insideBowl(i + di, j + dj) && heights[(i + di) * NC + j + dj] < bestH) {
        bestH = heights[(i + di) * NC + j + dj];
        best = [i + di, j + dj];
      }
    }
    if (!best) break;
    [i, j] = best;
  }
  const [x, z] = cellCenter(i, j);
  k.p.set(x + (Math.random() - 0.5) * 5, heights[i * NC + j] + 2.6, z + (Math.random() - 0.5) * 5);
  heights[i * NC + j] += 3.2;
  k.state = BOWLED;
  bowlCount++;
}

refillHopper();
fillAuger();
emptyBowl();

// ------------------------------------------------------------------ motor position from the board
let samples = [];             // {t, pos} as they arrive
let shownPos = 0;             // position the 3D auger shows
let feedStart = null, feedTurns = 0, motorRunning = false;
function addSample(pos, t = performance.now()) {
  const prev = samples.length ? samples[samples.length - 1].pos : null;
  if (prev === null || pos < prev - STEPS_PER_TURN) {
    // first position, or the board restarted (its count went back to 0): start from here without turning
    samples = [];
    shownPos = pos;
  }
  samples.push({ t, pos });
  if (samples.length > 200) samples.splice(0, samples.length - 200);
}
function positionAt(t) {
  if (!samples.length) return shownPos;
  const rt = t - DISPLAY_DELAY_MS;
  let i = samples.length - 1;
  while (i > 0 && samples[i].t > rt) i--;
  const a = samples[i], b = samples[i + 1];
  if (!b || rt <= a.t) return a.pos;                     // before the first sample or after the last: hold
  return a.pos + (b.pos - a.pos) * Math.min(1, (rt - a.t) / (b.t - a.t));
}

// ------------------------------------------------------------------ the panel
const $ = (id) => document.getElementById(id);
function pill(el, cls, text) { el.innerHTML = `<span class="pill ${cls}">${text}</span>`; }
function log(text, cls = '') {
  const d = document.createElement('div');
  const now = new Date();
  d.innerHTML = `<span class="t">${now.toTimeString().slice(0, 8)}</span> <span class="${cls}">${text.replace(/</g, '&lt;')}</span>`;
  $('log').prepend(d);
  while ($('log').children.length > 120) $('log').lastChild.remove();
}
function stage(text) { $('stage').textContent = text; }
function flow(step) {
  const order = ['sense', 'ai', 'feed', 'done'];
  const n = order.indexOf(step);
  for (const d of $('flow').children) {
    const k = order.indexOf(d.dataset.s);
    d.className = k === n ? 'on' : k < n && n >= 0 ? 'done' : '';
  }
}
let online = null;

function handleLine(raw) {
  const line = raw.trim();
  if (!line) return;
  const [kind, ...rest] = line.split(',');
  const val = rest.join(',');
  switch (kind) {
    case 'P': addSample(parseInt(rest[0], 10)); if (feedStart === null) feedStart = parseInt(rest[0], 10); return;
    case 'D': {
      const mm = parseInt(rest[0], 10);
      $('dist').textContent = mm < 0 ? 'no echo' : `${(mm / 10).toFixed(1)} cm`;
      $('distbar').style.width = mm < 0 ? '0%' : `${Math.min(100, mm / 10)}%`;
      $('distbar').style.background = mm >= 0 && mm < 400 ? 'var(--ok)' : 'var(--accent)';
      return;
    }
    case 'MODE': {
      const on = rest[0] === '1';
      if (on !== online) {
        online = on;
        if (on) pill($('mode'), 'blue', 'Online: camera recognition');
        else pill($('mode'), 'warn', 'Offline: sensor only');
        log(on ? 'WiFi and AI server reachable: camera recognition' : 'Offline: the sensor alone starts a feed', on ? '' : '');
      }
      return;
    }
    case 'PRESENT':
      flow('sense');
      stage(online ? 'Animal at the bowl: asking the camera who it is' : 'Animal at the bowl (closer than 40 cm)');
      log('HC-SR04: animal at the bowl');
      return;
    case 'PHOTO':
      flow('ai');
      $('ai').textContent = 'asking the AI server...';
      stage('ESP32-CAM photo sent to the AI server');
      log('Photo sent to the AI server');
      return;
    case 'AI': {
      const [dog, pct, action] = rest;
      $('ai').textContent = dog === 'error' ? 'no answer' : `${dog} ${pct} %: ${action}`;
      log(`AI answer: ${dog}, ${pct} %, ${action}`);
      return;
    }
    case 'FEED': {
      feedTurns = parseInt(rest[0], 10);
      feedStart = null;
      motorRunning = true;
      if (hopperList.length < HOPPER_FULL * 0.35) { refillHopper(); log('Hopper refilled for the demo'); }
      bowlAtFeedStart = bowlCount;
      flow('feed');
      pill($('motor'), 'ok', 'turning');
      stage(`Feeding ${feedTurns} turns: ${rest.slice(1).join(',')}`);
      log(`Motor starts: ${feedTurns} turns (${rest.slice(1).join(',')})`);
      return;
    }
    case 'STOP':
      addSample(parseInt(rest[0], 10));
      motorRunning = false;
      setTimeout(() => {
        pill($('motor'), 'idle', 'stopped');
        flow('done');
        stage(`Done: about ${Math.round((bowlCount - bowlAtFeedStart) * G_PER_KIBBLE)} g served`);
      }, DISPLAY_DELAY_MS + 50);
      log('Motor stopped');
      return;
    case 'NOFEED':
      flow('');
      stage(`No food: ${val}`);
      log(`No food: ${val}`);
      return;
    case 'INFO':
      if (val.includes('ready') && val.includes('demo')) { samples = []; feedStart = null; }
      log(val);
      return;
    default:
      log(line);
  }
}
let bowlAtFeedStart = 0;

// ------------------------------------------------------------------ USB serial (Chrome and Edge)
let port = null, writer = null, simRunning = false;
async function openPort(p) {
  try {
    await p.open({ baudRate: 115200 });
  } catch (e) {
    log(`Could not open the port: ${e.message}. Close the CubeIDE serial console and try again.`, 'bad');
    return;
  }
  port = p;
  pill($('board'), 'ok', 'connected');
  $('feednow').disabled = false;
  $('connect').textContent = 'Disconnect';
  stage('Board connected: waiting for an animal');
  log('Board connected over USB');
  readLoop();
}
async function readLoop() {
  const decoder = new TextDecoderStream();
  const done = port.readable.pipeTo(decoder.writable).catch(() => {});
  const reader = decoder.readable.getReader();
  let buffer = '';
  try {
    while (true) {
      const { value, done: end } = await reader.read();
      if (end) break;
      buffer += value;
      let n;
      while ((n = buffer.indexOf('\n')) >= 0) {
        handleLine(buffer.slice(0, n));
        buffer = buffer.slice(n + 1);
      }
    }
  } catch (e) {
    log(`USB read stopped: ${e.message}`, 'bad');
  }
  reader.releaseLock();
  await done;
  boardGone();
}
function boardGone() {
  if (!port) return;
  port = null;
  pill($('board'), 'bad', 'not connected');
  $('feednow').disabled = true;
  $('connect').textContent = 'Connect board';
  stage('Board disconnected');
}
$('connect').onclick = async () => {
  if (!('serial' in navigator)) { $('warn').style.display = 'block'; return; }
  if (port) { try { await port.close(); } catch (e) { /* already closed */ } boardGone(); return; }
  try {
    const p = await navigator.serial.requestPort({ filters: [{ usbVendorId: 0x0483 }] });   // ST-LINK
    await openPort(p);
  } catch (e) {
    if (e.name !== 'NotFoundError') log(e.message, 'bad');
  }
};
$('feednow').onclick = async () => {
  if (!port || !port.writable) return;
  const w = port.writable.getWriter();
  await w.write(new TextEncoder().encode('FEED\n'));
  w.releaseLock();
  log('FEED sent to the board');
};
if ('serial' in navigator) {
  navigator.serial.addEventListener('disconnect', () => boardGone());
  const known = await navigator.serial.getPorts();
  if (known.length === 1) openPort(known[0]);
} else {
  $('warn').style.display = 'block';
}

// ------------------------------------------------------------------ simulation (no board needed)
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let simOnline = true, simPos = 0;
$('simulate').onclick = async () => {
  if (simRunning) return;
  if (port) { log('Disconnect the board to use the simulation', 'bad'); return; }
  simRunning = true;
  $('simulate').disabled = true;
  const on = simOnline;
  simOnline = !simOnline;
  log(`Simulation, ${on ? 'online' : 'offline'} (no board)`);
  handleLine(`MODE,${on ? 1 : 0}`);
  for (let mm = 900; mm >= 260; mm -= 40) { handleLine(`D,${mm}`); await sleep(100); }
  handleLine('PRESENT');
  if (on) {
    handleLine('PHOTO');
    await sleep(1300);
    handleLine('AI,dog_biscuit,87,serve');
  }
  handleLine(`FEED,10,${on ? "camera: this meal's dog" : 'offline: the sensor alone'}`);
  handleLine(`P,${simPos}`);
  const t0 = performance.now(), steps = 10 * STEPS_PER_TURN, start = simPos;
  while (simPos < start + steps) {
    await sleep(80);
    simPos = Math.min(start + steps, start + Math.round((performance.now() - t0) * 0.8));   // 800 steps per second
    handleLine(`P,${simPos}`);
    if ((simPos - start) % 3200 < 70) handleLine(`D,${250 + Math.round(Math.random() * 40)}`);
  }
  handleLine(`STOP,${simPos}`);
  await sleep(1500);
  for (let mm = 300; mm <= 1000; mm += 70) { handleLine(`D,${mm}`); await sleep(100); }
  simRunning = false;
  $('simulate').disabled = false;
};

$('refill').onclick = () => { refillHopper(); fillAuger(); log('Hopper refilled'); };
$('empty').onclick = () => { emptyBowl(); log('Bowl emptied'); };
$('xray').onclick = () => setXray(!xray);

// ------------------------------------------------------------------ camera views
const views = {
  whole: { pos: [-40, 360, 640], target: [-110, 120, 0] },
  auger: { pos: [-150, 240, 330], target: [-120, 150, 0] },
  outlet: { pos: [70, 340, 250], target: [0, 70, 0] },
  top: { pos: [-190, 560, 170], target: [-190, 190, 0] },
};
let fly = null;
function goTo(name) {
  const v = views[name];
  fly = { t: 0, p0: camera.position.clone(), t0: controls.target.clone(), p1: v3(v.pos), t1: v3(v.target) };
}
for (const b of document.querySelectorAll('[data-view]')) b.onclick = () => goTo(b.dataset.view);
const startView = views[new URLSearchParams(location.search).get('view')] || views.whole;   // ?view=outlet and so on
camera.position.copy(v3(startView.pos));
controls.target.copy(v3(startView.target));

// ------------------------------------------------------------------ animation loop
const m4 = new THREE.Matrix4(), dq = new THREE.Quaternion(), e3 = new THREE.Euler();
let last = performance.now();
function frame(now, manual = false) {
  const dt = Math.min(0.05, (now - last) / 1000);
  last = now;

  // 1. the auger angle comes from the real motor position
  const pos = positionAt(now);
  const dPos = pos - shownPos;
  shownPos = pos;
  const dTheta = (dPos / STEPS_PER_TURN) * 2 * Math.PI;
  theta += dTheta;
  augerPivot.quaternion.setFromAxisAngle(A, -theta);   // this turning direction screws the kibble to the outlet
  const dz = (dTheta / (2 * Math.PI)) * PITCH;

  // 2. kibble in the tube moves exactly with the flight
  if (dz !== 0) {
    for (const k of kib) {
      if (k.state !== AUGER && k.state !== SETTLE) continue;
      k.z = Math.max(FLIGHT_START + 2, k.z + dz);
      k.q.multiply(dq.setFromEuler(e3.set(dz * 0.02, dz * 0.03, 0)));
      if (k.z > k.dropZ) {                                // over the outlet: it falls
        k.z = Math.min(k.z, OUTLET[1] - 4);               // even after a lag spike it falls from the outlet
        augerPos(k, k.p);
        k.v.copy(A).multiplyScalar(Math.max(-15, Math.min(15, dz / Math.max(dt, 0.016))));   // the slow push of the flight
        k.v.y = -60;
        k.spin.set(Math.random() * 8 - 4, Math.random() * 8 - 4, Math.random() * 8 - 4);
        k.state = FALL;
      }
    }
    // 3. the hopper refills the empty space at the back of the inlet
    if (dz > 0) {
      let count = 0;
      for (const k of kib) if ((k.state === AUGER || k.state === SETTLE) && k.z < INLET[1]) count++;
      const target = KIBBLE_PER_TURN * (INLET[1] - FLIGHT_START) / PITCH;
      for (let n = 0; n < 4 && count < target && hopperList.length; n++, count++) {
        const s = placeInAuger(FLIGHT_START + 2, FLIGHT_START + 2 + PITCH);
        if (!s) break;
        const k = hopperList.pop();
        k.from.copy(k.p);
        Object.assign(k, s);
        k.state = SETTLE;
        k.t = 0;
        k.dropZ = OUTLET[0] + 8 + Math.random() * (OUTLET[1] - OUTLET[0] - 16);
      }
    }
  }

  // 4. pieces coming down from the hopper, and pieces falling into the bowl
  for (const k of kib) {
    if (k.state === SETTLE) {
      k.t += dt / 0.35;
      augerPos(k, tmp);
      if (k.t >= 1) { k.state = AUGER; k.p.copy(tmp); }
      else k.p.lerpVectors(k.from, tmp, k.t * k.t);
    } else if (k.state === AUGER) {
      augerPos(k, k.p);
    } else if (k.state === FALL) {
      k.v.y -= GRAVITY * dt;
      k.v.x *= 0.98; k.v.z *= 0.98;
      k.p.addScaledVector(k.v, dt);
      k.q.multiply(dq.setFromEuler(e3.set(k.spin.x * dt, k.spin.y * dt, k.spin.z * dt)));
      if (k.p.y <= heightAt(k.p.x, k.p.z) + 2.6) land(k);
    }
  }

  // 5. draw every piece
  let n = 0;
  for (const k of kib) {
    if (k.state === FREE) continue;
    m4.compose(k.p, k.q, k.size);
    kibbleMesh.setMatrixAt(n, m4);
    kibbleMesh.setColorAt(n, browns[k.i % browns.length]);
    n++;
  }
  kibbleMesh.count = n;
  kibbleMesh.instanceMatrix.needsUpdate = true;
  if (kibbleMesh.instanceColor) kibbleMesh.instanceColor.needsUpdate = true;

  if (DEBUG) {
    const c = [0, 0, 0, 0, 0, 0];
    let maxX = -1e9;
    for (const k of kib) { c[k.state]++; if (k.state === FALL || k.state === BOWLED) maxX = Math.max(maxX, k.p.x); }
    $('stage').textContent = `hopper ${c[0]} settle ${c[1]} auger ${c[2]} fall ${c[3]} bowl ${c[4]} free ${c[5]} maxX ${maxX.toFixed(0)} dt ${dt.toFixed(3)} dz ${dz.toFixed(2)}`;
  }

  // 6. panel numbers follow what the 3D shows
  const turnsDone = feedStart === null ? 0 : Math.max(0, (shownPos - feedStart) / STEPS_PER_TURN);
  $('turns').innerHTML = `${turnsDone.toFixed(2)} <small>/ ${feedTurns}</small>`;
  $('turnbar').style.width = feedTurns ? `${Math.min(100, (turnsDone / feedTurns) * 100)}%` : '0%';
  $('grams').innerHTML = `${Math.round(bowlCount * G_PER_KIBBLE)} <small>g in the bowl</small>`;
  $('steps').textContent = `${Math.round(shownPos).toLocaleString('en-US')} steps`;

  if (fly) {
    fly.t = Math.min(1, fly.t + dt / 0.9);
    const s = fly.t * fly.t * (3 - 2 * fly.t);
    camera.position.lerpVectors(fly.p0, fly.p1, s);
    controls.target.lerpVectors(fly.t0, fly.t1, s);
    if (fly.t >= 1) fly = null;
  }
  if (manual) return;
  controls.update();
  renderer.render(scene, camera);
  requestAnimationFrame(frame);
}

// ?bench=10 runs a 10 turn feed frame by frame at a fixed 60 frames per second, without timers,
// then draws the result: a check of the animation alone, independent of the computer's speed.
const bench = new URLSearchParams(location.search).get('bench');
if (bench) {
  const turns = Number(bench) || 10, steps = turns * STEPS_PER_TURN;
  for (const l of ['MODE,1', 'D,283', 'PRESENT', 'PHOTO', 'AI,dog_biscuit,87,serve']) handleLine(l);
  handleLine("FEED,10,camera: this meal's dog");   // the bench stops after `turns` of the 10 turns
  feedStart = 0;
  last = 0;
  const end = (steps / 800) * 1000 + 3000;
  let nextSample = 0;
  for (let t = 0; t <= end; t += 1000 / 60) {
    if (t >= nextSample) { addSample(Math.min(steps, Math.round(nextSample * 0.8)), nextSample); nextSample += 80; }
    frame(t, true);
  }
  motorRunning = false;
  samples = [{ t: 0, pos: shownPos }];   // the bench used its own clock: hold the end position from now on
  requestAnimationFrame(frame);
  console.log('BENCH', JSON.stringify({ bowl: bowlCount, grams: Math.round(bowlCount * G_PER_KIBBLE), hopper: hopperList.length }));
} else {
  requestAnimationFrame(frame);
}

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});
log('3D model loaded: auger 300 mm, pitch 40 mm, 3200 steps per turn');

// ?autosim in the address runs the simulation once on load (rehearsal without the board)
if (new URLSearchParams(location.search).has('autosim')) $('simulate').click();
