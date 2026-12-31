# Her form in a plain long tunic, her head cloth and her jar, to look at before her own clothes are cut. As make-plain.sh, from the repository's top, with ROOM_WORK as it says.
cd world-models/town/near; I=$ROOM_WORK/in; O=$ROOM_WORK/people/water; export NEAR_LIBS=$ROOM_WORK/py311 NUMBA_CACHE_DIR=$ROOM_WORK/nbc PATH=$HOME/opt/node/bin:/usr/local/bin:$PATH
mkdir -p $O/sheets $O/near $NUMBA_CACHE_DIR; P=people/water
. ./step.sh
node figure.mjs water $O/fig.json || exit 3
if [ -z "$JARONLY" ]; then
step body $O/body.npz $I/data $O/fig.json $O/body.npz
if [ -z "$KEEPVEIL" ]; then rm -f $O/veil.npz; $(ls -d $HOME/.local/share/uv/python/cpython-3.11*/bin/python3.11 | head -1) $P/drape.py -- $O/fig.json $O/body.npz $O/veil.npz > $O/veil.log 2>&1; [ -f $O/veil.npz ] || { tail -30 $O/veil.log; echo FAILED veil; exit 3; }; fi
step plain $O/sheets/dressed.npz $I $I/skins $O/fig.json $O/body.npz $O
fi      # JARONLY=1: all but the jar as it was made last
mkdir -p $O/$P; step $P/things $O/shape.npz $O/fig.json $O/body.npz $O/veil.npz $O/shape.npz $O/sheets
step pack $O/near/water.near $O/fig.json $O/shape.npz $O/sheets $O/near/water.near
grep -h "FITTED\|TUNIC\|VEIL\|SKIN\|JAR\|SCALE\|HAIR\|corners\|FILE" $O/*.log $O/$P/*.log
