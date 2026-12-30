# The town's buildings and their insides

A plan for whoever builds the next room (`README.md` beside this is how). The smithy, the tavern, the assay room, the shrine, the counting house, the library, the bakery, the domus, the east tenement, the gate house, the post, the west tenement, the gate's two towers and the odeon's players' house stand; everything else here is a list. "What each still needs" near the end says which of them are now a day's work.
What it serves, in the owner's words: "Every building needs to be explorable as well". A room is there to be fun to walk into and to lead to something
he wrote or built. By day the town is Roman (Office hours), at night it belongs to dragons and animal folk (After hours).

Where the numbers come from: `layout.py` (HOUSES), `places.py`, `civic.py`, `districts/` here, and `plan.js`, `posts.js`, `ground.js`, `districts/` in
`src/world/village/`. Metres; x east, z south, as [x, z]. Heights are over the town's ground. Sizes are front by depth. A room's size is inside its walls.

## Rules for every room

- **Small and full.** Walking is 9 m/s, a held key builds to 18, Shift is 30, and a body is 0.28 m in radius. A 7 m room is crossed in under a second, so what
  makes it last is what stands in it. Keep one loop at least 1.2 m wide round the centrepiece and put the rest against the walls.
- **The door.** At least 1.5 m clear where the building allows, leaves that stand folded back out of the way, nobody and nothing within 1 m of it inside or out.
- **One plan, two dresses.** Walls, furniture and what stops a body are the same day and night. Light, stuffs, goods and occupants change.
- **One height a spot.** `ground.js` gives each [x, z] one height, the highest. A room under something that is walked on (the wall's walk, the odeon's seats
  and stage) cannot be entered until the walk knows two floors.
- **A house is solid in three places.** Its box in `PLACES` or its district's `solids` stops the visitor, its box in `HIDES` or `hides` hides what is behind it and
  has "no door in it", and `dark_room()` fills each arch 2.6 m deep. All three need opening for each door. `hollow.py` cuts
  the model from what `rooms.py` says of the room and hangs the leaves, on the forecourt and in the districts, in arches and in square doors; the solids and the `hides` of a district are opened from `plan.js` alone.
- **Shop arches have a counter across them.** `shop_counter()` leaves 0.9 m at the right-hand side. The bay that becomes a door gives its counter up.
- **Bytes and lamps.** The districts are near their limits, so a room is a file of its own, fetched as the visitor comes near. At most 56 lamps show in a
  district, its neighbours' within reach included.
- **No sound yet.** Nothing in `src` plays audio. Voices and tones below must read by eye; real sound would be the site's first and is the owner's call.
- **No bells.** The owner wants none, seen, read or heard, in the rooms or outside. What calls or answers is another thing in each place.
- **Facts.** Only what `projects.js` and the posts say. No names, doses or addresses from home beyond what the site shows already. No room is about the Wizards
  job; if one ever is, methods only.

The ids differ between files: `schola` in `layout.py` is `library` in `plan.js`, `counting` is `counting-house`, `house-se` is `gate-house`, `insula-w` and `insula-e` are
`insula-west` and `insula-east`. No post is used for two rooms; `emerald-exchange` has two, each with a post of its own. "Leads to" gives the project's id in `projects.js` first, if it has one, then the post's slug.

## Forecourt

