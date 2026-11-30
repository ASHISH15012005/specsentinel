from app.core.diff_engine import compare_specs

def test_detects_removed_operation_and_new_required_parameter():
    old = {
        "openapi": "3.0.3",
        "paths": {
            "/legacy": {"get": {"responses": {"200": {"description": "ok"}}}},
            "/items": {"get": {"parameters": [], "responses": {"200": {"description": "ok"}}}}
        }
    }
    new = {
        "openapi": "3.0.3",
        "paths": {
            "/items": {"get": {
                "parameters": [{"name": "region", "in": "query", "required": True}],
                "responses": {"200": {"description": "ok"}}
            }}
        }
    }
    findings = compare_specs(old, new)
    categories = {item.category for item in findings}
    assert "operation_removed" in categories
    assert "required_parameter_added" in categories

def test_detects_schema_type_change():
    old = {"openapi": "3.0.3", "paths": {}, "components": {"schemas": {
        "Account": {"properties": {"balance": {"type": "number"}}}
    }}}
    new = {"openapi": "3.0.3", "paths": {}, "components": {"schemas": {
        "Account": {"properties": {"balance": {"type": "string"}}}
    }}}
    findings = compare_specs(old, new)
    assert any(item.category == "schema_type_changed" for item in findings)
