// The resolution that follows the frames: while the visitor moves or looks round and the card is slow for a while, the picture is drawn with
// fewer pixels, and at rest with all of them again. engine.js asks next() before each frame and tells took() what a frame cost; README.md, "The
// resolution follows the frames". Nothing is imported here, so that tests/unit/steady.test.mjs can walk it through.
export const STEPS = [2, 1.75, 1.5];              // device pixels to a CSS pixel. No lower: at 1.5 a cornice still has its teeth. A screen of fewer has no steps
export const SLOW_MS = 16;                        // the card's middle frame over this, and the picture gives way
const BEAT_MS = 18;                               // and only where frames are missed for it, by the time between them: a card that has time on its hands
const PAUSE_MS = 50;                              // slows its clock until a frame takes just what the screen allows. More than this between two is the visitor's pause
export const CLEAR_MS = 11.5;                     // and up again only where a frame of the next step would take less than this
const SPAN_MS = 400;                              // what "for a while" is: the frames looked at reach back this far, and are LEAST at the fewest
const LEAST = 6;
const MOST = 40;                                  // and no more than these, the newest
const REST_MS = 300;                              // the view has stood this long: all the pixels
const AGAIN_MS = 120;                             // and moved this long: back to the step it had come to
export const DOWN_MS = 3000;                      // but this long at the least from one time down to the next, or who walks and stands by turns sees it flicker
const CALM_MS = 1500;                             // after a start, a new size or another register: what is drawn for the first time is no measure
const UP_MS = 2000;                               // clear for this long before a step up, twice as long after one that did not hold (HELD_MS), to UP_MOST
const HELD_MS = 10000;
const UP_MOST = 32000;

const middle = (list) => [...list].sort((a, b) => a - b)[list.length >> 1];

export function createSteady() {
  let steps = [1];
  let at = 0;                                                        // the step come to, an index of steps
  let ratio = 1;                                                     // and what is drawn with now
  let seen = [];                                                     // [when, ms] of the frames that count
  let movedAt = -Infinity;
  let since = 0;                                                     // when the move under way began
  let calm = -Infinity;                                              // nothing counts before this
  let clear = null;                                                  // since when there has been room for a step up
  let wait = UP_MS;
  let rose = -Infinity;
  let held = null;
  let fell = -Infinity;                                              // when it last went down
  const forget = (now) => {
    seen = [];
    clear = null;
    calm = now + CALM_MS;
  };
  return {
    get ratio() { return ratio; },
    get steps() { return steps.length; },
    // The screen's own ratio, the most there is.
    screen(top, now) {
      steps = [top, ...STEPS.filter((s) => s < top && top >= STEPS[0])];
      at = 0;
      ratio = top;
      forget(now);
    },
    forget,
    // Held at a ratio, for pictures and timings that are compared; null: let go.
    get held() { return held; },
    hold(to) {
      held = to;
      at = 0;
      seen = [];
      clear = null;
    },
    // The ratio of the frame about to be drawn. moving: the view is not where it was; free: the visitor walks, and nothing is being built or opened.
    // reads: a panel or a post is open, and the picture is whole at once.
    next(now, moving, free, reads = false) {
      if (held) return (ratio = Math.min(held, steps[0]));
      if (!free) {
        forget(now);
        return (ratio = steps[0]);
      }
      if (reads) {
        movedAt = -Infinity;
        return (ratio = steps[0]);
      }
      if (moving) {
        if (now - movedAt > REST_MS) {
          since = now;
          seen = [];
          clear = null;
        }
        movedAt = now;
        if (ratio < steps[at] || (ratio > steps[at] && now - since >= AGAIN_MS && now - fell >= DOWN_MS)) {
          if (ratio > steps[at]) fell = now;
          ratio = steps[at];
        }
      } else if (now - movedAt > REST_MS) ratio = steps[0];
      return ratio;
    },
    // Whether frames must go on coming, for the picture to be whole again.
    get owed() { return !held && ratio !== steps[0]; },
    // A frame of the move has cost the card ms, drawn at drawn; script: how long the page took to say what is to be drawn.
    took(now, ms, drawn = ratio, script = 0) {
      if (held || now < calm || drawn !== steps[at] || steps.length < 2) return;
      seen.push([now, ms, script]);
      while (seen.length > MOST || (seen.length > LEAST && now - seen[1][0] >= SPAN_MS)) seen.shift();
      if (seen.length < LEAST || now - seen[0][0] < SPAN_MS) return;
      const cost = middle(seen.map((s) => s[1]));
      const less = (i) => cost * (steps[i] / steps[at]) ** 2;          // at best: the pixels' share is not the whole
      if (cost > SLOW_MS) {
        clear = null;
        const beat = seen.slice(1).reduce((sum, s, i) => sum + Math.min(PAUSE_MS, s[0] - seen[i][0]), 0) / (seen.length - 1);
        if (beat < BEAT_MS) return;
        if (at === steps.length - 1 || middle(seen.map((s) => s[2])) > cost * 0.6) return;     // it is the page that is slow: fewer pixels would help nobody
        wait = now - rose < HELD_MS ? Math.min(UP_MOST, wait * 2) : UP_MS;
        at += 1;
        while (at < steps.length - 1 && less(at) > SLOW_MS) at += 1;
        seen = [];
      } else if (at > 0 && less(at - 1) < CLEAR_MS) {
        clear ??= now;
        if (now - clear < wait) return;
        at -= 1;
        rose = now;
        clear = null;
        seen = [];
      } else clear = null;
    },
  };
}

