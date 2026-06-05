from typing import List, Dict, Any, Literal, Optional
from pydantic import BaseModel, Field, field_validator

DataType = Literal["string", "integer", "float", "boolean", "datetime", "text"]
HttpMethod = Literal["GET", "POST", "PUT", "DELETE"]
LayoutType = Literal["form", "table", "dashboard", "auth", "detail", "payment"]

class DBField(BaseModel):
    name: str
    type: DataType
    required: bool = True
    primary_key: bool = False
    foreign_key: Optional[str] = None

class DBTable(BaseModel):
    name: str
    fields: List[DBField]

class UIComponent(BaseModel):
    name: str
    type: str
    bound_fields: List[str] = Field(default_factory=list)
    action_endpoint: Optional[str] = None

class UIPage(BaseModel):
    name: str
    route: str
    layout: LayoutType
    components: List[UIComponent]
    allowed_roles: List[str]
    uses_endpoints: List[str] = Field(default_factory=list)

class APIEndpoint(BaseModel):
    path: str
    method: HttpMethod
    request_fields: List[str] = Field(default_factory=list)
    response_fields: List[str] = Field(default_factory=list)
    auth_required: bool = True
    allowed_roles: List[str] = Field(default_factory=list)
    related_table: Optional[str] = None
    validation: Dict[str, Any] = Field(default_factory=dict)

class AuthConfig(BaseModel):
    roles: List[str]
    permissions: Dict[str, List[str]]

class BusinessRule(BaseModel):
    name: str
    description: str
    enforced_by: List[str] = Field(default_factory=list)

class AppBlueprint(BaseModel):
    app: Dict[str, str]
    intent: Dict[str, Any]
    system_design: Dict[str, Any]
    ui_schema: Dict[str, List[UIPage]]
    api_schema: Dict[str, List[APIEndpoint]]
    database_schema: Dict[str, List[DBTable]]
    auth_system: AuthConfig
    business_logic: List[BusinessRule]
    assumptions: List[str]
    validation_report: Dict[str, Any] = Field(default_factory=dict)
    repair_report: Dict[str, Any] = Field(default_factory=dict)
    runtime_report: Dict[str, Any] = Field(default_factory=dict)

    @field_validator("app")
    @classmethod
    def app_must_have_name(cls, value):
        if "name" not in value or not value["name"]:
            raise ValueError("app.name is required")
        return value
