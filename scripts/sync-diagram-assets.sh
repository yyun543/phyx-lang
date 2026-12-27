#!/bin/sh
# Copy the exported diagram SVGs into the documentation assets.
#
#   scripts/sync-diagram-assets.sh
set -eu

. "$(dirname -- "$0")/lib.sh"

src="$ROOT/lang/docs/diagrams/svg"
dst="$ROOT/lang/docs/assets/diagrams"

[ -d "$src" ] || die "diagram export directory not found: $src"
mkdir -p "$dst"
for f in "$src"/*.svg; do
  [ -f "$f" ] || continue
  cp "$f" "$dst/$(basename -- "$f")"
done

printf 'synced %s diagram SVGs into %s\n' "$(find "$dst" -name '*.svg' | wc -l | tr -d ' ')" "$dst"
