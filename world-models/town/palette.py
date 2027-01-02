# The town's materials: every key a model may use, with what each register paints it.
#
# The room's rule stands (world-models/README.md): stone-<key> is a matte surface the register
# re-tints at load, lit-<key> a self-lit one. A lit key may be unlit in one register: the line in
# the paving is bronze by day and light after hours, and it is one material.
#
#   key: (day colour, night colour, finish, day glow, night glow)
#
# finish picks how the boards shade it (stage.py) and nothing else; the site paints by key alone.
# Glow is emission strength in the boards; 0 is unlit. The same table is written out as
# town-palette.json for src/world/palette.js to take in.

TOWN = {
    # Masonry: the shell. The night tones are the room's night stone, a little lifted.
    'stone-travertine':   ('#e6dcc6', '#55546c', 'stone', 0, 0),
    'stone-marble':       ('#f1ece0', '#646380', 'stone', 0, 0),
    'stone-tufa':         ('#cdbf9f', '#454458', 'stone', 0, 0),      # wall cores, the aqueduct, the town wall
    'stone-brick':        ('#c98d63', '#4c4152', 'brick', 0, 0),      # relieving arches, the rotunda's drum bands
    'stone-granite':      ('#b9b2a8', '#4e4d66', 'stone', 0, 0),      # the portico's shafts
    'stone-lead':         ('#aeb0ac', '#484a62', 'metal', 0, 0),      # the dome's sheets
    'stone-plaster':      ('#efe5cf', '#5d5a70', 'plaster', 0, 0),
    'stone-plaster-ochre': ('#e6c486', '#686074', 'plaster', 0, 0),
    'stone-plaster-rose': ('#dfa487', '#6a5a6c', 'plaster', 0, 0),
    'stone-dado':         ('#a23c26', '#57394a', 'plaster', 0, 0),    # the red band at the foot of a Roman wall
    'stone-paving':       ('#d0c4a9', '#3d3d55', 'stone', 0, 0),
    'stone-paving-inset': ('#bcad8c', '#34344c', 'stone', 0, 0),
    'stone-basalt':       ('#8d8880', '#2f2f43', 'stone', 0, 0),      # the cardo's road stones
    'stone-earth':        ('#d6c19c', '#2b2b3c', 'earth', 0, 0),
    'stone-grass':        ('#98ad6f', '#1f2c36', 'earth', 0, 0),
    'stone-hill':         ('#a3b57c', '#20283a', 'earth', 0, 0),
    'stone-ashlar':       ('#d9cdb4', '#525068', 'stone', 0, 0),      # cut stone in courses: the block, the pediment's field, the stepped rings
    'stone-drum':         ('#cfae8c', '#4e4a60', 'stone', 0, 0),      # the rotunda's wall: brick under what is left of its stucco
    'stone-room':         ('#b79a70', '#6b5548', 'plaster', 0, 0),    # the inside of a shop, seen through its arch
    'stone-counter':      ('#c9c0b0', '#66627a', 'stone', 0, 0),      # a food counter's face: broken pieces of coloured marble
    'stone-dark':         ('#1e1712', '#0c0a13', 'flat', 0, 0),       # what is behind an opening
    # The registers' dressing.
    'stone-tile':         ('#c7603a', '#5a3c44', 'tile', 0, 0),       # day: tegula and imbrex
    'stone-slate':        ('#4a4c5e', '#2b2c45', 'slate', 0, 0),      # night: slate courses
    'stone-timber':       ('#74502f', '#3e2f33', 'wood', 0, 0),
    'stone-timber-dark':  ('#40291a', '#251c24', 'wood', 0, 0),
    'stone-infill':       ('#ece4d2', '#8d889f', 'plaster', 0, 0),    # night: the panels between the timbers
    'stone-thatch':       ('#b99a5a', '#4a4350', 'earth', 0, 0),
    # Metal, clay, cloth, growth, water.
    'stone-bronze':       ('#a07a35', '#6d5c4c', 'metal', 0, 0),
    'stone-iron':         ('#3b3b40', '#1f1f28', 'metal', 0, 0),
    'stone-gold':         ('#e0b03a', '#c79a3a', 'metal', 0, 0),
    'stone-clay':         ('#b57f5f', '#5e4048', 'tile', 0, 0),       # amphorae, pots
    'stone-rope':         ('#b59a6a', '#4b4450', 'cloth', 0, 0),
    'stone-cloth-violet': ('#7447bd', '#7a44d6', 'cloth', 0, 0),      # the site's accent: awnings, banners
    'stone-cloth-red':    ('#b03a2a', '#70283a', 'cloth', 0, 0),
    'stone-cloth-cream':  ('#f0e9d8', '#8f8aa0', 'cloth', 0, 0),
    'stone-cloth-blue':   ('#2f5f9a', '#2a3c78', 'cloth', 0, 0),
    'stone-cloth-ochre':  ('#d49a2a', '#8a6a3a', 'cloth', 0, 0),
    'stone-cloth-green':  ('#4f8a4a', '#2c5648', 'cloth', 0, 0),
    'stone-cloth-brown':  ('#7a5536', '#4a3838', 'cloth', 0, 0),
    'stone-cloth-teal':   ('#2f8c8c', '#237078', 'cloth', 0, 0),
    # What hangs on a line (polish/walls.py, washing()): undyed linen and strong dyes; the site's shader wears them a little (finish.js, hung).
    'stone-wash-cream':   ('#e8e0cd', '#8a869a', 'cloth', 0, 0),
    'stone-wash-raw':     ('#cdbb98', '#766d7a', 'cloth', 0, 0),
    'stone-wash-ochre':   ('#d8961c', '#8a6a3a', 'cloth', 0, 0),
    'stone-wash-blue':    ('#1e5294', '#2a3c78', 'cloth', 0, 0),
    'stone-wash-red':     ('#b4301f', '#70283a', 'cloth', 0, 0),
    'stone-wash-teal':    ('#1f8a88', '#237078', 'cloth', 0, 0),
    'stone-wash-violet':  ('#5630a8', '#7a44d6', 'cloth', 0, 0),
    'stone-wash-green':   ('#3c7438', '#2c5648', 'cloth', 0, 0),
    # Cards the site's shader cuts leaves, water and fire out of (src/world/village/finish.js, CUTOUT); the boards draw them whole.
    'stone-frond-cypress': ('#2e5a3a', '#12222a', 'leaf', 0, 0),
    'stone-frond-pine':   ('#3d8748', '#16302e', 'leaf', 0, 0),
    'stone-sprig-olive':  ('#8ba368', '#22323a', 'leaf', 0, 0),
    'stone-needle-pine':  ('#3d8748', '#16302e', 'leaf', 0, 0),
    'stone-needle-rosemary': ('#6f8a5c', '#22323a', 'leaf', 0, 0),
    'stone-blade-grass':  ('#8ba368', '#22323a', 'leaf', 0, 0),
    'stone-crown-far':    ('#5f7d45', '#16222a', 'leaf', 0, 0),
    'lit-spray':          ('#8fc0d8', '#63dfe8', 'water', 0, 1.6),
    'lit-splash':         ('#8fc0d8', '#63dfe8', 'water', 0, 1.6),
    'stone-sprig-box':    ('#5f8a45', '#1a2e30', 'leaf', 0, 0),
    'lit-blaze':          ('#ff7a2e', '#ff7a2e', 'flat', 9.0, 14.0),
    'lit-fall':           ('#8fc0d8', '#63dfe8', 'water', 0, 1.6),
    'stone-leaf-cypress': ('#2e5a3a', '#12222a', 'leaf', 0, 0),
    'stone-leaf-pine':    ('#3d8748', '#16302e', 'leaf', 0, 0),
    'stone-leaf-olive':   ('#8ba368', '#22323a', 'leaf', 0, 0),
    'stone-sprig-ivy':         ('#44692f', '#28493c', 'leaf', 0, 0),
    'stone-sprig-ivy-young':   ('#547736', '#335c4a', 'leaf', 0, 0),
    'stone-sprig-vine':        ('#3f6a2c', '#28493c', 'leaf', 0, 0),
    'stone-sprig-vine-young':  ('#4d7430', '#2f5847', 'leaf', 0, 0),
    'stone-sprig-laurel':      ('#41692a', '#28493c', 'leaf', 0, 0),
    'stone-sprig-laurel-young':('#769540', '#335c4a', 'leaf', 0, 0),
    'stone-sprig-acanthus':    ('#3d692c', '#2a5443', 'leaf', 0, 0),
    'stone-leaf-cabbage':      ('#6f9a4a', '#30584a', 'leaf', 0, 0),
    'stone-leaf-heart':        ('#86a552', '#3a6852', 'leaf', 0, 0),
    'stone-bract':             ('#b04fc4', '#7a52c4', 'leaf', 0, 0),
    'stone-box':          ('#3b5a2a', '#17322a', 'leaf', 0, 0),
    'stone-cap-blue':     ('#3f6468', '#33498c', 'flat', 0, 0),
    'stone-cap-red':      ('#83391f', '#7e2c3c', 'flat', 0, 0),
    'lit-cap-cyan':       ('#8fc7d8', '#7ff0ff', 'flat', 0, 6.0),
    'lit-cap-magenta':    ('#b06aa0', '#ff6ad8', 'flat', 0, 6.0),
    'lit-cap-violet':     ('#3a3344', '#c184ff', 'flat', 0, 6.0),
    'stone-leaf-dry':     ('#8f6a40', '#3a3444', 'leaf', 0, 0),      # fallen, and brown
    'stone-leaf-box':     ('#5f8a45', '#1a2e30', 'leaf', 0, 0),
    'stone-bark-olive':   ('#857d70', '#2a2028', 'wood', 0, 0),
    'stone-bark':         ('#6b4b31', '#2a2028', 'wood', 0, 0),
    'stone-bread':        ('#d9a65a', '#8a6a4a', 'cloth', 0, 0),
    'stone-fruit-red':    ('#c8402e', '#7a2c3a', 'flat', 0, 0),
    'stone-fruit-gold':   ('#e0a52e', '#8f6c36', 'flat', 0, 0),
    'stone-fruit-plum':   ('#5a3a9a', '#3f2a78', 'flat', 0, 0),
    # The cast: skin, hair, fur, feather, scale. One table for both registers' occupants.
    'stone-skin':         ('#d9a27e', '#8a6a6c', 'flat', 0, 0),
    'stone-skin-deep':    ('#8f5c3e', '#5a4048', 'flat', 0, 0),
    'stone-hair':         ('#2c221c', '#17131b', 'flat', 0, 0),
    'stone-hair-grey':    ('#9a968e', '#5a5868', 'flat', 0, 0),
    'stone-fur-tan':      ('#c48a4e', '#8a6248', 'flat', 0, 0),
    'stone-fur-brown':    ('#6e4a30', '#4c3632', 'flat', 0, 0),
    'stone-fur-grey':     ('#8d8d94', '#5c5c6e', 'flat', 0, 0),
    'stone-fur-white':    ('#efeadf', '#a5a2b8', 'flat', 0, 0),
    'stone-fur-black':    ('#26242a', '#15141c', 'flat', 0, 0),
    'stone-fur-fox':      ('#d0672a', '#9a4c2e', 'flat', 0, 0),
    'stone-fur-green':    ('#6f9a4a', '#4a7a48', 'flat', 0, 0),       # frog, lizard, dragon-kin
    'stone-scale-teal':   ('#2f8a8a', '#2a7c84', 'scale', 0, 0),      # the wyrmling and its kind
    'stone-scale-red':    ('#8a1f24', '#7a1c28', 'scale', 0, 0),      # the great dragon
    'stone-scale-gold':   ('#c79632', '#a87c30', 'scale', 0, 0),      # bellies, the hoard drake
    'stone-membrane':     ('#5a1620', '#4a1424', 'cloth', 0, 0),
    'stone-wing':         ('#6a2028', '#7a2a5e', 'cloth', 0, 0.30),
    'stone-horn':         ('#e6dcc4', '#b0a8b0', 'flat', 0, 0),
    'stone-beak':         ('#e0a030', '#b07a30', 'flat', 0, 0),
    'stone-feather':      ('#4a3220', '#2a2026', 'flat', 0, 0),
    'stone-eye':          ('#0e0c0c', '#0a0810', 'gloss', 0, 0),
    # Self-lit.
    'lit-line':           ('#a48440', '#58e2ee', 'metal', 0, 3.2),   # the commit graph: bronze inlay, then light
    'lit-node':           ('#6fae46', '#b8fbff', 'flat', 0.6, 4.0),  # where a branch ends: green, then white
    'lit-window':         ('#241a12', '#ffd29a', 'glass', 0, 5.5),
    'lit-lamp':           ('#e9e2d0', '#ffe2b0', 'glass', 0, 14.0),
    'lit-fire':           ('#ff7a2e', '#ff7a2e', 'flat', 9.0, 14.0),  # the furnace: on in both registers
    'lit-ember':          ('#ffb060', '#ffb060', 'flat', 3.0, 6.0),
    'lit-violet':         ('#3a3344', '#c184ff', 'flat', 0, 8.0),     # the rotunda's slits, the seal, the oculus
    'lit-cyan':           ('#8fc7d8', '#7ff0ff', 'flat', 0, 6.0),     # mushrooms, runes, the channel
    'lit-water':          ('#8fc0d8', '#63dfe8', 'water', 0, 1.6),
    'lit-wisp':           ('#f4efe4', '#fff6c8', 'flat', 0, 18.0),
    'lit-eye':            ('#0e0c0c', '#ffd24a', 'flat', 0, 10.0),    # creatures' eyes after hours
    'lit-seal':           ('#a48440', '#efe0ff', 'metal', 0, 9.0),    # the seal in the pediment: bronze, then lit
    'lit-beam':           ('#ffffff', '#b89cff', 'beam', 0, 0.5),     # the oculus's column, after hours only
    'lit-magenta':        ('#b06aa0', '#ff6ad8', 'flat', 0, 6.0),
    # The forecourt's trades (polish/): glazed pots and glass, basketwork, hide, painted boards, other timbers, what is sold and what a fire leaves.
    'stone-glaze-green': ('#5f6b38', '#2f5c56', 'stone', 0, 0),
    'stone-glaze-blue': ('#3f6468', '#2c4684', 'stone', 0, 0),
    'stone-glaze-honey': ('#8f5f28', '#7a5236', 'stone', 0, 0),
    'stone-glaze-red': ('#83391f', '#6a2a30', 'stone', 0, 0),
    'stone-glass': ('#a9c4b8', '#5e8290', 'glass', 0, 0),
    'stone-wicker': ('#a98450', '#5e4e4c', 'cloth', 0, 0),
    'stone-straw': ('#c9ac66', '#6c6052', 'cloth', 0, 0),
    'stone-leather': ('#6e4326', '#46302e', 'cloth', 0, 0),
    'stone-copper': ('#94573a', '#6c463e', 'metal', 0, 0),
    'stone-paint-red': ('#96301f', '#5e2a34', 'wood', 0, 0),
    'stone-paint-blue': ('#2f5a78', '#2e3e6c', 'wood', 0, 0),
    'stone-paint-green': ('#3f6a48', '#29504a', 'wood', 0, 0),
    'stone-shutter-green': ('#76876a', '#3c4a4a', 'wood', 0, 0),      # paint the sun has had for years
    'stone-shutter-blue': ('#728892', '#3e4a62', 'wood', 0, 0),
    'stone-shutter-red': ('#8c5a49', '#563c40', 'wood', 0, 0),
    'stone-shutter-ochre': ('#a58b5e', '#5c5048', 'wood', 0, 0),
    # flat paint on plaster (polish/fresco.py), and the duller half of what a dyer sells
    'stone-fresco-red': ('#93372a', '#5c2a34', 'plaster', 0, 0),
    'stone-fresco-wine': ('#5c2220', '#3e202c', 'plaster', 0, 0),
    'stone-fresco-clay': ('#b4754e', '#694a52', 'plaster', 0, 0),
    'stone-fresco-brown': ('#6f472e', '#44313a', 'plaster', 0, 0),
    'stone-fresco-black': ('#302a27', '#1f1c24', 'plaster', 0, 0),
    'stone-fresco-grey': ('#7d766f', '#4a475a', 'plaster', 0, 0),
    'stone-fresco-cream': ('#e0d4b6', '#8c8698', 'plaster', 0, 0),
    'stone-fresco-ochre': ('#c08d42', '#756355', 'plaster', 0, 0),
    'stone-fresco-gold': ('#d9b064', '#857060', 'plaster', 0, 0),
    'stone-fresco-green': ('#4f6a46', '#2f4d49', 'plaster', 0, 0),
    'stone-fresco-violet': ('#5b3d60', '#42345e', 'plaster', 0, 0),
    'stone-fresco-blue': ('#4a6b80', '#35476a', 'plaster', 0, 0),
    'stone-cloth-madder': ('#8e4a3b', '#5a333c', 'cloth', 0, 0),
    'stone-cloth-sage': ('#7d8566', '#464f52', 'cloth', 0, 0),
    'stone-cloth-slate': ('#5a6673', '#38405a', 'cloth', 0, 0),
    'stone-cloth-dun': ('#ab9472', '#5f555a', 'cloth', 0, 0),
    'stone-clay-old':    ('#93705a', '#53424a', 'tile', 0, 0),        # what has stood out in the rain: pipes, the leaves along an eave
    'stone-chamber':     ('#8a6a48', '#0c0a13', 'flat', 0, 0),        # a room behind a window that stands open by day
    'stone-paint-cream': ('#ddd0b0', '#8a8496', 'wood', 0, 0),
    'stone-paint-black': ('#2a2522', '#1b1922', 'wood', 0, 0),
    'stone-wood-worn': ('#8f6d48', '#584640', 'wood', 0, 0),
    'stone-wood-handled': ('#5f4129', '#40302f', 'flat', 0, 0),      # where a hand has been for years: dark, and smooth
    'stone-wood-red': ('#74391f', '#4c2c2c', 'wood', 0, 0),
    'stone-wood-grey': ('#827867', '#4e4c5a', 'wood', 0, 0),
    'stone-soot': ('#1c1815', '#110e13', 'flat', 0, 0),
    'stone-ash': ('#9a948a', '#5c5866', 'flat', 0, 0),
    'stone-paper': ('#d8c296', '#a3928a', 'flat', 0, 0),
    'stone-wax': ('#e6d9bc', '#c8b8a4', 'flat', 0, 0),
    'stone-petal-red': ('#c23a34', '#8a3048', 'flat', 0, 0),
    'stone-petal-poppy': ('#b4140a', '#7a2434', 'flat', 0, 0),
    'stone-petal-white': ('#eee8dc', '#a8a4bc', 'flat', 0, 0),
    'stone-petal-violet': ('#7a55b8', '#6a48b0', 'flat', 0, 0),
    'stone-petal-mauve': ('#a5859a', '#6d5a8e', 'flat', 0, 0),
    'stone-petal-lip': ('#d6c3cb', '#9486b4', 'flat', 0, 0),
    'stone-petal-gold': ('#e2ae34', '#94743c', 'flat', 0, 0),
    'stone-cheese': ('#dccb9a', '#8c7e5e', 'flat', 0, 0),
    'stone-sooty': ('#40302a', '#1d1517', 'metal', 0, 0),  # a fire bowl's copper under years of soot
    'lit-char': ('#1f1713', '#120d0c', 'flat', 0, 0),      # a burnt log: after hours its edges glow (finish.js, char)
    'stone-steel': ('#6c6f72', '#4a5162', 'metal', 0, 0),  # an anvil's face: dark, rubbed
    'stone-fish': ('#98a5ab', '#6c7a8c', 'metal', 0, 0),
    'stone-fruit-green': ('#7f9a44', '#46664c', 'flat', 0, 0),
    'stone-fruit-rose': ('#cf7a62', '#865060', 'flat', 0, 0),
    'lit-phial-cyan': ('#a3b574', '#3fdfee', 'glass', 0, 6.0),
    'lit-phial-magenta': ('#7a1b1e', '#ff5fcf', 'glass', 0, 6.0),
    'lit-phial-amber': ('#c4822a', '#ffb347', 'glass', 0, 6.0),
    'lit-phial-green': ('#988a2c', '#5ff08a', 'glass', 0, 6.0),
    'lit-phial-violet': ('#8f4a2a', '#a878ff', 'glass', 0, 6.0),
    'stone-hay': ('#c2a868', '#8c7a5c', 'hay', 0, 0),             # the west's thatch and hay, sand and dug earth (src/world/village/paint.js has the same three)
    'stone-sand': ('#c6a368', '#625968', 'grit', 0, 0),
    'stone-soil': ('#59442f', '#2a2630', 'grit', 0, 0),
    # Clays of other kilns, papyrus brown with age, a cheese's rind.
    'stone-clay-red': ('#ad6c4d', '#5c3e44', 'tile', 0, 0),
    'stone-clay-buff': ('#be9b7a', '#665759', 'tile', 0, 0),
    'stone-clay-ochre': ('#bf9565', '#6a564e', 'tile', 0, 0),
    'stone-clay-rose': ('#bf9079', '#6c525a', 'tile', 0, 0),
    'stone-clay-pale': ('#d2b69c', '#787080', 'tile', 0, 0),
    'stone-paper-old': ('#a98654', '#7a665c', 'flat', 0, 0),
    'stone-melon': ('#6f8a1e', '#3f6420', 'flat', 0, 0),
    'stone-rind': ('#a8804a', '#6b5238', 'flat', 0, 0),
    'stone-bronze-old': ('#5f5434', '#4e4a42', 'metal', 0, 0),
    'stone-ham': ('#7a5638', '#584238', 'flat', 0, 0),
    'stone-meat': ('#6a2a1c', '#4a2430', 'flat', 0, 0),
}


def hex_rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def lin(c):
    return tuple(((v / 12.92) if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c)


def colour(key, register):
    day, night = TOWN[key][:2]
    return lin(hex_rgb(night if register == 'night' else day))


def write_json(path):
    import json
    out = {k: {'day': v[0], 'night': v[1], 'finish': v[2], 'glow': {'day': v[3], 'night': v[4]}} for k, v in TOWN.items()}
    with open(path, 'w') as f:
        json.dump(out, f, indent=1)
