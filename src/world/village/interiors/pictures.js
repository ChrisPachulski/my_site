// The pictures an inside may have painted, laid or glazed on it, for the rooms that have them: a mosaic floor, a wall's fresco, cards' faces and backs,
// glazed ware, coloured glass. Shader code that look.js sets among its own when a room's LOOK asks for it (LOOK.pictures), so a room that has none of it
// does not make it.
//
//   pictures(day, { house, medal, shelves })   house: whose colours, and whose floor: 'tavern' (a star) or 'assay' (a shield of darts). medal: [x, z], what the floor's rings and the walls' panels are laid out from; shelves: [x from, x to, y, y], two shelves
//                         of coloured bottles along the south wall, which light it after hours (tavern.py GLOW: a colour each 0.42 m)
import { KIND } from './paints.js';

const HEAD = `
// Six dyes, by a number from 0 to 1; and eight signs, each about the middle of a square 2 wide: under 0 is the sign.
vec3 dye(float t) { t = fract(t) * 6.0; return t < 1.0 ? DYE0 : t < 2.0 ? DYE1 : t < 3.0 ? DYE2 : t < 4.0 ? DYE3 : t < 5.0 ? DYE4 : DYE5; }
float box2(vec2 p, vec2 b) { vec2 d = abs(p) - b; return length(max(d, 0.0)) + min(max(d.x, d.y), 0.0); }
float sign8(vec2 p, float which) {
  float r = length(p); float a = atan(p.y, p.x);
  if (which < 1.0) return min(r - 0.38, max(abs(r - 0.66) - 0.17, 0.10 - 0.16 * cos(a * 12.0)));                                       // a sun
  if (which < 2.0) return max(r - 0.72, 0.62 - length(p - vec2(0.30, 0.16)));                                                            // a moon
  if (which < 3.0) { float k = abs(fract(a / 1.2566 + 0.25) - 0.5) * 2.0; return r - mix(0.34, 0.82, pow(k, 1.6)); }                       // a star
  if (which < 4.0) return min(min(max(abs(p.y + 0.42) - 0.17, abs(p.x) - 0.62 - 0.55 * (p.y + 0.42)), box2(p - vec2(0.0, 0.2), vec2(0.035, 0.62))), max(max(p.x - 0.56 + 0.45 * abs(p.y - 0.25), 0.07 - p.x), abs(p.y - 0.25) - 0.42));      // a ship
  if (which < 5.0) return min(length(p * vec2(0.72, 1.55) + vec2(0.10, 0.0)) - 0.42, max(abs(p.y) - (p.x - 0.36) * 0.95, p.x - 0.78));       // a fish
  if (which < 6.0) return min(box2(p + vec2(0.0, 0.22), vec2(0.34, 0.50)), max(box2(p - vec2(0.0, 0.46), vec2(0.46, 0.20)), 0.10 - abs(fract(p.x * 3.26 + 0.5) - 0.5) - step(p.y, 0.44)));      // a tower
  if (which < 7.0) return max(max(abs(p.x) - 0.70, -p.y - 0.42), p.y - 0.05 - 1.10 * abs(fract(p.x * 1.43 + 0.5) - 0.5));                    // a crown
  return min(min(abs(length(p - vec2(0.0, 0.62)) - 0.13) - 0.05, box2(p, vec2(0.055, 0.50))), max(abs(length(p - vec2(0.0, 0.05)) - 0.55) - 0.075, p.y + 0.10));      // an anchor
}
`;

