// Every station module, imported statically so the bundler puts them in the world's chunk. The
// order is the build order (the card first: the room's one cast shadow and its lights).
import * as card from './card.js';
import * as table from './table.js';
import * as about from './about.js';
import * as skills from './skills.js';
import * as engine from './engine.js';
import * as projects from './projects.js';
import * as writing from './writing.js';
import * as contact from './contact.js';
import * as education from './education.js';
import * as resume from './resume.js';
import * as sky from './sky.js';

export const STATIONS = { card, table, about, skills, engine, projects, writing, contact, education, resume, sky };
export const STATION_IDS = Object.keys(STATIONS);

// The contract every station keeps (storyboard SPEC, "Files and contracts"); checked once, loudly.
for (const [id, mod] of Object.entries(STATIONS)) {
  if (mod.id !== id) throw new Error('world/stations/' + id + '.js exports id ' + JSON.stringify(mod.id));
  if (typeof mod.build !== 'function') throw new Error('world/stations/' + id + '.js exports no build(ctx)');
  if (!mod.cams?.walk || !mod.cams?.close) throw new Error('world/stations/' + id + '.js needs cams.walk and cams.close');
}
