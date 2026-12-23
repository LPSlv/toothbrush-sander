// All geometry of the sanding head. Used by the page, by cad/build.mjs and through it by the simulation and video.
// Units mm. Shaft axis = Z, z = 0 is the top of the handle.
export const DEFAULTS = {
  // Shaft: measured from mirabatek's printed copy, which holds real click-on heads (makerworld.com/en/models/507884).
  // Not checked against a metal shaft: diameter, thickness across the two flats, height above the brush head seat.
  d: 3.0, af: 2.2, len: 22, tipcut: 1,
  slope: 10, r0: 10.3,          // cone angle, and cone radius if extended down to z = 0 (clears a 19 mm wide handle top)
  zb: 5, zt: 25,                // where the cone starts and ends
};
export const radius = (p, z) => p.r0 - z * Math.tan(p.slope * Math.PI / 180);
const FIT = 0.2;                // bore clearance on diameter; crush ribs then take up the play
const TIP_CUT = 8, TIP_STEP = 0.5;  // the copy is cut 0.5 mm deeper on one side over the last 8 mm
const COLLAR_D = 9, COLLAR_Z = 7.5; // room for the 8.4 mm collar that rises 7 mm around the shaft
const SLOT_W = 1.2, SLOT_D = 2.2;

export function check(p) {
  if (!(p.d >= 2 && p.d <= 6)) return "Shaft diameter must be between 2 and 6 mm.";
  if (!(p.af > p.d / 2 && p.af <= p.d)) return "Thickness across the flats must be more than half the diameter, and no more than the diameter.";
  if (!(p.len >= 14 && p.len <= 30)) return "Shaft length must be between 14 and 30 mm.";
  if (radius(p, p.zt) - SLOT_D - (p.d + FIT) / 2 < 0.8) return "The shaft is too thick for this head: the wall would be under 0.8 mm.";
  return null;
}
function socket(M, p, z0) {
  // Follows the shaft: flat on +Y, deeper flat over the tip. Pairs of thin ribs press on the flats as far out as they
  // reach, because any play there lets the head rock instead of swing. The back stays round behind its ribs, so a
  // shaft without a second flat still goes in and just crushes them.
  const { Manifold } = M, top = Math.min(p.len + 0.5, p.zt - 2), r = (p.d + FIT) / 2, z1 = z0 - 1, f = p.af / 2;
  const cut = p.tipcut ? p.len - TIP_CUT + 0.3 : 99, BITE = 0.075;
  const box = (x0, x1, y0, y1, a, b) => Manifold.cube([x1 - x0, y1 - y0, b - a]).translate([x0, y0, a]);
  let b = Manifold.cylinder(top - z1, r, r, 64).translate([0, 0, z1]).subtract(box(-9, 9, f + FIT / 2, 9, z1 - 1, 40));
  if (p.tipcut) b = b.subtract(box(-9, 9, f - TIP_STEP + FIT / 2, 9, cut, 40));
  const half = Math.sqrt(p.d ** 2 / 4 - f * f), x = Math.max(half - 0.25, 0.3);
  for (const q of [-x, x]) {
    b = b.subtract(box(q - 0.2, q + 0.2, f - BITE, 9, z1 - 1, cut)).subtract(box(q - 0.2, q + 0.2, -9, -f + BITE, z1 - 1, 40));
    if (p.tipcut) b = b.subtract(box(q - 0.2, q + 0.2, f - TIP_STEP - BITE, 9, cut, 40));
  }
  const cz = Math.max(COLLAR_Z, z0);       // collar pocket, closed by a 45 degree roof so it prints without support
  return b.add(Manifold.cylinder(cz - z1, COLLAR_D / 2, COLLAR_D / 2, 64).translate([0, 0, z1]))
    .add(Manifold.cylinder(COLLAR_D / 2 - r, COLLAR_D / 2, r, 64).translate([0, 0, cz - 0.001]));
}
export function coneHead(M, p) {
  const { Manifold, CrossSection } = M, R = z => radius(p, z);
  const body = Manifold.revolve(new CrossSection([[[0, p.zb], [R(p.zb) - 0.6, p.zb], [R(p.zb + 0.6), p.zb + 0.6], [R(p.zt), p.zt], [0, p.zt]]]), 180);
  const s = new CrossSection([[[R(p.zb) - SLOT_D, p.zb - 1], [R(p.zb) + 2, p.zb - 1], [R(p.zt) + 2, p.zt + 1], [R(p.zt) - SLOT_D, p.zt + 1]]]);
  const slot = Manifold.extrude(s, SLOT_W).translate([0, 0, -SLOT_W / 2]).rotate([90, 0, 0]);
  return body.subtract(socket(M, p, p.zb)).subtract(slot);
}
export function flatPad(M, p) {  // the OneBlade idea moved over unchanged, for comparison
  const { Manifold } = M, len = 22, r = 6;
  return Manifold.cylinder(len, r, r, 64).add(Manifold.cube([6, 9, len]).translate([-3, -9, 0]))
    .add(Manifold.cube([14, 2.5, len]).translate([-7, -11, 0])).translate([0, 0, p.zb]).subtract(socket(M, { ...p, zt: 99 }, p.zb));
}
export function gauge(M) {       // rows 1-3: round holes 2.6 to 3.8 (diameter). rows 4-6: slots 1.8 to 3.0 (across the flats). 0.1 steps
  const { Manifold } = M; let b = Manifold.cube([44, 56, 3]);
  b = b.subtract(Manifold.cube([8, 8, 9]).rotate([0, 0, 45]).translate([0, -6.5, -2]));
  for (let i = 0; i < 13; i++) {
    const x = 8 + 7 * (i % 5), y = 8 + 8 * Math.floor(i / 5), r = (2.6 + i * 0.1) / 2, w = 1.8 + i * 0.1;
    b = b.subtract(Manifold.cylinder(9, r, r, 48).translate([x, y, -2])).subtract(Manifold.cube([4.6, w, 9]).translate([x - 2.3, y + 25 - w / 2, -2]));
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
