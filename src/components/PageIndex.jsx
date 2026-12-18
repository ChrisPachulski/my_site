import { PROJECTS, EXPERIENCE, CHAPTERS } from '../content/site.js';
import { POSTS } from '../lib/blog.js';

// The hero's foot: the three places a visitor comes for evidence, each showing what is behind it
// before it is opened. The work is a hand of its case files (their own pictures, fanning out on
// hover or focus), the resume its git log (one line per commit, as long as its bullet list, HEAD
// lit), the writing its posts per year. Plain
// links to the sections, so they work without script; the pictures are decoration.
const years = POSTS.map((p) => Number(p.date.slice(-4)));
const FIRST = Math.min(...years);
const LAST = Math.max(...years);
const PER_YEAR = Array.from({ length: LAST - FIRST + 1 }, (_, i) => years.filter((y) => y === FIRST + i).length);
const MOST = Math.max(...PER_YEAR);
const LONGEST = Math.max(...EXPERIENCE.map((c) => c.bullets.length));
const HEAD = EXPERIENCE.find((c) => c.current) ?? EXPERIENCE[0];
// Each cover has a card-sized copy beside it (public/img/projects/covers/<name>-card.webp).
const num = (id) => CHAPTERS.find((c) => c.id === id).num;
const HAND = PROJECTS.filter((p) => p.cover).map((p) => ({ key: p.title, src: p.cover.replace(/\.webp$/, '-card.webp') }));

export default function PageIndex() {
  return (
    <nav className="page-index hl-fade" style={{ '--d': '0.85s' }} aria-label="On this page">
      <a href="#portfolio" className="pi-cell">
        <span className="pi-pic pi-hand" aria-hidden="true" style={{ '--n': HAND.length }}>
          {HAND.map((c, i) => (
            <span key={c.key} style={{ '--i': i }}><img src={c.src} alt="" width="60" height="84" decoding="async" /></span>
          ))}
        </span>
        <span className="pi-label"><span className="pi-num" aria-hidden="true">{num('portfolio')}</span>Work</span>
        <span className="pi-what">{PROJECTS.length} case studies, with pictures</span>
      </a>
      <a href="#resume" className="pi-cell">
        <span className="pi-pic pi-graph" aria-hidden="true">
          {EXPERIENCE.map((c, i) => <span key={c.hash} style={{ '--i': i, '--b': Math.max(1, c.bullets.length) / LONGEST }} data-head={c.current || undefined} />)}
        </span>
        <span className="pi-label"><span className="pi-num" aria-hidden="true">{num('resume')}</span>Resume</span>
        <span className="pi-what">{EXPERIENCE.length} commits, HEAD at {HEAD.company}</span>
      </a>
      <a href="#writing" className="pi-cell">
        <span className="pi-pic pi-bars" aria-hidden="true">
          {PER_YEAR.map((n, i) => <span key={FIRST + i} style={{ '--h': n / MOST, '--i': i }} data-none={n === 0 || undefined} />)}
        </span>
        <span className="pi-label"><span className="pi-num" aria-hidden="true">{num('writing')}</span>Writing</span>
        <span className="pi-what">{POSTS.length} posts, {FIRST} to {LAST}</span>
      </a>
    </nav>
  );
}
