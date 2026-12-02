import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const $ = (id) => document.getElementById(id);
const showError = (msg) => { const e = $('err'); e.textContent += msg + '\n'; e.style.display = 'block'; };
window.addEventListener('error', (e) => showError(e.message));
window.addEventListener('unhandledrejection', (e) => showError(String(e.reason)));

// layer id, name, swatch colour (order = panel order)
const LAYERS = [
  ['roof', '顶板 / 覆土', '#7fa36b'], ['beams', '梁', '#b9b4aa'], ['lights', '灯具', '#fff3c4'],
  ['services', '管线', '#c0392b'], ['ramp', '坡道与挡土墙', '#b5a993'], ['portal', '洞口', '#5f7470'],
  ['tunnel', '洞内坡道', '#d8d8d4'], ['garage', '车库墙柱与地坪', '#3f9a6a'], ['barrier', '道闸设施', '#e0b020'],
  ['markings', '地面标线', '#f2f2f2'], ['signs', '标识标牌', '#2f6fd6'], ['cars', '车辆', '#8c96a0'],
  ['canopy', '钢廊架', '#eeeeee'], ['green', '绿化', '#3d6b2a'], ['buildings', '周边建筑', '#c9b896'],
  ['ground', '室外地面', '#9a9a96'],
];
const LAYER_NAME = Object.fromEntries(LAYERS.map(([id, n]) => [id, n]));
const SECTION_HIDE = ['roof', 'beams', 'lights', 'services', 'buildings'];

const MAT_NAME = {
  M_Stone: '石材饰面板', M_Coping: '石材压顶', M_ConcreteOut: '水泥地坪', M_ConcreteIn: '水泥地坪',
  M_Plaster: '白色涂料', M_Ceiling: '白色涂料', M_Epoxy: '绿色环氧地坪', M_Paving: '石材铺装',
  M_Facade: '外墙面砖 / 玻璃窗', M_Hazard: '黄黑警示漆', M_Boom: '红白反光涂装', M_Yellow: '黄色标线漆',
  M_Whiteline: '白色标线漆', M_Bluewalk: '蓝色防滑涂层', M_Leaves: '植物', M_Bark: '树干', M_Soil: '覆土绿地',
  M_SteelWhite: '白色钢构', M_SteelDark: '深灰钢构', M_SignBand: '灰绿色金属板', M_SignWhite: '白色标牌',
  M_SignRed: '红色标牌', M_SignBlue: '蓝色标牌', M_SignOrange: '橙色标牌', M_SignBlack: '黑色字',
  M_Grate: '镀锌钢格栅', M_Slot: '沟槽', M_PipeRed: '红色钢管', M_PipeGray: '镀锌钢管', M_Tube: 'LED 灯管',
  M_Mirror: '镜面', M_Machine: '设备外壳', M_Screen: '显示屏', M_Cabinet: '设备箱', M_CarBlack: '黑色车漆',
  M_CarWhite: '白色车漆', M_CarSilver: '银色车漆', M_CarGlass: '车窗玻璃', M_Tire: '轮胎', M_Rim: '轮毂',
  M_TailLight: '尾灯', M_HeadLight: '前灯', M_Door: '钢质门', M_ExitSign: '应急指示灯', M_PaintYellow: '黄色橡胶',
  M_PaintBlack: '黑色橡胶',
};

// Blender coordinates (X, Y, Z-up) -> three.js (X, Z, -Y)
const b2t = (x, y, z) => new THREE.Vector3(x, z, -y);
const VIEWS = {
  overview: [b2t(14, -26, 44), b2t(0, 34, -3)],
  top: [b2t(0, 40.98, 92), b2t(0, 41, -4)],
  rampTop: [b2t(-0.8, -3, 1.55), b2t(-0.3, 24, -1.7)],
  portal: [b2t(-0.6, 14.5, -0.08), b2t(0, 30, -1.96)],
  garage: [b2t(1.0, 42.8, -2.92), b2t(0.4, 70, -3.32)],
};

