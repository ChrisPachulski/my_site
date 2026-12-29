// What the south door shows while the town outside it (village/) has not been fetched: one still a
// register, drawn so that it sits right in perspective from anywhere in the room. A chunk of its own,
// fetched by the engine once the room is up; its one picture (public/world/door-<mode>.webp, made by
// scripts/render-door-stills.mjs from the town itself) is what there is of the town until its own files have come.
//
//   openDoor(ctx)     hangs the view in the doorway of ctx.scene; resolves { fade(k) }, k 1 the still
//                     alone, 0 nothing of it, once its picture is on the card; null when ctx.gone() by then
//   CELLS, EYE, NEAR  the picture's plan, which the script draws by
//
// The passage out to the porch, its bronze leaves and its marbles are the room's own (openings.js) and stand there from the
// start: the pane closes the passage's far end, so what is before it is the same when the town has come.
// The picture is an atlas. The porch's floor and the inlaid line are flat views of
// themselves; the columns, the people, the fountain with the companion, and the town behind are views from one
// place, EYE. The pane's shader follows the line of sight
// through it: to the columns' planes, the people's, the porch's floor, the piazza, or the fronts round it, and
// reads there what was seen of that spot (what stands on both sides alike is in the picture once). So the columns slide over the town and the floor lies flat
// as the camera moves, and from EYE it is the town's own frame. The colours are the screen's own (tone mapped,
// encoded): nothing is lit again, and the bloom takes them as it takes the town's.

export const EYE = [0, 1.7, 5];
// at: a cell's corner in the picture, size: its pixels; x, y: what it spans. Of the views from EYE
// that is the slope of the line of sight (x to the picture's right, which is west), of the flat ones metres.
export const PICTURE = [1472, 1572];
export const CELLS = {
  far: { at: [0, 0], size: [840, 500], x: [-0.42, 0.42], y: [-0.09, 0.41] },      // as high as is seen from where one stops in the doorway (walk.js ROPE)
  columns: { at: [848, 0], size: [620, 370], x: [-0.31, 0.31], y: [-0.07, 0.3] },
  floor: { at: [0, 508], size: [669, 680], x: [-7.6, 7.6], y: [18.9, 31.2] },
  middle: { at: [1109, 508], size: [220, 180], x: [-0.11, 0.11], y: [-0.09, 0.09] },
  people: { at: [848, 378], size: [600, 90], x: [-0.3, 0.3], y: [-0.07, 0.02] },
  side: { at: [1109, 696], size: [100, 385], x: [-0.266, -0.166], y: [-0.085, 0.3] },
  lamp: { at: [960, 1196], size: [90, 175], x: [0.122, 0.212], y: [0.145, 0.32] },
  line: { at: [677, 508], size: [44, 616], x: [-0.25, 0.25], y: [12.24, 19.02] },
  lampCut: { at: [1058, 1196], size: [90, 175], of: 'lamp' },
  columnsCut: { at: [0, 1196], size: [620, 370], of: 'columns' },
  peopleCut: { at: [628, 1384], size: [600, 90], of: 'people' },
  middleCut: { at: [628, 1196], size: [220, 180], of: 'middle' },
  sideCut: { at: [1325, 696], size: [100, 385], of: 'side' },
};
export const PEOPLE = { from: 36, at: 42, to: 50 };                  // metres south: whom the picture has in a layer of their own, and where that stands
const DOOR = { half: 2.5, h: 4.2, z: 19.01, from: 12.24 };           // shell.js ROOM.door; the passage's far end, inside its stone (openings.mjs), and where the inlaid line starts
// As wide as the town lays it (village/plan.js TRACE), over the threshold's slab, and down off it to the passage's floor (index.js wayLine()).
const LINE = { half: 0.11, over: 0.0665, down: [15.76, 17.36], floor: 0.0085 };

const SHEEN = { day: [0.42, 0.4, 0.38], night: [0.5, 0.42, 0.51] };     // what the porch's floor shows from low down, as the screen has it

