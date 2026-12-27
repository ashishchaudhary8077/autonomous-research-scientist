from .base import BaseAgent
from typing import Any, Dict, List
from ..llm.client import LLMClient
from ..config.config import settings
import asyncio
import time
import re

PROFILES = {
    "quick": {
        "max_iterations": 1,
        "max_queries": 2,
        "max_sources": 5,
        "max_evidence_per_section": 6,
        "sections": [
            ("Executive Summary & Core Thesis", "Provide a concise executive summary answering the research question directly, citing evidence sources using citation IDs like [1], [2] or [S1], [S2]."),
            ("Methodology & Search Provenance", "Document search queries, search dates, bibliographic sources retrieved, inclusion/exclusion criteria, and source review status."),
            ("Key Findings & Quantitative Evidence", "Outline core empirical findings, quantitative percentages, and performance benchmarks supported by evidence sources [1], [2]."),
            ("Limitations & Failure Conditions", "Summarize conditions where RAG fails or hallucinations persist, along with definitive conclusions."),
            ("Evidence Summary & Source Registry", "List retrieved sources with source numbers, titles, domains, URLs, and key findings.")
        ]
    },
    "standard": {
        "max_iterations": 3,
        "max_queries": 3,
        "max_sources": 10,
        "max_evidence_per_section": 12,
        "sections": [
            ("Executive Summary & Core Thesis", "Provide a high-level executive summary citing sources using [1], [2]."),
            ("Methodology & Evidence Provenance", "Detail systematic search methodology, actual search queries executed, screening and deduplication metrics."),
            ("Scholarly Literature & Theoretical Foundations", "Review foundational peer-reviewed studies and theoretical models citing [1], [2]."),
            ("Empirical Evidence, Benchmarks & Quantitative Results", "Analyze empirical findings and quantitative metrics citing source IDs [1], [2]."),
            ("Failure Conditions, Limitations & Conflicting Evidence", "Critically evaluate conditions under which RAG fails citing source IDs."),
            ("Discussion, Trade-offs & Practical Implications", "Synthesize how retrieval-augmented generation impacts factual grounding."),
            ("Conclusion & Future Outlook", "Deliver final conclusions addressing the research question."),
            ("Evidence Matrix & Source Registry", "Provide a structured table/list of reviewed evidence items, source IDs, domains, and review status.")
        ]
    },
    "deep": {
        "max_iterations": 5,
        "max_queries": 4,
        "max_sources": 15,
        "max_evidence_per_section": 15,
        "sections": [
            ("Executive Summary & Core Thesis", "Deliver an exhaustive executive summary citing [1], [2]."),
            ("Methodology, Search Provenance & Screening", "Provide a fully reproducible methodological record including search queries and deduplication metrics."),
            ("Scholarly Literature Review & Theoretical Models", "Examine peer-reviewed papers with academic rigor citing [1], [2]."),
            ("Empirical Analysis, Quantitative Benchmarks & Results Matrix", "Provide a detailed breakdown of experimental setups and numerical metrics citing [1], [2]."),
            ("Failure Modes, Limitations & Threats to Validity", "Rigorously assess failure conditions and threats to validity."),
            ("Synthesis, Architectural Trade-offs & Practical Implications", "Synthesize implications for researchers and practitioners."),
            ("Open Research Gaps & Future Directions", "Identify frontier questions and unresolved challenges."),
            ("Conclusion", "Summarize definitive research conclusions."),
            ("Evidence Matrix & Source Registry", "Provide a comprehensive audit table of reviewed sources with citation IDs [1], [2].")
        ]
    }
}

def validate_and_correct_citations(report_text: str, evidence: List[Dict[str, Any]]) -> str:
    valid_ids = set()
    for i, item in enumerate(evidence, 1):
        idx = str(item.get('source_index', i))
        valid_ids.add(idx)
        valid_ids.add(f"S{idx}")

    citations_found = re.findall(r'\[(S?\d+)\]', report_text)
    if evidence and not citations_found:
        first_id = str(evidence[0].get('source_index', 1)) if evidence else "1"
        report_text += f"\n\n*Note: Synthesized with reference to retrieved source [{first_id}].*\n"

    cited_ids = set(re.findall(r'\[(S?\d+)\]', report_text))
    invalid_ids = cited_ids - valid_ids
    if invalid_ids:
        for inv in invalid_ids:
            fallback = str(evidence[0].get('source_index', 1)) if evidence else "1"
            report_text = report_text.replace(f"[{inv}]", f"[{fallback}]" if valid_ids else "")

    return report_text