// ------------------------------------------------------------------ renderer / scene
const renderer = new THREE.WebGLRenderer({ antialias: true, logarithmicDepthBuffer: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.5));
renderer.setSize(innerWidth, innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.AgXToneMapping ?? THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;
$('viewport').appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0xd9e1e8);
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.55;
scene.add(new THREE.HemisphereLight(0xffffff, 0x8a8a80, 1.5));
const sun = new THREE.DirectionalLight(0xffffff, 1.6);
sun.position.set(40, 60, 25);
scene.add(sun);

const camera = new THREE.PerspectiveCamera(50, innerWidth / innerHeight, 0.05, 3000);
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.12;
controls.screenSpacePanning = true;
controls.maxDistance = 600;
camera.position.copy(VIEWS.overview[0]);
controls.target.copy(VIEWS.overview[1]);

let needsRender = true;
const requestRender = () => { needsRender = true; };
controls.addEventListener('change', requestRender);
addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
  requestRender();
});

let tween = null;
function flyTo(pos, target, ms = 800) {
  tween = { p0: camera.position.clone(), t0: controls.target.clone(), p1: pos.clone(), t1: target.clone(), start: performance.now(), ms };
  requestRender();
}
function stepTween(now) {
  if (!tween) return;
  let k = Math.min(1, (now - tween.start) / tween.ms);
  k = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
  camera.position.lerpVectors(tween.p0, tween.p1, k);
  controls.target.lerpVectors(tween.t0, tween.t1, k);
  if (k >= 1) tween = null;
  requestRender();
}
(function loop(now) {
  requestAnimationFrame(loop);
  stepTween(now);
  const moved = controls.update();
  if (needsRender || moved) {
    needsRender = false;
    renderer.render(scene, camera);
  }
})(performance.now());

// ------------------------------------------------------------------ model state
let model = null;
const items = [];                 // pickable components
const byLayer = {};               // layer id -> items
const layerOn = Object.fromEntries(LAYERS.map(([id]) => [id, true]));
const selBox = new THREE.Box3Helper(new THREE.Box3(), 0xffc400);
selBox.visible = false;
scene.add(selBox);

const applyVisibility = (it) => { it.obj.visible = layerOn[it.layer] && !it.hidden; };
function setLayer(id, on) {
  layerOn[id] = on;
  (byLayer[id] || []).forEach(applyVisibility);
  const cb = document.querySelector(`input[data-layer="${id}"]`);
  if (cb) cb.checked = on;
  refreshItemRows();
  requestRender();
}

// ------------------------------------------------------------------ selection / info
let selected = null;
const highlightMats = new Map();

function clearSelection() {
  for (const [mesh, mat] of highlightMats) { mesh.material.dispose(); mesh.material = mat; }
  highlightMats.clear();
  selBox.visible = false;
  selected = null;
  $('info').classList.add('hidden');
  refreshItemRows();
  requestRender();
}

function select(it) {
  clearSelection();
  if (!it) return;
  selected = it;
  it.obj.traverse((m) => {
    if (!m.isMesh) return;
    highlightMats.set(m, m.material);
    const mm = m.material.clone();
    mm.emissive = new THREE.Color(0x2a6bff);
    mm.emissiveIntensity = 0.6;
    mm.emissiveMap = null;
    m.material = mm;
  });
  selBox.box.setFromObject(it.obj);
  selBox.visible = true;
  showInfo(it);
  refreshItemRows();
  const row = document.querySelector(`.item[data-idx="${it.idx}"]`);
  if (row) row.scrollIntoView({ block: 'nearest' });
  requestRender();
}

