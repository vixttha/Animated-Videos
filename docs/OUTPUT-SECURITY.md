# Animolume Studio — Creative Output Security

## Threat model

`vixttha/Animolume-Studio` is public. GitHub documents that repository readers can download workflow artifacts. Therefore a public Actions artifact is not a private storage location, even if its URL is difficult to guess.

## Rules

1. Never commit unreleased `.blend`, mesh, texture, PNG, EXR, MP4, audio or other creative source/output to public branches.
2. Never upload those files in plaintext to Actions artifacts.
3. Encrypt creative source, frame chunks and final MP4 with age 1.4.0 before upload.
4. Production requires the owner-controlled repository Actions secret `ANIMO_OUTPUT_AGE_IDENTITY` containing the age identity file text. The corresponding recipient is derived on the runner; the identity is never logged or committed.
5. Write the secret only to a runner-temporary file with mode 0600. Delete it and all decrypted temporary content when the job ends.
6. Upload directories are scanned. Only valid `.age` ciphertext and sanitized JSON receipts are allowed.
7. Missing identity, wrong identity, failed encryption/decryption, invalid ciphertext, symlink, path traversal or plaintext file is a hard failure.
8. CI uses disposable identities generated at runtime. Never reuse a CI identity for production.
9. GitHub Free provides a 500 MiB shared storage allowance for Actions artifacts and GitHub Packages. The production workflow budgets at most 460 MiB for native frame payloads, reserves 5 MiB for the scene and 25 MiB for quota headroom/final output, and checks current-repository Actions artifact usage before dispatching render workers. The repository-scoped GITHUB_TOKEN cannot verify account-wide artifacts in other repositories or private GitHub Packages usage; the workflow therefore requires the owner to set the shared-storage-headroom confirmation input before any compute begins. If that headroom is unknown, do not dispatch.
10. After successful finalization, the workflow deletes only the current run's encrypted scene and frame-chunk artifacts before uploading the encrypted final video. Failed finalization preserves inputs for recovery until their one-day expiry.
11. The encrypted final video is capped at 20 MiB. All production artifacts use one-day retention. GitHub artifact retention is temporary (up to 90 days for public repositories); it is not a permanent archive. This milestone creates no paid or external storage dependency.

## One-time owner setup

Generate an age post-quantum identity using age 1.4.0:

```sh
age-keygen -pq -o age-identity.txt
```

Store the full identity-file contents as the repository Actions secret named `ANIMO_OUTPUT_AGE_IDENTITY`. Keep the original identity file in a secure owner-controlled location. Never commit it, upload it, paste it into workflow logs or share it in an issue/PR. Production dispatch remains blocked until the secret exists.

## Encrypted workflow

- The authoring job encrypts the native scene before artifact upload.
- Each rendering worker decrypts the scene in its ephemeral runner, renders its assigned frames, encrypts its frame archive, and uploads ciphertext only.
- The finalizer decrypts and verifies each chunk, checks the exact frame inventory, assembles and fully decodes the MP4, encrypts the MP4, then uploads ciphertext only.
- Sanitized reports may contain IDs, hashes, timing, dimensions, frame numbers and status. They may not contain local paths, identity values, secrets or creative content.
