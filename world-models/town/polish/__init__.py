# The forecourt's own makers. Each module here takes the place of some of the boards' generators (props.py, parts.py, detail.py,
# civic.py) for the forecourt alone, by an install() that sets its functions over theirs before layout.py asks for them; the other
# districts are built without it, so theirs stay as they are.
#
# TOWN_POLISH names the modules to use, comma-separated, for a look at one by itself; unset, all of them.
import importlib
import os

MODULES = ('fronts', 'insides', 'walls', 'market', 'trades', 'square', 'jars', 'folk', 'temple', 'library', 'beds', 'edges')


def install():
    wanted = os.environ.get('TOWN_POLISH')
    for name in MODULES if wanted is None else [n for n in wanted.split(',') if n]:
        importlib.import_module('polish.' + name).install()