const fmt = (v) => (Math.abs(v) < 0.005 ? '0.00' : v.toFixed(2));
function showInfo(it) {
  const b = new THREE.Box3().setFromObject(it.obj);
  const s = b.getSize(new THREE.Vector3());
  const c = b.getCenter(new THREE.Vector3());
  const mats = new Set();
  it.obj.traverse((m) => {
    if (m.isMesh) {
      const orig = highlightMats.get(m) || m.material;
      mats.add(MAT_NAME[orig.name] || orig.name);
    }
  });
  const rows = [
    ['名称', it.label],
    ['图层', LAYER_NAME[it.layer] || it.layer],
    ['构件编号', it.name],
    ['外包尺寸', `${fmt(s.x)} × ${fmt(s.z)} × ${fmt(s.y)} m（X × Y × 高）`],
    ['中心坐标', `X ${fmt(c.x)}  Y ${fmt(-c.z)}`],
    ['标高', `${fmt(b.min.y)} ～ ${fmt(b.max.y)} m`],
    ['材质', [...mats].join('、')],
  ];
  if (it.info) rows.push(['说明', it.info]);
  $('infoTitle').textContent = it.label;
  $('infoTable').innerHTML = rows.map(([k, v], i) =>
    `<tr><td>${k}</td><td class="${i === rows.length - 1 && it.info ? 'desc' : ''}">${escapeHtml(v)}</td></tr>`).join('');
  $('btnHide').textContent = it.hidden ? '显示此构件' : '隐藏此构件';
  $('info').classList.remove('hidden');
}
const escapeHtml = (s) => String(s).replace(/[&<>"]/g, (ch) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[ch]));

function focusItem(it) {
  const b = new THREE.Box3().setFromObject(it.obj);
  const c = b.getCenter(new THREE.Vector3());
  const r = Math.max(b.getSize(new THREE.Vector3()).length() / 2, 0.6);
  const dir = camera.position.clone().sub(controls.target).normalize();
  if (dir.y < 0.25) dir.y = 0.25;
  dir.normalize();
  const dist = Math.min(Math.max((r / Math.sin(THREE.MathUtils.degToRad(camera.fov / 2))) * 1.15, 3), 400);
  flyTo(c.clone().add(dir.multiplyScalar(dist)), c);
}

// ------------------------------------------------------------------ picking
const raycaster = new THREE.Raycaster();
const ndc = new THREE.Vector2();
const visibleChain = (o) => { for (; o; o = o.parent) if (!o.visible) return false; return true; };
function pickAt(x, y) {
  if (!model) return null;
  const r = renderer.domElement.getBoundingClientRect();
  ndc.set(((x - r.left) / r.width) * 2 - 1, -((y - r.top) / r.height) * 2 + 1);
  raycaster.setFromCamera(ndc, camera);
  for (const h of raycaster.intersectObject(model, true)) {
    if (!visibleChain(h.object)) continue;
    let o = h.object;
    while (o && !o.userData.item) o = o.parent;
    if (!o) continue;
    if (xray && o.userData.item.layer === 'roof') continue;
    return o.userData.item;
  }
  return null;
}

const canvas = renderer.domElement;
let down = null;
canvas.addEventListener('pointerdown', (e) => { down = { x: e.clientX, y: e.clientY }; tween = null; });
canvas.addEventListener('pointerup', (e) => {
  if (down && Math.hypot(e.clientX - down.x, e.clientY - down.y) < 5 && e.button === 0) select(pickAt(e.clientX, e.clientY));
  down = null;
});
canvas.addEventListener('dblclick', (e) => { const it = pickAt(e.clientX, e.clientY); if (it) { select(it); focusItem(it); } });
let hoverTimer = 0;
canvas.addEventListener('pointermove', (e) => {
  const tip = $('tooltip');
  if (e.buttons) { tip.style.display = 'none'; return; }
  const now = performance.now();
  if (now - hoverTimer < 90) return;
  hoverTimer = now;
  const it = pickAt(e.clientX, e.clientY);
  canvas.style.cursor = it ? 'pointer' : '';
  if (!it) { tip.style.display = 'none'; return; }
  tip.textContent = `${it.label} · ${LAYER_NAME[it.layer] || it.layer}`;
  tip.style.left = e.clientX + 14 + 'px';
  tip.style.top = e.clientY + 12 + 'px';
  tip.style.display = 'block';
});
canvas.addEventListener('pointerleave', () => { $('tooltip').style.display = 'none'; });

// ------------------------------------------------------------------ x-ray roof
let xray = false;
const xrayMats = new Map();
function setXray(on) {
  if (selected && selected.layer === 'roof') clearSelection();
  xray = on;
  $('btnXray').classList.toggle('active', on);
  for (const it of byLayer.roof || []) {
    it.obj.traverse((m) => {
      if (!m.isMesh) return;
      if (on) {
        xrayMats.set(m, m.material);
        const mm = m.material.clone();
        mm.transparent = true;
        mm.opacity = 0.18;
        mm.depthWrite = false;
        m.material = mm;
        m.renderOrder = 10;
      } else if (xrayMats.has(m)) {
        m.material.dispose();
        m.material = xrayMats.get(m);
        m.renderOrder = 0;
      }
    });
  }
  if (!on) xrayMats.clear();
  requestRender();
}

// ------------------------------------------------------------------ layer panel
function buildLayerPanel() {
  const list = $('layerList');
  list.innerHTML = '';
  for (const [id, name, colour] of LAYERS) {
    const its = byLayer[id];
    if (!its || !its.length) continue;
    const row = document.createElement('div');
    row.className = 'layer-row';
    row.innerHTML = `<button class="exp" title="展开构件列表">▸</button>
      <label><input type="checkbox" data-layer="${id}" checked><span class="swatch" style="background:${colour}"></span>${name}</label>
      <span class="count">${its.length}</span>`;
    const box = document.createElement('div');
    box.className = 'items hidden';
    box.dataset.layer = id;
    its.slice().sort((a, b) => a.label.localeCompare(b.label, 'zh') || a.name.localeCompare(b.name)).forEach((it) => {
      const d = document.createElement('div');
      d.className = 'item';
      d.dataset.idx = it.idx;
      d.innerHTML = `<span>${escapeHtml(it.label)}</span><span class="id">${escapeHtml(it.name)}</span>`;
      d.addEventListener('click', () => {
        if (!layerOn[it.layer]) setLayer(it.layer, true);
        if (it.hidden) { it.hidden = false; applyVisibility(it); }
        select(it);
        focusItem(it);
      });
      box.appendChild(d);
    });
    row.querySelector('input').addEventListener('change', (e) => setLayer(id, e.target.checked));
    row.querySelector('.exp').addEventListener('click', (e) => {
      box.classList.toggle('hidden');
      e.target.textContent = box.classList.contains('hidden') ? '▸' : '▾';
    });
    list.appendChild(row);
    list.appendChild(box);
  }
}
function refreshItemRows() {
  document.querySelectorAll('.item').forEach((d) => {
    const it = items[+d.dataset.idx];
    d.classList.toggle('sel', it === selected);
    d.classList.toggle('off', !layerOn[it.layer] || it.hidden);
  });
}
$('search').addEventListener('input', (e) => {
  const q = e.target.value.trim().toLowerCase();
  document.querySelectorAll('.items').forEach((box) => {
    let any = false;
    box.querySelectorAll('.item').forEach((d) => {
      const it = items[+d.dataset.idx];
      const hit = !q || it.label.toLowerCase().includes(q) || it.name.toLowerCase().includes(q) ||
        (LAYER_NAME[it.layer] || '').includes(q);
      d.style.display = hit ? '' : 'none';
      any = any || hit;
    });
    box.classList.toggle('hidden', !q || !any);
    box.previousElementSibling.style.display = !q || any ? '' : 'none';
    box.previousElementSibling.querySelector('.exp').textContent = q && any ? '▾' : '▸';
  });
});

// ------------------------------------------------------------------ toolbar
const setActiveView = (v) => document.querySelectorAll('#views button').forEach((b) => b.classList.toggle('active', b.dataset.view === v));
document.querySelectorAll('#views button').forEach((b) => b.addEventListener('click', () => {
  flyTo(...VIEWS[b.dataset.view]);
  setActiveView(b.dataset.view);
}));
let sectionOn = false;
function setSection(on) {
  sectionOn = on;
  $('btnSection').classList.toggle('active', on);
  SECTION_HIDE.forEach((id) => setLayer(id, !on));
  flyTo(...VIEWS[on ? 'top' : 'overview']);
  setActiveView(on ? 'top' : 'overview');
}
$('btnSection').addEventListener('click', () => setSection(!sectionOn));
$('btnXray').addEventListener('click', () => setXray(!xray));
$('btnReset').addEventListener('click', () => {
  items.forEach((it) => { it.hidden = false; });
  LAYERS.forEach(([id]) => setLayer(id, true));
  sectionOn = false;
  $('btnSection').classList.remove('active');
  if (xray) setXray(false);
});
$('infoClose').addEventListener('click', clearSelection);
$('btnFocus').addEventListener('click', () => selected && focusItem(selected));
$('btnHide').addEventListener('click', () => {
  if (!selected) return;
  const it = selected;
  it.hidden = !it.hidden;
  applyVisibility(it);
  if (it.hidden) clearSelection(); else showInfo(it);
  refreshItemRows();
  requestRender();
});
$('btnIsolate').addEventListener('click', () => {
  if (!selected) return;
  const keep = selected.layer;
  LAYERS.forEach(([id]) => setLayer(id, id === keep));
});

// ------------------------------------------------------------------ load
new GLTFLoader().load('model/garage_entrance.glb', (gltf) => {
  model = gltf.scene;
  scene.add(model);
  model.traverse((o) => {
    const u = o.userData;
    if (!u.pick) return;
    const it = { idx: items.length, obj: o, layer: u.layer || 'misc', label: u.label || o.name, info: u.info || '', name: o.name, hidden: false };
    items.push(it);
    o.userData.item = it;
    (byLayer[it.layer] ||= []).push(it);
  });
  buildLayerPanel();
  $('stats').textContent = `· ${items.length} 个构件`;
  $('loading').style.display = 'none';
  applyUrlState();
  requestRender();
}, (xhr) => {
  if (!xhr.total) return;
  const p = Math.round((xhr.loaded / xhr.total) * 100);
  $('bar').style.width = p + '%';
  $('pct').textContent = p + '%';
}, (err) => showError('模型加载失败：' + (err.message || err)));

// URL parameters, e.g. ?section=1  ?view=top&hide=roof,beams  ?select=Column_+4_51  ?xray=1
// ?cam=x,y,z,tx,ty,tz  (camera position and target in model coordinates, Z up)
function applyUrlState() {
  const q = new URLSearchParams(location.search);
  (q.get('hide') || '').split(',').filter(Boolean).forEach((id) => setLayer(id, false));
  if (q.get('xray') === '1') setXray(true);
  if (q.get('section') === '1') setSection(true);
  const v = q.get('view');
  const cam = (q.get('cam') || '').split(',').map(Number);
  if (cam.length === 6 && cam.every(Number.isFinite)) {
    camera.position.copy(b2t(cam[0], cam[1], cam[2]));
    controls.target.copy(b2t(cam[3], cam[4], cam[5]));
    tween = null;
    setActiveView('');
  } else if (v && VIEWS[v]) {
    camera.position.copy(VIEWS[v][0]);
    controls.target.copy(VIEWS[v][1]);
    setActiveView(v);
  } else if (q.get('section') === '1') {
    camera.position.copy(VIEWS.top[0]);
    controls.target.copy(VIEWS.top[1]);
    tween = null;
  } else {
    setActiveView('overview');
  }
  const sel = q.get('select');
  if (sel) {
    const it = items.find((i) => i.name === sel);
    if (it) select(it);
  }
}
