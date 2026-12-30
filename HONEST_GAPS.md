# HONEST_GAPS.md

> **Doctrine: HONESTY OVER CHECKLIST.** This file lists everything in `szl-build-env`
> that is stubbed, blocked, or not-yet-real. If it is not in this file, it is real.
> Doctrine v11 LOCKED `749/14/163` @ kernel `c7c0ba17`. Λ = Conjecture 1 (never theorem).

Labels follow doctrine: **MEASURED** means read directly in the review that last
edited the line, with the date and method given; **REPORTED** means stated by
another record that was not re-read; **UNVERIFIED** and **UNKNOWN** mean what
they say. The last review, on 2026-12-29 (UTC), re-read section 1 against
the code and tests; every section keeps the dates it gives.

---

## 1. Organ pins, sources and registry access

### Pin table

Every organ is selected by an immutable digest and checked against an exact
Fulcio identity. `verify/test_registry_auth_contract.py` keeps its own digest,
source SHA, ref and publisher run for each organ. It requires that exact image
in the first container (`containers[0]`, the application container today) of
each `manifests/organs/` and `deploy/organs/` Deployment. Other containers'
images are not compared with the pin; only the file-wide bans on that organ's
`:uds-v0.2.0` and `:latest` tags reach those images. In the `cosign-gate` init
container of each `manifests/organs/` Deployment (the only init container today;
others are not checked) it requires that exact image as the last argument and as
the `ORGAN_IMAGE` value, and the exact source SHA and ref after the first
occurrence of each flag, so a repeated flag later in the list does not fail that
check. It pins the init container's own Cosign image by digest only for `a11oy`
(see the mutable init-container tag gap in section 3).
`test_exact_oci_provenance_is_required_per_publisher` runs
`verify/cosign-init.sh` with a stub `cosign` and requires the exact image,
source SHA and ref in the `cosign verify-attestation` call for `a11oy`,
`sentra`, `amaru` and `rosie`. The script's `cosign verify` arguments and its
`killinchu` values are checked at most by substring, so a changed value there
does not fail while the pinned value still appears in the file. In
`scripts/gen_organ_deployments.py` the test checks the pin only by substring (it
also rejects the names `ORGAN_IMAGE_TAG` and `IMAGE_TAG` there), but
`test_generated_deployments_are_reproducible` fails if running the generator
changes any of the five `deploy/organs/*-deployment.yaml` files, so a different
image the generator would emit fails there. That test does not check that the
generator writes each file. `deploy/organs/kustomization.yaml` is written by
hand and no test checks it. In HONEST_GAPS.md itself it checks only that the
`killinchu` digest, source SHA and publisher run appear. No test checks the
other publisher runs or the source repository column.

| Organ | Immutable digest | Signed source | Publisher run | Source repository |
|---|---|---|---|---|
| `a11oy` | `c08839a0...04cef` | `bab6cbec341f4206edf22d13e93af690f656650f` | `44097341241` | `szl-holdings/a11oy` |
| `sentra` | `62da54f9...d08d` | `b9e609f7b897d0f2d689453b7bb870ebcd4e79d1` | `45086503720` | `szl-holdings/sentra`, rebuilt, contract-only (id `1462440160`) |
| `amaru` | `c9f39694...2512` | `6e9c2fee26f5e8f5bd629dfda9e13cdb63a9688d` | `45086464581` | `szl-holdings/amaru`, rebuilt, contract-only (id `1462440307`) |
| `killinchu` | `d7702fa2...9045` | `e5ca7b75adbfe54891fcff26c8abbdc61dc1fc48` | `44182142894` | `szl-holdings/killinchu` |
| `rosie` | `dfa93e2d...d1ab` | `6b64ef3bdc4f89831654837515bf760b8c8a8ad5` | `45086473772` | `szl-holdings/rosie`, rebuilt, contract-only (id `1462440462`) |

