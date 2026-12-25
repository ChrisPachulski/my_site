# The west and the north along the wall, made again from arm's reach: districts/west.py says where each thing stands, the modules here
# make it. rotunda.py the Workshop's drum from behind, wall.py the town wall with its towers, stair, rail and fires, fold.py the fold and
# its shed, ground.py what is trodden, grown and lying about, yard.py the builders' yard, backs.py what is behind the taverns and in the field.
#
# install() sets the ones that layout.py asks the boards' generators for over theirs. districts/west.py calls it, and only in the west's own
# build (export_site.py --district west), so the other districts and the piazza keep what they had.
#
# TOWN_WEST names the things of districts/west.py's own() to build, comma-separated, for a quick look at a few; unset, all of them. With it, of the
# plan only the wall and the ground are built, and what TOWN_PLAN names besides (row-west, fold, pine0, ...).
import importlib
import os

import flora
import layout
import tkit

ONLY = [n for n in os.environ.get('TOWN_WEST', '').split(',') if n]


def wanted(*names):
    return not ONLY or any(n in ONLY for n in names)


def of(module):
    """One of the modules here, asked for only when something of it is wanted."""
    return importlib.import_module('polish.west.' + module)


def install():
    if ONLY:
        keep, once = {'wall', 'ground', *os.environ.get('TOWN_PLAN', '').split(',')}, layout.once
        layout.once = lambda key, fn: once(key, fn if key in keep else lambda: tkit.Model(key))
    for kind in ('stone_pine', 'cypress', 'olive'):
        grow = getattr(flora, kind)
        setattr(flora, kind, lambda *a, grow=grow, **k: of('thrift').coarse(grow(*a, **k)))
    if wanted('fold'):
        of('fold').install()
    if wanted('wall'):
        of('wall').install()
