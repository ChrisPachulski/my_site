# The heads of the town's people, met at a metre: heads.human() with the thirds of a real face, lids over larger eyes, a nose with
# wings and a bridge, lips, ears with a rim, a jaw; hair in locks shaded round; and the neck, from the collar bones to the jaw.
#
# What is finer than a triangle is the shader's (src/world/village/figures.js, face()): the brows hair by hair, lashes, the lips' edge,
# stubble, blush, pores, the lines years leave. It is told where they go by card(), written beside the figure's bones, and draws them by
# the same curves as these: brow_y(), LID, lips(). What is changed here has to be changed there.
#
# Each head is about its own neck joint: the crown 0.2 up, the chin 0.026 down, the face toward +z.
import math

import bpy  # noqa: F401
import numpy as np

import heads
import people as P_
import sculpt
import tkit
from sculpt import F32, Field, along, blend, both, carve, curve, ell, mould, noise, path, slab, within

EY, EZ, BALL = 0.0880, 0.0690, 0.0152                                 # an eye's height, how far forward its middle is, its ball: wider than life, so that it fills the corners of the slit
LID = (0.0146, 0.0046, 0.0037)                                        # the opening: half its width, its height over the middle and under it
MY = 0.0212                                                           # where the lips meet


# A face modelled for itself (modelled()), by the name its person gives as form: how broad the jaw is at its corners and the cheeks' bones, in metres from the
# middle; the chin [how broad, how far down]; the mouth's width and the fullness of its upper and its lower lip, of lips(); how far the skin over the eye
# hangs on the lid; how deep the eye lies; the nose [its bridge's breadth, a hump, its end's height, its wings]; and how far the cheek has fallen in.
# The mouth's three and the lid are the shader's too (card(), figures.js, fgFace()).
# ridge: how much the brow stands out; full: how round the cheeks and what is under the chin are; skull: how much larger the head is over the eyes than a grown one's.
FORMS = {
    'youth': dict(jaw=0.0425, cheek=0.0560, chin=(0.0135, 0.0030), mouth=(1.04, 1.12, 1.16), hood=0.15, deep=1.0, nose=(0.92, 0.25, 0.0004, 1.00), fallen=0.12, ridge=0.62),
    'lean': dict(jaw=0.0398, cheek=0.0572, chin=(0.0120, 0.0062), mouth=(0.97, 0.80, 0.92), hood=0.30, deep=1.30, nose=(0.88, 0.80, -0.0012, 0.95), fallen=0.62, ridge=0.95),
    'grown': dict(jaw=0.0445, cheek=0.0566, chin=(0.0145, 0.0018), mouth=(1.02, 0.94, 1.02), hood=0.35, deep=1.10, nose=(1.00, 0.35, -0.0006, 1.04), fallen=0.30, ridge=0.85),
    'heavy': dict(jaw=0.0515, cheek=0.0592, chin=(0.0165, -0.0012), mouth=(1.05, 1.02, 1.12), hood=0.50, deep=0.90, nose=(1.16, 0.10, 0.0002, 1.20), fallen=0.0, ridge=0.80, full=1.0),
    'elder': dict(jaw=0.0440, cheek=0.0575, chin=(0.0140, 0.0025), mouth=(1.04, 0.58, 0.70), hood=0.95, deep=1.45, nose=(1.04, 1.0, -0.0030, 1.10), fallen=1.0),
    'stout': dict(jaw=0.0490, cheek=0.0592, chin=(0.0150, 0.0000), mouth=(1.00, 0.70, 0.86), hood=0.80, deep=1.05, nose=(1.14, 0.30, -0.0020, 1.22), fallen=0.22, ridge=0.90, full=0.75),
    'woman': dict(jaw=0.0375, cheek=0.0555, chin=(0.0095, 0.0000), mouth=(0.94, 1.22, 1.28), hood=0.05, deep=0.75, nose=(0.80, 0.0, 0.0022, 0.90), fallen=0.05),
    'maid': dict(jaw=0.0355, cheek=0.0540, chin=(0.0088, 0.0014), mouth=(0.90, 1.28, 1.22), hood=0.0, deep=0.70, nose=(0.76, 0.0, 0.0032, 0.85), fallen=0.0, full=0.25),
    'matron': dict(jaw=0.0448, cheek=0.0588, chin=(0.0118, -0.0012), mouth=(0.96, 1.08, 1.20), hood=0.20, deep=0.75, nose=(0.92, 0.0, 0.0010, 1.02), fallen=0.0, full=0.95),
    'crone': dict(jaw=0.0402, cheek=0.0572, chin=(0.0112, 0.0030), mouth=(0.95, 0.58, 0.70), hood=0.90, deep=1.25, nose=(0.95, 0.60, -0.0030, 1.02), fallen=0.92),
    'child': dict(jaw=0.0372, cheek=0.0535, chin=(0.0092, -0.0070), mouth=(0.80, 1.16, 1.18), hood=0.0, deep=0.40, nose=(0.78, 0.0, 0.0050, 0.80), fallen=0.0, ridge=0.25, full=1.15, skull=1.05),
}


def form_of(x):
    """The form of whoever has none of their own named: by their years, by whether they are a woman or a child (as brow and child say it), and by their jaw."""
    if x.get('form'):
        return x['form']
    years, jaw, wide = x.get('years', 30), x.get('jaw', 1.0), x.get('wide', 1.0)
    if x.get('child'):
        return 'child'
    if x.get('brow', 1.0) < 0.7:
        return 'crone' if years >= 50 else 'maid' if years < 25 else 'matron' if jaw >= 0.86 and x.get('nose', 1.0) < 0.80 else 'woman'
    if years >= 50:
        return 'stout' if jaw >= 1.05 or wide >= 1.03 else 'elder' if years >= 60 else ('stout', 'elder')[seed_of(x) % 2]
    if jaw >= 1.05 or wide >= 1.05:
        return 'heavy'
    return 'youth' if years < 28 else ('lean', 'grown')[seed_of(x) % 2]


def seed_of(extra):
    return tkit.h(repr(sorted((k, str(v)) for k, v in extra.items() if k not in ('look', 'form', 'loose'))), 99991)


def own(seed, k, a=-1.0, b=1.0):
    """A number of a person's own."""
    return a + (b - a) * ((seed * 0.6180339 + k * 0.3719) * 7.13 % 1.0)


def lips(x, wide, smile, mouth=(1.0, 1.0, 1.0)):
    """The upper lip's edge, the line between and the lower lip's edge at x metres from the middle."""
    w = 0.0252 * wide * mouth[0]
    u = np.clip(np.abs(x) / w, 0, 1)
    line = MY + 0.0052 * smile * u ** 2 - 0.0006 * np.cos(u * 9.0) * (1 - u)
    up = line + (0.0076 * mouth[1] * (1 - u ** 1.7)) * (1 - 0.16 * np.exp(-(x / 0.0026) ** 2))
    low = line - 0.0094 * mouth[2] * (1 - u ** 2.4)
    return up, line, low


def opening(P, ew, tall, tilt=0.0014):
    """How far a spot is outside the slit of the eye, seen from before it."""
    w, up, low = LID
    u = (np.abs(P[:, 0]) - ew) / w
    y = P[:, 1] - EY - tilt * u
    k = np.clip(1 - np.abs(u) ** 2.3, 0, 1)
    return np.maximum(np.maximum(y - up * tall * k, -low * k - y), (np.abs(u) - 1.0) * w * 0.8) * 0.85


