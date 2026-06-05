from compiler.contracts import AppBlueprint

def validate_blueprint(raw_config: dict) -> dict:
    errors = []
    warnings = []

    try:
        config = AppBlueprint.model_validate(raw_config).model_dump()
    except Exception as e:
        errors.append({
            "type": "STRICT_SCHEMA_ERROR",
            "message": str(e),
            "repair_target": "contract"
        })
        return {
            "valid": False,
            "errors": errors,
            "warnings": warnings,
            "checks": {"pydantic_contract": False}
        }

    tables = {t["name"]: [f["name"] for f in t["fields"]] for t in config["database_schema"]["tables"]}
    endpoint_paths = [e["path"] for e in config["api_schema"]["endpoints"]]
    roles = config["auth_system"]["roles"]

    for page in config["ui_schema"]["pages"]:
        for endpoint in page["uses_endpoints"]:
            if endpoint not in endpoint_paths:
                errors.append({
                    "type": "UI_API_MISMATCH",
                    "message": f"Page {page['name']} uses missing endpoint {endpoint}",
                    "repair_target": "api_schema",
                    "page": page["name"],
                    "missing_endpoint": endpoint
                })

        for role in page["allowed_roles"]:
            if role not in roles:
                errors.append({
                    "type": "UNKNOWN_ROLE_IN_UI",
                    "message": f"Page {page['name']} uses undefined role {role}",
                    "repair_target": "auth_system",
                    "missing_role": role
                })

    for endpoint in config["api_schema"]["endpoints"]:
        for role in endpoint["allowed_roles"]:
            if role not in roles:
                errors.append({
                    "type": "UNKNOWN_ROLE_IN_API",
                    "message": f"Endpoint {endpoint['path']} uses undefined role {role}",
                    "repair_target": "auth_system",
                    "missing_role": role
                })

        related_table = endpoint.get("related_table")
        if related_table:
            if related_table not in tables:
                errors.append({
                    "type": "API_DB_TABLE_MISMATCH",
                    "message": f"Endpoint {endpoint['path']} references missing table {related_table}",
                    "repair_target": "database_schema",
                    "missing_table": related_table
                })
            else:
                for field in endpoint["request_fields"] + endpoint["response_fields"]:
                    if field in ["deleted", "token", "role", "password"]:
                        continue
                    if field not in tables[related_table]:
                        errors.append({
                            "type": "API_DB_FIELD_MISMATCH",
                            "message": f"Endpoint {endpoint['path']} uses field {field} not present in table {related_table}",
                            "repair_target": "database_schema",
                            "table": related_table,
                            "missing_field": field
                        })

    business_names = [b["name"] for b in config["business_logic"]]
    if "premium_gating" in business_names:
        has_subscription = "subscriptions" in tables
        has_premium_role = "premium_user" in roles
        if not has_subscription and not has_premium_role:
            errors.append({
                "type": "PREMIUM_RULE_NOT_ENFORCEABLE",
                "message": "Premium gating exists but no subscription table or premium_user role exists.",
                "repair_target": "database_schema"
            })

    checks = {
        "pydantic_contract": True,
        "ui_api_consistency": not any(e["type"] == "UI_API_MISMATCH" for e in errors),
        "api_db_consistency": not any("API_DB" in e["type"] for e in errors),
        "auth_role_consistency": not any("UNKNOWN_ROLE" in e["type"] for e in errors),
        "business_logic_enforceable": not any(e["type"] == "PREMIUM_RULE_NOT_ENFORCEABLE" for e in errors)
    }

    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "checks": checks
    }
