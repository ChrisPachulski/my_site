import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, statSync } from 'node:fs';
import { CELLS, PICTURE } from '../../src/world/doorway.js';

const src = (name) => readFileSync(new URL('../../src/world/' + name, import.meta.url), 'utf8');

test('the door has one still a register, 80 kB at most', () => {
  for (const mode of ['day', 'night']) {
    const { size } = statSync(new URL('../../public/world/door-' + mode + '.webp', import.meta.url));
    assert.ok(size > 10_000 && size <= 80_000, mode + ' is ' + size + ' bytes');
  }
});

test('the picture\'s cells lie inside it and apart, with room for a blurred read', () => {
  const boxes = Object.entries(CELLS).map(([name, { at, size }]) => ({ name, x0: at[0], y0: at[1], x1: at[0] + size[0], y1: at[1] + size[1] }));
  for (const [i, a] of boxes.entries()) {
    assert.ok(a.x0 >= 0 && a.y0 >= 0 && a.x1 <= PICTURE[0] && a.y1 <= PICTURE[1], a.name + ' leaves the picture');
    for (const b of boxes.slice(i + 1)) {
      const apart = Math.max(b.x0 - a.x1, a.x0 - b.x1, b.y0 - a.y1, a.y0 - b.y1);
      assert.ok(apart >= 6, a.name + ' and ' + b.name + ' are ' + apart + ' px apart');
    }
  }
});

test('the room does not import the door, the flights or the village with itself', () => {
  for (const file of ['engine.js', 'shell.js', 'sky.js', 'rig.js']) assert.doesNotMatch(src(file), /^import[^;]*(doorway|flight|village)/m, file);
  assert.doesNotMatch(src('doorway.js') + src('flight.js'), /from '\.\/village/);
});
