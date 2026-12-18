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

// Words as the catalog's read times count them (readMinutes in
// scripts/prerender-writing.mjs): every word, code included, images not.
export const WORDS_PER_MINUTE = 230;
const countWords = (text) => text.replace(/!\[[^\]]*\]\([^)]*\)/g, ' ').split(/\s+/).filter(Boolean).length;

// Every ATX h2 (`## Title`) outside fenced code, in order: its plain text, a
// unique id, its 1-based line in `markdown` (react-markdown reports the
// same line on the rendered node, which is how Article.jsx finds it), and the
// words from it to the next h2 or the end.
export function sectionsOf(markdown) {
  const out = [];
  const seen = new Map();
  let fence = null;
  const lines = markdown.split(/\r?\n/);
  lines.forEach((line, i) => {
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
  return out.map((s, k) => ({
    ...s,
    words: countWords(lines.slice(s.line - 1, out[k + 1] ? out[k + 1].line - 1 : lines.length).join('\n')),
  }));
}

// A section's length in the rail, as the catalog writes a post's.
export const minutesOf = (words) => `${Math.max(1, Math.round(words / WORDS_PER_MINUTE))} min`;

// The rail shows each section's length only in a post this many minutes long
// or more; in a shorter one every section reads in a minute or two.
export const TIMED_READ = 10;
export const isTimed = (post) => parseInt(post.read, 10) >= TIMED_READ;

// The rail earns its column only when a post has this many sections.
export const MIN_SECTIONS = 3;
