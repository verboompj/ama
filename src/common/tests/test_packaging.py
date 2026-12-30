import importlib.util
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]


def test_internal_small_single_replica_packaging():
    docs = []
    for path in (ROOT / "deploy/apps").glob("*.yaml"):
        if path.name != "kustomization.yaml":
            docs.extend(yaml.safe_load_all(path.read_text()))
    deployments = [d for d in docs if d["kind"] == "Deployment"]
    assert len(deployments) == 4
    for d in deployments:
        assert d["spec"]["replicas"] == 1
        assert d["spec"]["strategy"]["type"] == "Recreate"
        pod = d["spec"]["template"]["spec"]
        assert pod["securityContext"]["runAsNonRoot"]
        assert pod["nodeSelector"]["kubernetes.azure.com/mode"] == "user"
        for c in pod["containers"]:
            assert c["resources"]["requests"] == {"cpu": "50m", "memory": "96Mi"}
            assert c["securityContext"]["readOnlyRootFilesystem"]
    assert all(d["spec"]["type"] == "ClusterIP" for d in docs if d["kind"] == "Service")
    assert not any(d["kind"] in ("Ingress", "HTTPRoute") for d in docs)
    assert len([d for d in docs if d["kind"] == "PersistentVolumeClaim"]) == 4


def test_parameter_render_no_unresolved_placeholders():
    spec = importlib.util.spec_from_file_location("render", ROOT / "src/render_manifests.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    values = {key: "00000000-0000-0000-0000-000000000001" for key in
              ("CASE_CLIENT_ID", "EVIDENCE_CLIENT_ID", "SCORING_CLIENT_ID", "BFF_CLIENT_ID")}
    values.update(ACR_LOGIN_SERVER="example.azurecr.io", APP_TAG="pilot-v1",
                  FOUNDRY_PROJECT_ENDPOINT="", FOUNDRY_MODEL_DEPLOYMENT="")
    rendered = module.render(values)
    assert "${" not in rendered
    assert len(list(yaml.safe_load_all(rendered))) == 19
