# Makes the reader, all but the four pictures' squeezing (make.sh in the folder above says how). Run from the repository's top, with ROOM_WORK as make.sh has it and in/skins/ as make-plain.sh has it.
# FROM: body (all of him), face (his body anew, his cloths as they fell last), cloak, or dress: where to begin, with what was made last before that. What comes out is in $ROOM_WORK/people/reader-dressed/near/ and sheets/.
cd world-models/town/near; export WHO=reader; I=$ROOM_WORK/in; O=$ROOM_WORK/people/reader-dressed; H=people/reader
export NEAR_LIBS=$ROOM_WORK/py311 NUMBA_CACHE_DIR=$ROOM_WORK/nbc PATH=$HOME/opt/node/bin:/usr/local/bin:$PATH
mkdir -p $O/sheets $O/near $O/$H $NUMBA_CACHE_DIR
. ./step.sh
# what takes a second in plain Python waits for no cloth that falls; its file may be no newer than its beginning, so its exit says whether it is good
soon() { name=$1; shift 2
  $(ls -d $HOME/.local/share/uv/python/cpython-3.11*/bin/python3.11 | head -1) $name.py -- "$@" > $O/$name.log 2>&1 || { tail -30 $O/$name.log; echo "FAILED $name"; exit 3; }; }
node figure.mjs reader $O/fig.json reader || exit 3
case "${FROM:-body}" in body) body=1 tunic=1 cloak=1 ;; face) body=1 ;; cloak) cloak=1 ;; esac
if [ -n "$body" ]; then
  soon $H/arms $O/held.json $O/fig.json $O/held.json
  step body $O/body.npz $I/data $O/held.json $O/body.npz
  soon $H/arms $O/body.npz $O/fig.json $O/held.json $O/body.npz
fi
[ -z "$tunic" ] || plainly $H/nape $O/tunic.npz $I/data $O/held.json $O/tunic.npz 8
[ -z "$cloak" ] || plainly $H/cloak $O/mantle.npz $O/held.json $O/body.npz $O/tunic.npz $O/mantle.npz 8.5
step shape $O/shape.npz $O/fig.json $O/body.npz $O/tunic.npz $O/mantle.npz $O/shape.npz
soon $H/fold $O/shape.npz $O/body.npz $O/shape.npz
step paint $O/sheets/cloth.png $I $I/skins $O/body.npz $O/shape.npz $O/sheets
step pack $O/near/reader.near $O/fig.json $O/shape.npz $O/sheets $O/near/reader.near
grep -h "MEASURES\|PIERCED\|BOOK\|ROOM\|triangles\|HAIR\|FILE" $O/*.log $O/$H/*.log; ls -l $O/near
