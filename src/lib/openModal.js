// What an open modal matches: it keeps Escape and the walk keys to itself. A case study keeps its
// lightbox, a <dialog aria-modal="true">, in the page while it is shut, and a shut one holds nothing.
export const OPEN_MODAL = '[aria-modal="true"]:not(dialog:not([open]))';
