# Somebody in the plain tunic (plain.py), to look at a body, a skin or a head of hair before its clothes are made. Run from the repository's top, with ROOM_WORK as make.sh has it, and
#   in/skins/   MakeHuman's skins, a folder each
# WHO: a folder of people/; LIKE: the figure of the town whose bones and pose they have. What comes out is in $ROOM_WORK/people/WHO/near/.
# GREY=1 makes them all of one grey.
cd world-models/town/near; I=$ROOM_WORK/in; O=$ROOM_WORK/people/$WHO; export NEAR_LIBS=$ROOM_WORK/py311 NUMBA_CACHE_DIR=$ROOM_WORK/nbc PATH=$HOME/opt/node/bin:/usr/local/bin:$PATH
mkdir -p $O/sheets $O/near
. ./step.sh
node figure.mjs $LIKE $O/fig.json $WHO || exit 3
step body $O/body.npz $I/data $O/fig.json $O/body.npz
if grep -q '"veil"' $O/fig.json; then rm -f $O/veil.npz; $(ls -d $HOME/.local/share/uv/python/cpython-3.11*/bin/python3.11 | head -1) veil.py -- $O/fig.json $O/body.npz $O/veil.npz > $O/veil.log 2>&1; [ -f $O/veil.npz ] || { tail -30 $O/veil.log; echo FAILED veil; exit 3; }; fi
step plain $O/sheets/dressed.npz $I $I/skins $O/fig.json $O/body.npz $O
step pack $O/near/$WHO.near $O/fig.json $O/shape.npz $O/sheets $O/near/$WHO.near
grep -h "FITTED\|TUNIC\|VEIL\|SKIN\|SCALE\|HAIR\|LAID\|corners\|FILE" $O/*.log; ls -l $O/near
