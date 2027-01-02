import { useRef, useState } from 'react';
import { filmsOf } from '../content/films.js';
import './films.css';

// The films at the top of an article (src/content/films.js says which). One film is a player. More make
// a row of stills under it: pressing one puts that film in the player and starts it. Nothing is fetched
// of a film until somebody presses play.
export default function Films({ slug }) {
  const films = filmsOf(slug);
  const [now, setNow] = useState(null);
  const [started, setStarted] = useState(false);
  const player = useRef(null);
  const row = useRef(null);
  if (!films.length) return null;
  const film = films.find((f) => f.id === now) ?? films[0];

  const play = (id) => {
    setNow(id);
    setStarted(true);
    // After the commit: the player then holds the film that was pressed.
    requestAnimationFrame(() => {
      const box = player.current;
      if (!box) return;
      if (box.getBoundingClientRect().top < 64) box.scrollIntoView({ block: 'center', behavior: calm() ? 'auto' : 'smooth' });
      box.querySelector('video')?.play().catch(() => {});
    });
  };
  const turn = (way) => row.current?.scrollBy({ left: way * row.current.clientWidth * 0.8, behavior: calm() ? 'auto' : 'smooth' });

  return (
    <section className={films.length > 1 ? 'films films--row' : 'films'} aria-label={films.length > 1 ? 'Films of herdr-world' : 'Film'}>
      <div className="films-player" ref={player}>
        <video key={film.id} src={film.src} poster={film.still} controls={started} playsInline preload="none" aria-label={film.title + ', ' + film.length} />
        {!started && (
          <button type="button" className="films-start" onClick={() => play(film.id)} aria-label={'Play ' + film.title + ', ' + film.length}>
            <span className="films-start-label mono"><span aria-hidden="true">▶</span> {films.length > 1 ? 'See ' + film.title.toLowerCase() : 'Watch the film'} <span className="films-length">{film.length}</span></span>
          </button>
        )}
      </div>
      {films.length > 1 && (
        <>
          <div className="films-bar">
            <p className="films-now mono" aria-live="polite">{film.title} <span className="films-length">{film.length}</span></p>
            <p className="films-count mono">{films.length} films</p>
            <div className="films-turn">
              <button type="button" onClick={() => turn(-1)} aria-label="Earlier films">←</button>
              <button type="button" onClick={() => turn(1)} aria-label="More films">→</button>
            </div>
          </div>
          <ol className="films-row" ref={row}>
            {films.map((f) => (
              <li key={f.id}>
                <button type="button" className="films-pick" aria-current={f.id === film.id ? 'true' : undefined} onClick={() => play(f.id)}>
                  <img src={f.small} alt="" width="480" height="270" loading="lazy" decoding="async" />
                  <span className="films-pick-title">{f.title}</span>
                  <span className="films-length mono">{f.length}</span>
                </button>
              </li>
            ))}
          </ol>
        </>
      )}
    </section>
  );
}
const calm = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches;
