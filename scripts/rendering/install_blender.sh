#!/usr/bin/env bash
set -euo pipefail

archive_path="${1:?usage: install_blender.sh ARCHIVE_PATH INSTALL_DIR}"
install_dir="${2:?usage: install_blender.sh ARCHIVE_PATH INSTALL_DIR}"
expected_sha256="6a93f1316ea794dec3027129fbc05f48b368184be25a8f993dd0301a6020a204"

mkdir -p "$(dirname "$archive_path")" "$install_dir"

# Prefer Blender's official download mirror, then its official download host.
# Both downloads must match the exact pinned archive digest before extraction.
urls=(
  "https://mirror.blender.org/release/Blender5.2/blender-5.2.5-linux-x64.tar.xz"
  "https://download.blender.org/release/Blender5.2/blender-5.2.5-linux-x64.tar.xz"
)

downloaded=0
for url in "${urls[@]}"; do
  rm -f "$archive_path"
  echo "Downloading pinned Blender 5.2.5 from $url"
  if curl --retry 3 --retry-all-errors --retry-delay 3 --retry-max-time 150 --connect-timeout 20 --fail --location --silent --show-error "$url" -o "$archive_path"; then
    if printf '%s  %s\n' "$expected_sha256" "$archive_path" | sha256sum --check --status; then
      echo "Verified Blender archive SHA-256: $expected_sha256"
      downloaded=1
      break
    fi
    echo "Blender archive checksum mismatch from $url; refusing this file." >&2
  else
    echo "Blender download failed from $url; trying the next official host." >&2
  fi
done

if [[ "$downloaded" -ne 1 ]]; then
  echo "Could not obtain the exact pinned Blender 5.2.5 archive from official Blender hosts." >&2
  exit 1
fi

tar -xf "$archive_path" -C "$install_dir" --strip-components=1 --no-same-owner
test -x "$install_dir/blender"
version="$("$install_dir/blender" --version | sed -n '1p')"
if [[ "$version" != "Blender 5.2.5 LTS" ]]; then
  echo "Unexpected Blender version: $version" >&2
  exit 1
fi

rm -f "$archive_path"
echo "$version"
if [[ -n "${GITHUB_ENV:-}" ]]; then
  printf 'BLENDER_BIN=%s\n' "$install_dir/blender" >> "$GITHUB_ENV"
fi
