# What the town has from outside

Every file in the town that somebody else photographed, scanned or painted: what it is and where it is used, the address of its own page, what that page says of its use, the day it was read, and what was done to it. Everything else in the town is drawn by code or modelled in this repository.

Only what its own page calls CC0 or public domain is used. A new file gets its row here before it is committed. The raw files are not in the repository; `scripts/make-photos.py` and `interiors/scan.py` make what is, from a folder of them (`PHOTO_RAW`).

## The domus

All read on 27 Dec 2026.

| File here | What it is, and where it is used | Its page | What the page says | What was done to it |
|---|---|---|---|---|
| `public/world/village/sets/wood/color.webp` | ambientCG Wood 060, a dark open-pored wood ("Technique: Photometric Stereo"). Over the furniture, shelves and beams of all fifteen rooms (`interiors/sets.js` TIMBER), and in the domus the plain boards and, after hours, the floor | https://ambientcg.com/a/Wood060 | "All assets are released under the Creative Commons CC0 license, making them free to use without attribution - even in commercial circumstances." | The 1K JPG's colour at 640 px, whole, WebP. Its normal and roughness are not kept: the shader reads both off the colour, where a pore is dark |
| `.../sets/marble/color.webp` | ambientCG Marble 026, a beige marble ("Technique: Photometric Stereo"). Faintly in the marble of the domus's portrait; every other marble is drawn by the shader | https://ambientcg.com/a/Marble026 | The same sentence | The 1K JPG's colour at 768 px, WebP. Its normal and roughness are not kept: nothing reads them |
| `.../sets/garland/color.webp` | Wall painting from the west wall of Room L of the villa of P. Fannius Synistor at Boscoreale, about 50 to 40 BC, fresco, 195.6 by 271.8 cm; Metropolitan Museum of Art 03.14.4 (Rogers Fund, 1903), photograph DP141474. On the south wall beside the hearth, 2.62 by 1.92 m | https://www.metmuseum.org/art/collection/search/247008, read as its record at https://collectionapi.metmuseum.org/public/collection/v1/objects/247008 | `"isPublicDomain": true`; the service's own page, https://metmuseum.github.io/, says of that field "When 'true' indicates an artwork in the Public Domain", and that it gives "corresponding high resolution images (JPEG format) that are in the public domain" | Cut out of the museum's wooden frame, made 1856 px wide, WebP. The room's shader gives it a little more contrast and sets it in a ragged edge of mortar |
| `.../sets/minatia-polla/relief.webp`, `world-models/town/interiors/scans/minatia-polla.npz` | "Portræt af ung pige, Minatia Polla": a plaster cast of a Roman portrait of a girl, scanned in three dimensions; Statens Museum for Kunst, Copenhagen, KAS1227. On the pillar by the wheel | https://commons.wikimedia.org/w/index.php?curid=146293273 | "This file is made available under the Creative Commons CC0 1.0 Universal Public Domain Dedication", and of the work itself "This work is in the public domain in its country of origin" | `interiors/scan.py`: turned, scaled to 0.455 m (the file has no unit), 1,999,994 triangles cut to 10,349, thickest on the face and wherever the hair is cut deep, each corner with the way the scan itself looks there, and the scan's own surface laid out round its axis as a picture. The file's address and SHA-256 are in `scans/minatia-polla.json` |

The Met's own page for the painting answers a script with a bot check, so its row above quotes the museum's API. Read in a browser on the same day, that page says "Public Domain" and "Open Access data and public domain images are available for unrestricted commercial and noncommercial use without permission or fee."

ambientCG's licence page (https://ambientcg.com/license) says for both sets: "All ambientCG assets are provided under the Creative Commons CC0 1.0 Universal License".

SHA-256 of the raw files, as they were downloaded:

| Raw file | SHA-256 |
|---|---|
| Wood060_1K-JPG.zip | d24016c47f4c385bb029cd52d616de97da1509cbc033c49b5670a549d194b136 |
| Marble026_1K-JPG.zip | 3fe558b15c3fd0e7d08ee98e3a265419a01a40da3fe0af5625e2f321f0a5c056 |
| DP141474.jpg | d0d6ded76ed249c19b9d60e1339fce9bede033d329e07bc8027bd8ce121b0e69 |
| KAS1227, 3D model.stl | df4f1620810be68bb0d382c55da77e58c8f5036811a17155d38eb0ff746de2cc |

## The shrine

Both read on 27 Dec 2026.

| File here | What it is, and where it is used | Its page | What the page says | What was done to it |
|---|---|---|---|---|
| `public/world/village/sets/hera-barberini/relief.webp`, `world-models/town/interiors/scans/hera-barberini.npz` | "Hoved fra statuen Hera Barberini", the head of the statue called the Hera Barberini: a plaster cast ("Gipsafstøbning") of a marble, scanned in three dimensions; Statens Museum for Kunst, Copenhagen, KAS622. On the stand at the tree's left, by the marriage act | https://commons.wikimedia.org/w/index.php?curid=146325414 | "This file is made available under the Creative Commons CC0 1.0 Universal Public Domain Dedication", and of the work itself "This work is in the public domain in its country of origin" | `interiors/scan.py`: turned, scaled to 0.58 m (the file has no unit and the page no size), 1,067,546 triangles cut to about 6,900, most of them on the face and hair, and the scan's own surface laid out round its axis as a picture. The turned foot under it is drawn anew after the scan's outline (`shrine.py` goddess()). The file's address and SHA-256 are in `scans/hera-barberini.json` |
| `.../sets/shield-bearer/color.webp` | "Wall painting from Room H of the Villa of P. Fannius Synistor at Boscoreale", about 50 to 40 BC, fresco, 177.8 by 102.2 cm: a woman with a shield; Metropolitan Museum of Art 03.14.7 (Rogers Fund, 1903), photograph DP140602. In the back wall's panel at the tree's right, 1.584 by 0.924 m | https://www.metmuseum.org/art/collection/search/247011, read as its record at https://collectionapi.metmuseum.org/public/collection/v1/objects/247011 | `"isPublicDomain": true`; what the service says of that field stands under the domus | Cut out of the grey ground, the museum's wooden mount, the strip of new plaster down its left side and the dark band along its foot: what is kept is about nine tenths of it each way, shown at its own size (0.583 as wide as tall; by the museum's measure the whole is 0.575). Made 1152 px wide, WebP. The room's shader makes it lighter by day and gives it a broken edge in new plaster |

The scan's page also calls the file "a faithful photographic reproduction of an original two-dimensional work of art", which is the wording of Commons' template and not true of a scan of a head; its CC0 line is of the file itself. The museum's own website was not opened for the painting: it answers a script with a bot check.

SHA-256 of the raw files, as they were downloaded:

| Raw file | SHA-256 |
|---|---|
| KAS622, 3D model.stl | e2722467ebed120950ef08e0953acfde74f728c4ed7109ad53fc932714c6dea5 |
| DP140602.jpg | 0371677561137ec15eb3c92fbf6971b2bee11261fb3f6a20923e5e9472e00706 |

## The players' house

Both read on 27 Dec 2026.

