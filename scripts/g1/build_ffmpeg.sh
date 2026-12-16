#!/usr/bin/env bash
set -euo pipefail

PREFIX="${RUNNER_TEMP}/ffmpeg-install"
WORK="${RUNNER_TEMP}/ffmpeg-build"
mkdir -p "$WORK" "$PREFIX"
cd "$WORK"

curl --fail --location --silent --show-error https://ffmpeg.org/ffmpeg-devel.asc -o ffmpeg-devel.asc
FPR="$(gpg --with-colons --import-options show-only --import ffmpeg-devel.asc 2>/dev/null | awk -F: '$1=="fpr" {print $10; exit}')"
test "$FPR" = "FCF986EA15E6E293A5644F10B4322F04D67658D8"
gpg --batch --import ffmpeg-devel.asc
curl --fail --location --silent --show-error https://ffmpeg.org/releases/ffmpeg-9.1.tar.xz -o ffmpeg-9.1.tar.xz
curl --fail --location --silent --show-error https://ffmpeg.org/releases/ffmpeg-9.1.tar.xz.asc -o ffmpeg-9.1.tar.xz.asc
gpg --batch --verify ffmpeg-9.1.tar.xz.asc ffmpeg-9.1.tar.xz
FFMPEG_SOURCE_SHA256="$(sha256sum ffmpeg-9.1.tar.xz | awk '{print $1}')"
tar -xf ffmpeg-9.1.tar.xz
cd ffmpeg-9.1
CONFIGURE=(
  ./configure
  --prefix="$PREFIX"
  --disable-debug
  --disable-doc
  --disable-ffplay
  --disable-network
  --disable-autodetect
  --disable-x86asm
  --disable-everything
  --disable-gpl
  --disable-nonfree
  --enable-ffmpeg
  --enable-ffprobe
  --enable-avformat
  --enable-avcodec
  --enable-avutil
  --enable-avfilter
  --enable-swscale
  --enable-protocol=file
  --enable-demuxer=image2
  --enable-demuxer=mov
  --enable-decoder=png
  --enable-decoder=mpeg4
  --enable-parser=mpeg4video
  --enable-encoder=mpeg4
  --enable-muxer=mp4
  --enable-muxer=null
  --enable-filter=format
  --enable-filter=scale
)
CONFIGURE_TEXT="${CONFIGURE[*]}"
"${CONFIGURE[@]}"
printf '%s\n' "$CONFIGURE_TEXT" > "$WORK/ffmpeg-configure.txt"
make -j2
make install
"$PREFIX/bin/ffmpeg" -version | head -n 3
"$PREFIX/bin/ffmpeg" -encoders | grep -E '(^| )mpeg4( |$)'
"$PREFIX/bin/ffmpeg" -buildconf > "$WORK/ffmpeg-buildconf.txt"
if grep -Eq -- '--enable-gpl|--enable-nonfree' "$WORK/ffmpeg-buildconf.txt"; then
  echo 'Unexpected GPL or nonfree FFmpeg build flag.' >&2
  exit 1
fi
"$PREFIX/bin/ffmpeg" -L > "$WORK/ffmpeg-license.txt"
grep -q 'GNU Lesser General Public License' "$WORK/ffmpeg-license.txt"
if grep -q 'GNU General Public License version 2 or later' "$WORK/ffmpeg-license.txt"; then
  echo 'Unexpected GPL license declaration in minimal FFmpeg build.' >&2
  exit 1
fi
echo "FFMPEG_SOURCE_SHA256=$FFMPEG_SOURCE_SHA256" >> "$GITHUB_ENV"
echo "FFMPEG_BIN=$PREFIX/bin/ffmpeg" >> "$GITHUB_ENV"
echo "FFPROBE_BIN=$PREFIX/bin/ffprobe" >> "$GITHUB_ENV"
echo "FFMPEG_CONFIGURE=$CONFIGURE_TEXT" >> "$GITHUB_ENV"
echo "FFMPEG_BINARY_SHA256=$(sha256sum "$PREFIX/bin/ffmpeg" | awk '{print $1}')" >> "$GITHUB_ENV"
echo "FFPROBE_BINARY_SHA256=$(sha256sum "$PREFIX/bin/ffprobe" | awk '{print $1}')" >> "$GITHUB_ENV"
echo "$PREFIX/bin" >> "$GITHUB_PATH"