const vec = (a) => 'vec' + a.length + '(' + a.map((v) => (Number.isInteger(v) ? v + '.0' : String(v))).join(', ') + ')';
// GLSL for a cell: where a spot of it is in the picture, kept half a pixel inside its edges.
const cell = (name) => {
  const c = CELLS[name];
  const { x, y } = CELLS[c.of] ?? c;
  return `vec2 at_${name}(vec2 p) { return (${vec(c.at)} + clamp((p - ${vec([x[0], y[0]])}) / ${vec([x[1] - x[0], y[1] - y[0]])} * ${vec(c.size)}, vec2(0.5), ${vec(c.size.map((v) => v - 0.5))})) / ${vec(PICTURE)}; }`;
};

const FRAGMENT = `
uniform sampler2D picture; uniform float shown; uniform vec3 sheen; varying vec3 vAt;
${Object.keys(CELLS).filter((n) => n !== 'line').map(cell).join('\n')}
// The picture there, its blur taken from how fast the place on the picture moves over half a pixel (main() takes four), and held to what the gaps between cells allow.
vec3 read(vec2 uv) {
  vec2 dx = 0.5 * dFdx(uv) * ${vec(PICTURE)}; vec2 dy = 0.5 * dFdy(uv) * ${vec(PICTURE)};
  float most = 6.0;
  dx *= min(1.0, most / max(length(dx), 1e-4)); dy *= min(1.0, most / max(length(dy), 1e-4));
  return textureGrad(picture, vec2(uv.x, 1.0 - uv.y), vec2(dx.x, -dx.y) / ${vec(PICTURE)}, vec2(dy.x, -dy.y) / ${vec(PICTURE)}).rgb;
}
const vec3 eye = ${vec(EYE)};
vec2 slope(vec3 p) { return vec2(eye.x - p.x, p.y - eye.y) / (p.z - eye.z); }
vec3 over(vec3 back, vec3 front, float cut) { return back * (1.0 - cut) + front; }
vec3 town(vec3 o, vec3 through) {
  vec3 d = normalize(vec3(clamp(through.xy, vec2(-2.499, 0.001), vec2(2.499, 4.199)), through.z) - o);
  d.z = max(d.z, 1e-4);
  vec3 onZ = d / d.z;                                                // the line of sight a metre south
  // Behind everything: the piazza, the fronts round it, the sky over them.
  float back = min(80.0 - o.z, ((d.x > 0.0 ? 26.6 : -26.6) - o.x) / (abs(onZ.x) < 1e-5 ? 1e-5 : onZ.x));
  float ground = onZ.y < -1e-5 ? (-0.45 - o.y) / onZ.y : 1e5;
  vec3 c = read(at_far(slope(o + onZ * min(back, ground))));
  // The fountain, and the companion before it.
  vec2 s55 = slope(o + onZ * (55.0 - o.z)); vec2 s34 = slope(o + onZ * (34.5 - o.z));
  vec2 m = s34.y < -0.0445 ? s34 : s55;
  vec3 mc = read(at_middle(m)); float mk = read(at_middleCut(m)).g;
  if (abs(m.x) < 0.108 && abs(m.y) < 0.088) c = over(c, mc, mk);
  // Who stands about on the piazza, upright: read off the ground they would lean.
  vec2 s42 = slope(o + onZ * (${PEOPLE.at}.0 - o.z));
  if (abs(s42.x) < 0.298 && s42.y > -0.068 && s42.y < 0.018) c = over(c, read(at_people(s42)), read(at_peopleCut(s42)).g);
  // The porch: its floor, then its columns, the front row and what shows of the two behind it.
  float down = onZ.y < -1e-5 ? -o.y / onZ.y : 1e5;
  vec3 f = o + onZ * down;
  vec3 floorC = read(at_floor(f.xz));
  if (f.z < 31.2 && onZ.y < 0.0) c = abs(f.x) < 0.172 ? floorC : mix(floorC, sheen, 0.5 * pow(1.0 + d.y, 5.0));   // polished: seen aslant it goes to the light beyond, the inlaid line apart
  // (Two lamps hang in it after hours, one each side.)
  vec3 p23 = o + onZ * (23.6 - o.z); vec2 s23 = slope(vec3(-abs(p23.x), p23.yz));
  vec3 lc = read(at_lamp(s23)); float lk = read(at_lampCut(s23)).g;
  vec3 p30 = o + onZ * (30.0 - o.z); vec2 s30 = slope(p30);
  vec3 cc = read(at_columns(s30)); float ck = read(at_columnsCut(s30)).g;
  if (p30.y > 0.0 && abs(s30.x) < 0.308) c = over(c, cc, ck);
  for (int i = 0; i < 2; i++) {
    vec3 p = o + onZ * ((i == 0 ? 26.4 : 22.8) - o.z);
    vec2 s = slope(vec3(abs(p.x), p.y, 26.4));
    vec3 sc = read(at_side(s)); float sk = read(at_sideCut(s)).g;
    if (i == 1 && all(lessThan(abs(s23 - vec2(0.167, 0.2325)), vec2(0.044, 0.086)))) c = over(c, lc, lk);
    if (p.y > 0.0 && s.x < -0.168 && s.x > -0.264) c = over(c, sc, sk);
  }
  return c;
}
// Four lines of sight a pixel: the edges in here are the shader's own, and the canvas smooths only a mesh's.
void main() {
  vec3 x = dFdx(vAt); vec3 y = dFdy(vAt); vec3 o = cameraPosition;
  vec3 c = town(o, vAt + 0.125 * x + 0.375 * y) + town(o, vAt - 0.375 * x + 0.125 * y) + town(o, vAt - 0.125 * x - 0.375 * y) + town(o, vAt + 0.375 * x - 0.125 * y);
  gl_FragColor = vec4(c / 4.0, shown);
}`;

