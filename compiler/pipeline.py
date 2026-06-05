import time
from compiler.intent_extractor import extract_intent
from compiler.system_designer import design_system
from compiler.schema_generator import generate_schema
from compiler.validator import validate_blueprint
from compiler.repair_engine import repair_blueprint
from compiler.runtime_simulator import simulate_runtime


def app_name_from_type(app_type: str) -> str:
    names = {
        "crm": "CRM Pro Blueprint",
        "hospital_management": "MediCore Hospital Blueprint",
        "ecommerce": "CommerceFlow Blueprint",
        "learning_management": "LearnHub Blueprint",
        "task_management": "TaskPilot Blueprint",
        "support_ticketing": "SupportDesk Blueprint",
        "custom_app": "Custom App Blueprint",
    }
    return names.get(app_type, "Generated App Blueprint")


def reliability_score(validation_report: dict, runtime_report: dict, repair_count: int) -> int:
    score = 100
    score -= len(validation_report.get("errors", [])) * 20
    score -= min(repair_count, 5) * 2
    if runtime_report.get("execution_status") != "success":
        score -= 25
    return max(score, 0)


def compile_prompt(prompt: str, inject_error: bool = False, max_repair_passes: int = 4) -> dict:
    started = time.time()
    stages = []

    intent = extract_intent(prompt)
    stages.append({"stage": "Intent Extraction", "status": "completed", "output_keys": list(intent.keys())})

    design = design_system(intent)
    stages.append({"stage": "System Design Layer", "status": "completed", "output_keys": list(design.keys())})

    schemas = generate_schema(intent, design)
    stages.append({"stage": "Schema Generation", "status": "completed", "output_keys": list(schemas.keys())})

    assumptions = list(intent.get("assumptions", []))
    if intent.get("clarifications_needed"):
        assumptions += intent["clarifications_needed"]

    config = {
        "app": {
            "name": app_name_from_type(intent["app_type"]),
            "description": f"Generated blueprint for {intent['app_type']} from natural language requirements.",
            "version": "1.1.0",
        },
        "intent": intent,
        "system_design": design,
        **schemas,
        "assumptions": assumptions,
        "validation_report": {},
        "repair_report": {},
        "runtime_report": {},
    }

    if inject_error and config["ui_schema"]["pages"]:
        config["ui_schema"]["pages"].append({
            "name": "InjectedBrokenPage",
            "route": "/broken",
            "layout": "dashboard",
            "components": [],
            "allowed_roles": ["admin"],
            "uses_endpoints": ["/missing_demo_endpoint"],
        })
        stages.append({"stage": "Fault Injection", "status": "completed", "note": "A missing endpoint was inserted to demonstrate targeted repair."})

    stages.append({"stage": "Refinement Layer", "status": "completed", "note": "Config assembled across UI, API, DB, Auth and business logic."})

    total_repairs = []
    validation = validate_blueprint(config)
    stages.append({"stage": "Validation Engine Pass 1", "status": "completed", "valid": validation["valid"], "errors": len(validation["errors"])})

    pass_no = 1
    while not validation["valid"] and pass_no <= max_repair_passes:
        config, repair_report = repair_blueprint(config, validation)
        total_repairs.extend(repair_report.get("repairs", []))
        stages.append({"stage": f"Targeted Repair Engine Pass {pass_no}", "status": "completed", "repairs": repair_report.get("repair_count", 0)})
        validation = validate_blueprint(config)
        stages.append({"stage": f"Validation Engine Pass {pass_no + 1}", "status": "completed", "valid": validation["valid"], "errors": len(validation["errors"])})
        pass_no += 1

    config["validation_report"] = validation
    config["repair_report"] = {
        "repair_attempted": len(total_repairs) > 0,
        "repair_count": len(total_repairs),
        "repairs": total_repairs,
        "strategy": "targeted_layer_repair_not_full_retry",
        "max_repair_passes": max_repair_passes,
    }

    runtime_report = simulate_runtime(config)
    config["runtime_report"] = runtime_report
    stages.append({"stage": "Runtime Simulation", "status": "completed", "execution_status": runtime_report["execution_status"]})

    latency = round(time.time() - started, 4)
    score = reliability_score(validation, runtime_report, len(total_repairs))

    return {
        "final_config": config,
        "pipeline_stages": stages,
        "metrics": {
            "latency_seconds": latency,
            "repair_count": len(total_repairs),
            "final_valid": validation["valid"],
            "runtime_success": runtime_report["execution_status"] == "success",
            "reliability_score": score,
            "failure_types": [e["type"] for e in validation.get("errors", [])],
            "cost_quality_mode": {
                "mode": "Reliable Mode",
                "latency": "Medium",
                "cost": "Low in this deterministic prototype; higher if LLM is integrated",
                "quality": "High because validation and targeted repair are always applied",
            },
        },
    }
