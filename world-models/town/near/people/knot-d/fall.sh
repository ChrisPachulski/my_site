# After his tunic has fallen: it is laid over his shoulders beside the slit. make-person.sh reads this; by hand, for a tunic that fell before, TUNIC and BODY are enough.
TUNIC=$O/tunic.npz BODY=$O/body.npz $(ls -d $HOME/.local/share/uv/python/cpython-3.11*/bin/python3.11 | head -1) people/$WHO/loosen.py || exit 3
