import { CHAPTERS } from '../content/site.js';
import './chapters.css';

// Each section opens on its chapter's plate (chapters.css): the number at display size, the
// section's own mono label, and its headline at poster scale. The hero's page index carries the
// same numbers, so a visitor who jumps from it lands on the mark they chose.

const BY_ID = Object.fromEntries(CHAPTERS.map((c) => [c.id, c]));
// Sections whose document column sits on the left of the room's split: their numeral takes the
// rule's right end, toward the room (chapters.css).
const NUM_END = new Set(['skills', 'portfolio', 'writing']);

// A section's opening plate. `comment` is the section's own "// ..." line; `as` keeps a heading's
// level where the section had one other than h2.
export function ChapterHead({ id, comment, as = 'h2', size, children }) {
  const c = BY_ID[id];
  const Heading = as;
  return (
    <header className={`chapter reveal${size ? ` chapter-${size}` : ''}`} data-num={NUM_END.has(id) ? 'end' : undefined}>
      <div className="chapter-mark">
        {c.num && <span className="chapter-num" aria-hidden="true">{c.num}</span>}
        <p className="section-label chapter-label">
          {c.num && <span className="num">{c.num}</span>}
          <span className="chapter-name">{'/ ' + c.label}</span>
          {comment && <span className="mute">{comment}</span>}
        </p>
      </div>
      <Heading className="chapter-title">{children}</Heading>
    </header>
  );
}
