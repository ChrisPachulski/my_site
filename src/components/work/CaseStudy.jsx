import ScreenshotGallery from './ScreenshotGallery.jsx';

export default function CaseStudy({ project: p, index: i, next, detailId, onClose, onNext }) {
  const figures = p.metrics.filter(m => !m.summaryOnly);
  return (
    <div
      data-flip={`d:${p.id}`}
      data-unroll={`r:${p.id}`}
      id={detailId}
      className="project-detail"
      role="region"
      aria-label={`${p.title}: details`}
    >
      <div className="block">
        <h3 className="theme-switch-sr">{p.title}</h3>
        <h4>Challenge</h4><p>{p.challenge}</p>
        <h4>My role</h4><p>{p.ownership}</p>
        <h4>Decision</h4><p>{p.decision}</p>
        <h4>Approach</h4><p>{p.solution}</p>
        {p.parts?.map((part) => (
          <p key={part.k} className="part"><strong>{part.k}.</strong> {part.v}</p>
        ))}
        <h4>Stack</h4>
        <div className="stack">{p.stack.map(s => <span key={s}>{s}</span>)}</div>
        {(p.href || p.links) && (
          <div style={{ marginTop: 20, display: 'flex', flexWrap: 'wrap', gap: 12 }}>
            {p.href && <a href={p.href} target="_blank" rel="noopener noreferrer" className="btn mono">Visit ↗</a>}
            {p.links?.map((l) => (/^https?:/.test(l.href)
              ? <a key={l.href} href={l.href} target="_blank" rel="noopener noreferrer" className="btn mono">{l.label} ↗</a>
              : <a key={l.href} href={l.href} className="btn mono">{l.label} →</a>
            ))}
          </div>
        )}
      </div>
      <div className="block">
        <h4>Result</h4><p>{p.result}</p>
        <h4>Limits</h4><p>{p.limitations}</p>
        {figures.length > 0 && (
          <div className="metrics" data-long={figures.some(m => m.v.length > 6) || undefined}>
            {figures.map(m => (
              <div key={m.k}><div className="v">{m.v}</div><div className="k">{m.k}</div></div>
            ))}
          </div>
        )}
      </div>
      {p.shots?.length > 0 && <ScreenshotGallery shots={p.shots} title={p.title} />}
      <div className="project-foot">
        <button type="button" className="btn mono project-foot-close" aria-controls={detailId} onClick={onClose}>
          Close <span className="arrow" aria-hidden="true">↑</span>
        </button>
        {next && (
          <button type="button" className="project-foot-next" onClick={onNext}>
            <span className="project-foot-label">Next case study</span>
            <span className="project-foot-title"><span className="project-foot-n">{String(i + 2).padStart(2, '0')}.</span> {next.title}</span>
            <span className="project-foot-arrow" aria-hidden="true">→</span>
          </button>
        )}
      </div>
    </div>
  );
}
