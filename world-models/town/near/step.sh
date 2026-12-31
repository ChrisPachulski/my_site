# Blender 4.5 may abort as it quits, after all is written: a step is good when its log has no error and its file is new. step NAME FILE ARGUMENTS...; its log goes to $O
step() { name=$1; made=$2; shift 2; touch $O/$name.begun
  /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python $name.py -- "$@" > $O/$name.log 2>&1
  if grep -q "Traceback\|Error" $O/$name.log || [ ! $made -nt $O/$name.begun ]; then tail -30 $O/$name.log; echo "FAILED $name"; exit 3; fi; }