def slit_of(x):
    """How wide open a person's eyes are, of LID."""
    old = max(0.0, min(1.0, (x['years'] - 38) / 30))
    return (1.36 if x['child'] else 1.12 if x['brow'] < 0.7 else 1.0) * (1 - 0.16 * old) * own(seed_of(x), 4, 0.80, 1.02)


def ear():
    """The left one: a plate, the rim that rolls round it, the fold inside that, the hollow, the flap before it and the lobe."""
    rim = [(0.0760, 0.0850, 0.0066), (0.0780, 0.0985, 0.0078), (0.0818, 0.1070, 0.0010), (0.0862, 0.1078, -0.0090), (0.0890, 0.0990, -0.0170), (0.0884, 0.0840, -0.0178), (0.0842, 0.0690, -0.0110), (0.0795, 0.0595, -0.0010)]
    fold = [(0.0822, 0.0990, -0.0005), (0.0852, 0.0950, -0.0080), (0.0850, 0.0835, -0.0108), (0.0822, 0.0725, -0.0060)]
    plate = blend(0.006, ell((0.0812, 0.0848, -0.0055), (0.0040, 0.0215, 0.0120), (4, -28, -4)), ell((0.0755, 0.0820, -0.0060), (0.0090, 0.0185, 0.0110)))
    f = blend(0.0035, plate, path(curve(rim, 4), along([0.0028, 0.0034, 0.0036, 0.0034, 0.0030, 0.0028, 0.0034, 0.0044], 29)))
    f = blend(0.0030, f, path(curve(fold, 4), along([0.0020, 0.0024, 0.0024, 0.0018], 13)))
    f = carve(f, ell((0.0862, 0.0835, 0.0002), (0.0080, 0.0096, 0.0064), (0, -26, 0)), 0.003)
    f = blend(0.004, f, ell((0.0790, 0.0800, 0.0082), (0.0042, 0.0062, 0.0034)))
    return blend(0.004, f, ell((0.0805, 0.0605, 0.0010), (0.0040, 0.0074, 0.0062)))


def modelled(m, s, w, n, brow, smile, old, soft):
    """A skull with a face laid over it: (the solid before the eyes are cut, how far the chin comes down). Narrower at the jaw than at the cheeks and there than at
    the temples, the eyes under a brow, the lids as forms of their own, a mouth with corners."""
    ew = 0.0328 * w
    jaw, cheek, (chin, long), fallen, deep = m['jaw'] * w * own(s, 21, 0.97, 1.03), m['cheek'] * w * own(s, 22, 0.985, 1.015), m['chin'], m['fallen'], m['deep']      # no two of a form alike either
    long += own(s, 23, -0.0022, 0.0022)
    bridge, hump, end, wing = m['nose']
    hump, wing, end = hump * own(s, 24, 0.6, 1.2), wing * own(s, 25, 0.94, 1.07), end + own(s, 26, -0.0010, 0.0010)
    full, up_ = m.get('full', 0.0), m.get('skull', 1.0)
    f = blend(0.030, ell((0, 0.119 + 0.030 * (up_ - 1), -0.016), (0.0750 * up_, 0.0835 * up_, 0.0965 * up_)), ell((0, 0.074, 0.022), (0.0560 * w, 0.0700, 0.0620)))
    if up_ > 1:                                                         # a child's brow is round and stands over its face
        f = blend(0.020, f, ell((0, 0.124, 0.042), (0.0530, 0.0400, 0.0440)))
    # the jaw: up from the chin to its corner, and from there to before the ear
    f = blend(0.022, f, both(path([(cheek + 0.0020, 0.0740, -0.0020), (jaw + 0.0055, 0.0330, 0.0030), (jaw, 0.0130, 0.0110), (jaw * 0.66, -0.0040 - long * 0.7, 0.0440), (chin * 0.9, -0.0095 - long, 0.0715)], [0.0100, 0.0110, 0.0115, 0.0112, 0.0112])), ell((0, 0.0130, 0.0300), (jaw * 0.90, 0.0200, 0.0440)))
    f = blend(0.018, f, ell((0, 0.0270, 0.0640), (0.0290, 0.0290, 0.0262)))                                                 # over the teeth
    f = blend(0.012, f, ell((0, -0.0070 - long, 0.0800), (chin, 0.0112, 0.0120)))
    f = blend(0.014, f, both(path([(cheek - 0.0160, 0.0665, 0.0640), (cheek - 0.0010, 0.0725, 0.0440), (cheek + 0.0085, 0.0790, 0.0120)], [0.0125, 0.0105, 0.0070])))      # the cheek's bone
    f = blend(0.022, f, both(ell((0.0365 * w, 0.0470 + 0.0070 * smile, 0.0580 + 0.0020 * smile), (0.0175 - 0.0040 * fallen + 0.0040 * full, 0.0190 + 0.0030 * full, 0.0180 - 0.0055 * fallen + 0.0036 * full))))
    if full > 0.5 and not soft:                                         # and a second chin
        f = blend(0.014, f, ell((0, -0.0150 - long, 0.0480), (0.0330, 0.0120 * full, 0.0260)))
    f = carve(f, both(ell((0.0840 * w, 0.1130, 0.0440), (0.0130 + 0.0020 * fallen, 0.0230, 0.0270))), 0.022)
    if fallen > 0.3:
        f = carve(f, both(ell((0.0640 * w, 0.0400, 0.0540), (0.0135 * fallen, 0.0215, 0.0215))), 0.020)
    # the brow's bone over the socket, and the socket: deepest beside the nose
    b = brow * (0.62 if soft else 1.0) * m.get('ridge', 1.0)
    f = blend(0.022, f, ell((0, 0.1030, 0.0800), (0.0200, 0.0190, 0.0125)))                                                     # between the brows it is round: it was a wedge, and shone as one
    f = blend(0.016, f, both(path(curve([(0.0060, 0.1045, 0.0870), (0.0200, 0.1080, 0.0905), (0.0390 * w, 0.1075, 0.0820), (0.0530 * w, 0.0990, 0.0620)], 4), along([0.0050 * b, 0.0084 * b, 0.0094 * b, 0.0066], 13))))
    f = carve(f, both(ell((ew + 0.0005, EY + 0.0005, 0.1010), (0.0215, 0.0142, 0.0165 + 0.0032 * deep), (0, 17, 0))), 0.0095)
    f = carve(f, both(ell((0.0158, EY + 0.0040, 0.0980), (0.0052, 0.0085, 0.0085 + 0.0030 * deep))), 0.0070)
    # the nose
    tip = 0.1100 + 0.0065 * n
    y1, y2 = 0.0533 + end, 0.0500 + 0.5 * end
    f = blend(0.009, f, path([(0, 0.0980, 0.0795), (0, 0.0760, 0.0865), (0, 0.0560, 0.0915)], [0.0085 * bridge, 0.0115 * bridge, 0.0145 * wing]))
    f = blend(0.006, f, path(curve([(0, 0.1010, 0.0880), (0, 0.0860, 0.0935 + 0.0012 * n + 0.0028 * hump), (0, 0.0700, 0.1015 + 0.0032 * n + 0.0010 * hump), (0, y1 + 0.0030, tip - 0.0015)], 3), along([0.0070 * bridge, 0.0058 * bridge, 0.0060 * bridge, 0.0070], 10)))
    f = blend(0.0075, f, ell((0, y1, tip - 0.0004), (0.0088, 0.0074, 0.0078)))                                               # one round end
    f = blend(0.0050, f, both(ell((0.0128 * wing, y2, 0.0985 + 0.0020 * n), ((0.0056 + 0.0010 * n) * wing, 0.0072, 0.0098), (0, 18, 0))))
    f = blend(0.0050, f, path([(0, y1 - 0.0050, tip - 0.0030), (0, 0.0425, 0.0975)], [0.0030, 0.0032]))                         # the wall between the nostrils
    f = carve(f, both(ell((0.0070 * wing, 0.0432 + 0.5 * end, 0.1035 + 0.0026 * n), (0.0034 * wing, 0.0036, 0.0066), (-12, -14, 0))), 0.0018)
    f = carve(f, both(path(curve([(0.0148 * wing, 0.0595 + end, 0.0985), (0.0200 * wing, 0.0525 + 0.5 * end, 0.0930), (0.0186 * wing, 0.0440 + 0.5 * end, 0.0915)], 4), 0.0010)), 0.0044)
    # the mouth: two lips that roll out from the line between them, its corners set in, the two ridges from the nose
    mw = 0.0252 * w * m['mouth'][0]
    x = np.array([0.97, 0.70, 0.40, 0.17, 0.0]) * mw
    up, line, low = lips(x, w, smile, m['mouth'])
    z = np.array([0.0790, 0.0884, 0.0942, 0.0972, 0.0970])
    f = blend(0.0080, f, both(path([(0.0058, 0.0400, 0.0935), (0.0052, up[3] + 0.0010, 0.0955)], [0.0016, 0.0022])))
    f = blend(0.0060, f, ell((0, up[4] + 0.0035, 0.0935), (0.0050, 0.0050, 0.0030)))                                        # or between them and the lip there was a pit
    f = blend(0.0052, f, both(path(curve(list(zip(x, line + (up - line) * 0.44, z)), 4), along([v * m['mouth'][1] ** 0.7 for v in (0.0012, 0.0030, 0.0040, 0.0043, 0.0036)], 17))))
    f = blend(0.0036, f, both(path(curve(list(zip(x, line + (low - line) * 0.46, z - 0.0010)), 4), along([v * m['mouth'][2] ** 0.7 for v in (0.0012, 0.0034, 0.0050, 0.0056, 0.0056)], 17))))
    f = carve(f, both(path(curve(list(zip([1.04 * mw, *x[1:]], line, z + np.array([0.0018, 0.0034, 0.0042, 0.0046, 0.0046]))), 4), along([0.0014, 0.0013, 0.0013, 0.0012, 0.0012], 17))), 0.0022)
    f = carve(f, both(ell((1.07 * mw, line[0] - 0.0004, 0.0825), (0.0028, 0.0042, 0.0050))), 0.0050)
    f = carve(f, both(path(curve([(0.0135, low[4] - 0.0045, 0.0900), (0, low[4] - 0.0062, 0.0935)], 4), 0.0022)), 0.0080)
    # from the wing of the nose round the mouth: a soft step on the young, a fold on the old, with the cheek hanging over it
    f = carve(f, both(path(curve([(0.0205, 0.0535, 0.0905), (0.0300, 0.0390, 0.0835), (0.0330, 0.0190, 0.0745)], 4), 0.0008 + 0.0014 * old)), 0.0050 + 0.0045 * old)
    if old > 0:
        f = blend(0.008, f, both(path(curve([(0.0285, 0.0520, 0.0810), (0.0370, 0.0385, 0.0745), (0.0390, 0.0200, 0.0655)], 4), 0.0062 * old)))
        f = blend(0.006, f, both(path(curve([(ew - 0.0110, EY - 0.0130, 0.0830), (ew + 0.0020, EY - 0.0172, 0.0828), (ew + 0.0145, EY - 0.0130, 0.0750)], 4), 0.0036 * old)))
        f = blend(0.010, f, both(ell((jaw * 0.86, -0.0030, 0.0400), (0.0082, 0.0100 * old, 0.0140))))
    # the lids: the ball under them, and over the upper one the skin that folds down from the brow
    f = blend(0.0036, f, both(ell((ew, EY, EZ), BALL + 0.0019)))
    h = m['hood']
    f = blend(0.0034, f, both(path(curve([(ew - 0.0150, EY + 0.0088, 0.0800), (ew - 0.0050, EY + 0.0138 - 0.0022 * h, 0.0845), (ew + 0.0070, EY + 0.0132 - 0.0034 * h, 0.0820), (ew + 0.0185, EY + 0.0062 - 0.0050 * h, 0.0690)], 4), along([0.0026, 0.0036 + 0.0008 * h, 0.0038 + 0.0012 * h, 0.0028], 13))))
    return f, long


