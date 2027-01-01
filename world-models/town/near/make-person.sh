# Somebody of the town dressed in clothes of their own, all but the four pictures' squeezing (make.sh says how). Run from the repository's top, with ROOM_WORK as make.sh has it and in/skins/ as make-plain.sh has it.
# A new face begins from an accepted one of like age (people/NAME/person.json), in small steps, looked at from 0.45 m after each; never from MakeHuman's own pushed far by its targets.
# WHO: a folder of people/ and the figure of the town (LIKE: another figure, if they are not one). MANTLE=1: with a mantle. Out in $ROOM_WORK/people/$WHO-dressed/: near/$WHO.near and sheets/.
# FALLEN=1 leaves the cloths as they fell last; GREY=1 makes it all of one grey. people/$WHO/fall.sh, if there is one, is read in after the tunic has fallen, for cloths of their own: it has step, plainly, $I and $O.
# It is made with the frozen tools (TOOLS, seal.mjs) or not at all, and measured by check-person.py before it is packed: over a limit, there is no .near. TRIAL=1 goes on in spite of both, and the file says so:
# install.sh, the only way into the site, does not take it.
cd world-models/town/near; export TRIAL; node seal.mjs tools || [ -n "$TRIAL" ] || exit 3; I=$ROOM_WORK/in; O=$ROOM_WORK/people/$WHO-dressed; export NEAR_LIBS=$ROOM_WORK/py311 NUMBA_CACHE_DIR=$ROOM_WORK/nbc PATH=$HOME/opt/node/bin:/usr/local/bin:$PATH
mkdir -p $O/sheets $O/near $NUMBA_CACHE_DIR
. ./step.sh
node figure.mjs ${LIKE:-$WHO} $O/fig.json $WHO || exit 3
asked=before; alike $O/fig.json
step body $O/body.npz $I/data $O/fig.json $O/body.npz
if [ -z "$FALLEN" ]; then
  plainly tunic $O/tunic.npz $I/data $O/fig.json $O/tunic.npz 8
  [ -z "$MANTLE" ] || plainly mantle $O/mantle.npz $O/fig.json $O/body.npz $O/tunic.npz $O/mantle.npz 8.5
  [ ! -f people/$WHO/fall.sh ] || . people/$WHO/fall.sh
fi
M=-; [ -z "$MANTLE" ] || M=$O/mantle.npz
step shape $O/shape.npz $O/fig.json $O/body.npz $O/tunic.npz $M $O/shape.npz
step paint $O/sheets/cloth.png $I $I/skins $O/body.npz $O/shape.npz $O/sheets
rm -f $O/gate.json $O/near/$WHO.near
$(ls -d $HOME/.local/share/uv/python/cpython-3.11*/bin/python3.11 | head -1) check-person.py $O/fig.json $O/body.npz $O/shape.npz $O/sheets $O/gate.json > $O/gate.log 2>&1 || { [ -n "$TRIAL" ] && [ -f $O/gate.json ]; } || { cat $O/gate.log; exit 3; }
cat $O/gate.log
step pack $O/near/$WHO.near $O/fig.json $O/shape.npz $O/sheets $O/near/$WHO.near
node seal.mjs made $O/near/$WHO.near $O/sheets $O/gate.json || { rm -f $O/near/$WHO.near; exit 3; }
grep -h "MEASURES\|PIERCED\|ROOM\|triangles\|HAIR\|FILE" $O/*.log; ls -l $O/near
