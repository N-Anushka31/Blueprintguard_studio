from compiler.contracts import APIEndpoint

def repair_blueprint(config: dict, validation_report: dict) -> tuple[dict, dict]:
    repairs = []

    for error in validation_report.get("errors", []):
        etype = error["type"]

        if etype in ["UNKNOWN_ROLE_IN_API", "UNKNOWN_ROLE_IN_UI"]:
            role = error.get("missing_role", "user")
            if role not in config["auth_system"]["roles"]:
                config["auth_system"]["roles"].append(role)
                config["auth_system"]["permissions"][role] = ["view_dashboard"]
                repairs.append(f"Added missing role: {role}")

        elif etype == "UI_API_MISMATCH":
            endpoint_path = error["missing_endpoint"]
            related = endpoint_path.strip("/").replace("/", "_")
            if not any(e["path"] == endpoint_path for e in config["api_schema"]["endpoints"]):
                endpoint = APIEndpoint(
                    path=endpoint_path,
                    method="GET",
                    request_fields=[],
                    response_fields=["id", "name"],
                    auth_required=True,
                    allowed_roles=config["auth_system"]["roles"],
                    related_table=related
                )
                config["api_schema"]["endpoints"].append(endpoint.model_dump())
                repairs.append(f"Added missing API endpoint: GET {endpoint_path}")

        elif etype == "API_DB_TABLE_MISMATCH":
            table_name = error.get("missing_table", "items")
            if not any(t["name"] == table_name for t in config["database_schema"]["tables"]):
                config["database_schema"]["tables"].append({
                    "name": table_name,
                    "fields": [
                        {"name": "id", "type": "integer", "required": True, "primary_key": True, "foreign_key": None},
                        {"name": "name", "type": "string", "required": True, "primary_key": False, "foreign_key": None},
                        {"name": "created_at", "type": "datetime", "required": True, "primary_key": False, "foreign_key": None},
                        {"name": "updated_at", "type": "datetime", "required": True, "primary_key": False, "foreign_key": None}
                    ]
                })
                repairs.append(f"Added missing database table: {table_name}")

        elif etype == "API_DB_FIELD_MISMATCH":
            table_name = error["table"]
            field_name = error["missing_field"]
            for table in config["database_schema"]["tables"]:
                if table["name"] == table_name:
                    if field_name not in [f["name"] for f in table["fields"]]:
                        table["fields"].append({
                            "name": field_name,
                            "type": "string",
                            "required": False,
                            "primary_key": False,
                            "foreign_key": None
                        })
                        repairs.append(f"Added missing field {field_name} to table {table_name}")
                    break

        elif etype == "PREMIUM_RULE_NOT_ENFORCEABLE":
            if "premium_user" not in config["auth_system"]["roles"]:
                config["auth_system"]["roles"].append("premium_user")
                config["auth_system"]["permissions"]["premium_user"] = ["view_dashboard", "access_premium_features"]
                repairs.append("Added premium_user role to enforce premium gating.")

            if not any(t["name"] == "subscriptions" for t in config["database_schema"]["tables"]):
                config["database_schema"]["tables"].append({
                    "name": "subscriptions",
                    "fields": [
                        {"name": "id", "type": "integer", "required": True, "primary_key": True, "foreign_key": None},
                        {"name": "user_id", "type": "integer", "required": True, "primary_key": False, "foreign_key": "users.id"},
                        {"name": "plan_name", "type": "string", "required": True, "primary_key": False, "foreign_key": None},
                        {"name": "is_active", "type": "boolean", "required": True, "primary_key": False, "foreign_key": None}
                    ]
                })
                repairs.append("Added subscriptions table to enforce premium gating.")

    repair_report = {
        "repair_attempted": bool(validation_report.get("errors")),
        "repair_count": len(repairs),
        "repairs": repairs,
        "strategy": "targeted_layer_repair_not_full_retry"
    }

    config["repair_report"] = repair_report
    return config, repair_report