def human(skin='a', hair='black', cut='crop', beard=None, years=30, iris='brown', wide=1.0, jaw=1.0, nose=1.0, brow=1.0, look=(0, 0), smile=0.45, child=False, form=None, loose=False):
    extra = dict(skin=skin, hair=hair, cut=cut, beard=beard, years=years, iris=iris, wide=wide, jaw=jaw, nose=nose, brow=brow, smile=smile, child=child)
    s = seed_of(extra)
    form = form_of(dict(extra, form=form))
    old = max(0.0, min(1.0, (years - 38) / 30))
    soft = 1.0 if child or brow < 0.7 else 0.0                          # a woman's or a child's: rounder, nothing juts
    w, n = wide, nose
    ew = 0.0328 * w
    long = own(s, 5, -0.0045, 0.0050) * (0.5 if soft else 1.0)          # a chin that comes further down, or less far
    full = own(s, 1, -0.4, 1.0) * (1 - 0.8 * old)                       # how much there is over the bone
    f = blend(0.030, ell((0, 0.119, -0.016), (0.0755, 0.0835, 0.0965)), ell((0, 0.070, 0.024), (0.0590 * w, 0.0740, 0.0630)))
    f = blend(0.030, f, both(path([(0.0600 * w, 0.0700, -0.0040), (0.0535 * w * jaw, 0.0200, 0.0080), (0.0335 * w * jaw, -0.0040 - long * 0.6, 0.0480), (0.0130 * jaw, -0.0110 - long, 0.0730)], [0.0125, 0.0125, 0.0120, 0.0120])), ell((0, 0.0120, 0.0300), (0.0430 * w * jaw, 0.0200, 0.0460)))
    f = blend(0.020, f, ell((0, 0.0250, 0.0640), (0.0315, 0.0300, 0.0265)))                                                   # over the teeth
    f = blend(0.014, f, ell((0, -0.0060 - long, 0.0790 + own(s, 6, -0.002, 0.004) * (1 - soft)), ((0.0145 if not soft else 0.0120) * jaw, 0.0120, 0.0125)))                # the chin
    f = blend(0.018, f, both(path([(0.0420 * w, 0.0680, 0.0640), (0.0585 * w, 0.0735, 0.0430), (0.0690 * w, 0.0800, 0.0120)], [0.0120 + 0.0015 * soft, 0.0100, 0.0070])))      # the cheek's bone
    f = blend(0.026, f, both(ell((0.0400 * w, 0.0460 + 0.0070 * smile, 0.0565 + 0.0015 * smile), (0.0165 + 0.0038 * full, 0.0195, 0.0160 + 0.0040 * full))))     # and what covers it, pushed up by a smile
    f = carve(f, both(ell((0.0835 * w, 0.1130, 0.0430), (0.0130, 0.0230, 0.0270))), 0.022)
    # the brow, higher at one side than the other by a hair; the sockets under it
    b = brow * (0.62 if soft else own(s, 9, 0.80, 1.20))
    f = blend(0.013, f, both(path(curve([(0.0040, 0.1040, 0.0890), (0.0220, 0.1085, 0.0900), (0.0400 * w, 0.1075, 0.0800), (0.0530 * w, 0.1000, 0.0620)], 4), along([0.0070 * b, 0.0092 * b, 0.0088 * b, 0.0060], 13))))
    f = carve(f, both(ell((ew + 0.0010, EY - 0.0010, 0.1000), (0.0200, 0.0125, 0.0165), (0, 17, 0))), 0.015)
    # the nose: the pyramid it stands on, its bridge, a hump on some, the tip, the wings, the nostrils and the crease round them
    lean, hump = 0.0010 * own(s, 2), max(0.0, own(s, 3)) * (0.0 if soft else 1.0)
    broad = own(s, 11, 0.90, 1.20) * (0.94 if soft else 1.0)
    tip, droop = 0.1100 + 0.0065 * n, own(s, 10, -0.0022, 0.0016) * (0.3 if soft else 1.0) - 0.0016 * old
    f = blend(0.010, f, path([(0, 0.0990, 0.0800), (0, 0.0760, 0.0870), (0, 0.0545, 0.0925)], [0.0095, 0.0118, 0.0150]))
    f = blend(0.006, f, path([(0, 0.1000, 0.0880), (lean, 0.0850, 0.0940 + 0.0012 * n + 0.0016 * hump), (lean, 0.0700, 0.1015 + 0.0032 * n + 0.0006 * hump), (0, 0.0560, tip - 0.0015)], [0.0072, 0.0062, 0.0064, 0.0072]))
    f = blend(0.005, f, both(ell((0.0032, 0.0533 + droop, tip), (0.0066, 0.0070, 0.0074))))
    f = blend(0.0045, f, both(ell((0.0130 * broad, 0.0500, 0.0988 + 0.0020 * n), ((0.0058 + 0.0010 * n) * broad, 0.0074, 0.0100), (0, 18, 0))))
    f = carve(f, both(ell((0.0072 * broad, 0.0432, 0.1040 + 0.0026 * n), (0.0032 * broad, 0.0034, 0.0066), (-12, -14, 0))), 0.0022)
    f = carve(f, both(path(curve([(0.0150, 0.0590, 0.0985), (0.0200, 0.0520, 0.0935), (0.0188, 0.0445, 0.0920)], 4), 0.0010)), 0.0034)
    f = carve(f, path([(0, 0.0420, 0.1010), (0, 0.0335, 0.1005)], 0.0020), 0.0050)
    # the mouth
    x = np.array([0.0246 * w, 0.0175, 0.0100, 0.0042, 0.0])
    up, line, low = lips(x, w, smile)
    ripe = own(s, 12, 0.92, 1.32) * (1 - 0.18 * old)                    # how full they are
    z = np.array([0.0800, 0.0880, 0.0940, 0.0972, 0.0972])
    f = blend(0.0050, f, both(path(curve(list(zip(x, line + (up - line) * 0.42, z)), 4), along([v * ripe for v in (0.0014, 0.0032, 0.0040, 0.0042, 0.0036)], 17))))
    f = blend(0.0050, f, both(path(curve(list(zip(x, line + (low - line) * 0.44, z - 0.0012)), 4), along([v * ripe for v in (0.0014, 0.0036, 0.0050, 0.0054, 0.0054)], 17))))
    f = carve(f, both(path(curve(list(zip([0.0262 * w, *x[1:]], line, z + np.array([0.0022, 0.0034, 0.0042, 0.0046, 0.0046]))), 4), along([0.0010, 0.0013, 0.0013, 0.0012, 0.0012], 17))), 0.0022)
    f = carve(f, both(path(curve([(0.0135, MY - 0.0150, 0.0905), (0, MY - 0.0170, 0.0940)], 4), 0.0022)), 0.0080)
    crease = 0.35 + 0.65 * old
    f = carve(f, both(path(curve([(0.0205, 0.0525, 0.0915), (0.0295, 0.0380, 0.0840), (0.0325, 0.0200, 0.0745)], 4), 0.0006 + 0.0016 * old)), 0.0040 + 0.005 * crease)
    if old > 0:                                                       # hollow cheeks and temples, a bag under each eye, the jaw's edge slack
        f = carve(f, both(ell((0.0690 * w, 0.0400, 0.0480), (0.0080 + 0.0030 * old, 0.0210, 0.0230))), 0.026)
        f = blend(0.006, f, both(path(curve([(ew - 0.0100, EY - 0.0125, 0.0835), (ew + 0.0020, EY - 0.0160, 0.0840), (ew + 0.0140, EY - 0.0125, 0.0760)], 4), 0.0020 + 0.0016 * old)))
        f = blend(0.012, f, both(ell((0.0400 * w * jaw, 0.0000, 0.0440), (0.0080, 0.0100 * (0.6 + 0.4 * old), 0.0140))))
    # the lids over the balls: a crease over the upper one, the slit cut through to the ball
    tall = slit_of(extra)
    f = blend(0.0045, f, both(ell((ew, EY, EZ), BALL + 0.0019)))
    if form:
        f, long = modelled(FORMS[form], s, w, n, brow, smile, old, soft)
    calm = f                                                            # what the head is shaded by: itself, before the eyes are cut open. By the cut's own slopes the few faces round a lid were flecks
    arc = [(ew + (BALL + 0.0021) * math.sin(a) * math.cos(0.50), EY + (BALL + 0.0021) * math.sin(0.50 - 0.10 * a * a), EZ + (BALL + 0.0021) * math.cos(a) * math.cos(0.50)) for a in np.linspace(-0.85, 0.95, 7)]
    f = carve(f, both(path(arc, 0.0007)), 0.0022) if not form else f
    slit = Field(lambda P: np.maximum(opening(P, ew, tall), EZ + 0.004 - P[:, 2]), (-0.055, EY - 0.008, EZ), (0.055, EY + 0.010, 0.11))
    f = carve(f, slit, 0.0007)
    neck = path([(0, -0.0400, -0.0150), (0, 0.0300, -0.0060)], [0.0400, 0.0480])   # lost in the neck itself (throat())
    if cut not in ('fringe', 'none'):                                   # the skull stands back from under the hair
        under = hairline(cut, recede(cut, w, jaw, brow, old))
        f, calm = [g.shifted(lambda P: 0.0070 * np.clip(-under.d(P) / 0.014, 0, 1)) for g in (f, calm)]
    f, calm = [blend(0.003, blend(0.022, g, neck), both(ear())) for g in (f, calm)]
    red = both(ell((0.090, 0.085, -0.008), 0.020))

    def tint(P):                                                      # the broad tones; the fine ones are the shader's
        k = 1.0 + 0.30 * np.clip(1 - np.maximum(red.d(P), 0) / 0.010, 0, 1)
        k -= (0.20 + 0.14 * old) * np.clip(1 - np.linalg.norm((np.abs(P) - np.array([ew - 0.004, EY - 0.001, 0.082], dtype=F32)) / np.array([0.022, 0.016, 0.030], dtype=F32), axis=1), 0, 1)
        k += 0.10 * noise(P, 0.024, 3)
        return np.clip(k, 0, 2)
    fine = ((both(ell((ew, EY + (0.003 if form else 0), 0.080), (0.0170, 0.0130 if form else 0.0100, 0.014))), 0.008, 1.0), (ell((0, MY, 0.092), (0.0270, 0.0110, 0.018)), 0.008, 0.90), (ell((0, 0.052, 0.104), (0.0185, 0.0120, 0.018)), 0.008, 0.90), (both(ell((0.088, 0.084, -0.006), (0.010, 0.026, 0.016))), 0.006, 0.55), (ell((0, 0.055, 0.075), (0.055, 0.070, 0.040)), 0.012, 0.55 if form else 0.35))

    def dear(P):
        return np.max([np.clip(1.0 - g.d(P) / fade, 0, 1) * much for g, fade, much in fine], axis=0)
    tris = 2700 * (0.55 + 0.45 * P_.RICH if P_.RICH < 1 else 1.0)
    out = [('stone-skin' if skin not in 'be' else 'stone-skin-deep', mould(f, 0.0015, tris / level(), tones(skin, s), 'skin', tint, eps=0.0032, dear=dear, light=calm, hold=0.15))]
    out += [heads.eye((sg * ew, EY, EZ), BALL, iris, (look[0] * 0.8 - sg * 1.0, look[1] * 0.35 - 1), 0.445, 0.165) for sg in (-1, 1)]
    out += heads.hairs(hair, cut, beard, wide, jaw, brow, old, long, form, loose or cut in CUTS)
    return out


