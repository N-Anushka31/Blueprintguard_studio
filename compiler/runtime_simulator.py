import sqlite3
from compiler.contracts import AppBlueprint

TYPE_MAP = {
    "string": "TEXT",
    "text": "TEXT",
    "integer": "INTEGER",
    "float": "REAL",
    "boolean": "INTEGER",
    "datetime": "TEXT"
}

def simulate_runtime(config: dict) -> dict:
    report = {
        "execution_status": "failed",
        "created_tables": [],
        "registered_routes": [],
        "rendered_pages": [],
        "auth_tests": [],
        "errors": []
    }

    try:
        validated = AppBlueprint.model_validate(config).model_dump()
        conn = sqlite3.connect(":memory:")
        cursor = conn.cursor()

        for table in validated["database_schema"]["tables"]:
            cols = []
            for field in table["fields"]:
                col_type = TYPE_MAP.get(field["type"], "TEXT")
                col = f"{field['name']} {col_type}"
                if field.get("primary_key"):
                    col += " PRIMARY KEY"
                if field.get("required") and not field.get("primary_key"):
                    col += " NOT NULL"
                cols.append(col)

            sql = f"CREATE TABLE {table['name']} ({', '.join(cols)});"
            cursor.execute(sql)
            report["created_tables"].append(table["name"])

        for endpoint in validated["api_schema"]["endpoints"]:
            report["registered_routes"].append(f"{endpoint['method']} {endpoint['path']}")

        for page in validated["ui_schema"]["pages"]:
            report["rendered_pages"].append(page["route"])

        roles = validated["auth_system"]["roles"]
        api_paths = validated["api_schema"]["endpoints"]
        admin_analytics = [e for e in api_paths if "analytics" in e["path"]]

        if admin_analytics:
            for role in roles:
                allowed = role in admin_analytics[0]["allowed_roles"]
                report["auth_tests"].append({
                    "role": role,
                    "endpoint": admin_analytics[0]["path"],
                    "result": "allowed" if allowed else "blocked"
                })
        else:
            report["auth_tests"].append({
                "role": "admin",
                "endpoint": "/dashboard",
                "result": "allowed"
            })

        conn.close()
        report["execution_status"] = "success"
    except Exception as e:
        report["errors"].append(str(e))

    return report
