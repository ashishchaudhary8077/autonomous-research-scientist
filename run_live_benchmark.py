import asyncio
import time
import uuid
from backend.orchestration.orchestrator import ResearchOrchestrator
from backend.api.routes import SessionLocal
from backend.models.session import ResearchSession

QUESTION = "How effective is retrieval-augmented generation at reducing hallucinations in large language models, and under what conditions does it fail?"

async def run_profile(profile_name):
    session_id = str(uuid.uuid4())
    print(f"\n==========================================")
    print(f"RUNNING LIVE BENCHMARK: Profile = {profile_name}")
    print(f"==========================================")

    orch = ResearchOrchestrator(session_id, QUESTION, profile=profile_name)
    start = time.time()
    try:
        await orch.run()
    except Exception as e:
        print(f"Profile {profile_name} encountered error: {e}")
    duration = time.time() - start

    with SessionLocal() as db:
        session = db.query(ResearchSession).filter(ResearchSession.id == session_id).first()
        if session:
            report = session.final_report or ""
            evidence = session.evidence or []
            metrics = session.metrics or {}

            words = len(report.split())
            paragraphs = len([p for p in report.split('\n\n') if p.strip()])
            citations = report.count("[")

            print(f"\n--- RESULTS FOR {profile_name.upper()} ---")
            print(f"Total Wall-Clock Time: {duration:.2f}s")
            print(f"Stage Timings: {metrics.get('stage_timings', {})}")
            print(f"API Calls / LLM requests: {metrics.get('api_calls', 0)}")
            print(f"Evidence Sources Collected: {len(evidence)}")
            print(f"Report Word Count: {words}")
            print(f"Report Paragraph Count: {paragraphs}")
            print(f"Citation Count markers: {citations}")
            print(f"Final State: {session.state}")
            return {
                "profile": profile_name,
                "duration": duration,
                "metrics": metrics,
                "evidence_count": len(evidence),
                "words": words,
                "paragraphs": paragraphs,
                "citations": citations,
                "state": session.state
            }
        else:
            print(f"Session not found in DB for {profile_name}")
            return None

async def main():
    results = {}
    for prof in ["quick", "standard", "deep"]:
        res = await run_profile(prof)
        results[prof] = res
        await asyncio.sleep(2)
    print("\n\n=== FINAL BENCHMARK SUMMARY ===")
    for p, r in results.items():
        if r:
            print(f"[{p.upper()}] Duration: {r['duration']:.2f}s | Words: {r['words']} | Evidence: {r['evidence_count']} | State: {r['state']}")

if __name__ == "__main__":
    asyncio.run(main())