def level():
    """mould() makes this share of the triangles it is asked for."""
    return sculpt.LEVEL


def tones(skin, seed):
    """A skin a little warmer or paler than the next one of its kind."""
    def moved(c, a, b):
        r, g, bl = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
        return '#%02x%02x%02x' % tuple(int(min(255, max(0, v))) for v in (r * a, g * a * (1 + 0.5 * b), bl * a * (1 + b)))
    a, b = own(seed, 7, 0.94, 1.06), own(seed, 8, -0.07, 0.07)
    return [(moved(d, a, b), moved(n, a, b)) for d, n in heads.SKINS[skin]]


# What work and weather have left on a face: [soot or dust, how red the weather has made it, freckles]
LEFT = {'caster': (0.9, 0.5, 0.0), 'caster-boy': (0.55, 0.2, 0.9), 'client-d': (0.0, 0.0, 0.0), 'watcher-d': (0.0, 0.35, 0.3), 'player-d1': (0.0, 0.7, 0.0), 'player-d0': (0.0, 0.25, 0.2), 'changer': (0.0, 0.15, 0.0),
        'east-joiner': (0.7, 0.3, 0.0), 'east-drawer': (0.0, 0.25, 0.4), 'shepherd': (0.25, 0.7, 0.0), 'lookout': (0.0, 0.8, 0.5), 'mason': (0.45, 0.4, 0.0), 'treader': (0.4, 0.3, 0.0), 'laundress': (0.0, 0.6, 0.3), 'gardener-d': (0.35, 0.7, 0.2),
        'crier-d': (0.0, 0.6, 0.0), 'toll-d': (0.0, 0.5, 0.0), 'mother-d': (0.0, 0.2, 0.5), 'post-d': (0.1, 0.3, 0.0), 'guard-d': (0.15, 0.5, 0.0)}


