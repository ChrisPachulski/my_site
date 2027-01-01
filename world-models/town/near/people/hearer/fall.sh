# The hearer's tunic falls with the bench he sits down on. make-person.sh reads this after its own, which is of no use to him; hd-fall.sh with ONLY=1 makes this one alone.
# He is built with TUNIC_TRIS=16000: with 10,800 the folds of his back lay in large flat pieces.
mkdir -p $O/people/hearer; plainly people/hearer/sit $O/tunic.npz $I/data $O/fig.json $O/tunic.npz 8; cp $O/tunic.npz $O/tunic-fell.npz
plainly people/hearer/laid $O/tunic.npz $O/fig.json $O/body.npz $O/tunic.npz $O/tunic.npz
