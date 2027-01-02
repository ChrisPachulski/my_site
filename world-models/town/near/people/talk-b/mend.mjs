// His light staff was a smooth pole, for the knots of the whole one went with its triangles: everybody saw it who turned round on him (blind test, 2 Jan 2027). It is reduced once more out of the whole one, alone and to ROD triangles. See ../../mend.mjs
const ROD = 180;
export const what = 'shape of the staff';
export const words = ['less[1].I = out_.skin;', `less[1].I = out_.skin; { const m = parts.cloth; const was = first.cloth; const rod = (i) => Math.round(m.sort[i * 2]) === 5; const three = (A, t) => [A[t], A[t + 1], A[t + 2]];
  const F = []; for (let t = 0; t < was.F.length; t += 3) { const q = three(was.F, t); if (q.every(rod)) F.push(...q); } const left = []; let had = 0; for (let t = 0; t < less[0].I.length; t += 3) { const q = three(less[0].I, t); if (q.every(rod)) had += 1; else left.push(...q); }
  const X = Float32Array.from(was.P); const look = new Float32Array(m.n * 5); for (let i = 0; i < m.n; i += 1) look.set([...at3(was.N, i), was.UV[i * 2] / 65535, was.UV[i * 2 + 1] / 65535], i * 5);
  const [I] = MeshoptSimplifier.simplifyWithAttributes(Uint32Array.from(F), X, 3, look, 5, [0.0005, 0.0005, 0.0005, 0.02, 0.02], null, ${ROD * 3}, 1, ['ErrorAbsolute']); for (const i of new Set(I)) for (let e = 0; e < 3; e += 1) m.P[i * 3 + e] = was.P[i * 3 + e];
  less[0].I = [...left, ...I]; said.push('ROD ' + F.length / 3 + ' to ' + I.length / 3 + ', had ' + had); said.push('MENDS ' + (had > 0 && I.length > 0)); }`];
export const take = ['body'];