def card(extra, name=''):
    """What the shader is told of a face (figures.js, face()): [eye's middle from the nose, how wide, the brows' weight, years 0 to 1, smile, how dark the
    stubble is, how much the lips are coloured, bald (1), or under 0 for hair: -1 and 25 times what recede() says, how wide open the eyes are, and LEFT; and for a face of FORMS its mouth's three and 0.1 and its hood], then the hair's colour by day and by night."""
    x = {'skin': 'a', 'hair': 'black', 'cut': 'crop', 'beard': None, 'years': 30, 'iris': 'brown', 'wide': 1.0, 'jaw': 1.0, 'nose': 1.0, 'brow': 1.0, 'smile': 0.45, 'child': False, 'form': None, 'loose': False, **extra}
    m = FORMS[form_of(x)]
    old = max(0.0, min(1.0, (x['years'] - 38) / 30))
    soft = x['child'] or x['brow'] < 0.7
    beard = 0.0 if soft else {'stubble': 0.85, 'full': 0.3, 'short': 0.55}.get(x['beard'], 0.28)
    ramp = heads.HAIRS[x['hair']]
    return {'at': [round(float(v), 4) for v in (0.0328 * x['wide'], x['wide'], (0.8 if soft else 1.0) * x['brow'], old, x['smile'], beard, 0.60 if x['child'] else 1.0 if soft else 0.85, 1.0 if x['cut'] == 'fringe' else -1.0 - 25.0 * recede(x['cut'], x['wide'], x['jaw'], x['brow'], old) if x['cut'] in CUTS else 0.0, slit_of(x), *LEFT.get(name, (0.0, 0.3, 0.0)), *m['mouth'], 0.1 + m['hood'])],
            'hair': [list(ramp[0]), list(ramp[1])]}


# -- hair

def recede(cut, wide, jaw, brow, old):
    """How far, in metres, the hair has gone back at a man's temples: his own, and more with the years. Under none for a boy, whose hair comes lower."""
    if cut == 'boy':
        return -0.012
    if cut not in CUTS or brow < 0.7:
        return 0.0
    mine = own(tkit.h(repr((wide, jaw, brow)), 7717), 3, 0.0, 1.0)
    return round((0.016 * max(0.0, mine - 0.35) + 0.026 * old * (0.35 + mine)), 4)


def hairline(cut, back):
    """Where the hair of that cut grows, gone back by recede(). The shader has the same line for the short hairs it draws past it (figures.js, fgFace())."""
    if cut == 'boy':
        return heads.GROWS_LOW
    return heads.GROWS.shifted(lambda P: back * np.clip((P[:, 2] - 0.02) / 0.03, 0, 1) * (0.25 + np.exp(-((np.abs(P[:, 0]) - 0.043) / 0.017) ** 2)))


