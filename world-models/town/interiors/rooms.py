# The rooms a visitor can walk into, as the building they are in has to know them: metres in the site's frame (+x east, +z south),
# heights over the town's ground. src/world/village/interiors/plan.js is the same plan for the walk; scripts/check-interior.mjs
# holds the two together.
#
#   room     x0, x1, z0, z1 of the inner faces of its walls; top: as high as anything of it reaches
#   door     faces: the way the building's front looks (west, east, south or north). front: the plane of its wall's outer face, on x for one
#            that looks west or east, on z for south or north. inner: the wall's inner face, where the leaves hinge. mid, w and spring: its
#            opening's middle along the front (z for west and east, x for south and north), its width, and where its arch springs (an arch's
#            crown is half its width over that)
#   windows  what of the building's own windows shows from inside: (from, to, y0, y1) in the front, from and to along it as mid is
ROOMS = {
    'smithy': {
        'room': (27.12, 36.4, 38.4, 49.6), 'top': 7.3,
        'door': {'faces': 'west', 'front': 26.6, 'inner': 27.1, 'mid': 44.0, 'w': 3.4, 'spring': 2.3},
        'windows': [(38.93, 39.73, 2.35, 3.15), (43.52, 44.48, 5.43, 6.73)],
    },
    'tavern': {
        'room': (-34.6, -27.12, 43.15, 50.75), 'top': 3.96,
        'door': {'faces': 'east', 'front': -26.6, 'inner': -27.1, 'mid': 46.95, 'w': 3.0, 'spring': 2.15},
        'windows': [],
    },
    'assay': {
        'room': (-34.1, -27.12, 67.45, 74.15), 'top': 3.96,
        'door': {'faces': 'east', 'front': -26.6, 'inner': -27.1, 'mid': 71.6167, 'w': 3.0, 'spring': 2.15},
        'windows': [],
    },
}
