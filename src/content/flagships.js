import { CLAIMS } from './claims.js';

// These accounts link the résumé and the historical feature to the portfolio.
// Neither is an extra project in the room's ten-project exhibit.
export const FLAGSHIPS = [
  {
    id: 'data-platform',
    label: 'Wizards of the Coast · Senior Economic Analyst',
    title: 'Can I trace that slide back to the warehouse?',
    pivot: 'trace',
    desc: 'I own the Square point-of-sale pipeline for Magic: The Gathering and competing card games, from the first transaction through product tagging, weighting and reporting.',
    body: `If the deck and the warehouse disagree, I need to be able to rerun the calculation. The analysis runs on ${CLAIMS.packages.value} Python packages and ${CLAIMS.servers.value} MCP servers over Snowflake and Databricks.`,
    caption: 'Weekly review · simplified flow',
    steps: [
      ['Read', 'Warehouse data mirrored in Parquet'],
      ['Reconcile', 'Compare against published figures'],
      ['Present', 'Fill the deck from the same reads'],
    ],
    example: 'Say a sale lands under the wrong game. The total can still match while the game breakdown is wrong. That’s why I’d check both.',
    question: 'What can an agent ',
    emphasis: 'challenge?',
    answer: `For a study across ${CLAIMS.metros.value} metro areas, I used my research loop and validator to investigate whether mass-market sales came at the expense of hobby stores. I ask a second agent to replicate the analysis without seeing the first answer. I keep the result marked unreviewed until a person signs off.`,
    evidence: 'This is my account of the work. The public write-up covers the method. The study data and findings stay private.',
    link: { href: '/writing/autonomous-research-loop/', label: 'Read how I assign the research and the review' },
  },
  {
    id: 'mtgban',
    label: 'MTGBAN · Co-founder · 2017–2025',
    title: 'We built a business on the gap between two prices.',
    pivot: 'gap',
    desc: 'A Magic card can have a different price in every store. If you’re trying to decide whether to buy or sell, which prices are worth comparing?',
    body: `I designed the BigQuery warehouse for prices across ${CLAIMS.marketplaces.value} marketplaces and six trading card games. The price history let us look at how an offer changed over time.`,
    caption: 'MTGBAN · pricing pipeline',
    steps: [
      ['Collect', 'Listings from marketplaces'],
      ['Compare', 'Price history and forecasts'],
      ['Publish', 'Dashboard and subscriber alerts'],
    ],
    question: 'What did people ',
    emphasis: 'pay for?',
    answer: `${CLAIMS.customers.value} paying subscribers used our pricing data to buy, sell and hedge across marketplaces. The business reached ${CLAIMS.revenue.value} in annual revenue.`,
    evidence: 'I’m reporting those figures as a co-founder. My 2022 field note walks through one part of the operation, the scripts that updated our reporting.',
    link: { href: '/writing/mtgban-newspaper-updater/', label: 'Inspect the newspaper updater and its R scripts' },
  },
];
