#!/usr/bin/env bash
# greene-demo.sh — scripted demo for the June 9 meeting.
#
# Golden narrative:
#   1. Bring up the full stack on kind (5 organs + Istio ambient + OTel).
#   2. Run the honest cosign + SLSA gate — show NOTHING is faked.
#   3. Send one test request and watch a single traceparent propagate across organs.
#   4. Show the DSSE receipt chain (REAL ECDSA-P256 verification; honest verdicts).
#
# Designed to be paused between beats. Set DEMO_AUTO=1 to run start-to-finish.
set -uo pipefail
cd "$(dirname "$0")/.." || exit 1

NAMESPACE="${NAMESPACE:-szl}"
DEMO_AUTO="${DEMO_AUTO:-0}"

bold(){ printf '\n\033[1m=== %s ===\033[0m\n' "$*"; }
pause(){ [ "$DEMO_AUTO" = "1" ] && return; read -rp $'\n[enter to continue] '; }

bold "SZL Build Env demo — Doctrine v11 749/14/163 @ c7c0ba17 (NOT Iron Bank)"
echo "Mesh: Istio ambient (ztunnel + waypoint). Telemetry: OpenTelemetry -> Jaeger."
pause

bold "Beat 1/4 — bring up the whole stack"
echo "\$ make up"
make up
pause

bold "Beat 2/4 — honest supply-chain gate (cosign + slsa-verifier, fail-closed)"
echo "Watch: every organ must verify. A registry access or signature failure, or"
echo "missing or invalid provenance for a11oy, sentra, amaru or rosie, is a hard"
echo "FAIL, never a KNOWN-GAP. killinchu provenance that slsa-verifier finds"
echo "absent, or from a builder it does not trust, shows as honest L1 and passes."
echo "\$ make verify"
make verify || true
pause

bold "Beat 3/4 — one request, one traceparent, across all organs"
echo "\$ make trace"
make trace || true
echo ""
echo "Open the trace tree in Jaeger:  http://localhost:16686"
pause

bold "Beat 4/4 — DSSE receipt chain"
echo "The OTel collector promotes szl.dsse.receipt attributes onto each span so the"
echo "receipt chain is queryable. Verification is REAL: verify/dsse_verify.py"
echo "(make verify-dsse) checks ECDSA-P256-SHA256 envelopes against keys/cosign.pub,"
echo "emitting honest verdicts (verified / unsigned-honest / FAIL) — see HONEST_GAPS.md § DSSE."
echo ""
echo "Receipt chain spans for the demo trace:"
kubectl -n "$NAMESPACE" logs deploy/opentelemetry-collector 2>/dev/null \
  | grep -i "szl.dsse" | tail -20 \
  || echo "   (no DSSE attributes emitted; see HONEST_GAPS.md § DSSE)"
pause

bold "Demo complete"
echo "Verdict matrix above is the honest state. To reset:  make down"
