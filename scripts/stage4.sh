#!/usr/bin/env sh
set -eu
BASE_DIR=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
"$BASE_DIR/run.sh" --package A --test-repo "$BASE_DIR/testdata/graph.json" \
  --max-depth 5 --install-order
"$BASE_DIR/run.sh" --package requests --version 2.32.3 \
  --max-depth 1 --install-order