| File here | What it is, and where it is used | Its page | What the page says | What was done to it |
|---|---|---|---|---|
| `public/world/village/sets/kithara/color.webp` | Wall painting from Room H of the villa of P. Fannius Synistor at Boscoreale, a woman with a kithara and a girl behind her chair, about 50 to 40 BC, fresco, 186.7 by 186.7 cm; Metropolitan Museum of Art 03.14.5 (Rogers Fund, 1903), photograph DP105943. On the west wall behind the lantern, 1.49 by 1.54 m | https://www.metmuseum.org/art/collection/search/247009, read as its record at https://collectionapi.metmuseum.org/public/collection/v1/objects/247009 | `"isPublicDomain": true`, which the service's own page explains as quoted under the domus | Cut out of the museum's mount, and with it the strip of new plaster on its left and the grey repairs on its right, so it is 0.97 as wide as high where the museum gives a square; made 1700 px wide, WebP. The room's shader gives it more contrast |
| `.../sets/aristophanes-menander/relief.webp`, `world-models/town/interiors/scans/aristophanes-menander.npz` | "Portrætter af Aristophanes & Menander, græske komediedigtere": a plaster cast ("Gipsafstøbning") of a double herm, two heads back to back, scanned in three dimensions; Statens Museum for Kunst, Copenhagen, KAS341. On the pillar between the painting and the robes | https://commons.wikimedia.org/w/index.php?curid=146328853 | "This file is made available under the Creative Commons CC0 1.0 Universal Public Domain Dedication", and of the work itself "This work is in the public domain in its country of origin" | `interiors/scan.py`: turned, scaled to 0.46 m (the file has no unit and the page no size), 1,999,996 triangles cut to about 7,900, most of them where the hair, the eyes and the beard are cut deep, and the scan's own surface laid out round its axis as a picture. The file's address and SHA-256 are in `scans/aristophanes-menander.json` |

The museum's page says whom the pair shows and not which is which. That the bearded one is Aristophanes and the shaven one Menander is how the two are usually told apart, and is ours to answer for.

| Raw file | SHA-256 |
|---|---|
| DP105943.jpg | ba585ea324741da726fe76fcc1a9693ceb8c63e44ed8308a6b211ca4edd5f75e |
| KAS341, 3D model.stl | a3936d20312625cb7dc93fd33a64fc9cad18c35c888b3733509d9058447d86be |

## The library

All read on 27 Dec 2026.

| File here | What it is, and where it is used | Its page | What the page says | What was done to it |
|---|---|---|---|---|
| `public/world/village/sets/homer/relief.webp`, `world-models/town/interiors/scans/homer.npz` | "Portræt af Homer (8. årh. f.Kr.), græsk digter": a plaster cast ("Gipsafstøbning") of a portrait of Homer, scanned in three dimensions; Statens Museum for Kunst, Copenhagen, KAS210. On a bracket on the west column past the table | https://commons.wikimedia.org/w/index.php?curid=146328995 | "This file is made available under the Creative Commons CC0 1.0 Universal Public Domain Dedication", and of the work itself "This work is in the public domain in its country of origin" | `interiors/scan.py`: turned, scaled to 0.52 m foot and all (the file has no unit; its head comes out at life size), 900,008 triangles cut to 3,000, and the scan's own surface laid out round its axis as a picture. `interiors/library.py` turns its round foot again to the circles that fit the scan's best, and leaves out the hollow back, which looks at the column. The file's address and SHA-256 are in `scans/homer.json` |
| `.../sets/plato/relief.webp`, `.../scans/plato.npz` | "Platon (427-347 f.Kr.), græsk filosof": a plaster cast ("Gipsafstøbning") of a portrait of Plato, scanned in three dimensions; Statens Museum for Kunst, Copenhagen, KAS2111. On a bracket on the east column past the table | https://commons.wikimedia.org/w/index.php?curid=146177578 | The same two sentences | The same: scaled to 0.40 m foot and all, 1,714,254 triangles cut to 2,600, its foot turned again too. `scans/plato.json` |
| `.../sets/muse/color.webp` | "Fragment of a Yellow Fresco Panel with Muse" (also "Fresco with a Muse"), Roman, A.D. 1–79, fresco, 63.2 by 40 cm in its backing; J. Paul Getty Museum 70.AG.92, image 00762501. Framed, on the column to the right of the niche, 0.64 by 1.00 m | https://www.getty.edu/art/collection/object/103SQ3, and its record at https://data.getty.edu/museum/collection/object/2088ca45-7c0f-410a-a342-748d95c7fd5d | "Images provided here are believed to be in the public domain and are available under CC0 through Getty's Open Content Program"; the record says "No Copyright" and "Public Domain" | Fetched 3000 px wide from the museum's image service; the black ground and the backing's edge cut off, made 1024 px wide, WebP. The room's shader gives it a little more contrast, and after hours takes some of the lamps' orange out of it |

What does not match up, or was chosen here:

- Homer's page gives the cast as 330 mm high and 370 mm wide. The scan is twice as high as it is wide with the foot it stands on (130 by 70 units, and no unit named), so that size is not the scan's, and it was not used.
- Both portraits are scans of plaster casts, not of marbles. The room shows them as marble. Neither page says which marble its cast was taken from.
- The muse hangs 1.6 times as large as she is. The cut picture is 0.637 as wide as it is high, the museum's stated size 0.633.
- The Getty's text says the fresco "may have come from Boscoreale" and that its muse "probably represents Melpomene". The plate in the room says no more than "A MUSE".

SHA-256 of the raw files, as they were downloaded:

| Raw file | SHA-256 |
|---|---|
| KAS210, 3D model.stl | de9b1ce2813673dde14befe5956089ca3bd3dfc389d90aac65b3699534fb03df |
| KAS2111, 3D model.stl | 66a42931462bd83a80879587baf04c256dd2d40f3f52923c7848d62f3933448a |
| 70.AG.92, `/full/3000,/0/default.jpg` of image e153ac95-4c0e-4427-aee5-8db884e186e5 | 6f3694fc2e6d5908390de943d448d2a1869f3f6caaa5039845bc3a037093c8a4 |

## The tavern

All read on 27 Dec 2026.

| File here | What it is, and where it is used | Its page | What the page says | What was done to it |
|---|---|---|---|---|
| `public/world/village/sets/dice-players/color.webp` | "Dice players. Roman fresco from the Osteria della Via di Mercurio (VI 10,1.19, room b) in Pompeii": two men at a round table in a tavern's back room, the thing this room is for. On the back wall over the north bench, 1.46 by 1.15 m, larger than it is in Pompeii (the page gives no size) | https://commons.wikimedia.org/wiki/File:Pompeii_-_Osteria_della_Via_di_Mercurio_-_Dice_Players.jpg | "This is a faithful photographic reproduction of a two-dimensional, public domain work of art." Of the work itself: "This work is in the public domain in its country of origin and other countries and areas where the copyright term is the author's life plus 100 years or fewer." Of the photograph: "This photographic reproduction is therefore also considered to be in the public domain in the United States. In other jurisdictions, re-use of this content may be restricted" | Four pixels or so taken off each side, made 1184 px wide, WebP. The room's shader breaks its edge and sets it in mortar |
| `.../sets/antinous-dionysus/relief.webp`, `world-models/town/interiors/scans/antinous-dionysus.npz` | "Buste fra statue af Antinoos som Dionysos, med efeukrans med druer" (bust from a statue of Antinous as Dionysus, with an ivy wreath with grapes): a plaster cast ("Gipsafstøbning"), scanned in three dimensions; Statens Museum for Kunst, Copenhagen, KAS1513. The museum notes that parts of the hair and wreath are later than antiquity ("dele af hår og krans efterantikke"). On the bracket over the south bench | https://commons.wikimedia.org/w/index.php?curid=146285351 | "This file is made available under the Creative Commons CC0 1.0 Universal Public Domain Dedication", and of the work itself "This work is in the public domain in its country of origin" | `interiors/scan.py`: turned, scaled to 0.66 m (the file has no unit; well over life is this room's choice), 1,560,630 triangles cut to 7,479, thickest on the face, and the scan's own surface laid out round its axis as a picture, taken with the bowed head held upright. The file's address and SHA-256 are in `scans/antinous-dionysus.json` |

