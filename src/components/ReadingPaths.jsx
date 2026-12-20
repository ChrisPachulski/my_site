import cardLinkProps from './featured/cardLink.js';
import { paths } from '../content/reading.js';
import './reading-paths.css';

export default function ReadingPaths({ onOpen }) {
  return (
    <details className="reading-paths">
      <summary>Where to start <span>· Two reads per topic</span></summary>
      <ul>
        {paths.map(([topic, first, label, next, more]) => (
          <li key={topic}>
            <strong>{topic}</strong>
            <div>
              <a {...cardLinkProps(first, onOpen)}>{label}</a>
              <span aria-hidden="true"> → </span>
              <a {...cardLinkProps(next, onOpen)}>{more}</a>
            </div>
          </li>
        ))}
      </ul>
    </details>
  );
}
