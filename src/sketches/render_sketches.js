// Emit each rough.js motif as a token-driven SVG asset (var(--gp-*) colours,
// active-theme hex fallback) into outputs/sketches/.
const fs = require("fs"), path = require("path");
const { MOTIFS } = require("./sketch_lib.js");
const ROOT = path.join(__dirname, "..", "..");
const T = JSON.parse(fs.readFileSync(path.join(ROOT, "config", "theme.json")));
const PAL = T.palettes[T.active], PRE = T.css_var_prefix;
const tok = (n) => `var(${PRE}${n}, ${PAL[n]})`;
const styleBlock = () => `<style>:root{${Object.entries(PAL).map(([k, v]) => `${PRE}${k}:${v}`).join(";")}}</style>`;
function svg(w, h, body) {
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}">${styleBlock()}${body}</svg>`;
}
const OUT = path.join(ROOT, "outputs", "sketches");
fs.mkdirSync(OUT, { recursive: true });
let n = 0;
for (const [name, fn] of Object.entries(MOTIFS)) {
  const { w, h, body } = fn(tok);
  fs.writeFileSync(path.join(OUT, `sketch.${name}.svg`), svg(w, h, body)); n++;
}
console.log(`[sketches] ${n} token SVGs -> ${OUT}`);
