#!/bin/sh
# Package the VS Code extension. This is the one release artifact whose build
# uses Node; Phyx itself never does.
#
#   scripts/package-vsix.sh
#
# Output: out/vsix/phyx-<version>.vsix
set -eu

. "$(dirname -- "$0")/lib.sh"

: "${npm_config_cache:=${TMPDIR:-/tmp}/phyx-npm-cache}"
export npm_config_cache

dir="$ROOT/editors/vscode"
version=$(sed -n 's/.*"version": *"\([^"]*\)".*/\1/p' "$dir/package.json" | head -1)
[ -n "$version" ] || die "cannot read version from $dir/package.json"

(cd "$dir" && npm install --no-audit --no-fund)
(cd "$dir" && npm test)
(cd "$dir" && npm run package)
printf 'packaged %s\n' "$OUT_DIR/vsix/phyx-$version.vsix"
