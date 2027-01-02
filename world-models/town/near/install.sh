# The only way into public/world/near: sh world-models/town/near/install.sh WHO [FOLDER], on a machine with git, magick, avifdec and avifenc. FOLDER, hd-out/WHO if it is not said, has near/WHO.near and sheets/ as make-person.sh left them.
# It refuses a trial, what no gate has passed, tools that are not those of the tag, a file the lead has not looked at ("seen"), somebody nobody has timed (person.json, "cost"), more than 800 kB and more than 1.2 ms at any of the distances (seal.mjs). The pictures go in
# without what a camera or a program writes beside them, so that nothing takes it out afterwards and breaks their sums. Nothing is put there before all of it is right.
# KEEP=1: who was accepted before there were gates, made by the frozen tools since or, with BEFORE=1 in seal.mjs's "made", by scripts of their own. Their pictures stay as they are, if the .near there has the shape that was made in FOLDER.
WHO=${1:?WHO}; export KEEP; cd "$(git rev-parse --show-toplevel)" || exit 2
FROM=${2:-hd-out/$WHO}; T=world-models/town/near; N=public/world/near
node $T/seal.mjs fit $WHO $FROM/near/$WHO.near $FROM/sheets || exit 3
node $T/check-plain.mjs $WHO $FROM/near/$WHO.near $FROM/sheets || exit 3
node $T/check-skin.mjs $WHO $FROM/near/$WHO.near || exit 3
W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
if [ -n "$KEEP" ]; then
  node $T/seal.mjs same $N/$WHO.near $FROM/near/$WHO.near || exit 3
  cp $N/$WHO-*.avif $W/ || exit 3
else
  q() { avifenc --ignore-exif --ignore-xmp --ignore-profile "$@" > $W/log 2>&1 || { cat $W/log; exit 3; }; }
  q -s 2 -q 42 $FROM/sheets/cloth.png $W/$WHO-cloth.avif
  q -q 42 -y 444 $FROM/sheets/cloth-n.png $W/$WHO-cloth-n.avif
  q -q 48 $FROM/sheets/skin.png $W/$WHO-skin.avif
  q -q 42 -y 444 $FROM/sheets/skin-n.png $W/$WHO-skin-n.avif
fi
node $T/seal.mjs put $WHO $FROM/near/$WHO.near $W "$PWD/$N" || exit 3
# the light body, by which they are seen from far off, out of the very files that go in (light.mjs; needs magick and avifdec too): both go in, or neither
FOLDER=$W node $T/light.mjs $W/light $WHO && cp $W/light/$WHO.light $W/ || exit 3
# and from how far off each of their pictures may be a smaller one (sizes.mjs). Where nobody can tell the light body from the whole one is measured in the town afterwards (set-look.mjs): until then the seals refuse them
FOLDER=$W node $T/sizes.mjs --write $WHO || exit 3
mkdir -p $N; cp $W/$WHO.near $W/$WHO-*.avif $W/$WHO.light $N/; ls -l $N/$WHO*
