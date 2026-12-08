#!/bin/bash
# meshopt dla sekcji rundy 5: tools/opt5.sh nazwa [nazwa...]
cd "$(dirname "$0")/.."
for n in "$@"; do
  for f in "$n" "${n}_ctx"; do
    [ -f /tmp/r5/$f.glb ] && npx --yes @gltf-transform/cli@4 meshopt /tmp/r5/$f.glb app/models/$f.glb >/dev/null 2>&1 && ls -la app/models/$f.glb | awk '{print $5, $9}'
  done
done
exit 0
