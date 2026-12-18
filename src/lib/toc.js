// The contents rail beside a long article (Article.jsx) and the prerendered
// page (scripts/prerender-writing.mjs) both read a post's sections from here,
// so the ids the rail links to are the same with or without JavaScript.

// Inline markdown down to the words a reader sees: links and images keep
// their text, code keeps its characters, emphasis markers and escapes go.
function plain(md) {
  return md
    .replace(/!?\[([^\]]*)\]\([^)]*\)/g, '$1')
    .replace(/`([^`]*)`/g, '$1')
    .replace(/(\*\*|__)(.+?)\1/g, '$2')
    .replace(/(^|[^\w*])\*(\S(?:.*?\S)?)\*(?!\w)/g, '$1$2')
    .replace(/(^|[^\w])_(\S(?:.*?\S)?)_(?!\w)/g, '$1$2')
    .replace(/<[^>]+>/g, '')
    .replace(/\\([\\`*_{}[\]()#+\-.!])/g, '$1')
    .trim();
}

function slugify(text) {
  return text
    .toLowerCase()
    .normalize('NFKD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '');
}

// Every ATX h2 (`## Title`) outside fenced code, in order: its plain text, a
// unique id, and its 1-based line in `markdown` (react-markdown reports the
// same line on the rendered node, which is how Article.jsx finds it).
export function sectionsOf(markdown) {
  const out = [];
  const seen = new Map();
  let fence = null;
  markdown.split(/\r?\n/).forEach((line, i) => {
    const open = line.match(/^ {0,3}(`{3,}|~{3,})/);
    if (open) {
      if (!fence) fence = open[1];
      else if (open[1][0] === fence[0] && open[1].length >= fence.length) fence = null;
      return;
    }
    if (fence) return;
    const h = line.match(/^ {0,3}##[ \t]+(.+?)(?:[ \t]+#+)?[ \t]*$/);
    if (!h) return;
    const text = plain(h[1]);
    if (!text) return;
    const base = slugify(text) || 'section';
    const n = (seen.get(base) || 0) + 1;
    seen.set(base, n);
    out.push({ id: n === 1 ? base : `${base}-${n}`, text, line: i + 1 });
  });
  return out;
}

// The rail earns its column only when a post has this many sections.
export const MIN_SECTIONS = 3;
