# Owner authorization addendum — 2026-12-17

**Purpose:** reconcile the approved V20 v0.0.0.2 implementation with the zero-cost requirement and the permitted use of GitHub-hosted Actions.

This addendum supplements the earlier 2026-12-16 authorization record. It does not rewrite or erase that historical record.

## Owner decisions carried forward

- Animolume Studio remains a $0 project.
- No paid compute, subscriptions, GPU rentals, credit-based services, paid render farms, local rendering or self-hosted runners.
- Use Option C — adaptive rendering — as the implementation architecture.
- Preserve G1 and V20 v0.0.0.1, the Production-HQ, Asset-Library and Seedkeeper specifications, the exact nine source-document pins, and the existing production branch history.
- One sequential agent lane; no agent swarm.
- No merge to `main`, no public release and no external repository changes without separate authorization.
- AV-LAW-001 remains unresolved; original assets only.

## Authorized GitHub-hosted Actions scope

GitHub-hosted standard public runners may be used for this repository's first-party software development and acceptance testing:

1. Software CI, schemas, deterministic planning, security tests and recovery tests.
2. A bounded three-frame 1920×1080 CPU benchmark to measure the final profile's performance and storage characteristics.
3. A complete 144-frame 640×360 preview acceptance workload that exercises assignment, encrypted worker artifacts, recovery, encoding, validation and clean-runner reproduction.

The preview acceptance workflow is manual-dispatch-only. It requires an explicit owner authorization input, the owner-controlled age identity secret and confirmation of available shared Actions/Packages storage headroom. Creative artifacts remain encrypted; only sanitized reports may be uploaded without encryption.

## Not authorized by this implementation

- A complete 144-frame 1920×1080 final-film render on GitHub-hosted Actions.
- Using Actions as an unattended general-purpose render farm or for unrelated/customer workloads.
- Publishing or distributing the film or its creative assets.
- Using external creative assets without verified rights and recorded approval.
- Any paid, local, self-hosted, GPU-larger-runner or alternative-provider compute.

The final-resolution profile remains available for bounded benchmark samples. The full production workflow is intentionally preview-only, and the finalizer independently rejects a full final-profile run when it detects the GitHub Actions environment.

## Compliance rationale

GitHub's published Actions terms describe Actions as a service for developing and testing applications. This implementation conservatively treats the bounded benchmark and preview workload as acceptance tests of Animolume Studio's own rendering software, and does not use GitHub-hosted Actions to produce the complete final film.

References:
- [GitHub Terms of Service](https://docs.github.com/en/site-policy/github-terms/github-terms-of-service)
- [GitHub Actions billing and usage](https://docs.github.com/en/billing/concepts/product-billing/github-actions)
- [GitHub-hosted runners](https://docs.github.com/en/actions/reference/runners/github-hosted-runners)

## Current authorization state

This is an engineering boundary record, not a new approval to render the final film. A future final-film route requires a separately verified, zero-cost and policy-compliant execution environment, resolved creative rights, and explicit owner authorization. No final film has been rendered or released by this milestone.
