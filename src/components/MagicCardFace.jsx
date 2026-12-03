import { forwardRef } from 'react';
import { CARD, CARD_LABEL } from '../content/card.js';

/* MagicCardFace
 *
 * The literal "Chris Pachulski" Magic card — single source of truth for
 * the card content shown on the Hero (top of page) and on the front face
 * of the contact-section MagicShowcaseCard (bottom of page). Top/bottom
 * consistency lives here: change name / art / type line / rules text /
 * P-T in one place and both surfaces update.
 *
 * Returns the `.mtg-card` root + `.mtg-frame` content tree. ForwardRef
 * lets the Hero attach its cursor-tracking tilt to the same DOM element.
 * Other consumers (showcase card) can ignore the ref. The art is a CSS
 * background picked by theme (see .mtg-art-img in styles.css); the hero and
 * the showcase share one URL, so the second copy comes from the cache.
 *
 * The card's words, art path and screen-reader label (CARD_LABEL, built
 * from the same fields, since role="img" makes the face presentational)
 * live in src/content/card.js, which the 3D room reads too.
 */

// Coloured mana pips by symbol: class and glyph. Any other symbol is a
// generic pip that prints itself.
const PIPS = {
  U: { cls: 'pip-u', d: 'M10 2.5 C 10 2.5, 4.5 8.5, 4.5 12.5 C 4.5 16, 7 18, 10 18 C 13 18, 15.5 16, 15.5 12.5 C 15.5 8.5, 10 2.5, 10 2.5 Z' },
  R: { cls: 'pip-r', d: 'M10 2.5 C 11 5, 13.5 6, 13.5 9 C 13.5 10.5, 12.8 11.5, 12 12 C 13.5 11, 15 10, 15.5 8 C 16.5 11, 16 14.5, 13.5 16.5 C 11.5 18, 8.5 18, 6.5 16.5 C 4 14.5, 3.5 11, 4.5 8 C 5 10, 6.5 11, 8 12 C 7.2 11.5, 6.5 10.5, 6.5 9 C 6.5 6, 9 5, 10 2.5 Z' },
};
const PIP_DELAYS = ['0.55s', '0.65s', '0.75s'];
const RULE_DELAYS = ['1.15s', '1.30s', '1.45s'];

const MagicCardFace = forwardRef(function MagicCardFace(_props, ref) {
  return (
    <div
      ref={ref}
      className="mtg-card"
      role="img"
      aria-label={CARD_LABEL}
    >
      <div className="mtg-frame">
        <div className="mtg-titlebar mtg-stage" style={{ '--d': '0.10s' }}>
          <div className="mtg-name">{CARD.name}</div>
          <div className="mtg-mana">
            {CARD.mana.map((m, i) => (PIPS[m] ? (
              <span key={i} className={`mtg-pip ${PIPS[m].cls} mtg-stage`} style={{ '--d': PIP_DELAYS[i] }}>
                <svg viewBox="0 0 20 20" aria-hidden="true">
                  <path
                    d={PIPS[m].d}
                    fill="currentColor"
                  />
                </svg>
              </span>
            ) : (
              <span key={i} className="mtg-pip pip-gen mtg-stage" style={{ '--d': PIP_DELAYS[i] }}>{m}</span>
            )))}
          </div>
        </div>

        {/* The art follows the theme: styles.css paints --art at night and
            --art-light in Office hours, so a visitor downloads only the one
            their theme shows (the pre-paint script in index.html sets the
            theme first, so it never flashes). Whole image, never cropped;
            if it fails to load, the frame's ground shows. */}
        <div className="mtg-art mtg-stage" style={{ '--d': '0.25s' }}>
          <div
            className="mtg-art-img"
            style={{ '--art': `url("${CARD.art}")`, '--art-light': `url("${CARD.artLight}")` }}
          />
        </div>

        <div className="mtg-typebar mtg-stage" style={{ '--d': '0.95s' }}>
          <span className="mtg-type">{CARD.type}</span>
          <span className="mtg-setsymbol" aria-hidden="true">◆</span>
        </div>

        <div className="mtg-textbox">
          {CARD.rules.map((r, i) => (
            <p key={i} className="mtg-rule mtg-stage" style={{ '--d': RULE_DELAYS[i] }}>{r}</p>
          ))}
          <p className="mtg-flavor mtg-stage" style={{ '--d': '1.75s' }}>
            {CARD.flavor}
          </p>
        </div>

        <div className="mtg-bottom">
          <span className="mtg-pt mtg-stage" style={{ '--d': '2.05s' }}>{CARD.pt}</span>
        </div>
      </div>
    </div>
  );
});

export default MagicCardFace;
