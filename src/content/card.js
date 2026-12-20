// The "Chris Pachulski" Magic card as plain data, read by MagicCardFace (the hero card and the
// contact showcase) and by the room. The art's alt text and the card's screen-reader label are
// built from the same fields, so the words on the face exist once.

const MANA_WORDS = { U: 'blue', R: 'red' };

export const CARD = {
  name: 'Chris Pachulski',
  mana: ['2', 'U', 'R'],
  type: 'Legendary Creature - Human Wizard',
  rules: [
    'Pipelines, agents, gates',
    'Protection from Data',
    'Whenever an opponent makes a claim, you may draw a card unless that player cites a source.',
  ],
  flavor: '“Don’t just have an idea. Have all of them.” - Niv-Mizzet',
  pt: '2/3',
  art: '/hero-art.webp',
  artLight: '/hero-art-light.webp',
  artSubject: 'painted as an Izzet wizard',
};

const sentence = (s) => (/[.!?]$/.test(s) ? s : s + '.');

export const CARD_ALT = CARD.name + ', ' + CARD.artSubject;

// role="img" makes the face's text presentational; this label carries it for screen readers.
export const CARD_LABEL = [
  CARD.name + ', a custom Magic-style card.',
  'Mana cost: ' + CARD.mana.map((m) => MANA_WORDS[m] ?? m).join(', ') + '.',
  'Art: ' + CARD.name + ' ' + CARD.artSubject + '.',
  sentence(CARD.type),
  ...CARD.rules.map(sentence),
  'Flavor text: ' + sentence(CARD.flavor),
  'Power/toughness ' + CARD.pt + '.',
].join(' ');
