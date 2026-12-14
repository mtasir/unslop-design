#!/usr/bin/env bash
set -euo pipefail
TARGET="${1:-all}"
DEST="${2:-.}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 "$SCRIPT_DIR/../cli/unslop.py" install --target "$TARGET" --dest "$DEST" --with-tokens