Full `killinchu` pin:
`ghcr.io/szl-holdings/killinchu@sha256:d7702fa2e9d1f844ccb6c4e62c27e516b2651724dfe8997e2c83c3a3609c9045`
from source `e5ca7b75adbfe54891fcff26c8abbdc61dc1fc48`, publisher run
`44182142894`. It replaced the earlier pin `sha256:1620a0f3...d2c9` (source
`cc49a0cc5fa03405fc7894c64040e013911a63bc`, run `32365110327`) in `af12650`
(#46, merged 2026-11-18).

- **What the signature identity says.** Each row was signed by a push to
  `refs/heads/main` of the named repository. Fulcio records the trigger, ref and
  commit SHA from the GitHub OIDC token in the certificate
  ([Fulcio OID information](https://github.com/sigstore/fulcio/blob/main/docs/oid-info.md):
  `1.3.6.1.4.1.57264.1.2` trigger, `.1.3` SHA, `.1.6` ref, `.1.15` source
  repository identifier). `verify/cosign-init.sh` and the init containers pin
  the identity and issuer through the keyless `--certificate-identity` /
  `--certificate-oidc-issuer` check
  ([Sigstore: verifying signatures](https://docs.sigstore.dev/cosign/verifying/verify/))
  plus the repository name, ref, SHA and trigger. A certificate does not record
  branch protection. Nothing here claims that a branch was protected when an
  image was published.
- **The repository identifier is not pinned.** Every check above is by name.
  A different repository later created under the same name, signing from the
  same workflow path, satisfies every name-based check. The rebuilt `sentra`,
  `amaru` and `rosie` are such repositories (see below). Only the exact source
  SHA pin ties a row to one commit.
- **Pinned source vs current `main`** (MEASURED, 2026-12-28 21:34–21:40Z). Each
  pinned SHA is an ancestor of its repository's current `main` (GitHub compare
  API for `a11oy` and `killinchu`; `git merge-base --is-ancestor` on fresh
  clones for the other three). `main` has moved since: `amaru` and `rosie`
  changed `serve.py` after their pins. Descriptions below are of the pinned SHAs
  only.
- **Signing and attestation at publication.** For `amaru` (`45086464581`),
  `rosie` (`45086473772`) and `killinchu` (`44182142894`) the publisher job logs
  were read on 2026-12-28: each shows `cosign sign`, `cosign verify` with the
  exact identity, `cosign attest --type slsaprovenance` and a passing
  `cosign verify-attestation` for the pinned digest (MEASURED). The `sentra`
  publisher log (`45086503720`) was not readable in that review; its attestation
  success is REPORTED by the body of
  [#50](https://github.com/szl-holdings/szl-build-env/pull/50). The `a11oy`
  publisher log was not re-read. Consumer-side verification is MEASURED in §6.

### Rebuilt `sentra`, `amaru` and `rosie`

- The pinned images come from rebuilt repositories whose git history starts on
  2026-11-18 (root commits `3000ccf`, `6fd9202`, `35cd295`). REST metadata reads
  `amaru` id `1462440307` and `rosie` id `1462440462`, both created
  2026-11-18T07:04Z (MEASURED, 2026-12-28T21:33Z). REST metadata for `sentra`
  was not readable in that review; its id `1462440160` comes from the
  certificate below.
- **What they serve** (`serve.py` read at each pinned SHA; the three files differ
  only in the organ name). Only `GET /healthz`:
  - no `traceparent` header: HTTP 200 with `trace_context: false`, no span;
  - exactly one valid, sampled W3C `traceparent`: one SERVER span exported as
    OTLP/HTTP JSON to `<endpoint>/v1/traces`, then HTTP 200 with a
    `traceparent` that keeps the trace id and carries the new span id;
  - the endpoint is `$OTEL_EXPORTER_OTLP_ENDPOINT`, else `$SZL_OTLP_ENDPOINT`,
    admitted only as plain `http` to `localhost`, a loopback IP, or a `*.svc`
    or `*.svc.cluster.local` host. With no admitted endpoint, a failed export
    or a non-2xx collector reply, the request gets 503 instead of 200;
  - a malformed, all-zero, repeated or unsampled `traceparent`: 400; any other
    path: 404; `POST`, `PUT` and `HEAD`: 405.
  They implement nothing else. They are not the historical services, read no
  signing key and emit no `szl.dsse.receipt` attribute.
- **Historical images name different repositories** (MEASURED, 2026-12-28T21:41Z).
  Anonymous GHCR reads of each legacy `sha256-<digest>.sig` object, decoding the
  Fulcio Source Repository Identifier extension (decoded, not re-verified):

  | Organ | Historical image | Source | Repo id | Pinned image repo id |
  |---|---|---|---|---|
  | `sentra` | `60a0efc1...3639` | `84c24336...4c45` | `1225834174` | `1462440160` |
  | `amaru` | `53301e26...89ff` | `324c3d60...67f8` | `1225834075` | `1462440307` |
  | `rosie` | `1984a15f...2848` | `97be4e52...4d4a` (tag `uds-v0.3.1`) | `1251472634` | `1462440462` |

  The names `szl-holdings/{sentra,amaru,rosie}` now resolve to the rebuilt
  repositories. Where the original repositories are now is **UNKNOWN**: this file
  does not say whether they were renamed, transferred or removed. A signature
  proves publisher identity and subject digest. It does not make an unavailable
  historical source current or reproducible.

### Branch protection: current state only

Read on 2026-12-28T21:34Z from `GET repos/szl-holdings/<repo>/branches/main`
and `GET repos/szl-holdings/<repo>/rules/branches/main`. This is today's state.
It is not evidence of protection when any pinned image was published.

| Repo | `protected` | Rules reported for `main` |
|---|---|---|
| `a11oy` | `true` | ruleset `24554159`: 6 required checks, linear history, no force push, no deletion, squash PRs with 0 approvals; ruleset `28528231`: `trusted-contract` check |
| `killinchu` | `true` | ruleset `28312485`: 14 required checks (strict), linear history, no force push, no deletion, squash PRs with 0 approvals |
| `amaru` | `true` | no rulesets; classic protection enabled, the branches API lists no required checks, other settings need admin access (HTTP 403) |
| `rosie` | `true` | same as `amaru` |
| `sentra` | not read | REST was not readable in that review: **UNVERIFIED** |

### Registry access (`killinchu`)

- **Anonymous read observed** (MEASURED, 2026-12-28T21:35Z). An unauthenticated
  `GET https://ghcr.io/token?scope=repository:szl-holdings/killinchu:pull&service=ghcr.io`
  returned 200. With that token,
  `GET /v2/szl-holdings/killinchu/manifests/sha256:d7702fa2...9045` returned
  200: an OCI image index whose body SHA-256 equals the pinned digest. Its amd64
  manifest and config blob also returned 200. A control request for a package
  that does not exist returned 403 at the token step. The same token and manifest
  check returned 200 for the other four pins. The package visibility setting
  itself was not read.
- **The `killinchu` pod still requires a credential.** Its Deployment names
  `szl-ghcr-pull` as its image pull Secret and mounts it into the Cosign init
  container through a `registry-auth` volume that is not marked optional.
  Without that Secret the pod cannot start, so acceptance, which needs five
  ready deployments, fails closed and never presents 4/5 as success (read from
  the manifest and `verify/run-acceptance.sh`; not run without the Secret in a
  cluster in this review). Keeping or dropping this path after the anonymous
  read is an owner decision. Nothing in this file relaxes it.
- **Host `make verify` does not use the Secret** (MEASURED,
  2026-12-28T22:17Z; re-run with the same result at 23:12Z).
  `verify/cosign-init.sh --all` reads no Kubernetes Secret;
  it uses whatever registry access the host has. Run from a `git archive` copy
  of this tree with an empty `DOCKER_CONFIG` and no registry credential, using
  the CI tool versions (Cosign v3.1.4, SHA-256 `424e2c97...bbfa`;
  slsa-verifier v2.6.0), it printed `RESULT: 5/5 organs PASS`. Repeated with
  Cosign v2.4.1, 4 of 5 organs failed: `a11oy` `no signatures found`, and
  `sentra`, `amaru` and `rosie` `signed provenance absent or invalid`;
  `killinchu` passed (honest L1).
- **Authenticated path:** pass a `read:packages` credential on standard input to
  `bootstrap/configure-ghcr-pull-auth.py`. The helper creates a fresh, immutable
  `szl/szl-ghcr-pull` Secret. Only the killinchu pod references it for kubelet
  image pulls; only its Cosign init container mounts it, read-only. The application
  container never receives the credential as a volume or environment variable.
- CI uses the job-scoped `GITHUB_TOKEN` with `packages: read`, rejects forked PR
  acceptance before authentication, and removes the host-side Docker config after
  verification. The credential step runs before `make up`; if it fails, the job
  fails.
- The legacy mutable `ghcr.io/szl-holdings/killinchu:uds-v0.2.0` pointer is not
  consumed. No mutable `uds-v0.2.0` or `latest` selector participates in
  acceptance.

## 2. DSSE receipt verification is REAL (was a collector stub)

- **Resolved.** DSSE/ECDSA-P256-SHA256 verification is now performed for real by
  `verify/dsse_verify.py` (run via `make verify-dsse`). It reuses the SAME
  primitive as `szl-receipt` / `vsp-otel` (canonical_json + DSSEv1 PAE +
  ECDSA-P256-SHA256): it prefers the installed `szl_receipt` package
  (`verify_receipt`) and falls back to a byte-for-byte identical inline
  implementation, so it never silently degrades.
- Honest verdicts (never a silent pass): good signature → `verified`; bad/tampered
  signature → `FAIL` (loud, non-zero exit); no/empty signature → `unsigned-honest`
  (explicitly NOT verified). Proven by `verify/test_dsse_verify.py`.
- **Remaining honest limit:** OTTL/YAML cannot run crypto in-path, so the
  `transform/dsse` processor in `manifests/otel/collector.yaml` only *promotes*
  the `szl.dsse.receipt` attribute and labels it `pending-sidecar-verify` with a
  `szl.dsse.verify_hook` pointer; the authoritative verdict comes from the
  sidecar above, keyed by `keys/cosign.pub` (public key — no secret committed).
- Organs must still actually emit `szl.dsse.receipt` attributes for the chain to
  populate; the demo prints whatever is emitted and says so if empty. The
  rebuilt `sentra`, `amaru` and `rosie` images emit none (§1).

## 3. SLSA: L1 honest; no L2 claim

- Per doctrine: **SLSA L1 honest**. There is no build-provenance attestation
  workflow in this repo, so it produces no L2. We are **not** Iron Bank,
  **not** FedRAMP, **not** CMMC L2+.
- Prior art: SLSA v1.0 Build L1 means the package "has provenance showing how it
  was built"; Build L2 adds that a hosted build platform generates and signs the
  provenance itself and that downstream verification checks its authenticity
  ([SLSA v1.0 security levels](https://slsa.dev/spec/v1.0/levels); source:
  `slsa-framework/slsa` tag `v1.0.0`, `docs/spec/v1.0/levels.md`).
- The host verifier requires Cosign to verify the exact signed `slsaprovenance`
  predicate for `a11oy`, `sentra`, `amaru` and `rosie`. In the `amaru` and
  `rosie` publisher logs that predicate is written by a shell step of the
  organization's own workflow and then signed (the `killinchu` publisher log
  shows the same pattern). This is signed, organization-written provenance;
  this repo does not count it as L2. Those three publisher runs also call
  `actions/attest-build-provenance`; `verify/cosign-init.sh` does not check that
  attestation. The pinned `killinchu` image follows its separate
  `slsa-verifier` policy and reports honest L1.
- The in-pod init container (`manifests/organs/*.yaml`) runs `cosign verify` only;
  it is the hard fail-closed gate at pod start and does not check provenance. The
  authoritative full gate is `verify/cosign-init.sh` (run by `make verify`).
- **Gap: mutable init-container tag** (read from `manifests/organs/*.yaml` on
  2026-12-28). The `sentra`, `amaru`, `killinchu` and `rosie` init containers
  run `ghcr.io/sigstore/cosign/cosign:v2.4.1`, a mutable tag; only `a11oy` pins
  its Cosign image by digest. Pinning the other four is an owner decision and is
  not done here.

## 4. The published bundle vs. per-image pulls

- Doctrine target is the published bundle
  `oci://ghcr.io/szl-holdings/szl-uds-bundle:uds-v0.2.0`.
- For a fast local dev loop, organs pull the five **individual digest-pinned**
  images enumerated above (faster than rehydrating a full Zarf bundle into kind
  every `make up`). The bundle tag is a distribution reference, not an accepted
  runtime image selector. Bundle-based deploy (`zarf package deploy`) remains a
  documented follow-up and is not wired into `make up` today.

## 5. Waypoint L7 route is minimal

- `manifests/mesh/waypoint.yaml` declares the ambient waypoint and a minimal
  pass-through `HTTPRoute`. That configuration alone does not prove application
  fan-out, W3C context continuation, OTLP export, or five distinct Jaeger service
  identities. Those properties require runtime code in each immutable organ image.

## 6. Five-organ acceptance in the isolated kind cluster

**Newest `main` result: PASS** (MEASURED; job log read 2026-12-28T21:32Z).
`ci` run [52365216432](https://github.com/szl-holdings/szl-build-env/actions/runs/52365216432),
a push to `main` at `9b92d6b8ee40180d12b48f2a6f2c789eaa745a7a` on 2026-12-28.
Its `build-env` job logged at 19:11:39Z:
`[PASS] five deployments, five exact health probes, and one fresh connected five-service trace verified`.
Before that, `make verify` in the same job logged five passing Cosign identity
checks, four passing `slsaprovenance` attestation checks and the `killinchu` L1
note. Artifact `five-organ-acceptance-9b92d6b8...` (id `18078842906`) was
uploaded; its contents were not downloaded in that review.

**Scope.** This is acceptance in a kind cluster on a GitHub-hosted runner. It is
not a production deployment and says nothing about any hosted fleet.

**Main acceptance ledger** (MEASURED from `build-env` job logs, 2026-12-28):

| Run | Head | Date (UTC) | Result |
|---|---|---|---|
| `45089190338` | `2096c40` | 2026-11-23 | PASS line present |
| `45537273625` | `c553ddf` | 2026-11-25 | PASS line present |
| `46560077017` | `43e455c` | 2026-12-01 | failed in `make up`: Gateway API download returned status 618 |
| `46561167549` to `52365216432` | `db1f12d` to `9b92d6b` | 2026-12-01 to 2026-12-28 | PASS line present in all 12 runs that were not cancelled |

Cancelled runs are not counted. The six `main` runs from 2026-11-14 to
2026-11-19 concluded `failure`; their logs were not re-read. The history below
records the review-branch failures that led to the first pass.

### What the gate requires

- `verify/run-acceptance.sh` requires
  `GET /route?fanout=sentra,amaru,killinchu,rosie`, then requires one fresh Jaeger
  span graph connecting all five services to the exact injected root span. It never
  accepts an unconnected service-name bag or substitutes a health response.
- The rebuilt `sentra`, `amaru` and `rosie` export a span only for a request
  with a valid sampled `traceparent` (§1), so their spans in an accepted trace
  come from the fan-out's requests, not from plain health polls.
- Publisher identity is **not** evidence of a deployment, an acknowledged route
  or a Jaeger graph; only the acceptance log above is.

### History: failures before the first pass (superseded)

These entries record how the gate failed before 2026-11-23. They are kept as
evidence; the passes above supersede the HOLD they describe.

- The previous signed `a11oy` image `c285293c...d21526` was built from source
  `a29f43251e63aa20469413bc006896be803a289d`, which did not contain `a11oy_build_env_fanout.py`.
  The observed trace-seed response exceeding 65,536 bytes is consistent with
  a SPA fallback, not an acknowledged fan-out; the response body was not retained.
- The current `a11oy` pin `sha256:c08839a06002b88c7c5c11dc8140099f8dd56ba0a618c1b5457bdedf17404cef`
  comes from source `bab6cbec341f4206edf22d13e93af690f656650f`, signed by a push
  to `refs/heads/main` and provenance-verified by workflow run `44097341241`.
  That source registers the fixed fan-out route and the isolated kind manifest
  explicitly enables `A11OY_BUILD_ENV_FANOUT=1`.
- The historical `sentra`, `amaru` and `rosie` images could not join the trace:
  `sentra` documented only in-process propagation, `amaru` disabled generic
  OpenTelemetry and `rosie`'s root health handler was not instrumented. The
  rebuilt images in §1 replaced them in #50 (`2096c40`).
- First [CI on this review branch](https://github.com/szl-holdings/szl-build-env/actions/runs/44109044471)
  stopped at `make verify`: Cosign v2.4.1 returned `no signatures found` for
  the newly published `a11oy` artifact. Its publisher run uses Cosign v3.1.4,
  whose OCI-referrer signature format requires the matching verifier; this
  review upgrades the host binary with its official SHA-256 locked and the
  isolated `a11oy` init gate to the exact immutable v3.1.4 image. The identity,
  issuer, workflow commit, and push-trigger certificate predicates remain exact.
  A successful signing log is NOT evidence of a successful verification.
  The newer `a11oy` publisher also logs a self-attested SLSA predicate which
  older slsa-verifier 2.6 may misclassify as absent. At that revision `a11oy` alone
  required a separate Cosign v3 `verify-attestation --type slsaprovenance`
  check with the same exact source certificate binding, failing hard on
  missing/invalid attestation. This is signed org-owned provenance, **not**
  independent SLSA L2 or runtime admission evidence.
- [Follow-up CI 44115434984](https://github.com/szl-holdings/szl-build-env/actions/runs/44115434984)
  **passed all five** strict Cosign signature verifications. It then exposed
  the next independent failure: the new `a11oy` application container entered
  `CrashLoopBackOff`, and exact `/healthz` readiness timed out after 300s.
  The sanitized acceptance artifact reports `deployment_readiness_timeout`;
  it does not identify the application exception or establish a successful trace.
  The subsequent diagnostic collector records only allowlisted container
  states, restart/exit codes and exception-class counts from bounded previous
  logs. It never exports pod log lines, credentials, response text or env vars.
- [CI 44118532387](https://github.com/szl-holdings/szl-build-env/actions/runs/44118532387)
  returned the bounded diagnostic needed for the owned repair: the `a11oy`
  application container had **five restarts**, last termination
  **`OOMKilled` / exit code 137**; its Cosign init container had completed,
  and all four other deployments were ready. The signed `a11oy` runtime
  bundles a **986,047,904-byte GGUF**, while the K8s limit was only 512Mi.
  The isolated kind manifest and generated `a11oy` deployment now request
  1Gi and cap at 3Gi, preserving 512Mi caps for other organs.
  Two `ModuleNotFoundError` string occurrences in truncated prior logs are
  not treated as a verified fatal cause without a complete exception trace.
- [CI 44160741070](https://github.com/szl-holdings/szl-build-env/actions/runs/44160741070)
  proved all five deployments ready with HTTP 200 health and verified signatures,
  but the exact governed fan-out responded HTTP 503. Its sanitized, bounded
  readback recorded `TRACING_NOT_CONFIGURED`; Jaeger returned HTTP 404 for the
  injected trace and saw zero verified spans. In `a11oy` source,
  `vsp_otel.middleware._endpoint_policy` rejects non-loopback DNS hosts unless
  explicitly listed in `A11OY_OTEL_ALLOWED_HOSTS`. The isolated kind manifest
  already declared `OTEL_EXPORTER_OTLP_ENDPOINT=http://opentelemetry-collector.szl.svc:4317`
  but omitted that exact private DNS host from its allowlist. The repair
  (#46) adds only `opentelemetry-collector.szl.svc`, with a source-contract
  assertion; it does not admit wildcard or public OTLP destinations.
- **Causal peer diagnostic (source candidate, not admitted release):**
  [`a11oy` #3673](https://github.com/szl-holdings/a11oy/pull/3673)
  preserves the existing exact fan-out contract while returning a deterministic
  `peer_failures` list containing only one of the four fixed names and a finite
  `PEER_*` failure class. The build-env diagnostic now accepts and retains that
  list only when the source response has the exact denial schema, the root
  failure matches the first peer failure, and all names/reasons/order/duplicates
  pass explicit checks. Missing or malformed maps are `null` (UNKNOWN), never
  an empty successful list. No raw body, headers, token, host, upstream exception,
  private data, or signed/settled-transaction claim is stored.
  #3673 merged as `81aaa467` after `bab6cbec`, so **the pinned `a11oy` image does
  not contain it** (GitHub compare API, 2026-12-28).
- **`killinchu` publisher source advancement (2026-11-17):**
  [killinchu PR #641](https://github.com/szl-holdings/killinchu/pull/641)
  was merged to `main` as `e5ca7b75adbfe54891fcff26c8abbdc61dc1fc48`.
  [GHCR workflow 44182142894](https://github.com/szl-holdings/killinchu/actions/runs/44182142894)
  published the keyless-signed image
  `ghcr.io/szl-holdings/killinchu@sha256:d7702fa2e9d1f844ccb6c4e62c27e516b2651724dfe8997e2c83c3a3609c9045`.
  Its log includes exact-source/identity `cosign verify`,
  `verify-attestation --type slsaprovenance` and immutable tag readback. The
  builder's own SLSA wording is *not* upgraded to a canonical SLSA L2 assurance
  claim here. #46 (`af12650`) pinned that digest, source SHA and run and moved
  the `killinchu` exporter to the collector's OTLP/gRPC port 4317 with the exact
  private DNS hostname `opentelemetry-collector.szl.svc` admitted.

## Secrets — what is and is NOT in this repo

- **Committed (safe):** `keys/cosign.pub` — the szl-holdings cosign **public** key.
  Public keys are not secrets.
- **NOT committed (never):** cosign private key, GHCR PAT, Sigstore tokens, any
  `*.key` / `*.pem` private material, image pull secrets. The CI workflow uses the
  ambient `GITHUB_TOKEN` with read-only `packages: read` and no extra secrets.
- Create killinchu pull auth only at runtime with
  `bootstrap/configure-ghcr-pull-auth.py`. It consumes the credential from standard
  input, not a command argument, and suppresses kubectl output that could expose
  the submitted Secret. Do **not** commit the resulting Docker config or Secret.
