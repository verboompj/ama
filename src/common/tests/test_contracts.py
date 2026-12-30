import json
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

from conftest import headers

ROOT = Path(__file__).resolve().parents[3]
SPEC = ROOT / "contracts/api/pilot.v1.openapi.yaml"


def contract():
    doc = yaml.safe_load(SPEC.read_text())
    paths = [SPEC, ROOT / "contracts/scoring/crop-score.v1.schema.json"]
    resources = []
    for path in paths:
        if not path.exists():
            continue
        data = yaml.safe_load(path.read_text())
        resources.append((path.as_uri(), Resource.from_contents(
            {"$schema": "https://json-schema.org/draft/2020-12/schema", **data}
        )))
    registry = Registry().with_resources(resources)
    return doc, registry


def validate(schema, instance):
    _, registry = contract()
    Draft202012Validator(
        {"$ref": SPEC.as_uri() + schema}, registry=registry, format_checker=FormatChecker(),
    ).validate(instance)


def test_ai01_openapi_routes_match_implemented_services(services):
    modules, _ = services
    doc, _ = contract()
    actual = {}
    for mod in modules.values():
        for path, operations in mod.app.openapi()["paths"].items():
            if path.startswith("/api/"):
                continue  # Thin BFF pass-through is documented in src/README.md.
            actual.setdefault(path, set()).update(operations)
    assert set(actual) == set(doc["paths"])
    for path, methods in actual.items():
        assert methods == set(doc["paths"][path]) - {"parameters", "servers"}


def test_ai01_openapi_create_command_and_error_receipts(services, case):
    modules, clients = services
    doc, _ = contract()
    for model, schema in (("CreateCase", "CreateCase"), ("Command", "Command")):
        runtime = getattr(modules["case-api"], model).model_json_schema()
        published = doc["components"]["schemas"][schema]
        assert runtime["required"] == published["required"]
        assert set(runtime["properties"]) == set(published["properties"])
    validate("#/components/schemas/Case", case)
    response = clients["case-api"].get("/v1/cases/not-a-uuid", headers=headers())
    validate("#/components/responses/Error/content/application~1json/schema", response.json())


def test_ai01_durable_material_event_contract(services, case):
    modules, _ = services
    with modules["case-api"].repo.transaction() as db:
        rows = db.execute("SELECT body FROM journal").fetchall()
    schema = json.loads((ROOT / "contracts/api/material-event.v1.schema.json").read_text())
    for row in rows:
        Draft202012Validator(schema, format_checker=FormatChecker()).validate(json.loads(row[0]))
