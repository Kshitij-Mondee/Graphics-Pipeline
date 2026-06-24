// rough.js hand-drawn motif library. Deterministic (fixed seeds). Colours are
// CSS variables (var(--gp-*, <theme hex>)) so each sketch reskins per theme.
const rough = require("roughjs");
const gen = rough.generator();
const FONT = 'font-family="Comic Sans MS, Segoe Print, Inter, sans-serif"';

function paths(d) {
  const o = d.options; let out = "";
  for (const s of d.sets) {
    const p = gen.opsToPath(s);
    if (s.type === "path") out += `<path d="${p}" stroke="${o.stroke}" stroke-width="${o.strokeWidth}" fill="none" stroke-linecap="round"/>`;
    else if (s.type === "fillPath") out += `<path d="${p}" fill="${o.fill}" stroke="none"/>`;
    else if (s.type === "fillSketch") out += `<path d="${p}" stroke="${o.fill}" stroke-width="${o.fillWeight}" fill="none" stroke-linecap="round"/>`;
  }
  return out;
}
const txt = (x, y, s, fill, sz, w) =>
  `<text x="${x}" y="${y}" fill="${fill}" font-size="${sz}" font-weight="${w || 700}" text-anchor="middle" ${FONT}>${s}</text>`;

// tok = function(name)->css var string ; built by the renderer from theme.json
function growth(tok) {
  const w = 760, h = 430, base = 350; let b = "";
  b += paths(gen.rectangle(16, 16, w - 32, h - 32, { stroke: tok("line"), strokeWidth: 2, roughness: 1.8, seed: 9 }));
  b += paths(gen.line(70, base, 690, base, { stroke: tok("ink"), strokeWidth: 3, roughness: 1.4, seed: 3 }));
  const hts = [70, 120, 165, 225, 290], xs = [110, 235, 360, 485, 610];
  hts.forEach((ht, i) => { b += paths(gen.rectangle(xs[i], base - ht, 80, ht, { stroke: tok("accent"), strokeWidth: 2.5, roughness: 1.6, fill: tok("accent"), fillStyle: "hachure", fillWeight: 2, hachureGap: 7, hachureAngle: 48, seed: 20 + i })); });
  b += paths(gen.linearPath([[95, base - 40], [250, base - 150], [430, base - 200], [660, base - 330]], { stroke: tok("accent2"), strokeWidth: 4, roughness: 1.5, bowing: 2, seed: 7 }));
  b += paths(gen.linearPath([[660, base - 330], [612, base - 322]], { stroke: tok("accent2"), strokeWidth: 4, roughness: 1, seed: 8 }));
  b += paths(gen.linearPath([[660, base - 330], [648, base - 286]], { stroke: tok("accent2"), strokeWidth: 4, roughness: 1, seed: 11 }));
  b += paths(gen.ellipse(650, base - 150, 150, 330, { stroke: tok("accent2"), strokeWidth: 2.5, roughness: 2.2, seed: 5 }));
  b += txt(380, 400, "skill grows with practice", tok("muted"), 22, 700);
  return { w, h, body: b };
}
function flow(tok) {
  const w = 900, h = 260, y = 70, bw = 210, bh = 96; let b = "";
  const labels = ["IDEA", "PRACTICE", "MASTERY"], xs = [40, 345, 650];
  xs.forEach((x, i) => {
    const fill = i === 2 ? tok("accent2") : tok("accent");
    b += paths(gen.rectangle(x, y, bw, bh, { stroke: fill, strokeWidth: 2.5, roughness: 1.7, fill, fillStyle: "hachure", fillWeight: 1.6, hachureGap: 8, seed: 30 + i }));
    b += txt(x + bw / 2, y + bh / 2 + 8, labels[i], tok("ink"), 26, 800);
    if (i < 2) { const ax = x + bw + 12, ax2 = xs[i + 1] - 12;
      b += paths(gen.line(ax, y + bh / 2, ax2, y + bh / 2, { stroke: tok("muted"), strokeWidth: 3, roughness: 1.6, seed: 40 + i }));
      b += paths(gen.linearPath([[ax2, y + bh / 2], [ax2 - 16, y + bh / 2 - 9]], { stroke: tok("muted"), strokeWidth: 3, roughness: 1, seed: 50 + i }));
      b += paths(gen.linearPath([[ax2, y + bh / 2], [ax2 - 16, y + bh / 2 + 9]], { stroke: tok("muted"), strokeWidth: 3, roughness: 1, seed: 60 + i }));
    }
  });
  return { w, h, body: b };
}
module.exports = { MOTIFS: { growth, flow } };
