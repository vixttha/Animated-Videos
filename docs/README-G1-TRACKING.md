# G1 tracking

GitHub issue: https://github.com/vixttha/Animated-Videos/issues/2

The workflow only executes for a push to `Production-Pipeline` whose commit message begins `[run-g1]`. This prevents routine documentation-only commits or corrective commits from silently consuming runner minutes. Any further run after a failed attempt requires diagnosis and explicit owner authorization via a deliberately tagged commit.
