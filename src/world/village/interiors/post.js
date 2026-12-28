// The post: how it is lit, and what its things do (plan.js has where they are, world-models/town/interiors/post.py what they look like). All of it is from the post
// "Every Workspace Is a Spaceship", and what is written here is that post's words and its project's.
//
//   bell      the dove that waits on the bow of the gilded ship comes down with her question, and it unrolls behind her
//   yes, always, no   pressed once an answer is picked, pressed again it is sent; another one drops it. One key approves nothing. Then she is off up the shaft with
//             it, nobody needs anybody, and after a while she is back at her ship, waiting with the next
//   bays      all five machines are asked in turn how they are, and one does not answer: it goes dark, with the time it was last seen (the visitor's own clock)
//   orrery    a space's sessions fly: the first is the planet, the rest are moons, and one that waits pulses red. From then on it opens the post
//   letters   the letter that came with a report in it comes out of its hole, and the report out of the letter. From then on it opens its own post
//   scales    a rebuilt ship against the live one: eighteen of nineteen won, and the one that did not was not merged
import { shaft, sparks } from './air.js';
import { many, paper, wicks } from './many.js';
import { KIND } from './paints.js';
import { pictures } from './pictures.js';
import { photographed } from './sets.js';

const C = [-9.6, 143];
const FOOT_ = 3.30;                                                   // the nests' rows, as post.py rows() lays them: the first one's height, the step to the next, and how much less each step is
// Two things in it are real and old (world-models/town/SOURCES.md). On the desk's wall, left of the wreath, a piece of a Roman wall painting: a bird with a leaf in its beak among ivy, let into the
// plaster by its own broken edge. In the corner beside it, before a dark ground, a museum's scan of a head that was once on a statue of Hermes, the messenger (post.py portrait(), scan.py SCANS).
const BUST = { x: -11.87, top: 1.24, z: 145.23, high: 0.58 * 1.08, reach: 0.16 * 1.08, gaze: (128 * Math.PI) / 180 };
const BIRD = { u: 1.29, y: 1.655, w: 0.755, h: 0.840 };                // its middle along the wall from the room's, its foot, its size: two and a half times what the museum gives
const EDGE = [[0.011, 0.928], [0.111, 0.964], [0.186, 0.978], [0.435, 0.997], [0.617, 0.986], [0.717, 0.971], [0.923, 0.971], [0.992, 0.94], [0.996, 0.871], [0.985, 0.75], [0.966, 0.714], [0.977, 0.639], [0.962, 0.561], [0.958, 0.294], [0.935, 0.096], [0.929, 0.026], [0.91, 0.003], [0.818, 0.014], [0.693, 0.014], [0.54, 0.033], [0.444, 0.031], [0.368, 0.043], [0.253, 0.05], [0.119, 0.074], [0.061, 0.103], [0.008, 0.122], [0.005, 0.552], [0.013, 0.673]];      // where the plaster broke off, as shares of the picture
const f4 = (v) => v.toFixed(4);
const KINDS = `
  } else if (kind == ${KIND.postwall}) {                            // a painted foot, a pale field, a frieze of waves; and over it lime, a red line round every nest, and what birds leave
    float y = p.y; bool x_ = an.x > an.z; float u = x_ ? s.x - MID_.y : s.x - MID_.x; float lay = u + (x_ ? (n0.x > 0.0 ? 0.0 : 17.0) : (n0.z > 0.0 ? 31.0 : 47.0)); vec2 q = vec2(lay, y); float hand_ = 0.0035 * (noise(q * 15.0) - 0.5); float w = 0.0028 + px * 0.6; vec3 t;
    float gone = fbm(q * 0.85 + 13.0) + 0.013 * (noise(q * 24.0) - 0.5) + 0.0045 * (noise(q * 80.0) - 0.5) + 0.09 * smoothstep(0.35, 0.0, y) - 0.05 * smoothstep(3.0, 3.4, y) - (x_ && n0.x > 0.0 ? 0.16 * max(step(y, 1.17), smoothstep(1.95, 1.60, abs(u))) * step(0.25, y) * step(y, 3.1) : 0.0); float in_edge = clamp((gone - 0.668) / max(fwidth(gone), 1e-5), -400.0, 400.0); float off = clamp(in_edge + 0.5, 0.0, 1.0); in_edge *= px;
    if (y < 1.10) {                                                   // panels between lines
      t = POST0 * (0.74 + 0.46 * fbm(q * vec2(2.0, 5.0) + 3.0)); float pitch = 0.86; float to_ = abs(fract(u / pitch) - 0.5) * pitch; vec2 in_ = vec2(0.375 - to_, min(y - 0.24, 0.94 - y)); float li = min(in_.x, in_.y) + hand_; t = mix(t, t * 1.25, step(0.0, li)); t = mix(t, POST2, 0.85 * smoothstep(w + px, w, abs(li))); t = mix(t, POST2, 0.5 * smoothstep(w * 0.6 + px, w * 0.5, abs(li - 0.030)) * step(0.0, li)); t *= mix(0.55, 1.0, smoothstep(0.0, 0.34, y + 0.15 * grime));
    } else if (y < 1.17) t = mix(POST1, POST2, smoothstep(w + px, w, abs(y - 1.155 + hand_)));
    else if (y < 2.795) {
      t = col * (0.92 + 0.14 * grime); float pitch = 1.29; float to_ = abs(fract(u / pitch + 0.5) - 0.5) * pitch; vec2 in_ = vec2(0.56 - to_, min(y - 1.27, 2.70 - y)); float li = min(in_.x, in_.y) + hand_; t = mix(t, POST0 * 1.1, 0.80 * smoothstep(0.011 + px, 0.009, abs(li))); t = mix(t, POST2 * 0.8, 0.7 * smoothstep(w + px, w, abs(li - 0.032)));
      float side_ = sign(fract(u / pitch + 0.5) - 0.5); float stem = 0.645 - to_; float lf = 1.0; for (int i = 0; i < 2; i++) { float yy = y / 0.115 + 0.5 * float(i); float nd = (fract(yy) - 0.5) * 0.115; vec2 lp = vec2((float(i) < 0.5 ? 1.0 : -1.0) * stem * side_ - 0.026, nd - 0.018); lp = vec2(lp.x * 0.80 - lp.y * 0.60, lp.x * 0.60 + lp.y * 0.80); lp = vec2(lp.x * 0.35 + lp.y * 0.94, lp.x * 0.94 - lp.y * 0.35); lf = min(lf, length(vec2(lp.x * 0.42, lp.y))); } bool mid_ = x_ && n0.x > 0.0 && abs(u) < 0.6;
      if (mid_ && li > 0.03) {                                       // over the desk one dove in a wreath, which the roll comes down over
        vec2 wq = vec2(u, y - 2.0); float wr = length(wq); float wa = abs(atan(wq.x, -wq.y)); float arc = wa * 0.44; float wl = 1.0; for (int i = 0; i < 2; i++) { float yy = arc / 0.058 + 0.5 * float(i); float nd = (fract(yy) - 0.5) * 0.058; vec2 lp = vec2((float(i) < 0.5 ? 1.0 : -1.0) * (wr - 0.44) - 0.020, nd - 0.010); lp = vec2(lp.x * 0.80 - lp.y * 0.60, lp.x * 0.60 + lp.y * 0.80); lp = vec2(lp.x * 0.35 + lp.y * 0.94, lp.x * 0.94 - lp.y * 0.35); wl = min(wl, length(vec2(lp.x * 0.42, lp.y))); }
        float run_ = smoothstep(2.92, 2.88, wa); t = mix(t, POST3, 0.85 * run_ * smoothstep(0.0040 + px, 0.0025, abs(wr - 0.44))); t = mix(t, POST3 * (0.8 + 0.5 * noise(q * 40.0)), 0.88 * run_ * smoothstep(0.012 + px, 0.008, wl)); t = mix(t, POST0, smoothstep(0.030 + px, 0.027, length(wq + vec2(0.0, 0.44)))); t = mix(t, POST2 * 1.1, smoothstep(0.017 + px, 0.014, length(wq + vec2(0.0, 0.44)))); }
      if (li > 0.05) for (int i = 0; i < 3; i++) {       // and in each panel doves, as somebody painted them who had watched them
        float pc = floor(u / pitch + 0.5); float pn = pc + (x_ ? 9.0 : 0.0) + (lay - u); vec2 h2 = vec2(hash(vec2(pn, float(i) + 0.5)), hash(vec2(pn + 3.0, float(i) + 0.5))); vec2 bp = vec2((fract(u / pitch + 0.5) - 0.5) * pitch, y - 1.52 - 0.40 * float(i)) - vec2((h2.x - 0.5) * 0.60, (h2.y - 0.5) * 0.22); float uc = pc * pitch + (h2.x - 0.5) * 0.60; float yc = 1.52 + 0.40 * float(i) + (h2.y - 0.5) * 0.22; if (abs(uc) > 2.34 || (x_ && n0.x > 0.0 && uc < -0.95 && uc > -1.55) || (!x_ && n0.z > 0.0 && abs(uc - 0.2) < 1.60) || (!x_ && n0.z < 0.0 && ((uc < -0.34 && uc > -1.95) || (uc < 1.08 && uc > -0.30 && yc > 1.62))) || (uPhotos > 0.5 && x_ && n0.x > 0.0 && pc == 1.0)) continue; float big = 0.095 + 0.050 * hash(h2 * 7.0); if (hash(h2 * 3.0) > 0.5) bp.x = -bp.x; float tn = 0.15 + 0.4 * h2.x; if (mid_) { if (i > 0) break; h2 = vec2(0.31, 0.47); big = 0.31; bp = vec2(u + 0.02, y - 1.93); tn = 0.22; } bp = vec2(bp.x * cos(tn) + bp.y * sin(tn), bp.y * cos(tn) - bp.x * sin(tn)) / big;
        float wg = hash(h2 * 11.0); float up1 = mix(0.62, -0.34, step(0.62, wg)) * (0.70 + 0.55 * hash(h2 * 13.0)); float up2 = up1 * mix(1.75, 1.15, wg); float swp = 0.28 + 0.36 * hash(h2 * 17.0); float body_ = min(length(vec2(bp.x / 0.52, bp.y / 0.155)) - 1.0, (length(bp - vec2(0.50, 0.075)) - 0.115) * 6.0) * 0.16; vec2 tl = bp - vec2(-0.34, 0.0); tl = vec2(-tl.x * 0.99 - tl.y * 0.14, tl.y * 0.99 - tl.x * 0.14); float tail_ = max(abs(tl.y) - 0.055 - 0.21 * max(tl.x, 0.0), max(-tl.x, length(tl) - 0.60)) * 0.97; float fan_ = smoothstep(0.32, 0.12, abs(fract(atan(tl.y, tl.x + 0.26) * 7.5 + 0.5) - 0.5)) * step(0.16, tl.x) * step(tail_, 0.0); float near_w = min(taper(bp, vec2(0.10, 0.04), vec2(-0.16, up1), 0.19, 0.14), taper(bp, vec2(-0.16, up1), vec2(-0.16 - swp, up2), 0.14, 0.015)); float far_w = min(taper(bp, vec2(0.14, 0.05), vec2(0.27, 0.50), 0.13, 0.10), taper(bp, vec2(0.27, 0.50), vec2(0.27 - 0.5 * swp, 0.92), 0.10, 0.012)); float vanes = smoothstep(0.30, 0.10, abs(fract((bp.x * 0.8 + bp.y * 0.6 * sign(up1)) * 9.0) - 0.5)) * smoothstep(0.02, -0.05, near_w) * step(0.32, abs(bp.y));
        float ee = px / big + 0.012; float brush = 0.78 + 0.22 * noise(bp * vec2(7.0, 19.0)); float all_ = min(min(body_, tail_), near_w); vec3 dk = mix(POST4, vec3(0.10, 0.09, 0.10), 0.35); vec3 lt = WHITE_ * 0.92; float fw = smoothstep(ee, -ee, far_w); t = mix(t, mix(dk, lt, 0.55), 0.92 * fw * (0.6 + 0.4 * brush)); t = mix(t, dk, 0.80 * brush * smoothstep(0.020 + ee, 0.008, abs(far_w))); float aw = smoothstep(ee, -ee, all_); t = mix(t, mix(lt, dk, 0.55 * smoothstep(0.10, 0.85, bp.y) + 0.35 * smoothstep(-0.55, -0.9, bp.x)), 0.94 * aw * (0.5 + 0.5 * brush)); t = mix(t, dk, 0.55 * max(vanes, fan_) * aw); t = mix(t, dk, 0.90 * brush * smoothstep(0.012 + 0.012 * noise(bp * 5.0 + 3.0) + ee, 0.006, abs(all_))); t = mix(t, dk, smoothstep(0.022 + ee, 0.010, length(bp - vec2(0.53, 0.095)))); }
      if (li < -0.012) { t = mix(t, POST3, 0.85 * smoothstep(0.0035 + px, 0.002, abs(stem))); t = mix(t, POST3 * (0.8 + 0.5 * noise(q * 40.0)), 0.88 * smoothstep(0.013 + px, 0.009, lf)); }      // a slender stem of laurel between them
    } else if (y < 3.10) {                                            // waves that run round the room
      float cu = crest(fract(lay / 0.225), (y - 2.835) / 0.155, px / 0.155 + 0.012); t = mix(POST0 * (0.85 + 0.35 * grime), POST2 * 1.05, cu); t = mix(t, POST1, smoothstep(0.012 + px, 0.009, min(abs(y - 2.812), abs(y - 3.010))));
    } else {
      float jj = log(max(1e-3, 1.0 - (y - ${FOOT_.toFixed(2)}) * 0.058333)) / log(0.965); float j = max(0.0, floor(jj + 0.16)); float k = pow(0.975, j); float yj = ${FOOT_.toFixed(2)} + 17.142857 * (1.0 - pow(0.965, j)); float yn = ${FOOT_.toFixed(2)} + 17.142857 * (1.0 - pow(0.965, j + 1.0));
      float odd = mod(j, 2.0); float uu = u - 0.4 * odd; float at_ = 0.8 * floor(uu / 0.8 + 0.5); float du = uu - at_ + step(2.1, abs(at_ + 0.4 * odd)) * 9.0; vec2 m = vec2(du, y - yj); float d = m.y > 0.2 * k ? length(m - vec2(0.0, 0.2 * k)) - 0.14 * k : abs(m.x) - 0.14 * k;
      t = col * (0.80 + 0.34 * grime) * (0.94 + 0.10 * noise(vec2(lay * 1.3, y * 9.0))); float worn = smoothstep(0.30, 0.55, fbm(q * 2.6 + j)); float band = smoothstep(0.022 + px, 0.019, abs(d - 0.024 * k + hand_)) * step(-0.004, m.y); t = mix(t, POST0 * 1.15, band * (0.50 + 0.40 * worn)); t = mix(t, POST2, smoothstep(w * 0.8 + px, w * 0.6, abs(d - 0.062 * k + hand_)) * step(-0.004, m.y) * 0.55 * worn);
      float un = u - 0.4 * (1.0 - odd); float an_ = 0.8 * floor(un / 0.8 + 0.5); float dn = un - an_ + step(2.1, abs(an_ + 0.4 * (1.0 - odd))) * 9.0; float low = yn - 0.05 - y; float run = RUN_ * smoothstep(0.62, 0.74, noise(vec2(lay * 27.0 + 1.6 * noise(q * 9.0), j * 7.0 + y * 1.1))) * (0.45 + 0.75 * noise(q * 60.0)) * smoothstep(0.17 * k, 0.12 * k, abs(dn)) * step(0.0, low) * smoothstep(0.10 + 0.40 * noise(vec2(lay * 21.0, j)), 0.0, low); float dirt = smoothstep(0.24 * k, 0.05, abs(dn)) * exp(-max(low, 0.0) * 7.0) * step(0.0, low); t *= 1.0 - 0.42 * dirt; t = mix(t, WHITE_, 0.75 * run);      // under each landing brick
      t *= 1.0 - 0.26 * smoothstep(0.03, 0.0, abs(d)) * step(-0.02, m.y);
    }
    float real_ = 0.0; float set_ = 0.0; float grit2_ = 0.0; vec3 old_ = vec3(0.0);
    if (uPhotos > 0.5 && y > 1.17 && y < 2.795) {
      bool west_ = x_ && n0.x > 0.0; float far_ = west_ && abs(u - ${f4(BIRD.u)}) < 0.60 ? abs(u - ${f4(BIRD.u)}) : (west_ && u > 2.0) || (!x_ && n0.z < 0.0 && u < -2.0) ? 2.58 - abs(u) : 9.0;
      if (far_ < 0.60) {                                               // two of the panels have a ground of their own: red round the old painting, dark in the corner behind the marble
        bool bird_ = west_ && u < 2.0; float li = min(0.56 - far_, min(y - 1.27, 2.70 - y)) + hand_; vec3 own_ = (bird_ ? FIELD_ : DARK_) * (0.66 + 0.62 * fbm(q * vec2(3.1, 4.3) + 9.0)) * (1.0 + 0.55 * (fbm(q * 74.0) - 0.47) * (1.0 - smoothstep(0.0010, 0.0050, px))) * (1.0 + 0.5 * ga.g + 0.4 * gb.b); float rub_ = smoothstep(0.55, 0.84, fbm(q * 6.5 + 41.0) + 0.42 * (ga.r + gb.g)); own_ = mix(own_, mix(own_ * 2.2, col * 0.55, bird_ ? 0.60 : 0.22), (bird_ ? 0.42 : 0.30) * rub_);
        t = mix(t, own_, smoothstep(0.043 - px, 0.043 + px, li)); t = mix(t, POST2, (0.80 - 0.55 * rub_) * smoothstep(w * 0.9 + px, w * 0.7, abs(li - 0.066))); if (li > 0.0) { off = 0.0; in_edge = -400.0 * px; }      // and none of the plaster gone from them
        if (bird_) {
          vec2 big_ = vec2(${f4(BIRD.w)}, ${f4(BIRD.h)}); vec2 pw = vec2(${f4(BIRD.u + BIRD.w / 2)} - u, y - ${f4(BIRD.y)}); float dd = 1e3; float in_ = 1.0;
          for (int i = 0; i < ${EDGE.length}; i++) { vec2 a = EDGE_[i] * big_; vec2 b = EDGE_[(i + 1) % ${EDGE.length}] * big_; vec2 ab = b - a; vec2 ap = pw - a; vec2 off_ = ap - ab * clamp(dot(ap, ab) / dot(ab, ab), 0.0, 1.0); dd = min(dd, dot(off_, off_)); bvec3 c = bvec3(pw.y >= a.y, pw.y < b.y, ab.x * ap.y > ab.y * ap.x); if (all(c) || all(not(c))) in_ = -in_; }
          float e = -in_ * sqrt(dd); float ragged = e - 0.0035 - 0.007 * (fbm(q * 21.0) - 0.30) - 0.003 * noise(q * 95.0); float jw = 0.006 + 0.050 * smoothstep(0.30, 0.75, fbm(q * 5.5 + 2.0)) + 0.008 * noise(q * 47.0); jw += 0.005 * (noise(q * 120.0) - 0.5); set_ = smoothstep(-jw - 0.0014 - px * 0.7, -jw + 0.0014 + px * 0.7, ragged); float grit_ = fbm(q * 96.0); grit2_ = grit_; t *= 1.0 - 0.34 * smoothstep(-jw - 0.007, -jw, ragged); vec3 red_ = t;
          vec3 mortar_ = MORTAR_ * (0.44 + 0.16 * noise(q * 60.0) + 0.52 * grit_ + 0.24 * noise(q * 23.0) + 0.24 * grime) * (1.0 - 0.60 * smoothstep(-0.008, 0.001, ragged)); mortar_ = mix(mortar_, red_, 0.62 * smoothstep(0.46, 0.66, fbm(q * 17.0 + 6.0)) * smoothstep(-0.006, -0.020, ragged)); t = mix(t, mortar_, set_);      // some of the red has run over it      // the mason's lime round it
          old_ = texture2D(uPainting, clamp(pw / big_, 0.002, 0.998)).rgb; real_ = smoothstep(-0.0008 - px * 0.5, 0.0008 + px * 0.5, ragged);
          old_ = NIGHTLY ? pow(old_, vec3(1.22)) * vec3(0.72, 0.84, 1.02) : pow(old_, vec3(1.25)) * vec3(1.06, 1.02, 0.90);
          old_ = max(mix(vec3(dot(old_, vec3(0.30, 0.59, 0.11))), old_, 1.22), 0.0); t = mix(t, old_ * (1.0 - 0.45 * smoothstep(0.009, 0.0, ragged)), real_);        }
      }
    }
    float crack = smoothstep(0.0016 + 0.6 * px, 0.0004, abs(fbm(q * vec2(1.6, 0.8) + 4.0) - 0.50)) * smoothstep(0.58, 0.74, noise(q * 0.8 + 2.0)) * (1.0 - set_); t *= 1.0 - 0.40 * crack; t *= 1.0 + 0.45 * ga.g + 0.30 * gb.b;
    vec2 b = q / vec2(0.29, 0.080); float row = floor(b.y); b.x += 0.5 * mod(row, 2.0) + 0.12 * hash(vec2(row, 1.0)); vec2 bc = fract(b); float bj = smoothstep(0.002, 0.009 + px, min(min(bc.x, 1.0 - bc.x) * 0.29, min(bc.y, 1.0 - bc.y) * 0.080)); vec3 br = mix(vec3(0.30, 0.255, 0.20), DADO_BRICK * (0.55 + 0.65 * hash(vec2(floor(b.x), row))), bj) * (0.9 + 0.3 * grime + ga.r) * (1.0 - 0.55 * smoothstep(0.024, 0.0, in_edge));
    float lip = smoothstep(-0.0070, -0.0020, in_edge) * (1.0 - off); t = mix(t, vec3(0.56, 0.50, 0.41), 0.32 * lip); col = mix(t, br, off); h = 0.009 * (1.0 - off) + 0.003 * off * bj + 0.0022 * ga.g; rough = mix(y < 3.05 ? 0.58 : 0.92, 0.95, off); coat = y < 3.05 ? 0.16 * (1.0 - off) : 0.0; deep = 1.0; rough = mix(rough, 0.94, real_); coat *= 1.0 - real_; rough = mix(rough, 0.95, set_); coat *= 1.0 - set_; h = mix(mix(h, 0.0070 + 0.0016 * noise(q * 85.0) + 0.0016 * grit2_, set_), 0.0016 * dot(old_, vec3(0.33)) + 0.0010 * noise(q * 160.0) + 0.0045, real_);
  } else if (kind == ${KIND.postfloor}) {                        // small stones in a round plan of five bays, eight berths to a bay, ships nose in; the corners in plain squares
    float ts = 0.0125; vec2 m0 = s - MID_; vec2 tid = floor(m0 / ts); vec2 tc = fract(m0 / ts); float near_ = 1.0 - smoothstep(0.0012, 0.0036, px); vec2 mid_ = (tid + 0.5) * ts; float r0 = length(m0);
    if (r0 > 0.10 && r0 < 2.295) { float ring_ = floor(r0 / ts); float rc = (ring_ + 0.5) * ts; float n_ = floor(6.28319 * rc / ts); float ac = (atan(m0.y, m0.x) / 6.28319 + 1.0) * n_ + 0.5 * mod(ring_, 2.0); tid = vec2(ring_ + 300.0, mod(floor(ac), n_)); tc = vec2(fract(ac), fract(r0 / ts)); float am = (floor(ac) + 0.5 - 0.5 * mod(ring_, 2.0)) / n_ * 6.28319; mid_ = rc * vec2(cos(am), sin(am)); } vec2 m = mix(m0, mid_, near_); float e = max(px, 0.0009) * 0.9; float r = length(m); float a = atan(m.y, m.x); vec3 pale = STONE_ * 0.80; vec3 ink = POST1 * 1.2; vec3 t = pale;
    float bay = floor((a / 6.28319 + 1.0) * 5.0); float ba = fract((a / 6.28319 + 1.0) * 5.0); float bi = mod(bay, 5.0); vec3 own = bi < 0.5 ? POST0 * 1.3 : bi < 1.5 ? POST4 : bi < 2.5 ? POST3 * 1.35 : bi < 3.5 ? POST2 * vec3(0.72, 0.60, 0.42) : POST0 * vec3(0.8, 0.7, 1.6);
    float R_ = 2.30; vec2 wall_ = min(s - LO.xz, HI.xz - s); float dw = min(wall_.x, wall_.y); float waits = 0.0;
    if (r < R_) {
      if (r < 0.62) {                                                 // the podium: a star of ten points, a small ship's eye in its middle
        float k = abs(fract(a / 0.62832 + 0.5) - 0.5) * 2.0; t = mix(pale, ink, smoothstep(e, -e, r - 0.50 * (0.36 + 0.64 * pow(k, 1.5)))); t = mix(t, POST2, smoothstep(e, -e, r - 0.40 * (0.34 + 0.66 * pow(1.0 - k, 1.6)))); t = mix(t, pale, smoothstep(e, -e, r - 0.105)); t = mix(t, POST0 * 1.2, smoothstep(e, -e, r - 0.075)); t = mix(t, ink, smoothstep(e, -e, abs(r - 0.590) - 0.018));
      } else if (r < 0.86) { float ph = a * 15.0; float v = (r - 0.735) / 0.085; float w1 = abs(v - 0.62 * sin(ph)); float w2 = abs(v + 0.62 * sin(ph)); float ev = e / 0.085 * 1.6; t = mix(ink, mix(pale, POST2, smoothstep(0.17 + ev, 0.17 - ev, w2)), smoothstep(0.36 + ev, 0.36 - ev, w2)); t = mix(t, mix(pale, POST0 * 1.25, smoothstep(0.17 + ev, 0.17 - ev, w1)), smoothstep(0.36 + ev, 0.36 - ev, w1) * max(step(0.0, cos(ph)), smoothstep(0.46 - ev, 0.46 + ev, w2))); }      // two bands plaited
      else {
        float slot = floor(ba * 8.0); float sa = (fract(ba * 8.0) - 0.5) * 1.2566 / 8.0 * r; float v = (r - 1.02) / 0.62; float along_ = pow(clamp(v, 0.0, 1.0), 0.86); float wide = 0.046 * pow(max(4.0 * along_ * (1.0 - along_), 0.0), 0.62); float ship = smoothstep(e, -e, abs(sa) - wide) * step(0.004, v) * step(v, 0.996); float held = step(0.5, slot + (bi < 0.5 || bi > 2.5 ? 1.0 : 0.0)) * step(slot, 7.5 - (bi > 0.5 ? 1.0 : 0.0));      // thirty-two of the forty are taken
        t = mix(pale, own, 0.16); t = mix(t, mix(mix(pale, own, 0.45), own, held), ship); float ab = abs(sa); float ov = (v + (ab - 0.040) * 1.1 - 0.235) / 0.092; float oar = smoothstep(e, -e, abs(fract(ov) - 0.5) * 0.057 - mix(0.0042, 0.0088, smoothstep(0.066, 0.072, ab))) * step(0.0, ov) * step(ov, 6.0) * smoothstep(-e, e, ab - wide) * smoothstep(e, -e, ab - 0.090); t = mix(t, own * 0.62, oar * held); float prow = smoothstep(e, -e, abs(length(vec2(sa - 0.010, (v + 0.035) * 0.62)) - 0.013) - 0.006); t = mix(t, ink, prow * held); t = mix(t, pale, ship * held * smoothstep(e, -e, abs(ab - 0.60 * wide) - 0.0036) * smoothstep(0.10, 0.13, v) * smoothstep(0.90, 0.87, v)); vec2 sl = vec2(ab - 0.066, abs(v - 0.44 + 9.0 * ab * ab) * 0.62 - 0.036); float sail = max(sl.x, sl.y); t = mix(t, ink, held * smoothstep(e, -e, sail)); t = mix(t, mix(pale, own, smoothstep(-e, e, abs(fract(sa / 0.030) - 0.5) * 0.030 - 0.0075)), held * smoothstep(e, -e, sail + 0.006)); t = mix(t, ink, held * smoothstep(e, -e, length(vec2(sa, (v - 0.50) * 0.62)) - 0.009));
        waits = step(abs(bi - 1.0), 0.1) * step(abs(slot - 3.0), 0.1) * ship; float edge_ = min(ba, 1.0 - ba) * 1.2566 * r; t = mix(t, ink, smoothstep(e, -e, edge_ - 0.020)); t = mix(t, ink, smoothstep(e, -e, abs(r - 0.885) - 0.022)); t = mix(t, ink, smoothstep(e, -e, abs(r - 1.780) - 0.018));
        if (r > 1.80) { t = pale; float n_ = 30.0; float f_ = fract(a / 6.28319 * n_); float vv = (r - 1.84) / 0.30; t = mix(pale, POST4 * 1.1, crest(f_, vv, e / 0.30 + 0.01)); t = mix(t, ink, smoothstep(e, -e, abs(r - 2.225) - 0.045)); }
      }
    } else { vec2 g = m / 0.185; vec2 id = floor(vec2(g.x + g.y, g.x - g.y) * 0.7071); vec2 gf = fract(vec2(g.x + g.y, g.x - g.y) * 0.7071); float gd = min(min(gf.x, 1.0 - gf.x), min(gf.y, 1.0 - gf.y)); t = mod(id.x + id.y, 2.0) < 0.5 ? pale : mix(ink, POST0, step(0.62, hash(id))) * 1.15; float eg = e / 0.16; t = mix(t, pale, smoothstep(0.045 + eg, 0.045 - eg, gd)); t = mix(t, ink, smoothstep(e, -e, abs(dw - 0.115) - 0.035)); }
    float gapd = min(min(tc.x, 1.0 - tc.x), min(tc.y, 1.0 - tc.y)); float j = mix(0.86, smoothstep(0.03, 0.16, gapd), near_); float one = hash(tid * 0.731 + 0.3); t *= mix(1.0, 0.78 + 0.44 * one, 0.35 + 0.65 * near_) * (0.93 + 0.12 * grime + 0.2 * ga.r);
    float path = smoothstep(1.25, 0.2, abs(m0.y) - 0.3 * noise(s * 0.9)) * smoothstep(-1.6, 0.6, m0.x); path = max(path, smoothstep(0.50, 0.05, abs(r - 1.55))); float far_ = 1.0 - near_; float lv = fbm(m * 1.7 + 23.0) + 0.034 * (hash(tid + 7.0) - 0.5) * (0.35 + 0.65 * near_); float lost = smoothstep(0.7575 - 0.003 * far_, 0.7585 + 0.003 * far_, lv); float rim_ = smoothstep(0.790, 0.759, lv); vec3 bed = vec3(0.125, 0.092, 0.066) * mix(1.0, 0.72 + 0.28 * j, near_) * (0.60 + 0.55 * mix(noise(m0 * 90.0), 0.5, far_)) * (0.75 + 0.5 * noise(m0 * 17.0)) * mix(1.0, 0.42, rim_); bed = mix(bed, pale * 0.8, near_ * step(0.955, hash(floor(m0 / 0.016) + 3.0)) * smoothstep(0.42, 0.30, length(fract(m0 / 0.016) - 0.5))); t = mix(mix(bed * 0.5, t, j), bed, lost); t *= mix(0.80, 1.10, path);
    col = t * mix(0.62, 1.0, smoothstep(0.0, 0.25, dw)); give = vec3(1.0, 0.10, 0.04) * waits * (1.0 - lost) * uCards.x * 0.55; h = (0.0016 * j * near_ + 0.0010 * one * near_) * (1.0 - lost); rough = mix(mix(0.55, 0.26 + 0.12 * one, j), 0.95, lost); coat = (0.14 + 0.16 * path) * j * (1.0 - lost); deep = 1.0;
  } else if (kind == ${KIND.posthull}) {                         // a small ship's painted planks, rubbed at their edges
    if (vPaint.a > 0.77 && vPaint.a < 0.83) {                          // or a basket: rods over and under round uprights
      vec2 g = vec2((vUv2.x - 2.0) * 26.0, (vUv2.y - 2.0) * 9.0); float row = floor(g.y); float up_ = abs(fract(g.x) - 0.5); float over = sin(3.14159 * (g.x + row)); float rod = 1.0 - pow(abs(fract(g.y) - 0.5) * 2.0, 2.0); float fade = 1.0 - smoothstep(0.004, 0.016, px * 0.13); float lift = 0.5 + 0.5 * over; float gap = smoothstep(0.0, 0.42, rod); float post_ = smoothstep(0.16, 0.10, up_) * step(over, -0.35);
      col *= (0.62 + 0.62 * hash(vec2(row, floor(g.x * 0.5)))) * (0.88 + 0.24 * noise(vec2(g.x * 3.0, g.y * 22.0))); col *= mix(1.0, mix(0.22, 1.0, gap) * mix(0.62, 1.12, lift), fade); col = mix(col, col * 0.55, post_ * fade); h = 0.0035 * rod * (0.5 + 0.5 * lift) * fade; rough = 0.78;
    } else if (vUv2.x >= 0.999 && vPaint.a > 0.83) {                          // or the end of a rolled letter: the turns of it, tight round a dark core
      vec2 q = (s - 1.5) * 2.0; float r = length(q); float a = atan(q.y, q.x) / 6.28319; float tone3 = fract(tone_ * 3.7); q += 0.16 * (vec2(tone3, fract(tone_ * 9.1)) - 0.5) * (1.0 - r); r = length(q); a = atan(q.y, q.x) / 6.28319; r += 0.05 * (0.5 - tone3) * sin(a * 12.566 + tone_ * 20.0) * (1.0 - r); float tn = fract(r * (3.4 + 2.6 * tone3) - a + tone_); float e = px * 9.0 + 0.04; float ln = smoothstep(0.16 + e, 0.10, min(tn, 1.0 - tn)) * step(0.20, r); col *= (0.86 + 0.24 * noise(q * 7.0 + tone_ * 40.0)); col = mix(col, col * 0.30, 0.85 * ln * (1.0 - smoothstep(0.02, 0.10, px))); col *= mix(0.16, 1.0, smoothstep(0.16, 0.22, r)); col *= mix(1.0, 0.72, smoothstep(0.86, 1.0, r)); float knob = step(0.52, fract(tone_ * 5.3)); float kr = length(q - vec2(-0.05, 0.07)); col = mix(col, vec3(0.05, 0.03, 0.02), knob * smoothstep(0.40, 0.34, r)); col = mix(col, mix(vec3(0.20, 0.10, 0.045), vec3(0.42, 0.25, 0.12), smoothstep(0.30, 0.0, kr)), knob * smoothstep(0.33 + e, 0.30, r)); rough = 0.9; coat = 0.0;
    } else {
    float w5 = tone_ * 5.0; vec3 own = w5 < 1.0 ? POST0 * 1.5 : w5 < 2.0 ? POST4 * 1.2 : w5 < 3.0 ? POST3 * 1.5 : w5 < 4.0 ? STONE_ : POST2; float plank = fract(s.y / 0.021); float j = smoothstep(0.0, 0.10 + 14.0 * px, min(plank, 1.0 - plank)); float bare = smoothstep(0.52, 0.70, fbm(s * vec2(9.0, 34.0) + seed * 9.0)); float hair = noise(vec2(s.x * 14.0, s.y * 420.0)) * (1.0 - smoothstep(0.001, 0.004, px));
    col = own * (0.80 + 0.36 * grime) * (0.92 + 0.16 * hair); col = mix(col, vec3(0.19, 0.115, 0.06) * (0.7 + 0.6 * hair), 0.75 * bare); col *= mix(0.45, 1.0, j); col = mix(col, col * 1.7 + 0.02, edge * 0.8); h = 0.0012 * j; rough = 0.42; coat = 0.45; if (w5 > 4.0) { metal = 0.12 * (1.0 - bare); rough = 0.44; float nail = smoothstep(0.0032 + px, 0.0018, length(vec2(abs(fract(s.x / 0.062) - 0.5) * 0.062, (plank - 0.22) * 0.021))); col *= 1.0 - 0.70 * nail; } }
  } else if (kind == ${KIND.postplume}) {                        // feathers: small and close, soft at the edge; its number is how dark a spot is
    float nv_ = max(dot(n0, -way), 0.0); vec2 f2 = vec2(atan(vNo.x, vNo.z) * 5.2 + 1.4 * noise(vO.xz * 30.0), vO.y * 74.0 + 1.1 * noise(vO.xz * 24.0 + 7.0)); f2.x += 0.5 * mod(floor(f2.y), 2.0); vec2 fc = fract(f2) - vec2(0.5, 0.92); float ed = length(fc * vec2(1.25, 0.95)); float sc = 1.0 - smoothstep(0.13, 0.02, abs(ed - 0.72)) * smoothstep(-0.02, -0.16, fc.y) * step(abs(vNo.y), 0.86); float fine = 1.0 - smoothstep(0.0009, 0.0036, px); float k = toned ? tone_ : 0.06; k = max(k, 0.34 * smoothstep(0.15, -0.75, n0.y)); col = mix(col, DUSK_ * mix(0.82, 0.34, smoothstep(0.86, 1.0, k)), 0.94 * k); col *= mix(1.0, 0.80 + 0.22 * sc, fine) * (0.93 + 0.12 * noise(vO.xz * 60.0 + vO.y * 40.0)); col += col * 0.28 * pow(1.0 - nv_, 2.2); col = mix(col, col * vec3(0.72, 1.12, 0.98), 0.28 * smoothstep(0.38, 0.50, k) * smoothstep(0.62, 0.50, k)); coat = 0.10; rough = 0.66;
  } else if (kind == ${KIND.postglow}) {                         // somebody has a light on; or the lantern at the spire's end
    vec3 g = tone_ < 0.5 ? vec3(1.0, 0.44, 0.11) : VIOLET_; float nv_ = max(dot(n0, -way), 0.0); float far_ = tone_ > 0.97 ? 0.50 + 0.85 * nv_ * nv_ : tone_ > 0.93 ? 0.40 : tone_ > 0.44 ? GLASS_ * (0.42 + 0.88 * nv_ * nv_) * (0.70 + 0.42 * smoothstep(0.02, 0.10, abs(fbm(vP.xz * 7.0 + vP.y * 5.0) - 0.5))) * (0.80 + 0.35 * noise(vP.xz * 31.0 + vP.y * 23.0)) : 0.62 * (0.75 + 0.45 * noise(vP.xz * 9.0 + vP.y * 7.0)); give = g * far_ * (0.90 + 0.10 * sin(uTime * (1.7 + 2.0 * fract(tone_ * 37.0)) + vP.x * 9.0 + vP.z * 7.0)); col = vec3(0.0); rough = 1.0;
  } else if (kind == ${KIND.postplanet}) {                       // a giant in bands of cloud
    float lat = vO.y / 0.092; float run = atan(vO.z, vO.x) * 2.0; float wav = fbm(vec2(run * 1.6, lat * 7.0) + 3.0); float bd = sin((lat + 0.10 * (wav - 0.5)) * 17.0); col = mix(col, POST0 * 1.5, 0.55 * smoothstep(0.1, 0.8, bd)); col = mix(col, WHITE_, 0.55 * smoothstep(0.2, 0.9, -bd)); vec2 sp = vec2(fract(run / 6.28319 + 0.3) - 0.5, (lat + 0.34) * 0.5); col = mix(col, POST0 * 1.2, smoothstep(0.075, 0.060, length(sp * vec2(1.4, 1.6)))); col *= 0.85 + 0.3 * wav; coat = 0.8; rough = 0.26;
  } else if (kind == ${KIND.postclay}) {                         // a landing brick, or a nest's lip: and birds have stood on it
    float g = noise(p.xy * 60.0 + p.z * 47.0); col *= (0.72 + 0.50 * hash(floor(vec2(p.x + p.z, p.y) * 3.1) + 0.5)) * (0.82 + 0.34 * grime) * (0.88 + 0.24 * g); col = mix(col, WHITE_, 0.62 * smoothstep(0.55, 0.9, n0.y) * smoothstep(0.42, 0.66, noise(p.xz * 27.0 + p.y * 9.0))); h = 0.0016 * g; rough = 0.9;
  } else if (kind == ${KIND.postchart}) {                        // a painted board: five skies side by side, each with its orbits round its lamp
    vec2 q = vec2(p.x + 9.4, p.y); float bay = clamp(floor(q.x / 0.52 + 0.5), -2.0, 2.0); vec2 c = q - vec2(bay * 0.52, 1.945); float e = px * 0.8 + 0.0006; col *= (0.62 + 0.62 * fbm(s * 3.0 + 5.0)) * (1.0 + 0.5 * ga.r); vec3 gold = POST2 * 1.15; float mk = 0.0; float r = length(c); float up_ = step(abs(c.x), 0.248);
    for (int k = 0; k < 4; k++) { float rr = 0.085 + 0.052 * float(k) + 0.012 * hash(vec2(bay, float(k))); float a = 6.28319 * hash(vec2(bay + 7.0, float(k) + 3.0)) + uTime * 0.05 * (float(k) < 1.5 ? 1.0 : -0.6); mk = max(mk, 0.62 * smoothstep(0.0010 + e, 0.0006, abs(r - rr))); mk = max(mk, smoothstep(0.0085 + e, 0.0075, length(c - rr * vec2(cos(a), sin(a))))); } mk *= up_;
    float rays = abs(fract(atan(c.y, c.x) / 0.5236) - 0.5) * 2.0; mk = max(mk, 0.8 * up_ * smoothstep(e, -e, r - 0.072 * (0.72 + 0.28 * pow(rays, 3.0))) * step(0.052, r)); mk = max(mk, smoothstep(0.0014 + e, 0.0008, abs(abs(q.x - bay * 0.52) - 0.254) ) * step(abs(q.x), 1.27)); vec2 rim_ = vec2(1.285 - abs(q.x), min(q.y - 1.325, 2.215 - q.y)); mk = max(mk, smoothstep(0.0022 + e, 0.0014, abs(min(rim_.x, rim_.y))));
    vec2 st = floor(q / 0.034); float tw = hash(st + 5.0); vec2 sc = fract(q / 0.034) - 0.5 - 0.6 * (vec2(hash(st + 1.0), hash(st + 2.0)) - 0.5); mk = max(mk, 0.75 * step(0.80, tw) * smoothstep(0.06 + e * 20.0, 0.02, length(sc)) * step(0.0, min(rim_.x, rim_.y)));
    float worn = smoothstep(0.60, 0.78, fbm(s * 5.0 + 17.0)); mk *= 1.0 - 0.55 * worn; col = mix(col, gold, mk); metal = 0.55 * mk; rough = mix(0.42, 0.30, mk); coat = 0.38; h = 0.0006 * mk;
`;
// His marble, as assay.js has it for a head that is held upright; the helmet over it is smooth, and takes no shade of locks.
const REAL = {
  laid: `
  bool bust_ = kind == ${KIND.carved} && vPaint.a > 0.45 && distance(p.xz, vec2(${f4(BUST.x)}, ${f4(BUST.z)})) < 0.40; vec3 cast_ = n0; float true_ = 0.0;
  if (bust_ && p.y < ${f4(BUST.top + 0.0006)}) {                          // his pillar's foot and cap: a grey marble, veined right through, so that no edge of it is drawn out
    bust_ = false; vec3 q = p * 4.3; vec2 q2 = vec2(q.x + 0.6 * q.z, q.y - 0.5 * q.z + 0.3 * q.x); vec2 bend_ = 1.4 * vec2(fbm(q2 * 1.1 + 2.0), fbm(q2 * 1.1 + 8.0)); float v1 = smoothstep(0.040 + px, 0.004, abs(fbm(q2 * 1.3 + bend_) - 0.48)) * smoothstep(0.30, 0.60, noise(q2 * 1.7 + 3.0)); float v2 = smoothstep(0.022 + px, 0.004, abs(fbm(q2 * 3.1 - bend_ + 11.0) - 0.50));
    vec3 own_ = mix(STONE_ * 0.92, STONE_ * vec3(1.10, 1.12, 1.16), smoothstep(0.30, 0.70, fbm(q2 * 0.9 + 5.0))); own_ = mix(own_, STONE_ * vec3(0.44, 0.45, 0.50), 0.60 * v1 + 0.22 * v2); col = mix(own_, own_ * 1.12, edge * 0.6) * (0.90 + 0.16 * grime); rough = 0.44; coat = 0.18; h = 0.0;
  }
  if (bust_) {
    vec2 g_ = vec2(${Math.sin(BUST.gaze).toFixed(6)}, ${Math.cos(BUST.gaze).toFixed(6)}); vec3 ox = dFdx(vO); vec3 oy = dFdy(vO); float up_ = vO.y / ${f4(BUST.high)}; vec3 o3 = vec3(vO.x * g_.y - vO.z * g_.x, vO.y, vO.x * g_.x + vO.z * g_.y);
    float r2_ = max(dot(o3.xz, o3.xz), 1e-5); float turn_ = atan(o3.x, o3.z); vec2 at_ = vec2(fract(0.5 + turn_ / 6.2831853), up_); ox = vec3(ox.x * g_.y - ox.z * g_.x, ox.y, ox.x * g_.x + ox.z * g_.y); oy = vec3(oy.x * g_.y - oy.z * g_.x, oy.y, oy.x * g_.x + oy.z * g_.y);
    vec2 gx = vec2((o3.z * ox.x - o3.x * ox.z) / r2_ / 6.2831853, ox.y / ${f4(BUST.high)}); vec2 gy = vec2((o3.z * oy.x - o3.x * oy.z) / r2_ / 6.2831853, oy.y / ${f4(BUST.high)});
    vec3 m_ = textureGrad(uBust, at_, gx, gy).rgb; vec2 l_ = m_.xy * 2.0 - 1.0; float o_ = sqrt(max(0.0, 1.0 - dot(l_, l_))); vec2 e_ = vec2(sin(turn_), cos(turn_));
    vec3 k_ = normalize(vec3(l_.x * e_.y + o_ * e_.x, l_.y, -l_.x * e_.x + o_ * e_.y)); cast_ = vec3(k_.x * g_.y + k_.z * g_.x, k_.y, k_.z * g_.y - k_.x * g_.x);
    float helm_ = smoothstep(0.560, 0.610, up_ + 0.10 * clamp(-o3.z / 0.15, 0.0, 1.0)); float loose_ = max(max(smoothstep(0.046, 0.062, abs(o3.x)), smoothstep(0.02, 0.0, o3.z)), smoothstep(0.330, 0.300, up_)) * (1.0 - helm_);      // his hair and beard, where the few triangles are farther from the scan than on his face
    float near_ = abs(m_.z - min(sqrt(r2_) / ${f4(BUST.reach)}, 1.0)) * ${f4(BUST.reach)}; float bare_ = smoothstep(0.222, 0.242, up_);      // near_: what stands behind a lock does not wear the lock. His own foot is under bare_
    true_ = smoothstep(0.10, 0.50, dot(cast_, n0)) * (1.0 - smoothstep(0.0040 + 0.0040 * loose_, 0.0090 + 0.0080 * loose_, near_)) * bare_ * uPhotos;
    vec3 fine_ = normalize(mix(n0, cast_, true_)); vec2 form_ = smoothstep(vec2(0.24), vec2(0.88), 0.5 + 0.5 * vec2(dot(vec3(abs(n0.x), n0.y, abs(n0.z)), vec3(0.355, 0.865, 0.355)), dot(vec3(abs(fine_.x), fine_.y, abs(fine_.z)), vec3(0.355, 0.865, 0.355)))); col *= min(mix(vec3(0.34, 0.29, 0.31), vec3(1.16), form_.y) / mix(vec3(0.34, 0.29, 0.31), vec3(1.16), form_.x), mix(1.9, 1.15, loose_));      // as sets.js has it, but no spot in the hair comes out much brighter for it: at his temple one shone
    float st_ = 0.0030; float bend_ = textureGrad(uBust, at_ + vec2(st_, 0.0), gx, gy).r - textureGrad(uBust, at_ - vec2(st_, 0.0), gx, gy).r + textureGrad(uBust, at_ + vec2(0.0, st_), gx, gy).g - textureGrad(uBust, at_ - vec2(0.0, st_), gx, gy).g;      // hollow or ridge, from how the way it leans changes
    float cut_ = clamp(bend_ * 1.5, -0.62, 0.30) * bare_ * (1.0 - smoothstep(0.010, 0.022, near_)) * mix(0.75, 1.0, loose_); vec3 q = vO * 9.0; float vein_ = smoothstep(0.050, 0.0, abs(fbm(q.xy * 0.55 + q.z * 0.5 + 23.0) - 0.47));
    float worn_ = 1.0 - bare_; vec3 own_ = mix(vec3(0.38, 0.36, 0.34), vec3(1.02), smoothstep(0.10, 0.62, mix(0.60, tone_, (0.45 + 0.55 * loose_) * bare_ * (1.0 - helm_)))) * (1.0 + cut_) * (0.80 + 0.26 * fbm(q.xy * 3.1 + q.zx * 1.7)) * (1.0 - worn_ * (0.08 + 0.20 * smoothstep(0.36, 0.78, fbm(q.xy * 6.0 + q.zy * 5.0 + 3.0)) + 0.20 * (noise(vO.xy * 190.0 + vO.zz * 140.0) - 0.4))) * mix(vec3(1.0), vec3(0.78, 0.76, 0.77), 0.40 * vein_);
    own_ *= 1.0 + 0.10 * (fbm(vO.xy * 34.0 + vO.zz * 21.0) - 0.5) + 0.10 * (1.0 - smoothstep(0.0008, 0.003, px)) * (noise(vO.xy * 420.0 + vO.zz * 310.0) - 0.5); own_ *= mix(1.0, 0.45, smoothstep(0.006, 0.020, near_) * loose_ * bare_); float sunk_ = (textureLod(uBust, at_, 5.2).b - textureLod(uBust, at_, 1.2).b) * ${f4(BUST.reach)}; own_ *= mix(1.0, 0.34, smoothstep(0.0015, 0.0110, sunk_) * max(loose_, 0.55) * bare_ * (1.0 - helm_));      // and what lies deeper than what is round it, by the same picture own_ *= mix(vec3(0.82, 0.74, 0.66), vec3(1.0), smoothstep(-0.30, 0.02, cut_) * smoothstep(0.15, 0.50, mix(0.60, tone_, loose_ * bare_)));      // its grain, and what has stayed brown in the hollows
    col *= mix(vec3(1.0), own_ * MARBLE_, 0.95 * uPhotos); rough = mix(rough, NIGHTLY ? 0.56 : 0.42, 0.9 * uPhotos); if (NIGHTLY) coat = mix(coat, 0.08, uPhotos); float pit_ = smoothstep(0.34, 0.06, tone_) * bare_ * loose_ * uPhotos; rough = mix(rough, 0.96, pit_); coat *= 1.0 - pit_; L3 *= 1.0 - 0.55 * pit_;      // nothing shines in the hollows of his hair L3.xy *= mix(vec2(1.0), vec2(NIGHTLY ? 0.74 : 0.80, NIGHTLY ? 0.40 : 0.92), helm_);      // the ring of lamps is over him: less of it on the helmet, or that is all one sees
  }
`,
  turned: '  if (bust_) n = normalize(mix(n, cast_, true_));\n',
};
const photos = photographed({ lay: [], pictures: { uPainting: { file: 'bird-and-ivy/color.webp', srgb: true }, uBust: { file: 'phocion/relief.webp', round: true } }, ...REAL });
const INK = {
  day: { POST: ['#8a2c1e', '#2f2320', '#d2a65c', '#5f7040', '#35607e'], STONE_: '#d6cbb5', WHITE_: '#efeade', DUSK_: '#7d8694', VIOLET_: '#8a60ff', FIELD_: '#8a2c1e', DARK_: '#1d3f45', MORTAR_: '#a8977c' },
  night: { POST: ['#5a2350', '#1b1a2b', '#c0914f', '#2f6258', '#2b4a86'], STONE_: '#968da6', WHITE_: '#b9b3cc', DUSK_: '#5f6480', VIOLET_: '#7230ff', FIELD_: '#5a2350', DARK_: '#17182c', MORTAR_: '#7d7488' },
};
function painted(day) {
  const inks = Object.fromEntries(Object.entries(INK[day ? 'day' : 'night']).flatMap(([name, v]) => (Array.isArray(v) ? v.map((css, i) => [name + i, css]) : [[name, v]])));
  const own = pictures(day);
  return { head: own.head + 'const vec2 EDGE_[' + EDGE.length + '] = vec2[' + EDGE.length + '](' + EDGE.map(([x, y]) => 'vec2(' + x.toFixed(3) + ', ' + y.toFixed(3) + ')').join(', ') + ');\nfloat taper(vec2 p, vec2 a, vec2 b, float ra, float rb) { vec2 d = b - a; float t = clamp(dot(p - a, d) / dot(d, d), 0.0, 1.0); return length(p - a - d * t) - mix(ra, rb, t); }\nfloat crest(float f, float v, float e) { float swell = 0.08 + max(0.67 * pow(f, 1.9), 0.36 * exp(-f * 9.0)); vec2 c = (vec2(f > 0.70 ? f - 1.17 : f - 0.17, v) - vec2(0.0, 0.52)) * vec2(1.45, 1.0); float turn = smoothstep(e, -e, abs(length(c) - 0.25) - 0.085) * (1.0 - smoothstep(e, -e, c.x) * smoothstep(e, -e, c.y + 0.1)); return max(smoothstep(-e, e, swell - v), turn) * smoothstep(-e, e, v) * smoothstep(-e, e, 1.0 - v); }\n', kinds: own.kinds + KINDS, inks: { ...own.inks, ...inks }, words: { ...own.words, NIGHTLY: String(!day), MARBLE_: day ? 'vec3(0.72, 0.74, 0.76)' : 'vec3(0.92, 1.12, 1.14)', GLASS_: day ? '0.95' : '1.30', RUN_: day ? '0.85' : '0.30', MID_: 'vec2(' + C.map((v) => v.toFixed(3)).join(', ') + ')' } };
}

