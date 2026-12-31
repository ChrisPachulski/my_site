# Makes the old man from his body and his two fallen cloths, all but the four pictures' squeezing. Run from the repository's top, with ROOM_WORK a folder that holds
#   in/      fig.json, body.npz (body.py), tF.npz (tunic.py), mG.npz (mantle.py), skin.png and data/ (MakeHuman's, see SOURCES.md)
#   py311/   numba and scipy for the Python inside Blender
# SKIPSHAPE=1 leaves the shape as it was made last. The pictures come out in out/sheets; then, for each: avifenc -s 2 -q 42 cloth, -q 42 -y 444 cloth-n, -q 48 skin, -q 42 -y 444 skin-n.
cd world-models/town/near; I=$ROOM_WORK/in; O=$ROOM_WORK/out; export NEAR_LIBS=$ROOM_WORK/py311 NUMBA_CACHE_DIR=$ROOM_WORK/nbc PATH=$HOME/opt/node/bin:/usr/local/bin:$PATH
mkdir -p $O/sheets $NUMBA_CACHE_DIR
N=../../../public/world/near; S=$O/sheets
# Blender 4.5 may abort as it quits, after all is written: a step is good when its log has no error and its file is new
step() { name=$1; made=$2; shift 2; touch $O/$name.begun
  /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python $name.py -- "$@" > $O/$name.log 2>&1
  if grep -q "Traceback\|Error" $O/$name.log || [ ! $made -nt $O/$name.begun ]; then tail -30 $O/$name.log; echo "FAILED $name"; exit 3; fi; }
[ -n "$SKIPSHAPE" ] || step shape $O/shape.npz $I/fig.json $I/body.npz $I/tF.npz $I/mG.npz $O/shape.npz
step paint $S/cloth.png $I $I/skin.png $I/body.npz $O/shape.npz $S
step pack $N/talk-a.near $I/fig.json $O/shape.npz $S $N/talk-a.near
grep -h "corners\|FAT\|FRINGE\|lines\|FILE" $O/pack.log; ls -l $N/*.near
