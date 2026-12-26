# The rooms a visitor can walk into, as the building they are in has to know them: metres in the site's frame (+x east, +z south),
# heights over the town's ground. src/world/village/interiors/plan.js is the same plan for the walk; scripts/check-interior.mjs
# holds the two together.
#
#   room     x0, x1, z0, z1 of the inner faces of its walls; top: as high as anything of it reaches
#   door     faces: the way the building's front looks (west, east, south or north). front: the plane of its wall's outer face, on x for one
#            that looks west or east, on z for south or north. inner: the wall's inner face, where the leaves hinge. mid, w and spring: its
#            opening's middle along the front (z for west and east, x for south and north), its width, and where its arch springs (an arch's
#            crown is half its width over that)
#            square: a lintel lies over it at spring, not an arch. leaves: 'own' if the building's model hangs its doors there already, or
#            'module:function', the building's maker that gives them (hollow.py)
#   floor    how far the room's floor is over the ground outside, if it is: every other height is over that floor
#   cut      how far the room's own niches and vault reach into the building's walls: what of those looks into the room is left out so far
#   blind    a dark sheet over the front wall (from, to, y0, y1, along it from the door's middle), where a porch open to its rafters would show the room's vault
#   district the district it is in (districts/), when it is not the forecourt's: its door is cut when that district's files are built
#   loft     where a room goes on up over its walls into a roof or a spire, a register each (what is over a wall is dressed by the register):
#            [(height, half its width there), ...] from the wall's head up, square about the room's middle. top is then the wall's head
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
    'counting-house': {
        'room': (27.12, 34.4, 54.9, 61.9), 'top': 6.6,
        'door': {'faces': 'west', 'front': 26.6, 'inner': 27.1, 'mid': 58.4, 'w': 3.2, 'spring': 2.15},
        'windows': [],
    },
    'library': {
        'room': (-22.0, -10.0, 81.12, 90.6), 'top': 6.7, 'floor': 0.36,
        'door': {'faces': 'north', 'front': 80.6, 'inner': 81.1, 'mid': -16.0, 'w': 2.4, 'spring': 1.84},
        'windows': [],
    },
    'shrine': {
        'room': (12.32, 19.68, 89.62, 94.58), 'top': 5.38, 'floor': 1.7, 'cut': 0.55, 'blind': (-4.2, 4.2, 5.36, 7.4),
        'door': {'faces': 'north', 'front': 89.1, 'inner': 89.6, 'mid': 16.0, 'w': 2.2, 'spring': 3.7, 'square': True, 'leaves': 'own'},
        'windows': [],
    },
    'domus': {
        'district': 'south',
        'room': (-12.4, -4.82, 106.4, 114.6), 'top': 6.2, 'floor': 0.14,
        'door': {'faces': 'east', 'front': -4.3, 'inner': -4.8, 'mid': 110.5, 'w': 2.0, 'spring': 0.96, 'leaves': 'polish.south.houses:domus_door'},
        'windows': [(106.7, 107.5, 2.21, 3.01), (113.5, 114.3, 2.21, 3.01)],
    },
    'tenement': {
        'district': 'south',
        'room': (4.82, 12.4, 108.18, 112.37), 'top': 3.86, 'floor': 0.14,
        'door': {'faces': 'west', 'front': 4.3, 'inner': 4.8, 'mid': 110.275, 'w': 2.65, 'spring': 2.01},
        'windows': [],
    },
    'gatehouse': {
        'district': 'south',
        'room': (4.82, 10.5, 139.62, 145.4), 'top': 5.3, 'floor': 0.4,
        'door': {'faces': 'west', 'front': 4.3, 'inner': 4.8, 'mid': 141.85, 'w': 1.5, 'spring': 2.3, 'square': True, 'leaves': 'polish.south.houses:gate_house_door'},
        'windows': [],
    },
    'bakery': {
        'room': (27.12, 34.9, 71.5, 78.46), 'top': 5.6,
        'door': {'faces': 'west', 'front': 26.6, 'inner': 27.1, 'mid': 76.7333, 'w': 3.0, 'spring': 2.15},
        'windows': [],
    },
    'odeon': {
        'district': 'east',
        'room': (32.92, 37.08, 8.02, 18.08), 'top': 3.0, 'floor': 0.14,      # as high as the roof lets it at the low side: a lean-to's tiles over the high one are not the room's to take out
        'door': {'faces': 'south', 'front': 18.6, 'inner': 18.1, 'mid': 35.2, 'w': 1.6, 'spring': 2.3, 'square': True, 'leaves': 'polish.east.house:door_leaves'},
        'windows': [],
    },
    'post': {
        'district': 'south',
        'room': (-12.18, -7.02, 140.42, 145.58), 'top': 9.9, 'cut': 0.3,
        'loft': {'day': [(9.9, 2.58), (10.4, 2.58), (11.75, 0.5)], 'night': [(9.9, 2.58), (10.0, 2.58), (12.1, 1.72), (15.2, 0.74), (16.15, 0.7)]},
        'door': {'faces': 'east', 'front': -6.5, 'inner': -7.0, 'mid': 143.0, 'w': 2.6, 'spring': 1.7},
        'windows': [],
    },
    'bellhall': {
        'district': 'south',
        'room': (-12.4, -4.82, 124.53, 128.72), 'top': 3.86, 'floor': 0.4,
        'door': {'faces': 'east', 'front': -4.3, 'inner': -4.8, 'mid': 126.625, 'w': 1.5, 'spring': 2.3, 'square': True, 'leaves': 'polish.south.houses:bell_hall_door'},
        'windows': [],
    },
    'watch': {
        'district': 'south',
        'room': (3.12, 8.4, 149.35, 154.65), 'top': 5.7, 'floor': 0.14,
        'door': {'faces': 'west', 'front': 2.6, 'inner': 3.1, 'mid': 151.07, 'w': 1.4, 'spring': 2.3, 'square': True, 'leaves': 'polish.south.towers:watch_door'},
        'windows': [],
    },
    'customs': {
        'district': 'south',
        'room': (-8.4, -3.12, 149.35, 154.65), 'top': 5.7, 'floor': 0.14,
        'door': {'faces': 'east', 'front': -2.6, 'inner': -3.1, 'mid': 151.07, 'w': 1.4, 'spring': 2.3, 'square': True, 'leaves': 'polish.south.towers:customs_door'},
        'windows': [],
    },
}
