"""Run the Gateway bootstrap offline against simulated download and apply results."""
import hashlib
import importlib.util
from pathlib import Path
import re
import subprocess
import unittest
from unittest.mock import patch

path = Path(__file__).resolve().parents[1] / "bootstrap" / "apply-gateway-crds.py"
spec = importlib.util.spec_from_file_location("gateway_bootstrap", path)
gateway = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gateway)


class GatewayBootstrapTests(unittest.TestCase):
    def test_expired_redirect_gets_one_fresh_fetch_and_applies_exact_bytes(self):
        manifest = b"the expected upstream manifest\n"
        digest = hashlib.sha256(manifest).hexdigest()
        results = [subprocess.CompletedProcess([], 22, b""), subprocess.CompletedProcess([], 0, manifest), None]
        with patch.object(gateway.subprocess, "run", side_effect=results) as run:
            gateway.apply_release("v1.3.0", digest)
        first, retry, apply = run.call_args_list
        self.assertEqual(first.args[0][-1], f"{gateway.RELEASES}/v1.3.0/standard-install.yaml")
        self.assertRegex(retry.args[0][-1], r"^" + re.escape(first.args[0][-1]) + r"\?request=[0-9a-f]{32}$")
        self.assertEqual(apply.args[0], ["kubectl", "apply", "-f", "-"])
        self.assertEqual(apply.kwargs, {"input": manifest, "check": True})

    def test_default_release_rejects_different_bytes_before_cluster_access(self):
        with patch.object(gateway.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, b"wrong")) as run:
            with self.assertRaisesRegex(ValueError, "digest mismatch"):
                gateway.apply_release(gateway.VERSION, "")
        self.assertEqual(run.call_count, 1)

    def test_download_failure_stops_after_two_attempts(self):
        with patch.object(gateway.subprocess, "run", return_value=subprocess.CompletedProcess([], 22, b"")) as run:
            with self.assertRaisesRegex(RuntimeError, "failed twice"):
                gateway.apply_release(gateway.VERSION, "")
        self.assertEqual(run.call_count, 2)

    def test_invalid_or_unpinned_release_never_starts_a_process(self):
        for version, digest in [(gateway.VERSION, "a"*64), ("v1.3.0", ""), ("../v1.3.0", "a"*64)]:
            with self.subTest(version=version), patch.object(gateway.subprocess, "run") as run:
                with self.assertRaises(ValueError):
                    gateway.apply_release(version, digest)
                run.assert_not_called()
