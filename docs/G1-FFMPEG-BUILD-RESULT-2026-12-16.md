# G1 FFmpeg 9.1 build result — 2026-12-16

**Workflow:** https://github.com/vixttha/Animated-Videos/actions/runs/49907081410  
**Commit:** `162d1e918b29b261c97f7898f4e0e1c867aec3eb`  
**Conclusion:** Failed during FFmpeg post-build validation. The new owner-authorized workflow execution is consumed.

## Verified results

| Stage | Result |
|---|---|
| Pinned BART checkout and installation | PASS |
| BART compile checks | PASS |
| Complete BART unit suite | PASS — 67 tests |
| Blender 5.2.5 official archive SHA-256 | PASS |
| FFmpeg 9.1 official source PGP signature | PASS |
| FFmpeg 9.1 configure/build/install | PASS |
| FFmpeg MPEG-4 Part 2 encoder presence | PASS |
| FFmpeg LGPL post-build text guard | FAIL |
| FFmpeg PNG decoder availability | NOT ENABLED — configure warning |
| BART asset pipeline and Blender scene rendering | NOT RUN |
| MP4 assembly and full decode | NOT RUN |
| Selective recovery | NOT RUN |
| Fresh-runner reproduction | SKIPPED because primary job failed |

## Immediate failure: LGPL text guard

The build script executes:

```bash
"$PREFIX/bin/ffmpeg" -L > "$WORK/ffmpeg-license.txt"
grep -q 'GNU Lesser General Public License' "$WORK/ffmpeg-license.txt"
```

The upstream FFmpeg 9.1 `show_license()` implementation splits this phrase across a newline:

- `GNU Lesser General Public`
- `License as published by ...`

The exact contiguous grep cannot match this valid LGPL 2.1 notice. The build itself had already compiled and installed FFmpeg 9.1; the guard caused the step to exit. This should be corrected with a whitespace/newline-tolerant check, not by removing license verification.

Upstream source: https://github.com/FFmpeg/FFmpeg/blob/n9.1/fftools/opt_common.c#L79-L145

## Additional latent blocker: PNG decoder omitted

The configure output warned:

```
WARNING: Disabled png_decoder because some selected dependency is unsatisfied: inflate_wrapper
```

FFmpeg n9.1 upstream declares:

- `inflate_wrapper_deps="zlib"` in configure.
- `png_decoder_select="inflate_wrapper"` in configure.

Sources:
- https://github.com/FFmpeg/FFmpeg/blob/n9.1/configure#L3049
- https://github.com/FFmpeg/FFmpeg/blob/n9.1/configure#L3243

The current build uses `--disable-autodetect`, `--disable-everything`, and the approved no-external-library boundary, so zlib was not enabled. Consequently, even after repairing the LGPL text guard, this binary cannot decode the PNG sequence currently supplied to FFmpeg.

## Proposed correction preserving the existing boundary — not applied

Do not silently enable zlib, because that would change the approved no-external-library constraint.

Instead:
1. Keep Blender's validated PNG frames as the authoritative 24-frame artifacts.
2. Add a narrowly scoped Python-standard-library PNG decoder/row-unfilter step that converts those RGB 8-bit frames losslessly to temporary PPM (P6) files.
3. Enable FFmpeg's built-in PPM decoder with the existing image2 demuxer. Upstream n9.1 maps the `.ppm` extension to PPM in `libavformat/img2.c` and builds the PPM decoder from `pnmdec.o pnm.o`.
4. Feed the PPM intermediates to FFmpeg for MPEG-4 Part 2 encoding; do not upload or commit the intermediates.
5. Make the LGPL text check whitespace/newline tolerant while retaining GPL/nonfree rejection checks.
6. Add focused tests for PNG filters 0–4, RGB preservation, PPM dimensions, and the no-zlib FFmpeg configuration before another hosted run.

PPM source references:
- https://github.com/FFmpeg/FFmpeg/blob/n9.1/libavformat/img2.c#L39-L43
- https://github.com/FFmpeg/FFmpeg/blob/n9.1/libavcodec/Makefile#L648

This is a proposal only. It does not alter the approved implementation or dependency boundary.

## Stop decision

The owner-authorized workflow passed BART and Blender setup but failed FFmpeg validation. No render or encode was performed. Preserve the result; do not mark G1 passed. The current authorization is consumed. Any further code changes and workflow execution require fresh explicit owner approval. No merge, release, G2, or creative film rendering is authorized.
