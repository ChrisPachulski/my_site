// A build leaves the comments out of the shaders: the minifier takes a script's own and cannot see those inside a string, and the village's
// weighed some kilobytes on the wire. A step of vite.config.js, for 'vite build' alone; the sources and the dev server keep theirs.
//
// Only a template string that reads as GLSL is touched, and in it only what is a comment from its two strokes to the end of its line, or
// from /* to */. One that runs on into a ${} or to the end of its string stays: what is put after it would be out of the comment. So does a
// place kept for code that is put in later, a word in capitals alone: /* MADE */ (interiors/look.js).
const PLACE = /^\/\* [A-Z]+ \*\/$/;
const GLSL = /\b(?:float|int|bool|vec[234]|mat[34]|void|uniform|varying|attribute|sampler2D)\s+\w/;

// parse: a parser of modules into ESTree, a node with its start and end (a plugin's own, this.parse).
export function bareShaders(code, parse) {
  if (!code.includes('//') && !code.includes('/*')) return null;
  const cuts = [];
  const walk = (node) => {
    if (!node || typeof node !== 'object') return;
    if (Array.isArray(node)) { node.forEach(walk); return; }
    if (node.type === 'TemplateLiteral' && GLSL.test(node.quasis.map((q) => q.value.raw).join(' '))) cuts.push(...comments(node.quasis.map((q) => code.indexOf(q.value.raw, q.start)), node.quasis.map((q) => q.value.raw)));
    for (const key of Object.keys(node)) if (key !== 'value' || node.type === 'Property') walk(node[key]);
  };
  walk(parse(code).body);
  if (!cuts.length) return null;
  let out = '';
  let at = 0;
  for (const [from, to, put] of cuts.sort((a, b) => a[0] - b[0])) { out += code.slice(at, from) + put; at = to; }
  return out + code.slice(at);
}

// [from, to, what stands there instead] of each comment, in a string's pieces and where each begins.
function comments(starts, pieces) {
  const found = [];
  let open = null;                                                     // a comment that has come over from the piece before
  pieces.forEach((text, n) => {
    let i = 0;
    const end = (from) => { const at = text.slice(from).search(/\n|\\n/); return at < 0 ? -1 : from + at; };
    while (i < text.length) {
      if (open) {
        const to = open === '//' ? end(i) : text.indexOf('*/', i);
        if (to < 0) return;
        i = to + (open === '//' ? 0 : 2);
        open = null;
      }
      const at = text.slice(i).search(/\/\/|\/\*/);
      if (at < 0) return;
      const from = i + at;
      const kind = text.slice(from, from + 2);
      const to = kind === '//' ? end(from) : text.indexOf('*/', from + 2);
      if (to < 0) { open = kind; return; }
      if (kind === '/*') { if (!PLACE.test(text.slice(from, to + 2))) found.push([starts[n] + from, starts[n] + to + 2, ' ']); i = to + 2; continue; }
      const before = text.slice(0, from).trimEnd().length;             // and the space before it, with its line if it had one to itself
      const gap = text.slice(0, from).match(/\n[ \t]*$/);
      found.push([starts[n] + (gap ? gap.index : Math.max(before, text.slice(0, from).lastIndexOf('\n') + 1)), starts[n] + to, '']);
      i = to;
    }
  });
  return found;
}

export const shadersBare = () => ({
  name: 'bare-shaders',
  apply: 'build',
  transform: {
    filter: { id: /src[\\/]world[\\/].*\.js$/ },
    handler(code) { const bare = bareShaders(code, (c) => this.parse(c)); return bare === null ? null : { code: bare, map: null }; },
  },
});
