# Autonomous Research Scientist

An agentic AI research system that autonomously performs structured research workflows.

## Features
- Autonomous Research Loop: Question -> Plan -> Search -> Evaluate -> Synthesize
- Optimized Token Consumption: Minimal LLM usage, deterministic processing
- Evidence Tracking: Traceable conclusions with structured evidence model
- Source Quality Framework: Prioritizes high-authority sources
- Contradiction Detection: Identifies disagreements between sources
- Configurable Budget: Limits on iterations, queries, and cost
- Polished Dashboard UI

## Architecture
- Backend: Modular Python (FastAPI suggested)
- Frontend: Modern web dashboard
- Search: SerpApi (abstracted)
- State Management: Explicit state machine

## Setup
1. Clone the repository.
2. Setup environment variables (see `.env.example`).
3. Initialize backend dependencies.
4. Run backend/frontend servers.

## License
MIT (or similar)
