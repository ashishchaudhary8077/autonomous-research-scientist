# Implementation Plan: Autonomous Research Scientist

## Phase 1: Orchestration & State
1.  Implement `ResearchSession` (SQLite model).
2.  Implement `ResearchOrchestrator` (loop logic).
3.  Implement `state_machine` managing transitions (Initial -> Planning -> ... -> Completed).

## Phase 2: Agent Refinement
1.  Update `ResearchPlanner` to use `APInex` and return a strict JSON structure for subquestions.
2.  Implement `ResearchCritic` to analyze evidence and output a "needs_more_research" flag.
3.  Implement `SynthesisAgent` to generate final reports.

## Phase 3: Integration
1.  Bind everything in `Orchestrator`.
2.  Add budget enforcement within the loop.
3.  Ensure SSE streaming for UI updates.

## Phase 4: Frontend
1.  Update dashboard to consume SSE from orchestrator.
2.  Implement live visualization of research progress.

## Phase 5: Verification
1.  E2E Test: "Does retrieval-augmented generation reduce hallucination?"
2.  Audit logs/traceability.
