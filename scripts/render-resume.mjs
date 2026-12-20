// Rebuild the public PDF using local fonts. Keep the earlier PDF and DOCX intact.
import { chromium } from '@playwright/test';
import { readFileSync, writeFileSync } from 'node:fs';
import { EXPERIENCE, EDUCATION, CONTACT } from '../src/content/site.js';
import { CLAIMS } from '../src/content/claims.js';

const target = new URL('../public/cv/Chris_Pachulski_Agent_Systems.pdf', import.meta.url);
const site = 'https://chrispachulski.com';
const font = path => readFileSync(new URL(import.meta.resolve(path))).toString('base64');
const esc = text => text.replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;');
const link = (id, name) => `<a href="${site}/work/${id}/">${esc(name)}</a>`;
const role = entry => `<section>
  <h3><span>${esc(entry.role)} <b>|</b> ${esc(entry.company)}</span><small>${esc(entry.time)}</small></h3>
  <ul>${entry.bullets.map(({t}) => `<li>${esc(t)}</li>`).join('')}</ul>
</section>`;
const contacts = CONTACT.facts.map(f => `<a href="${esc(f.href)}">${esc(f.v)}</a>`);
const html = `<!doctype html><html lang="en"><meta charset="utf-8">
<title>Christopher Pachulski | Agent Systems &amp; Data Platforms</title>
<style>
@font-face{font-family:Inter; font-weight:100 900; src:url(data:font/woff2;base64,${font('@fontsource-variable/inter-tight/files/inter-tight-latin-wght-normal.woff2')})}
@page{size:letter;margin:0}
*{box-sizing:border-box;margin:0}
body{font:10.65pt/1.28 Inter,sans-serif;color:#192335;print-color-adjust:exact}
article{width:8.5in;height:11in;padding:29pt 36pt;display:flex;flex-direction:column;break-after:page}
article:last-child{break-after:auto;font-size:11pt;line-height:1.34}
h1{font-size:22pt;line-height:1.1}
header,footer,h3{display:flex;justify-content:space-between;align-items:baseline;gap:6pt}
address{font:10pt/1.5 Inter;margin:4pt 0 8pt;display:flex;justify-content:space-between}
a,h2,b{color:#284983}
a{text-underline-offset:2pt;text-decoration-thickness:.55pt}
h2{letter-spacing:.65pt;font-size:10pt;text-transform:uppercase;border-bottom:1pt solid #5b7293;padding-bottom:3pt;margin:10pt 0 5pt}
h3{font-size:11pt;font-weight:680}
small,footer{color:#3f506b;font-size:9.7pt;font-weight:480;white-space:nowrap}
strong{font-weight:600}
ul{padding-left:13pt;margin-top:2pt}
li::marker{color:#284983}
li+li{margin-top:1.5pt}
section+section{margin-top:6pt}
article+article h2{margin-top:15pt}
article+article p+p{margin-top:8pt}
footer{border-top:.6pt solid #9aaabb;padding-top:5pt;margin-top:auto}
</style>
<article><main>
<header><h1>Christopher Pachulski</h1><span>Seattle, WA · Remote US</span></header>
<strong>Agent Systems &amp; Data Platforms · Analytics Engineering</strong>
<address>${contacts[0]}<a href="${site}/">chrispachulski.com</a>${contacts.slice(1).join('')}</address>
<p>I started in pricing and have spent seven years working on the data behind business decisions. Since December 2025, I’ve worked exclusively through AI agents. For a research question, I’ll have one agent run the analysis and ask another to reproduce it without seeing the first answer.</p>
<h2>Experience</h2>
${EXPERIENCE.map(role).join('')}
</main><footer><a href="${site}/work/data-platform/">How I check the weekly review numbers</a><span>1 / 2</span></footer></article>
<article><main>
<header><strong>Christopher Pachulski</strong><a href="${site}/">chrispachulski.com</a></header>
<h2>Selected projects</h2>
<p><strong><a href="${site}/writing/the-gate-wins/">Starforge</a></strong> · I took merge rights away from my coding loop. Before a run, Starforge backs out the code from a previous fix in a throwaway checkout. If the tests still pass, I want to know why. An agent can open a pull request. A person has to merge it.</p>
<p><strong>${link('evergreen','Evergreen')}</strong> · I published scores for a tool that checks documentation against code. Then I asked Codex to audit the benchmark. The IDs I’d sent the judge ended in “-old” or “-new”. I withdrew the scores. At 10% drift the rescored runs put F1 at ${CLAIMS.rust.value} for Rust and ${CLAIMS.python.value} for Python.</p>
<p><strong>${link('x-bookmarks','claude-sync and x-bookmarks')}</strong> · How much of a paper did the agent actually read? I checked the transcripts. Of 445 papers, the agents had judged 246 on the title and a line or two. I keep the source text and check how much reached the model.</p>
<p><strong>${link('research-loop','Research loop')}</strong> · One analysis met all ten stopping criteria after seven iterations. The audit still turned up seven gaps in the replication and 20 assumptions I needed to justify. That’s why the run stays marked unreviewed until a person signs off.</p>
<p><strong>${link('herdr-world','Herdr World')}</strong> · My coding agents run on ${CLAIMS.machines.value} machines. I wanted to see which one needed an answer from me. Each workspace gets a ship in a hangar. A question appears over the ship and one key takes me to the session.</p>
<p><strong>${link('recask','Recask')}</strong> · I wanted to run Apple silicon programs on an Intel Mac. To check the translation, I asked for a comparison with a native build using the same SQLite script. The output matched byte for byte. The translated run took about 1.5 times as long.</p>
<p><strong>${link('mortgage-ops','Mortgage Ops')}</strong> · I let the agent collect the inputs for a mortgage comparison and explain the results. All nine modes send the arithmetic to a calculator.</p>
<p><strong>${link('emerald-exchange','The Emerald Exchange')}</strong> · My family had five interfaces between them and a movie. My brief to the agents was simple. Pick a title with the Apple TV remote and press Watch. Apple rejected the app in September. Version 1.0 went live in December 2026.</p>
<h2>Venture</h2>
<h3><span>Co-founder <b>|</b> ${link('mtgban','MTGBAN LLC')}</span><small>2017 to 2025</small></h3>
<p>I designed the BigQuery warehouse for a Magic pricing service. We compared prices across ${CLAIMS.marketplaces.value} marketplaces and six trading card games. The business served ${CLAIMS.customers.value} paying subscribers and reached ${CLAIMS.revenue.value} in annual revenue.</p>
<h2>Education and writing</h2>
${EDUCATION.map(r => `<h3><span>${r.time === '2019' ? 'MBA, Data Analytics, Hofstra University' : esc(r.role) + ', ' + esc(r.company)}</span><small>${esc(r.time)}</small></h3>`).join('')}
<p><a href="${site}/writing/unprovable-competence/">Unprovable Competence</a> · What can you tell about someone’s understanding from work they did with an AI agent?</p>
<h2>Tools used across these projects</h2>
<p>Claude Code, Codex, MCP, GitHub Actions, Playwright, Python, SQL, R, Bash, TypeScript, Snowflake, Databricks, BigQuery, ClickHouse, PostgreSQL, DuckDB, Airflow, Docker and Looker.</p>
</main><footer><a href="${site}/#portfolio">Project screenshots and supporting work</a><span>2 / 2</span></footer></article></html>`;

const browser = await chromium.launch();
try {
  const page = await browser.newPage({ offline: true });
  await page.setContent(html);
  await page.evaluate(() => document.fonts.ready);
  const gaps = await page.evaluate(() => [...document.querySelectorAll('article')].map(sheet => {
    const [body, footer] = sheet.children;
    return sheet.getBoundingClientRect().bottom - body.getBoundingClientRect().bottom
      - parseFloat(getComputedStyle(sheet).paddingBottom) - footer.getBoundingClientRect().height;
  }));
  if (gaps.some(n => n < 9)) throw new Error('Review résumé layout, footer gaps in px: ' + gaps);
  writeFileSync(target, await page.pdf({ preferCSSPageSize: true, printBackground: true, tagged: true }));
  console.log('Rendered résumé, footer gaps in px:', gaps);
} finally {
  await browser.close();
}
