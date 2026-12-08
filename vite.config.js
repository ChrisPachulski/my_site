import { readdirSync } from 'node:fs'
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { writingPrerender } from './scripts/prerender-writing.mjs'

// The room's modelled props, by name: public/world/models is the one list. The engine starts every
// one at once (__WORLD_MODELS__, rig.warmModels), and the head guess below preloads them.
const WORLD_MODELS = readdirSync(new URL('./public/world/models', import.meta.url))
  .filter((f) => f.endsWith('.glb'))
  .map((f) => f.slice(0, -'.glb'.length))
  .sort()

// The room's split layout before the first paint (src/components/World.jsx, src/world/world.css):
// on the home page, where World.jsx will most likely choose the live room (the same media queries,
// and a WebGL2 context without a major performance caveat, the same probe), <html> gets
// data-world-split at once, so the page is laid out in its column
// from the start instead of moving there when the room is ready. World.jsx checks again and takes
// the attribute away, keeping the visitor's place, when the room is not to be (or fails). Keep the queries in step with QUERIES in World.jsx.
// When the guess is yes it also preloads what the room needs, at low priority so the page's own CSS
// and JS come first: the room's chunks and the walk HUD's CSS (named from the build's bundle) and
// every model. PRELOADS is filled at build; in dev it stays empty. crossorigin matches how each is
// fetched later: Vite's preload helper and import() for the chunks and CSS, three's FileLoader
// (mode cors, credentials same-origin) for the models.
const PRELOADS = '/*world-preloads*/[]'
const SPLIT_GUESS = `<script>
      (function () {
        var m = function (q) { return window.matchMedia(q).matches; };
        if (location.pathname !== '/' || !m('(min-width: 1040px)') || !m('(pointer: fine)') || m('(prefers-reduced-motion: reduce)') || m('(forced-colors: active)')) return;
        try {
          var gl = document.createElement('canvas').getContext('webgl2', { failIfMajorPerformanceCaveat: true });
          if (!gl) return;
          var lose = gl.getExtension('WEBGL_lose_context');
          if (lose) lose.loseContext();
          document.documentElement.setAttribute('data-world-split', '');
          var p = ${PRELOADS};
          for (var i = 0; i < p.length; i++) {
            var l = document.createElement('link');
            l.rel = p[i][0];
            if (p[i][1]) l.as = p[i][1];
            l.href = p[i][2];
            l.crossOrigin = 'anonymous';
            l.fetchPriority = 'low';
            document.head.appendChild(l);
          }
        } catch (e) { /* no WebGL2: today's layout */ }
      })();
    </script>`
// The chunks the live room needs, by chunk name (the lazy imports' file names in App.jsx,
// World.jsx, rig.js and Hero.jsx; three is the group below). A rename that drops one fails the build rather than the preload.
const ROOM_CHUNKS = ['World', 'engine', 'three', 'GLTFLoader', 'WalkHud']
const splitGuess = () => {
  let base = '/'
  return {
    name: 'world-split-guess',
    configResolved: (config) => { base = config.base },
    // After Vite's own transform, so in a build ctx.bundle holds the hashed file names.
    transformIndexHtml: (html, ctx) => {
      const list = []
      if (ctx.bundle) {
        const chunks = Object.values(ctx.bundle).filter((c) => c.type === 'chunk')
        for (const name of ROOM_CHUNKS) {
          const found = chunks.filter((c) => c.name === name)
          if (found.length !== 1) throw new Error(`world-split-guess: expected one chunk named ${name}, found ${found.length}`)
          list.push(['modulepreload', '', base + found[0].fileName])
          if (name === 'WalkHud') {
            const css = [...(found[0].viteMetadata?.importedCss ?? [])]
            if (!css.length) throw new Error('world-split-guess: the WalkHud chunk imports no CSS')
            for (const f of css) list.push(['preload', 'style', base + f])
          }
        }
        for (const m of WORLD_MODELS) list.push(['preload', 'fetch', base + 'world/models/' + m + '.glb'])
      }
      return html.replace('<head>', () => '<head>\n    ' + SPLIT_GUESS.replace(PRELOADS, () => JSON.stringify(list)))
    },
  }
}

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(), splitGuess(), writingPrerender()],
  define: { __WORLD_MODELS__: JSON.stringify(WORLD_MODELS) },
  build: {
    rolldownOptions: {
      output: {
        // three in a chunk of its own: only the room's engine imports it, so it is fetched only
        // when the live room is, and it stays cached when the scene changes. The loaders and
        // utilities under three/examples/jsm are left out of it: rig.loadModel imports GLTFLoader
        // dynamically, so it lands in its own chunk, fetched with the first modelled prop.
        //
        // The page's shared modules in one chunk: React, the bridge, the site's content and the
        // catalog are imported by the page and by the room's lazy chunks alike, and left to
        // automatic splitting they came out as five small eager chunks (about 1.3 kB gzip more
        // than one, every request extra). Grouped, the page loads index and this chunk.
        codeSplitting: {
          groups: [
            { name: 'three', test: /node_modules[\\/]three[\\/](?!examples[\\/]jsm[\\/](loaders|utils)[\\/])/ },
            { name: 'page', test: /node_modules[\\/](react|react-dom|scheduler)[\\/]|src[\\/](world[\\/]bridge|content[\\/](card|site)|lib[\\/](catalog|topics))\.js|preload-helper|rolldown[:\\/]runtime/ },
          ],
        },
      },
    },
  },
})
