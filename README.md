# BlueprintGuard Studio

**BlueprintGuard Studio** is a compiler-style AI system for reliable software blueprint generation.

It converts natural language software requirements into a strict JSON app blueprint, validates cross-layer consistency, repairs broken layers, and simulates execution.

## Problem It Solves

The demo task asks for:

```text
Natural language → structured config → validated → executable → runtime proof
```

BlueprintGuard Studio solves this with a modular pipeline, not a single prompt.

## Core Pipeline

1. **Intent Extraction**  
   Parses user requirements into app type, features, entities, roles, assumptions and ambiguity notes.

2. **System Design Layer**  
   Converts intent into architecture, entities, user flows and role model.

3. **Schema Generation**  
   Generates:
   - UI schema: pages, components, layouts
   - API schema: endpoints, methods, validation, request/response fields
   - Database schema: tables, fields, relations
   - Auth schema: roles and permissions
   - Business logic: premium gating, payment logic, role access

4. **Refinement Layer**  
   Assembles all layers into one strict app blueprint.

5. **Validation Engine**  
   Checks:
   - valid schema contract
   - required fields
   - UI/API consistency
   - API/DB consistency
   - auth role correctness
   - business logic enforceability

6. **Targeted Repair Engine**  
   Repairs specific broken layers instead of blindly regenerating everything.

7. **Runtime Simulation**  
   Simulates database table creation, API route registration, UI rendering and role access tests.

## Strong Features

- Multi-stage compiler-like pipeline
- Strict JSON contract using Pydantic
- Cross-layer consistency validation
- Intelligent targeted repair
- Runtime execution awareness
- Reliability score
- 20-prompt evaluation framework
- Cost vs quality tradeoff explanation
- Streamlit live interface

## Folder Structure

```text
blueprintguard_app_compiler/
├── app.py
├── requirements.txt
├── README.md
├── DEPLOYMENT_GUIDE.md
├── LOOM_SCRIPT.md
├── compiler/
│   ├── intent_extractor.py
│   ├── system_designer.py
│   ├── schema_generator.py
│   ├── contracts.py
│   ├── validator.py
│   ├── repair_engine.py
│   ├── runtime_simulator.py
│   └── pipeline.py
├── evaluation/
│   ├── prompts.json
│   └── evaluator.py
└── samples/
    └── sample_output.json
```

## How to Run Locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

If `streamlit` is not recognized, run:

```bash
python -m streamlit run app.py
```

## Demo Prompt

```text
Build a CRM with login, contacts, dashboard, role-based access, and premium plan with payments. Admins can see analytics.
```

## Evaluation Dataset

The project includes 20 prompts:

- 10 real product prompts
- 10 edge cases: vague, conflicting and incomplete prompts

Metrics tracked:

- success rate
- repair attempts
- failure types
- latency
- runtime success

## Cost vs Quality Tradeoff

| Mode | Latency | Cost | Quality | Use Case |
|---|---:|---:|---:|---|
| Fast Mode | Low | Low | Medium | Simple apps |
| Reliable Mode | Medium | Medium | High | Submission default |
| Strict Mode | High | Higher | Very High | Production-grade configs |

## One-Line Pitch

BlueprintGuard Studio converts natural language software requirements into validated, repairable and executable JSON app blueprints using a compiler-style multi-stage pipeline.
