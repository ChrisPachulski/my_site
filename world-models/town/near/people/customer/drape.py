# Her head cloth: the young woman's with the basket (people/chat-b/drape.py), of linen worn so thin and soft that it follows her head: as that one fell it stood off her cheeks like a board.
#   python3.11 people/customer/drape.py -- FIGURE.json BODY.npz TUNIC.npz OUT.npz      run from near/, as veil.py is
import os
import runpy
import sys

sys.dont_write_bytecode = True
PEOPLE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(PEOPLE))
import veil                                                  # noqa: E402, F401  (first: it stands in for Blender)

import cloth                                                 # noqa: E402


class Soft(cloth.Sheet):
    def __init__(self, *a, **k):
        super().__init__(*a, **{**k, 'weight': 0.21, 'bend': 0.6e-6})


cloth.Sheet = Soft
runpy.run_path(os.path.join(PEOPLE, 'chat-b', 'drape.py'), run_name='__main__')
