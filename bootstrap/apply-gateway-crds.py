"""Apply the official Gateway API release manifest only after validating its digest."""
import hashlib
import os
import re
import subprocess
import sys
from uuid import uuid4

VERSION = "v1.2.1"
SHA256 = "97598bf6ab3b33b9b5c5432bdd24de091e4e9c3aa0575ebb0710a2a19cd64d64"
RELEASES = "https://github.com/kubernetes-sigs/gateway-api/releases/download"


def apply_release(version, digest):
    if not re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+(?:-[A-Za-z0-9.-]+)?", version):
        raise ValueError("Invalid GATEWAY_API_VERSION")
    if version == VERSION:
        if digest and digest != SHA256:
            raise ValueError(f"Conflicting digest for the pinned release {VERSION}")
        digest = SHA256
    if not re.fullmatch(r"[0-9a-f]{64}", digest):
        raise ValueError("Set GATEWAY_API_SHA256 to the official manifest digest for this release")

    url = f"{RELEASES}/{version}/standard-install.yaml"
    for attempt in range(2):
        # Some runners receive an expired signed asset redirect (HTTP 618).
        # A fresh query changes its cache key while retaining the pinned bytes.
        request_url = url if attempt == 0 else f"{url}?request={uuid4().hex}"
        result = subprocess.run(
            ["curl", "--fail", "--silent", "--show-error", "--location",
             "--proto", "=https", "--proto-redir", "=https", "--connect-timeout", "10",
             "--max-time", "45", "--max-filesize", "8388608",
             "--header", "Cache-Control: no-cache", request_url],
            stdout=subprocess.PIPE, check=False,
        )
        if result.returncode == 0:
            break
        print(f"Gateway API {version} download attempt {attempt + 1}/2 failed (curl {result.returncode})",
              file=sys.stderr, flush=True)
    else:
        raise RuntimeError(f"Gateway API {version} manifest download failed twice")

    actual = hashlib.sha256(result.stdout).hexdigest()
    if actual != digest:
        raise ValueError(f"Gateway API {version} digest mismatch: expected {digest}, received {actual}")
    print(f"Applying Gateway API {version} manifest ({len(result.stdout)} bytes, sha256:{actual})", flush=True)
    subprocess.run(["kubectl", "apply", "-f", "-"], input=result.stdout, check=True)


if __name__ == "__main__":
    try:
        apply_release(os.environ.get("GATEWAY_API_VERSION") or VERSION, os.environ.get("GATEWAY_API_SHA256", ""))
    except (OSError, RuntimeError, ValueError, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
