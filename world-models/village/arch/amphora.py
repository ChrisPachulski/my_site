# A storage jar as tall as a hip, a metre to its lip (plan.js PROPS): a stepped toe, a full shoulder, a collar, two
# strap handles.
import os
import sys

import bpy                                                  # noqa: F401
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import Model                                       # noqa: E402
from _parts import jar                                      # noqa: E402

m = Model('amphora')
jar(m, 0, 0, 0, 1.0, 10)
m.finish({'eye': ((0.8, 1.4, 2.4), (0, 0.5, 0), 32)}, reach=0.3, rays=48)
