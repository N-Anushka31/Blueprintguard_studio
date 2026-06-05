def title_case_entity(entity: str) -> str:
    return entity.replace("_", " ").title().replace(" ", "")

def design_system(intent: dict) -> dict:
    entities = intent["entities"]
    features = intent["features"]
    roles = intent["roles"]

    pages = ["LoginPage", "DashboardPage"]
    flows = ["user_login", "view_dashboard"]

    for entity in entities:
        if entity.lower() != "user":
            pages.append(f"{title_case_entity(entity)}Page")
            flows.append(f"manage_{entity.lower()}")

    if "payments" in features or "premium_plan" in features:
        pages.append("PaymentsPage")
        flows.append("process_payment")

    if "analytics" in features:
        pages.append("AdminAnalyticsPage")
        flows.append("admin_view_analytics")

    architecture = {
        "frontend": "Streamlit dynamic preview",
        "backend": "Python pipeline runtime",
        "database": "SQLite simulation",
        "auth": "Role-based access control",
        "generation_strategy": "deterministic modular compiler pipeline"
    }

    permissions = {}
    for role in roles:
        if role == "admin":
            permissions[role] = ["*"]
        elif role == "premium_user":
            permissions[role] = ["view_dashboard", "manage_own_data", "access_premium_features"]
        elif role == "doctor":
            permissions[role] = ["view_dashboard", "view_patients", "manage_lab_reports"]
        elif role == "receptionist":
            permissions[role] = ["view_dashboard", "manage_appointments", "manage_bills"]
        elif role == "agent":
            permissions[role] = ["view_dashboard", "manage_tickets"]
        else:
            permissions[role] = ["view_dashboard", "manage_own_data"]

    return {
        "architecture": architecture,
        "pages": pages,
        "flows": flows,
        "entities": entities,
        "roles": roles,
        "permissions": permissions,
        "quality_mode": "reliable"
    }
