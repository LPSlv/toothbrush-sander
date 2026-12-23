// node cad/build.mjs [--d 4 --af 3.4 --len 18 ...] writes STLs, the paper template and props.json
import Module from "manifold-3d"; import fs from "node:fs"; import path from "node:path"; import { fileURLToPath } from "node:url";
import { DEFAULTS, check, coneHead, flatPad, stl, template, radius } from "./head.js";
const p = { ...DEFAULTS }, a = process.argv.slice(2); for (let i = 0; i < a.length; i += 2) { const k = a[i].slice(2); if (!(k in p) || isNaN(+a[i + 1])) throw Error("unknown option " + a[i]); p[k] = +a[i + 1]; }
const bad = check(p); if (bad) throw Error(bad);
const M = await Module(); M.setup(); const out = path.dirname(fileURLToPath(import.meta.url)), RHO = 1.24e-3;
export const inertia = man => { // about Z, solid PLA, g mm2
  const m = man.getMesh(), P = i => [0, 1, 2].map(k => m.vertProperties[i * m.numProp + k]); let J = 0;
  for (let t = 0; t < m.numTri; t++) { const [A, B, C] = [0, 1, 2].map(k => P(m.triVerts[3 * t + k]));
    const v = (A[0] * (B[1] * C[2] - B[2] * C[1]) - A[1] * (B[0] * C[2] - B[2] * C[0]) + A[2] * (B[0] * C[1] - B[1] * C[0])) / 6;
    for (const k of [0, 1]) J += v / 10 * (A[k] ** 2 + B[k] ** 2 + C[k] ** 2 + A[k] * B[k] + A[k] * C[k] + B[k] * C[k]); }
  return J * RHO; };
const props = { params: p, r_base: radius(p, p.zb), r_tip: radius(p, p.zt) };
for (const [n, m] of Object.entries({ cone_head: coneHead(M, p), flat_pad: flatPad(M, p) })) {
  if (m.status() !== "NoError" && m.status()?.value) throw Error(n + m.status()); if (m.decompose().length !== 1) throw Error(n + " is not one piece");
  fs.writeFileSync(path.join(out, n + ".stl"), Buffer.from(stl(m))); props[n] = { mass_g: +(m.volume() * RHO).toFixed(2), J_gmm2: +inertia(m).toFixed(1) }; console.log(n, props[n]);
}
// the one file people download: same head, standing on the print bed
fs.writeFileSync(path.join(out, "../docs/sanding_head.stl"), Buffer.from(stl(coneHead(M, p).translate([0, 0, -p.zb])))); fs.writeFileSync(path.join(out, "../docs/paper_template.svg"), template(p));
const sweep = []; for (const zb of [2, 5, 8]) for (const L of [12, 16, 20, 22, 26, 30, 34]) for (const r0 of [10.3]) { const q = { ...p, zb, zt: zb + L, r0 }; if (q.zt < 20 || check(q)) continue; sweep.push({ zb, zt: q.zt, r_mean: radius(q, zb + L / 2), J: +inertia(coneHead(M, q)).toFixed(1) }); }
props.sweep = sweep; fs.writeFileSync(path.join(out, "props.json"), JSON.stringify(props, null, 1)); fs.writeFileSync(path.join(out, "paper_template.svg"), template(p)); console.table(sweep);
