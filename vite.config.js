import { existsSync, readdirSync, readFileSync, realpathSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { createHash } from 'node:crypto'
import { execFileSync } from 'node:child_process'
import process from 'node:process'
import { packed } from './scripts/village/packed.mjs'
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { LIVE_MEDIA } from './src/world/eligibility.js'
import { terse } from './src/world/terse.js'
import { shadersBare } from './scripts/bare-shaders.mjs'
import { writingPrerender } from './scripts/prerender-writing.mjs'

const ROOT = fileURLToPath(new URL('.', import.meta.url))
const MODULES = fileURLToPath(new URL('./node_modules', import.meta.url))

// The room's modelled props, by name: public/world/models is the one list. The engine starts every
// one at once (__WORLD_MODELS__, rig.warmModels), and the head guess below preloads them.
const MODELS_DIR = new URL('./public/world/models/', import.meta.url)
const WORLD_MODELS = readdirSync(MODELS_DIR)
  .filter((f) => f.endsWith('.glb'))
  .map((f) => f.slice(0, -'.glb'.length))
  .sort()

// The village's (src/world/village/), read the same way: public/world/village is the one list. They are
// fetched when walk mode is first entered (__VILLAGE_MODELS__, village/index.js), never preloaded.
const VILLAGE_DIR = new URL('./public/world/village/', import.meta.url)
const VILLAGE_MODELS = (existsSync(VILLAGE_DIR) ? readdirSync(VILLAGE_DIR) : [])
  .filter((f) => f.endsWith('.glb'))
  .map((f) => f.slice(0, -'.glb'.length))
  .sort()

// Who has a body of their own (src/world/village/near.js): public/world/near is the one list, by the figure's own id. It takes both files, the whole one and the light one: tests/unit/near-sealed.test.mjs refuses a .near without its .light.
const NEAR_DIR = new URL('./public/world/near/', import.meta.url)
const NEAR_PEOPLE = (existsSync(NEAR_DIR) ? readdirSync(NEAR_DIR) : [])
  .filter((f, _, all) => f.endsWith('.near') && all.includes(f.slice(0, -'.near'.length) + '.light'))
  .map((f) => f.slice(0, -'.near'.length))
  .sort()
// The dogs' fur (src/world/village/fur.js), fetched once the town stands.
const FUR_DIR = new URL('./public/world/fur/', import.meta.url)
const FUR_MODELS = (existsSync(FUR_DIR) ? readdirSync(FUR_DIR) : []).filter((f) => f.endsWith('.glb')).map((f) => f.slice(0, -'.glb'.length)).sort()

// The models gzipped for a build: Netlify serves a .glb as application/octet-stream with no content
// encoding (1.1 MB of them; gzip makes about 0.23 MB). Each is named by a hash of its gzipped
// bytes under assets/, which netlify.toml caches for a year as immutable. rig.js fetches these and
// gunzips them itself; the raw files stay in public/world/models (copied to dist/world/models) as
// the fallback when that fails. Built only for 'vite build'; dev serves the raw files.
// The village's are written shorter first (src/world/terse.js), the same model to the last number.
const gzModels = (names, dir, prefix = '') => Object.fromEntries(names.map((name) => {
  const { buffer } = new Uint8Array(readFileSync(new URL(name + '.glb', dir)))
  const source = packed(new Uint8Array((prefix && terse(buffer)) || buffer))
  const hash = createHash('sha256').update(source).digest('hex').slice(0, 8)
  return [name, { fileName: `assets/models/${prefix}${name}-${hash}.glb.gz`, source }]
}))

// The room's split layout before the first paint (src/components/World.jsx, src/world/world.css):
// on the home page, where World.jsx will most likely choose the live room (the same media queries,
// and a WebGL2 context without a major performance caveat, the same probe), <html> gets
// data-world-split at once, so the page is laid out in its column
// from the start instead of moving there when the room is ready. World.jsx checks again and takes
// the attribute away, keeping the visitor's place, when the room is not to be (or fails).
// When the guess is yes it also preloads what the room needs, at low priority so the page's own CSS
// and JS come first: the room's chunks and the walk HUD's CSS (named from the build's bundle) and
// every model (the gzipped files). PRELOADS is filled at build; in dev it stays empty. crossorigin
// matches how each is fetched later: Vite's preload helper and import() for the chunks and CSS,
// rig.js's plain fetch (mode cors, credentials same-origin) for the models.
const PRELOADS = '/*world-preloads*/[]'
const SPLIT_GUESS = `<script>
      (function () {
        if (location.pathname !== '/' || !window.matchMedia(${JSON.stringify(LIVE_MEDIA)}).matches) return;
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
const splitGuess = (modelUrls) => {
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
        for (const m of WORLD_MODELS) list.push(['preload', 'fetch', base + modelUrls[m]])
      }
      return html.replace('<head>', () => '<head>\n    ' + SPLIT_GUESS.replace(PRELOADS, () => JSON.stringify(list)))
    },
  }
}

// Emits the gzipped models into the client build only: the SSR build ('npm run build' runs it
// first, into dist-ssr) gets none.
const worldModelsGz = (gz) => ({
  name: 'world-models-gz',
  apply: 'build',
  generateBundle() {
    if (this.environment.config.consumer !== 'client') return
    for (const { fileName, source } of gz.flatMap((set) => Object.values(set))) this.emitFile({ type: 'asset', fileName, source })
  },
})

// Which commit a built page came from, as <meta name="build" content="<sha>"> at the end of <head>
// (after the guess script, which stays first). The model file names no longer tell: Netlify's Node
// gzips them to other bytes than a local build. COMMIT_REF is the sha Netlify's build sets; else
// 'git rev-parse HEAD' here; else 'unknown' (a failing git never fails the build). Build only. The
// prerendered pages are made from dist/index.html and keep it (prerender-writing.mjs rewrites only
// its own tags).
const buildSha = () => {
  if (process.env.COMMIT_REF) return process.env.COMMIT_REF
  try {
    return execFileSync('git', ['rev-parse', 'HEAD'], { cwd: fileURLToPath(new URL('.', import.meta.url)), stdio: ['ignore', 'pipe', 'ignore'] }).toString().trim() || 'unknown'
  } catch {
    return 'unknown'
  }
}
const buildStamp = (sha) => ({
  name: 'build-stamp',
  apply: 'build',
  transformIndexHtml: () => [{ tag: 'meta', attrs: { name: 'build', content: sha }, injectTo: 'head' }],
})

// https://vite.dev/config/
export default defineConfig(({ command }) => {
  const gz = command === 'build' ? gzModels(WORLD_MODELS, MODELS_DIR) : null
  const gzVillage = command === 'build' ? gzModels(VILLAGE_MODELS, VILLAGE_DIR, 'village-') : null
  const gzFur = command === 'build' ? gzModels(FUR_MODELS, FUR_DIR) : null
  // name -> URL path under base that rig.js fetches: the gzipped file in a build, the raw one in dev.
  const modelUrls = Object.fromEntries(WORLD_MODELS.map((name) => [name, gz ? gz[name].fileName : `world/models/${name}.glb`]))
  const villageUrls = Object.fromEntries(VILLAGE_MODELS.map((name) => [name, gzVillage ? gzVillage[name].fileName : `world/village/${name}.glb`]))
  return {
    plugins: [react(), shadersBare(), splitGuess(modelUrls), ...(gz ? [worldModelsGz([gz, gzVillage, gzFur]), buildStamp(buildSha())] : []), writingPrerender()],
    define: { __WORLD_MODELS__: JSON.stringify(modelUrls), __NEAR_PEOPLE__: JSON.stringify(NEAR_PEOPLE), __VILLAGE_MODELS__: JSON.stringify(villageUrls), __FUR_MODELS__: JSON.stringify(Object.fromEntries(FUR_MODELS.map((name) => [name, gzFur ? gzFur[name].fileName : `world/fur/${name}.glb`]))) },
    // A worktree may link node_modules from another checkout: the dev server may read the fonts' real
    // files there too (render-world-stills.mjs does the same).
    server: { fs: { allow: [ROOT, ...(existsSync(MODULES) ? [realpathSync(MODULES)] : [])] } },
    // And its own cache of prebundled dependencies there, named for this checkout: several worktrees' dev servers on one
    // cache rebuilt it under each other, and their pages answered 504.
    ...(existsSync(MODULES) && realpathSync(MODULES) !== MODULES.replace(/\/$/, '') ? { cacheDir: realpathSync(MODULES) + '/.vite-' + createHash('sha256').update(ROOT).digest('hex').slice(0, 8) } : {}),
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
  }
})
