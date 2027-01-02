# His mantle, and what it needs first (under.py says what). Made without MANTLE=1, which would let another fall first for nothing; with FALLEN=1 this is not read, and MANTLE=1 has to be said:
#   WHO=chat-a hd-person.sh                       all of him          WHO=chat-a MANTLE=1 FALLEN=1 hd-person.sh          in the cloths that fell last
$(ls -d $HOME/.local/share/uv/python/cpython-3.11*/bin/python3.11 | head -1) people/chat-a/under.py $O/tunic.npz $O/body.npz $O/tunic-fell.npz $O/under.npz $O/held.npz > $O/under.log 2>&1 || { cat $O/under.log; echo "FAILED under"; exit 3; }
export LOOSE=0.026 SLACK=0.20
plainly mantle $O/mantle.npz $O/fig.json $O/held.npz $O/under.npz $O/mantle.npz 8.5
$(ls -d $HOME/.local/share/uv/python/cpython-3.11*/bin/python3.11 | head -1) people/chat-a/tucked.py $O/tunic.npz $O/mantle.npz $O/body.npz > $O/tucked.log 2>&1 || { cat $O/tucked.log; echo "FAILED tucked"; exit 3; }
MANTLE=1
