import json
import streamlit as st
from compiler.pipeline import compile_prompt
from evaluation.evaluator import run_evaluation

st.set_page_config(page_title="BlueprintGuard Studio", page_icon="🛡️", layout="wide")

st.title("🛡️ BlueprintGuard Studio")
st.caption("AI App Compiler: Natural Language → Strict JSON Blueprint → Validation → Targeted Repair → Runtime Simulation")

st.markdown("""
BlueprintGuard Studio is built for the AI Engineer demo task. It behaves like a **compiler for software generation**: it does not directly output random code, it creates a controlled app blueprint and verifies that the blueprint can power a runtime.
""")

def status_badge(ok: bool):
    return "✅ Passed" if ok else "❌ Failed"

DEFAULT_PROMPT = "Build a CRM with login, contacts, dashboard, role-based access, and premium plan with payments. Admins can see analytics."

with st.sidebar:
    st.header("Demo Controls")
    inject_error = st.checkbox("Inject mismatch to prove repair engine", value=True)
    st.caption("This intentionally breaks one UI/API link. The validator detects it and the repair engine fixes only the broken layer.")
    st.divider()
    st.markdown("**What evaluators can test:**")
    st.markdown("- New app prompts\n- Vague prompts\n- Conflicting prompts\n- Premium/payment/auth rules")

prompt = st.text_area("Enter open-ended app instruction", value=DEFAULT_PROMPT, height=130)

if st.button("Compile App Blueprint", type="primary"):
    result = compile_prompt(prompt, inject_error=inject_error)
    config = result["final_config"]
    stages = result["pipeline_stages"]
    metrics = result["metrics"]

    st.success("Compilation completed")

    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("JSON Valid", "Yes" if metrics["final_valid"] else "No")
    col2.metric("Runtime", "Success" if metrics["runtime_success"] else "Failed")
    col3.metric("Repair Count", metrics["repair_count"])
    col4.metric("Reliability Score", f"{metrics['reliability_score']}/100")
    col5.metric("Latency", f"{metrics['latency_seconds']} sec")

    tabs = st.tabs(["Pipeline", "Final JSON", "Validation", "Repair", "Runtime Preview", "Tradeoff"])

    with tabs[0]:
        st.subheader("Compiler Pipeline")
        for stage in stages:
            st.write(f"✅ **{stage['stage']}**")
            st.json(stage)

    with tabs[1]:
        st.subheader("Final Strict JSON Blueprint")
        st.download_button(
            label="Download JSON Blueprint",
            data=json.dumps(config, indent=2),
            file_name="generated_app_blueprint.json",
            mime="application/json",
        )
        st.json(config)

    with tabs[2]:
        st.subheader("Validation Report")
        report = config["validation_report"]
        c1, c2, c3, c4, c5 = st.columns(5)
        checks = report.get("checks", {})
        c1.write("Contract")
        c1.write(status_badge(checks.get("pydantic_contract", False)))
        c2.write("UI/API")
        c2.write(status_badge(checks.get("ui_api_consistency", False)))
        c3.write("API/DB")
        c3.write(status_badge(checks.get("api_db_consistency", False)))
        c4.write("Auth")
        c4.write(status_badge(checks.get("auth_role_consistency", False)))
        c5.write("Logic")
        c5.write(status_badge(checks.get("business_logic_enforceable", False)))
        st.json(report)

    with tabs[3]:
        st.subheader("Targeted Repair Report")
        st.json(config["repair_report"])
        st.info("Repair strategy: fix the broken layer only. Do not blindly regenerate the entire app blueprint.")

    with tabs[4]:
        st.subheader("Runtime Simulation")
        runtime = config["runtime_report"]
        st.json(runtime)
        st.markdown("### Mini Runtime Preview")
        ui_pages = [p["name"] for p in config["ui_schema"]["pages"]]
        api_routes = [f"{e['method']} {e['path']}" for e in config["api_schema"]["endpoints"]]
        db_tables = [t["name"] for t in config["database_schema"]["tables"]]
        a, b, c = st.columns(3)
        a.write("**Pages**")
        a.write(ui_pages)
        b.write("**API routes**")
        b.write(api_routes)
        c.write("**DB tables**")
        c.write(db_tables)

    with tabs[5]:
        st.subheader("Cost vs Quality Tradeoff")
        st.table({
            "Mode": ["Fast Mode", "Reliable Mode", "Strict Mode"],
            "Latency": ["Low", "Medium", "High"],
            "Cost": ["Low", "Medium", "Higher"],
            "Quality": ["Medium", "High", "Very High"],
            "Use Case": ["Simple demos", "Submission default", "Production-grade configs"],
        })
        st.json(metrics["cost_quality_mode"])

st.divider()
st.subheader("Evaluation Framework")
st.write("Runs 20 prompts: 10 real product prompts + 10 edge cases. Tracks success rate, repair count, latency and failure types.")

if st.button("Run 20-Prompt Evaluation"):
    evaluation = run_evaluation()
    st.json(evaluation)
