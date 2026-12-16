#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd -- "${SCRIPT_DIR}/../.." && pwd)"
BART_ROOT="${REPO_ROOT}/vendor/BART"

for required in pyproject.toml tests/test_release_approval.py scripts/verify_release_approval.py; do
  if [[ ! -f "${BART_ROOT}/${required}" ]]; then
    printf 'Required pinned BART file is missing: %s\n' "${BART_ROOT}/${required}" >&2
    exit 1
  fi
done

printf 'Running the pinned BART test suite from its repository root: %s\n' "${BART_ROOT}"
(
  cd "${BART_ROOT}"
  python -m unittest discover -s tests -p 'test_*.py' -v
)
