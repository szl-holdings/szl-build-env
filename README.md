<!-- szl-investor-header -->
<div align="center">

# szl-build-env

### A local environment for SZL's full 5-organ governance stack — service mesh, telemetry, and signed-image verification — in under 10 minutes.

[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg?style=flat-square)](LICENSE) [![Build](https://github.com/szl-holdings/szl-build-env/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/szl-holdings/szl-build-env/actions/workflows/ci.yml) [![Doctrine v11](https://img.shields.io/badge/Doctrine-v11_LOCKED-3b82f6?style=flat-square)](https://github.com/szl-holdings/.github/tree/main/doctrine) [![SLSA](https://img.shields.io/badge/SLSA-L1_honest-22c55e?style=flat-square)](https://slsa.dev/spec/v1.0/levels)

[Docs](https://szl-holdings.github.io/docs-site) · [Quickstart](https://szl-holdings.github.io/docs-site/quickstart) · [SZL Holdings](https://a-11-oy.com)

</div>

<!-- szl:header v1 -->
<!-- Native identity: szl-brand@4309f6fce89179331b0b3ed8c99494e76c5be256; Orbit v2 icon. -->
<p>
  <a href="https://github.com/szl-holdings">
    <img src="https://raw.githubusercontent.com/szl-holdings/szl-brand/4309f6fce89179331b0b3ed8c99494e76c5be256/kit/logos/orbit-v2/suite/szl-icon-32.svg" alt="SZL Holdings — Orbit v2" width="32" height="32" />
  </a>
</p>

**Control before action. Evidence after.**

[Product](https://a-11-oy.com) · [Proof](https://a11oy.net) · [GitHub organization](https://github.com/szl-holdings)
<!-- /szl:header -->

## Scope and data boundary

The repository is public and provides a local environment for SZL's 5-organ governance stack. Its non-clinical status, patient-data and PHI handling, and synthetic-only status are UNKNOWN. There is no hosted demo by design.

## 💡 Why it matters

Engineers and design partners can stand up the governed-AI topology on a laptop, verify exact image identities, and see every missing runtime proof fail closed instead of being presented as an end-to-end success.

## ▶️ Live demo

This is a **public** repository. There is no hosted demo by design — stand it up
on your own machine via the authenticated quickstart below, or see
[docs.szlholdings.com](https://szl-holdings.github.io/docs-site) for the public
product walkthrough.

## ⚡ Quick start

Follow the [authenticated 10-minute quickstart](#10-minute-quickstart). The
`killinchu` Deployment requires a runtime `szl-ghcr-pull` Secret, so a real
five-organ run needs a read-only GHCR credential; the setup does not pretend a
4/5 deployment is complete. GHCR served the pinned `killinchu` digest to an
anonymous client on 2026-12-28; see [`HONEST_GAPS.md`](./HONEST_GAPS.md) §1.

For the separate canonical router service, the [router acceptance guide](docs/router-acceptance.md)
checks an expected GitHub revision, configuration admission and model discovery.
Inference requires an explicit `--infer` invocation and a caller token supplied
through the environment; a read-only pass never establishes provider inference
or five-organ runtime acceptance.

## 🔍 How it works

In two sentences: this component is part of SZL's governed-AI mesh — it runs the five organs in a local kind cluster, checks each pinned image's exact signed identity, and verifies a DSSE receipt envelope you pass to `make verify-dsse`; it does not show that every AI action emits a receipt, and the rebuilt `sentra`, `amaru` and `rosie` images emit none ([`HONEST_GAPS.md`](./HONEST_GAPS.md) §2). The full mathematical foundation, formal proofs, and protocol details are documented below and in the [technical docs](https://szl-holdings.github.io/docs-site).

---

<details>
<summary><strong>📐 Full technical detail, math, and proofs (the proof, not the pitch)</strong></summary>

# szl-build-env

**Local build environment for SZL Holdings.** Brings up a full **5-organ + Istio
ambient mesh + OpenTelemetry** stack on a single-node [kind](https://kind.sigs.k8s.io)
cluster so any SZL engineer can develop against the real fleet topology in
**under 10 minutes**.

> Doctrine v11 LOCKED `749/14/163` @ kernel commit `c7c0ba17`.
> **NOT** Iron Bank · **NOT** FedRAMP · **NOT** CMMC L2+. SLSA **L1 honest** (no build-provenance attestation workflow in this repo; no L2 claim).
> Mesh: **Istio ambient** (ztunnel + waypoint), *not* sidecar injection — by doctrine we are not Iron Bank.

---

## What you get

| Layer | Component | Pin |
|-------|-----------|-----|
| Cluster | kind, single node | node image `v1.32.2` |
| Mesh | Istio **ambient** (ztunnel + waypoint) | `1.25.0` |
| Telemetry | OpenTelemetry Collector → Jaeger | collector `0.135.0` |
| Workloads | 5 organs: `a11oy` (gate and five-organ fan-out), `killinchu` (counter-UAS), and the rebuilt contract-only `sentra`, `amaru` and `rosie` (`GET /healthz`; one OTLP span only for a request with a valid sampled `traceparent`) | five immutable digests |
| Supply chain | per-pod `cosign verify` init gate; host `make verify` adds `cosign verify-attestation` / `slsa-verifier` | honest fail-closed |

> **Naming note.** The lowercase, code-formatted organ ids (`a11oy`, `sentra`,
> `amaru`, `killinchu`, `rosie`) are immutable infrastructure coordinates: OCI
> image names, Zarf package keys and k8s manifest names, kept verbatim because
> renaming them breaks image pulls. The pinned `sentra`, `amaru` and `rosie`
> images are rebuilt services that implement only the organ contract above.
> They do not provide the product roles once associated with those names, so
> this repo refers to them by id only.

The bundle remains a distribution coordinate, but the cluster never deploys its
mutable tag. Every organ is selected by an exact `@sha256:` digest and checked
against an exact Fulcio workflow/repository/ref/source/trigger identity: a push
to `refs/heads/main` of the organ's repository at the pinned commit. The
certificate does not record branch protection. The source/run ledger, current
branch-protection readings and historical-source limitations are recorded in
[`HONEST_GAPS.md`](./HONEST_GAPS.md).

---

## 10-minute quickstart

## What this is NOT

- It is not Iron Bank, FedRAMP, or CMMC L2+.
- It is SLSA L1 honest: this repo has no build-provenance attestation workflow
  and makes no L2 claim. For the organ publisher runs, see
  [`HONEST_GAPS.md`](./HONEST_GAPS.md) §3.
- A real five-organ run requires the read-only `szl-ghcr-pull` Secret that the
  `killinchu` Deployment mounts; a 4/5 deployment is not complete.
- Kind-cluster CI acceptance is not a production deployment.
- Router inference requires an explicit `--infer` invocation and a caller token supplied through the environment; a read-only pass does not establish provider inference or five-organ runtime acceptance.

```bash
# 0. prerequisites (see Host prerequisites below) — Docker, kubectl, kind, istioctl
git clone https://github.com/szl-holdings/szl-build-env.git
cd szl-build-env

# 1. create the cluster, then install the read-only GHCR pull Secret that
#    the killinchu Deployment requires
make cluster
GHCR_USERNAME=your-github-login
GHCR_AUTH_DIR="$(mktemp -d)"
read -rsp "GHCR token (read:packages only): " GHCR_TOKEN; echo
printf '%s' "$GHCR_TOKEN" | python3 bootstrap/configure-ghcr-pull-auth.py \
  --username "$GHCR_USERNAME" --docker-config-dir "$GHCR_AUTH_DIR"
unset GHCR_TOKEN
export DOCKER_CONFIG="$GHCR_AUTH_DIR"

# 2. bring up the whole stack (kind + istio ambient + otel + 5 organs)
make up           # ~6-8 min on a warm Docker cache

# 3. run the host supply-chain gate: cosign verify for all five organs, then
#    cosign verify-attestation for four and slsa-verifier for killinchu only
make verify

# Remove the host copy after verification. The namespace-scoped pull Secret remains.
rm -- "$GHCR_AUTH_DIR/config.json" && rmdir "$GHCR_AUTH_DIR"
unset DOCKER_CONFIG GHCR_AUTH_DIR GHCR_USERNAME

# 4. run the strict trace gate (fails closed unless five exact health probes
#    and one fresh connected five-service trace are verified)
make trace

# 5. tear everything down
make down
```

The token needs only `read:packages` and must be authorized for the
organization. The helper accepts the token only on standard input. It refuses to
overwrite an existing pull Secret and never places the token in process arguments
or command output. Without the Secret the `killinchu` pod cannot start, so the
local cluster remains an honest, fail-closed 4/5 environment and `make trace`
will not claim five-organ acceptance.

One-shot walkthrough (not a gate; `make verify` and `make trace` above are the gates):

```bash
make demo         # walks through up, verify, a seeded request, trace and the DSSE chain; it prints
                  # each result but does not stop or exit non-zero when a gate fails
```

---

## Host prerequisites

| Tool | Min version | Install |
|------|-------------|---------|
| Docker Desktop / Engine | 24+, **8 GB RAM** allocated | https://docs.docker.com/get-docker/ |
| kubectl | 1.30+ | https://kubernetes.io/docs/tasks/tools/ |
| kind | 0.32.0 | `go install sigs.k8s.io/kind@v0.32.0` |
| istioctl | 1.25.0 | `make istioctl` (downloads pinned binary into `./bin`) |
| cosign | v3.1.4 (the CI pin) | https://docs.sigstore.dev/cosign/system_config/installation/ |
| slsa-verifier | 2.x (CI uses v2.6.0) | https://github.com/slsa-framework/slsa-verifier#installation |
| jq | any | `brew install jq` / `apt install jq` |

> **Docker memory:** the ambient mesh + 5 organs + collector need ~6 GB working set.
> Set Docker Desktop to **8 GB+** (Settings → Resources). Less than 6 GB will OOM ztunnel.

> **Cosign version:** on 2026-12-28 `make verify` passed 5/5 with Cosign v3.1.4;
> with Cosign v2.4.1, 4 of 5 organs failed (MEASURED; see
> [`HONEST_GAPS.md`](./HONEST_GAPS.md) §1). Use the CI pin.

---

## Repository layout

```
kind/cluster.yaml                  single-node kind config (pinned node image)
bootstrap/install-istio-ambient.sh Istio ambient installer (pinned 1.25.0)
bootstrap/install-otel-collector.sh OTLP collector + Jaeger exporter
bootstrap/configure-ghcr-pull-auth.py stdin-only, runtime GHCR credential installer
manifests/organs/*.yaml            5 organ Deployments (cosign-gated initContainer)
manifests/mesh/waypoint.yaml       ambient waypoint for inter-organ L7 routing
manifests/otel/collector.yaml      OTLP collector config (DSSE attr-promoting processor)
verify/cosign-init.sh              the fail-closed supply-chain gate
verify/dsse_verify.py              REAL ECDSA-P256 DSSE receipt verifier (make verify-dsse)
verify/run-acceptance.sh           exact per-image health + connected trace acceptance gate
verify/validate_route_ack.py       strict route acknowledgement validator
verify/validate_jaeger_trace.py    fresh parent-linked Jaeger graph validator
demo/greene-demo.sh                June 9 scripted demo
.github/workflows/ci.yml           PR and main-push CI: make up, make verify and acceptance in kind
HONEST_GAPS.md                     everything currently stubbed and why
```

---

## Honest gaps

CI runs the same fail-closed acceptance on pull requests, pushes to `main`, and
manual `main` runs. Main-push evidence binds the event's `before` and `after`
commits to the checked-out source, repository, and branch. A missing or mismatched
event payload fails acceptance. Passing unit or metadata checks does not establish
five-organ runtime acceptance; inspect the separate `build-env` job and its
source-bound acceptance artifact, including any prerequisite failure.

Read [`HONEST_GAPS.md`](./HONEST_GAPS.md) before you trust a green check.
Short version:

- **Kind-cluster five-organ acceptance passes on `main`.** The newest `main` CI
  run, [52365216432](https://github.com/szl-holdings/szl-build-env/actions/runs/52365216432)
  at `9b92d6b` on 2026-12-28, logged `[PASS] five deployments, five exact health
  probes, and one fresh connected five-service trace verified` (MEASURED from
  the job log). This is CI acceptance in kind, not a production deployment.
- **`killinchu` needs the runtime pull Secret.** Local operators install a
  read-only credential with `bootstrap/configure-ghcr-pull-auth.py`; without it
  the `killinchu` pod stays blocked and five-organ acceptance fails closed. CI
  derives the same runtime-only credential from its read-only `GITHUB_TOKEN`.
  On 2026-12-28 GHCR issued an anonymous pull token and served the pinned
  manifest of all five organs, `killinchu` included, and host `make verify`,
  which does not read the Secret, passed 5/5 with no registry credential.
  Whether to keep the pod's credential path is an owner decision. `killinchu`
  is pinned to the digest signed by a push to `refs/heads/main` at `e5ca7b75`;
  the legacy mutable tag is not accepted.
- **DSSE receipt verification is REAL** — `verify/dsse_verify.py`
  (`make verify-dsse`) verifies ECDSA-P256-SHA256 envelopes against
  `keys/cosign.pub`, emitting honest verdicts (`verified` / `unsigned-honest` /
  `FAIL`). The in-collector OTTL processor only promotes the attribute and points
  at this verify hook (OTTL cannot run crypto in-path).
- **The `sentra`, `amaru` and `rosie` images are rebuilt, contract-only
  services.** The repositories now at those names start on 2026-11-18; the
  historical images were signed from different repository ids, and where those
  repositories are now is UNKNOWN. See `HONEST_GAPS.md` §1.
- **SLSA L1 is honest; no L2 claim.** Every image is digest-pinned and
  identity-checked. The host gate also requires exact signed,
  organization-written `slsaprovenance` for `a11oy`, `sentra`, `amaru` and
  `rosie`; `killinchu` reports honest L1. Historical or unavailable source
  repositories remain explicitly labeled as such.

No secrets are committed to this repo. See `HONEST_GAPS.md` § Secrets.

---

## License

Apache-2.0. See [`LICENSE`](./LICENSE).


</details>


---

### Cross-references

- **First step for tower dry-run:** boot `szl-build-env` quickstart first, then proceed to [warhacker-demo](https://github.com/szl-holdings/warhacker-demo) for the full sovereign GPU tower deploy (`make tower-verify`).
- **Production deployment:** [szl-uds-deployment](https://github.com/szl-holdings/szl-uds-deployment) (archived 2026-10-28) was the UDS reference deployment; `szl-build-env` is the laptop dev environment that precedes it.
- **Formal proofs / kernel:** [lutar-lean](https://github.com/szl-holdings/lutar-lean) (kernel `c7c0ba17`)
- **Command platform:** [a11oy](https://github.com/szl-holdings/a11oy) · **Counter-UAS / drones:** [killinchu](https://github.com/szl-holdings/killinchu)

<!-- szl-doctrine-footer -->

---

### Citation & doctrine

Cite this work via [`CITATION.cff`](CITATION.cff). Math foundations: [szl-papers](https://github.com/szl-holdings/szl-papers) · [lutar-lean](https://github.com/szl-holdings/lutar-lean) (kernel `c7c0ba17`).

<sub>Λ Conjecture 1 (not a theorem) · 749/14/163 v11 LOCKED (kernel `c7c0ba17`) · SLSA L1 honest · Section 889 = 5 vendors · [SZL Holdings](https://a-11-oy.com) · Apache-2.0 code · CC-BY-4.0 papers</sub>

Estate on Hugging Face: models, datasets and Spaces are published under the [SZLHOLDINGS](https://huggingface.co/SZLHOLDINGS) org.
