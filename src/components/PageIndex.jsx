import { CLAIMS } from '../content/claims.js';
import './evidence.css';

// One link per story. The icons are decorative, never measurements of performance.
const stories = [
  {
    name: 'Evergreen', href: CLAIMS.pairs.href,
    detail: 'Why I withdrew the scores.',
    icon: <><path d="M4 7h8M4 12h5M4 17h6"/><circle cx="17" cy="10" r="4"/><path d="m20 13 3 4"/></>,
  },
  {
    name: 'Weekly review', href: CLAIMS.packages.href,
    detail: `From warehouse to slide deck.`,
    icon: <><ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v13c0 4 16 4 16 0V5M4 11c0 4 16 4 16 0"/></>,
  },
  {
    name: 'Herdr World', href: CLAIMS.machines.href,
    detail: `${CLAIMS.machines.value} machines. Which agent needs me?`,
    icon: <><rect x="2" y="3" width="20" height="14" rx="2"/><path d="M8 21h8M12 17v4M6 7l3 3-3 3m6 0h5"/></>,
  },
];

export default function PageIndex() {
  return (
    <nav className="page-index hero-evidence" aria-label="Selected work">
      {stories.map(({ href, icon, name, detail }) => (
        <a className="pi-cell" href={href} key={href}>
          <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" aria-hidden="true">{icon}</svg>
          <span className="pi-label">{name}</span>
          <span className="pi-what">{detail}</span>
        </a>
      ))}
    </nav>
  );
}