const KINDS = `
  } else if (kind == ${KIND.mosaic}) {                                // cubes of stone, set in a picture: rings and a star round the table, a running wave by the walls, a sign in each corner
    float size = 0.0245; vec2 g = s / size + 0.35 * vec2(noise(s * 9.0), noise(s * 9.0 + 5.0)); vec2 id = floor(g); vec2 c = fract(g) - 0.5; vec2 at_ = (id + 0.5) * size; vec2 q = at_ - MEDAL; float r = length(q); float an_ = atan(q.y, q.x);
    float j = smoothstep(0.50, 0.40, max(abs(c.x), abs(c.y)) + 0.06 * hash(id + 2.0)); j = mix(0.86, j, 1.0 - smoothstep(0.35, 1.1, px / size));
    vec3 pale = col; vec3 dark = MOSAIC0; vec3 red = MOSAIC1; vec3 gold = MOSAIC2; vec3 t = pale;
    vec2 wall_ = min(at_ - LO.xz, HI.xz - at_); float dw = min(wall_.x, wall_.y); float run_ = wall_.x < wall_.y ? q.y : q.x;
    if (dw < 0.10) t = dark;
    else if (dw > 0.16 && dw < 0.40) { float w = (dw - 0.16) / 0.24; float u = fract(run_ / 0.30); float curl = length((vec2(u, w) - vec2(0.55, 0.50)) * vec2(1.25, 1.0)); t = w < 0.30 + 0.45 * u * u || (curl > 0.20 && curl < 0.40 && u > 0.25) ? dark : pale; }
    else if (dw > 0.46 && dw < 0.51) t = red;
    if (SHIELD && r < 2.42) {                                           // a round shield: rows of darts that narrow to its middle
      float v = log(r / 0.34) * 5.6; float row = floor(v); float u = fract(an_ / 6.2832 * 28.0 + 0.5 * mod(row, 2.0)); float dart = step(abs(u - 0.5) * 2.0, 1.0 - fract(v));
      t = r > 2.36 || (r > 2.14 && r < 2.19) ? dark : r > 2.19 ? (fract(an_ / 6.2832 * 56.0) < 0.5 ? gold : pale) : dart > 0.5 ? (mod(row, 3.0) < 0.5 ? red : dark) : pale;
    } else if (r < 2.02) {
      t = pale;
      if (r > 1.95 || (r > 1.46 && r < 1.51)) t = dark;
      else if (r > 1.51) {                                              // two bands plaited
        float v = (r - 1.73) / 0.17; float ph = an_ * 15.0; float a1 = sin(ph); float w1 = abs(v - a1 * 0.72); float w2 = abs(v + a1 * 0.72);
        t = dark; if (w2 < 0.34) t = w2 < 0.17 ? gold : pale; if (w1 < 0.34 && (cos(ph) > 0.0 || w2 > 0.44)) t = w1 < 0.17 ? red : pale;
      } else {                                                          // a star of sixteen points
        float k = abs(fract(an_ / 0.7854 + 0.5) - 0.5) * 2.0; float k2 = 1.0 - k; float half_ = step(0.5, fract(an_ / 0.7854 + 0.5));
        if (r < 0.20 + 0.92 * (1.0 - k2) / (1.0 + 2.2 * k2)) t = half_ > 0.5 ? gold : mix(gold, pale, 0.6);
        if (r < 1.42 * (1.0 - k) / (1.0 + 1.6 * k)) t = half_ > 0.5 ? dark : red;
      }
    } else if (!SHIELD) {
      vec2 sg = sign(q); vec2 far = (abs(q) - vec2(2.42, 2.52)) / 0.50; float m = sign8(vec2(far.x * sg.y, far.y), sg.x > 0.0 ? (sg.y > 0.0 ? 7.0 : 4.0) : (sg.y > 0.0 ? 3.0 : 0.0));
      if (m < 0.0) t = m > -0.09 ? dark : (hash(floor(id / 3.0)) > 0.4 ? red : dark);
    }
    float tone = hash(id * 1.3 + 0.7); float lost = step(0.672, fbm(at_ * 0.9 + 31.0) + 0.045 * (hash(id + 4.0) - 0.5)) * step(tone, 0.93);      // gone cube by cube; one here and there still holds
    t *= 0.80 + 0.36 * tone; t *= mix(vec3(1.0), vec3(1.06, 0.95, 0.86), hash(id + 9.0));
    float path = smoothstep(1.35, 0.2, abs(dot(s, ALONG) - uDoor.y) - 0.25 * noise(s * 0.8)) * smoothstep(4.4, 2.4, uDoor.x - dot(s, OUT)); path = max(path, smoothstep(0.6, 0.0, abs(r - 1.45)));
    col = mix(vec3(0.30, 0.26, 0.21) * (0.7 + 0.6 * grime), t, j); col = mix(col, vec3(0.36, 0.31, 0.25) * (0.62 + 0.5 * grime + 1.4 * ga.r) * (0.80 + 0.20 * j), lost);
    col *= mix(vec3(0.70, 0.66, 0.62), vec3(1.05), clamp(path + 0.9 * (grime - 0.25), 0.0, 1.0)); col *= mix(0.62, 1.0, smoothstep(0.0, 0.30, dw));
    rough = mix(mix(0.54, 0.36, path), 0.95, lost); rough = mix(0.95, rough + 0.10 * tone, j); coat = (0.26 + 0.24 * path) * j * (1.0 - lost);
    h = (0.0016 * j + 0.0012 * tone + 0.006) * (1.0 - lost) + 0.004 * ga.r; deep = mix(0.80, 1.0, j);
  } else if (kind == ${KIND.fresco}) {                                // painted plaster: a dark foot, panels between slender stems, a frieze of garlands
    float y = p.y; bool side_ = an.x > an.z; float u = s.x - (side_ ? MEDAL.y : MEDAL.x); float pitch = 1.267; float n_ = floor(u / pitch + 0.5); float c = u - n_ * pitch; float to_ = pitch * 0.5 - abs(c);
    vec3 pale = col; float hand_ = 0.0035 * (noise(s * 11.0) - 0.5); float w = 0.0035 + px * 0.6; vec3 t = pale * (0.94 + 0.10 * grime);
    if (y < 0.92) {
      t = FRESCO2 * (0.8 + 0.5 * fbm(s * vec2(3.0, 9.0))); float li = min(abs(to_ - 0.10 + hand_), min(abs(y - 0.12), abs(y - 0.80)));
      if (to_ > 0.095 && y > 0.115 && y < 0.805) t = mix(t, FRESCO3, 0.75 * smoothstep(w + px, w, li + hand_));
      float loz = abs(c) * 0.62 + abs(y - 0.46); t = mix(t, FRESCO0 * 0.8, smoothstep(0.205 + px, 0.20, loz)); t = mix(t, FRESCO3, 0.8 * smoothstep(w + px, w, abs(loz - 0.20)));
    } else if (y < 0.98) t = FRESCO3 * (0.85 + 0.3 * grime);
    else if (y < 2.86) {
      float li = min(abs(y - 1.05), abs(y - 2.79));
      if (to_ > 0.085) {
        t = (mod(n_, 2.0) < 0.5 ? FRESCO0 : FRESCO1) * (0.80 + 0.38 * grime);
        if (to_ > 0.140 && y > 1.045 && y < 2.795) t = mix(t, pale, 0.80 * smoothstep(w + px, w, min(abs(to_ - 0.145 + hand_), li)));
        vec2 d = vec2(c, y - 1.95) / 0.20; float m = sign8(d, mod(n_ * 3.0 + (side_ ? 17.0 : 20.0), 8.0));
        t = mix(t, pale * 0.95, 0.85 * smoothstep(px * 5.0 + 0.02, 0.0, m)); t = mix(t, FRESCO3, 0.8 * smoothstep(0.045 + px * 5.0, 0.03, abs(length(d) - 1.28)));
        t = mix(t, FRESCO3, smoothstep(0.022 + px, 0.018, length(vec2(to_ - 0.145, li))));
      } else {
        t = FRESCO2 * 1.05; float node = fract((y - 0.98) / 0.235) - 0.5; float leaf = length(vec2(to_ - 0.026 - 0.10 * abs(node), node * 0.10));
        t = mix(t, FRESCO3, max(smoothstep(0.007 + px, 0.005, to_), smoothstep(0.016 + px, 0.010, leaf)) * 0.9);
      }
    } else if (y < 2.93) t = FRESCO2;
    else {
      float v = fract(u / (pitch * 0.5)) - 0.5; float sag = 3.20 + 0.52 * v * v; float leafy = 0.020 + 0.016 * noise(vec2(u, y) * 46.0);
      t = mix(t, FRESCO4 * (0.7 + 0.7 * noise(s * 60.0)), smoothstep(leafy + px, leafy - 0.004, abs(y - sag)));
      t = mix(t, FRESCO0, smoothstep(0.012 + px, 0.009, length(vec2(mod(u, 0.09) - 0.045, y - sag + 0.012)))); t = mix(t, FRESCO3, smoothstep(0.032 + px, 0.028, length(vec2((abs(v) - 0.5) * pitch * 0.5, y - 3.335))));
    }
    vec2 lay = s + vec2(!side_ && p.z > MEDAL.y ? 5.3 : side_ && p.x > MEDAL.x ? 9.1 : 0.0, 0.0);      // no two walls broke alike
    float gone = fbm(lay * 0.75 + 17.0) + 0.17 * smoothstep(0.7, 0.0, y) + 0.004 * (ga.g + gb.b); float off = smoothstep(0.735 + LESS, 0.742 + LESS + px, gone); gone -= LESS;
    float crack = smoothstep(0.0035 + px, 0.001, abs(fbm(s * 1.3 + 40.0) - 0.47)) * smoothstep(0.40, 0.62, noise(s * 0.6 + 9.0));
    t *= 1.0 + 0.50 * ga.g + 0.30 * gb.b; t = mix(t, pale * 0.8, (y < 0.98 ? 0.10 : 0.26) * smoothstep(0.50, 0.85, fbm(s * 5.0 + 3.0) + 0.5 * (ga.r + gb.g)));       // rubbed thin
    t *= 1.0 - 0.30 * smoothstep(0.45, 0.75, fbm(vec2(s.x * 6.0, s.y * 0.55) + 21.0)) * smoothstep(0.4, 2.6, y);                             // where damp ran down
    t *= 1.0 - 0.36 * crack; t = mix(t, t * vec3(0.55, 0.48, 0.42), smoothstep(0.50, 0.0, y + 0.25 * grime)); t *= mix(1.0, 0.66, smoothstep(2.9, 3.8, y));
    vec2 b = s / vec2(0.30, 0.085); float row = floor(b.y); b.x += 0.5 * mod(row, 2.0) + 0.1 * hash(vec2(row, 1.0)); vec2 bc = fract(b); float bj = smoothstep(0.002, 0.010 + px, min(min(bc.x, 1.0 - bc.x) * 0.30, min(bc.y, 1.0 - bc.y) * 0.085));
    float ragged = 0.736 + 0.036 * smoothstep(0.25, 0.75, noise(s * 8.0 + 3.0));      // the coat under it broke off where it would: no even rim
    vec3 bare = mix(vec3(0.31, 0.262, 0.21), mix(DADO_BRICK, vec3(0.30, 0.22, 0.17), 0.35) * (0.6 + 0.6 * hash(vec2(floor(b.x), row))), bj * smoothstep(ragged, ragged + 0.005, gone)) * (0.9 + 0.3 * grime + ga.r) * (1.0 - 0.45 * smoothstep(0.765, 0.738, gone));
    float over_ = fbm((lay + vec2(0.014, 0.030)) * 0.75 + 17.0) + 0.17 * smoothstep(0.7, 0.0, y) - LESS; bare *= 1.0 - 0.60 * smoothstep(0.743, 0.734, over_);      // the plaster above it throws its thickness on the brick
    t = mix(t, pale * 0.8, 0.22 * smoothstep(0.731, 0.735, gone) * (1.0 - off));
    if (SHELVED && !side_ && p.z > MEDAL.y) { float gx = p.x / 0.42; float gi = floor(gx - 0.5); vec3 lamp_ = mix(dye((mod(gi, 5.0) + 0.5) / 6.0 + 0.02), dye((mod(gi + 1.0, 5.0) + 0.5) / 6.0 + 0.02), smoothstep(0.25, 0.75, fract(gx - 0.5))); float in_ = smoothstep(SHELVES.x - 0.3, SHELVES.x + 0.1, p.x) * smoothstep(SHELVES.y + 0.3, SHELVES.y - 0.1, p.x);
      float over = 0.0; for (int k = 0; k < 2; k++) { float dy = p.y - (k == 0 ? SHELVES.z : SHELVES.w); over += dy > 0.0 ? smoothstep(0.42, 0.04, dy) : 0.0; } give = mix(t, bare, off) * lamp_ * over * in_ * 2.6 + lamp_ * over * in_ * 0.05; }
    col = mix(t, bare, off); h = 0.008 * (1.0 - off) + 0.0035 * ga.g - 0.002 * crack; rough = mix(0.62, 0.95, off); coat = 0.18 * (1.0 - off); deep = 1.0;
  } else if (kind == ${KIND.card}) {                                  // a card's face, whichever its number makes it: its dye, its sign, what it costs, its lines of rules
    vec2 c = clamp(s - 1.0, 0.0, 1.0); float id = floor(seed * 64.0); vec3 own = dye((id + 0.5) * 0.1667 + 0.01); float pp = length(fwidth(c)) + 1e-5; vec2 q = vec2(c.x * 0.715, c.y); vec3 gold = vec3(0.86, 0.66, 0.30);
    float rim = min(min(q.x, 0.715 - q.x), min(q.y, 1.0 - q.y)); vec3 t = own * 0.42; t = mix(t, gold, smoothstep(0.022 - pp, 0.022, rim)); t = mix(t, own * 0.85, smoothstep(0.034 - pp, 0.034, rim));
    vec2 w = vec2(c.x, (c.y - 0.36) / 0.55); float in_ = step(0.09, w.x) * step(w.x, 0.91) * step(0.0, w.y) * step(w.y, 1.0);
    float sea = 0.30 + 0.022 * sin(w.x * 21.0 + id * 2.0) + 0.012 * sin(w.x * 47.0); float land = mod(floor(id * 0.37 + 0.5), 4.0); if (land > 0.5 && land < 1.5) sea = 0.22 + 0.20 * abs(fract(w.x * 1.7 + id * 0.31) - 0.5) + 0.12 * abs(fract(w.x * 3.9 + id * 0.17) - 0.5);      // the sea, or hills
    vec2 mid_ = vec2((w.x - 0.5) * 0.715, (w.y - 0.56) * 0.55); vec3 pale_ = mix(own, vec3(1.0, 0.86, 0.62), 0.72);
    vec3 view = w.y > sea ? mix(pale_, own * 0.75, smoothstep(0.25, 1.0, w.y)) : mix(own * 0.30, own * 0.62, smoothstep(0.0, sea, w.y) * (0.6 + 0.4 * step(0.5, fract(w.y * 11.0 + 0.4 * sin(w.x * 30.0)))));
    if (land > 1.5 && land < 2.5) view = mix(own * 0.55, pale_, step(0.5, fract(atan(mid_.y, mid_.x) / 6.2832 * (9.0 + mod(id, 4.0)))));      // or rays
    else if (land > 2.5) { vec2 st = floor(w * vec2(9.0, 8.0)); vec2 sf = fract(w * vec2(9.0, 8.0)) - 0.5; view = mix(own * 0.26, own * 0.55, w.y); view = mix(view, pale_, step(length(sf), 0.05 + 0.12 * hash(st + id)) * step(0.55, hash(st + id * 3.0))); }      // or a night of stars
    float many = mod(id, 5.0) < 3.0 ? 1.0 : mod(id, 5.0) - 1.0; float each_ = many > 1.5 ? 0.62 - 0.12 * (many - 2.0) : 1.0; vec2 sp = mid_ / 0.215; if (many > 1.5) { float place_ = clamp(floor(sp.x / (each_ * 1.75) + 0.5 * many), 0.0, many - 1.0); sp.x -= (place_ - 0.5 * (many - 1.0)) * each_ * 1.75; sp.y -= 0.22 * (mod(place_, 2.0) - 0.5); }      // one, two or three of its sign
    float m = sign8(sp / each_, mod(id * 5.0 + floor(id / 8.0), 8.0)); view = mix(view, own * 0.22, step(0.0, m) * smoothstep(0.09 + pp * 4.0, 0.08, m)); view = mix(view, vec3(0.98, 0.90, 0.70), smoothstep(0.01 + pp * 4.0, 0.0, m));
    t = mix(t, view, in_); float edge_ = min(min(abs(w.x - 0.09) * 0.715, abs(w.x - 0.91) * 0.715), min(abs(w.y), abs(w.y - 1.0)) * 0.55); if (w.x > 0.075 && w.x < 0.925 && w.y > -0.02 && w.y < 1.02) t = mix(t, gold, smoothstep(0.010 + pp, 0.006, edge_));
    if (c.y > 0.075 && c.y < 0.325 && c.x > 0.09 && c.x < 0.91) {
      t = vPaint.rgb; float row = floor((c.y - 0.075) / 0.050); float ln = abs(fract((c.y - 0.075) / 0.050) - 0.5); float long_ = row < 0.5 ? 0.45 + 0.3 * hash(vec2(id, 4.0)) : 0.88;
      if (c.x > 0.15 && c.x < long_ && row < 4.5) t = mix(t, vec3(0.16, 0.11, 0.09), smoothstep(0.24 + pp * 9.0, 0.16, ln) * step(0.18, noise(vec2(c.x * 46.0 + id * 7.0, row * 3.0))) * 0.85);
    }
    vec2 cq = q - vec2(0.105, 0.895); float cost = length(cq); t = mix(t, gold, smoothstep(0.082 + pp, 0.082, cost)); t = mix(t, own * 0.30, smoothstep(0.066 + pp, 0.066, cost));
    float pips = 1.0 + mod(id, 5.0); float ring_ = pips > 1.5 ? 0.036 : 0.0; float turn_ = (fract(atan(cq.y, cq.x) / 6.2832 * pips) - 0.5) * 6.2832 / pips; t = mix(t, vec3(1.0, 0.93, 0.75), smoothstep(0.018 + pp, 0.016, length(vec2(cost - ring_, turn_ * ring_))));
    float worn = smoothstep(0.012, 0.0, rim) * 0.6 + 0.25 * smoothstep(0.62, 0.80, grime); col = mix(t, vPaint.rgb * 0.8, worn) * (0.92 + 0.5 * ga.r * WOODEN); rough = 0.40; coat = 0.20;
    // Lit where the cabinet's light has got to (its back to the room's low x), and where one is held up over the table.
    float off_ = distance(p.xz, uCards.zw); float up_ = smoothstep(0.0, 0.35, uCards.x - p.y) * step(p.x, LO.x + 0.7); float raised = uCards.y * smoothstep(0.985, 1.03, p.y) * step(off_, 0.95);
    give = col * (up_ * 0.85 + raised * 0.9) + own * 0.35 * (up_ + raised) * smoothstep(0.10, 0.0, rim); give *= SHINING;
  } else if (kind == ${KIND.back}) {                                  // and its back, the same on every one
    vec2 c = clamp(s - 1.0, 0.0, 1.0); vec2 q = vec2((c.x - 0.5) * 0.715, c.y - 0.5); float pp = length(fwidth(q)) + 1e-5; float rim = min(0.3575 - abs(q.x), 0.5 - abs(q.y)); vec3 gold = vec3(0.80, 0.58, 0.26);
    vec2 g = vec2(q.x + q.y, q.x - q.y) / 0.085; float net = min(abs(fract(g.x) - 0.5), abs(fract(g.y) - 0.5)); vec3 t = mix(col, gold, 0.55 * smoothstep(0.05 + pp * 12.0, 0.02, net)); float r = length(q); t = mix(t, col * 0.55, smoothstep(0.205 + pp, 0.20, r));
    float k = abs(fract(atan(q.y, q.x) / 0.7854) - 0.5) * 2.0; t = mix(t, gold, smoothstep(pp * 2.0, 0.0, r - 0.175 * (0.28 + 0.72 * k))); t = mix(t, gold, smoothstep(0.008 + pp, 0.004, abs(r - 0.205))); t = mix(t, gold, smoothstep(0.012 + pp, 0.008, abs(rim - 0.045))); t = mix(t, col * 0.45, smoothstep(0.028 + pp, 0.024, rim));
    col = t * (0.86 + 0.3 * grime) * (1.0 + 0.5 * ga.r * WOODEN); rough = 0.36; coat = 0.45; give = col * vec3(1.0, 0.72, 0.42) * 0.20 * step(p.x, LO.x + 0.7);      // in the cabinet, by its own small flames
  } else if (kind == ${KIND.glaze}) {                                 // glazed ware, one of four colours, pooled dark in its hollows and run thin at its rims
    vec3 g = tone_ < 0.25 ? GLAZE0 : tone_ < 0.5 ? GLAZE1 : tone_ < 0.75 ? GLAZE2 : GLAZE3; float runs = fbm(vec2((vO.x + vO.z) * 13.0, vO.y * 7.0) + tone_ * 20.0);
    col = mix(g * (0.65 + 0.75 * runs), vec3(0.52, 0.28, 0.17), smoothstep(0.72, 0.80, runs) * 0.5 + 0.55 * edge); rough = 0.13 + 0.10 * runs; coat = 1.0; h = 0.0008 * noise(s * 30.0);
    float way2 = hash(vec2(floor(tone_ * 255.0), 7.0) + floor(vO.xz * 4.0)); float ln2 = abs(fract(vO.y * (14.0 + 9.0 * way2)) - 0.5); if (way2 > 0.45 && p.y > 0.8) col = mix(col, way2 > 0.75 ? vec3(0.80, 0.68, 0.48) : col * 0.25, smoothstep(0.10 + px * 20.0, 0.06, ln2) * 0.8);      // some with bands thrown on as they turned
  } else if (kind == ${KIND.gilt}) {                                  // gold. What is being poured behind the assay room's far screen shows as far up as it has come (uCards.y)
    if (SHIELD && uCards.y > 0.0 && p.x < LO.x + 2.0 && p.x > LO.x + 0.9 && abs(p.z - MEDAL.y) < 0.6 && p.y > uCards.y) discard;
    col *= 0.86 + 0.24 * grime; col = mix(col, col * vec3(0.62, 0.50, 0.42), smoothstep(0.55, 0.80, fbm(s * 6.0 + seed * 9.0)) * 0.6); col = mix(col, col * 1.3, edge); rough += 0.10 * noise(s * 26.0); h = 0.0005 * noise(s * 60.0);
    if (EGGED && p.x < LO.x + 2.0 && p.x > LO.x + 0.9 && abs(p.z - MEDAL.y) < 0.6) {      // cast like the first one: in scales
      vec2 b = s * vec2(34.0, 26.0); b.x += 0.5 * mod(floor(b.y), 2.0); vec2 c = fract(b) - vec2(0.5, 0.0); float sc = smoothstep(0.62, 0.35, length(c * vec2(1.0, 0.85))) * (1.0 - smoothstep(0.008, 0.03, px));
      col = mix(vec3(0.26, 0.13, 0.05), vec3(0.86, 0.53, 0.21) * (0.75 + 0.65 * hash(floor(b) + 3.0)), sc); metal = 0.25; rough = 0.36; coat = 0.5; h = 0.004 * sc;
    }
  } else if (kind == ${KIND.gem}) {                                   // coloured glass with light in it: its rim always brightest
    vec3 g = dye(tone_ * 0.8333 + 0.02); float nv_ = max(dot(n0, -way), 0.0); float swirl = fbm(vO.xy * 22.0 + vO.z * 13.0 + vec2(0.0, uTime * 0.06));
    vec2 across_ = normalize(vec2(-way.z, way.x)); float t_ = dot(normalize(n0.xz + 1e-4), across_); float streak = smoothstep(0.10, 0.02, abs(t_ + 0.52)) + 0.55 * smoothstep(0.05, 0.01, abs(t_ - 0.70));
    give = g * GEM * vKind.z * (0.16 + 0.55 * swirl * smoothstep(0.2, 0.9, nv_) + 1.25 * pow(1.0 - nv_, 2.0) + 0.5 * smoothstep(0.55, 0.62, swirl)) + (0.35 + 0.65 * g) * 0.55 * streak * GEM * step(abs(n0.y), 0.6); col = g * 0.2; coat = 1.0;
`;

