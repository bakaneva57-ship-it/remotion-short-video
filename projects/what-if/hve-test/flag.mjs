// Тест Higgsfield Video Engineer: войлочно-бумажная трибуна с флагом цвета Claude, 2 с, 9:16; рендер локально на GPU.
// Запуск: node projects/what-if/hve-test/flag.mjs <out_dir> [frames=48] [spp=48] [maxSeconds=12] [width=540]
import { PathTracer } from '../../../engine/video-engineer/skills/code-based-films/engine/src/host.mjs';
import { Scene } from '../../../engine/video-engineer/skills/code-based-films/engine/src/scene.mjs';
import * as G from '../../../engine/video-engineer/skills/code-based-films/engine/src/geom.mjs';
import fs from 'node:fs';

const [out = 'out', N = '48', SPP = '48', MAXS = '12', WIDTH = '540'] = process.argv.slice(2);
const FRAMES = +N, W = +WIDTH, H = Math.round((W * 16) / 9 / 2) * 2, FPS = 24;
fs.mkdirSync(out, { recursive: true });

// Флаг: сетка, волна бежит от древка (x=0) к краю; нормали считаем по треугольникам.
function flagMesh(t, w = 0.9, h = 0.58, nx = 36, ny = 18) {
  const pos = [], uv = [], idx = [];
  for (let j = 0; j <= ny; j++)
    for (let i = 0; i <= nx; i++) {
      const u = i / nx, v = j / ny, x = u * w;
      const amp = 0.09 * u; // у древка неподвижен
      const z = amp * Math.sin(7 * u - 2 * Math.PI * 1.6 * t) + 0.02 * u * Math.sin(5 * v + 3 * t);
      const y = -v * h - 0.05 * u * u; // край чуть провисает
      pos.push(x, y, z); uv.push(u * 2, v * 2);
    }
  for (let j = 0; j < ny; j++)
    for (let i = 0; i < nx; i++) {
      const a = j * (nx + 1) + i, b = a + 1, c = a + nx + 1, d = c + 1;
      idx.push(a, c, b, b, c, d);
    }
  const nrm = new Array(pos.length).fill(0);
  for (let k = 0; k < idx.length; k += 3) {
    const [a, b, c] = [idx[k] * 3, idx[k + 1] * 3, idx[k + 2] * 3];
    const e1 = [pos[b] - pos[a], pos[b + 1] - pos[a + 1], pos[b + 2] - pos[a + 2]];
    const e2 = [pos[c] - pos[a], pos[c + 1] - pos[a + 1], pos[c + 2] - pos[a + 2]];
    const n = [e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]];
    for (const p of [a, b, c]) for (let q = 0; q < 3; q++) nrm[p + q] += n[q];
  }
  for (let p = 0; p < nrm.length; p += 3) {
    const l = Math.hypot(nrm[p], nrm[p + 1], nrm[p + 2]) || 1;
    nrm[p] /= l; nrm[p + 1] /= l; nrm[p + 2] /= l;
  }
  return { positions: new Float32Array(pos), normals: new Float32Array(nrm), uvs: new Float32Array(uv), indices: new Uint32Array(idx) };
}

