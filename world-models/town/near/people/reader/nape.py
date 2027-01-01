# The reader's tunic, its slit gathered behind on a thread, or it stands open in two points at his nape: the porter's way (people/knot-b/nape.py), with his own measures.
#   python3.11 people/reader/nape.py -- MAKEHUMAN FIGURE.json OUT.npz MESH_MM      run from near/, as tunic.py is
import os
import sys

sys.dont_write_bytecode = True
sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
import tunic                                                 # noqa: E402
import numpy as np                                           # noqa: E402

GATHER, DEEP, SLIT = 0.62, 0.110, 0.130                      # how short the thread draws the edge; how far down it is felt; half the slit
plain = tunic.cloth.Sheet


class Gathered(plain):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        p, q = self.rest[self.S[:, 0]], self.rest[self.S[:, 1]]
        x, down = np.abs(p[:, 0] + q[:, 0]) / 2, -(p[:, 1] + q[:, 1]) / 2
        behind = (np.minimum(p[:, 2], q[:, 2]) < -0.1) & (np.maximum(p[:, 2], q[:, 2]) < 0.1) & (x < SLIT)
        g = np.where(behind, GATHER + (1 - GATHER) * tunic.smooth(down, 0.012, DEEP), 1.0)
        self.L = np.hypot((p[:, 0] - q[:, 0]) * g, p[:, 1] - q[:, 1])
        print('GATHERED', int((g < 0.99).sum()), 'threads')


tunic.cloth.Sheet = Gathered
tunic.main(*sys.argv[sys.argv.index('--') + 1:])
