// A skill's proof figure read as what it counts, for the Skills section on the page
// (src/components/AboutSkills.jsx) and its station in the room (src/world/stations/skills.js).
// One mark is one of the unit, never a score: "14 packages" is fourteen package marks, "2.1K bench
// pairs" a field of 2,100 pairs, "7+ years" seven year segments with the track running on, and a
// version ("v1.0") a release flag on its line. Nothing is ranked against anything else: each proof
// is drawn in its own kind, at its own scale, and no two share an axis. Plain module, no DOM, so
// plain node imports it for the room's content checks (src/world/content.js).

// What a proof can be drawn as. A count larger than countMax is drawn as a field of dots instead
// of a row of glyphs; spanMax years fit one track; a field holds up to fieldMax marks (28 blocks of
// a hundred, four rows of seven). src/world/content.js fails the build past any of them.
export const PROOF = { countMax: 24, spanMax: 12, fieldMax: 2800 };

// The glyph a count is drawn in, by its unit: a package, a machine, a ticked criterion, a site, or
// a plain square for any other unit. Paths on a 24 x 24 cell, stroked; the page draws them as SVG,
// the room as Path2D on a canvas.
export const GLYPHS = {
  package: 'M4 8 L12 4 L20 8 L20 17 L12 21 L4 17 Z M4 8 L12 12 L20 8 M12 12 L12 21',
  machine: 'M3.5 4.5 H20.5 V15.5 H3.5 Z M12 15.5 V19.5 M8 19.5 H16',
  check: 'M4.5 4.5 H19.5 V19.5 H4.5 Z M8 12.5 L10.8 15.3 L16.2 9',
  site: 'M3.5 5 H20.5 V19 H3.5 Z M3.5 9 H20.5 M6 7 H6.01 M8.2 7 H8.21',
  unit: 'M5 5 H19 V19 H5 Z',
};
// The mark after the last when the figure is open ("20+"): a dashed cell with a plus.
export const MORE = 'M12 8 V16 M8 12 H16';

const glyphOf = (unit) =>
  /package/.test(unit) ? 'package'
    : /machine|server|host|node|computer/.test(unit) ? 'machine'
      : /criteri|check|test|rule|gate/.test(unit) ? 'check'
        : /site|page/.test(unit) ? 'site'
          : 'unit';

// { kind, n, open, glyph } from a row's fig and unit:
//   release  a version ("v1.0"): tag is the figure
//   span     a count of years: n segments, open when the figure ends in +
//   count    a count up to countMax: n glyphs (glyph by the unit), open adds a dashed "more" cell
//   field    a larger count ("2.1K" is 2,100): n marks, pairs when the unit counts pairs
//   none     a figure that is none of these (the room's check fails the build on it)
export function proofOf({ fig, unit } = {}) {
  const f = String(fig ?? '').trim();
  const u = String(unit ?? '').toLowerCase();
  if (/^v\d+(\.\d+)*$/i.test(f)) return { kind: 'release', tag: f, n: 1, open: false };
  const m = /^(\d+(?:\.\d+)?)([kK])?(\+)?$/.exec(f);
  if (!m) return { kind: 'none', n: 0, open: false };
  const n = Math.round(parseFloat(m[1]) * (m[2] ? 1000 : 1));
  const open = !!m[3];
  if (/\byears?\b/.test(u)) return { kind: 'span', n, open };
  if (n > PROOF.countMax) return { kind: 'field', n, open, glyph: /pair/.test(u) ? 'pair' : 'dot' };
  return { kind: 'count', n, open, glyph: glyphOf(u) };
}

// A count's grid: up to eight a row, the rows as even as they can be. cells counts the open cell.
export function countGrid(n, open) {
  const cells = n + (open ? 1 : 0);
  const rows = Math.max(1, Math.ceil(cells / 8));
  return { cells, rows, cols: Math.ceil(cells / rows) };
}

// A field is laid in blocks of a hundred (ten by ten), so its size can be read at a glance: 2,100
// is twenty-one full blocks. across is the blocks a row; the last block holds what is left over,
// in full rows of ten and a part row. Each mark's place: block b, row r, column c.
export const BLOCK = 10;
export function fieldBlocks(n, across = 7) {
  const per = BLOCK * BLOCK;
  const blocks = Math.max(1, Math.ceil(n / per));
  const cols = Math.min(across, blocks);
  const rows = Math.ceil(blocks / cols);
  const rest = n - (blocks - 1) * per;                  // marks in the last block, 1 to 100
  return { blocks, cols, rows, rest, fullRows: Math.floor(rest / BLOCK), part: rest % BLOCK };
}