The photograph of the dice players was not made by a museum that gives its pictures away. Its page names as its source "Filippo Coarelli (ed.): Pompeji. Hirmer, München 2002, p. 146", a printed book, scanned by the uploader; it is called public domain because a faithful photograph of a flat old painting has no copyright of its own in the United States, and the same page says other countries may see that otherwise. The scan of the bust has the museum's own CC0.

SHA-256 of the raw files, as they were downloaded:

| Raw file | SHA-256 |
|---|---|
| Pompeii - Osteria della Via di Mercurio - Dice Players.jpg | d63aa311ce102a9696b0e848adc5147bd10d4e790b26a97d9c1830cc78948b8e |
| KAS1513, 3D model.stl | d0babaca549e3682d41c0c1a9050ee61521004ed8665c41944679bf2a4d4871e |

## The customs desk

All read on 27 Dec 2026.

| File here | What it is, and where it is used | Its page | What the page says | What was done to it |
|---|---|---|---|---|
| `public/world/village/sets/harbour/color.webp` | "Harbor scene, fresco. 51.5 x 49.5 cm. From Stabiae, Italy", about A.D. 50 to 79; Naples, Museo Archeologico Nazionale 9514. On the west wall to the right of the pegs, 1.14 by 1.06 m | https://commons.wikimedia.org/wiki/File:Sc%C3%A8ne_de_port,_fresque.jpg | "This is a faithful photographic reproduction of a two-dimensional, public domain work of art." Of the work itself: "This work is in the public domain in its country of origin and other countries and areas where the copyright term is the author's life plus 100 years or fewer." Of the photograph: "This photographic reproduction is therefore also considered to be in the public domain in the United States. In other jurisdictions, re-use of this content may be restricted" | Eight to ten pixels taken off each side, made 1216 px wide, WebP. The room's shader breaks its edge, sets it in mortar with a painted border round it, brings its whites down to the wall's by day and takes some of the lamps' orange out of it after hours |
| `.../sets/togate-man/relief.webp`, `world-models/town/interiors/scans/togate-man.npz` | "Mand med kortstudset hår og skæg. Toga med vandret fold, trabea" (a man with close-cut hair and beard; a toga with a level fold, the trabea): a plaster cast ("Gipsafstøbning") of a bust, scanned in three dimensions; Statens Museum for Kunst, Copenhagen, KAS685. On the green pillar in the corner beyond the slit | https://commons.wikimedia.org/w/index.php?curid=146324294 | "This file is made available under the Creative Commons CC0 1.0 Universal Public Domain Dedication", and of the work itself "This work is in the public domain in its country of origin" | `interiors/scan.py`: turned, scaled to 0.76 m foot and all (the file has no unit and the page no size; his head comes out a little over life), 1,510,786 triangles cut to 8,885, thickest on the face and in the folds, and the scan's own surface laid out round its axis as a picture. The file's address and SHA-256 are in `scans/togate-man.json` |

What does not match up, or was chosen here:

