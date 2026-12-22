# The storyboard's renders: python boards.py [day|night ...] [--only 03,04] [--out DIR]
# One process builds the town once and renders each register's boards from it.
#   TOWN_SAMPLES, TOWN_SCALE (percent of 1600 x 900) for quick looks.
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import layout                                                # noqa: E402
import stage                                                 # noqa: E402

try:
    import cast_place                                        # noqa: E402
except ImportError:
    cast_place = None


def main(argv):
    regs = [a for a in argv if a in ('day', 'night')] or ['day', 'night']
    only = argv[argv.index('--only') + 1].split(',') if '--only' in argv else None
    out = argv[argv.index('--out') + 1] if '--out' in argv else os.path.join(os.path.dirname(__file__), '..', '..', 'out', 'boards')
    os.makedirs(out, exist_ok=True)
    t = time.time()
    items = layout.town()
    if cast_place:
        items += cast_place.cast()
    print('built %d placements in %.1fs' % (len(items), time.time() - t), flush=True)
    for reg in regs:
        st = stage.Stage(reg)
        for item in items:
            st.put(*item)
        print('%s: %d objects, %d triangles, %d lamps (%.1fs)' % (reg, st.count, st.tris, st.light_count, time.time() - t), flush=True)
        for name, cam in layout.CAMERAS.items():
            if only and not any(name.startswith(o) for o in only):
                continue
            c = dict(cam)
            if cast_place:
                st.show(cast_place.visible(name))
            path = os.path.join(out, '%s-%s.png' % (name, reg))
            if '--resume' in argv and os.path.exists(path):
                continue
            t0 = time.time()
            st.render(c, path, size=cam.get('size'))
            print('BOARD %s %.0fs' % (path, time.time() - t0), flush=True)


if __name__ == '__main__':
    main(sys.argv[1:])
