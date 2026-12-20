// Production-only project media stays on the portfolio, outside the public repo.
// Carry the previous release forward before replacing it. A missing or changed
// asset must fail the build so Netlify keeps serving the last reviewed release.
import { createHash } from 'node:crypto';
import { readFile, writeFile, appendFile } from 'node:fs/promises';
import { join } from 'node:path';

const manifestHash = 'ace32e4d56d086a2301d46e2589a37da4f5bcaa1e03e5458a45a3627e7081e85';

async function download(path, expected) {
  const response = await fetch(new URL(path, process.env.URL), {
    redirect: 'error', signal: AbortSignal.timeout(30000),
  });
  if (!response.ok) throw new Error('Portfolio media fetch failed: ' + response.status);
  const bytes = Buffer.from(await response.arrayBuffer());
  if (createHash('sha256').update(bytes).digest('hex') !== expected) {
    throw new Error('Portfolio media differs from the reviewed release');
  }
  await writeFile(join('public', path), bytes);
  return bytes;
}

if (process.env.NETLIFY === 'true' && process.env.CONTEXT === 'production') {
  const data = await download('/portfolio-feature.json', manifestHash);
  const { cover, title, desc, challenge, solution, comparison, images } = JSON.parse(data);
  const { PROJECTS } = await import('../src/content/site.js');
  const project = PROJECTS.find(p => p.cover === cover);
  const example = project?.shots.find(s => s.src === comparison);
  if (!example) throw new Error('Portfolio project or comparison image no longer matches');

  const shots = [];
  for (const { sha256, ...shot } of images) {
    if (!/^\/img\/projects\/[a-z0-9-]+\/[a-z0-9-]+\.webp$/.test(shot.src)) {
      throw new Error('Invalid portfolio image path');
    }
    await download(shot.src, sha256);
    shots.push(shot);
  }

  // Only modify the disposable Netlify checkout. The server renderer and the
  // client must see identical content, including when the list is re-exported.
  const site = 'src/content/site.js';
  const file = (await readFile(site, 'utf8')).includes('export const PROJECTS =')
    ? site : 'src/content/projects.js';
  const source = await readFile(file, 'utf8');
  if (!source.includes('export const PROJECTS =')) throw new Error('Cannot locate project data');
  const marker = '// Generated production portfolio feature';
  if (!source.includes(marker)) {
    const metrics = project.metrics.map(m => m.k === 'Real programs run' ? { ...m, k: 'Public examples' } : m);
    const others = project.shots.filter(s => s !== example && !shots.some(x => x.src === s.src));
    const fields = { title, desc, challenge, solution, metrics, shots: [...shots, example, ...others] };
    await appendFile(file, '\n' + marker + '\n'
      + 'Object.assign(PROJECTS.find(p => p.cover === ' + JSON.stringify(cover) + '), '
      + JSON.stringify(fields) + ');\n');
  }
}
