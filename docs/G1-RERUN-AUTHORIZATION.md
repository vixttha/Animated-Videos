# G1 rerun authorization — 2026-12-16

The owner explicitly authorized exactly **one additional G1 workflow execution** after reviewing the initial setup-only failure.

- Repository: `vixttha/Animated-Videos`
- Branch: `Production-Pipeline`
- Previous attempt: https://github.com/vixttha/Animated-Videos/actions/runs/49901584819
- Previous failure: `actions/setup-python` rejected the unsupported `cache: false` input after Python 3.12.16 installed. BART tests and all downstream work were skipped.
- Correction verified before authorization: the unsupported input is absent from both setup-python steps. Caching remains disabled by omission.
- Trigger: one deliberate commit beginning `[run-g1]` that changes `scripts/g1/**`.
- Execution: one sequential primary job followed by one clean-reproduction job. These are the two stages of one workflow execution, not separate retries.
- Limits: one agent; standard free public GitHub-hosted Ubuntu runners; no automatic retries, secrets, paid services, GPU, main merge, release, or external repository writes.
- Stop: after this single workflow execution, preserve the results and stop at G1 evidence review. Any further execution requires new explicit owner authorization.

This authorization does not approve The Seedkeeper final creative rendering, G2, a main merge, or public film release.
