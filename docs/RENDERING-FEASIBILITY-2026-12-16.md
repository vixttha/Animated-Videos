# AV-0001 Rendering Feasibility — 2026-12-16

## Result

**Research complete; implementation blocked.** No route currently satisfies all explicit infrastructure constraints.

## Governing constraints

Cloud-only; free standard public GitHub-hosted runners only; no paid infrastructure; no alternative cloud provider; no local or self-hosted compute; GitHub Actions limited to software-project development/testing; one agent and no unnecessary infrastructure.

## Verified official sources

1. GitHub Additional Product Terms — Actions: https://docs.github.com/en/site-policy/github-terms/github-terms-for-additional-products-and-features  
   GitHub-hosted runner activity must relate to production, testing, deployment or publication of the associated software project. The terms warn that misuse may result in terminated jobs, runner restrictions, repository disabling or account action.

2. GitHub Actions billing and usage: https://docs.github.com/en/actions/concepts/billing-and-usage  
   Hosted-runner use remains subject to plan limits and GitHub's terms. Free public runners are not unrestricted general compute.

3. Blender 5.2 LTS command-line arguments: https://docs.blender.org/manual/en/5.2/advanced/command_line/arguments.html  
   Blender supports background mode (`-b`), individual-frame rendering (`-f`) and animation rendering (`-a`). This proves a technical interface, not permission to use a compute provider.

4. Blender 5.2 LTS command-line rendering: https://docs.blender.org/manual/en/5.2/advanced/command_line/render.html  
   Blender documents headless and remote-shell rendering. The renderer can run without a graphical display when the execution environment supports it.

## Route assessment

| Route | Technical possibility | Current authority | Result |
|---|---|---|---|
| Free GitHub-hosted runner | Headless Blender is technically possible | Software-project development/testing only; not general creative rendering | NOT AUTHORIZED for film frames |
| Paid cloud VM or render farm | Technically possible | Paid infrastructure prohibited | NOT AUTHORIZED |
| Other free cloud/GPU provider | Provider-dependent | Alternative provider prohibited | NOT AUTHORIZED |
| Local workstation | Blender can render locally | Cloud-only rule prohibits local execution | NOT AUTHORIZED |
| Self-hosted GitHub runner | Technically possible | Self-hosted/local compute prohibited | NOT AUTHORIZED |

## Conclusion

There is no compliant route under the current combination of constraints. Do not repurpose G1, create repeated Actions render jobs, use another provider, or use local hardware without an explicit change to the applicable owner constraint.

Phase 5 is **blocked after feasibility research**, not passed. Phase 6 is blocked. Specification maintenance and source preparation can continue without creative rendering.

## Reopening criteria

Reopen Phase 5 only when an authorized route exists and provider terms, cost, Blender compatibility, storage, rights, resource budgets, representative-frame benchmarks, recovery and clean reproduction can all be verified. No provider is selected by this record.
