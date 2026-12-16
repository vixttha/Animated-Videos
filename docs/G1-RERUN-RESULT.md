# G1 authorized rerun — result

**Workflow:** https://github.com/vixttha/Animated-Videos/actions/runs/49904362891  
**Commit:** `359d92bad0be8d0b3e07e257f048a30fdd67d8c8`  
**Branch:** `Production-Pipeline`  
**Conclusion:** Failed at BART test discovery. The one authorized rerun is consumed.

## Verified execution

| Stage | Result |
|---|---|
| Production-Pipeline checkout | PASS |
| Exact BART consumer snapshot checkout | PASS |
| Python 3.12.16 setup | PASS |
| BART 0.0.3 wheel build and installation | PASS |
| BART CLI version | PASS |
| BART test discovery | FAIL — 63 discovered; 62 passed; one import error |
| Blender download and checksum verification | NOT RUN |
| FFmpeg 9.1 source build and signature verification | NOT RUN |
| BART asset create / inspect / repair / convert | NOT RUN |
| Blender scene construction and frame rendering | NOT RUN |
| FFmpeg encoding and full decode | NOT RUN |
| Selective frame recovery | NOT RUN |
| Fresh-runner reproduction | SKIPPED because primary job failed |

## Confirmed root cause

The failing test is `vendor/BART/tests/test_release_approval.py`. It imports `scripts.verify_release_approval`. Both the test and implementation file exist in the pinned BART consumer snapshot:

- `vendor/BART/tests/test_release_approval.py`
- `vendor/BART/scripts/verify_release_approval.py`

The consumer workflow launched test discovery from the outer Animated-Videos repository root with `python -m unittest discover -s vendor/BART/tests`. The nested BART repository root was not added to Python's import path, so the BART-local `scripts.verify_release_approval` module could not be resolved. This is a consumer test-harness working-directory/import-path defect, not evidence of a defect in the release-approval implementation.

## Smallest proposed correction — not applied

For a future, separately authorized execution, run discovery from the BART root:

```bash
cd vendor/BART
python -m unittest discover -s tests -p 'test_*.py' -v
```

An explicit `PYTHONPATH=vendor/BART` is an alternative. Preserve the test; do not skip or weaken it.

## Stop decision

The owner authorized exactly one additional workflow execution. It has completed and failed at test discovery. No automatic retry, further workflow execution, Blender/FFmpeg work, main merge, release, or publication is authorized. Any further run requires new explicit owner approval.
