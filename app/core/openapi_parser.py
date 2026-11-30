import json
from typing import Any
import yaml

HTTP_METHODS = {"get", "post", "put", "patch", "delete", "options", "head", "trace"}

def load_spec(raw: bytes) -> dict[str, Any]:
    text = raw.decode("utf-8")
    try:
        document = json.loads(text)
    except json.JSONDecodeError:
        document = yaml.safe_load(text)
    if not isinstance(document, dict):
        raise ValueError("The uploaded document must be an OpenAPI object.")
    version = str(document.get("openapi", ""))
    if not version.startswith("3."):
        raise ValueError("Only OpenAPI 3.x specifications are supported.")
    if not isinstance(document.get("paths", {}), dict):
        raise ValueError("The OpenAPI 'paths' field must be an object.")
    return document

def normalize_operations(spec: dict[str, Any]) -> dict[str, dict[str, Any]]:
    operations: dict[str, dict[str, Any]] = {}
    for path, path_item in spec.get("paths", {}).items():
        if not isinstance(path_item, dict):
            continue
        path_parameters = path_item.get("parameters", [])
        for method, operation in path_item.items():
            if method.lower() not in HTTP_METHODS or not isinstance(operation, dict):
                continue
            key = f"{method.upper()} {path}"
            operations[key] = {
                "path": path,
                "method": method.lower(),
                "operation_id": operation.get("operationId", key),
                "summary": operation.get("summary", ""),
                "description": operation.get("description", ""),
                "parameters": list(path_parameters or []) + list(operation.get("parameters", []) or []),
                "request_body": operation.get("requestBody", {}),
                "responses": operation.get("responses", {}),
                "tags": operation.get("tags", []),
            }
    return operations
