# His mantle, over his tunic drawn smooth (under.py says why). Made without MANTLE=1, which would let another fall first for nothing; with FALLEN=1 this is not read, and MANTLE=1 has to be said:
#   WHO=chat-a hd-person.sh                       all of him          WHO=chat-a MANTLE=1 FALLEN=1 hd-person.sh          in the cloths that fell last
$(ls -d $HOME/.local/share/uv/python/cpython-3.11*/bin/python3.11 | head -1) people/chat-a/under.py $O/tunic.npz $O/body.npz $O/under.npz 400 0.070 > $O/under.log 2>&1 || { cat $O/under.log; echo "FAILED under"; exit 3; }
export LOOSE=0.026 SLACK=0.20
plainly mantle $O/mantle.npz $O/fig.json $O/body.npz $O/under.npz $O/mantle.npz 8.5
MANTLE=1
