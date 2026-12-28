# What the town has from outside

Every file in the town that somebody else photographed, scanned or painted: what it is and where it is used, the address of its own page, what that page says of its use, the day it was read, and what was done to it. Everything else in the town is drawn by code or modelled in this repository.

Only what its own page calls CC0 or public domain is used. A new file gets its row here before it is committed. The raw files are not in the repository; `scripts/make-photos.py` and `interiors/scan.py` make what is, from a folder of them (`PHOTO_RAW`).

## The domus

All read on 27 Dec 2026.

| File here | What it is, and where it is used | Its page | What the page says | What was done to it |
|---|---|---|---|---|
| `public/world/village/sets/plaster/color.webp`, `relief.webp` | ambientCG Plaster 007, an old rendered wall ("Technique: Surface Photogrammetry"). The painted walls, the hearth's hood, the light well after hours, the bricks' and tiles' own grain | https://ambientcg.com/a/Plaster007 | "All assets are released under the Creative Commons CC0 license, making them free to use without attribution - even in commercial circumstances." | The 1K JPG's colour, normal (GL) and roughness; three quarters of its colour taken out, for the wall was green with moss; normal and roughness put in one picture; WebP |
| `.../sets/wood/color.webp`, `relief.webp` | ambientCG Wood 060, a dark open-pored wood ("Technique: Photometric Stereo"). Furniture, beams, doors, and after hours the floor's boards | https://ambientcg.com/a/Wood060 | The same sentence | The same, at 768 px, its colour whole |
| `.../sets/terrazzo/color.webp`, `relief.webp` | ambientCG Terrazzo 019 L, a ground floor of broken stone, 80 by 80 cm ("Technique: Approximation": the colour is the photograph, its relief is worked out from that). The floor by day | https://ambientcg.com/a/Terrazzo019L | The same sentence | The same, at 1024 px, its colour whole |
| `.../sets/marble/color.webp`, `relief.webp` | ambientCG Marble 026, a beige marble ("Technique: Photometric Stereo"). The hearth's slab, arch and brackets, the portrait's pillar, faintly the portrait | https://ambientcg.com/a/Marble026 | The same sentence | The same |
| `.../sets/garland/color.webp` | Wall painting from the west wall of Room L of the villa of P. Fannius Synistor at Boscoreale, about 50 to 40 BC, fresco, 195.6 by 271.8 cm; Metropolitan Museum of Art 03.14.4 (Rogers Fund, 1903), photograph DP141474. On the south wall beside the hearth, 2.62 by 1.92 m | https://www.metmuseum.org/art/collection/search/247008, read as its record at https://collectionapi.metmuseum.org/public/collection/v1/objects/247008 | `"isPublicDomain": true`; the service's own page, https://metmuseum.github.io/, says of that field "When 'true' indicates an artwork in the Public Domain", and that it gives "corresponding high resolution images (JPEG format) that are in the public domain" | Cut out of the museum's wooden frame, made 1856 px wide, WebP. The room's shader gives it a little more contrast and the wall's own plaster |
| `.../sets/minatia-polla/relief.webp`, `world-models/town/interiors/scans/minatia-polla.npz` | "Portræt af ung pige, Minatia Polla": a plaster cast of a Roman portrait of a girl, scanned in three dimensions; Statens Museum for Kunst, Copenhagen, KAS1227. On the pillar by the wheel | https://commons.wikimedia.org/w/index.php?curid=146293273 | "This file is made available under the Creative Commons CC0 1.0 Universal Public Domain Dedication", and of the work itself "This work is in the public domain in its country of origin" | `interiors/scan.py`: turned, scaled to 0.455 m (the file has no unit), 1,999,994 triangles cut to about 7,400, half of them on the face, and the scan's own surface laid out round its axis as a picture. The file's address and SHA-256 are in `scans/minatia-polla.json` |

The Met's own page for the painting answers a script with a bot check, so its row above quotes the museum's API. Read in a browser on the same day, that page says "Public Domain" and "Open Access data and public domain images are available for unrestricted commercial and noncommercial use without permission or fee."

ambientCG's licence page (https://ambientcg.com/license) says for all four sets: "All ambientCG assets are provided under the Creative Commons CC0 1.0 Universal License".

SHA-256 of the raw files, as they were downloaded:

| Raw file | SHA-256 |
|---|---|
| Plaster007_1K-JPG.zip | 75c7d96a8e60c4c5073767508e34e88c73677a3641e40bb8aaa0f1d6674391c0 |
| Wood060_1K-JPG.zip | d24016c47f4c385bb029cd52d616de97da1509cbc033c49b5670a549d194b136 |
| Terrazzo019L_1K-JPG.zip | d0bacf572b3b1d4e66bede84ea284f04d6d5ce9106494b0d263a1910acd21c25 |
| Marble026_1K-JPG.zip | 3fe558b15c3fd0e7d08ee98e3a265419a01a40da3fe0af5625e2f321f0a5c056 |
| DP141474.jpg | d0d6ded76ed249c19b9d60e1339fce9bede033d329e07bc8027bd8ce121b0e69 |
| KAS1227, 3D model.stl | df4f1620810be68bb0d382c55da77e58c8f5036811a17155d38eb0ff746de2cc |

## Before taking another set

Look at "Technique" on its page. Most of ambientCG's plasters, marbles, travertines and terrazzos say "Prodedural" (so spelled): a program drew them, and nobody photographed anything. They are just as free, but they are not what a photograph is laid over a drawn wall for. "Surface Photogrammetry", "Photometric Stereo" and "Approximation" begin from a camera.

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
