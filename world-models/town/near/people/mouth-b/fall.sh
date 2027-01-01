# The wheelwright's apron, let fall over the tunic (make-person.sh reads this in): apron.npz beside tunic.npz, where own.py looks for it.
touch $O/apron.begun
NUMBA_NUM_THREADS=3 falls $(ls -d $HOME/.local/share/uv/python/cpython-3.11*/bin/python3.11 | head -1) people/$WHO/apron.py $O/fig.json $O/body.npz $O/tunic.npz $O/apron.npz > $O/apron.log 2>&1
if grep -q "Traceback\|Error" $O/apron.log || [ ! $O/apron.npz -nt $O/apron.begun ]; then tail -30 $O/apron.log; echo "FAILED apron"; exit 3; fi
grep "APRON\|LIFTED" $O/apron.log
mkdir -p $O/people/mouth-b; step people/mouth-b/tucked $O/tunic.npz $O/tunic.npz $O/apron.npz $O/tunic.npz; grep TUCKED $O/people/mouth-b/tucked.log