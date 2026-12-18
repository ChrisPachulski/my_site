// Page to room (SPEC.md, "The bridge"). The page's own controls write each station's state here
// and the room, if it ever loads, subscribes. Dependency-free and in the main bundle; with no room
// it only keeps a few small objects. State per station, as the page emits it:
//   card      flipped (bool), tilt {x, y} each -1..1 (x right, y down; 0, 0 at rest)
//             eye {x, y, z} | null: the walker's eye in the room, from walk mode alone (walk.js)
//   about     fact (row index | null)          skills    row (index | null)
//   engine    step (index | null)              contact   focus (bool), sent (bool), name, email, msg (strings, as typed)
//   projects  category (id), hover, open (slugify(title) | null)
//   resume    view ('experience' | 'education'), commit (hash | null)
//   writing   hover (post slug | null), topic (topic id | null)
const state = {};
const subs = new Set();
const same = (a, b) => a === b || (!!a && !!b && typeof a === 'object' && Object.keys(a).every((k) => a[k] === b[k]));

// Merge a patch into a station's state; subscribers hear (station, its new state) on a change.
export function emit(station, patch) {
  const prev = state[station] ?? {};
  if (Object.keys(patch).every((k) => same(prev[k], patch[k]))) return;
  state[station] = { ...prev, ...patch };
  subs.forEach((fn) => fn(station, state[station]));
}

export function subscribe(fn) {
  subs.add(fn);
  return () => subs.delete(fn);
}

export const snapshot = () => JSON.parse(JSON.stringify(state));

// Hover and focus on one control set key to value, and leaving clears it (focus counts as hover).
export const hover = (station, key, value) => ({
  onMouseEnter: () => emit(station, { [key]: value }),
  onMouseLeave: () => emit(station, { [key]: null }),
  onFocus: () => emit(station, { [key]: value }),
  onBlur: () => emit(station, { [key]: null }),
});

// Whether the live room is up (World.jsx sets data-world="live"), as a store for
// useSyncExternalStore(watchLive, isLive, notLive). Rows that are focusable only to drive the
// room take focus then, and today's page keeps its tab order.
export const isLive = () => document.documentElement.dataset.world === 'live';
export const notLive = () => false;
export function watchLive(fn) {
  const mo = new MutationObserver(fn);
  mo.observe(document.documentElement, { attributes: true, attributeFilter: ['data-world'] });
  return () => mo.disconnect();
}
