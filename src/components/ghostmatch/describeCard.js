import { CARDS } from './cards.js';

const MANA_NAME = { U: 'blue', R: 'red', W: 'white', B: 'black' };

/* Rules text with ~ standing in for the card's short name. */
export const rulesText = c => c.text?.replaceAll('~', c.name.split(' ')[0]);

/* Full text alternative for a face-up card: role="img" hides its children,
   so the name alone would drop the cost, type, rules and P/T. */
export function describeCard(card, { countered = false } = {}) {
  const c = typeof card === 'string' ? CARDS[card] : card;
  return [
    c.name,
    c.cost && `Cost ${c.cost.map(s => MANA_NAME[s] || s).join(' ')}`,
    c.type,
    rulesText(c),
    c.power != null && `${c.power}/${c.toughness}`,
    c.flavor,
    countered && 'Countered',
  ].filter(Boolean).map(s => (/[.!?"')]$/.test(s) ? s : `${s}.`)).join(' ');
}
