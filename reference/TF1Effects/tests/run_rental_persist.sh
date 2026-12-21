#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cc -std=c99 -Wall -Wextra -Werror -DTF1_HOST_TEST -Iinclude src/tf1_rental_persist.c tests/test_rental_persist.c -o "$tmp/test"
(cd "$tmp" && ./test)