| Building | Where, size, faces | Way in today | The door | Room | Leads to |
|---|---|---|---|---|---|
| Smithy `smithy` | [32.6, 44], 14 x 12, west | two leaves in the arch; a shut door behind the forge | the arch, z 44, 3.4 wide | 11.2 x 9.3, stands | `recask`, `a-rosetta-in-reverse` |
| Tavern, in `row-west` | [-32.6, 56.2], 37 x 12, east; six bays | two leaves in the arch | bay 4, z 46.95, 3.0 wide | 7.6 x 7.5, stands | `grandline`, `every-card-owned` |
| Assay room, in `row-west` | the same house, south end | two leaves in the arch | bay 0, z 71.62, 3.0 wide | 6.7 x 7, stands | `research-loop`, `autonomous-research-loop` |
| Counting house `counting` | [32.6, 58.4], 13.2 x 12, west | two leaves in the arch between two barred windows | the arch, z 58.4, 3.2 wide | 7.3 x 7, stands | `mortgage-ops`, `math-correctness-first-mortgage-ops` |
| Bakery `bakery` | [32.6, 72.2], 13.6 x 12, west | two leaves in the south arch; a shut door and a shop's arch beside it | the south arch, z 76.73, 3.0 wide | 7.8 x 7, a vault 4.85 high, stands | no project; `improve-while-i-sleep` |
| Library `schola` | [-16, 87.6], 21.2 x 14, north | two leaves in the arch behind its porch | two leaves in that arch, x -16, 2.4 wide, 0.36 up | 12 x 9.5, 6.4 high, stands | every post; `unprovable-competence`, `the-canon-was-the-scaffolding` |
| Shrine `shrine` (`places.py`) | room at [16, 92.35], 9.44 x 6.6, north | steps, porch, bronze doors | the bronze doors, 2.2 wide, 1.7 up | 7.4 x 5, 6.7 high, stands | `family-tree`, `not-found-beats-a-guess` |

**Smithy.** Light: the hearth. From the door: the fire under its hood, the anvil before it. To do: work the bellows (after hours, wake the drake that blows the fire); strike the iron;
pour the bronze, and the mould opens on a copy of the marble arm beside it; weigh that copy against the original, and the beam comes to rest level. Outside, the forge already opens `the-gate-wins` and the apprentice `infeasible-was-the-ai-giving-up`.

**Tavern.** The way line ends at its players' feet. As built: the near hand is lifted from its rack a card at a time; the deck is a board of fifty places on the north wall, forty-seven
of them filled; a cabinet of thirty-two cards, all with their backs to the room, is turned over with a crank and then opens the post; and there is hot wine to ladle.
- Light: one bronze lamp hung low over the table. From the door: a round table laid for two, a game half played.
- To do: walk round the table, and each hand shows its faces only from its own seat; lift a card, and the ones that may be played rise with it; at the deck rack add
  cards one by one, and the lamp over it lights at exactly 50 and goes out at 51.
- Night: the cat's and the boar's table, mugs, green lamp glass, a small drake curled in the deck box. By day tiles and boards in place of mugs.
- In the way: the tavern table is 2.5 m from the front with a player at each end and a watcher. The door is reached past the northern player. An amphora stands each
  side, at z 44.52 and 50.69. By day awning poles at x -24.33.

**Assay room.** As built: the wheel's seventh lamp fails the first time and all ten hold the second; the cup is poured again behind the far screen, whose blind then goes up; the ledger opens the post; the furnace opens. The row's other four arches stay shops: counters to look at, nothing behind. A room for each would be the same room four times.
- Light: a shaft from high in the back wall on to the scales (from a lamp at night). From the door: one gold cup under three screens, a judge's stool behind each.
- To do: turn the touchstone wheel, and ten lamps light one by one but go out together if one fails; go behind a screen and pour the cup again without seeing the first,
  then slide the screen away to compare; open the ledger, which still says "unreviewed" when all ten are lit.
- Night: an owl, a toad and a hedgehog at the stools, the cup turned dragon's egg.
- In the way: nothing before it, 2.6 m clear. An amphora at [-25.6, 69.2] beside the arch.

**Counting house.** Stands (`counting-house.py`, `counting-house.js`). The engine owns every number; whoever tends it only asks and explains.
- Light: a well in the ceiling over the engine; at night a wheel of eight flames before it, and its beads lit from behind. From the door: a calculating engine of brass wheels and glass beads, taller than a man.
- To do: pull the lever, and the project's own sample loan pays down on thirty wires, a year each, amber for interest and green for what is paid off, while nine number wheels count the balance to nothing; post a slip with a bare
  number on it at the mouth in the south wall, and it comes back with the wrong field ringed and no guess offered, and the next, in quotes, is answered; slide the years along the scales, and the lender with the point overtakes in the sixth.