// By house: tavern, assay. By day and after hours.
const DYED = {
  assay: {
    day: { MOSAIC: ['#2a292c', '#3f5f6c', '#b98b3c'], FRESCO: ['#34525e', '#8f7c50', '#1f2225', '#c79f58', '#56653c'] },
    night: { MOSAIC: ['#1a2036', '#41458a', '#c8963e'], FRESCO: ['#47213a', '#20304f', '#13121b', '#c8964a', '#3f6a58'] },
  },
};
const INKS = {
  day: { DYE: ['#b0382a', '#4c7f3c', '#2f6a94', '#6d4488', '#c9952c', '#37343c'], MOSAIC: ['#2c2927', '#8f3a28', '#b98b3c'], FRESCO: ['#7d281c', '#a87c36', '#241c1a', '#c79f58', '#56653c'], GLAZE: ['#2f7f86', '#3f7a48', '#c98a2c', '#a33a26'] },
  night: { DYE: ['#e03a4a', '#35b26a', '#3a8af0', '#a050e8', '#f0a63a', '#5a5478'], MOSAIC: ['#1c2440', '#5a2a68', '#c8963e'], FRESCO: ['#1f4a44', '#4a2352', '#17131f', '#c8964a', '#3f6a58'], GLAZE: ['#2a8f9a', '#3a6f9a', '#b8802f', '#7a3a7c'] },
};
export const pictures = (day, { medal = [0, 0], shelves = null, house = 'tavern' } = {}) => ({
  head: HEAD, kinds: KINDS,
  inks: Object.fromEntries(Object.entries({ ...INKS[day ? 'day' : 'night'], ...DYED[house]?.[day ? 'day' : 'night'] }).flatMap(([name, list]) => list.map((css, i) => [name + i, css]))),
  words: { SHIELD: String(house === 'assay'), EGGED: String(house === 'assay' && !day), LESS: house === 'assay' ? '0.025' : '0.0', WOODEN: day ? '1.0' : '0.0', GEM: day ? '0.05' : '0.9', SHINING: day ? '0.30' : '0.52', SHELVED: String(!day && !!shelves), SHELVES: 'vec4(' + (shelves ?? [0, 0, 0, 0]).map((v) => v.toFixed(4)).join(', ') + ')', MEDAL: 'vec2(' + medal.map((v) => v.toFixed(4)).join(', ') + ')' },
});
