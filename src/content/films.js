// The films, and which articles they open. The files are not in git: films.json names each by its
// own hash, and scripts/fetch-films.mjs brings them from the repository's "films" release at build time.
// Stills are in public/img/films/: <id>.webp for the player, <id>-s.webp for the row.
// To add one: scripts/add-film.mjs, then a line in TITLES and its place in BY_POST.
import FILES from './films.json' with { type: 'json' };

const TITLES = {
  hangar: ['The hangar', 'The round hangar from above, ships berthed in a ring around a lit podium'],
  falcon: ['Millennium Falcon', 'The Millennium Falcon on its berth'],
  tardis: ['The TARDIS', 'The TARDIS, a blue police box, in front of a ringed planet'],
  enterprise: ['The Enterprise', 'The Enterprise from above, in the hangar'],
  irongiant: ['The Iron Giant', 'The Iron Giant, rivets and round white eyes, looking down'],
  serenity: ['Serenity', 'Serenity from below the nose'],
  endurance: ['Endurance', 'The ring of the Endurance'],
  bebop: ['Bebop', 'The Bebop with its ramp down'],
  planetexpress: ['Planet Express', 'The green Planet Express ship'],
  tie: ['TIE fighter', 'A TIE fighter on its stand'],
  milano: ['Milano', 'The Milano with its wings folded'],
  halo: ['Halo', 'A small ship inside its own ring'],
  razorcrest: ['Razor Crest', 'The Razor Crest on its landing legs'],
  rocinante: ['Rocinante', 'The Rocinante standing on its tail'],
  kestrel: ['Kestrel', 'The Kestrel, a parcel plane with orange tips'],
  ebonhawk: ['Ebon Hawk', 'The Ebon Hawk from above'],
  slave1: ['Slave I', 'Slave I lying on its back with its ramp down'],
  arwing: ['Arwing', 'An Arwing in its bay'],
  lancer: ['Lancer', 'The Lancer, a white jet with a red tail'],
  invisiblejet: ['The Invisible Jet', 'The Invisible Jet, half appeared'],
  spindle: ['Spindle', 'The Spindle, five glowing platters on one spine'],
  dodgers: ["Duck Dodgers' ship", "The bridge of Duck Dodgers' ship"],
  trident: ['Trident', 'The Trident, a white ship with three prongs'],
  heron: ['Heron', 'The Heron, a rocket on three fins'],
  manta: ['Manta', 'The Manta from above, a flying wing'],
  mule: ['Mule', 'The Mule, a cargo hauler with its pods slung underneath'],
  twinhull: ['Twinhull', 'The Twinhull, a white ferry with a green stripe'],
  wasp: ['Wasp', 'The Wasp, a small white plane with yellow engines'],
  tug: ['Forge tug', 'The forge tug on its four legs'],
  anvil: ['Anvil', 'The Anvil with its engines upright'],
  hailmary: ['Hail Mary', 'The Hail Mary standing in the hangar'],
  naboo: ['Naboo starship', 'The Naboo starship, its hull a mirror'],
  ranger: ['Ranger', 'The Ranger from above'],
  evergreen: ['Evergreen', 'A claim on a page, "Thirty-two ships", checked against a grid of thirty-two pictures'],
  'recask-blender': ['Recask', 'A barrel modelled in Blender, running on an Intel Mac'],
  grandline: ['Grandline', 'The Grandline title screen, a harbour from above and a fan of One Piece cards'],
  'care-handbook': ['The handbook', 'The handbook on a phone, answering a search for "clicker"'],
};

const clock = (s) => Math.floor(s / 60) + ':' + String(Math.round(s % 60)).padStart(2, '0');
export const FILMS = Object.fromEntries(Object.entries(FILES).map(([id, { file, seconds, silent }]) => {
  const [title, alt] = TITLES[id];
  return [id, { id, title, alt, seconds, silent: !!silent, length: clock(Math.round(seconds)), src: '/films/' + file, still: '/img/films/' + id + '.webp', small: '/img/films/' + id + '-s.webp' }];
}));

// The first film of a post is the one in the player; any more make the row under it.
const BY_POST = {
  'every-workspace-is-a-spaceship': ['hangar', 'falcon', 'tardis', 'enterprise', 'irongiant', 'serenity', 'endurance', 'bebop', 'planetexpress', 'tie', 'milano', 'halo', 'razorcrest', 'rocinante', 'kestrel', 'ebonhawk', 'slave1', 'arwing', 'lancer', 'invisiblejet', 'spindle', 'dodgers', 'trident', 'heron', 'manta', 'mule', 'twinhull', 'wasp', 'tug', 'anvil', 'hailmary', 'naboo', 'ranger'],
  'a-rosetta-in-reverse': ['recask-blender'],
  'docs-said-yes-code-said-no': ['evergreen'],
  'the-answer-key-was-in-the-id': ['evergreen'],
  'one-link-to-run-the-house': ['care-handbook'],
  'every-card-owned': ['grandline'],
};
export const filmsOf = (slug) => (BY_POST[slug] ?? []).map((id) => FILMS[id]).filter(Boolean);