- The harbour hangs 2.2 times as large as it is. The cut picture is 1.075 as wide as it is high; by the page's measure the whole is 1.04.
- The photograph was not given away by a museum. Its page names as its source "from Le Musée absolu, Phaidon, 10-2012", a printed book, photographed by the uploader, and calls it public domain because a faithful photograph of a flat old painting has no copyright of its own in the United States; the same page says other countries may see that otherwise.
- Commons has a second photograph of the same painting, out of another book ([Stabiae - Port Scene - MAN.jpg](https://commons.wikimedia.org/wiki/File:Stabiae_-_Port_Scene_-_MAN.jpg)), where the water is violet and everything darker. Which is nearer the wall in Naples was not checked. The green one is used.
- That other page says the painting "Perhaps" shows "the harbour of Puteoli". The one used does not name the harbour, and the words in the room say no more than "A HARBOUR, FROM STABIAE".
- The man's page names nobody under "depicted people". The museum's own picture file, linked there, has "Bust of a Man (Gordianus Africanus)" in its name. The pillar says "A MAN in a toga".
- The scan is of a plaster cast, not of a marble; the room shows it as marble, and the page does not say which marble it was taken from.

SHA-256 of the raw files, as they were downloaded:

| Raw file | SHA-256 |
|---|---|
| Scène de port, fresque.jpg | e906df6ae7521d46f317aba3add4efb8c1e29d8edc692e3a46f671c8b6a58c7e |
| KAS685, 3D model.stl | 332caf9d925aa3f65cf52cf60f665441e3a111eb34c9f0bd224a8e2461b6de04 |

## The counting house

Both read on 27 Dec 2026.

| File here | What it is, and where it is used | Its page | What the page says | What was done to it |
|---|---|---|---|---|
| `public/world/village/sets/julius-caesar/relief.webp`, `world-models/town/interiors/scans/julius-caesar.npz` | "Julius Caesar": a painted plaster cast ("Gipsafstøbning, bemalet") of a portrait head, scanned in three dimensions; Statens Museum for Kunst, Copenhagen, KAS297. On the pillar between the desk and the strongbox | https://commons.wikimedia.org/w/index.php?curid=146328640 | "This file is made available under the Creative Commons CC0 1.0 Universal Public Domain Dedication", and of the work itself "This work is in the public domain in its country of origin" | `interiors/scan.py`: turned, scaled to 0.52 m foot and all, which is the height its page gives, 1,727,524 triangles cut to 9,660, thickest on the face and ears, and the scan's own surface laid out round its axis as a picture. The turned foot is drawn anew to the circles that fit the scan's best, and the scan's own triangles there are left out (`counting-house.py` portrait()). The file's address and SHA-256 are in `scans/julius-caesar.json` |
| `.../sets/terentius-neo/color.webp` | "Portrait of Terentius Neo and his wife", a "Fresco representing a couple, fourth style, Nero era, from Pompeii", 58 by 53 cm; National Archaeological Museum, Naples, 9058. He holds a roll, she a pair of wax tablets and a stylus. Let into the north wall past the scales, 0.80 by 0.90 m | https://commons.wikimedia.org/wiki/File:MANNapoli_9058_couple_painting.jpg | "This file is made available under the Creative Commons CC0 1.0 Universal Public Domain Dedication." Its source is "Own work": the photographer, Jebulon, gave it | Cut out of the museum's painted wooden frame, made 1344 px wide, WebP. The room's shader takes some of the lamps' orange out of it, gives it a little more contrast, breaks its edge and sets it in mortar with a painted border |

What does not match up, or was chosen here:

- The CC0 on the painting's page is the photographer's, for the photograph; the museum itself has released nothing. The fresco is two thousand years old, so nobody has a copyright in it, but it belongs to a state museum in Italy, whose law on cultural property (Codice dei beni culturali, articles 107 and 108) can ask for leave and a fee where pictures of such things are used to earn money. The page does not speak of that, and it was not looked into further here.
- They hang one and a half times as large as they are, which makes their heads as large as life. The cut picture is 0.891 as wide as it is high, the page's stated size 0.914: a little of the plaster's edge was cut off with the frame.
- The page's file name says only "couple painting"; it gives their names in its caption and in its French and Italian text; the older name for the man, Paquius Proculus, is in the same text as a mistake.
- He is a scan of a plaster cast, not of a marble, and is shown as marble. The page does not say which marble the cast was taken from. There is a second Caesar among the museum's scans (KAS1034), whose own title ends in a question mark; this one's does not.
- The scan's page also calls the file "a faithful photographic reproduction of an original two-dimensional work of art", which is the wording of Commons' template and not true of a scan of a head.

SHA-256 of the raw files, as they were downloaded:

| Raw file | SHA-256 |
|---|---|
| KAS297, 3D model.stl | 3777e48425b4e940a5e2be37ca8289ac91b71d4187f863e104779938a7f7054e |
| MANNapoli 9058 couple painting.jpg | e3f896f04fab40a44d1c51eba47fd98c4a49f1ec5155561375c808ec0db708c7 |

## The watch

Both read on 27 Dec 2026.

| File here | What it is, and where it is used | Its page | What the page says | What was done to it |
|---|---|---|---|---|
| `public/world/village/sets/miltiades/relief.webp`, `world-models/town/interiors/scans/miltiades.npz` | "Hjelmklædt kriger, Miltiades" (helmeted warrior, Miltiades): a plaster cast ("Gipsafstøbning") of a herm, scanned in three dimensions; Statens Museum for Kunst, Copenhagen, KAS519. On a bracket on the far wall, to the right of the map | https://commons.wikimedia.org/w/index.php?curid=146326388 | "This file is made available under the Creative Commons CC0 1.0 Universal Public Domain Dedication", and of the work itself "This work is in the public domain in its country of origin" | `interiors/scan.py`: turned, scaled to 0.56 m, block and helmet and all, which makes the head life size (the file has no unit and the page no size), 1,000,002 triangles cut to 7,272, thickest on the face, and the scan's own surface laid out round its axis as a picture. `interiors/watch.py` leaves out the few hundred triangles of his back that no visitor can stand before. The site draws the chest and the block under the neck smooth: they reach farther from the axis than the picture holds. The file's address and SHA-256 are in `scans/miltiades.json` |
| `.../sets/grotto/color.webp` | "Cubiculum (bedroom) from the Villa of P. Fannius Synistor at Boscoreale", ca. 50–40 BCE, fresco; Metropolitan Museum of Art 03.14.13a–g (Rogers Fund, 1903), photograph DP-24001_004, the whole of the end wall with the window in it. Of that wall the panel to the right of the red column: an arbour with vines over a rock, and in the rock a grotto with ivy, birds and a fountain. Let into the far wall, to the left of the map, 0.725 by 1.36 m | https://www.metmuseum.org/art/collection/search/247017, read as its record at https://collectionapi.metmuseum.org/public/collection/v1/objects/247017, which lists the photograph | `"isPublicDomain": true`; what the service says of that field stands under the domus | Cut out of the photograph of the wall (1180 by 2214 of its 4000 by 3758 pixels), made 1000 px wide, WebP. The room's shader breaks its edge, sets it in mortar and gives it a good deal more light and contrast, and a little more colour; after hours it takes some of the lamps' orange out of it |

What does not match up, or was chosen here:

- The scan's page calls the file "a faithful photographic reproduction of an original two-dimensional work of art", which is the wording of Commons' template and not true of a scan of a head; its CC0 line is of the file itself.
- He is a scan of a plaster cast, not of a marble, and the room shows him as marble. The page does not say which marble the cast was taken from, how old that is, or why he is called Miltiades. The bracket says no more than the title does.
- The museum's record gives the size of the whole room (265.4 by 334 by 583.9 cm) and none for a panel. If the photograph's width is the room's 334 cm, this one is about 1.0 by 1.85 m, so it hangs here at about three quarters of its size.
- It is a piece of a larger wall and is shown as one. That it is a grotto and an arbour is what we see in it: the record does not name what is painted on each wall.
- The museum's own website was not opened: it answers a script with a bot check.

SHA-256 of the raw files, as they were downloaded:

| Raw file | SHA-256 |
|---|---|
| KAS519, 3D model.stl | 49f527c4051d17e2b6941a4c148bec52393184dde2cfbe135cff7ba548204cf9 |
| DP-24001_004.jpg | 432c7bf2a0e064d61eec3661ef02d6bc8706901061598f717a7d1e37fe382a08 |

## The gate house

The portrait's page was read on 28 Dec 2026, the painting's record on 27 Dec 2026.

| File here | What it is, and where it is used | Its page | What the page says | What was done to it |
|---|---|---|---|---|
| `public/world/village/sets/bearded-man/relief.webp`, `world-models/town/interiors/scans/bearded-man.npz` | "Portræt af skægget mand med feltherrekappe over venstre skulder" (portrait of a bearded man with a general's cloak over his left shoulder): a plaster cast ("Gipsafstøbning"), scanned in three dimensions; Statens Museum for Kunst, Copenhagen, KAS1087. On the pillar at the left of the fire | https://commons.wikimedia.org/w/index.php?curid=146294674 | "This file is made available under the Creative Commons CC0 1.0 Universal Public Domain Dedication", and of the work itself "This work is in the public domain in its country of origin and other countries and areas where the copyright term is the author's life plus 100 years or fewer" | `interiors/scan.py`: turned so that his face gives the front, scaled to 0.60 m, foot and all, 1,610,024 triangles cut to 8,037, thickest on the face, the cloak and where hair and beard are cut deep, and the scan's own surface laid out round its axis as a picture. `interiors/gatehouse.py` puts a turned foot and a plain block over it in the place of the scan's own, on the same line, closes a drill hole in the fringe to a shallow one, and leaves out what of his back nobody can see. The file's address and SHA-256 are in `scans/bearded-man.json` |
| `.../sets/town-gate/color.webp` | One panel of the painted walls of the "Cubiculum (bedroom) from the Villa of P. Fannius Synistor at Boscoreale", about 50 to 40 BC, fresco; Metropolitan Museum of Art 03.14.13a–g (Rogers Fund, 1903), photograph DP-24001_005, of one long wall: a great shut gate with a town behind it. On the end wall between the fire and the small gate, 1.00 by 1.51 m | https://www.metmuseum.org/art/collection/search/247017, read as its record at https://collectionapi.metmuseum.org/public/collection/v1/objects/247017, which lists the photograph under `additionalImages` | `"isPublicDomain": true`; what the service says of that field stands under the domus | The one panel cut out of the photograph of the wall, from the dark strip at its left to the red column at its right, 880 by 1330 px, kept at that size, WebP. The room's shader gives it a little more colour and contrast, a chipped edge in mortar and a painted border, and takes most of the fire's orange out of the light on it |

What does not match up, or was chosen here:

- The page gives no size, and the file has no unit. Read as millimetres it would be 130 high, a small copy. He stands here at 0.60 m, foot and all, which makes his head as large as life, 0.23 m from chin to crown.
- It is a scan of a plaster cast. The room shows it as marble. Neither the page nor the file says what the cast was taken from, when that was made or whom it shows: the page's artist is unknown, its date is empty, and all it dates is that the museum acquired the cast on 31 December 1902. The pillar has the museum's words and no more. That he is a watchman is this room's story, and is written nowhere in it.
- The page's title calls him a bearded man. The museum's own photograph of the cast, which the page links to, is named "Portrait of a young man" in its address. The title is followed.
- The page's "kappe" is a cloak, not a cap; "feltherre" is a general. Both words are translated here by us.
- The scan's page also calls the file "a faithful photographic reproduction of an original two-dimensional work of art", which is the wording of Commons' template and not true of a scan; its CC0 line is of the file itself.
- The museum's size is the whole room's (265.4 by 334 by 583.9 cm). By the scale of the photograph the panel is about 1.28 by 1.94 m on its wall, so it hangs here at a little under eight tenths of its size.
- The museum's record does not say what the panel shows. "A gate and its town" on its border is ours to answer for.
- The museum's own website was not opened for the painting: it answers a script with a bot check.

SHA-256 of the raw files, as they were downloaded:

| Raw file | SHA-256 |
|---|---|
| KAS1087, 3D model.stl | a672b2e46edbffc2ed3bb545b837880e13a32ff2b41604a32abf7747d39831cb |
| DP-24001_005.jpg | 3eee109aee07b59d03fe9d16f5e06ada2024a5635cbf8d4da52157e5ec67f78a |

## The assay room

Both read on 27 Dec 2026.

| File here | What it is, and where it is used | Its page | What the page says | What was done to it |
|---|---|---|---|---|
| `public/world/village/sets/thetis-forge/color.webp` | "Thetis at Hephaestos' forge waiting to receive Achilles' new weapons", fresco from Pompeii (IX I, 7, triclinium e), first century AD, "cm 159 x 113"; Naples National Archaeological Museum, Inv. 9529. Photographed by Marie-Lan Nguyen, who put it on Commons as the user Jastrow. A smith's work is held up before the one it is for, which is what this room does with a cup. On the south wall over the ledger, 1.04 by 1.33 m | https://commons.wikimedia.org/wiki/File:Achilles_weapons_MNA_Naples.jpg | "This file has been identified as being free of known restrictions under copyright law, including all related and neighboring rights." Of the work: "This work is in the public domain in its country of origin and other countries and areas where the copyright term is the author's life plus 100 years or fewer" | Some eight pixels taken off each side, so that the fresco's own dark border stays; made 1280 px wide, WebP. The room's shader breaks its edge, sets it in mortar, and by day makes it a little warmer |
| `.../sets/marcus-aurelius/relief.webp`, `world-models/town/interiors/scans/marcus-aurelius.npz` | "Portræt af Marcus Aurelius (kejser 161-180 e.Kr.)" (portrait of Marcus Aurelius, emperor AD 161-180): a plaster cast ("Gipsafstøbning"), scanned in three dimensions; Statens Museum for Kunst, Copenhagen, KAS979. On the pillar at the ledger's right | https://commons.wikimedia.org/w/index.php?curid=146320810 | "This file is made available under the Creative Commons CC0 1.0 Universal Public Domain Dedication", and of the work itself "This work is in the public domain in its country of origin" | `interiors/scan.py`: turned, scaled to 0.66 m foot and all (the file has no unit and the page no size; a little over life is this room's choice), 1,977,992 triangles cut to 8,479, thickest on the face and where hair and beard are cut deep, and the scan's own surface laid out round its axis as a picture. The file's address and SHA-256 are in `scans/marcus-aurelius.json` |

What does not match up, or was chosen here:

- The page gives the fresco as 159 by 113 cm, 0.71 as wide as high. The photograph is 0.78 as wide as high, border and all, so one of the two is not of the same piece of wall. It is shown as the photograph has it, a little under the size given.
- The page dates it "between circa 1 and circa 54 AD"; its first upload there said "third quarter of the 1st century CE". The label in the room gives no date.
- The file on Commons is not as the photographer left it: another user put in a version with "better colors" on 19 Dec 2021. That version is the one used.
- The portrait is a scan of a plaster cast, not of a marble, and the room shows it as marble. The page does not say which marble the cast was taken from.
- A painting nearer still to this room is known: Cupids as goldsmiths, with their scales and their furnace, in the House of the Vettii. It was not used. The sharp photographs of it on Commons were taken over from another website, by photographers who are not said to have released them, and the one its photographer did release as CC0 is a small and blurred slide.

SHA-256 of the raw files, as they were downloaded:

| Raw file | SHA-256 |
|---|---|
| Achilles weapons MNA Naples.jpg | 93ac2de38b3f2c10a45da159e3bf002ffd904bb60d7ba9b9cbf8726a5e534eab |
| KAS979, 3D model.stl | 17c5d2ee27079dcefddfac74f0ef2e00bc71dc4b526bdc0c6fa9c8825e1a9e31 |

## The bakery

Both read on 28 Dec 2026.

| File here | What it is, and where it is used | Its page | What the page says | What was done to it |
|---|---|---|---|---|
| `public/world/village/sets/wheat-and-fruit/color.webp` | "Wall painting fragment from the peristyle of the Villa of P. Fannius Synistor at Boscoreale", about 50 to 40 BC, fresco, 90.8 by 64.8 cm; Metropolitan Museum of Art 03.14.1 (Rogers Fund, 1903), photograph DP165161: ears of wheat, leaves and round fruit hung from the capital of a fluted column, on dark red. On the back wall over the sacks, 0.60 by 0.83 m | https://www.metmuseum.org/art/collection/search/247005, read as its record at https://collectionapi.metmuseum.org/public/collection/v1/objects/247005 | `"isPublicDomain": true`; what the service says of that field stands under the domus. Where it was found is in the record's title: "from the peristyle of the Villa of P. Fannius Synistor at Boscoreale" | 2555 by 3477 of the photograph's 3063 by 4000 pixels: the photographer's ground and the rim of the mount are cut off; made 1088 px wide, WebP. The room's shader shows only what lies inside the line the piece broke along (`bakery.js EDGE`, 75 points traced from the photograph) and beds that in mortar, lifts its darks a little, and after hours takes some of the lamps' orange out of it |
| `.../sets/roman-lady/relief.webp`, `world-models/town/interiors/scans/roman-lady.npz` | "Portræt af romersk dame. Frisure med midterskilning og let bølgende hår samlet i nakken" (portrait of a Roman lady, her hair parted in the middle, lightly waved and gathered at the neck): a plaster cast ("Gipsafstøbning"), scanned in three dimensions; Statens Museum for Kunst, Copenhagen, KAS720. On the pillar between the bench and the oven | https://commons.wikimedia.org/w/index.php?curid=146324329 | "This file is made available under the Creative Commons CC0 1.0 Universal Public Domain Dedication", and of the work itself "This work is in the public domain in its country of origin" | `interiors/scan.py`: turned, scaled to 0.56 m foot and all (the file has no unit and the page no size; a little over life is this room's choice), 2,000,268 triangles cut to 9,576, thickest on the face and where the hair is cut deep, and the scan's own surface laid out round its axis as a picture. `interiors/bakery.py` turns her round foot again and leaves out what looks only at the wall. The file's address and SHA-256 are in `scans/roman-lady.json` |

What does not match up, or was chosen here:

- The painting hangs 0.96 times as large as it is. The museum gives it as 1.40 times as high as it is wide; its photograph, mount cut off, has it 1.36 times, and it is shown as the photograph has it.
- What hangs from the column is not described in the record, whose tags for it are "Columns" and "Fruit". The wheat is what we see in it, and the line under it says so and no more: "WHEAT AND FRUIT", "Boscoreale, about 50–40 BC". Which fruit it is, nobody here says.
- The place is in the record's title only: its field "excavation" is empty.
- A broken line runs all the way round inside the photograph's edge. What is outside it looks smoother and seems to be the restorers' filling, which carries column, ground and two of the fruits on to the rim. The record does not speak of it. The room leaves it out, so two fruits end at the break and the piece is smaller here than the museum's stated size, which is with the filling.
- It took the place of Getty 79.AG.112 (two kitchen hands) on 28 Dec 2026: that photograph is as free, but the museum bought the piece from a dealer and does not know where it was found.
- The museum's own website was not opened: it answers a script with a bot check.
- The portrait is a scan of a plaster cast, not of a marble, and the room shows it as marble. The page names neither the lady, nor her date, nor the marble the cast was taken from, so her pillar says only "A ROMAN LADY".
- The scan's page also calls the file "a faithful photographic reproduction of an original two-dimensional work of art", which is the wording of Commons' template and not true of a scan of a head; its CC0 line is of the file itself.

SHA-256 of the raw files, as they were downloaded:

| Raw file | SHA-256 |
|---|---|
| DP165161.jpg | 93b10bfd1bda70bc1b841ce49b676aa737effe32563804168396d3ca37480b30 |
| KAS720, 3D model.stl | 97c6eebfcfbf3d2fb195d05300584d30c36719efc1048bc84267689131af88e9 |

## The smithy

Both read on 28 Dec 2026.

| File here | What it is, and where it is used | Its page | What the page says | What was done to it |
|---|---|---|---|---|
| `public/world/village/sets/herakles-farnese/relief.webp`, `world-models/town/interiors/scans/herakles-farnese.npz` | "Herakles fra statue af Herakles Farnese typen" (Herakles, from a statue of the Farnese type): a plaster cast ("Gipsafstøbning"), scanned in three dimensions; Statens Museum for Kunst, Copenhagen, KAS701. On an iron-bound post of oak by the casting place | https://commons.wikimedia.org/w/index.php?curid=146324393 | "This file is made available under the Creative Commons CC0 1.0 Universal Public Domain Dedication", and of the work itself "This work is in the public domain in its country of origin and other countries and areas where the copyright term is the author's life plus 100 years or fewer" | `interiors/scan.py`: turned, scaled to 0.72 m foot and all, 489,554 triangles cut to 7,938, thickest on the face, the crown and where hair and beard are cut deep, and the scan's own surface laid out round its axis as a picture, taken with his bowed head held upright (28 degrees). The turned foot and the block on it are drawn anew (`smithy.py portrait()`). The room's shader darkens what lies between the locks. The file's address and SHA-256 are in `scans/herakles-farnese.json` |
| `.../sets/peristyle-vessel/color.webp` | "Wall painting fragment from the peristyle of the Villa of P. Fannius Synistor at Boscoreale", about 50 to 40 BC, fresco, 147.3 by 116.8 cm; Metropolitan Museum of Art 03.14.3 (Rogers Fund, 1903), photograph DP165165: a great covered vessel with two handles on a block of red stone. In the east wall past the hearth, 1.07 by 1.18 m | https://www.metmuseum.org/art/collection/search/247007, read as its record at https://collectionapi.metmuseum.org/public/collection/v1/objects/247007 | `"isPublicDomain": true`; what the service says of that field stands under the domus | 2740 by 3010 of the photograph's 3465 by 3797 pixels: the mount, the restorers' plain margins and the band with a meander along the top are cut off; made 1152 px wide, WebP. The room's shader gives it more contrast, a chipped edge in mortar and a painted border, and takes part of the fire's orange out of the light on it |

What does not match up, or was chosen here:

- The scan's page calls the file "a faithful photographic reproduction of an original two-dimensional work of art", which is the wording of Commons' template and not true of a scan of a head; its CC0 line is of the file itself.
- He is a scan of a plaster cast, not of a marble, and the room shows him as marble. The page does not say which marble the cast was taken from. The slip on his post says "Herakles, of the Farnese type", which is the page's title and no more.
- The file has no unit and its page no size: 0.72 m, which makes him larger than life, is this room's choice.
- The museum gives the painting as 1.26 times as high as it is wide; its photograph, mount cut off, has it 1.22 times. It is shown as the photograph has it, at the size the museum's width gives.
- The band along its top was left off because its meander has crooked crosses in it, which a visitor today would read as something else. So this is a piece of the fragment and not all of it.
- The record's one word for what is on it is the tag "Vases". That the vessel is of metal is what we see in it, and the wall says only "A painted vase, from a villa at Boscoreale".
- The museum's own website was not opened: it answers a script with a bot check.

SHA-256 of the raw files, as they were downloaded:

| Raw file | SHA-256 |
|---|---|
| KAS701, 3D model.stl | 582bf914ba61ef18e99453450fcf62449b903110726d3b9882c8d8052b6576a8 |
| DP165165.jpg | b63ae2e9abd04b7418e96e8055362c93a49f7dc5aa904277fe1b4dd247f2fe58 |

## The copy house in the east tenement

Both read on 28 Dec 2026.

| File here | What it is, and where it is used | Its page | What the page says | What was done to it |
|---|---|---|---|---|
| `public/world/village/sets/nauny-weighing/color.webp` | "Book of the Dead for the Chantress of Amun, Nauny", "Papyrus, paint", "ca. 1050 BCE", "L. 521.5 cm (206 5/16 in); H. 35 cm (13 3/4 in)"; The Metropolitan Museum of Art, New York, 30.3.31, Rogers Fund, 1930. One photograph of it, DT11633, the first the record names: her heart in one pan of the scales, a goddess in the other. In a house where a page is held against the thing it describes, this is a page about holding one thing against another. On the south wall between the judge and the scanner, open on two rods, 0.77 by 0.55 m | https://collectionapi.metmuseum.org/public/collection/v1/objects/548344 (the museum's own page is https://www.metmuseum.org/art/collection/search/548344) | `"isPublicDomain":true`, and `"primaryImage":"https://images.metmuseum.org/CRDImages/eg/original/DT11633.jpg"`. The same photograph on Commons (https://commons.wikimedia.org/wiki/File:The_Singer_of_Amun_Nany%27s_Funerary_Papyrus_MET_DT11633.jpg): "This file is made available under the Creative Commons CC0 1.0 Universal Public Domain Dedication" | The pale ground above and below the sheet cut off; made 1408 px wide, WebP. The room's shader lays it on a bent sheet, frays its two long edges, and makes it lighter by day |
| `.../sets/chrysippos/relief.webp`, `world-models/town/interiors/scans/chrysippos.npz` | "Portræt af Chrysippos (ca. 280-207 f.Kr.), græsk filosof" (portrait of Chrysippos, about 280-207 BC, Greek philosopher): a plaster cast ("Gipsafstøbning"), scanned in three dimensions; Statens Museum for Kunst, Copenhagen, KAS602. On the pillar between the trial and the ladder | https://commons.wikimedia.org/wiki/File:Ubekendt,_Portr%C3%A6t_af_Chrysippos_ca_280-207_fKr_,_gr%C3%A6sk_filosof,_,_KAS602,_Statens_Museum_for_Kunst,_3D_model.stl | "This file is made available under the Creative Commons CC0 1.0 Universal Public Domain Dedication", and of the work itself "This work is in the public domain in its country of origin" | `interiors/scan.py`: turned, scaled to 0.56 m foot and all (the file has no unit and the page no size; a tenth over life is this room's choice), 1,491,042 triangles cut to 7,981, thickest on the face, and the scan's own surface laid out round its axis as a picture. The turned foot under him is not the scan's: `tenement.py` turns it again (`logician()`), and leaves out what is only to be seen from the wall. The file's address and SHA-256 are in `scans/chrysippos.json` |

What does not match up, or was chosen here:

- It is a painting on papyrus and not on a wall, and it is Egyptian, a thousand years older than the town's other paintings. It was taken for what it shows and for what it is, a page.
- It is shown 1.6 times its size: the papyrus is 35 cm high, and here it stands 55 cm. The photograph is a piece of about 48 cm out of the roll's 5.2 m; what the two rods hold rolled up is not photographed and only drawn.
- The museum's record calls her Nauny, chantress of Amun; the museum's title as Commons took it over in 2017 is "The Singer of Amun Nany's Funerary Papyrus". The label follows the record of today.
- The board's heading, "The weighing of the heart", is the usual name of the scene and not the museum's title for the roll.
- Of the record's photographs this one is darker and greyer than the others of the same roll; the shader lifts it toward them.
- The portrait is a scan of a plaster cast, not of a marble, and the room shows it as marble. The page does not say which marble the cast was taken from. The plate under his breast, with what is left of an inscription, is the scan's.
- The licence box on the portrait's page is the one for "an original two-dimensional work of art", which a cast is not; the CC0 dedication beneath it is of the file.
- Not used: the woman with wax tablets from Pompeii (Naples, 9084), for this one comes from its museum's own release.

SHA-256 of the raw files, as they were downloaded:

| Raw file | SHA-256 |
|---|---|
| DT11633.jpg | ef0fe300bf35aab230a49017c5ec3d7403de8a96ebfd2796a41dea3b4e777972 |
| KAS602, 3D model.stl | e6c763879554394384d049564c9b82005c5e4ae1cfc56dc6cca17855d927696f |

## The stair hall

Both read on 28 Dec 2026. The painting took the place of another the same day: a woman with a dish, J. Paul Getty Museum 83.AG.222.4.2, which was bought from a dealer in 1983 with no place on record where it was found.

| File here | What it is, and where it is used | Its page | What the page says | What was done to it |
|---|---|---|---|---|
| `public/world/village/sets/red-panels/color.webp` | "Wall painting from Room F of the Villa of P. Fannius Synistor at Boscoreale", Roman, ca. 50–40 BCE, fresco, 193.04 by 113.7 cm; Metropolitan Museum of Art 03.14.12 (Rogers Fund, 1903), photograph DP165194. A painted wall behind a painted pier, and in it three red panels in green frames, as like each other as the doors of a hall whose four doors nobody can tell apart. On the south wall over the porter's desk, 0.81 by 1.40 m | https://www.metmuseum.org/art/collection/search/247016, read as its record at https://collectionapi.metmuseum.org/public/collection/v1/objects/247016 | `"isPublicDomain": true`; what the service says of that field stands under the domus | 2080 by 3574 of the photograph's 2455 by 3780 pixels, made 1024 px wide, WebP. The line where the old paint ends was traced from the photograph as 95 points (`bellhall.js EDGE`), so that neither the museum's grey ground nor the plain margin of its backing is shown; the room's shader roughens that line, sets the piece in lime that laps over it here and there, and lights it for the hall's lamps |
| `.../sets/unnamed-man/relief.webp`, `world-models/town/interiors/scans/unnamed-man.npz` | "Portræt af mand" (portrait of a man): a plaster cast ("Gipsafstøbning"), scanned in three dimensions; Statens Museum for Kunst, Copenhagen, KAS1100. In the hall where names are what tells four doors apart, a man no name is given for. On the pillar between the porter's desk and the rack of names | https://commons.wikimedia.org/w/index.php?curid=146294603 | "This file is made available under the Creative Commons CC0 1.0 Universal Public Domain Dedication"; its licence is entered as `{{Licensed-PD-Art\|PD-old-100-expired\|Cc-zero}}` | `interiors/scan.py`: turned by his face and not his shoulders, scaled to 0.58 m foot and all (the file has no unit and the page no size; a little over life is this room's choice), 1,690,306 triangles cut to 8,350, thickest on the face and where the hair is cut deep, and the scan's own surface laid out round its axis as a picture. The foot's own triangles are left out and a turned one drawn in its place. The file's address and SHA-256 are in `scans/unnamed-man.json` |

What does not match up, or was chosen here:

- Where it was dug up: the record names the place in its title, "Wall painting from Room F of the Villa of P. Fannius Synistor at Boscoreale". Its fields for a place (`excavation`, `locale`, `country`) are empty, and it says nothing of the digging itself.
- The record calls it a wall painting and says no more of what is on it. "Three red panels, alike" is what this room sees; the label in the room says "A PAINTED WALL, from a villa at Boscoreale, 50 to 40 BC", where the record has "ca. 50–40 BCE".
- The piece hangs at about three quarters of its size. In the photograph the whole panel, backing and all, is 0.61 as wide as it is high; the museum's stated size gives 0.59.
- What is left out: the backing's margins, a strip of worn yellow down the left side, about 2.5 cm along the right side, and at the top right corner a patch of bare plaster with a few scraps of old paint in it.
- Not used: the villa's two other pieces of the same room (03.14.10 and 03.14.11), where columns stand before the panels.
- The portrait is a scan of a plaster cast, not of a marble, and the room shows it as marble. The page does not say which marble the cast was taken from, nor when or where that was carved. "No name is given" on the pillar means on that page.

SHA-256 of the raw files, as they were downloaded:

| Raw file | SHA-256 |
|---|---|
| 247016-room-F.jpg | c91aa3622b1b6c33a231398fcfefb638a52e6407c56c29bb55c5230b2168078f |
| KAS1100, 3D model.stl | 6e8d730963d983938d3c4e3662f8ee8c81a8540e8fad8d439f39b48b482a77d7 |

## The post

Both read on 28 Dec 2026.

| File here | What it is, and where it is used | Its page | What the page says | What was done to it |
|---|---|---|---|---|
| `public/world/village/sets/phocion/relief.webp`, `world-models/town/interiors/scans/phocion.npz` | "Hoved tidligere påsat Hermes, såkaldt Fokion" (head formerly set on Hermes, so-called Phocion): a plaster cast ("Gipsafstøbning") of a bearded man's head with a helmet pushed up off his face, scanned in three dimensions; Statens Museum for Kunst, Copenhagen, KAS2373. Hermes carried the gods' messages. In the corner between the counter and the painting, on a pillar | https://commons.wikimedia.org/w/index.php?curid=145649263 | "This file is made available under the Creative Commons CC0 1.0 Universal Public Domain Dedication", and of the work itself "This work is in the public domain in its country of origin and other countries and areas where the copyright term is the author's life plus 100 years or fewer" | `interiors/scan.py`: turned, scaled to 0.58 m foot and all (the room stands him at 0.63), 897,040 triangles cut to 8,480, thickest on the face and where hair and beard are cut deep, and the scan's own surface laid out round its axis as a picture. The room leaves out the scan's turned foot, for one of its own much of the same outline, draws in the ragged end of the block under his neck to stand on it, and leaves out what of his back looks into the corner. The file's address and SHA-256 are in `scans/phocion.json` |
| `.../sets/bird-and-ivy/color.webp` | "Wall painting fragment", Roman, second to third century AD, fresco, 31.8 by 28.9 cm: a bird with a leaf in its beak among ivy; Metropolitan Museum of Art 92.11.10 (Gift of Henry G. Marquand, 1892), photograph DP145600. On the desk's wall left of the wreath, 0.84 by 0.755 m | https://www.metmuseum.org/art/collection/search/245840, read as its record at https://collectionapi.metmuseum.org/public/collection/v1/objects/245840 | `"isPublicDomain": true`; what the service says of that field stands under the domus | Cut out of the photograph close round the piece, made 1088 px wide, WebP. The room's shader leaves out the museum's grey ground along the plaster's own broken edge, sets the piece in lime, and gives it a little more contrast and colour |

What does not match up, or was chosen here:

- The painting is a small piece, and here it is two and a half times its size (2.6), so that it can be seen from the door. The label in the room does not give a size.
- The museum's title is only "Wall painting fragment", and its record's one tag is "Birds". That the leaves are ivy and that what the bird holds is a leaf is ours to answer for. The record names no place it was found.
- The museum gives it as 0.909 as wide as high; cut close round its painted face the picture is 0.898.
- The head's page has no size and its file no unit. At 0.63 m he has 0.22 m from his beard to the helmet's rim, a little over life: this room's choice.
- The page calls him "so-called" Phocion and says he was once set on another cast of the same museum, KAS790 ("Tidligere påsat KAS790"). That KAS790 is the Hermes is read from the title, and was not looked up. The pillar has the museum's words and no more.
- It is a scan of a plaster cast. The room shows it as marble. The page does not say what the cast was taken from.
- The scan's page also calls the file "a faithful photographic reproduction of an original two-dimensional work of art", which is the wording of Commons' template and not true of a scan; its CC0 line is of the file itself.
- The museum's own website was not opened for the painting: it answers a script with a bot check.

SHA-256 of the raw files, as they were downloaded:

| Raw file | SHA-256 |
|---|---|
| KAS2373, 3D model.stl | ef4cd40731e0dc1f73bd08f68043dcd805290ef755aa68aac83d07a58ffe2dfa |
| DP145600.jpg | f019c8b6226c329fd80ee0ee9d9c848b165dfef1d98f7e0e0539eb3f51d99ca6 |

## The old man near by

The old man who talks by the fountain, as he is from close by (`near/`, `src/world/village/near.js`). Both read on 30 Dec 2026. His clothes, sandals, belt, book roll and hair, and every weave, seam and pore, are made by the scripts in `near/` and by `near.js`.

| File here | What it is, and where it is used | Its page | What the page says | What was done to it |
|---|---|---|---|---|
| `public/world/near/talk-a.near`, his head, arms and feet | MakeHuman's base mesh (hm08), its targets for age, weight, height and features, its default bones and their weights, as they lie in the MPFB repository at 894957c | https://github.com/makehumancommunity/mpfb2, and its `LICENSE.ASSETS.md` | The licence there is CC0 1.0. MakeHuman's own page, https://static.makehumancommunity.org/about/license.html: "All core assets are shared under Creative Commons, CC0. The effective consequence of this is that you are free to do as you see fit with the asset or derivates of the assets. You do not need to pay anything, include any copyright notices nor give attribution." | `near/body.py`: made old and lean, given the town's bones and his pose. `near/skin.py`: what the clothes cover left out, the rest thinned |
| `public/world/near/talk-a-skin.avif`, `talk-a-skin-n.avif` | `skins/old_caucasian_male/old_lightskinned_male_diffuse.png` of the MakeHuman system assets | https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html | The pack is listed as CC0, and its file is named `makehuman_system_assets_cc0.zip` | `near/skin.py`: laid out anew at 2048 px, less red, with its small forms read off it into the second picture, and shade, dust and age spots added |
| nothing in `public/` yet: skins for the people still to come (`near/people/`) | `skins/{young,middleage,old}_{caucasian,african}_{female,male}` and `skins/young_asian_{female,male}` of the same MakeHuman system assets | the same page | the same CC0 pack | `near/skin.py`: two or more laid over one another in the shares a `person.json` gives, then as for the old man, less the marks of age |

SHA-256 of the raw files, as they were downloaded:

| Raw file | SHA-256 |
|---|---|
| makehuman_system_assets_cc0.zip | b542127a8e25547c7c29c19f2d1d2adb9a664c80396ecd694095dbc8028a0107 |
| old_lightskinned_male_diffuse.png | dfb2310ed3e0ad024ea7a3ad321215e2e9e2994cca64043d9f3d07c6543ec847 |
| young_lightskinned_female_diffuse.png | b2a6ac8cd4f9febdb447368e29c76cd68410bb66e46d9dcfa2d5f75126eea8fc |
| young_lightskinned_male_diffuse.png | 862a26e335e958b70534cb5f0d7c47ef30ab148a56c42b3e9da969cf76f12963 |
| young_darkskinned_female_diffuse.png | 96aa4a96b247fc90d371587bb88e6ae3bfc77e83f5126f17e6bbb713aa200470 |
| young_darkskinned_male_diffuse.png | e3f0dbb634e4c68561338f0087f7a122444e84ec56df102212f1222aa12e4d50 |
| middleage_lightskinned_female_diffuse.png | bcb9c2c8ace23880bc4407602a249abbcf4608b6ba0894e423b031913012a363 |
| middleage_lightskinned_male_diffuse.png | 3f94f3f6a5cab92dedf5cce392a87332312fc435f1cb44c6e7b897daef9a5fbb |
| middleage_darkskinned_female_diffuse.png | c3c9ab972ad46fbda64cedfd1d0a626c2a8e739fd345c4c349102eaacc947699 |
| middleage_darkskinned_male_diffuse.png | ced478cfdd2b86391f0f92a4408b287ad70adb0dd0e9271ba606d0b028b47c6b |
| old_lightskinned_female_diffuse.png | 00c45246c145562b917371e92de44a1fe394bc5f4bd91418addf24b6adff5e9d |
| old_darkskinned_female_diffuse.png | 816103ffe714803ca577e39eeceaadb9e9c67595dc12ee6df0b602d9cf59d158 |
| old_darkskinned_male_diffuse.png | 4bcc74baf88f28a0ac4887f22d3cf395bbcb60810121697dafbf0bf3293d0e72 |
| young_lightskinned_female_diffuse3.png | 1d82f782b7d2da732229633bd2d14754d873fff53cdb1d088977bcf67ae19dde |
| young_lightskinned_male_diffuse3.png | f50016a5507fc687dc8df06599c8ea48de950cd185de33a71cafc1319ddab4d5 |
| base.obj | 8e761e6624b8f54536409135d1636da63b32486a90d4897f84e121d144f6fb4c |
| rig.default.json | 8b949de35c2dd70dbb5094e57a8586c3b9a9f650775a293212581a8f67be6797 |
| weights.default.json | 154b866774a8c2b055a8e86419f22a87b76c60440fdcb70bcb78345f00924e89 |

## Before taking another set

Look at "Technique" on its page. Most of ambientCG's plasters, marbles, travertines and terrazzos say "Prodedural" (so spelled): a program drew them, and nobody photographed anything. They are just as free, but they are not what a photograph is laid over a drawn wall for. "Surface Photogrammetry", "Photometric Stereo" and "Approximation" begin from a camera.