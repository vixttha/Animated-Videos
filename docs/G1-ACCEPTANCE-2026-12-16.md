# G1 Acceptance — V20 Minimum Production Capability

**Status:** PASS — branch-level G1 acceptance  
**Repository:** `vixttha/Animated-Videos`  
**Branch:** `Production-Pipeline`  
**Accepted candidate:** `58a095633ae99b013c0e81da4207cf5c0a35278c`  
**Workflow:** [#49920702717](https://github.com/vixttha/Animated-Videos/actions/runs/49920702717)  
**Primary job:** `153858250165` — success  
**Fresh-runner job:** `153860227390` — success  
**Issue:** [#2 — V20 G1](https://github.com/vixttha/Animated-Videos/issues/2)

G1 verifies the bounded, reproducible BART → Blender → FFmpeg software pipeline. It does not certify production assets, printability, artistic quality, a finished film, or G2 capability.

## Final acceptance matrix

| Criterion | Result | Evidence |
|---|---|---|
| G1-AC01 — Exact owner-authorized branch, baseline, scope, and rights preflight | PASS | Dedicated `Production-Pipeline` branch; owner-authorized scope and history retained; no main write |
| G1-AC02 — Pinned BART, Python, Blender, FFmpeg source/action revisions; tests; no external FFmpeg libraries | PASS | BART consumer `fae54ebc84eddf921277b92e5afb9b2305bc9f41`; upstream `e0e887a5e991a7a6ed7597e4a36dd47a49cd8ccb`; Python 3.12.16; Blender 5.2.5 checksum; signed FFmpeg 9.1; 67 BART tests and 27 focused tests |
| G1-AC03 — BART cube creation and original preservation | PASS | BART create receipt; original STL SHA-256 preserved |
| G1-AC04 — Inspect/repair receipts and before/after comparison without false improvement claim | PASS | Original and repair candidate receipts; identical SHA-256; `improvement_claimed: false` |
| G1-AC05 — Independent Blender geometry and dimensions validation | PASS | Cube extent 1×1×1, centered at origin; scene report |
| G1-AC06 — Native scene and 24-frame rotation; 0°/90° keyframes; linear interpolation | PASS | Scene report; keyframes at frames 1 and 24; linear interpolation verified |
| G1-AC07 — Time, memory, disk and aggregate runner budget | PASS | Primary elapsed 67.11 seconds; peak child RSS 323.35 MiB; 91,066,945,536 bytes free after setup; all seven workflow wall durations total 12.17 minutes against 120-minute ceiling |
| G1-AC08 — Exactly 24 valid 640×360 RGB 8-bit PNG frames | PASS | 24 frames; PNG profile validation; all files present |
| G1-AC09 — Per-frame hashes and canonical input fingerprint | PASS | 24 SHA-256 records; manifest fingerprint `fe0454e00b1707f1e98487ce14c3254026bb0909dcb41c4fa5a5b06cb2eaaf22` |
| G1-AC10 — Regenerate frames 5, 12, 19; preserve other 21 hashes | PASS | Recovery receipt confirms exactly `[5, 12, 19]`; 21 retained hashes unchanged |
| G1-AC11 — Reject intentionally mismatched manifest fingerprint | PASS | `mismatched_fingerprint_rejected: true` |
| G1-AC12 — MP4 assembly with LGPL-only minimal FFmpeg and lossless temporary PPM P6 inputs | PASS | 24 PPM records; exact RGB payload; FFmpeg 9.1 configured with `--disable-zlib`, `--disable-gpl`, `--disable-nonfree`, `--disable-everything`; no `--enable-lib*` |
| G1-AC13 — FFprobe metadata and full decode | PASS | MPEG-4 Part 2; 640×360; 24/1 FPS; 24 frames; 1.0 second; full decode passed |
| G1-AC14 — Actual test playback and representative-frame review; no artistic overclaim | PASS | Full MP4 decode; frames 1, 12 and 24 extracted from the MP4 and visually reviewed; explicitly not artistic/production acceptance |
| G1-AC15 — Fresh sequential runner reproduction within RGB tolerance | PASS | 24 frames compared; mean absolute RGB difference `1.1347130768828922e-08` (limit `0.00392156862745098`); 100% channels within 3/255 (minimum 99%) |
| G1-AC16 — Durable source, manifests, receipts, summary evidence preserved | PASS | Candidate and reports retained on branch; primary artifact `g1-reference` and clean-runner artifact `g1-reproduction-receipt` uploaded; seven-day expiry |
| G1-AC17 — Producer checks, structured validation, same-agent adversarial audit | PASS | 67 + 27 tests; manifest/frame/PPM/video hash reconciliation; configuration/license audit; source/runner/artifact review documented below |
| G1-AC18 — No unauthorized writes, spending, external changes, scope expansion, merge or publication | PASS | Only `Production-Pipeline` updated; `main` remained `9335fdf77d64a466bb684d3ecc84234562f41ade`; no PR, merge, release, G2, paid runner, or external repository write |

## Independent evidence reconciliation

- All 24 artifact PNG SHA-256 values independently matched the uploaded `frame-hashes.json`.
- All 24 PPM P6 intermediates were independently reconstructed from the artifact PNG RGB bytes. Every reconstructed PPM SHA-256 and byte count matched `ppm-conversion.json`.
- The MP4 SHA-256 independently matched `primary-report.json`.
- The manifest fingerprint independently matched the primary report fingerprint.
- The FFmpeg license receipt normalizes to an LGPL 2.1-or-later notice. No GPL-only or nonfree declaration was present.
- The recorded FFmpeg configuration explicitly disables zlib, GPL and nonfree features and does not enable external codec libraries.
- The artifact ZIP contains no PPM intermediates and no FFmpeg binaries. PPM files are temporary runner inputs and were removed after successful full decode.
- The clean-runner comparison receipt reports `passed: true`; all 24 frames are within the declared tolerance.
- MP4 metadata was independently checked with FFprobe. Representative MP4 frames were extracted and visually reviewed.
- The BART repair candidate is byte-identical to the original fixture; the report correctly makes no improvement claim.
- Artifact contents were inspected; no undocumented production-readiness or artistic-quality claim is made.

## Same-agent adversarial audit

The same agent performed Head → Worker → Validate → Internal Auditor → Head in a single lane.

1. **Architecture:** no new external Python package, FFmpeg codec library, system codec dependency, zlib-linked FFmpeg component, or paid service was introduced. Python's existing standard-library zlib decodes the PNGs; FFmpeg receives PPM P6.
2. **PNG/PPM correctness:** RGB8 only; dimensions bounded and pinned; chunk CRCs checked; PNG filters 0–4 handled; malformed profiles, transparency, CRC mismatch, invalid filters, truncated/trailing data rejected; exact RGB payload checked before atomic PPM output.
3. **License:** multiline whitespace-normalized FFmpeg `-L` verification accepts LGPL 2.1-or-later and rejects GPL/nonfree declarations; signed FFmpeg 9.1 source verified; no FFmpeg binary redistributed.
4. **Pipeline:** BART receipts, original preservation, scene geometry, keyframes, frame inventory, hashes, selective recovery, manifest mismatch rejection, PPM hashes, MP4 metadata, full decode and fresh-runner reproduction all reconciled.
5. **Preservation:** PolyForm Strict `LICENSE.md` and its SHA-256 remain intact; SHA256SUMS entries for current source, tests, documentation and license all verify.
6. **Authority:** no main merge, PR, release, G2, final-film render, external repository mutation, spending, or scope expansion occurred.

**Unresolved G1 findings:** none.

## Retained artifacts

- Workflow: [#49920702717](https://github.com/vixttha/Animated-Videos/actions/runs/49920702717)
- Primary artifact: `g1-reference` (24 PNGs, MP4, manifest, reports, FFmpeg configure/build/license receipts), artifact ID `17056107241`.
- Reproduction artifact: `g1-reproduction-receipt`, artifact ID `17056821057`.
- Both GitHub Actions artifacts expire 2026-12-23 UTC; repository source, documentation, and SHA256 inventory remain on the branch.

## Boundary after acceptance

G1 is accepted on `Production-Pipeline` only. The accepted candidate is not merged to `main`, not released, and does not authorize G2 or final creative rendering. The V20 design, PolyForm Strict license, no-external-library architecture, pinned toolchain, and all scope boundaries remain unchanged. Issue #2 remains open for the separate integration/merge review decision.
