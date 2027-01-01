// A picture on its way to the card in strips, one a frame: several whole ones in one frame held the page for a third of a second.
//
//   await strips(ctx, bitmap, { colour, round, mipmaps, anisotropy })   the texture, once all of it is there; bitmap is closed then. colour: it holds colours (sRGB), or else numbers;
//                                                                       round: it goes on past its edges; mipmaps: smaller ones of it too. bitmap: as it is to lie, already turned over where that is wanted
const MOST = 256 * 1024;                                               // dots a strip, a megabyte
const frame = () => new Promise((done) => { const t = setTimeout(done, 200); requestAnimationFrame(() => { clearTimeout(t); setTimeout(done); }); });      // or a while, where no frames come

export async function strips({ THREE, renderer }, bitmap, { colour = false, round = false, mipmaps = true, anisotropy = 1 } = {}) {
  const { width, height } = bitmap;
  const map = new THREE.FramebufferTexture(width, height);             // the one sort three makes room for and puts nothing in
  Object.assign(map, { generateMipmaps: mipmaps, minFilter: mipmaps ? 1008 : THREE.LinearFilter, magFilter: THREE.LinearFilter, anisotropy, colorSpace: colour ? THREE.SRGBColorSpace : THREE.NoColorSpace });
  if (round) map.wrapS = map.wrapT = 1000;                               // three's RepeatWrapping, and LinearMipmapLinearFilter above
  const gl = renderer.getContext();
  const on = (work) => { renderer.state.bindTexture(gl.TEXTURE_2D, renderer.properties.get(map).__webglTexture); work(); renderer.state.unbindTexture(); };
  await frame();
  renderer.initTexture(map);
  const rows = Math.max(16, Math.floor(MOST / width));
  for (let y = 0; y < height; y += rows) {
    const strip = await createImageBitmap(bitmap, 0, y, width, Math.min(rows, height - y), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
    await frame();
    on(() => gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, y, gl.RGBA, gl.UNSIGNED_BYTE, strip));
    strip.close();
  }
  if (mipmaps) {
    await frame();
    on(() => gl.generateMipmap(gl.TEXTURE_2D));
  }
  bitmap.close();
  return map;
}
