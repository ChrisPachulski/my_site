# The magistrate's toga, let fall over their tunic by the poet's steps (people/speaker), which take their measures from the body; no roll in the left hand. Call with MANTLE=1 only when FALLEN=1.
export ROLL=0 EVEN=14
touch $O/toga.begun
NUMBA_NUM_THREADS=6 falls $(ls -d $HOME/.local/share/uv/python/cpython-3.11*/bin/python3.11 | head -1) -u people/speaker/toga.py -- $O/fig.json $O/body.npz $O/tunic.npz $O/mantle.npz 10 > $O/toga.log 2>&1
if grep -q "Traceback\|Error" $O/toga.log || [ ! $O/mantle.npz -nt $O/toga.begun ]; then tail -30 $O/toga.log; echo "FAILED toga"; exit 3; fi
cp $O/tunic.npz $O/tunic.fell.npz; cp $O/mantle.npz $O/mantle.fell.npz; mkdir -p $O/people/speaker; plainly people/speaker/wrist $O/wrist.npz $O/body.npz $O/tunic.fell.npz $O/mantle.fell.npz $O/wrist.npz; cp $O/wrist.npz $O/mantle.npz; plainly people/speaker/under $O/mantle.npz $O/mantle.npz $O/body.npz; plainly people/speaker/shoulder $O/mantle.npz $O/body.npz $O/tunic.fell.npz $O/mantle.npz; plainly people/speaker/under $O/mantle.npz $O/tunic.npz $O/mantle.npz $O/body.npz; grep -h "FOLD\|TUNIC\|FIRST\|THROWN" $O/people/speaker/shoulder.log $O/people/speaker/under.log
grep "TOGA\|ROUND\|MID" $O/toga.log; MANTLE=1