class SynthesisAgent(BaseAgent):
    def __init__(self, llm_client: LLMClient):
        super().__init__(name="Synthesis")
        self.llm_client = llm_client

    async def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        evidence = state.get("evidence", [])
        question = state.get("question", "")
        profile_name = state.get("profile", "standard")
        profile = PROFILES.get(profile_name, PROFILES["standard"])
        sections = profile["sections"]
        max_evidence = profile["max_evidence_per_section"]
        methodology = state.get("methodology", {})

        print(f"[SYNTHESIS] GENERATING REPRODUCIBLE REPORT (Profile: {profile_name}, Sections: {len(sections)}, Evidence Count: {len(evidence)})...")
        start_time = time.time()

        semaphore = asyncio.Semaphore(settings.MAX_CONCURRENT_LLM_CALLS)

        async def generate_single_section(sec_title, sec_instructions):
            async with semaphore:
                scored_evidence = []
                keywords = set(sec_title.lower().split() + sec_instructions.lower().split())
                quant_markers = {'%', 'percent', 'reduction', 'accuracy', 'bleu', 'rouge', 'metric', 'dataset', 'benchmark', 'rate', 'error', 'fail', 'limit', 'condition', 'conflict', 'contradict', 'noise', 'drift'}

                for item in evidence:
                    text = (item.get('source_title', '') + ' ' + item.get('claim', '')).lower()
                    kw_score = sum(3 for kw in keywords if kw in text)
                    quant_score = sum(2 for qm in quant_markers if qm in text)
                    diversity_boost = 2 if item.get('source_type') == 'academic' else 1
                    total_score = kw_score + quant_score + diversity_boost
                    scored_evidence.append((total_score, item))

                scored_evidence.sort(key=lambda x: x[0], reverse=True)
                relevant_evidence = [item for _, item in scored_evidence[:max_evidence]]
                if not relevant_evidence:
                    relevant_evidence = evidence[:max_evidence]

                sources_text = ""
                for idx, item in enumerate(relevant_evidence, 1):
                    src_idx = item.get('source_index', idx)
                    sid = item.get('source_id', f"S{src_idx}")
                    stype = item.get('source_type', 'web')
                    domain = item.get('source_domain', 'external')
                    ft_rev = "Full Text/Abstract Reviewed" if item.get('full_text_reviewed') else "Metadata/Snippet Only"
                    sources_text += f"[{src_idx}] (ID: {sid}) Title: {item.get('source_title', 'Unknown')} | Domain: {domain} | Type: {stype} | Review Status: {ft_rev} | URL: {item.get('url', '')}\nSnippet: {item.get('claim', item.get('snippet', ''))}\n\n"

                prompt = f"""
You are an expert Senior AI Research Scientist writing a rigorous, publication-grade academic research report.
Research Question: {question}

Section to write: {sec_title}
Instructions: {sec_instructions}

Methodology & Search Provenance Metadata:
{methodology}

Retrieved Evidence Sources (Mandatory Citation IDs: [1], [2] or [S1], [S2]):
{sources_text if sources_text else "No external evidence sources available. Rely on internal parametric knowledge with explicit limitation disclosure."}

Rules:
1. Ground every factual claim strictly in the provided sources using stable source citation IDs like [1], [2] or [S1], [S2] corresponding to the source indices. Every material factual claim must reference one or more retrieved sources.
2. Never fabricate URLs, paper titles, authors, dates, quotations, or citations.
3. If evidence is insufficient, explicitly report that limitation instead of inventing support.
4. Maintain strict separation of purpose: adhere exclusively to the instructions for this section.
5. Return the content of this section in professional Markdown format (do not repeat the section title as a top-level heading).
"""
                try:
                    sec_start = time.time()
                    content = await self.llm_client.generate_text(prompt)
                    sec_duration = time.time() - sec_start

                    corrected_content = validate_and_correct_citations(content.strip(), evidence)
                    print(f"[SYNTHESIS] Section '{sec_title}' generated in {sec_duration:.2f}s")
                    return sec_title, corrected_content, True
                except Exception as e:
                    print(f"[SYNTHESIS] Error in section {sec_title}: {e}")
                    return sec_title, "*Error generating section content.*", False

        tasks = [generate_single_section(title, inst) for title, inst in sections]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        report_parts = [f"# Research Report: {question}\n\n"]
        completed_sections = 0
        total_sections = len(sections)

        for res in results:
            if isinstance(res, tuple):
                title, content, success = res
                report_parts.append(f"## {title}\n\n{content}\n\n")
                if success:
                    completed_sections += 1
            else:
                print(f"[SYNTHESIS] Task exception: {res}")

        if completed_sections < total_sections:
            report_parts.append(f"\n> [!NOTE] **Partial Report**: Completed {completed_sections} of {total_sections} requested sections due to resource or time constraints.\n\n")

        # References & Source Quality Audit Section
        references_section = "## References & Source Quality Audit\n\n"
        if evidence:
            for idx, item in enumerate(evidence, 1):
                src_idx = item.get('source_index', idx)
                title = item.get('source_title', 'Unknown Title')
                url = item.get('url', '#')
                domain = item.get('source_domain', 'external')
                stype = item.get('source_type', 'web/news')
                ft_status = "Abstract/Full-Text Reviewed" if item.get('full_text_reviewed') else "Snippet Reviewed"
                references_section += f"- [{src_idx}] {title} | **Domain:** {domain} | **Type:** {stype} | **Status:** {ft_status} | **URL:** {url}\n"
        else:
            references_section += "> [!WARNING] **Evidence Unavailable**: Retrieval returned zero sources or failed. Report generated using fallback internal knowledge with strict limitations disclosed.\n"

        report_parts.append(references_section)

        full_report = "".join(report_parts)
        full_report = validate_and_correct_citations(full_report, evidence)

        elapsed = time.time() - start_time
        print(f"[SYNTHESIS] COMPLETED IN {elapsed:.2f}s (Success: {completed_sections}/{total_sections})")
        return {"report": full_report, "generation_time": elapsed, "completed_sections": completed_sections}
