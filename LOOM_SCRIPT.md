# Loom Video Script

Hi, this is BlueprintGuard Studio.

The task is to build a compiler-like system for software generation. My system converts natural language software requirements into a strict JSON app blueprint, validates it, repairs inconsistencies, and simulates execution.

The pipeline is divided into stages: intent extraction, system design, schema generation, refinement, validation, targeted repair, and runtime simulation. This avoids the rejected single-prompt approach.

The validation engine checks strict schema format, UI-to-API consistency, API-to-database consistency, auth role correctness, and business logic enforceability.

The repair engine does not blindly retry the full generation. It repairs only the broken layer. For example, if a UI page uses a missing API endpoint, it adds that endpoint and then re-validates.

The runtime simulator proves execution awareness. It checks whether database tables, API routes, UI pages, and role access rules can be created from the generated blueprint.

I also included an evaluation framework with 20 prompts: 10 real product prompts and 10 edge cases. It tracks success rate, repair attempts, latency, and failure types.

The cost-quality tradeoff is handled through modes. Fast mode has lower latency but lower reliability. Reliable mode is the default because this task values correctness, validation and repair. Strict mode would add more passes for production.

This project is not just prompt engineering. It is a controlled software generation pipeline with schema contracts, validation, targeted repair, and runtime awareness.
