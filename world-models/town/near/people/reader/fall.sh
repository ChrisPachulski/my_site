# The reader's tunic again, gathered at the nape, and his cloak again, with the book in its way (make-person.sh reads this in).
mkdir -p $O/people/reader
plainly people/reader/nape $O/tunic.npz $I/data $O/fig.json $O/tunic.npz 8
plainly people/reader/cloak $O/mantle.npz $O/fig.json $O/body.npz $O/tunic.npz $O/mantle.npz 8.5
grep -h "GATHERED\|PIERCED\|BOOK" $O/people/reader/*.log
