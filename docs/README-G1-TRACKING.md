# G1 tracking

GitHub issue: https://github.com/vixttha/Animated-Videos/issues/2

Initial attempt: https://github.com/vixttha/Animated-Videos/actions/runs/49901584819. It stopped at setup-python after Python 3.12.16 installed because `cache: false` is not a supported action input. BART tests and all rendering steps were skipped. The correction removes that input and a duplicated disk preflight. No automatic retry is permitted. Any next G1 run requires explicit owner authorization and a deliberate `[run-g1]` commit changing `scripts/g1/**`.
