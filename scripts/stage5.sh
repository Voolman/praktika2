#!/usr/bin/env sh
set -eu
BASE_DIR=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
for PACKAGE in A LIBRARY E; do
  echo "=== $PACKAGE: ASCII ==="
  "$BASE_DIR/run.sh" --package "$PACKAGE" \
    --test-repo "$BASE_DIR/testdata/graph.json" --ascii
  echo "=== $PACKAGE: PlantUML ==="
  "$BASE_DIR/run.sh" --package "$PACKAGE" \
    --test-repo "$BASE_DIR/testdata/graph.json" --format plantuml
done
