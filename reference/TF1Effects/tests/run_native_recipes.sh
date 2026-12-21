#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
if [ "$#" -ne 1 ]; then
  echo "Usage: ./tests/run_native_recipes.sh /path/to/original/libduel_eng.prx" >&2
  exit 2
fi
binary="$(mktemp /tmp/tf1_native_recipes.XXXXXX)"
trap 'rm -f "$binary"' EXIT
cc -std=gnu99 -O2 -Wall -Wextra -Werror -DTF1_HOST_TEST -DTF1_DYNAMIC_CARDS \
  -Iinclude src/tf1_native_recipes.c tests/test_native_recipes.c -o "$binary"
"$binary" "$1"
"$binary" "$1" --ritual-only
