#!/usr/bin/env bash
# The standard release retires experimental volume encryption. Exercise the
# refusal path on disposable images, including the exact legacy cipher marker.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
exec python3 "$ROOT/tests/test_crypt_retirement.py" "${1:-${CRYPT_IMAGE:-$ROOT/mellivora.img}}"
