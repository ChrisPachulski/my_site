import './flagship.css';

export default function FlagshipStory({ story }) {
  const [before, after] = story.title.split(story.pivot);
  return (
    <article className="flagship">
      <a href="/#portfolio">← All work</a>
      <header>
        <p className="flagship-label">{story.label}</p>
        <h1>{before}<em>{story.pivot}</em>{after}</h1>
        <p>{story.desc}</p>
      </header>
      <p>{story.body}</p>
      <figure>
        <figcaption className="flagship-label">{story.caption}</figcaption>
        <ol role="list">
          {story.steps.map(([name, detail], i) => (
            <li key={name}>
              <strong><span aria-hidden="true">0{i + 1}</span> {name}</strong>
              {detail}
            </li>
          ))}
        </ol>
        {story.example && <p className="flagship-source"><strong>Hypothetical check. </strong>{story.example}</p>}
      </figure>
      <h2>{story.question}<em>{story.emphasis}</em></h2>
      <p>{story.answer}</p>
      <p className="flagship-source">{story.evidence}</p>
      <a href={story.link.href}>{story.link.label} →</a>
      <nav aria-label="More work">
        <a href="/work/evergreen/">Evergreen · How the benchmark leaked its answers →</a>
        <a href="/#contact">Contact Chris →</a>
      </nav>
    </article>
  );
}
