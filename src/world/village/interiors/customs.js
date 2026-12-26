// The customs desk: the west tower of the south gate, plain: how it is lit, and what its things do (plan.js has where they are).
export const LOOK = Object.fromEntries(['day', 'night'].map((mode) => {
  const day = mode === 'day';
  const x = -5.9;
  return [mode, {
    tint: [[day ? '#ffc98a' : '#ffb060', 1], [day ? '#fff0d4' : '#8f9cf0', 1], [day ? '#d0dff2' : '#7f8cf0', 1]], gain: [1.6, 2.2, 2.0], leaf: 0.35, deeper: 0.5,
    sources: [{ at: [x, 1.7, 152], size: 0.15, tint: ['#ffc98a', 1] }, { at: [x, 4.8, 152], size: 0.6, tint: [day ? '#fff0d4' : '#8f9cf0', 1] }, { at: [-3.2, 1.3, 151.07], size: 0.8, tint: [day ? '#d0dff2' : '#7f8cf0', 1] }],
    ambient: [day ? '#b3a184' : '#6a5a90', 0.11], fire: [x, 1.7, 152, 0], outside: [day ? '#c9dcea' : '#1d2358', 0.9], louvre: [x, 5.2, 152, day ? 2.0 : 0.5], lid: 3.6, trodden: [x, 151.4], dado: ['#7a261b', 1], band: ['#33201b', 1], tub: [x, 152],
  }];
}));
const MOVES = {"customs-stamp":"stamp","customs-letter":"weight","customs-pegs":"peg","customs-crates":"goods","customs-builds":"parcel"};

export function make(ctx, { plan, mode, parts, state }) {
  const home = new Map(Object.values(parts).map((m) => [m, m.position.y]));
  const done = (state.done ??= {});
  const at = {};
  let clock = 0;
  const it = (id) => plan.things.find((q) => q.id === id);
  return {
    verb: (id) => (done[id] && it(id).post ? 'read' : 'work'),
    says: (id) => (done[id] && it(id).post ? null : it(id).work[mode]),
    press(id) {
      if (done[id] && it(id).post) return it(id).post;
      done[id] = true;
      at[id] = clock;
      return null;
    },
    update(t) {
      clock = t;
      for (const [id, name] of Object.entries(MOVES)) {
        const m = parts[name];
        const s = at[id] === undefined ? 0 : Math.max(0, 1 - Math.abs((t - at[id]) / 1.2 - 1));
        m.position.y = home.get(m) + 0.3 * s;
      }
    },
  };
}
