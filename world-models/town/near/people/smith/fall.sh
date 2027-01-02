# The smith's tunic gathered at the nape and his apron let fall over it, both as the other smith's are (people/talk-b): make-person.sh reads this in. apron.npz lies beside tunic.npz, where own.py looks for it.
mkdir -p $O/people/talk-b; plainly people/talk-b/nape $O/tunic.npz $I/data $O/fig.json $O/tunic.npz 8
touch $O/apron.begun
NUMBA_NUM_THREADS=3 falls $(ls -d $HOME/.local/share/uv/python/cpython-3.11*/bin/python3.11 | head -1) people/talk-b/apron.py $O/fig.json $O/body.npz $O/tunic.npz $O/apron.npz > $O/apron.log 2>&1
if grep -q "Traceback\|Error" $O/apron.log || [ ! $O/apron.npz -nt $O/apron.begun ]; then tail -30 $O/apron.log; echo "FAILED apron"; exit 3; fi
grep "APRON\|LIFTED" $O/apron.log