// What is drawn as dots has its size in pixels of the canvas (sky.js's stars, village/interiors/air.js's sparks and steam): on a smaller canvas they are
// drawn smaller by as much, or they would swell when the visitor walks and shrink when they stand. k: the share of the full ratio.
export function dotsTo(scene, k) {
  scene?.traverse((o) => {
    if (!o.isPoints) return;
    const size = o.geometry.attributes.size;
    if (size) {
      const own = (o.geometry.userData.size ??= size.array.slice());
      for (let i = 0; i < own.length; i += 1) size.array[i] = own[i] * k;
      size.needsUpdate = true;
    }
    const px = o.material.uniforms?.uPx;
    if (px) px.value = (o.material.userData.px ??= px.value) * k;
  });
}

// A picture of fewer pixels on a canvas that keeps its size: the room is drawn in the canvas's corner, copied off it and laid over the whole of it. A new
// size for the canvas itself holds the page until the card has done every frame it was given: 40 to 70 ms where a frame takes 16 to 25, a stumble at each
// change. This way a change is two numbers. ready: there to be used; until then the picture stays whole. FullScreenQuad: rig.js's.
export function createEasel(renderer, { THREE, FullScreenQuad }) {
  const size = new THREE.Vector2();
  const uniforms = { tPart: { value: null }, uPart: { value: new THREE.Vector2(1, 1) }, uEdge: { value: new THREE.Vector2(1, 1) } };
  const sheet = new FullScreenQuad(new THREE.ShaderMaterial({
    uniforms,
    vertexShader: 'varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }',
    fragmentShader: 'uniform sampler2D tPart; uniform vec2 uPart; uniform vec2 uEdge; varying vec2 vUv; void main() { gl_FragColor = texture2D(tPart, min(vUv * uPart, uEdge)); }',
    depthTest: false,
    depthWrite: false,
  }));
  let part = null;
  let [w, h] = [0, 0];
  let state = 0;                                                     // 0: not asked for, 1: on its way, 2: there
  const fit = () => {
    renderer.getDrawingBufferSize(size);
    if (part && part.image.width === size.x && part.image.height === size.y) return;
    part?.dispose();
    part = new THREE.FramebufferTexture(size.x, size.y);
    part.minFilter = part.magFilter = THREE.LinearFilter;
    renderer.initTexture(part);
    uniforms.tPart.value = part;
  };
  return {
    get ready() { return state === 2; },
    // Its program and its texture, before they are wanted.
    ask() {
      if (state) return;
      state = 1;
      const all = new THREE.Scene().add(new THREE.Mesh(sheet._mesh.geometry, sheet.material));
      renderer.compileAsync(all, new THREE.PerspectiveCamera()).then(() => {
        if (state !== 1) return;
        fit();
        state = 2;
      }, () => {});
    },
    // The room, drawn next, takes k of the canvas's width and height; spread() gives the whole back, for what is laid on it (glow.js).
    share(k) {
      renderer.getDrawingBufferSize(size);
      [w, h] = [Math.round(size.x * k), Math.round(size.y * k)];
      const r = 1 / renderer.getPixelRatio();
      renderer.setViewport(0, 0, w * r, h * r);
    },
    // The corner over the whole, after the room is drawn and before what is laid on it.
    spread() {
      fit();
      const gl = renderer.getContext();
      renderer.state.bindTexture(gl.TEXTURE_2D, renderer.properties.get(part).__webglTexture);
      gl.copyTexSubImage2D(gl.TEXTURE_2D, 0, 0, 0, 0, 0, w, h);
      renderer.state.unbindTexture();
      uniforms.uPart.value.set(w / size.x, h / size.y);
      uniforms.uEdge.value.set((w - 0.5) / size.x, (h - 0.5) / size.y);
      const auto = renderer.autoClear;
      const r = 1 / renderer.getPixelRatio();
      renderer.autoClear = false;
      renderer.setViewport(0, 0, size.x * r, size.y * r);
      sheet.render(renderer);
      renderer.autoClear = auto;
    },
    // The card's context has gone, or the engine: asked for again when it is wanted.
    drop() {
      state = 0;
      part?.dispose();
      part = null;
      sheet.material.dispose();
    },
  };
}

