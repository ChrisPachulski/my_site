import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';

export const manifestHash = 'ace32e4d56d086a2301d46e2589a37da4f5bcaa1e03e5458a45a3627e7081e85';
export const digest = bytes => createHash('sha256').update(bytes).digest('hex');

// The production case study must actually display both reviewed images.
export function verifyFeature(dist, projects) {
  const data = readFileSync(join(dist, 'portfolio-feature.json'));
  if (digest(data) !== manifestHash) throw new Error('Unreviewed portfolio manifest');
  const feature = JSON.parse(data);
  const project = projects.find(p => p.cover === feature.cover);
  if (project?.title !== feature.title) throw new Error('Missing production feature');
  const html = readFileSync(join(dist, 'work', project.id, 'index.html'), 'utf8');
  for (const [index, image] of feature.images.entries()) {
    if (project.shots[index]?.src !== image.src || !html.includes('src="' + image.src + '"')
        || digest(readFileSync(join(dist, image.src))) !== image.sha256) {
      throw new Error('Missing or changed production screenshot');
    }
  }
  return feature;
}
