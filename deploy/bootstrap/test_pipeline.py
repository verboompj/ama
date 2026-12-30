"""Offline author checks; all Azure/Docker calls are mocked."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location("pilot_pipeline", Path(__file__).with_name("pipeline.py"))
pipeline = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(pipeline)


def result(stdout="", code=0):
    return subprocess.CompletedProcess([], code, stdout, "")


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for name, value in (("ROOT", self.root), ("EVIDENCE", self.root / "evidence")):
            p = patch.object(pipeline, name, value)
            p.start()
            self.addCleanup(p.stop)

    def test_import_has_no_operations(self):
        with patch("subprocess.run", side_effect=AssertionError("not offline")):
            SPEC.loader.exec_module(pipeline)
        # Restore the test root after the import-only assertion.
        pipeline.ROOT, pipeline.EVIDENCE = self.root, self.root / "evidence"

    def test_foundation_preview_never_creates(self):
        with patch.object(pipeline, "account_guard"), patch.object(
            pipeline, "az", return_value=result("{}")
        ) as az:
            pipeline.preview("foundation")
        args = az.call_args.args[0]
        self.assertEqual(args[:3], ["deployment", "sub", "what-if"])
        self.assertNotIn("create", args)

    def test_missing_ai_group_preview_is_advisory_no_write(self):
        with patch.object(pipeline, "account_guard"), patch.object(
            pipeline, "az", return_value=result("false\n")
        ) as az:
            with self.assertRaises(RuntimeError):
                pipeline.preview("ai")
        self.assertEqual(az.call_count, 1)
        self.assertEqual(az.call_args.args[0][:2], ["group", "exists"])
        status = json.loads((pipeline.EVIDENCE / "ai-what-if.status.json").read_text())
        self.assertEqual(status["status"], "BLOCKED")

    def test_failed_what_if_has_failed_evidence(self):
        with patch.object(pipeline, "account_guard"), patch.object(
            pipeline, "az", return_value=result("{}", 1)
        ):
            with self.assertRaises(RuntimeError):
                pipeline.preview("foundation")
        status = json.loads((pipeline.EVIDENCE / "foundation-what-if.status.json").read_text())
        self.assertEqual(status["status"], "FAIL")

    def test_ai_preview_failure_does_not_block_real_create(self):
        with patch.object(pipeline, "preview", side_effect=RuntimeError("advisory")), \
             patch.object(pipeline, "ai_outputs"), \
             patch.object(pipeline, "az", return_value=result("Succeeded")) as az:
            pipeline.deploy_arm("ai")
        self.assertEqual(az.call_count, 3)
        self.assertEqual(az.call_args.args[0][:3], ["deployment", "group", "create"])

    def test_wrong_subscription_is_rejected_before_cloud_read(self):
        with patch.dict(os.environ, {
            "GITHUB_REF": "refs/heads/main", "GITHUB_REPOSITORY": "verboompj/ama",
            "AZURE_SUBSCRIPTION_ID": "other", "AZURE_TENANT_ID": pipeline.TENANT,
        }), patch.object(pipeline, "az") as az:
            with self.assertRaises(RuntimeError):
                pipeline.account_guard()
        az.assert_not_called()

    def test_wrong_branch_is_rejected(self):
        with patch.dict(os.environ, {"GITHUB_REF": "refs/heads/topic"}), \
             patch.object(pipeline, "az") as az:
            with self.assertRaises(RuntimeError):
                pipeline.account_guard()
        az.assert_not_called()

    def test_actual_azure_context_is_checked(self):
        with patch.dict(os.environ, {
            "GITHUB_REF": "refs/heads/main", "GITHUB_REPOSITORY": "verboompj/ama",
            "AZURE_SUBSCRIPTION_ID": pipeline.SUBSCRIPTION,
            "AZURE_TENANT_ID": pipeline.TENANT,
        }), patch.object(pipeline, "az", return_value=result(json.dumps({
            "id": "other", "tenantId": pipeline.TENANT,
        }))):
            with self.assertRaisesRegex(RuntimeError, "context differs"):
                pipeline.account_guard()

    def test_contact_is_redacted_in_artifact(self):
        with patch.dict(os.environ, {"AMA_ALERT_EMAIL": "ops@example.invalid"}):
            pipeline.save("example.log", "contact ops@example.invalid")
        self.assertNotIn("ops@example.invalid", (pipeline.EVIDENCE / "example.log").read_text())

    def test_missing_ml_submission_does_not_download(self):
        with patch.object(pipeline, "account_guard"), patch.object(pipeline, "az") as az:
            pipeline.ml_download()
        az.assert_not_called()

    def test_ml_failure_is_deployment_failure(self):
        with patch.object(pipeline, "ai_outputs", return_value={
            "amlWorkspaceName": "workspace", "amlComputeName": "cpu-cluster"
        }), patch.object(pipeline, "az", side_effect=[result("job-1"), result("Failed")]):
            with self.assertRaisesRegex(RuntimeError, "ended in Failed"):
                pipeline.ml_deploy()

    def test_app_remote_exit_code_is_checked(self):
        folder = self.root / "src/service"
        folder.mkdir(parents=True)
        (folder / "Dockerfile").write_text("FROM scratch\n")
        manifests = self.root / "deploy/apps"
        manifests.mkdir(parents=True)
        (manifests / "app.yml").write_text(
            "apiVersion: apps/v1\nkind: Deployment\nmetadata:\n  name: service\n"
            "spec:\n  template:\n    spec:\n      containers:\n"
            "      - name: service\n        image: placeholder/ama/service:latest\n"
        )
        interface = {
            "registryId": "/registries/test", "clusterId": "/clusters/test",
            "aksRgId": "/groups/test", "loginServer": "test.azurecr.io",
        }
        with patch.dict(os.environ, {"GITHUB_SHA": "a" * 40, "AMA_ACR_BUILD_MODE": "docker"}), \
             patch.object(pipeline, "foundation", return_value=interface), \
             patch.object(pipeline, "ai_outputs", return_value={"amlWorkspaceName": "workspace"}), \
             patch.object(pipeline, "run", return_value=result()), \
             patch.object(pipeline, "az", side_effect=[
                 result(), result(json.dumps({"exitCode": 7, "logs": "apply failed"}))
             ]):
            with self.assertRaisesRegex(RuntimeError, "remote command failed"):
                pipeline.app_deploy()

    def test_missing_workload_binding_prevents_build(self):
        folder = self.root / "src/service"
        folder.mkdir(parents=True)
        (folder / "Dockerfile").write_text("FROM scratch\n")
        manifests = self.root / "deploy/apps"
        manifests.mkdir(parents=True)
        (manifests / "app.yml").write_text("value: '${CASE_CLIENT_ID}'\n")
        with patch.dict(os.environ, {
            "GITHUB_SHA": "a" * 40, "CASE_CLIENT_ID": "", "AMA_ACR_BUILD_MODE": "docker",
        }), patch.object(pipeline, "foundation", return_value={
            "registryId": "/registries/test", "clusterId": "/clusters/test",
            "aksRgId": "/groups/test", "loginServer": "test.azurecr.io",
        }), patch.object(pipeline, "ai_outputs", return_value={
            "amlWorkspaceName": "workspace",
        }), patch.object(pipeline, "run") as run:
            with self.assertRaisesRegex(RuntimeError, "CASE_CLIENT_ID"):
                pipeline.app_deploy()
        run.assert_not_called()

    def test_app_tag_identity_and_namespace_rendering(self):
        import yaml

        folder = self.root / "src/service"
        folder.mkdir(parents=True)
        (folder / "Dockerfile").write_text("FROM scratch\n")
        manifests = self.root / "deploy/apps"
        manifests.mkdir(parents=True)
        (manifests / "app.yml").write_text(
            "apiVersion: apps/v1\nkind: Deployment\nmetadata:\n  name: service\n"
            "  namespace: ama-pilot\n  annotations:\n    client: '${CASE_CLIENT_ID}'\n"
            "spec:\n  template:\n    spec:\n      containers:\n"
            "      - name: service\n        image: '${ACR_LOGIN_SERVER}/ama/service:${APP_TAG}'\n"
            "---\napiVersion: v1\nkind: Namespace\nmetadata:\n  name: ama-pilot\n"
        )

        def fake_az(args, *unused, **kwargs):
            if args[:3] == ["aks", "command", "invoke"]:
                bundle = Path(args[args.index("--file") + 1])
                docs = list(yaml.safe_load_all(bundle.read_text()))
                self.assertEqual(docs[0]["kind"], "Namespace")
                self.assertEqual(docs[1]["metadata"]["annotations"]["client"], "workload-id")
                self.assertIn("sha-" + "a" * 40, docs[1]["spec"]["template"]["spec"]["containers"][0]["image"])
                self.assertIn("-n ama-pilot", args[args.index("--command") + 1])
                return result(json.dumps({"exitCode": 0, "logs": "ok"}))
            return result()

        with patch.dict(os.environ, {
            "GITHUB_SHA": "a" * 40, "CASE_CLIENT_ID": "workload-id",
            "AMA_ACR_BUILD_MODE": "docker", "AMA_APP_NAMESPACE": "ama-pilot",
        }), patch.object(pipeline, "foundation", return_value={
            "registryId": "/registries/test", "clusterId": "/clusters/test",
            "aksRgId": "/groups/test", "loginServer": "test.azurecr.io",
        }), patch.object(pipeline, "ai_outputs", return_value={
            "amlWorkspaceName": "workspace",
        }), patch.object(pipeline, "run", return_value=result()), \
             patch.object(pipeline, "az", side_effect=fake_az):
            pipeline.app_deploy()


if __name__ == "__main__":
    unittest.main()
