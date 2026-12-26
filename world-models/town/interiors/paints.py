# The paints an inside's pieces are named by, in the order the site has them (src/world/village/interiors/paints.js, which says what each looks
# like; scripts/check-interior.mjs holds the two together), and how much light each gives back while the room is baked.
PAINTS = {
    'brick': (0.36, 0.17, 0.10), 'plaster': (0.62, 0.52, 0.38), 'flag': (0.26, 0.23, 0.20), 'stone': (0.46, 0.42, 0.35), 'oak': (0.27, 0.16, 0.08), 'oakdark': (0.13, 0.08, 0.05),
    'iron': (0.09, 0.09, 0.10), 'ironworn': (0.25, 0.24, 0.24), 'bronze': (0.45, 0.28, 0.10), 'clay': (0.42, 0.20, 0.11), 'coal': (0.02, 0.02, 0.02), 'ash': (0.38, 0.35, 0.32),
    'leather': (0.20, 0.10, 0.05), 'cloth': (0.45, 0.12, 0.08), 'rope': (0.42, 0.33, 0.20), 'straw': (0.55, 0.42, 0.18), 'wax': (0.62, 0.45, 0.20), 'marble': (0.66, 0.62, 0.56),
    'ember': (0.30, 0.08, 0.03), 'hot': (0.50, 0.20, 0.05), 'flame': (0.5, 0.3, 0.1), 'glass': (0.30, 0.40, 0.40), 'water': (0.03, 0.05, 0.06), 'scale': (0.35, 0.10, 0.06),
    'horn': (0.55, 0.48, 0.36), 'eye': (0.5, 0.4, 0.1), 'copper': (0.50, 0.24, 0.12), 'soot': (0.05, 0.045, 0.04), 'limewash': (0.66, 0.60, 0.50), 'lead': (0.25, 0.26, 0.28),
    'parch': (0.66, 0.56, 0.38), 'crystal': (0.40, 0.50, 0.55), 'boards': (0.16, 0.10, 0.06), 'membrane': (0.35, 0.10, 0.06),
    'mosaic': (0.45, 0.40, 0.33), 'fresco': (0.40, 0.20, 0.14), 'card': (0.55, 0.45, 0.33), 'back': (0.20, 0.08, 0.07), 'lacquer': (0.18, 0.07, 0.05), 'felt': (0.10, 0.20, 0.12),
    'glaze': (0.20, 0.30, 0.28), 'gem': (0.35, 0.30, 0.35), 'shade': (0.25, 0.40, 0.25),
    'gold': (0.55, 0.38, 0.12), 'paper': (0.62, 0.52, 0.36), 'sky': (0.5, 0.5, 0.5), 'feather': (0.34, 0.26, 0.19), 'hide': (0.22, 0.24, 0.12), 'touch': (0.04, 0.045, 0.05), 'phial': (0.20, 0.20, 0.22), 'wine': (0.20, 0.008, 0.016), 'streak': (0.74, 0.41, 0.07),
    'sectile': (0.34, 0.27, 0.22), 'pavon': (0.60, 0.55, 0.50), 'giallo': (0.52, 0.33, 0.12), 'porphyry': (0.16, 0.05, 0.05), 'verde': (0.08, 0.16, 0.11), 'azure': (0.05, 0.10, 0.22), 'rubro': (0.34, 0.08, 0.05), 'gilt': (0.55, 0.36, 0.12),
    'cubes': (0.42, 0.39, 0.34), 'walnut': (0.25, 0.14, 0.07), 'walnutdark': (0.12, 0.07, 0.045), 'statuary': (0.60, 0.54, 0.45), 'imago': (0.62, 0.52, 0.36), 'deal': (0.30, 0.19, 0.10),
    'libraryfloor': (0.38, 0.30, 0.25), 'librarystack': (0.34, 0.25, 0.15), 'librarylid': (0.24, 0.07, 0.05), 'libraryroll': (0.66, 0.56, 0.38), 'librarybook': (0.16, 0.08, 0.05), 'librarygiallo': (0.52, 0.33, 0.12), 'librarywall': (0.58, 0.51, 0.44), 'libraryband': (0.14, 0.02, 0.015), 'libraryniche': (0.05, 0.10, 0.06),
    'domus-garden': (0.34, 0.40, 0.30), 'domus-floor': (0.32, 0.17, 0.12), 'domus-rug': (0.34, 0.20, 0.16), 'domus-day': (0.40, 0.36, 0.28), 'domus-green': (0.09, 0.20, 0.10), 'domus-red': (0.45, 0.06, 0.04), 'domus-cream': (0.68, 0.60, 0.46), 'domus-blue': (0.10, 0.20, 0.36), 'domus-coat': (0.24, 0.13, 0.07), 'domus-crust': (0.42, 0.24, 0.10), 'domus-foil': (0.30, 0.40, 0.50), 'domus-puff': (0.62, 0.32, 0.08), 'domus-sky': (0.5, 0.5, 0.5), 'domus-wool': (0.64, 0.58, 0.46), 'domus-moss': (0.14, 0.22, 0.10), 'domus-jar': (0.35, 0.30, 0.25), 'domus-glass': (0.30, 0.30, 0.30), 'domus-lantern': (0.30, 0.45, 0.30), 'domus-copper': (0.42, 0.18, 0.08),
    'tenementwall': (0.60, 0.54, 0.40), 'tenementfloor': (0.42, 0.25, 0.14), 'tenementsky': (0.5, 0.5, 0.5), 'tenementfir': (0.08, 0.16, 0.08), 'tenementplume': (0.28, 0.31, 0.36), 'tenementgreen': (0.05, 0.13, 0.08), 'tenementred': (0.36, 0.05, 0.03), 'tenementenamel': (0.70, 0.64, 0.50), 'tenementblue': (0.05, 0.12, 0.30), 'tenementamber': (0.50, 0.25, 0.05), 'tenementbrass': (0.48, 0.32, 0.12), 'tenementpear': (0.40, 0.22, 0.09), 'tenementmahogany': (0.17, 0.06, 0.03), 'tenementebony': (0.06, 0.04, 0.03), 'tenementcrumple': (0.62, 0.54, 0.40),
}
IDS = {name: i for i, name in enumerate(PAINTS)}
ALBEDO = list(PAINTS.values())
