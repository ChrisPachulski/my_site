// Nobody near has a limb out of the cloth it should be under, and the check that says so refuses one that is: world-models/town/near/check-skin.mjs.
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { readdirSync } from 'node:fs';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';

const check = fileURLToPath(new URL('../../world-models/town/near/check-skin.mjs', import.meta.url));
const run = (who, env = {}) => spawnSync(process.execPath, [check, who], { encoding: 'utf8', env: { ...process.env, ...env } });
for (const who of readdirSync(new URL('../../public/world/near/', import.meta.url)).filter((f) => f.endsWith('.near')).map((f) => f.slice(0, -5))) {
  test(`${who} is inside their clothes`, () => { const as = run(who); assert.equal(as.status, 0, as.stdout + as.stderr); });
}
test('an arm turned out of its sleeve is refused', () => { const out = run('talk-b', { OUT: '15' }); assert.equal(out.status, 1, out.stdout + out.stderr); });
test('skin that breaks out through a sleeve at its hem is refused, in what they do alone', () => { const out = run('talk-b', { NOTCH: '25' }); assert.equal(out.status, 1, out.stdout + out.stderr); assert.match(out.stdout, /FAILED skin far out of its cloth .* act, upperarm\.R/); });
