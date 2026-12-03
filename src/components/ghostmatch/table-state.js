// The match as the room's duelling table shows it (SPEC.md, Phase 4, and src/world/bridge.js):
// the game's own state put in the bridge's table shape, emitted by GhostMatch on every change and
// never re-derived in the room. Pure.
//
//   phase  the game's stage: 'mulligan', 'setup', 'counter', 'resolving', or 'ended' once the match
//          is won; 'staged' when it was left before its end (the table goes back to its staged
//          position)
//   turn   { n, player ('you' | 'opp' | null), label }: the turn, whose it is, the phase banner's words
//   life   { you, opp }
//   hand   the visitor's hand in order, [{ id, card, up }]; up is false while a mulligan card is
//          still face down
//   board  { you, opp }, each { lands, creatures } as [{ id, card, tapped }], and opp.hand, the
//          number of cards in the opponent's hand (the DOM shows them face down)
//   stack  [{ id, card, by, countered }], the first cast first
//   last   the id of the card the DOM has in focus (the last play), or null
//   open   true while the match is open on the page; false once it is closed (a won match's final
//          position stays on the table)
import { MULLIGAN_OPENING } from './match-script.js';

// A match left before its end: the table goes back to its staged position, and nothing of the
// abandoned match stays in the bridge.
export const LEFT = { phase: 'staged', turn: null, life: null, hand: [], board: null, stack: [], last: null, open: false };

const cardOf = (c) => ({ id: c.instId, card: c.cardId, tapped: !!c.tapped });

export function tableState(state, stage, revealed) {
  const mulligan = stage === 'mulligan';
  const you = state.you.battlefield;
  const opp = state.opp.battlefield;
  return {
    phase: state.ended ? 'ended' : stage,
    turn: { n: state.turn, player: state.activePlayer, label: mulligan ? null : state.phase },
    life: { you: state.you.life, opp: state.opp.life },
    hand: (mulligan ? MULLIGAN_OPENING.you : state.you.hand).map((c) => ({ id: c.instId, card: c.cardId, up: !mulligan || revealed.has(c.instId) })),
    board: {
      you: { lands: you.lands.map(cardOf), creatures: you.creatures.concat(you.other).map(cardOf) },
      opp: { lands: opp.lands.map(cardOf), creatures: opp.creatures.map(cardOf), hand: state.opp.hand.length },
    },
    stack: state.stack.map((s) => ({ id: s.instId, card: s.cardId, by: s.owner, countered: !!s.countered })),
    last: state.focus ?? null,
    open: true,
  };
}
