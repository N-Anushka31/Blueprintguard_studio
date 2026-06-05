from typing import List
from compiler.contracts import DBField, DBTable, UIComponent, UIPage, APIEndpoint, AuthConfig, BusinessRule

def snake(name: str) -> str:
    out = ""
    for i, ch in enumerate(name):
        if ch.isupper() and i > 0:
            out += "_"
        out += ch.lower()
    return out.replace(" ", "_")

def plural(name: str) -> str:
    if name.endswith("s"):
        return name
    return name + "s"

def table_for_entity(entity: str) -> DBTable:
    table = plural(snake(entity))
    fields = [
        DBField(name="id", type="integer", required=True, primary_key=True),
        DBField(name="created_at", type="datetime", required=True),
        DBField(name="updated_at", type="datetime", required=True),
    ]

    e = snake(entity)
    if e == "user":
        fields += [
            DBField(name="name", type="string"),
            DBField(name="email", type="string"),
            DBField(name="password_hash", type="string"),
            DBField(name="role", type="string"),
        ]
    elif "payment" in e or "bill" in e:
        fields += [
            DBField(name="user_id", type="integer", foreign_key="users.id"),
            DBField(name="amount", type="float"),
            DBField(name="status", type="string"),
        ]
    elif "subscription" in e:
        fields += [
            DBField(name="user_id", type="integer", foreign_key="users.id"),
            DBField(name="plan_name", type="string"),
            DBField(name="is_active", type="boolean"),
        ]
    elif "appointment" in e:
        fields += [
            DBField(name="patient_id", type="integer", foreign_key="patients.id"),
            DBField(name="doctor_id", type="integer", foreign_key="doctors.id"),
            DBField(name="appointment_date", type="datetime"),
            DBField(name="status", type="string"),
        ]
    elif "analytics" in e:
        fields += [
            DBField(name="metric_name", type="string"),
            DBField(name="metric_value", type="float"),
        ]
    else:
        fields += [
            DBField(name="name", type="string"),
            DBField(name="description", type="text", required=False),
            DBField(name="owner_id", type="integer", required=False, foreign_key="users.id"),
            DBField(name="status", type="string", required=False),
        ]

    return DBTable(name=table, fields=fields)

def endpoint_set_for_table(table: DBTable, roles: List[str]) -> List[APIEndpoint]:
    base = "/" + table.name
    field_names = [f.name for f in table.fields if not f.primary_key]
    allowed = roles if roles else ["admin"]
    return [
        APIEndpoint(path=base, method="GET", request_fields=[], response_fields=[f.name for f in table.fields], allowed_roles=allowed, related_table=table.name),
        APIEndpoint(path=base, method="POST", request_fields=field_names, response_fields=[f.name for f in table.fields], allowed_roles=allowed, related_table=table.name, validation={"required": [f.name for f in table.fields if f.required and not f.primary_key]}),
        APIEndpoint(path=base + "/{id}", method="PUT", request_fields=field_names, response_fields=[f.name for f in table.fields], allowed_roles=allowed, related_table=table.name),
        APIEndpoint(path=base + "/{id}", method="DELETE", request_fields=["id"], response_fields=["deleted"], allowed_roles=["admin"], related_table=table.name),
    ]

def generate_schema(intent: dict, design: dict) -> dict:
    roles = design["roles"]
    tables = [table_for_entity(entity) for entity in design["entities"]]
    if not any(t.name == "users" for t in tables):
        tables.insert(0, table_for_entity("User"))

    endpoints = [
        APIEndpoint(path="/auth/login", method="POST", request_fields=["email", "password"], response_fields=["token", "role"], auth_required=False, allowed_roles=[]),
        APIEndpoint(path="/auth/me", method="GET", request_fields=[], response_fields=["id", "email", "role"], auth_required=True, allowed_roles=roles)
    ]

    for table in tables:
        endpoints.extend(endpoint_set_for_table(table, roles))

    pages = [
        UIPage(
            name="LoginPage",
            route="/login",
            layout="auth",
            components=[
                UIComponent(name="email_input", type="input", bound_fields=["email"]),
                UIComponent(name="password_input", type="password", bound_fields=["password"]),
                UIComponent(name="login_button", type="button", action_endpoint="/auth/login"),
            ],
            allowed_roles=roles,
            uses_endpoints=["/auth/login"]
        ),
        UIPage(
            name="DashboardPage",
            route="/dashboard",
            layout="dashboard",
            components=[
                UIComponent(name="summary_cards", type="cards"),
                UIComponent(name="recent_activity", type="list")
            ],
            allowed_roles=roles,
            uses_endpoints=["/auth/me"]
        )
    ]

    for table in tables:
        if table.name == "users":
            continue
        page_name = "".join([part.title() for part in table.name.split("_")]) + "Page"
        endpoint = "/" + table.name
        pages.append(UIPage(
            name=page_name,
            route=endpoint,
            layout="table",
            components=[
                UIComponent(name=f"{table.name}_form", type="form", bound_fields=[f.name for f in table.fields if not f.primary_key], action_endpoint=endpoint),
                UIComponent(name=f"{table.name}_table", type="table", bound_fields=[f.name for f in table.fields]),
                UIComponent(name=f"{table.name}_search", type="search")
            ],
            allowed_roles=roles,
            uses_endpoints=[endpoint]
        ))

    if "analytics" in intent["features"]:
        pages.append(UIPage(
            name="AdminAnalyticsPage",
            route="/admin/analytics",
            layout="dashboard",
            components=[UIComponent(name="analytics_charts", type="chart"), UIComponent(name="kpi_cards", type="cards")],
            allowed_roles=["admin"],
            uses_endpoints=["/analytics"]
        ))

    business = [
        BusinessRule(name="role_access_control", description="Every protected API and page must check the user's role.", enforced_by=["auth_system", "api_schema"]),
        BusinessRule(name="ownership_rule", description="Non-admin users can access only their own records unless explicitly permitted.", enforced_by=["api_schema"])
    ]

    if "premium_plan" in intent["features"]:
        business.append(BusinessRule(
            name="premium_gating",
            description="Premium features require an active subscription or premium_user role.",
            enforced_by=["auth_system", "api_schema", "business_logic"]
        ))

    if "payments" in intent["features"]:
        business.append(BusinessRule(
            name="payment_status_check",
            description="Payment must be successful before subscription activation.",
            enforced_by=["api_schema", "database_schema"]
        ))

    return {
        "ui_schema": {"pages": [p.model_dump() for p in pages]},
        "api_schema": {"endpoints": [e.model_dump() for e in endpoints]},
        "database_schema": {"tables": [t.model_dump() for t in tables]},
        "auth_system": AuthConfig(roles=roles, permissions=design["permissions"]).model_dump(),
        "business_logic": [b.model_dump() for b in business]
    }
