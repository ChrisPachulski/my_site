# Makes the schoolmaster, all but the four pictures' squeezing (make.sh in the folder above says how; -q 44 -y 444 for his relief, the rest as there). Run from the repository's top, with ROOM_WORK as make.sh has it.
# FROM: all, body (his cloths stay as they fell last), toga, dress, paint or pack: where to begin, with what was made last before that. TUNIC=1 lets the tunic fall again too. MM: the toga's mesh, 10.
# What comes out is in $ROOM_WORK/people/knot-a-like-knot-a/near/ and sheets/.
export WHO=knot-a LIKE=knot-a; cd world-models/town/near; I=$ROOM_WORK/in; O=$ROOM_WORK/people/knot-a-like-knot-a; H=people/knot-a
export NEAR_LIBS=$ROOM_WORK/py311 NUMBA_CACHE_DIR=$ROOM_WORK/nbc NUMBA_NUM_THREADS=${NUMBA_NUM_THREADS:-6} PATH=$HOME/opt/node/bin:/usr/local/bin:$PATH
mkdir -p $O/sheets $O/near $NUMBA_CACHE_DIR; . ./step.sh
node figure.mjs $LIKE $O/fig.json $WHO || exit 3
case "${FROM:-all}" in
  all) all=1 toga=1 dress=1 ;; body) all=1 dress=1 ;; toga) toga=1 dress=1 ;; dress) dress=1 ;; paint) dress=1; export STEP=paint ;;
esac
[ -z "$all" ] || step body $O/body.npz $I/data $O/fig.json $O/body.npz
[ -z "$TUNIC" ] || plainly tunic $O/tunic.npz $I/data $O/fig.json $O/tunic.npz 8
if [ -n "$toga" ]; then touch $O/toga.begun
  falls $(ls -d $HOME/.local/share/uv/python/cpython-3.11*/bin/python3.11 | head -1) -u $H/toga.py -- $O/fig.json $O/body.npz $O/tunic.npz $O/toga.npz ${MM:-10} > $O/toga.log 2>&1
  [ $O/toga.npz -nt $O/toga.begun ] || { tail -20 $O/toga.log; echo FAILED toga; exit 3; }
fi
if [ -n "$dress" ]; then touch $O/dress.begun
  /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python $H/dress.py -- $I $I/skins $O/fig.json $O/body.npz $O/tunic.npz $O/toga.npz $O > $O/dress.log 2>&1
  if grep -q "Traceback\|Error" $O/dress.log || [ ! $O/sheets/dressed.npz -nt $O/dress.begun ]; then tail -30 $O/dress.log; echo FAILED dress; exit 3; fi
fi
step pack $O/near/knot-a.near $O/fig.json $O/shape.npz $O/sheets $O/near/knot-a.near
grep -h "CLOTH\|SHOE\|SKIN\|GUIDES\|INK\|corners\|FILE\|lines" $O/dress.log $O/pack.log
