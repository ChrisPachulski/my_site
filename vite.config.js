import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { writingPrerender } from './scripts/prerender-writing.mjs'

// The room's split layout before the first paint (src/components/World.jsx, src/world/world.css):
// on the home page, where World.jsx will most likely choose the live room (the same media queries,
// and a WebGL2 context without a major performance caveat, the same probe), <html> gets
// data-world-split at once, so the page is laid out in its column
// from the start instead of moving there when the room is ready. World.jsx checks again and takes
// the attribute away, keeping the visitor's place, when the room is not to be (or fails). Keep the queries in step with QUERIES in World.jsx.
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
        } catch (e) { /* no WebGL2: today's layout */ }
      })();
    </script>`
const splitGuess = () => ({
  name: 'world-split-guess',
  transformIndexHtml: (html) => html.replace('<head>', '<head>\n    ' + SPLIT_GUESS),
})

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(), splitGuess(), writingPrerender()],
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