def locks(f, roots, flow, long, wide, high, curl, ramp, seed, steps=3, tone=0.0, lift=0.0):
    """Hair as laid locks: each a round tapering band on f, its point last, its edges sunk in the one beneath. Its shading is a round
    lock's whatever its few triangles are: the normal of an edge leans out sideways."""
    from polish.folk import onto, skin, unit
    rr = np.random.default_rng(int(seed) % (1 << 31))
    n = len(roots)
    P, N = onto(f, roots, lift)
    t = flow(P) + 0.20 * rr.normal(size=(n, 3))
    size = rr.uniform(0.72, 1.22, n)
    side = np.where(P[:, 0] + 0.010 * rr.normal(size=n) > 0, 1.0, -1.0) * rr.uniform(0.4, 1.3, n)
    u = np.linspace(0, 1, steps + 1)
    ws = np.interp(u, [0, 0.25, 0.65, 1], [0.70, 1.0, 0.86, 0.16]) * wide / 2
    hs = np.interp(u, [0, 0.35, 0.7, 1], [0.15, 0.95, 0.90, 0.10]) * high
    ks = np.interp(u, [0, 0.35, 1], [0.30, 0.47, 0.54])                  # little shade between them: with more, each was a flake; the strands are the shader's
    G, M, K = np.zeros((n, steps + 1, 3, 3)), np.zeros((n, steps + 1, 3, 3)), np.zeros((n, steps + 1, 3))
    dark = rr.uniform(-0.12, 0.10, n) + tone
    for i in range(steps + 1):
        t = unit(t - N * (t * N).sum(axis=1)[:, None])
        b = np.cross(N, t)
        w, up = (ws[i] * size)[:, None], (hs[i] * size * rr.uniform(0.9, 1.1, n))[:, None]
        G[:, i] = np.stack([P - b * w - N * 0.0030, P + N * up, P + b * w - N * 0.0030], 1)
        nose = t * 0.35 * (u[i] - 0.45)
        M[:, i] = np.stack([unit(N * 0.80 - b * 0.55 + nose), unit(N + nose), unit(N * 0.80 + b * 0.55 + nose)], 1)
        K[:, i] = np.stack([ks[i] - 0.15 + dark, ks[i] + 0.08 + dark, ks[i] - 0.15 + dark], 1)
        a = np.radians(curl * side / steps)[:, None]
        t = t * np.cos(a) + np.cross(N, t) * np.sin(a)
        P, N = onto(f, P + t * (long * size / steps)[:, None], lift, 3)
    i, j = [a.ravel() for a in np.meshgrid(np.arange(steps), np.arange(2), indexing='ij')]
    a, b, c, d = i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3
    T = np.stack([np.stack([a, b, c], 1), np.stack([a, c, d], 1)], 1).reshape(-1, 3)
    T = np.where(T >= steps * 3, steps * 3 + 1, T)
    T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 2] != T[:, 0])]
    T = (T[None] + np.arange(n)[:, None, None] * (steps + 1) * 3).reshape(-1, 3)
    V, Nv = G.reshape(-1, 3), M.reshape(-1, 3)
    A = V[T]
    if float((np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]) * Nv[T[:, 0]]).sum()) < 0:
        T = T[:, ::-1]
    return skin(V, T, Nv[T].reshape(-1, 3), np.clip(K, 0, 1).reshape(-1)[T].ravel(), ramp, 'hair')


