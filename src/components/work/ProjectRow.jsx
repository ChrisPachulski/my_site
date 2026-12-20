import { workPath } from '../../lib/router.js';
import { hover } from '../../world/bridge.js';

export default function ProjectRow({ project: p, index: i, wide, isOpen, detailId, onToggle }) {
  return (
    <a
      href={workPath(p.id)}
      id={`case-${p.id}`}
      data-project-id={p.id}
      data-flip={`r:${p.id}`}
      className={`project-row${wide ? ' wide' : ''}${isOpen ? ' expanded' : ''}`}
      role="button"
      aria-expanded={isOpen}
      aria-controls={isOpen ? detailId : undefined}
      onClick={(e) => {
        if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button > 0) return;
        e.preventDefault();
        onToggle(e);
      }}
      onKeyDown={(e) => {
        if (e.key !== ' ') return;
        e.preventDefault();
        onToggle(e);
      }}
      {...hover('projects', 'hover', p.id)}
    >
      <div className="pcover" aria-hidden="true">
        {p.cover && <img src={p.cover} alt="" loading="lazy" decoding="async" width="960" height="600" />}
        <span className="pidx">{String(i+1).padStart(2, '0')}</span>
      </div>
      <div className="pbody">
        <div className="tag">{p.tag}</div>
        <div className="ptitle">{p.title}</div>
        <div className="pabout">
          <p className="pdesc">{p.desc}</p>
          <dl className="pnums">
            {p.metrics.slice(0, wide ? 3 : 2).map((m) => (
              <div key={m.k}><dt>{m.k}</dt><dd>{m.v}</dd></div>
            ))}
          </dl>
        </div>
        <div className="pmeta" aria-hidden="true">
          <span>{isOpen ? 'Close the case study' : 'Open the case study'}</span>
          {p.shots?.length > 0 && <span className="pshots">{p.shots.length} pictures</span>}
          <span className="pchevron">›</span>
        </div>
      </div>
    </a>
  );
}
