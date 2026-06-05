import re

def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())

def extract_intent(prompt: str) -> dict:
    text = normalize(prompt)

    app_type = "custom_app"
    if "crm" in text:
        app_type = "crm"
    elif "hospital" in text or "clinic" in text:
        app_type = "hospital_management"
    elif "e-commerce" in text or "ecommerce" in text or "store" in text:
        app_type = "ecommerce"
    elif "lms" in text or "course" in text:
        app_type = "learning_management"
    elif "task" in text or "project" in text:
        app_type = "task_management"
    elif "ticket" in text or "support" in text:
        app_type = "support_ticketing"

    feature_keywords = {
        "login": ["login", "sign in", "authentication", "auth"],
        "dashboard": ["dashboard", "overview"],
        "payments": ["payment", "payments", "billing", "subscription"],
        "premium_plan": ["premium", "plan", "subscription", "upgrade"],
        "analytics": ["analytics", "reports", "insights", "stats"],
        "role_based_access": ["role", "roles", "permission", "access"],
        "search": ["search", "filter"],
        "notifications": ["notification", "alert"],
    }

    features = []
    for feature, words in feature_keywords.items():
        if any(w in text for w in words):
            features.append(feature)

    domain_entities = {
        "crm": ["User", "Contact", "Subscription", "Payment", "Analytics"],
        "hospital_management": ["User", "Patient", "Doctor", "Appointment", "Bill", "LabReport"],
        "ecommerce": ["User", "Product", "Cart", "Order", "Payment"],
        "learning_management": ["User", "Course", "Lesson", "Quiz", "Certificate"],
        "task_management": ["User", "Team", "Project", "Task", "Comment"],
        "support_ticketing": ["User", "Customer", "Agent", "Ticket", "SLA"],
        "custom_app": ["User", "Item", "Activity"]
    }

    entities = domain_entities.get(app_type, domain_entities["custom_app"])

    roles = ["admin", "user"]
    if "doctor" in text:
        roles.append("doctor")
    if "receptionist" in text:
        roles.append("receptionist")
    if "agent" in text:
        roles.append("agent")
    if "teacher" in text or "instructor" in text:
        roles.append("instructor")
    if "student" in text:
        roles.append("student")
    if "premium" in text:
        roles.append("premium_user")

    vague = len(text.split()) < 5 or text in ["build an app", "make app", "create app", "build a useful app"]
    conflicting = (
        ("login" in text and "no account" in text) or
        ("payment" in text and "free" in text and "premium" in text) or
        ("database" in text and "no database" in text)
    )

    assumptions = []
    clarifications = []

    if vague:
        clarifications.append("Prompt is vague. Defaulting to a generic CRUD dashboard app.")
        assumptions.append("A basic dashboard, login, user table, and item management module are required.")

    if conflicting:
        assumptions.append("Conflicting requirements detected. Security and data consistency are prioritized.")
        clarifications.append("Some requirements conflict and were resolved using safe defaults.")

    if "role_based_access" not in features:
        features.append("role_based_access")
        assumptions.append("Role-based access is added by default for safer generated apps.")

    if "login" not in features:
        features.append("login")
        assumptions.append("Login is added by default because most generated apps require user identity.")

    return {
        "raw_prompt": prompt,
        "app_type": app_type,
        "features": sorted(set(features)),
        "entities": entities,
        "roles": sorted(set(roles)),
        "is_vague": vague,
        "has_conflicts": conflicting,
        "clarifications_needed": clarifications,
        "assumptions": assumptions
    }
