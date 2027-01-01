# Blender 4.5 may abort as it quits, after all is written: a step is good when its log has no error and its file is new. step NAME FILE ARGUMENTS...; its log goes to $O
# Nobody is made who is not the person the town's plain figure is (check-plain.mjs): asked before their first cloth falls, by what person.json says, and of the file when it is packed. It stops there.
# The figure it goes by is the one the cloth falls on. LOOK=1 (make-plain.sh): only a look at a body, whose clothes are nobody's.
# TRIAL=1: it says so and goes on, for what is made on trial is not installed (seal.mjs).
alike() { [ -n "$LOOK" ] || LIKE=${LIKE:-${WHO:-talk-a}} node check-plain.mjs ${WHO:-talk-a} "$@" > $O/plain-$asked.log 2>&1 || { cat $O/plain-$asked.log; echo "FAILED check-plain, $asked"; [ -n "$TRIAL" ] || exit 3; }; }
step() { name=$1; made=$2; shift 2; touch $O/$name.begun
  ${NEAR_BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python} $name.py -- "$@" > $O/$name.log 2>&1
  if grep -q "Traceback\|Error" $O/$name.log || [ ! $made -nt $O/$name.begun ]; then tail -30 $O/$name.log; echo "FAILED $name"; exit 3; fi
  [ $name != pack ] || { asked=after; alike $made $3; }; }
# The same in plain Python: numba cannot compile inside Blender on every machine, so whatever lets a cloth fall runs outside it.
# Two cloths fall at once on a machine, whoever's they are: a third waits here for its turn.
plainly() { name=$1; made=$2; shift 2; touch $O/$name.begun
  if [ "$asked" != before ]; then asked=before; for a in "$@"; do case $a in *.json) alike $a; break ;; esac; done; fi
  falls $(ls -d $HOME/.local/share/uv/python/cpython-3.11*/bin/python3.11 | head -1) $name.py -- "$@" > $O/$name.log 2>&1
  if grep -q "Traceback\|Error" $O/$name.log || [ ! $made -nt $O/$name.begun ]; then tail -30 $O/$name.log; echo "FAILED $name"; exit 3; fi; }
falls() { slots=/tmp/my-site-heavy-locks; mkdir -p $slots
  command -v lockf > /dev/null || { "$@"; return; }
  wait_=0; while :; do for slot in fall fall2; do      # whichever is given back first
    lockf -k -s -t $wait_ $slots/$slot "$@"; rc=$?; [ $rc -eq 75 ] || return $rc; done; wait_=15; done; }
