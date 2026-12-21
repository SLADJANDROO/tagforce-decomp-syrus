#!/usr/bin/env bash
# Isolated Dian Keto runtime-context probe: exact example + explicit feature flags.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p cards/4348
cp examples/5G5_0_4348/effect.lua cards/4348/effect.lua
flags=(
  LUA_ENGINE=1 LUA_MINIMAL_TEST=1 LUA_NATIVE_V2=1
  LUA_RUNTIME_CTX=1 LUA_COST_V1=0
  ACTIVE_CARD_IDS= ACTIVE_NEW_CARD_IDS=
  CARD_DB_ENABLE=1 DYNAMIC_CARDS=1 NATIVE_RECIPES=1
  RENTAL_PERSIST=1 NATIVE_ARCHETYPES=1
  IMAGE_NEW_CARD_DONOR=1 IMAGE_PROBE=1
  GRAPHICS_RAM_ALIAS=1 GRAPHICS_IO=1
  THUMBNAIL_DONOR=1 THUMB_DIRECT_GIM=1
  EXTERNAL_GIM_PREFLIGHT=1 GRAPHICS_DIRECT_GIM=1
  PADDING_SIZE=0x400000
)
make "${flags[@]}" clean
make "${flags[@]}" package
cfg=build/.tf1-psp-build-config
if [[ ! -f "$cfg" ]] || ! grep -q -- '-DTF1_LUA_RUNTIME_CTX' "$cfg"; then
  echo "ERROR: PSP build flags do not prove TF1_LUA_RUNTIME_CTX is enabled" >&2
  exit 1
fi
cmp examples/5G5_0_4348/effect.lua release/PSP/PLUGINS/TF1Effects/cards/4348/effect.lua
echo '5G5.2 verified: runtime flag present, packaged Lua matches canonical test script.'
echo 'Install release/PSP/PLUGINS/TF1Effects/TF1Effects.prx and cards/4348/effect.lua.'
