#!/bin/bash
# assets/build/*.glb -> assets/*.glb (webp 질감, meshopt)
cd "$(dirname "$0")/.."; G=preview/node_modules/.bin/gltf-transform
for f in abalone sora diver rocks gamtae mojaban urchin jaridom tewak bitchang; do
  s=1024; case $f in sora|jaridom|tewak) s=512;; gamtae) s=768;; esac
  $G optimize assets/build/$f.glb assets/$f.glb --compress meshopt --texture-compress webp --texture-size $s --simplify false --join false --flatten false --palette false --instance false --prune true > /tmp/gt_$f.log 2>&1 || tail -3 /tmp/gt_$f.log
done
ls -l assets/*.glb | awk '{print $5,$9; s+=$5} END {print s}'