// What a frame costs, from its first call to the card's last pixel, less the time it stood behind the frame before: told by a fence, for the gap
// between two drawings is the screen's beat, or the visitor's. begin() before the frame, end(told) after its last call.
const IN_FLIGHT = 8;                              // more frames than a browser lets stand behind one another
const LONG_MS = 1000;                             // never told in this time: let go
export function clock(gl) {
  const waiting = [];
  let from = 0;
  let last = 0;                                                      // when the card was last done
  let timer = 0;
  let guess = 8;
  let missed = false;                                                // a frame went by untold: the next one's time has its in it
  function look() {
    timer = 0;
    const now = performance.now();
    while (waiting.length) {
      const w = waiting[0];
      const state = gl.clientWaitSync(w.sync, 0, 0);
      const done = state === gl.ALREADY_SIGNALED || state === gl.CONDITION_SATISFIED;
      if (!done && state !== gl.WAIT_FAILED && now - w.from < LONG_MS) break;
      gl.deleteSync(w.sync);
      waiting.shift();
      if (!done) continue;
      const ms = now - Math.max(w.from, last);
      last = now;
      guess = ms;
      if (!w.after) w.told(now, ms, w.script);
    }
    if (waiting.length) timer = setTimeout(look, 1);
  }
  return {
    begin() { from = performance.now(); },
    end(told) {
      const sync = waiting.length < IN_FLIGHT ? gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0) : null;
      if (!sync) {
        missed = true;
        return;
      }
      gl.flush();
      const now = performance.now();
      waiting.push({ sync, from, script: now - from, told, after: missed });
      missed = false;
      if (!timer) timer = setTimeout(look, Math.max(1, guess * 0.7 - (now - from)));
    },
    // drop: the card's context has gone, and the fences with it.
    stop(drop = false) {
      clearTimeout(timer);
      timer = 0;
      for (const w of waiting.splice(0)) if (!drop) gl.deleteSync(w.sync);
    },
  };
}
