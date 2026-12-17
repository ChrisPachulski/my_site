# Effects: the named option catalog

> **Additional context needed**: the target, when the request names an effect but no element.

Forty effects and interaction rules the user can ask for by name. They exist because a model rarely builds them unasked: the default it reaches for is a hard swap or a fade. Each entry says what must be visible for the effect to count as built, and the mechanism that gets there.

This file is a local addition to this vendored copy (v3.0.5), taken from the shared copy in claude-sync. Its pointers are in SKILL.md, animate.md, overdrive.md, command-metadata.json and pin.mjs.

---

## Route the request

- **`effects` alone, or "what are my options":** inspect the target, name the 2-3 entries that fit it with one line each on why, then show the [menu](#menu). Build nothing until the user picks.
- **`effects <name> [target]`, or a named effect in ordinary words** ("make the delete button hold to confirm"): build that entry. The user's pick is the brief, so do not swap it for a neighbor. Say so in one line if a [gate](#gates) argues against it, then build it anyway unless it would block a task or lose data.
- **Several names:** build them all, sharing one set of duration and easing tokens.
- **`animate`, `overdrive`, or `generate` is running and no effect was named:** treat entries as candidates for the motion thesis, never as a checklist to fill.

Read the [shared design laws](../SKILL.md#shared-design-laws) before editing, as for any command. On `ios` / `android` / `adaptive`, keep the behavior and use the platform's own springs, gestures and haptics in place of the web mechanisms below.

## Menu

| Group | Names | Fits |
|---|---|---|
| [Gates](#gates) | `frequency-of-use` · `fitts-law` · `hicks-law` · `doherty-threshold` | every surface |
| [Controls and feedback](#controls-and-feedback) | `toggle-squash` · `hold-to-confirm` · `magnetic-button` · `tab-pill-glide` · `button-to-progress` · `origin-aware-menu` · `search-expand` · `velocity-tilt` · `liquid-heart` · `pulse-to-confirm` · `icon-blur-crossfade` · `checkmark-draw` · `number-odometer` · `avatar-fan-out` · `toast-stack` | Operate, and controls anywhere |
| [Lists and surfaces](#lists-and-surfaces) | `expand-same-element` · `skeleton-handoff` · `drag-lift` · `swipe-actions` · `delete-collapse` · `rubber-band` · `carousel-depth` · `stage-the-focus` · `mask-reveal` | Operate, Read, Persuade |
| [Theme and text](#theme-and-text) | `dark-mode-wipe` · `text-decode` | one per surface |
| [Showpieces](#showpieces) | `exploded-view` · `before-after-hero` · `liquid-distortion` · `particle-portrait` · `dither-explosion` · `magnetic-type` · `spotlight-reveal` · `gravity-headline` · `infinite-zoom` · `split-flap-headline` | Persuade, Experience; one per page |

## Gates

Interaction rules, not decoration. Ask for one by name to apply it to a target; check all four before adding anything else from this file.

- **`frequency-of-use`**: the more often it is used, the less it animates. Many times a day, or triggered from the keyboard: instant. A few times a session: 100-200 ms. Rare or once: an authored moment is allowed. A command palette's selection highlight jumps; it does not glide.
- **`fitts-law`**: big and close beats tiny and far. Put the likely next action near where the pointer already is and give it real size; a dialog whose only exit is a corner X fails. Grow the hit area with padding or a pseudo-element when the visual must stay small: 44px for touch, never under 24px.
- **`hicks-law`**: every extra choice slows the decision. Show the three or so choices that cover most use and move the rest behind one labelled overflow. Regrouping is design; removing a capability is a product decision, so ask first.
- **`doherty-threshold`**: answer within 400 ms. Acknowledge the press immediately, apply low-risk changes optimistically, and roll back visibly with a message when the server refuses. Never show success early for payments, deletes, or anything the user cannot take back.

## Build rules for every entry

- **Interruptible.** Reversing mid-flight continues from the current position. Prefer transitions, or WAAPI `reverse()`, over keyframes that restart.
- **Semantics first.** Start from the real `<button>`, `<input>`, `<dialog>` or heading and animate that. Keyboard and touch reach everything hover reveals.
- **Commit on the event, not a parallel timer.** State changes when the animation's own `finished` or `transitionend` fires, and survives that event never arriving.
- **Pointer effects** run only under `(hover: hover) and (pointer: fine)`, measure against a static wrapper so the target never runs from the cursor, and go through one `requestAnimationFrame` loop that stops at rest.
- **Springs are allowed here.** The warning against reflexive bounce is about unrequested bounce. Use `linear()` easing or the project's motion library, and settle with no more than one visible overshoot.
- **Reduced motion:** each entry keeps its meaning. Unless the entry says otherwise, replace travel, scale and tilt with an opacity or color change under 150 ms.

## Controls and feedback

- **`toggle-squash`**: the knob stretches into a pill while it slides, then lands round. Position it with `left` and `right` insets instead of a transform, and give the leading edge the shorter duration (about 160 ms against 280 ms); the stretch is the gap between the two. Swap which edge leads by direction. Keep the native checkbox with `role="switch"`.
- **`hold-to-confirm`**: holding fills the button; letting go early drains it back; only a full hold commits. Fill with `clip-path`, linear, 1-1.5 s in and about 200 ms out. Cancel on pointer up, leave, cancel and blur. Holding Space or Enter works the same (ignore key repeat), and a click with no press behind it, as assistive tech sends, opens an ordinary confirm. The label says "Hold to ...". Reduced motion keeps the fill, since it is the progress.
- **`magnetic-button`**: the button leans toward the cursor and its label leans further. Move the button by about 0.25 of the pointer offset and the label by a further 0.15, then spring both home on leave. One primary action per page.
- **`tab-pill-glide`**: the selected pill's front edge moves first and the back catches up. One absolutely positioned pill, `left` and `right` set from the active tab's box, leading edge about 200 ms and trailing about 350 ms, swapped by direction. Recompute on resize and font load without animating. Arrow keys move the tabs.
- **`button-to-progress`**: the button itself becomes the bar, then turns back. Keep one element: lock its box, fade the label, collapse it to track height, fill with real progress, then restore it with the outcome as its label. Announce through a `role="progressbar"` sibling. Unknown progress gets an indeterminate bar, and failure returns to the button with the error beside it.
- **`origin-aware-menu`**: the menu grows out of the control that opened it. Set `transform-origin` to the trigger's corner, start near scale 0.95 with opacity, 150-200 ms in and faster out. When collision handling flips the menu the origin flips too: Radix exposes `--radix-dropdown-menu-content-transform-origin`, Base UI exposes `--transform-origin`.
- **`search-expand`**: the icon unrolls into the field and slides to its leading edge. Reveal a full-size field with `clip-path: inset()` from the icon's side so the text never squashes. Focus the input at once, not after the animation. Escape collapses and returns focus; a field with text in it stays open.
- **`velocity-tilt`**: the value bubble swings with how fast it is dragged. Low-pass the pointer velocity, map it to rotation clamped near 25 degrees, pivot at the bubble's tip, and spring to upright when movement stops. The number stays readable throughout.
- **`liquid-heart`**: the shape fills like a glass, sloshes, then settles. Clip a wave path to the icon, raise its level while the wave's amplitude decays, and end on a flat full fill. Use `aria-pressed`. Turning it off drains quickly with no slosh.
- **`pulse-to-confirm`**: success is felt, not just labelled. When the save is confirmed, the check draws and the control gives one pulse (scale to about 1.04, or a single expanding ring) within 400 ms. Announce with `role="status"`. Once only; a looping pulse reads as pending.
- **`icon-blur-crossfade`**: two icon states read as one morph. Stack both in the same grid cell; the outgoing one goes to opacity 0, scale 0.8, blur 4px while the incoming one does the reverse, about 180 ms, overlapping. The accessible name changes with the state.
- **`checkmark-draw`**: the circle closes, then the tick draws itself. SVG with `pathLength="1"`, `stroke-dasharray: 1`, offset 1 to 0: circle about 350 ms, tick about 200 ms after it. Round caps can leave a dot at full offset in some browsers, so hold opacity at 0 until each stroke starts. Reduced motion shows the finished mark.
- **`number-odometer`**: each digit rolls into place. One clipped column of 0-9 per digit, moved by `translateY` in whole line heights (a percentage breaks when the clip shrinks the column), `tabular-nums`, with the rightmost digit leading slightly. Format with `Intl.NumberFormat` so separators and digit count can change. Hide the columns from assistive tech and expose the real value as text. Never roll through invented values to look busy.
- **`avatar-fan-out`**: stacked faces spread apart on hover. Translate each by its index from the overlapped position, lift the one under the pointer, and reserve the spread width so nothing beside it moves. `:focus-within` and tap open it too, and each face has a name.
- **`toast-stack`**: notifications compress into a pile, then expand. The newest sits in front; the ones behind step back by about 8px and 5% scale, three visible. Hover or focus expands the list and pauses every timer. Anything with an action stays until it is dismissed.

## Lists and surfaces

- **`expand-same-element`**: the card grows into the detail view; the eye never loses it. Share identity across both states with a matching `view-transition-name`, FLIP, or Motion's `layoutId`. Give the title and image their own shared names so they travel instead of stretching. Focus moves in on open and back to the card on close.
- **`skeleton-handoff`**: the shimmer itself reveals the content, with no hard swap. Stack skeleton and content in one grid cell and drive both masks from a single registered `@property` percentage: the band's leading edge erases the skeleton as its trailing edge uncovers the content. Start the pass when data arrives, and match the skeleton's boxes to the real layout so nothing shifts. Cached data skips it.
- **`drag-lift`**: the picked card lifts, its shadow grows, and the list parts around it. Scale about 1.03 with a 2-3 degree tilt on the dragged item; siblings move by transform to open a real gap; on drop it settles into that gap. Provide move up and move down controls as the non-drag path.
- **`swipe-actions`**: the row slides and the actions stretch in behind it. The row tracks the finger one to one and the actions fill exactly the uncovered width. Release snaps open or closed from position plus velocity. Set `touch-action: pan-y`. The same actions exist in a visible menu, and a full-swipe delete gets an undo.
- **`delete-collapse`**: the row folds away and the list closes the gap. Tint and fade the row, then collapse its wrapper from `grid-template-rows: 1fr` to `0fr` with `overflow: hidden` on the child, about 250 ms overall, and remove it from the DOM at the end. Focus goes to the next row. Offer undo.
- **`rubber-band`**: dragging past the edge meets resistance and springs back. Offset by `(1 - 1 / (x * 0.55 / d + 1)) * d`, where `x` is the overshoot and `d` the container size. Use it on custom drags (sheets, sliders and carousels); leave native scrolling alone.
- **`carousel-depth`**: side cards shrink and blur while the center one stays sharp. Build on scroll snap and derive scale (to about 0.85), blur (to about 3px) and opacity from each card's distance to center, with `animation-timeline: view(inline)` where supported and an observer elsewhere. Blur only the visible neighbors. Previous and next are real buttons.
- **`stage-the-focus`**: everything that is not the task steps back. Open a modal `<dialog>`, dim its `::backdrop`, and optionally blur or scale the page behind it slightly. Scrim and panel move together. For tasks that truly need protected focus, not every popover.
- **`mask-reveal`**: content wipes in along an edge instead of fading. Animate `clip-path: inset()` or a soft-edged `mask-image` gradient in the direction the content reads, 500-700 ms, once. The unanimated state is fully visible. Reserve it for the focal image or heading; on every section it becomes the same reveal everywhere.

## Theme and text

- **`dark-mode-wipe`**: the new theme spreads from the toggle like ink. Change the theme inside `document.startViewTransition()`, switch off the default cross-fade on `::view-transition-old(root)` and `::view-transition-new(root)`, then grow a `clip-path: circle()` on the new snapshot from the toggle's center to the farthest corner. For a real ink edge, scale an organic blob `mask-image` instead of the circle. Without support, or with reduced motion, switch instantly.
- **`text-decode`**: letters scramble, then resolve into the headline from left to right, within 800 ms. Keep the real text in the DOM and scramble an `aria-hidden` copy laid over it, with each character's width fixed so lines never reflow. Once per view; never on body text or values people need to read.

## Showpieces

For Persuade and Experience surfaces. One per page, because two compete. Follow [overdrive.md](overdrive.md) for fallbacks, performance and browser checks. Its propose-first step is already satisfied when the user named the effect; confirm only what is still open (which product or photo). All of them lazy-start near the viewport, stop offscreen, and have a composed still that stands on its own for reduced motion and failed scripts.

- **`exploded-view`**: scrolling separates the product into labelled layers, then snaps it back together. Pin the stage, drive layer offsets from scroll progress, and fade in each label as its layer clears. Use real cut-outs or a real model with true part names; ask for them rather than inventing components.
- **`before-after-hero`**: dragging a divider wipes into a completely different hero. Stack two complete heroes and clip the top one at the divider. The handle is a labelled `input type="range"`, so keys and touch work. Rest off-center so both sides show, and put the same working call to action in each.
- **`liquid-distortion`**: sections ripple and melt into each other, then snap back to sharp. Displace with a WebGL shader over captured textures, or an SVG `feTurbulence` and `feDisplacementMap` pair on a bounded region. Distortion peaks mid-transition and is exactly zero at rest, where live DOM text is showing.
- **`particle-portrait`**: a photo becomes thousands of 3D points that follow the cursor. Sample position and color from the image into a WebGL point buffer, use luminance or a depth map for z, and move points in the vertex shader. It must read as the subject at rest. Scale the count to the device. Use only a photo the user supplied.
- **`dither-explosion`**: the image is tiny dots that burst into streaks of light on scroll. Ordered dithering sets the dots; scroll progress pushes each one outward along its ray and stretches it into a line by speed. Scrolling back reassembles the picture exactly.
- **`magnetic-type`**: letters push away from the cursor, then spring back. Wrap letters in `aria-hidden` spans beside the intact text, keep words unbroken for wrapping, cache letter centers until resize, and let force fall off with distance.
- **`spotlight-reveal`**: the cursor is a flashlight on a hidden version of the page. Stack the second version and mask it with a `radial-gradient` at the pointer position; a click or tap can open it fully. The hidden layer must be worth finding (a blueprint, the internals, or the night view). Essential content never lives only there.
- **`gravity-headline`**: the letters fall, bounce, and can be flicked around. Measure each letter's laid-out box, hand the boxes to a 2D physics engine, and write transforms back. The headline is readable before it falls and can be reset. The text stays in the heading for assistive tech.
- **`infinite-zoom`**: scrolling goes into the page, and every section hides the next one inside it. Pin the stage, scale exponentially with scroll so the speed feels constant, seat each next section in a real detail of the current one, and mount only neighbors. Provide ordinary anchors to every section.
- **`split-flap-headline`**: the key word flips like a departure board. Each cell has a top and bottom half; the top flap rotates down on X with a hinge shadow and steps through a few characters to the target, cells staggered. Fix the cell count to the longest word. Pause offscreen and on demand, and give assistive tech the word, not the flips.

## Verify

- Watch it in the browser at normal speed and once slowed down, then stop it halfway: the in-between frame must show the described behavior, not just the two end states.
- Interrupt it, repeat it quickly five times, and run it with the keyboard alone, with touch, and with reduced motion.
- Nothing around it shifts, the console is clean, and the task still works with the effect removed.
