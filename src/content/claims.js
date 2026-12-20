// A source lets an editor trace the statement. Checking it does not verify the
// employer's or venture's figures. Account dates describe scope, not audit dates.
const claim = (value, unit, period, id, source = 'author-reported') => ({
  value, unit, period, href: '/work/' + id + '/', source,
});
const evergreen = (value, unit) => claim(value, unit, 'December 2026', 'evergreen', 'src/content/blog/The-Answer-Key-Was-in-the-ID-Evergreen-Benchmark.md');

export const CLAIMS = {
  packages: claim('14', 'installable Python packages', 'Wizards, December 2026', 'data-platform'),
  servers: claim('7', 'MCP servers', 'Wizards, December 2026', 'data-platform'),
  metros: claim('38', 'metros in the study panel', 'Wizards', 'data-platform'),
  revenue: claim('$1.2M', 'annual revenue', 'MTGBAN, 2017–2025', 'mtgban'),
  marketplaces: claim('20+', 'marketplaces', 'MTGBAN, 2017–2025', 'mtgban'),
  customers: claim('500+', 'paying subscribers', 'MTGBAN, 2017–2025', 'mtgban'),
  pairs: { ...claim('~2,100', 'benchmark pairs', 'December 2026', 'evergreen', 'src/content/blog/The-Answer-Key-Was-in-the-ID-Evergreen-Benchmark.md'), compact: '2.1K' },
  rust: evergreen('0.65', 'Rust F1 at 10% drift'),
  python: evergreen('0.52', 'Python F1 at 10% drift'),
  votes: evergreen('5,544', 'clean screening votes'),
  machines: claim('5', 'machines', 'December 2026', 'herdr-world', 'src/content/blog/Every-Workspace-Is-a-Spaceship-Herdr-World.md'),
  criteria: claim('10', 'convergence criteria', 'December 2026', 'research-loop', 'public/img/projects/research-loop/dec19-02-criteria.webp'),
};
