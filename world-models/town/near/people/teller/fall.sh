# The teller's tunic falls as his neighbour's does, with the bench he sits down on (people/hearer). make-person.sh reads this after its own, which is of no use to him; hd-fall.sh with ONLY=1 makes this one alone.
# He is built with TUNIC_TRIS=16000, as his neighbour is.
mkdir -p $O/people/hearer; plainly people/hearer/sit $O/tunic.npz $I/data $O/fig.json $O/tunic.npz 8; cp $O/tunic.npz $O/tunic-fell.npz
plainly people/hearer/laid $O/tunic.npz $O/fig.json $O/body.npz $O/tunic.npz $O/tunic.npz