def stray(f, roots, flow, long, wide, curl, ramp, seed, steps=4):
    """Curls that have come loose at the hair's edge: thin locks that leave the head, hang and turn up at the end. No two alike."""
    from polish.folk import onto, skin, unit
    rr = np.random.default_rng(int(seed) % (1 << 31))
    n = len(roots)
    P, N = onto(f, roots, 0.0)
    size = rr.uniform(0.55, 1.35, n)
    t = unit(flow(P) + N * rr.uniform(0.05, 0.50, n)[:, None] + 0.30 * rr.normal(size=(n, 3)))
    b = unit(np.cross(N, t))
    turn = rr.choice([-1.0, 1.0], n) * rr.uniform(0.6, 1.3, n)
    G, M, K = [], [], []
    for i in range(steps + 1):
        u = i / steps
        w = np.interp(u, [0, 0.3, 0.7, 1], [0.8, 1.0, 0.70, 0.08]) * wide * size[:, None]
        up = unit(np.cross(t, b))
        G.append(np.stack([P - b * w, P + b * w], 1))
        M.append(np.stack([unit(up * 0.8 - b * 0.6), unit(up * 0.8 + b * 0.6)], 1))
        K.append(np.full((n, 2), 0.55 + 0.20 * u) + rr.uniform(-0.08, 0.08, n)[:, None])
        P = P + t * (long * size / steps)[:, None]
        a = np.radians(curl / steps) * (0.4 + 1.2 * u)
        t = unit(t + np.array([0, -0.22, 0]) + (up * np.sin(a) + b * (0.7 * np.sin(a) * turn)[:, None]))
        b = unit(b - t * (b * t).sum(axis=1)[:, None])
    G, M, K = [np.stack(v, 1) for v in (G, M, K)]
    i = np.arange(steps) * 2                                             # a flat ribbon: this thin, nobody sees more
    T = np.stack([np.stack([i, i + 1, i + 3], 1), np.stack([i, i + 3, i + 2], 1)], 1).reshape(-1, 3)
    T = (T[None] + np.arange(n)[:, None, None] * (steps + 1) * 2).reshape(-1, 3)
    V, Nv, Kv = G.reshape(-1, 3), M.reshape(-1, 3), np.clip(K, 0, 1).reshape(-1)
    A = V[T]
    over = (np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]) * Nv[T].mean(axis=1)).sum(axis=1) < 0
    T[over] = T[over][:, ::-1]
    T = np.concatenate([T, T[:, ::-1]])                                 # seen from below as well
    Nn = Nv[T]
    Nn[len(T) // 2:] *= -1
    return skin(V, T, Nn.reshape(-1, 3), Kv[T].ravel(), ramp, 'hair')


CROWN = np.array([0.006, 0.206, -0.052])
CUTS = {
    # a cut: how many locks, how long, wide and high each is, how far it curls, in how many steps; the same for the row along its edge
    'crop': ((128, 0.046, 0.0172, 0.0040, 22, 3), (168, 0.0140, 0.0058, 0.0012, 22, 2)),
    'curls': ((128, 0.039, 0.0172, 0.0094, 165, 4), (84, 0.0265, 0.0112, 0.0054, 150, 3)),
    'shorn': ((150, 0.0260, 0.0130, 0.0012, 20, 2), (140, 0.0095, 0.0050, 0.0007, 14, 2)),
    'boy': ((112, 0.057, 0.0185, 0.0048, 20, 3), (120, 0.0220, 0.0072, 0.0016, 18, 2)),
}


def combed(cut, seed, old):
    """Which way it lies: from a crown a little to one side of the middle, forward over the brow, swept across it, or brushed back from it."""
    from polish.folk import unit
    side = 1.0 if seed % 2 else -1.0
    crown = CROWN + [0.016 * side, 0, 0]
    how = 'forward' if cut != 'crop' else ('swept', 'back', 'forward')[seed % 3]

    def flow(P):
        way = unit(P - crown) + np.array([0, -0.35, 0.10])
        front = (np.clip((P[:, 2] - 0.005) / 0.045, 0, 1) * np.clip((P[:, 1] - 0.095) / 0.035, 0, 1))[:, None]
        if how == 'swept':
            way = way * (1 - 0.62 * front) + front * np.array([-1.0 * side, -0.05, 0.0])
        elif how == 'back':
            top = np.clip((P[:, 1] - 0.085) / 0.05, 0, 1)[:, None]
            way = way * (1 - top) + top * (np.array([0.0, 0.10, -1.0]) + np.stack([6.0 * P[:, 0], 0 * P[:, 0], 0 * P[:, 0]], 1))
        return unit(way)
    return flow


def hairs(hair, cut, beard, wide, jaw, brow, old, long=0.0, form=None, loose=False):
    """A dark cap, the locks over it, and along the brow, the temples and the nape small ones whose points lie on the skin."""
    from polish.folk import among, unit
    name = 'stone-hair-grey' if hair in ('grey', 'white') else 'stone-hair'
    ramp = heads.HAIRS[hair]
    up_ = FORMS[form].get('skull', 1.0) if form else 1.0
    scalp = blend(0.03, ell((0, 0.119 + 0.030 * (up_ - 1), -0.016), (0.0795 * up_, 0.0855 * up_, 0.0990 * up_)), ell((0, 0.075, -0.045), (0.072, 0.065, 0.066)))
    seed = tkit.h(repr((hair, cut, beard, wide, jaw, brow, old))) % 9973
    middle, laid, rich = (0, 0.10, -0.02), [], P_.RICH ** 0.8
    if cut in CUTS:
        line = hairline(cut, recede(cut, wide, jaw, brow, old))
        ragged = line.shifted(lambda P: 0.0035 * noise(P, 0.018, seed))
        big, small = CUTS[cut]
        puff = {'crop': 0.0030, 'curls': 0.0070, 'boy': 0.0042, 'shorn': 0.0012}[cut]
        laid.append((name, mould(within(scalp.fat(puff), ragged.fat(-0.0035), 0.004), 0.0050, 210 / level(), ramp, 'hair', lambda P: np.full(len(P), 0.16))))
        for (n, long, w, high, curl, steps), edge in ((big, False), (small, True)):
            inside = lambda P, edge=edge: (lambda d: (d < 0.0012) & (d > -0.0070) & ((P[:, 1] > 0.074) | (P[:, 2] < -0.018)) if edge else d < -0.0055)(ragged.d(P.astype(F32)))      # noqa: E731
            roots = among(scalp, middle, inside, round(n * rich * (0.62 if edge and loose else 1.0)), seed + edge)      # what the loose ones cost is saved here
            flow = combed(cut, seed, old)
            laid.append((name, locks(scalp.fat((0.0002 if puff < 0.005 or not loose else 0.0048) if edge else puff), roots, flow, long, w / rich ** 0.5, high, curl, ramp, seed + edge, steps, 0.06 if edge else 0.0)))
        if loose:                                                        # at the brow, the temples and the nape, and a few on the crown, against the sky
            n, long, w, curl = {'curls': (24, 0.027, 0.0019, 330), 'boy': (14, 0.028, 0.0017, 130)}.get(cut, (12, 0.019, 0.0014, 120))
            brim = lambda P: (lambda d: (d < -0.0030) & (d > -0.0125) & (P[:, 2] > 0.030) & (P[:, 1] > 0.105))(ragged.d(P.astype(F32)))      # noqa: E731    over the cap's own edge at the brow, which was a black line
            laid.append((name, locks(scalp.fat(puff), among(scalp, middle, brim, 15, seed + 23), lambda P: unit(np.stack([4.0 * P[:, 0], np.full(len(P), -0.8), np.full(len(P), 0.75)], 1)), {'curls': 0.026}.get(cut, 0.021), 0.0150, 0.0042, {'curls': 70}.get(cut, 24), ramp, seed + 29, 3, 0.02)))
            edge = lambda P: (lambda d: ((d < 0.0005) & (d > -0.0090)) | ((d < -0.0090) & (P[:, 1] > 0.170) & (cut != 'boy') & (np.sin(P[:, 0] * 900 + P[:, 2] * 700) > 0.85)))(ragged.d(P.astype(F32)))      # noqa: E731
            laid.append((name, stray(scalp.fat(puff + 0.0010), among(scalp, middle, edge, n, seed + 17), combed(cut, seed, old), long, w, curl, ramp, seed + 19)))
    elif cut == 'fringe':                                                 # bald on top: a wreath of it from ear to ear
        ring = blend(0.02, ell((0, 0.066, -0.095), (0.130, 0.050, 0.075), (14, 0, 0)), both(ell((0.085, 0.092, -0.012), (0.030, 0.030, 0.034))))
        laid.append((name, mould(within(scalp.fat(0.0012), ring, 0.012), 0.0045, 260 / level(), ramp, 'hair', lambda P: np.full(len(P), 0.36))))
        roots = among(scalp, middle, lambda P: ring.d(P.astype(F32)) < 0.003, round(100 * rich), seed)
        laid.append((name, locks(scalp.fat(0.0010), roots, lambda P: unit(unit(P - CROWN) + np.array([0, -0.5, 0.25])), 0.034, 0.0110, 0.0052, 48, ramp, seed, 3, 0.10)))
    elif cut == 'parted':                                                 # drawn from a parting over the ears to the nape in waves
        line = heads.GROWS.shifted(lambda P: 0.0020 * noise(P, 0.02, seed))
        laid.append((name, mould(within(scalp.fat(0.0045), line.fat(-0.001), 0.006).shifted(lambda P: 0.0016 * np.sin(waved(P) * 6.3)), 0.0040, 900 / level(), ramp, 'hair', lambda P: np.clip(0.45 - 0.30 * np.sin(waved(P) * 6.3), 0, 1))))
        roots = among(scalp, middle, lambda P: line.d(P.astype(F32)) < -0.002, round(150 * rich), seed)
        back = lambda P: unit(np.stack([np.sign(P[:, 0]) * 0.75, np.full(len(P), -0.55), np.full(len(P), -0.75)], 1))   # noqa: E731
        laid.append((name, locks(scalp.fat(0.0046), roots, back, 0.062, 0.0105, 0.0030, 14, ramp, seed, 4, 0.05)))
    if brow > 0.7 and old > 0.3:                                          # an old man's brows stand out from the face
        laid.append((name, brows(wide, brow, old, ramp, seed, 0.72 if form else 1.0)))
    if beard in ('full', 'short'):
        laid += [(name, g) for g in beard_of(beard, wide, (FORMS[form]['jaw'] + 0.0115) / 0.0660 if form else jaw, ramp, seed, long)]      # on the jaw it grows on
    return laid


def waved(P):
    """Across the waves of hair drawn back."""
    return (P[:, 2] * 0.55 + P[:, 1] * 0.75 + 0.35 * np.abs(P[:, 0])) / 0.013


def brow_y(x, wide):
    t = np.clip((np.abs(x) - 0.0090) / (0.0435 * wide), 0, 1)
    return 0.1040 + 0.0076 * np.sin(2.2 * t) - 0.0070 * t ** 3


def brows(wide, brow, old, ramp, seed, long=1.0):
    from polish.folk import skin, unit
    rr = np.random.default_rng(seed)
    V, N, T, K = [], [], [], []
    for sg in (-1, 1):
        for k in range(20):
            x = 0.0100 + (0.0400 * wide) * (k + rr.uniform()) / 20
            t = (x - 0.009) / (0.0435 * wide)
            y = brow_y(x, wide) + 0.0032 * brow * rr.uniform(-1, 1) * (1 - 0.6 * t)
            z = float(np.interp(x, [0.009, 0.022, 0.040, 0.053], [0.0965, 0.0985, 0.0890, 0.0700]))
            way = unit([0.45 + 0.75 * t, 0.75 - 1.05 * t, 0.55 - 0.7 * t])
            out = unit([0.5 * t, 0.15, 1.0])
            b = unit(np.cross(out, way))
            L, w = 0.0105 * long * rr.uniform(0.8, 1.3), 0.0011 * long
            q = np.array([x, y, z])
            rows = [q - b * w, q + b * w, q + way * L * 0.55 - b * w * 0.8 + out * 0.0012, q + way * L * 0.55 + b * w * 0.8 + out * 0.0012, q + way * L + out * 0.0006]
            at = len(V)
            V += [v * [sg, 1, 1] for v in rows]
            N += [unit(v * np.array([sg, 1, 1])) for v in (out - b * 0.5, out + b * 0.5, out - b * 0.5, out + b * 0.5, out)]
            K += [0.35, 0.35, 0.65, 0.65, 0.95]
            T += [np.array(v) + at for v in ((0, 1, 3), (0, 3, 2), (2, 3, 4))]
    V, N, T, K = np.array(V), np.array(N), np.array(T), np.array(K)
    A = V[T]
    over = (np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]) * N[T[:, 0]]).sum(axis=1) < 0
    T[over] = T[over][:, ::-1]
    return skin(V, T, N[T].reshape(-1, 3), K[T].ravel(), ramp, 'hair')