// As smithy.js has them. The three: the ring of lamps; the cap's daylight, or after hours the violet lantern in the spire; the door.
export const LOOK = {
  day: {
    tint: [['#ffb566', 1], ['#fff1d8', 1], ['#d6e2f0', 1]], gain: [2.2, 1.45, 0.9], leaf: 0.80, deeper: 0.55, pictures: painted(true), photos,
    sources: [{ at: [C[0], 4.2, C[1]], size: 0.8, tint: ['#ffb566', 1] }, { at: [C[0], 11.4, C[1]], size: 0.9, tint: ['#fff1d8', 1] }, { at: [-7.1, 1.4, C[1]], size: 1.0, tint: ['#d6e2f0', 1] }],
    ambient: ['#c0b294', 0.12], fire: [C[0], 4.2, C[1], 0], outside: ['#d4dfe8', 1.0], louvre: [C[0], 11.4, C[1], 2.4], lid: 9.6, trodden: C, dado: ['#8a2c1e', 1], band: ['#2f2320', 1], tub: C, extra: ['#fff0d0'], shown: 1,
  },
  night: {
    tint: [['#ffa850', 1], ['#7a4cff', 1], ['#7f8cf0', 1]], gain: [6.2, 1.25, 1.1], leaf: 0.40, deeper: 0.55, pictures: painted(false), photos,
    sources: [{ at: [C[0], 4.2, C[1]], size: 0.8, tint: ['#ffa850', 1] }, { at: [C[0], 15.6, C[1]], size: 1.0, tint: ['#7a4cff', 1] }, { at: [-7.1, 1.4, C[1]], size: 1.0, tint: ['#7f8cf0', 1] }],
    ambient: ['#6a5a98', 0.10], fire: [C[0], 4.2, C[1], 0], outside: ['#1d2358', 0.8], louvre: [C[0], 15.6, C[1], 1.6], lid: 9.6, trodden: C, dado: ['#5a2350', 1], band: ['#1b1a2b', 1], tub: C, extra: ['#ffe2b0'], shown: 1,
  },
};
const ease = (x) => { const k = Math.min(1, Math.max(0, x)); return k * k * (3 - 2 * k); };
const span = (t, a, b) => ease((t - a) / (b - a));                    // 0 before a, 1 after b
const even = (t, a, b) => Math.min(1, Math.max(0, (t - a) / (b - a)));

