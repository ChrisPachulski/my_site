// Normalize punctuation for the published page without editing the original
// Markdown (including guest writing). Preserve literal examples verbatim.
export function publishedCopy(markdown) {
  let fence = null;
  return markdown.split('\n').map(line => {
    const marker = /^ {0,3}(`{3,}|~{3,})/.exec(line)?.[1];
    if (fence) {
      if (marker?.startsWith(fence) && line.trim() === marker) fence = null;
      return line;
    }
    if (marker) {
      fence = marker;
      return line;
    }
    return line.replace(/(`+).*?\1|\u2014/g, (match, code, index) => {
      if (code) return match;
      return /["”]/.test(line[index + 1]) ? '…' : '-';
    });
  }).join('\n');
}
