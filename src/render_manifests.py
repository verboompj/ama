"""Print envsubst-rendered app manifests; never deploy or write files."""
import os
import re
from pathlib import Path


def render(environment):
    root = Path(__file__).resolve().parents[1] / "deploy" / "apps"
    text = "\n---\n".join(p.read_text(encoding="utf-8") for p in sorted(root.glob("*.yaml"))
                          if p.name != "kustomization.yaml")
    keys = set(re.findall(r"\$\{([A-Z_]+)\}", text))
    missing = keys - environment.keys()
    if missing:
        raise ValueError(f"Missing parameters: {', '.join(sorted(missing))}")
    for key in keys:
        # Restrict to single-line inert YAML string values, not additional manifests.
        if not re.fullmatch(r"[a-zA-Z0-9._:/-]*", environment[key]):
            raise ValueError(f"Unsafe manifest value: {key}")
        if key.endswith("CLIENT_ID"):
            from uuid import UUID
            UUID(environment[key])
    return re.sub(r"\$\{([A-Z_]+)\}", lambda m: environment[m[1]], text)


if __name__ == "__main__":
    print(render(os.environ))
