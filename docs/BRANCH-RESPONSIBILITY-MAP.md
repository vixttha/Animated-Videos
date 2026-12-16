# Branch Responsibility Map — 2026-12-16

All three newly established branches originate from main baseline `9335fdf77d64a466bb684d3ecc84234562f41ade`. Main itself remains unchanged.

| Branch | Responsibility | Pinned reference | Status |
|---|---|---|---|
| `main` | Curated public studio homepage | `9335fdf77d64a466bb684d3ecc84234562f41ade` | Unchanged |
| `Production-Pipeline` | Technical engine and G1 evidence | G1 candidate `58a095633ae99b013c0e81da4207cf5c0a35278c`; acceptance docs `887660fb4f31823434a510f187f44db4b3819d15` | G1 accepted/frozen |
| `Production-HQ` | Film identities, specifications, plans and histories | Initial `0469a99060f10aa64188b6cd677d04f06e04b2dd`; last-reconciled head `ff73d0e2f11c9ae104ad4061704b21cb5887839a` | Established |
| `Asset-Library` | Reusable asset catalog, provenance and validation | Initial `e913829a45c4eb4f8a4203e9d35f0b705aa7d43a`; last-reconciled head `32d77598ba2a392b9294b55000104fee2a3aad27` | Framework established; zero assets |
| `film/AV-0001-the-seedkeeper` | AV-0001 source and production records | `1dd87982222cd088be12aeb55af7058ae7e2b527` | Preproduction specification complete |
| `BART` | Asset-engineering toolkit snapshot | `fae54ebc84eddf921277b92e5afb9b2305bc9f41` | Pinned reference |
| `Provenistem` | Ideas and feature catalog | `c8f34df8de0146015ca4e2d12114ee520af3ed8c` | Independent |
| `A.R.C.H` | Branch library and workspace coordination | `de643f484c94b7e13b46c1d293721ad4d0690214` | Independent |
| `README-HQ` | Documentation design and history | `d33751a14af4c3eaf2f6f2558cd4d5b350490350` | Independent |
| `readme-publication/v0.0.1` | Versioned README publication workspace | `c26bc544efebf0a4bc591b26cd76a92dcc267ccd` | Independent |
Cross-branch head pins in this map and the Production-HQ register are immutable snapshots captured during the last reconciliation; they are not live branch refs. Query GitHub for current branch heads and refresh these snapshots only during deliberate reconciliation.

## Dependency rules

- Film workspaces pin exact tool and asset revisions; no silent floating dependencies.
- Production-HQ owns film metadata, not copies of film assets or the engine.
- Asset-Library owns accepted asset records and exact source references, not duplicate working copies.
- Production-Pipeline owns reusable technical capabilities, not the canonical film catalog.
- BART, Provenistem, A.R.C.H and README-HQ retain independent responsibilities.
- No branch in this map is merged into main by the roadmap.


## Reusable technique reference (external pinned source)

The Animated Videos README-HQ workspace preserves five project-specific combinations (57 distinct technique IDs each) under `workspace/v0.0.1/combinations/`. Their selection manifest pins the separate `vixttha/README-HQ` repository's `README-Technique-Library` branch, version `v0.1.11`, commit `792c4647fe7746206acf68627e82adaff1af7013`. This is a reference library, not a runtime dependency. The combinations are proposals and conditional techniques remain deferred until verified.
