# Somebody's tunic, and with MANTLE=1 a mantle over it, let fall over their body, and a grey picture of it. Run from the repository's top, with ROOM_WORK as make.sh has it.
# WHO: a folder of people/; LIKE: the figure of the town whose bones and pose they have. It comes out in $ROOM_WORK/people/$WHO-like-$LIKE/: body.npz, tunic.npz, mantle.npz, look.png.
cd world-models/town/near; I=$ROOM_WORK/in; O=$ROOM_WORK/people/$WHO-like-$LIKE; export NEAR_LIBS=$ROOM_WORK/py311 NUMBA_CACHE_DIR=$ROOM_WORK/nbc PATH=$HOME/opt/node/bin:/usr/local/bin:$PATH
mkdir -p $O $NUMBA_CACHE_DIR
. ./step.sh
node figure.mjs $LIKE $O/fig.json $WHO || exit 3
step body $O/body.npz $I/data $O/fig.json $O/body.npz
plainly tunic $O/tunic.npz $I/data $O/fig.json $O/tunic.npz 8
[ -z "$MANTLE" ] || plainly mantle $O/mantle.npz $O/fig.json $O/body.npz $O/tunic.npz $O/mantle.npz 8.5
step look $O/look.png $O/look.png $O/body.npz $O/tunic.npz ${MANTLE:+$O/mantle.npz}
grep -h "MEASURES\|PIERCED\|TUNIC\|MANTLE" $O/tunic.log $O/mantle.log 2>/dev/null
