# The young player's tunic falls with the stool he sits down on (people/player-b/stool.py), and is laid on it as the hearer's is on his bench. make-person.sh reads this after its own, which is of no use to him.
# He is built with TUNIC_TRIS=16000, as the two on the bench are.
mkdir -p $O/people/player-b $O/people/hearer; plainly people/player-b/stool $O/tunic.npz $I/data $O/fig.json $O/tunic.npz 8; cp $O/tunic.npz $O/tunic-fell.npz
plainly people/hearer/laid $O/tunic.npz $O/fig.json $O/body.npz $O/tunic.npz $O/tunic.npz
plainly people/player-b/clear $O/tunic.npz $O/tunic.npz $O/tunic.npz $O/tunic-fell.npz -0.312 1.285 0.221 0.30