- Every figure is worked out in `counting-house.js` in whole cents. The two lenders are an example of ours, not the owner's.
- Night: the raccoon's god in the niche, a maned bear's face for the mouth, a small dragon asleep on the strongbox.
- What stood in the way: the banker, his table, his strongbox and his client moved 4.7 m north, all by one number (`mensa` in `layout.py`) and their entries in `plan.js`.

**Bakery.** Stands (`bakery.py`, `bakery.js`). Its hatch, once opened, opens the post. Takes the oven's post inside. `loaves` outside opens the handbook's post and may stay; the handbook's own room is the domus.
- Light: the mouth of the great oven. From the door: the oven, and a long peel laid across its lip.
- To do: take the note from its nail, and it burns as the next one is written (each window of the loop reads its baton and deletes it); knock on a loaf at the test bench, and a dull one
  goes to the pig bin; watch the wood measure, and when it runs low the fire banks itself. As built: the bench has four lamps, the post's four proofs; the measure's dial idles at 85 of the five hours and at 90 of
  the seven days; the mill grinds what the scanners say, and a slate says what was found there. Where the dial's hands stand below those marks is a picture, not a record.
- What stood in the way: a brazier (1.6 m south now), a climber on the front (over the drainpipe now), and after hours a lantern on its bracket (on the pier now).
- One rule to show: the hatch to the street stays shut until the visitor opens it. The loop never touches main.
- Night: the busy half, mice at the troughs and a salamander in the fire. By day the bakers sleep on the flour sacks and the night's bread cools.
- In the way: little. A brazier at [22.5, 77.4], 4 m out. The arch at z 67.67 has the outside oven across it and the middle door is only 1.5 wide, so neither.

**Library.** Stands (`library.py`, `library.js`). The largest, and where a visitor finds anything the owner has written: every post of `src/lib/catalog.js` is a scroll on a shelf, with its title on the plate under it.
- Light: a tall window over the niche, and a lamp before each cupboard; at night a wheel of eighteen flames over the table. From the door: the long table with one scroll running off both its ends, and past it the goddess.
- The lower tier is eight cupboards, a subject each. Which post is where is `SHELVED` in `plan.js`: by its slug, or else by a word of its `cats`, so a new post finds a place by itself. A cupboard has fifteen places; the check fails if a post has none.
- To do: look at a scroll and it slides out, F opens it; turn the drum by the door, and the next subject's scrolls come forward and its lamp burns up; move the peg on the tablet of years, and that year's come forward all over the room; draw a lot from
  the urn, and one of them all is picked; slide the rod along the paper, and only what the reader got through lights up (`unprovable-competence`); raise the lamp on the column, and an owl goes to the next of the gallery's eight bays, one for each age of the canon, and says how many works it has; pull the tag on
  the one empty place of the case, which says which work no search has found (`the-canon-was-the-scaffolding`). The eight ages and their numbers, and the work that was not found, are the post's own.
- Night: bound books for the rolls, an owl for the goddess, a young dragon for the owl that flies.
- The gallery is looked up at, not climbed: the ladder that leans on it stops a visitor. The `library` thing that filled the doorway is gone, since the room opens its post. At night a solid tower stands at the porch's east end; it is the night's alone, so nothing goes in it.

**Shrine.** Stands (`shrine.py`, `shrine.js`). The first with a raised floor, a door that is no arch, and a door to the north.
- Light: a round eye in the back wall over the tree, the open door, and the flame; at night the flame, lamps, and the moon in the same eye, which falls on the map. From the door: a tree in bronze in a blue niche, a leaf of glass for each of the 167.
- To do: carry the lamp along the leaves, where a record burns solid, a copy stays pale, a guess is a dashed ring and what was not found an empty one; turn the lens on the 1923 marriage act, and the village's name changes from Horeszówka to Korczówka
  and the way to it on the wall map with it; pull one of eleven threads, and its bough lights through the tree; open the last cupboard, on a frame with "[not found]" in it.