const VERTEX = 'varying vec3 vAt; void main() { vAt = (modelMatrix * vec4(position, 1.0)).xyz; gl_Position = projectionMatrix * viewMatrix * vec4(vAt, 1.0); }';

export async function openDoor({ THREE, renderer, camera, scene, mode, url, gone }) {
  const picture = await new THREE.TextureLoader().loadAsync(url);
  picture.colorSpace = THREE.NoColorSpace;                           // read and written as the screen has it
  picture.anisotropy = 8;
  const uniforms = { picture: { value: picture }, shown: { value: 0 }, sheen: { value: new THREE.Vector3(...SHEEN[mode]) } };
  const pane = new THREE.Mesh(new THREE.PlaneGeometry(DOOR.half * 2 + 0.06, DOOR.h + 0.06), new THREE.ShaderMaterial({ uniforms, vertexShader: VERTEX, fragmentShader: FRAGMENT, transparent: true, depthWrite: false, toneMapped: false, fog: false }));
  pane.rotation.y = Math.PI;                                         // it faces the room: from outside there is nothing of it
  pane.position.set(0, DOOR.h / 2, DOOR.z);                          // its rim stands in the stone of the passage's jambs, so no sky shows between
  // The commit graph's line over the threshold and out through the passage, where the town lays its own.
  const long = DOOR.z - DOOR.from;
  const strip = new THREE.PlaneGeometry(LINE.half * 2, long, 1, 48).rotateX(-Math.PI / 2).translate(0, 0, DOOR.z - long / 2);
  const at = strip.attributes.position;
  for (let i = 0; i < at.count; i += 1) {
    const t = Math.min(1, Math.max(0, (at.getZ(i) - LINE.down[0]) / (LINE.down[1] - LINE.down[0])));
    at.setY(i, LINE.over + (LINE.floor - LINE.over) * t * t * (3 - 2 * t));
  }
  const line = new THREE.Mesh(strip, new THREE.ShaderMaterial({
    uniforms, vertexShader: VERTEX, transparent: true, depthWrite: false, toneMapped: false, fog: false,
    fragmentShader: `uniform sampler2D picture; uniform float shown; varying vec3 vAt; ${cell('line')} void main() { vec2 uv = at_line(vAt.xz); gl_FragColor = vec4(texture2D(picture, vec2(uv.x, 1.0 - uv.y)).rgb, shown); }`,
  }));
  const group = new THREE.Group();
  group.name = 'doorway';
  group.add(pane, line);
  for (const m of group.children) m.renderOrder = -1;                // before the room's other clear things, which stand nearer
  group.visible = false;
  if (!gone()) {
    renderer.initTexture(picture);
    group.visible = true;                                            // compiled now, not on the first frame that sees it
    await renderer.compileAsync(group, camera, scene);
    group.visible = false;
  }
  if (gone()) {
    picture.dispose();
    for (const m of group.children) { m.geometry.dispose(); m.material.dispose(); }
    return null;
  }
  scene.add(group);
  return {
    fade(k) {
      uniforms.shown.value = k;
      group.visible = k > 0;
    },
  };
}