def beard_of(beard, wide, jaw, ramp, seed, drop=0.0):
    """drop: how much lower than most this chin comes."""
    from polish.folk import among, unit
    long = beard == 'full'
    deep, rich = 0.0115 if long else 0.0046, P_.RICH ** 0.8
    chin = blend(0.02, both(path([(0.0640 * wide, 0.0740, 0.0120), (0.0590 * wide * jaw, 0.0440, 0.0200), (0.0520 * wide * jaw, 0.0190, 0.0280), (0.0300 * wide * jaw, -0.0050 - drop * 0.6, 0.0560), (0, -0.0100 - drop - deep * 0.6, 0.0715)], [0.0070 + deep * 0.3, 0.0100 + deep * 0.5, 0.0130 + deep * 0.7, 0.0165 + deep, 0.0190 + deep])), ell((0, 0.0050 - drop * 0.5, 0.0640), (0.0300, 0.0170 + max(0.0, drop) * 0.5, 0.0300 + deep * 0.5)))
    lip = both(path(curve([(0.0020, 0.0365, 0.0985), (0.0145, 0.0340, 0.0950), (0.0290 * wide, 0.0190, 0.0800)], 4), along([0.0030, 0.0046, 0.0052], 9)))
    shape = 'jaw' if long else ('jaw', 'chin', 'point')[seed % 3]            # round the whole jaw, on the chin alone, or let grow to a point
    if shape == 'chin':
        chin = carve(chin, both(ell((0.0640 * wide, 0.0400, 0.0060), (0.0270, 0.0560, 0.0440))), 0.006)
    elif shape == 'point':
        chin = blend(0.010, chin, ell((0, -0.0200 - drop, 0.0760), (0.0150, 0.0190, 0.0130)))
    mouth = ell((0, MY - 0.0010, 0.1040), (0.0225 * wide, 0.0092, 0.0200))
    body = blend(0.004, carve(blend(0.010, chin, lip), mouth, 0.004), lip)
    out = [mould(body.shifted(lambda P: 0.0022 * (np.abs(noise(P * np.array([1.0, 0.55, 1.0], dtype=F32), 0.010, 6)) - 0.35)), 0.0032, 380 / level(), ramp, 'hair', lambda P: np.clip(0.26 + 0.25 * noise(P, 0.012, 7), 0, 1))]
    clear = blend(0.004, ell((0, MY - 0.001, 0.100), (0.0250 * wide, 0.0105, 0.030)), ell((0, 0.070, 0.095), (0.050, 0.030, 0.05)))
    roots = among(body, (0, 0.022, 0.030), lambda P: (clear.d(P.astype(F32)) > 0.002) & (P[:, 2] > 0.002) & (P[:, 1] < 0.078), round((88 if long else 80) * rich), seed + 3)
    flow = lambda P: unit(np.stack([-0.30 * P[:, 0] / 0.05, np.full(len(P), -1.0), 0.22 + 0 * P[:, 0]], 1))          # noqa: E731
    size = (0.031, 0.0128, 0.0056, 70, 4) if long else (0.0180, 0.0100, 0.0024, 40, 3)
    out.append(locks(body, roots, flow, size[0], size[1] / rich ** 0.5, size[2], size[3], ramp, seed + 5, size[4]))
    # the moustache: from under the nose out and down over the corners of the mouth
    roots = among(lip, (0, 0.030, 0.085), lambda P: (P[:, 2] > 0.080) & (P[:, 1] > 0.026), round(34 * rich), seed + 9)
    out.append(locks(lip.fat(0.0004), roots, lambda P: unit(np.stack([np.sign(P[:, 0]) * (0.9 + 0 * P[:, 0]), -0.45 - 12 * np.abs(P[:, 0]), -0.3 + 0 * P[:, 0]], 1)), 0.0165, 0.0062, 0.0026, 18, ramp, seed + 11, 3, 0.05))
    return out


# -- the neck

def bust(p, flesh, finish, material, trunk, tint=1.0, furry=False):
    """What shows at the neck of the clothes: on the breast the collar bones and the slope of the shoulders; and the neck itself, on the
    neck's own bone, with the two cords from behind the ears to the notch, which the head's own root is lost in."""
    if furry:
        return WAS['bust'](p, flesh, finish, material, trunk, tint, furry)
    s, g = p.s, p.b ** 0.5
    k = lambda P: np.clip(tint + 0.14 * noise(P, 0.04, 2), 0, 2)                                                    # noqa: E731
    slope = p.u('chest', both(path([(0.028, 1.520, -0.034), (0.080, 1.463, -0.034), (0.135 * p.b, 1.430, -0.020)], [0.024, 0.030, 0.034])))
    bones = p.u('chest', both(path(curve([(0.014, 1.424, 0.058), (0.062, 1.433, 0.058), (0.128 * p.b, 1.452, 0.014)], 4), 0.0068)))
    root = p.u('chest', path([(0, 1.420, -0.020), (0, 1.490, -0.014)], [0.066 * g, 0.054 * g]))
    f = blend(0.012 * s, blend(0.035 * s, within(trunk, p.u('chest', ell((0, 1.450, 0.010), (0.150, 0.125, 0.140))), 0.01), within(slope, trunk.fat(0.004 * s), 0.004)), within(bones, trunk.fat(0.0045 * s), 0.003))
    f = within(blend(0.022 * s, f, root), p.u('chest', ell((0, 1.458, 0.010), (0.096 * p.b ** 0.5, 0.082, 0.110))), 0.004)      # no further than a neckline shows: on a shoulder it came through the wool
    f = carve(f, p.u('chest', ell((0, 1.427, 0.066), (0.010, 0.012, 0.014))), 0.012 * s)
    p.hang('chest', material, mould(f, 0.0050 * s, 380 * P_.RICH / level(), flesh, finish, k))
    n = path([(0, 1.440, -0.018), (0, 1.505, -0.010), (0, 1.565, -0.004)], [0.0545 * g, 0.0500 * g, 0.0440])
    n = blend(0.024, n, both(path(curve([(0.013, 1.434, 0.0365), (0.031, 1.488, 0.0285), (0.043, 1.540, -0.0015)], 4), along([0.0046, 0.0060, 0.0046], 9))))      # they end under the jaw: the head turns over them
    n = blend(0.020, n, ell((0, 1.496, 0.0350), (0.0080, 0.0150, 0.0070)))
    p.hang('neck', material, mould(p.u('neck', n), 0.0042 * s, 330 * P_.RICH / level(), flesh, finish, k))


WAS = {}


def install():
    if WAS:
        return
    WAS.update(bust=P_.bust)
    heads.human, heads.hairs, P_.bust = human, hairs, bust
