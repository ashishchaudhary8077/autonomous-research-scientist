import asyncio
import time
import uuid
from backend.orchestration.orchestrator import ResearchOrchestrator
from backend.api.routes import SessionLocal
from backend.models.session import ResearchSession
from backend.config.config import settings

QUESTION = "How effective is retrieval-augmented generation at reducing hallucinations in large language models, and under what conditions does it fail?"

def measure_repetition(report_text):
    if not report_text:
        return {"headings": 0, "exact_paragraphs": 0, "near_duplicates": 0, "paragraphs_count": 0}

    lines = report_text.split('\n')
    headings = [line.strip() for line in lines if line.strip().startswith('#')]
    unique_headings = set(headings)
    dup_headings = len(headings) - len(unique_headings)

    paragraphs = [p.strip() for p in report_text.split('\n\n') if p.strip() and not p.strip().startswith('#')]
    unique_paras = set(paragraphs)
    exact_dup_paras = len(paragraphs) - len(unique_paras)

    # Near-duplicate check using Jaccard similarity on word sets (>85% overlap)
    near_dups = 0
    para_words = [set(p.lower().split()) for p in paragraphs]
    for i in range(len(para_words)):
        for j in range(i + 1, len(para_words)):
            set1 = para_words[i]
            set2 = para_words[j]
            if not set1 or not set2:
                continue
            intersection = len(set1.intersection(set2))
            union = len(set1.union(set2))
            jaccard = intersection / union if union > 0 else 0
            if jaccard > 0.85:
                near_dups += 1

    return {
        "headings_count": len(headings),
        "duplicate_headings": dup_headings,
        "paragraphs_count": len(paragraphs),
        "exact_duplicate_paragraphs": exact_dup_paras,
        "near_duplicate_paragraph_pairs": near_dups
    }

async def run_audit_profile(profile_name):
    session_id = str(uuid.uuid4())
    print(f"\n==========================================")
    print(f"DEEP AUDIT BENCHMARK: Profile = {profile_name}")
    print(f"==========================================")

    orch = ResearchOrchestrator(session_id, QUESTION, profile=profile_name)
    start = time.time()
    try:
        await orch.run()
    except Exception as e:
        print(f"Profile {profile_name} error: {e}")
    total_duration = time.time() - start

    with SessionLocal() as db:
        session = db.query(ResearchSession).filter(ResearchSession.id == session_id).first()
        if session:
            report = session.final_report or ""
            evidence = session.evidence or []
            metrics = session.metrics or {}
            stage_timings = metrics.get('stage_timings', {})
            methodology = metrics.get('methodology_audit', {})

            rep_metrics = measure_repetition(report)
            words = len(report.split())
            citations = report.count("[")
            is_partial = "Partial Report" in report

            print(f"\n=== RESULTS FOR {profile_name.upper()} ===")
            print(f"Total Wall-Clock Time: {total_duration:.2f}s")
            print(f"Stage Timings: {stage_timings}")
            print(f"Evidence Collected: {len(evidence)}")
            print(f"Report Word Count: {words}")
            print(f"Repetition Metrics: {rep_metrics}")
            print(f"Citation Count Markers: {citations}")
            print(f"Is Partial Report: {is_partial}")
            print(f"Final State: {session.state}")

            return {
                "profile": profile_name,
                "total_duration": total_duration,
                "stage_timings": stage_timings,
                "evidence_count": len(evidence),
                "words": words,
                "repetition": rep_metrics,
                "citations": citations,
                "is_partial": is_partial,
                "state": session.state
            }
        return None

async def main():
    results = {}
    for prof in ["quick", "standard", "deep"]:
        res = await run_audit_profile(prof)
        results[prof] = res
        await asyncio.sleep(1)

    print("\n\n##########################################")
    print("FINAL DEEP AUDIT SUMMARY TABLE")
    print("##########################################")
    for p, r in results.items():
        if r:
            print(f"Profile: {p.upper()} | Time: {r['total_duration']:.2f}s | Words: {r['words']} | Partial: {r['is_partial']} | Dup Headings: {r['repetition']['duplicate_headings']} | Near Dups: {r['repetition']['near_duplicate_paragraph_pairs']}")

if __name__ == "__main__":
    asyncio.main() if hasattr(asyncio, 'main') else asyncio.run(main())
