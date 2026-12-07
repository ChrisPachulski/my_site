import { useEffect, useRef, useState } from 'react';
import { POSTS } from '../../lib/blog.js';
import usePrefersReducedMotion from './usePrefersReducedMotion.js';
import cardLinkProps from './cardLink.js';
import './featured.css';

const TARGET = 208;
const N_NODES = 11;
const WIDTH = 200;
const HEIGHT = 200;

function seededRandom(seed) {
  let s = seed;
  return () => {
    s = (s * 9301 + 49297) % 233280;
    return s / 233280;
  };
}

function initNodes(seed) {
  const rand = seededRandom(seed);
  return Array.from({ length: N_NODES }, (_, i) => ({
    id: i,
    x: 40 + rand() * (WIDTH - 80),
    y: 40 + rand() * (HEIGHT - 80),
    vx: 0,
    vy: 0,
  }));
}

function initEdges(nodes, seed) {
  const rand = seededRandom(seed);
  const edges = [];
  for (let i = 0; i < nodes.length; i++) {
    const connections = 1 + Math.floor(rand() * 2);
    for (let c = 0; c < connections; c++) {
      const j = Math.floor(rand() * nodes.length);
      if (j !== i && !edges.find(e => (e.a === i && e.b === j) || (e.a === j && e.b === i))) {
        edges.push({ a: i, b: j, pulse: rand() });
      }
    }
  }
  return edges;
}

export default function ObsidianWikiCard({ a, onOpen }) {
  const reduced = usePrefersReducedMotion();
  const [hover, setHover] = useState(false);
  const [count, setCount] = useState(0);
  // The simulation's last frame time: each frame re-renders the graph, and the edges' pulse is read
  // from it, so render never asks the clock itself. Still (0) under reduced motion.
  const [frame, setFrame] = useState(0);
  // Mutable graph held in state so the simulation can update node positions in
  // place (no per-frame allocations). Re-seeding swaps the whole graph object.
  const [graph, setGraph] = useState(() => {
    const nodes = initNodes(7);
    return { nodes, edges: initEdges(nodes, 7) };
  });
  const rafRef = useRef(null);
  const cardRef = useRef(null);
  const startedRef = useRef(false);

  // Counter: tick up to TARGET on scroll-into-view
  useEffect(() => {
    if (!cardRef.current) return;
    const io = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting && !startedRef.current) {
          startedRef.current = true;
          if (reduced) { setCount(TARGET); return; }
          const start = performance.now();
          const duration = 1600;
          const step = (now) => {
            const t = Math.min(1, (now - start) / duration);
            const eased = 1 - Math.pow(1 - t, 3);
            setCount(Math.floor(eased * TARGET));
            if (t < 1) requestAnimationFrame(step);
            else setCount(TARGET);
          };
          requestAnimationFrame(step);
        }
      });
    }, { threshold: 0.35 });
    io.observe(cardRef.current);
    return () => io.disconnect();
  }, [reduced]);

  // Force-directed simulation. Mutates the graph object in place and signals
  // React via a single frame-time state, avoiding N+1 node allocations per frame.
  useEffect(() => {
    if (reduced) return;
    let running = true;
    const tick = (now) => {
      if (!running) return;
      const next = graph.nodes;
      const k = 0.015;  // spring
      const rep = 600;  // repulsion strength
      for (const e of graph.edges) {
        const a = next[e.a]; const b = next[e.b];
        const dx = b.x - a.x; const dy = b.y - a.y;
        const dist = Math.max(Math.hypot(dx, dy), 0.001);
        const force = (dist - 55) * k;
        const fx = (dx / dist) * force;
        const fy = (dy / dist) * force;
        a.vx += fx; a.vy += fy;
        b.vx -= fx; b.vy -= fy;
      }
      for (let i = 0; i < next.length; i++) {
        for (let j = i + 1; j < next.length; j++) {
          const a = next[i]; const b = next[j];
          const dx = b.x - a.x; const dy = b.y - a.y;
          const dist = Math.max(Math.hypot(dx, dy), 0.001);
          const force = rep / (dist * dist);
          const fx = (dx / dist) * force;
          const fy = (dy / dist) * force;
          a.vx -= fx; a.vy -= fy;
          b.vx += fx; b.vy += fy;
        }
      }
      for (const n of next) {
        n.vx *= 0.82;
        n.vy *= 0.82;
        n.x += n.vx * 0.5;
        n.y += n.vy * 0.5;
        n.x = Math.max(20, Math.min(WIDTH - 20, n.x));
        n.y = Math.max(20, Math.min(HEIGHT - 20, n.y));
      }
      setFrame(now);
      rafRef.current = requestAnimationFrame(tick);
    };
    rafRef.current = requestAnimationFrame(tick);
    return () => { running = false; cancelAnimationFrame(rafRef.current); };
  }, [reduced, graph]);

  // Hover = re-seed the graph and restart counter: on the pointer's way in, so in the same
  // update that turns hover on.
  const enter = () => {
    setHover(true);
    if (hover) return;
    const newSeed = Math.floor(Math.random() * 1000) + 1;
    const fresh = initNodes(newSeed);
    setGraph({ nodes: fresh, edges: initEdges(fresh, newSeed) });
    if (!reduced) {
      setCount(0);
      startedRef.current = false;
      const start = performance.now();
      const duration = 1100;
      const step = (now) => {
        const t = Math.min(1, (now - start) / duration);
        const eased = 1 - Math.pow(1 - t, 3);
        setCount(Math.floor(eased * TARGET));
        if (t < 1) requestAnimationFrame(step);
        else setCount(TARGET);
      };
      requestAnimationFrame(step);
    }
  };

  return (
    <a
      ref={cardRef}
      className={`featured-tile featured obsidian-wiki-card${hover ? ' is-hover' : ''}`}
      aria-label={`Read: ${a.title}`}
      {...cardLinkProps(a.slug, onOpen)}
      onMouseEnter={enter}
      onMouseLeave={() => setHover(false)}
    >
      <div className="flair-bg">
        <svg viewBox={`0 0 ${WIDTH} ${HEIGHT}`} preserveAspectRatio="xMidYMid meet" aria-hidden="true" className="graph-svg">
          {graph.edges.map((e, i) => {
            const a = graph.nodes[e.a]; const b = graph.nodes[e.b];
            if (!a || !b) return null;
            const pulsed = ((frame / 900) + e.pulse) % 1;
            const opacity = 0.2 + 0.55 * Math.abs(Math.sin(pulsed * Math.PI));
            return <line key={i} x1={a.x} y1={a.y} x2={b.x} y2={b.y} className="graph-edge" style={{ opacity }} />;
          })}
          {graph.nodes.map((n) => (
            <circle key={n.id} cx={n.x} cy={n.y} r="3.5" className="graph-node" />
          ))}
        </svg>
      </div>

      <div className="graph-counter" aria-hidden="true">
        <div className="count-num">{count}</div>
        <div className="count-sub">ARTICLES SURVIVED · FIVE TYPES · ONE STOP HOOK</div>
      </div>

      <div className="badge">{POSTS[0]?.slug === a.slug && 'LATEST · '}{a.date.toUpperCase()}</div>
      <div className="cats">{a.cats}</div>
      <h3>{a.title}</h3>
      <div className="meta">
        <span>{a.date}</span>
        <span>·</span>
        <span>{a.read} read</span>
        <span style={{ marginLeft:'auto', color:'var(--accent)' }}>Traverse ›</span>
      </div>
    </a>
  );
}
