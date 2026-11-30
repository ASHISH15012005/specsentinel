import hashlib
from typing import Any
from app.models import ChangeFinding
from app.core.openapi_parser import normalize_operations

def _id(category: str, location: str, detail: str) -> str:
    raw = f"{category}|{location}|{detail}".encode()
    return hashlib.sha1(raw).hexdigest()[:10]

def _schema_properties(schema: dict[str, Any]) -> dict[str, Any]:
    return schema.get("properties", {}) if isinstance(schema, dict) else {}

def compare_specs(old_spec: dict[str, Any], new_spec: dict[str, Any]) -> list[ChangeFinding]:
    old_ops = normalize_operations(old_spec)
    new_ops = normalize_operations(new_spec)
    findings: list[ChangeFinding] = []

    def add(category: str, severity: str, location: str, message: str, evidence: dict[str, Any]):
        findings.append(ChangeFinding(
            finding_id=_id(category, location, message),
            category=category, severity=severity, location=location,
            message=message, evidence=evidence
        ))

    for key, old in old_ops.items():
        if key not in new_ops:
            add("operation_removed", "critical", key,
                f"Operation {key} was removed.", {"operation": key})
            continue

        new = new_ops[key]
        old_params = {(p.get("in"), p.get("name")): p for p in old["parameters"] if isinstance(p, dict)}
        new_params = {(p.get("in"), p.get("name")): p for p in new["parameters"] if isinstance(p, dict)}

        for param_key, old_param in old_params.items():
            if param_key not in new_params:
                add("parameter_removed", "high", key,
                    f"Parameter {param_key[1]} ({param_key[0]}) was removed.",
                    {"parameter": param_key[1], "location": param_key[0]})
        for param_key, new_param in new_params.items():
            old_param = old_params.get(param_key)
            if old_param is None and new_param.get("required") is True:
                add("required_parameter_added", "high", key,
                    f"New required parameter {param_key[1]} ({param_key[0]}) was added.",
                    {"parameter": param_key[1], "location": param_key[0]})
            elif old_param and old_param.get("required") is not True and new_param.get("required") is True:
                add("parameter_now_required", "high", key,
                    f"Parameter {param_key[1]} ({param_key[0]}) is now required.",
                    {"parameter": param_key[1], "location": param_key[0]})

        old_body = old.get("request_body") or {}
        new_body = new.get("request_body") or {}
        if old_body and not new_body:
            add("request_body_removed", "high", key, "The request body was removed.", {})
        elif old_body and new_body and not old_body.get("required", False) and new_body.get("required", False):
            add("request_body_now_required", "high", key, "The request body is now required.", {})

        old_responses = old.get("responses", {})
        new_responses = new.get("responses", {})
        for code in old_responses:
            if code not in new_responses:
                add("response_removed", "medium", key,
                    f"Response status {code} was removed.", {"status_code": str(code)})

    old_schemas = old_spec.get("components", {}).get("schemas", {}) or {}
    new_schemas = new_spec.get("components", {}).get("schemas", {}) or {}
    for name, old_schema in old_schemas.items():
        if name not in new_schemas:
            add("schema_removed", "critical", f"components.schemas.{name}",
                f"Schema {name} was removed.", {"schema": name})
            continue
        new_schema = new_schemas[name]
        old_props = _schema_properties(old_schema)
        new_props = _schema_properties(new_schema)
        for prop in old_props:
            if prop not in new_props:
                add("schema_property_removed", "high", f"components.schemas.{name}",
                    f"Property {name}.{prop} was removed.", {"schema": name, "property": prop})
        old_required = set(old_schema.get("required", []) or [])
        new_required = set(new_schema.get("required", []) or [])
        for prop in sorted(new_required - old_required):
            if prop in old_props:
                add("schema_property_now_required", "high", f"components.schemas.{name}",
                    f"Property {name}.{prop} is now required.", {"schema": name, "property": prop})
        for prop in old_props.keys() & new_props.keys():
            old_type = old_props[prop].get("type") if isinstance(old_props[prop], dict) else None
            new_type = new_props[prop].get("type") if isinstance(new_props[prop], dict) else None
            if old_type and new_type and old_type != new_type:
                add("schema_type_changed", "high", f"components.schemas.{name}",
                    f"Property {name}.{prop} changed type from {old_type} to {new_type}.",
                    {"schema": name, "property": prop, "old_type": old_type, "new_type": new_type})
    return findings
