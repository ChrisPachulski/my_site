import cardLinkProps from './cardLink.js';
import './featured.css';

export default function EvergreenCard({ a, onOpen }) {
  return (
    <a className="featured-tile featured evergreen-card" {...cardLinkProps(a.slug, onOpen)}>
      <div className="badge">Audit</div>
      <div className="cats">{a.cats}</div>
      <h3>The Answer Key Was in the <em>ID</em></h3>
      <code aria-hidden="true">Console.pager#240<mark>-old</mark></code>
      <p>A Codex audit caught the clue I’d left in every prompt. I had to withdraw the scores.</p>
      <div className="meta">
        <span>{a.date}</span>
        <span>{a.read} read</span>
        <span>See the leak →</span>
      </div>
    </a>
  );
}