- How many leaves are which colour and which kind is the post's and the project's own count. Which leaf is which person is not said anywhere, because it is not known here: they are dealt out.
- By day wax faces in the cupboards, as Romans kept them; at night the ancestors whose places outside stand empty.

## South

| Building | Where, size, faces | Way in today | The door | Room | Leads to |
|---|---|---|---|---|---|
| Domus `domus` | [-12.3, 110.5], 17 x 16, east | plain door by day, a round one at night; a shop arch at each end | the middle one, z 110.5, 2.0 wide | 7.6 x 8.2, stands | `raines-handbook`, `one-link-to-run-the-house` |
| West tenement `insula-w` | [-11.3, 128.5], 15 x 14, east | three shop arches, two leaves in the door | the door, z 126.63, 1.5 wide, 0.4 up | 4.2 x 7.6 deep, stands | no project; `four-terminals-four-sounds` |
| East tenement `insula-e` | [11.3, 108.4], 15 x 14, west | a shut door, two leaves in the third arch, a shop arch either side of it | bay 2, z 110.28, 2.65 wide | 4.2 x 7.6 deep, stands | `evergreen`, `docs-said-yes-code-said-no` |
| Gate house `house-se` | [9.8, 144.6], 11 x 11, west | two leaves in the door; a 1.25 arch behind the toll | the door, z 141.85, 1.5 wide, 0.4 up | 5.7 x 5.8, stands | no project; `the-gate-wins` |
| Post, the dovecote `dovecote` (`places.py`) | [-9.6, 143], 6.2 square, 9.6 high, east | two leaves in its arch | that arch, z 143, 2.6 wide | 5.2 x 5.2, the full height, stands | `herdr-world`, `every-workspace-is-a-spaceship` |
| Gate's east tower `gate` (`civic.py`) | [6.2, 152], 7.2 x 8, door to the passage | two leaves in the door to the passage | the door, z 151.07, 1.4 wide | 5.3 x 5.3, a vault 5.7 high, stands (`watch`) | no project; `my-computers-talk-behind-my-back` |
| Gate's west tower `gate` (`civic.py`) | [-6.2, 152], the same, mirrored | the same | the same | the same shell, stands (`customs`) | `emerald-exchange`, `half-a-rejection-is-a-month` |

