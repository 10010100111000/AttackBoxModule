#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
WORK_DIR="${RUNNER_TEMP:-/tmp}/permx-chamilo-deps"
rm -rf "$WORK_DIR"
git clone --depth 1 --branch v1.11.24 https://github.com/chamilo/chamilo-lms.git "$WORK_DIR"
cd "$WORK_DIR"
test "$(git rev-parse HEAD)" = "5add3c5cf3691da1590d7488ebdf934a2b32b9dc"
git apply "$ROOT_DIR/labs/permx/patches/0001-culqi-sdk-patch-1.3.5.patch"
composer update --no-scripts --no-dev --prefer-dist --no-interaction --no-progress
test -s composer.lock
install -D -m 0644 composer.lock "$ROOT_DIR/labs/permx/composer.lock"
echo "Resolved Chamilo v1.11.24 dependencies with Composer $(composer --version --no-ansi)"
sha256sum "$ROOT_DIR/labs/permx/composer.lock"
