# make-person.sh reads this in when her tunic has fallen: it falls again, gathered at the nape; then the head cloth over it, and the girdle's hold.
mkdir -p $O/people/knot-c; plainly people/knot-c/nape $O/tunic.npz $I/data $O/fig.json $O/tunic.npz 8
plainly people/knot-c/drape $O/veil.npz $O/fig.json $O/body.npz $O/tunic.npz $O/veil.npz
step people/knot-c/untangled $O/veil.npz $O/body.npz $O/tunic.npz $O/veil.npz
