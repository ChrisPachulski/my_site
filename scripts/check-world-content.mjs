// Holds the site's content to what the room can show, at build time: imports src/world/content.js,
// whose check() throws one Error naming every problem (the data, where it lives and the limit it
// breaks). Run by `npm run build` before anything is built, so a content edit the room cannot
// hold fails the deploy instead of dropping the room in every visitor's browser.
//
//   node scripts/check-world-content.mjs
//
// Exits 1 with the FAILED: lines on a problem, 0 with one summary line otherwise.
try {
  const { content } = await import('../src/world/content.js');
  const n = content.counts;
  console.log('world content: ' + n.experience + ' commits, ' + n.education + ' education plaques, ' + n.projects + ' projects, ' + n.posts + ' posts; within the room\'s limits');
} catch (e) {
  console.error(e.message.startsWith('FAILED:') ? e.message : 'FAILED: src/world/content.js did not load: ' + e.message);
  process.exit(1);
}
