#!/usr/bin/env bash
# Use disposable images for both legacy refusal and v4 recovery.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
python3 "$ROOT/tests/test_crypt_retirement.py" "${1:-${CRYPT_IMAGE:-$ROOT/mellivora.img}}"
exec python3 "$ROOT/tests/test_crypt_v4.py" "${1:-${CRYPT_IMAGE:-$ROOT/mellivora.img}}"