**Domus.** Stands (`domus.py`, `domus.js`). The first in a district, and the first whose doors differ: a pair by day, one round leaf at night. The way line has a node at this very door. The mother outside keeps her own post.
- Light: a light well over the kitchen table by day, a lantern on its chain at night, the hearth in both. From the door: the table with the handbook on it, and behind it a great wheel of the day under a pointing hand.
- To do: turn the wheel, and a board says what happens now and what comes next (it starts from the visitor's own clock, and knows a weekend); lift the next of seven lids among thirty-three jars, and the thing the toddler means comes up with its card,
  the last one only ever spelled; open the red box, and it says "Breathe" and waits a breath before its three steps; lift the pot's lid, and the slate has chosen dinner; turn a leaf of the handbook, and it opens the post.
- Night: a burrow, roots along the beams, the painted garden dark with its fruit alight, a dragon in the third dog bed. By day a garden painted all round and a floor of pounded tile.
- Every word, hour and dish is the public demo's.
- In the way: the mother at [-3.45, 111.75] stands at the door's southern edge and leaves 1.9 m of it. Better past the laurel, at z 112.7. The laurels and the cradle are clear. Words and steps from the public demo only.

**West tenement.** Stands (`bellhall.py`, `bellhall.js`; its room is called `bellhall`). Four doors on a stair hall, alike to the last nail, and what tells them apart: a name and a voice each.
- It is narrow and goes deep, as the east tenement and for the same reason: the shops either side have rooms of their own. The hall is open over its middle to a gallery and a skylight. The stair goes up through an arch in the north wall and is shut off by a wicket.
- From the door: four bronze birds on perches hung from one beam (a cock, a heron, a wren, a hoopoe: the singing birds Hero of Alexandria worked by water), over four doors, each with a name over it, and rings of coloured stone going out from the four over the floor.
- Every song is told by eye. A name has its own colour, its own strokes (one, three hard, six in half a second), how fast its bird beats its wings and opens its beak, how long it sings on and the outline of the rings that go out from it; the slate on its door draws all of that against five seconds and keeps it when the bird is still.
- To do: pull one of four ropes, and its bird, slate and hatch answer; take the four names down, and all four doors say "bash" and sing one grey note, then have four dealt again out of eight, never two alike; hang the ring on the next of five hooks, and what that hook is for happens at a door (it claims a name, sings, burns its lamp for leave, errs, gives the name back);
  cut a clip at exactly ten and twenty seconds, which clicks, then let the blades find the quiet beside each, three candidates; turn a leaf of the porter's book, which opens the post. Left alone for three quarters of a minute, one of the four finishes by itself.
- Two of the eight names are the post's own (Danger Zone, Cool Cat); the other six are made up for the room, for the post gives no more.
- Night: an eye at each hatch, no two of one kind, that follows the visitor; an owl for a porter. By day somebody's shadow on a lit blind, and a cat asleep.
- Nothing had to move: the basket stands 0.85 m south of the door's jamb.

**East tenement.** Stands (`tenement.py`, `tenement.js`), as the copy house: a page is held against the thing it describes. The first behind a shop's arch in a district.
- It is narrow and goes deep, not 7.3 wide as planned: the shops either side of its arch have had rooms of their own since that plan, 2.65 m deep and seen from the street, and `hollow.py` takes out whatever is in a room's rectangle.
- Light: a tall window on a light court at its end, by day the sun through it, after hours the moon; a wheel of eight lamps, or two shades of green glass, over the desk. From the door: a small brass machine with its page beside it, and behind them an evergreen in the window.
- To do: change a part of the machine (its flag's name, where its file is, what it returns), and the line of the page that is no longer true comes off it on a red thread to the part that proves it; the fourth line stays true and is left alone; after three, mend the page.
  Bring a charge along the rail: with a line of code to cite it is filed, without one it drops through a trap into the basket. Send a claim up a ladder of four rungs, the cheapest first; the first that catches stops it, and one claim passes all four in silence.
  Turn over the judge's tags, each ending in "-old" or "-new", and the two lit scores go out (opens `the-answer-key-was-in-the-id`). Pull the scanner's lever, and 679 lines of engine sink into the cabinet; what is left is one page, and the engine's outline on the board where the paint kept its colour (opens `docs-said-yes-code-said-no`).
- Every number, flag and verdict is the two posts' and the project's. The scores are 0.89 and 0.95, the ones the leak made invalid; the perfect 1.00 was dropped for another reason.
- Night: a heron reads the page over its top, books for the rolls, lights in the fir.
- What stood in the way: the fruiterer's crates moved 0.5 m north; the cheesemonger who had this arch is gone, and his sign with him.

**Gate house.** Stands (`gatehouse.py`, `gatehouse.js`). The plan's four proofs in a tray (the tests, the sceptic, nothing spare, before and after) are the autoloop post's, not this one's, so the room is made from what `the-gate-wins` itself tells.
- Light: a brazier in the corner; by day the sun through a grating in the vault, after hours a wheel of candles and lamps. From the door: a small gate between two towers, a road and a tree of gold behind its grille, and beside it the engine, a star of eight arms on a shaft.
- To do: lift the source half out of a past commit, and a hundred and ninety-four lamps stay green (a hollow gate), or go red one after another (one that works); let the loop try, and the catch drops every time, on its own account too; draw the bolt, which has a hand on it
  and does not come before the tests have been seen to go red; turn six knobs whose rods all stop at one bar; raise the blind with the stale summary on it, read what is held behind it, and answer; open the contract, which opens the post.
- Floor: bricks on edge, ear by ear, and before the gate a panel of small stones, stars of eight points, worn through where people stand. Walls: cut stone over a painted foot, a key pattern under the cornice, plaster fallen from the vault's brick.
- Night: a boar asleep on the bench, the engine worked by a clockwork beetle; by day the watchman's helmet and cloak, and a hound by the fire. In the corner, both, a loop that has been dead three days under glass, its needle still kicked.
- Nothing had to move: the toll's chest ends 0.34 m south of the door's south jamb.

**Post.** Stands (`post.py`, `postbirds.py`, `post.js`). The first room taller than one storey: a shaft of nests from 3.3 m up to the roof, looked up into and not climbed. The nests' rows stand closer and smaller as they go up, so it goes up further than it does.
- Light: by day the sky in the louvred cap, whose beam falls down the shaft; after hours a violet lantern in the spire. In both a ring of five lamps one looks up through. From the door: a ship on the far wall with one white dove in it under a red lamp, and the desk under her, before a painted dove in a wreath that the roll comes down over.
- To do: put out seed, and she flies down with her question on a roll; press an answer once to pick it and again to send it, since one key must never approve anything, and she takes it up the shaft; an answer nobody asked for falls back. Turn the crank, and five bays answer
  one after another but for one, another each time, which goes dark and says when it was last seen. Send the orrery round (opens `every-workspace-is-a-spaceship`). Weigh a rebuilt ship against the one it would replace: 18 of 19 won, and the nineteenth goes down on the other side. Take the letter that came with something in it (opens `google-analytics-gmail-python`, the `letters` thing's post).
- The floor is the project's board: five bays round a plaited ring, eight berths to a bay, thirty-two of the forty taken, and the ship that waits glows. The rack has the same forty holes, a row to a bay.
- Night: bats under the landing bricks, small dragons and lit windows in the nests, two dragons among the five on the perches.
- What stood in the way: the counter across the arch, its rack and the `letters` thing went in, along the left wall.

**Gate's east tower.** Stands (`watch.py`, `watch.js`; the shell is `towerkit.py` and `towers.js`, which its twin has too). The watch: one tower that minds the four on the wall, as the wiped laptop of the post watches the other four machines.
- Light: a signal lamp with four barrels; by day the sun down a shaft in the vault, after hours small lamps and the moon in the slit. From the door: that lamp, and behind it the town in relief, a light on each of the wall's four towers.
- To do: open the lamp's lids one after another, and a beam goes to each tower, which answers, but for the one that is asleep; knock at that one, a small tower with a face and a nightcap, and it is half awake at once and awake when the hand has gone past its eleven marks;
  send a line through the pipe to the other slate, where it lies unsent while the lamp says "working", press Enter twice, and the third time leave it, because somebody is typing; slide two keys together that have two names, and they are one key; turn a leaf of the log, and it opens the post.
- The post says otherwise than the plan: a line is not sealed but wants an Enter, and it is a knock that wakes, not a ring.
- Night: a bat on the lantern's bracket, fireflies.
- What stood in the way: nothing had to move. The door's middle went 0.27 m south, clear of the gate's jamb.

**Gate's west tower.** Stands (`customs.py`, `customs.js`). A customs desk. The guard outside opens another post.
- Light: a lantern of green glass over the desk, cut as an emerald is. From the door: the desk with a very large letter on it, half of it under a leaf folded down and an emerald for a weight.
- To do: stamp the docket, and it is returned; lift the weight, and the other half of the letter is there, and from then on it opens the post; stamp again, and it is through (the post's own later note: live since December 11); count the month's days on their pegs;
  take five things out of the App Store's crate into the household's; hand four builds in at a hatch and read what came back.
- The plan had the visitor fix what the first half asks. In the post that was done for a month, and well: the letter says so, and the pegs count it.
- Night: a badger clerk in green, wax that is green too.

Not entered in the south: **the garden** [15.7, 128], 20 x 19, has no roof and is walked already; it has no shed (the only shed in the plans is the fold's, in the west). The passage of
the gate is walked as far as the portcullis, which is down.

## East

| Building | Where, size, faces | Way in today | The door | Room | Leads to |
|---|---|---|---|---|---|
| Odeon `odeon` (`places.py`), its players' house (`polish/east/house.py`) | [34.8, 13.1], 4.85 x 11, a lean-to on the odeon's back wall, south | two leaves in its gable, at the end of the paved path | that door, [35.2, 18.6], 1.6 wide | 4.2 x 10, 3 to 4.1 high under its roof, stands | `emerald-exchange`, `built-for-the-remote` |
| Odeon's store `odeon-behind` (`east_stage.py`) | [31.43, 10.35], 5.3 x 1.9, west, on the players' house's low side | open on posts, full of racks | none of its own | none: it is open | with the odeon |
| Castellum `castellum` (`east_water.py`) | [54.6, 65.2], 6.8 x 3.4, 3.7 high, west | none: four lions and a trough | new, north end, [54.7, 61.8], 1.2 wide | 5.8 x 2.2, 2.1 high | no project; `five-bullets-four-routes` |

**Odeon.** Its players' house stands (`odeon.py`, `odeon.js`; the building is `polish/east/house.py`). The seats and stage are walked, so nothing can go under them: the house is a lean-to behind them, where the store stood,
x 32.4 to 37.25 and z 7.6 to 18.6, its door straight ahead of whoever comes up the paved path at x 36. One floor and one door. Not built: the passage behind the stage has its floor 1.1 m up; five steps to it, and the middle stage door as a way out on the stage.
- Light: the picture itself, thrown on the end wall. From the door: that wall, a couch before it, and one large button on a stand.
- To do: press the button, and a play begins (one button to play a movie); choose a mask under "Who's watching?", and the choice of plays changes; walk out and come back, and it goes on from where it stopped.
  As built, also: a ring that goes from play to play and to no card that has turned its back, a code with a glass to hold to it, the five old ways to a movie, which do nothing, and a tour on a stand that opens the post. The six plays are the room's own, and
  the four who watch are masks: no film, no name and no picture of the family's library is in it.
- Night: a magic lantern minded by a cat, moths in the beam. By day a slot in the roof throws the sun through painted glass.
- What stood in the way: the store and its posts (4.85 m west now, on the house's low side), a bush, and the players' door, ivy and two lanterns on the back wall. The way line turns east at z 22.4, clear of it. Pictures of the family's own library
  stay out. The actor and the fourth mask keep `swift-was-the-fourth-binding`.

**Castellum.** A solid tank. A valve room under the water is right for the building, but it is narrow, low and far.
- Light: green light through a glass in the ceiling, from the water above. From the door: one fat lead pipe splitting in four.
- To do: open the great cock; shut any of the four taps, and the water finds the next; fill the rack of cups, which stops at five.
- Night: a water dragon's shadow over the glass, frogs on the pipes.
- In the way: the water-drawer at [52.36, 61.42] stands by the corner, clear of the door. The lions keep the same post outside.

Not entered in the east: **the aqueduct** (`civic.py`, x 57.4, z -34 to 152), piers and a channel, a low wall in each arch. The sundial and water clock, kitchen garden, washing, masons' scaffold, wood and charcoal
are things in the open.

## West and north

| Building | Where, size, faces | Way in today | The door | Room | Leads to |
|---|---|---|---|---|---|
| Fold's shed `fold` (`places.py`) | [-47, 2.5], 5.4 x 4, turned 15 degrees, south | a half door, shut, 1.6 wide; hollow for 2 m | the same, [-46.5, 4.4] | 4.6 x 3.2 | no project; `pet-shop-monitoring-with-r` |
| Four wall towers `wall-tower` (`west_things.py`) | [-62.2, 17] and [-62.2, 84] face east, [-30, -33.2] south, [-51.5, 151.2] north; 5.2 x 3.3 | a shut plank door, 1.1 wide, at the foot; an open guard post on top, 6.52 up | the plank door, once two floors can be walked | 4 x 2.2 | no honest match of their own |

**Fold's shed.** Three grown dachshunds, a litter, and a fourth bed.
- Light: a lantern on the beam; by day the open top half of the door. From the door: four baskets in a row, the last one empty.
- To do: turn yesterday's tally board to today's, and a pup that is gone is marked "likely adopted"; turn the peg to the kind you want, and its tag swings when one comes in; put a pup in the fourth basket, and it
  climbs back out, since the fourth dog is still being negotiated.
- Night: the same baskets with eggs, one of them rocking.
- In the way: the fold's fence passes about a metre before the door, too close for the path finder. Open the fence there or make the shed part of the ring. The ewes keep clear.

**Wall towers.** The guard posts on top are the rooms these have today: roofed, open to the walk, entered by it. The lookout stands in the south one with `traffic-flow-python-sql`. The foot of each is solid, and a room
there would lie under the guard post, which the one-height rule forbids. If the walk ever knows two floors, build one room and use it four times, as the outstations of the gate's east tower, with that tower's post: the
project is plainly the same. Until then leave the doors shut.

Not entered in the west: **the hay barn** [-55.6, -5.2], four open bays each full of hay (it opens `bash-fun-download-organizer` as it is); **the masons' lodge** [-1.2, -31.4], an open lean-to whose
roof edge can be stood under (`r-and-python-comprehensive-setup`); the crane, scaffold, coop, well, vines and kitchen beds. The taverns' back wall has windows and jars but no door; a back way out of the
tavern into this yard would be worth a day once the tavern stands.

## Not buildings one enters, anywhere

- **The three market stalls** (`STALLS`, `layout.py`): a trestle table under cloth, a solid circle 1.9 m in radius. There is no inside. Each opens its post from the front.
- The fountain, carts, braziers and benches. The town wall itself, but for the walk on top.
- **The Workshop** is the room the visitor came from.

## What each still needs

| | Buildings | What is between them and a room |
|---|---|---|
| A day and a half | library (the forecourt) | A floor 0.36 up behind a porch, as the shrine has; the `library` thing moves from the doorway to the desk |
| A day, and not sure of it | fold's shed; castellum | The shed is turned 15 degrees and every front here looks along an axis: `hollow.py`'s frame would have to turn, or the shed. The castellum has no opening, and nothing cuts a door into a bare wall |
| Not yet | the four wall towers | A room under a walk needs a walk that knows two floors (`ground.js` gives each spot one height) |

## The order to build them in

Nearest the way out of the Workshop and strongest link first. "Way" is the shortest walk from the porch steps to the door, by `ground.js`; the counting house's runs past the things that stood before its arch until they were moved 4.7 m north.

| | Building | Way | Why here |
|---|---|---|---|
| 0 | Smithy | 27 m | stands; it settled how a door is cut and a room is fetched |
| 1 | Tavern | 30 m | stands; on the line's first branch, a game anybody can play, the project's own table outside |
| 2 | Shrine | 57 m | stands; it settled a raised floor, a door with a lintel and one that looks north |
| 3 | Counting house | 37 m | stands; what stood before its arch moved 4.7 m north |
| 4 | Library | 48 m | stands; the line leads to it, and it leads to every post |
| 5 | Domus | 80 m | stands; first on the street, and it settled how a district's building is walked into |
| 6 | Odeon | 48 m | stands; the strongest link of all (the app is on the App Store), and the only one that needed a new building |
| 7 | Post | 115 m | stands; it settled a room taller than one storey, and is the prize at the end of the street |
| 8 | East tenement | 82 m | stands; Evergreen; fills the street between domus and post |
| 9 | Assay room | 46 m | stands; the tenth and last project, the same shell as the tavern |
| 10 | Bakery | 50 m | stands; a post without a project page |
| 11 | Gate house | 112 m | stands; the best fit of building and post at the gate |
| 12 | Gate's east tower | 120 m | stands; its shell serves the west tower too |
| 13 | Gate's west tower | 121 m | stands; the same shell, a second dress |
| 14 | West tenement | 97 m | stands; a voice told by eye, and better still once there is sound |
| 15 | Fold's shed | none | far off and charming; needs the fence opened |
| 16 | Castellum | 70 m | the tightest room; only if the rest have gone well |
| - | Wall towers | - | wait for a walk with two floors |

After number 9 each of the ten projects in `projects.js` has a room of its own. That is a good place to stop and look.
