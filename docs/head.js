// All geometry of the sanding head. Used by the page, by cad/build.mjs and through it by the simulation and video.
// Units mm. Shaft axis = Z, z = 0 is the top of the handle.
export const DEFAULTS = {
  d: 4.0, af: 3.4, len: 18,     // shaft diameter, thickness across the flat, exposed length: MEASURE. Defaults are placeholders
  slope: 10, r0: 10.3,          // cone angle, and cone radius if extended down to z = 0 (clears a 19 mm wide handle top)
  zb: 5, zt: 25,                // where the cone starts and ends
};
export const radius = (p, z) => p.r0 - z * Math.tan(p.slope * Math.PI / 180);
const FIT = 0.15, RIB = 0.15;   // bore clearance on diameter; crush ribs then take up the play
const SLOT_W = 1.2, SLOT_D = 2.2;

export function check(p) {
  if (!(p.d >= 2.5 && p.d <= 6.5)) return "Shaft diameter must be between 2.5 and 6.5 mm.";
  if (!(p.af > p.d / 2 && p.af <= p.d)) return "Thickness across the flat must be more than half the diameter, and no more than the diameter.";
  if (!(p.len >= 10 && p.len <= 30)) return "Shaft length must be between 10 and 30 mm.";
  if (radius(p, p.zt) - SLOT_D - (p.d + FIT) / 2 < 0.8) return "The shaft is too thick for this head: the wall would be under 0.8 mm.";
  return null;
}
function socket(M, p, z0) {     // D-shaped hole with three crush ribs and a lead-in, open at z0
  const { Manifold } = M, top = Math.min(p.len + 0.5, p.zt - 2), h = top - z0 + 1, r = (p.d + FIT) / 2;
  const flat = p.af + FIT - p.d / 2 - FIT / 2;
  let b = Manifold.cylinder(h, r, r, 64).intersect(Manifold.cube([20, 20, h]).translate([-10, flat - 20, 0]));
  for (const a of [210, 270, 330]) {
    const q = a * Math.PI / 180, c = r + 0.4 - RIB;
    b = b.subtract(Manifold.cylinder(h, 0.4, 0.4, 16).translate([c * Math.cos(q), c * Math.sin(q), 0]));
  }
  return b.translate([0, 0, z0 - 1]).add(Manifold.cylinder(1.01, r + 0.7, r - 0.05, 64).translate([0, 0, z0 - 0.01]));
}
export function coneHead(M, p) {
  const { Manifold, CrossSection } = M, R = z => radius(p, z);
  const body = Manifold.revolve(new CrossSection([[[0, p.zb], [R(p.zb) - 0.6, p.zb], [R(p.zb + 0.6), p.zb + 0.6], [R(p.zt), p.zt], [0, p.zt]]]), 180);
  const s = new CrossSection([[[R(p.zb) - SLOT_D, p.zb - 1], [R(p.zb) + 2, p.zb - 1], [R(p.zt) + 2, p.zt + 1], [R(p.zt) - SLOT_D, p.zt + 1]]]);
  const slot = Manifold.extrude(s, SLOT_W).translate([0, 0, -SLOT_W / 2]).rotate([90, 0, 0]);
  return body.subtract(socket(M, p, p.zb)).subtract(slot);
}
export function flatPad(M, p) {  // the OneBlade idea moved over unchanged, for comparison
  const { Manifold } = M, len = 22, r = p.d / 2 + 2;
  return Manifold.cylinder(len, r, r, 64).add(Manifold.cube([6, 9, len]).translate([-3, -9, 0]))
    .add(Manifold.cube([14, 2.5, len]).translate([-7, -11, 0])).translate([0, 0, p.zb]).subtract(socket(M, { ...p, zt: 99 }, p.zb));
}
export function gauge(M) {       // row 1-3: round holes 3.0 to 6.0 (diameter). row 4-6: slots 2.4 to 5.4 (across the flat)
  const { Manifold } = M; let b = Manifold.cube([62, 74, 3]);
  b = b.subtract(Manifold.cube([8, 8, 9]).rotate([0, 0, 45]).translate([0, -5.7, -2]));
  for (let i = 0; i < 13; i++) {
    const x = 9 + 11 * (i % 5), y = 8 + 11 * Math.floor(i / 5), r = (3 + i * 0.25) / 2, w = 2.4 + i * 0.25;
    b = b.subtract(Manifold.cylinder(9, r, r, 48).translate([x, y, -2])).subtract(Manifold.cube([8, w, 9]).translate([x - 4, y + 35 - w / 2, -2]));
  }
  return b;
}
export function stl(man) {
  const m = man.getMesh(), n = m.numTri, buf = new ArrayBuffer(84 + 50 * n), v = new DataView(buf); v.setUint32(80, n, true);
  for (let t = 0; t < n; t++) {
    const P = [0, 1, 2].map(k => { const i = m.triVerts[3 * t + k] * m.numProp; return [m.vertProperties[i], m.vertProperties[i + 1], m.vertProperties[i + 2]]; });
    const a = P[1].map((q, i) => q - P[0][i]), b = P[2].map((q, i) => q - P[0][i]);
    const nn = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], l = Math.hypot(...nn) || 1;
    [nn.map(q => q / l), ...P].flat().forEach((q, i) => v.setFloat32(84 + 50 * t + 4 * i, q, true));
  }
  return buf;
}
export function template(p) {    // flat cutting pattern of the cone (true size SVG) plus the tip disc
  const s = Math.sin(p.slope * Math.PI / 180), z1 = p.zb + 0.8, Ro = radius(p, z1) / s, Ri = radius(p, p.zt) / s, mid = (Ro + Ri) / 2;
  const half = Math.PI * s - 0.6 / mid + 2 / mid, W = 2 * Ro * Math.sin(half) + 6, H = Ro - Ri * Math.cos(half) + 6, cy = 3 + Ro;
  const pt = (r, a) => `${(W / 2 + r * Math.sin(a)).toFixed(2)} ${(cy - r * Math.cos(a)).toFixed(2)}`, rt = radius(p, p.zt);
  const o = v => v.toFixed(2), f = `fill="none" stroke="#000" stroke-width=".2"`;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${o(W + 2 * rt + 4)}mm" height="${o(H + 8)}mm" viewBox="0 0 ${o(W + 2 * rt + 4)} ${o(H + 8)}">` +
    `<path ${f} d="M${pt(Ro, -half)} A${o(Ro)} ${o(Ro)} 0 0 1 ${pt(Ro, half)} L${pt(Ri, half)} A${o(Ri)} ${o(Ri)} 0 0 0 ${pt(Ri, -half)} Z"/>` +
    `<circle ${f} cx="${o(W + rt)}" cy="${o(rt + 3)}" r="${o(rt)}"/><path ${f} d="M3 ${o(H + 5)}h20"/><text x="25" y="${o(H + 6)}" font-size="3" font-family="sans-serif">20 mm: check print scale</text></svg>`;
}