const ANSWERS = ['Yes', 'Yes, and don’t ask again', 'No'];
const IDS = ['post-yes', 'post-always', 'post-no'];
const ROMAN = ['I', 'II', 'III', 'IV', 'V'];
const HERS = 1;                                                       // the bay her ship is in
const REST = ['working', 'blocked', 'done', 'idle', 'working'];         // as Herdr reports them; hers is by whether she waits
const DARKS = [3, 0, 4, 2];                                           // which does not answer, one a time round
const TINTS = { working: '#ffb23e', blocked: '#ff2a16', done: '#38d07a', idle: '#8fb8e8', unknown: '#000000' };
const DOWN = 2.9;                                                     // seconds from her ship to the desk
const AWAY = 9;                                                       // and how long she is gone with an answer
const LONG = 600;                                                     // a wait that is too long, seconds
const INKED = '#33211a';
const RED = '#a3271a';
const SLANT = { italic: true };
const STRONG = { weight: 600 };

export function make(ctx, { plan, mode, set, parts, uniforms, group, spots, state }) {
  const { THREE, rig } = ctx;
  const day = mode === 'day';
  const G = set.ground;
  const glow = uniforms.uGlow.value;
  const cards = uniforms.uCards.value;
  const extra = uniforms.uExtra.value;
  const V = (a) => new THREE.Vector3(...a);
  const up3 = ([x, y, z]) => [x, y + G, z];
  const GOLD = day ? '#e0b563' : '#dba655';

  // ---- what is written ----

  const face = (g, px, o) => { g.font = rig.font('serif', px, o); };
  const fit = (g, text, px, wide, o) => face(g, rig.fitPx(g, text, wide, px, 'serif', o), o);
  const on = (name) => { const [x, y, z, ...a] = spots[name]; return [[x, y + G, z], a.slice(0, 3), a.slice(3, 6)]; };      // post.py ways()
  // A sheet that lies on something: on the room, or on one of its parts that moves.
  function slate(name, w, h, px, draw = () => {}, onto = null) {
    const mesh = paper(ctx, ...on(name), w, h, draw, px);
    if (onto) { mesh.position.sub(onto.position); onto.add(mesh); } else group.add(mesh);
    return { mesh, write(fn) { rig.redraw(mesh.material.map, (g, W, H) => { g.clearRect(0, 0, W, H); fn(g, W, H); }); } };
  }
  ANSWERS.forEach((text, i) => slate('key' + i, 0.37, 0.17, 1500, (g, W, H) => { g.textAlign = 'center'; g.fillStyle = INKED; face(g, H * 0.24, STRONG); g.fillText(String(i + 1), W * 0.10, H * 0.32); fit(g, text, H * 0.34, W * 0.86, STRONG); g.fillText(text, W / 2, H * 0.66); }, parts['key' + i]));
  const question = slate('question', 1.34, 0.86, 760, () => {}, parts.roll);
  const sayQuestion = (sent) => question.write((g, W, H) => {
    g.textAlign = 'center'; g.fillStyle = sent === null ? RED : '#24603a'; const head = sent === null ? (state.long ? 'WAITING TOO LONG' : 'LOOK HERE') : 'SENT'; fit(g, head, H * 0.095, W * 0.9, STRONG); g.fillText(head, W / 2, H * 0.13); g.fillRect(W * 0.08, H * 0.165, W * 0.84, H * 0.006);
    g.fillStyle = INKED; fit(g, 'Bring staging up to date', H * 0.135, W * 0.88, STRONG); g.fillText('Bring staging up to date', W / 2, H * 0.33);
    g.fillStyle = 'rgba(60,34,18,0.10)'; g.fillRect(W * 0.14, H * 0.41, W * 0.72, H * 0.155); g.fillStyle = '#4a2c18'; g.font = rig.font('mono', H * 0.075, { weight: 500 }); g.fillText('npm run migrate staging', W / 2, H * 0.512);
    g.fillStyle = INKED; if (sent === null) { fit(g, 'Do you want to proceed?', H * 0.125, W * 0.86, SLANT); g.fillText('Do you want to proceed?', W / 2, H * 0.72); } else { fit(g, ANSWERS[sent], H * 0.135, W * 0.86, STRONG); g.fillText(ANSWERS[sent], W / 2, H * 0.72); }
    g.fillStyle = '#5c3218'; const foot = sent === null ? 'One press picks an answer. The second sends it.' : 'One key must never approve anything.'; fit(g, foot, H * 0.068, W * 0.88, SLANT); g.fillText(foot, W / 2, H * 0.90);
  });
  const heading = slate('heading', 2.04, 0.19, 760);
  const sayHeading = () => heading.write((g, W, H) => { g.textAlign = 'center'; const some = waiting(); g.fillStyle = some ? (day ? '#ff9a78' : '#ff8a68') : GOLD; const text = some ? 'WHO NEEDS YOU:  BAY ' + ROMAN[HERS] : 'NOBODY NEEDS YOU'; fit(g, text, H * 0.66, W * 0.94, STRONG); g.fillText(text, W / 2, H * 0.73); });
  // Five plates on one sheet: what each machine is doing, or when it was last seen.
  const PITCH = 0.52;
  const [first, last] = [spots.plate0, spots.plate4];
  const plates = paper(ctx, up3([0, 1, 2].map((k) => (first[k] + last[k]) / 2)), first.slice(3, 6), first.slice(6, 9), PITCH * 4 + 0.44, 0.19, () => {}, 1000);
  group.add(plates);
  const how = (i) => (state.dark === i ? 'unknown' : i === HERS ? (waiting() ? 'blocked' : 'working') : REST[i]);
  const sayPlates = () => rig.redraw(plates.material.map, (g, W, H) => {
    g.clearRect(0, 0, W, H); const k = W / (PITCH * 4 + 0.44); g.textAlign = 'center';
    for (let i = 0; i < 5; i += 1) {
      const x = (0.22 + PITCH * i) * k; const wide = 0.41 * k; const dark = state.dark === i;
      g.fillStyle = dark ? '#4c4336' : INKED; fit(g, 'BAY ' + ROMAN[i], H * 0.36, wide, STRONG); g.fillText('BAY ' + ROMAN[i], x, H * 0.42);
      const line = dark ? 'last seen ' + state.seen : how(i) === 'blocked' ? 'needs you' : how(i); g.fillStyle = dark ? '#4c4336' : how(i) === 'blocked' ? RED : '#5a4030'; fit(g, line, H * 0.36, wide, SLANT); g.fillText(line, x, H * 0.84);
    }
  });
  slate('rack', 1.26, 0.096, 900, (g, W, H) => { g.textAlign = 'center'; g.fillStyle = GOLD; const t = 'A ROW TO A BAY, EIGHT BERTHS TO A ROW'; fit(g, t, H * 0.52, W * 0.92, STRONG); g.fillText(t, W / 2, H * 0.68); });
  slate('holes', 1.328, 1.10, 1100, (g, W, H) => {                      // the number of each berth, on the strips the shelves carry
    g.textAlign = 'center'; g.fillStyle = INKED; face(g, H * 0.0125, STRONG);
    for (let j = 0; j < 5; j += 1) for (let i = 0; i < 8; i += 1) g.fillText(ROMAN[j] + ' · ' + (i + 1), W * ((i + 0.5) / 8), H * (0.02 + 1.06 * (1 - j / 5)) / 1.10 + H * 0.0043);
  });
  slate('orbit', 0.38, 0.104, 1800, (g, W, H) => { g.textAlign = 'center'; g.fillStyle = INKED; ['The first session is the planet,', 'and the rest are moons.'].forEach((t, i) => { fit(g, t, H * 0.36, W * 0.93, i ? SLANT : STRONG); g.fillText(t, W / 2, H * (0.42 + 0.40 * i)); }); });
  // What a museum's label says, cut into the pillar and gilt, and painted on the wall under the old painting.
  slate('name', 0.235, 0.17, 1500, (g, W, H) => { g.textAlign = 'center'; g.fillStyle = GOLD; fit(g, 'PHOCION', H * 0.36, W * 0.94, STRONG); g.fillText('PHOCION', W / 2, H * 0.36); ['so called: a head that was', 'once on a statue of Hermes'].forEach((t, i) => { fit(g, t, H * 0.17, W * 0.88, SLANT); g.fillText(t, W / 2, H * (0.64 + 0.21 * i)); }); });
  slate('bird', 0.62, 0.094, 1200, (g, W, H) => {
    g.textAlign = 'center'; g.fillStyle = GOLD; const t = 'BIRD AND IVY'; fit(g, t, H * 0.52, W * 0.94, STRONG); g.fillText(t, W / 2, H * 0.44); const s = 'from a Roman wall, 2nd–3rd century'; fit(g, s, H * 0.38, W * 0.94, SLANT); g.fillText(s, W / 2, H * 0.88);
    const some = (i) => Math.abs(Math.sin(i * 12.9898) * 43758.5453) % 1; g.globalCompositeOperation = 'destination-out';      // rubbed as the red under it is
    for (let i = 0; i < 90; i += 1) { g.globalAlpha = 0.20 + 0.5 * some(i + 0.3); g.beginPath(); g.ellipse(W * some(i), H * some(i + 0.5), H * (0.01 + 0.07 * some(i + 0.7) ** 3), H * (0.01 + 0.04 * some(i + 0.9) ** 3), 3 * some(i), 0, 7); g.fill(); }
  });
  slate('letter', 0.130, 0.100, 3200, (g, W, H) => { g.textAlign = 'left'; g.fillStyle = INKED; fit(g, 'Advertiser A', H * 0.17, W * 0.62, STRONG); g.fillText('Advertiser A', W * 0.07, H * 0.24); g.textAlign = 'center'; fit(g, 'Daily Report', H * 0.17, W * 0.62, SLANT); g.fillText('Daily Report', W * 0.66, H * 0.92); }, parts.letter);
  const page = paper(ctx, ...on('page'), 0.122, 0.095, (g, W, H) => {
    g.textAlign = 'left'; g.fillStyle = RED; fit(g, 'report.csv', H * 0.17, W * 0.8, STRONG); g.fillText('report.csv', W * 0.07, H * 0.20); g.fillStyle = INKED; g.globalAlpha = 0.7;
    for (let r = 0; r < 6; r += 1) for (let c = 0; c < 4; c += 1) g.fillRect(W * (0.07 + 0.225 * c), H * (0.32 + 0.105 * r), W * (0.10 + 0.085 * ((r * 7 + c * 5) % 3) / 2), H * 0.030);
    g.globalAlpha = 0.35; for (let r = 0; r < 7; r += 1) g.fillRect(W * 0.05, H * (0.285 + 0.105 * r), W * 0.90, H * 0.006);
  }, 3200);
  page.position.sub(parts.page.position);
  parts.page.add(page);
  const verdict = slate('verdict', 0.85, 0.58, 1000);
  const sayVerdict = (k) => verdict.write((g, W, H) => {
    g.textAlign = 'center'; g.fillStyle = GOLD;
    if (k === 0) { fit(g, 'A rebuild has to beat', H * 0.16, W * 0.90, STRONG); g.fillText('A rebuild has to beat', W / 2, H * 0.40); g.fillText('what it replaces.', W / 2, H * 0.62); return; }
    // Nineteen little ships, and which of them won.
    for (let i = 0; i < 19; i += 1) { const [x, y] = [W * (0.095 + 0.09 * (i % 10) + (i > 9 ? 0.045 : 0)), H * (i > 9 ? 0.29 : 0.14)]; const lost = i === 18; g.fillStyle = lost ? (k === 2 ? '#ff7a58' : '#6b4a34') : GOLD; g.beginPath(); g.moveTo(x - W * 0.030, y - H * 0.02); g.quadraticCurveTo(x, y + H * 0.065, x + W * 0.034, y - H * 0.045); g.quadraticCurveTo(x + W * 0.010, y - H * 0.005, x - W * 0.030, y - H * 0.02); g.fill(); }
    g.fillStyle = GOLD;
    if (k === 1) { fit(g, '18 of 19 builds won.', H * 0.17, W * 0.92, STRONG); g.fillText('18 of 19 builds won.', W / 2, H * 0.58); fit(g, 'Only a win earns a merge.', H * 0.12, W * 0.90, SLANT); g.fillText('Only a win earns a merge.', W / 2, H * 0.82); } else { fit(g, 'The Invisible Jet', H * 0.14, W * 0.9, SLANT); g.fillText('The Invisible Jet', W / 2, H * 0.52); fit(g, '6.0 against 6.2', H * 0.18, W * 0.90, STRONG); g.fillText('6.0 against 6.2', W / 2, H * 0.71); g.fillStyle = '#ff8a66'; fit(g, 'Not merged.', H * 0.12, W * 0.9, STRONG); g.fillText('Not merged.', W / 2, H * 0.90); }
  });

  // ---- the lamps that say how a machine is: five domes of glass over the perches, and hers ----

  const LAMPS = 6;
  const tints = { value: Array.from({ length: LAMPS }, () => new THREE.Vector4(0, 0, 0, 1)) };
  {
    const [P, N, L, I] = [[], [], [], []];
    [...ROMAN.map((_, i) => spots['state' + i]), spots.waiting].forEach((c, n) => {
      const R = n === 5 ? 0.076 : 0.044;
      const [cx, cy, cz] = up3(c);
      const from = P.length / 3;
      for (let j = 0; j <= 9; j += 1) for (let k = 0; k <= 24; k += 1) { const [a, b] = [(j / 9) * (Math.PI / 2), (k / 24) * Math.PI * 2]; const v = [Math.cos(a) * Math.cos(b), -Math.sin(a) * 1.25, Math.cos(a) * Math.sin(b)]; P.push(cx + R * v[0], cy + R * v[1], cz + R * v[2]); N.push(...v); L.push(n); }
      for (let j = 0; j < 9; j += 1) for (let k = 0; k < 24; k += 1) { const q = from + j * 25 + k; I.push(q, q + 1, q + 26, q, q + 26, q + 25); }
    });
    const g = new THREE.BufferGeometry();
    for (const [name, list, size] of [['position', P, 3], ['normal', N, 3], ['which', L, 1]]) g.setAttribute(name, new THREE.Float32BufferAttribute(list, size));
    g.setIndex(I);
    const m = new THREE.Mesh(g, new THREE.ShaderMaterial({
      uniforms: { uLamp: tints }, side: THREE.DoubleSide,
      vertexShader: 'attribute float which; uniform vec4 uLamp[6]; varying vec3 vN; varying vec3 vW; varying vec4 vL; varying float vDown; void main() { vL = uLamp[int(which + 0.5)]; vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz; vN = normalize(normal); vDown = -normal.y; gl_Position = projectionMatrix * viewMatrix * w; }',
      fragmentShader: 'varying vec3 vN; varying vec3 vW; varying vec4 vL; varying float vDown; void main() { vec3 n = normalize(vN); vec3 e = normalize(cameraPosition - vW); float nv = abs(dot(n, e)); float streak = smoothstep(0.90, 0.97, dot(n, normalize(e + vec3(0.25, 0.55, 0.0)))); vec3 c = vL.rgb * (0.30 + 1.5 * pow(nv, 3.0)) * vL.a + vec3(0.020, 0.024, 0.028) + vec3(0.9) * streak * 0.55 + vL.rgb * 0.3 * pow(1.0 - nv, 2.0) * vL.a + vec3(0.10, 0.11, 0.12) * pow(1.0 - nv, 2.5); gl_FragColor = vec4(c, 1.0); \n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n }',
    }));
    m.name = 'inside-states';
    group.add(m);
    // And the light each throws on the painted board behind it.
    const [B, S, W, Q] = [[], [], [], []];
    ROMAN.forEach((_, i) => {
      const [cx, cy, cz] = up3(spots['state' + i]);
      for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { B.push(cx + 0.25 * a, cy - 0.10 + 0.34 * b, cz - 0.1325); S.push(a, b); W.push(i); }
      Q.push(...[0, 1, 2, 0, 2, 3].map((k) => 4 * i + k));
    });
    const pool = new THREE.BufferGeometry();
    for (const [name, list, size] of [['position', B, 3], ['spread', S, 2], ['which', W, 1]]) pool.setAttribute(name, new THREE.Float32BufferAttribute(list, size));
    pool.setIndex(Q);
    const thrown = new THREE.Mesh(pool, new THREE.ShaderMaterial({
      uniforms: { uLamp: tints }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
      vertexShader: 'attribute vec2 spread; attribute float which; uniform vec4 uLamp[6]; varying vec2 vS; varying vec4 vL; void main() { vS = spread; vL = uLamp[int(which + 0.5)]; gl_Position = projectionMatrix * viewMatrix * modelMatrix * vec4(position, 1.0); }',
      fragmentShader: 'varying vec2 vS; varying vec4 vL; void main() { float r = length(vec2(vS.x, (vS.y - 0.25) * (vS.y > 0.25 ? 1.33 : 0.80))); float a = pow(max(1.0 - r, 0.0), 1.6) * (0.35 + 0.65 * smoothstep(0.42, 0.10, vS.y)) * vL.a * ' + (day ? '0.34' : '0.42') + '; gl_FragColor = vec4(vL.rgb * a, a); \n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n }',
    }));
    thrown.renderOrder = 3;
    thrown.name = 'inside-thrown';
    group.add(thrown);
  }
  const lampOf = (css) => { const c = rig.color(css, 1); return [c.r, c.g, c.b]; };
  const COLOURS = Object.fromEntries(Object.entries(TINTS).map(([k, css]) => [k, lampOf(css)]));

  // ---- what is in the air ----

  const beam = shaft(ctx, day ? { corner: [C[0] - 0.5, 11.55 + G, C[1] - 0.5], u: [1, 0, 0], v: [0, 0, 1], way: [-0.167, -0.872, -0.46], long: 6.4, tint: [1.0, 0.93, 0.76], strength: 0.62 } : { corner: [C[0] - 0.66, 15.9 + G, C[1] - 0.66], u: [1.32, 0, 0], v: [0, 0, 1.32], way: [0, -1, 0], long: 15.5, tint: [0.42, 0.24, 1.0], strength: 0.060 });
  const lit = wicks(ctx, spots.flames, G, 0.085);
  const dust = sparks(ctx, 46, { size: 0.0085, life: 9, drift: true, fall: 0, tint: day ? [0.9, 0.8, 0.6] : [0.55, 0.40, 1.0] });
  dust.uniforms.uAt.value.set(C[0], G + 1.2, C[1]); dust.uniforms.uWay.value.set(0.01, 0.16, 0); dust.uniforms.uSpread.value = 1.5; dust.uniforms.uUp.value = 0.22;
  const struck = sparks(ctx, 26, { size: 0.016, life: 1.0, fall: 0.7, tint: [0.8, 0.8, 0.85] });
  // Feathers, let go somewhere up there: each comes down by itself, swinging.
  const N = 12;
  const seeds = Float32Array.from({ length: N * 4 }, (_, i) => { const v = Math.sin(i * 91.7 + 3) * 43758.5453; return v - Math.floor(v); });
  const down = new THREE.Mesh(many(THREE, { position: [[-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3], index: [0, 1, 2, 0, 2, 3] }, N, [['aSeed', seeds, 4]]), new THREE.ShaderMaterial({
    uniforms: { uTime: { value: 0 }, uAt: { value: new THREE.Vector3(C[0], G, C[1]) }, uTint: { value: V(day ? [0.80, 0.76, 0.68] : [0.36, 0.30, 0.52]) } }, transparent: true, depthWrite: false, side: THREE.DoubleSide,
    vertexShader: 'attribute vec4 aSeed; uniform float uTime; uniform vec3 uAt; varying vec2 vS; varying float vA; void main() { float k = fract(uTime * (0.020 + 0.012 * aSeed.w) + aSeed.x); float y = 10.4 * (1.0 - k); float sw = uTime * (0.9 + 0.5 * aSeed.y) + aSeed.z * 40.0; float a = aSeed.y * 6.283; float r = 0.35 + 1.55 * aSeed.z; vec3 c = uAt + vec3(cos(a) * r + 0.22 * sin(sw), y, sin(a) * r + 0.18 * cos(sw * 0.8)); float yaw = a + 0.5 * sin(sw * 0.5) + uTime * 0.25; float roll = 0.75 * cos(sw); vec3 along = vec3(cos(yaw), 0.35 * sin(sw), sin(yaw)); vec3 over = normalize(vec3(-sin(yaw) * cos(roll), sin(roll), cos(yaw) * cos(roll))); vec4 w = modelMatrix * vec4(c + along * position.x * 0.042 + over * position.y * 0.014, 1.0); vS = position.xy; vA = smoothstep(0.0, 0.05, k) * smoothstep(1.0, 0.985, k); gl_Position = projectionMatrix * viewMatrix * w; }',
    fragmentShader: 'uniform vec3 uTint; varying vec2 vS; varying float vA; void main() { float w = 0.85 * pow(max(0.0, 1.0 - vS.x * vS.x), 0.5) * (vS.x < -0.7 ? 0.10 : 1.0); float a = smoothstep(w + 0.10, w - 0.05, abs(vS.y - 0.25 * vS.x * vS.x)); float quill = smoothstep(0.10, 0.04, abs(vS.y - 0.25 * vS.x * vS.x)); if (a * vA < 0.02) discard; gl_FragColor = vec4(uTint * (0.75 + 0.35 * quill + 0.12 * sin((vS.x + abs(vS.y) * 0.6) * 40.0)), a * vA); \n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n }',
  }));
  down.frustumCulled = false;
  down.renderOrder = 4;
  down.name = 'feathers';
  group.add(down);
  // Red round her lamp while she waits, and round the moon that does.
  const halo = (size) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(size, size), new THREE.ShaderMaterial({ uniforms: { uUp: { value: 0 }, uTint: { value: V([1, 0.09, 0.03]) } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, vertexShader: 'varying vec2 vS; void main() { vS = position.xy / ' + (size / 2).toFixed(4) + '; vec4 c = viewMatrix * modelMatrix * vec4(0.0, 0.0, 0.0, 1.0); c.xy += position.xy; c.z += 0.05; gl_Position = projectionMatrix * c; }', fragmentShader: 'uniform float uUp; uniform vec3 uTint; varying vec2 vS; void main() { float r = length(vS); float a = (0.5 * pow(max(1.0 - r, 0.0), 2.2) + 1.2 * pow(max(1.0 - r * 4.0, 0.0), 1.5)) * uUp; gl_FragColor = vec4(uTint * a, a); \n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n }' })); m.renderOrder = 7; m.frustumCulled = false; group.add(m); return m; };
  const redLamp = halo(0.85);
  redLamp.position.set(...up3(spots.waiting)); redLamp.position.y -= 0.05;
  if (spots.lantern) { const far = halo(4.6); far.position.set(...up3(spots.lantern)); far.material.uniforms.uTint.value.set(0.34, 0.16, 1.0); far.material.uniforms.uUp.value = 0.42; }
  const redMoon = halo(0.26);
  redMoon.position.set(...spots.pulsing);
  parts.moon2.add(redMoon);
  group.add(beam.mesh, lit.mesh, dust.mesh, struck.mesh);

  // ---- what moves ----

  const home = new Map(Object.values(parts).map((m) => [m, m.position.clone()]));
  const done = (state.done ??= {});
  state.dove ??= 'up';                                                // at her ship; 'down' at the desk; 'gone' with an answer
  state.picked ??= -1;
  state.dark ??= -1;
  state.asks ??= 0;
  state.weighed ??= 0;
  state.long ??= false;
  const now = { ring: -99, fly: -99, pick: -99, pressed: -1, ask: -99, orbit: -99, letter: -99, weigh: -99, told: null, spin: 0, was: state.weighed, since: null, flap: 0, unroll: state.dove === 'down' ? 1 : 0, plates: '' };
  function waiting() { return state.dove !== 'gone'; }
  // Her ways: down from the bow round the room to her perch; and off up the shaft, or back from it to the bow. As curves, over the ground.
  const [H, Q] = [V(up3(spots.home)), V(up3(spots.perch))];
  const at = (x, y, z) => new THREE.Vector3(x, y + G, z);
  const ways = {
    down: new THREE.CatmullRomCurve3([H, at(-11.1, 3.75, 142.75), at(-9.9, 3.45, 141.55), at(-8.35, 2.75, 142.3), at(-8.45, 2.25, 143.9), at(-9.9, 1.95, 144.3), at(-11.2, 1.72, 143.55), Q]),
    off: new THREE.CatmullRomCurve3([Q, at(-11.3, 1.85, 143.4), at(-9.9, 2.3, 144.35), at(-8.3, 3.4, 143.5), at(-8.8, 4.9, 142.0), at(-10.5, 6.4, 142.2), at(-10.6, 8.0, 143.8), at(-9.4, 9.6, 143.4), at(-9.6, 11.0, 143.0)]),
    back: new THREE.CatmullRomCurve3([at(-9.6, 11.0, 143.0), at(-8.9, 9.0, 142.4), at(-9.0, 7.0, 143.9), at(-10.4, 5.4, 144.0), at(-10.9, 4.3, 143.3), H]),
  };
  for (const [name, w] of [['wingl', parts.wingl], ['wingr', parts.wingr], ['folded', parts.folded]]) { w.position.sub(parts.dove.position); parts.dove.add(w); w.name = 'inside-' + name; }
  const spare = [new THREE.Vector3(), new THREE.Vector3()];
  function fly(way, k, t, landing) {
    const m = parts.dove;
    way.getPointAt(Math.min(1, Math.max(0, k)), m.position);
    way.getTangentAt(Math.min(0.999, Math.max(0.001, k)), spare[0]);
    const settle = landing ? span(k, 0.86, 1) : 0;
    const start = 1 - span(k, 0, 0.10);
    let yaw = Math.atan2(spare[0].x, spare[0].z) - Math.PI / 2;
    yaw -= Math.round(yaw / (2 * Math.PI)) * 2 * Math.PI;
    m.rotation.set(0, yaw * (1 - Math.max(settle, start)), 0, 'YZX');
    m.rotation.z = Math.atan2(spare[0].y, Math.hypot(spare[0].x, spare[0].z)) * 0.55 * (1 - settle) + 0.45 * settle * (1 - span(k, 0.97, 1));
    const beat = Math.sin(t * 27) * (0.75 + 0.25 * Math.abs(spare[0].y)) + 0.15;
    parts.wingl.rotation.x = -beat; parts.wingr.rotation.x = beat;
    wingsOut(k > 0.005 && k < 0.995);
  }
  function wingsOut(out) { parts.wingl.visible = parts.wingr.visible = out; parts.folded.visible = !out; }
  function sit(where, t) {
    const m = parts.dove;
    m.position.copy(where); m.rotation.set(0, 0.10 * Math.sin(t * 0.9) * Math.sin(t * 0.37 + 1), 0);
    m.position.y += 0.0025 * Math.sin(t * 2.6);
    wingsOut(false);
  }
  sayHeading(); sayPlates(); sayVerdict(state.weighed); sayQuestion(null);

  const it = (id) => plan.things.find((q) => q.id === id);
  let clock = 0;
  const there = () => state.dove === 'down' && clock - now.fly > DOWN;      // she stands on her perch, and can be answered
  return {
    verb: (id) => (done[id] && it(id).post ? 'read' : 'work'),
    says(id) {
      if (done[id] && it(id).post) return null;
      const k = IDS.indexOf(id);
      if (k >= 0) return state.dove !== 'down' ? 'Nobody has asked: ring first' : state.picked === k ? 'Press again to send: ' + ANSWERS[k] : 'Pick: ' + ANSWERS[k];
      if (id === 'post-bell') return state.dove === 'down' ? 'She is here: pick an answer' : state.dove === 'gone' ? 'Nobody needs you' : it(id).work[mode];
      if (id === 'post-bays' && state.asks) return 'Ask all five again';
      if (id === 'post-scales' && state.weighed) return state.weighed === 1 ? 'And the nineteenth?' : 'Lift both off again';
      return it(id).work[mode];
    },
    press(id) {
      const t = clock;
      if (done[id] && it(id).post) return it(id).post;
      const k = IDS.indexOf(id);
      if (id === 'post-bell') { now.ring = t; if (state.dove === 'up') { state.dove = 'down'; state.picked = -1; now.fly = t + 0.35; sayQuestion(null); } }
      if (k >= 0) {
        now.pick = t; now.pressed = k;
        if (there()) {
          if (state.picked === k) { state.sent = k; state.picked = -1; state.dove = 'gone'; state.long = false; now.fly = t + 0.55; now.since = null; sayQuestion(k); sayHeading(); sayPlates(); } else state.picked = k;
        }
      }
      if (id === 'post-bays' && t - now.ask > 1.9) { now.ask = t; now.before = state.dark; state.dark = DARKS[state.asks % DARKS.length]; state.asks += 1; state.seen = new Date().toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' }); now.plates = 'wait'; }
      if (id === 'post-orrery') now.orbit = t;
      if (id === 'post-letters') now.letter = t;
      if (id === 'post-scales' && t - now.weigh > 1.0) { now.was = state.weighed; state.weighed = (state.weighed + 1) % 3; now.weigh = t; now.told = 'wait'; }
      done[id] = true;
      return null;
    },
    update(t, dt) {
      clock = t;
      const time = uniforms.uTime.value;
      for (const o of [beam, lit, dust, struck]) o.uniforms.uTime.value = time;
      down.material.uniforms.uTime.value = time;
      glow.x = 1 + 0.03 * Math.sin(time * 7.1) * Math.sin(time * 2.9 + 1);
      glow.y = day ? 1 : 1 + 0.05 * Math.sin(time * 0.8);
      // Her: at her ship, on her way, at the desk, away with the answer, on her way back.
      const f = t - now.fly;
      if (state.dove === 'up') sit(H, time);
      else if (state.dove === 'down') { if (now.fly > 0 && f < 0) sit(H, time); else if (now.fly > 0 && f < DOWN) fly(ways.down, ease(f / DOWN) * 0.35 + 0.65 * (f / DOWN), time, true); else sit(Q, time); }
      else if (now.fly < 0 || f > AWAY) { state.dove = 'up'; parts.dove.visible = true; sit(H, time); sayHeading(); sayPlates(); } else if (f < 0) sit(Q, time);
      else if (f < 4.2) { parts.dove.visible = true; fly(ways.off, (f / 4.2) ** 1.15, time, false); } else if (f < AWAY - 3) parts.dove.visible = false;
      else { parts.dove.visible = true; fly(ways.back, 1 - (1 - (f - AWAY + 3) / 3) ** 1.3, time, true); }
      if (now.fly > 0 && f > 0 && f < 0.05 + dt) struck.burst(parts.dove.position.toArray(), [0.2, 0.25, 0], 0.55);
      if (state.dove !== 'gone') { now.since ??= t; if (!state.long && t - now.since > LONG) { state.long = true; sayQuestion(null); } }
      // The question unrolls as she lands and goes up again a moment after she has left.
      const open = state.dove === 'down' && f > DOWN * 0.72 ? 1 : state.dove === 'gone' && f < 1.6 && now.fly > 0 ? 1 : 0;
      now.unroll += Math.sign(open - now.unroll) * Math.min(Math.abs(open - now.unroll), dt / (open ? 0.75 : 0.5));
      const u = ease(now.unroll);
      parts.roll.scale.y = 0.035 + 0.965 * u; parts.roll.visible = u > 0.01; question.mesh.visible = u > 0.05;
      parts.batten.position.copy(home.get(parts.batten)); parts.batten.position.y += 0.868 * (1 - u); parts.batten.rotation.x = 0; parts.batten.position.x += 0.010 * u * Math.sin(time * 1.3);
      // The answers: the picked one stands up; one that nobody asked for falls back.
      for (let i = 0; i < 3; i += 1) {
        const m = parts['key' + i];
        const since = t - now.pick;
        const mine = now.pressed === i && now.pick > 0;
        const aim = state.picked === i ? 1 : 0;
        m.userData.up ??= aim;
        m.userData.up += (aim - m.userData.up) * Math.min(1, dt * 11);
        const knock = mine && aim === 0 && since < 1.3 ? Math.sin(Math.PI * even(since, 0, 0.55)) * (state.dove === 'gone' ? -0.35 : 0.85) : 0;
        const k = m.userData.up + knock;
        m.position.copy(home.get(m)); m.position.y += 0.045 * Math.max(0, k); m.rotation.z = -0.47 * k;
      }
      // The bell and its cord.
      const r = t - now.ring;
      const rung = now.ring > 0 && r < 5;
      parts.bell.rotation.x = rung ? 0.62 * Math.exp(-r * 1.05) * Math.sin(r * 11.5) : 0;
      parts.cord.position.y = home.get(parts.cord).y - (rung ? 0.10 * Math.exp(-r * 3.2) * Math.abs(Math.sin(r * 5.7)) : 0);
      // All five are asked, one after another. A fifth of a second each; the one that is silent goes dark, and the one that was dark before answers.
      const a = t - now.ask;
      const asked = now.ask > 0 && a < 3;
      parts.crank.rotation.x = asked ? -2 * Math.PI * span(a, 0, 1.15) : 0;
      const beat = 0.5 + 0.5 * Math.sin(time * 4.2);
      for (let i = 0; i < 5; i += 1) {
        const mine = asked ? a - 0.22 - 0.24 * i : 9;
        const kind = asked && mine < 0 ? (now.before === i ? 'unknown' : state.dark === i ? (i === HERS ? 'working' : REST[i]) : how(i)) : how(i);
        const flash = mine > 0 && mine < 0.5 && kind !== 'unknown' ? 1.6 * (1 - mine / 0.5) : 0;
        const fade = kind === 'unknown' ? (mine < 0.9 ? Math.max(0, 1 - mine / 0.9) * (Math.sin(mine * 60) > 0 ? 1 : 0.2) : 0) : 1;
        const c = COLOURS[kind === 'unknown' ? REST[i] : kind];
        tints.value[i].set(...c, fade * ((kind === 'blocked' ? 0.55 + 0.85 * beat : 0.85) + flash));
        const m = parts['mach' + i];
        const hop = mine > 0 && mine < 0.45 && kind !== 'unknown' ? Math.sin((mine / 0.45) * Math.PI) : 0;
        m.userData.low ??= kind === 'unknown' ? 1 : 0;
        m.userData.low += ((kind === 'unknown' ? 1 : 0) - m.userData.low) * Math.min(1, dt * 5);
        m.position.copy(home.get(m)); m.position.y += 0.055 * hop; m.rotation.y = 0.5 * hop * (i % 2 ? 1 : -1) + 0.05 * Math.sin(time * 0.7 + i * 2) * (1 - m.userData.low); m.scale.set(1 + 0.04 * m.userData.low, 1 - 0.13 * m.userData.low, 1 + 0.04 * m.userData.low);
      }
      if (now.plates === 'wait' && a > 0.22 + 0.24 * state.dark + 0.5) { now.plates = ''; sayPlates(); }
      // Her lamp: red, and it beats; green for a while once she has her answer.
      const red = waiting() ? 0.45 + 0.75 * beat : 0;
      tints.value[5].set(...COLOURS[waiting() ? 'blocked' : 'done'], waiting() ? 0.4 + 0.9 * beat : 0.7);
      redLamp.material.uniforms.uUp.value = red * (day ? 0.55 : 0.85);
      cards.x = red;
      // One lamp goes with her: over her ship, along her way, over the desk.
      const d = parts.dove.position;
      extra.set(d.x + 0.45, d.y + 0.55, d.z, parts.dove.visible ? (day ? 0.55 : 0.50) : 0);
      // A space's own sky: idling, and off when it is told to.
      const o = t - now.orbit;
      const fast = now.orbit > 0 ? 5.2 * Math.exp(-Math.max(0, o - 1.2) * 0.55) * span(o, 0, 0.8) : 0;
      now.spin += dt * (0.10 + fast);
      parts.planet.rotation.y = now.spin * 0.8;
      parts.planet.position.y = home.get(parts.planet).y + 0.006 * Math.sin(time * 0.9);
      [1.0, 0.72, 0.5, 0.34].forEach((q, i) => { parts['moon' + i].rotation.y = now.spin * q * (i === 1 ? -1 : 1); });
      redMoon.material.uniforms.uUp.value = (0.25 + 0.75 * beat) * (now.orbit > 0 || done['post-orrery'] ? 1.15 : 0.55);
      // The letter comes out of its hole and up, and what was in it out of it.
      const l = done['post-letters'] ? (now.letter > 0 ? t - now.letter : 9) : 0;
      const [out, sheet] = [span(l, 0, 0.8), span(l, 0.85, 1.7)];
      parts.letter.position.copy(home.get(parts.letter)); parts.letter.position.z -= 0.165 * out;
      parts.page.position.copy(parts.letter.position); parts.page.position.y += 0.100 * sheet; parts.page.position.z += 0.012 * sheet; parts.page.visible = out > 0.02;
      // The beam: level, the rebuild's side down, the live one's side down.
      const w = t - now.weigh;
      const LEAN = [0, 0.37, -0.24];
      const from = LEAN[now.was];
      const to = LEAN[state.weighed];
      const tip = now.weigh > 0 ? to + (from - to) * Math.exp(-w * 1.7) * Math.cos(w * 5.2) : to;
      parts.beam.rotation.z = -tip + 0.004 * Math.sin(time * 1.1);
      [-1, 1].forEach((s, i) => { const pan = parts['pan' + i]; const b = home.get(parts.beam); const off = home.get(pan).x - b.x; pan.position.set(b.x + off * Math.cos(parts.beam.rotation.z), b.y + off * Math.sin(parts.beam.rotation.z), home.get(pan).z); pan.rotation.z = 0.10 * s * Math.exp(-w * 1.2) * Math.sin(w * 6) * (now.weigh > 0 && w < 6 ? 1 : 0); });
      if (now.told === 'wait' && w > 0.9) { now.told = null; sayVerdict(state.weighed); }
    },
  };
}