function scene(f) {
  const t = f / FPS, k = f / Math.max(1, FRAMES - 1);
  const s = new Scene({ width: W, height: H, spp: +SPP, maxBounces: 6, post: { tonemap: 'agx', exposure: -0.3 } });
  const felt = (c, sheen = [0.35, 0.3, 0.25]) => s.material({ baseColor: c, roughness: 0.95, sheenColor: sheen, sheenRoughness: 0.4, bump: 0.45, bumpScale: 140 });
  const paper = (c, tr = 0.35) => s.material({ baseColor: c, roughness: 0.85, diffuseTransmission: tr, bump: 0.05, bumpScale: 60 });
  const card = s.material({ baseColor: [0.55, 0.38, 0.22], roughness: 0.9, bump: 0.25, bumpScale: 40 });
  const wood = s.material({ baseColor: [0.45, 0.3, 0.17], roughness: 0.6, clearcoat: 0.2 });

  // фон — бумажное небо, пол — картон
  s.instance(s.mesh(G.box([10, 9, 0.02]), { materials: [paper([0.35, 0.62, 0.78], 0.1)] }), { position: [0, 3.5, -1.6] });
  s.instance(s.mesh(G.box([10, 0.04, 9]), { materials: [card] }), { position: [0, -0.02, 0] });
  // картонные холмы (сплюснутые цилиндры слоями)
  [[-1.4, 0.0, -1.2, 1.1, [0.42, 0.62, 0.38]], [1.3, 0.0, -1.1, 1.0, [0.5, 0.7, 0.42]], [0.1, 0.0, -1.35, 1.4, [0.36, 0.55, 0.34]]].forEach(([x, y, z, r, c]) =>
    s.instance(s.mesh(G.cylinder(r, 0.06, { segments: 64 }), { materials: [paper(c, 0.15)] }), { position: [x, y + r * 0.35, z], rotation: [90, 0, 0] }));
  // бумажное солнце на нитке
  s.instance(s.mesh(G.cylinder(0.28, 0.015, { segments: 48 }), { materials: [s.material({ baseColor: [0.98, 0.78, 0.3], roughness: 0.8, emission: [1, 0.75, 0.35], emissionStrength: 0.6 })] }),
    { position: [1.05, 2.05 + 0.02 * Math.sin(t * 2), -1.3], rotation: [90, 0, 0] });
  s.instance(s.mesh(G.cylinder(0.004, 1.2), { materials: [felt([0.9, 0.9, 0.85])] }), { position: [1.05, 2.9, -1.3] });
  // трибуна (войлок) и древко
  s.instance(s.mesh(G.box([0.9, 0.55, 0.5]), { materials: [felt([0.93, 0.88, 0.8])] }), { position: [0, 0.275, 0] });
  s.instance(s.mesh(G.box([1.0, 0.06, 0.6]), { materials: [felt([0.85, 0.47, 0.3])] }), { position: [0, 0.58, 0] });
  s.instance(s.mesh(G.cylinder(0.018, 1.7), { materials: [wood] }), { position: [-0.32, 1.4, 0.05] });
  s.instance(s.mesh(G.sphere(0.035, { segments: 24, rings: 12 }), { materials: [s.material({ baseColor: [0.85, 0.7, 0.3], metallic: 1, roughness: 0.3 })] }), { position: [-0.32, 2.27, 0.05] });
  // флаг цвета Claude (терракота), войлок
  s.instance(s.mesh(flagMesh(t), { materials: [felt([0.8, 0.3, 0.15], [0.7, 0.35, 0.2])] }), { position: [-0.3, 2.2, 0.05] });
  // два безликих войлочных жителя
  [[-0.95, 0.4, [0.36, 0.5, 0.75]], [0.9, 0.55, [0.9, 0.75, 0.35]]].forEach(([x, z, c]) => {
    s.instance(s.mesh(G.cylinder(0.11, 0.32, { radiusTop: 0.08 }), { materials: [felt(c)] }), { position: [x, 0.16, z] });
    s.instance(s.mesh(G.sphere(0.09, { segments: 32, rings: 16 }), { materials: [felt([0.95, 0.85, 0.75])] }), { position: [x, 0.42 + 0.015 * Math.sin(t * 6 + x), z] });
  });

  s.light({ type: 'rect', position: [2.2, 3.4, 2.4], target: [0, 0.8, 0], size: [1.6, 1.2], intensity: 45, spread: 60 });
  s.light({ type: 'rect', position: [-2.6, 2.0, 1.0], target: [0, 1, 0], size: [1, 1], intensity: 3 });
  s.env({ type: 'color', color: [0.18, 0.22, 0.3] });
  // медленный наезд снизу, малая глубина резкости — «миниатюра»
  const cz = 2.9 - 0.45 * k, cy = 1.0 + 0.12 * k;
  s.camera({ position: [0.35, cy, cz], target: [0, 1.2, 0], focalLength: 45, fstop: 2.4, focusTarget: [0, 1.6, 0.05] });
  return s;
}

const pt = await PathTracer.launch();
const frames = [...Array(FRAMES).keys()];
const t0 = Date.now();
await pt.renderSequence(frames, scene, (i) => `${out}/f_${String(i).padStart(4, '0')}.png`, { maxSeconds: +MAXS });
await pt.close();
console.log(`всего ${((Date.now() - t0) / 1000).toFixed(0)} с на ${FRAMES} кадров ${W}x${H}`);
