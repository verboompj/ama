"""Pilot workflow plumbing. No Azure operations run merely by importing this file.

ARM owns resources; this runner invokes roots, AML jobs, and application packaging.
Only the explicit preview/deploy/ml-download commands contact Azure.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / ".pipeline-evidence"
SUBSCRIPTION = "3b482d28-dd69-4075-8065-719a41948ee2"
TENANT = "16b3c013-d300-468d-ac64-7eda0820b6d3"
LOCATION = "swedencentral"


def redact(text: str) -> str:
    # Public configuration may still contain an operations contact.
    contact = os.getenv("AMA_ALERT_EMAIL", "")
    return text.replace(contact, "[redacted contact]") if contact else text


def save(name: str, text: str) -> None:
    EVIDENCE.mkdir(exist_ok=True)
    (EVIDENCE / name).write_text(redact(text), encoding="utf-8")


def record(name: str, status: str, detail: str) -> None:
    save(name + ".status.json", json.dumps({
        "status": status, "detail": detail, "revision": os.getenv("GITHUB_SHA", "local"),
        "run": os.getenv("GITHUB_RUN_ID", "local"),
        "attempt": os.getenv("GITHUB_RUN_ATTEMPT", "local"),
    }, indent=2))


def run(args: list[str], name: str, *, check: bool = True,
        echo: bool = True, capture_evidence: bool = True,
        cwd: Path = ROOT, env: dict | None = None) -> subprocess.CompletedProcess:
    # No shell interpolation; do not capture login tokens or credentials here.
    try:
        result = subprocess.run(args, cwd=cwd, env=env, text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except OSError as error:
        result = subprocess.CompletedProcess(args, 127, "", str(error))
    diagnostics = (f"$ {shlex.join(args)}\nexit={result.returncode}\n"
                   f"{result.stdout}\n{result.stderr}")
    if capture_evidence:
        save(name + ".log", diagnostics)
    if echo:
        print(redact(diagnostics), flush=True)
    if check and result.returncode:
        raise RuntimeError(f"{name} exited {result.returncode}; see evidence/job log")
    return result


def az(args: list[str], name: str, **kwargs) -> subprocess.CompletedProcess:
    # Windows local sanity checks do not call this; workflows use Linux runners.
    return run(["az", *args, "--only-show-errors"], name, **kwargs)


def account_guard() -> None:
    if os.getenv("GITHUB_REF") != "refs/heads/main":
        raise RuntimeError("Deployment/preview is restricted to refs/heads/main")
    if os.getenv("GITHUB_REPOSITORY") != "verboompj/ama":
        raise RuntimeError("Unexpected repository")
    if (os.getenv("AZURE_SUBSCRIPTION_ID") != SUBSCRIPTION
            or os.getenv("AZURE_TENANT_ID") != TENANT):
        raise RuntimeError("Repository variables do not identify the authorised FDPO target")
    result = az(["account", "show", "--query", "{id:id,tenantId:tenantId}", "-o", "json"],
                "azure-context")
    actual = json.loads(result.stdout)
    if actual != {"id": SUBSCRIPTION, "tenantId": TENANT}:
        raise RuntimeError("Azure login context differs from authorised FDPO target")


def foundation_name() -> str:
    return os.getenv("AMA_FOUNDATION_DEPLOYMENT", "ama-pilot-foundation")


def ai_group() -> str:
    return os.getenv("AMA_AI_RESOURCE_GROUP", "rg-ama-pilot-ai")


def ai_name() -> str:
    return os.getenv("AMA_AI_DEPLOYMENT", "ama-pilot-ai")


def foundation() -> dict:
    value = json.loads(az([
        "deployment", "sub", "show", "--name", foundation_name(), "--query",
        "properties.outputs.foundation.value", "-o", "json",
    ], "read-foundation", capture_evidence=False, echo=False).stdout)
    required = ("platformRgId", "aksRgId", "clusterId", "registryId", "loginServer")
    if not isinstance(value, dict) or not all(value.get(k) for k in required):
        raise RuntimeError("Missing foundation output contract; deploy foundation first")
    # Only the actual public interface fields required by this pipeline are retained.
    result = {k: value[k] for k in required}
    for key in ("clusterId", "registryId", "platformRgId", "aksRgId"):
        if not result[key].lower().startswith(f"/subscriptions/{SUBSCRIPTION}/".lower()):
            raise RuntimeError("Foundation output points outside authorised subscription")
    save("foundation-interface.json", json.dumps(result, indent=2))
    return result


def ai_outputs() -> dict:
    value = json.loads(az([
        "deployment", "group", "show", "-g", ai_group(), "-n", ai_name(),
        "--query", "properties.outputs", "-o", "json",
    ], "read-ai", capture_evidence=False, echo=False).stdout)
    allowed = ("amlWorkspaceName", "amlWorkspaceResourceId", "amlComputeName",
               "foundryEndpoint", "foundryProjectEndpoint", "foundryProjectName",
               "foundryAccountName", "modelDeploymentNames", "storageAccountName")
    result = {k: value[k]["value"] for k in allowed if k in (value or {})}
    if not result.get("amlWorkspaceName"):
        raise RuntimeError("Missing amlWorkspaceName in AI outputs; deploy AI first")
    save("ai-interface.json", json.dumps(result, indent=2))
    return result


def arm_args(stage: str) -> list[str]:
    if stage == "foundation":
        return ["deployment", "sub", "--name", foundation_name(), "--location", LOCATION,
                "--template-file", "infra/main.bicep",
                "--parameters", "infra/environments/poc.bicepparam"]
    if stage == "ai":
        return ["deployment", "group", "--name", ai_name(), "--resource-group", ai_group(),
                "--template-file", "infra/ai/main.bicep",
                "--parameters", "infra/ai/environments/pilot.bicepparam"]
    raise ValueError(stage)


def preview(stage: str) -> None:
    account_guard()
    if stage == "ai":
        exists = az(["group", "exists", "-n", ai_group(), "-o", "tsv"], "ai-group-exists")
        if exists.stdout.strip().lower() != "true":
            record("ai-what-if", "BLOCKED",
                   "AI resource group absent. Preview-only never creates it; no AI what-if ran.")
            raise RuntimeError("AI what-if requires an existing group; advisory finding")
    args = arm_args(stage)
    args.insert(2, "what-if")
    result = az([*args, "--no-pretty-print", "-o", "json"], stage + "-what-if", check=False)
    record(stage + "-what-if", "PASS" if result.returncode == 0 else "FAIL",
           "ARM preview only; not deployment permission or runtime validation.")
    if result.returncode:
        raise RuntimeError("Advisory what-if failure")


def deploy_arm(stage: str) -> None:
    if stage == "ai":
        exists = az(["group", "exists", "-n", ai_group(), "-o", "tsv"], "ai-group-exists")
        if exists.stdout.strip().lower() != "true":
            az(["group", "create", "-n", ai_group(), "-l", LOCATION, "--tags",
                "environment=pilot", "workload=ama", "owner=paul.verboom", "costCenter=pilot",
                "--query", "properties.provisioningState", "-o", "tsv"], "create-ai-group")
        # On a fresh target preview was blocked; now run the real preview before create.
        try:
            preview("ai")
        except RuntimeError as error:
            print(f"ADVISORY: {error}", flush=True)
    args = arm_args(stage)
    args.insert(2, "create")
    az([*args, "--query", "properties.provisioningState", "-o", "tsv"], stage + "-create")
    if stage == "foundation":
        foundation()
    else:
        ai_outputs()


def ml_deploy() -> None:
    ai = ai_outputs()
    if ai.get("amlComputeName") != "cpu-cluster":
        raise RuntimeError("AI output does not provide the contracted cpu-cluster")
    result = az([
        "ml", "job", "create", "--file", "ml/jobs/generate-and-train.yml",
        "--resource-group", ai_group(), "--workspace-name", ai["amlWorkspaceName"],
        "--set", "compute=azureml:cpu-cluster", "--query", "name", "-o", "tsv",
    ], "ml-submit")
    job = result.stdout.strip()
    if not re.fullmatch(r"[\w.-]+", job):
        raise RuntimeError("AML returned an invalid job name")
    save("ml-job.json", json.dumps({"name": job, "workspace": ai["amlWorkspaceName"],
                                   "group": ai_group()}, indent=2))
    # Poll the service state without dumping user logs into public workflow output.
    # A CLI stream exit code alone is not a reliable success criterion.
    deadline = time.monotonic() + 100 * 60
    while time.monotonic() < deadline:
        state = az(["ml", "job", "show", "-n", job, "-g", ai_group(),
                    "-w", ai["amlWorkspaceName"], "--query", "status", "-o", "tsv"],
                   "ml-state", echo=False).stdout.strip()
        print(f"AML job {job}: {state}", flush=True)
        if state == "Completed":
            record("ml-job", "PASS", f"{job} completed; this is not model promotion.")
            return
        if state in ("Failed", "Canceled", "Cancelled", "NotResponding"):
            record("ml-job", "FAIL", f"{job} ended in {state}.")
            raise RuntimeError(f"AML job ended in {state}")
        time.sleep(30)
    raise RuntimeError("AML job still running after 100 minutes; inspect/cancel it manually")


def ml_download() -> None:
    account_guard()
    path = EVIDENCE / "ml-job.json"
    if not path.exists():
        record("ml-download", "NOT RUN", "No submitted job name available.")
        return
    job = json.loads(path.read_text(encoding="utf-8"))
    az(["ml", "job", "download", "-n", job["name"], "-g", job["group"],
        "-w", job["workspace"], "--all", "--download-path",
        str(EVIDENCE / "ml-outputs")], "ml-download")


def app_deploy() -> None:
    import yaml  # Installed only for app packaging / validation, never used for login.

    f = foundation()
    ai = ai_outputs()
    registry = f["registryId"].split("/")[-1]
    cluster = f["clusterId"].split("/")[-1]
    group = f["aksRgId"].split("/")[-1]
    revision = os.environ["GITHUB_SHA"]
    tag = "sha-" + revision
    mode = os.getenv("AMA_ACR_BUILD_MODE", "docker")
    context_mode = os.getenv("AMA_APP_BUILD_CONTEXT", "repository")
    if mode not in ("docker", "tasks") or context_mode not in ("service", "repository"):
        raise RuntimeError("Invalid ACR build mode/context")
    dockerfiles = sorted((ROOT / "src").glob("*/Dockerfile"))
    if not dockerfiles:
        raise RuntimeError("No service Dockerfiles supplied by application owner")
    values = {
        "ACR_LOGIN_SERVER": f["loginServer"], "IMAGE_TAG": tag, "APP_TAG": tag,
        "AZURE_SUBSCRIPTION_ID": SUBSCRIPTION, "AZURE_TENANT_ID": TENANT,
        "AZURE_RESOURCE_GROUP": ai_group(),
        "AML_WORKSPACE_NAME": ai["amlWorkspaceName"],
        "FOUNDRY_ENDPOINT": ai.get("foundryEndpoint", ""),
        "FOUNDRY_PROJECT_ENDPOINT": ai.get("foundryProjectEndpoint", ""),
        "FOUNDRY_PROJECT_NAME": ai.get("foundryProjectName", ""),
        "FOUNDRY_MODEL_DEPLOYMENT": (
            os.getenv("AMA_FOUNDRY_MODEL_DEPLOYMENT")
            or next(iter(ai.get("modelDeploymentNames", [])), "")
        ),
        **{key: os.getenv(key, "") for key in
           ("CASE_CLIENT_ID", "EVIDENCE_CLIENT_ID", "SCORING_CLIENT_ID", "BFF_CLIENT_ID")},
    }
    manifest_paths = sorted(p for p in (ROOT / "deploy/apps").rglob("*")
                            if p.suffix in (".yaml", ".yml")
                            and p.name not in ("kustomization.yaml", "kustomization.yml"))
    if not manifest_paths:
        raise RuntimeError("No application manifests supplied")
    # Check configuration contracts before spending time/money building images.
    for path in manifest_paths:
        for token in re.findall(r"\$\{([A-Z_][A-Z_0-9]*)\}", path.read_text(encoding="utf-8")):
            if not values.get(token):
                raise RuntimeError(f"Missing/unknown public manifest binding: {token}")
    if mode == "docker":
        # Requires a private runner with registry+regional-data-endpoint DNS/routing.
        # az acr login uses the OIDC-authenticated principal, never registry admin keys.
        az(["acr", "login", "-n", registry], "acr-login")
    images = {}
    for dockerfile in dockerfiles:
        service = dockerfile.parent.name
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", service):
            raise RuntimeError("Unsupported service name")
        image = f"{f['loginServer']}/ama/{service}:{tag}"
        context = dockerfile.parent if context_mode == "service" else ROOT
        if mode == "tasks":
            pool = os.getenv("AMA_ACR_AGENT_POOL", "")
            if not pool:
                raise RuntimeError("Private ACR Tasks requires an existing dedicated agent pool")
            az(["acr", "build", "-r", registry, "--agent-pool", pool,
                "-t", f"ama/{service}:{tag}", "-f", str(dockerfile), str(context)],
               "build-" + service)
        else:
            run(["docker", "build", "-t", image, "-f", str(dockerfile), str(context)],
                "build-" + service)
            run(["docker", "push", image], "push-" + service)
        images[service] = image
    save("images.json", json.dumps(images, indent=2))

    # Render a temporary deployment bundle, never edit application-owned inputs.
    documents = []
    deployments = []
    matched = set()
    for path in manifest_paths:
        text = path.read_text(encoding="utf-8")
        for key, value in values.items():
            text = text.replace("${" + key + "}", str(value))
        if re.search(r"\$\{[A-Z_][A-Z_0-9]*\}", text):
            raise RuntimeError(f"Unresolved manifest variable in {path.relative_to(ROOT)}")
        for document in yaml.safe_load_all(text):
            if not document:
                continue
            if document.get("kind") == "Secret":
                raise RuntimeError("Inline Kubernetes Secrets are outside this OIDC-only contract")
            spec = document.get("spec", {})
            podspec = spec.get("template", {}).get("spec", {})
            if document.get("kind") == "CronJob":
                podspec = spec.get("jobTemplate", {}).get("spec", {}).get("template", {}).get("spec", {})
            for container in podspec.get("containers", []) + podspec.get("initContainers", []):
                old = container.get("image", "")
                service = old.rsplit("/", 1)[-1].split(":")[0].split("@")[0]
                if service in images:
                    container["image"] = images[service]
                    matched.add(service)
            if document.get("kind") == "Deployment":
                metadata = document["metadata"]
                namespace = metadata.get("namespace", os.getenv("AMA_APP_NAMESPACE", "ama-pilot"))
                for item in (metadata["name"], namespace):
                    if not re.fullmatch(r"[a-z0-9][a-z0-9.-]*", item):
                        raise RuntimeError("Invalid deployment/namespace name")
                deployments.append((namespace, metadata["name"]))
            documents.append(document)
    if not matched:
        raise RuntimeError("No built service matches any manifest image basename")
    if matched != set(images):
        record("image-manifest-coverage", "NOT RUN",
               "Images built but not deployed (may be export-only tools): "
               + ", ".join(sorted(set(images) - matched)))
    with tempfile.TemporaryDirectory(prefix="ama-manifests-") as directory:
        bundle = Path(directory) / "pilot.yaml"
        # A fresh namespace must precede all its namespaced resources.
        documents.sort(key=lambda doc: 0 if doc.get("kind") == "Namespace" else 1)
        bundle.write_text(yaml.safe_dump_all(documents, sort_keys=False), encoding="utf-8")
        namespace = os.getenv("AMA_APP_NAMESPACE", "ama-pilot")
        if not re.fullmatch(r"[a-z0-9][a-z0-9.-]*", namespace):
            raise RuntimeError("Invalid app namespace")
        commands = [f"kubectl apply -n {namespace} -f pilot.yaml"]
        for ns, deployment in deployments:
            commands.append(f"kubectl rollout status -n {ns} deployment/{deployment} --timeout=300s")
        result = az([
            "aks", "command", "invoke", "-g", group, "-n", cluster,
            "--command", " && ".join(commands), "--file", str(bundle), "-o", "json",
        ], "aks-apply", capture_evidence=False, echo=False)
        response = json.loads(result.stdout)
        # ARM success does not imply the remote kubectl command succeeded.
        save("aks-apply.json", json.dumps(response, indent=2))
        if response.get("exitCode") != 0:
            raise RuntimeError("AKS remote command failed or did not return an exitCode")
    record("app", "PASS", "Images pushed, manifests applied, Deployment rollouts completed.")


def validate_bicep() -> None:
    failures = 0
    az(["version", "-o", "json"], "az-version", check=False)
    az(["bicep", "version"], "bicep-version", check=False)
    files = sorted((ROOT / "infra").rglob("*.bicep"))
    if not files:
        raise RuntimeError("No Bicep inputs found")
    with tempfile.TemporaryDirectory(prefix="ama-bicep-") as directory:
        for index, file in enumerate(files):
            name = str(file.relative_to(ROOT)).replace("/", "_").replace("\\", "_")
            for operation in ("build", "lint"):
                args = ["bicep", operation, "--file", str(file)]
                if operation == "build":
                    args += ["--outfile", str(Path(directory) / f"{index}.json")]
                result = az(args, f"{operation}-{name}", check=False)
                failures += result.returncode != 0
    # Missing AI files are a finding, not silently counted as coverage.
    if not (ROOT / "infra/ai/main.bicep").exists():
        record("ai-inputs", "BLOCKED", "AI root not yet supplied; it was not validated.")
        failures += 1
    record("bicep", "FAIL" if failures else "PASS",
           f"{len(files)} Bicep files built/linted; {failures} failed/missing checks. "
           "All diagnostics retained; no linter rules suppressed.")
    if failures:
        raise RuntimeError("Advisory Bicep findings")


def tests(scope: str) -> None:
    source = ROOT / scope
    if not source.exists():
        record("pytest-" + scope, "BLOCKED", "Input directory not yet supplied.")
        raise RuntimeError("Missing test inputs")
    failures = 0
    for name in ("requirements.txt", "requirements-dev.txt"):
        requirements = source / name
        if requirements.exists():
            result = run([sys.executable, "-m", "pip", "install", "-r", str(requirements)],
                         f"install-{scope}-{name}", check=False)
            failures += result.returncode != 0
    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join(
        [str(ROOT), str(source), *[str(p) for p in source.iterdir() if p.is_dir()]]
    )
    run([sys.executable, "--version"], f"python-{scope}-version", check=False)
    run([sys.executable, "-m", "pip", "freeze"], f"packages-{scope}", check=False)
    EVIDENCE.mkdir(exist_ok=True)
    result = run([sys.executable, "-m", "pytest", str(source), "-ra",
                  "--junitxml", str(EVIDENCE / f"pytest-{scope}.xml")],
                 "pytest-" + scope, check=False, env=env)
    failures += result.returncode != 0
    record("pytest-" + scope, "FAIL" if failures else "PASS",
           f"Dependency installation + pytest; pytest exit={result.returncode}. "
           "No tests collected (exit 5) is a finding, never PASS.")
    if failures:
        raise RuntimeError("Advisory pytest/dependency findings")


def summary() -> None:
    path = os.getenv("GITHUB_STEP_SUMMARY")
    lines = ["## Pilot stage evidence", "",
             "Validation/preview findings are advisory; deployment failures are not.", ""]
    for item in sorted(EVIDENCE.glob("*.status.json")):
        value = json.loads(item.read_text(encoding="utf-8"))
        lines.append(f"- **{item.name.removesuffix('.status.json')}**: "
                     f"{value['status']} — {value['detail']}")
    lines += ["", f"Preview step outcome: {os.getenv('PREVIEW_OUTCOME', 'NOT RUN')}.",
              "Tool setup/authentication failures are visible in the step log. "
              "Artifacts contain raw diagnostics and allowlisted resource interfaces."]
    text = "\n".join(lines) + "\n"
    save("summary.md", text)
    if path:
        with open(path, "a", encoding="utf-8") as file:
            file.write(text)
    print(text)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("preview", "deploy", "ml-download",
                                            "validate-bicep", "test", "summary"))
    parser.add_argument("--stage", choices=("foundation", "ai", "ml", "app"))
    parser.add_argument("--scope", choices=("ml", "src"))
    args = parser.parse_args()
    if args.command == "preview":
        if args.stage not in ("foundation", "ai"):
            parser.error("preview requires an ARM stage")
        preview(args.stage)
    elif args.command == "deploy":
        account_guard()
        if args.stage in ("foundation", "ai"):
            deploy_arm(args.stage)
        elif args.stage == "ml":
            ml_deploy()
        elif args.stage == "app":
            app_deploy()
        else:
            parser.error("deploy requires --stage")
    elif args.command == "ml-download":
        ml_download()
    elif args.command == "validate-bicep":
        validate_bicep()
    elif args.command == "test":
        if not args.scope:
            parser.error("test requires --scope")
        tests(args.scope)
    else:
        summary()


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(redact(f"ERROR: {error}"), file=sys.stderr)
        record("last-invocation", "FAIL", str(error))
        sys.exit(1)
