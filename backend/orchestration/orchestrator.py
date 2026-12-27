import logging
import uuid
import asyncio
import time
import datetime
from backend.agents.planner import ResearchPlanner
from backend.agents.critic import ResearchCritic
from backend.agents.synthesis import SynthesisAgent, PROFILES
from backend.search.serpapi_provider import SerpApiProvider
from backend.search.semantic_scholar_provider import SemanticScholarProvider
from backend.llm.openai_client import OpenAIClient
from typing import Dict, Any
from backend.config.config import settings
from backend.orchestration.state import ResearchState
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from backend.models.session import Base, ResearchSession

class ResearchOrchestrator:
    def __init__(self, session_id: str, question: str, profile: str = "standard", db_url: str = 'sqlite:///research_sessions.db'):
        self.session_id = session_id
        self.question = question
        self.profile_name = profile if profile in PROFILES else "standard"
        self.profile = PROFILES[self.profile_name]

        self.engine = create_engine(db_url)
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)

        self.llm_client = OpenAIClient()
        self.planner = ResearchPlanner(self.llm_client)
        self.critic = ResearchCritic(self.llm_client)
        self.synthesizer = SynthesisAgent(self.llm_client)

        self.state = ResearchState.INITIAL
        self.iterations = 0
        self.metrics = {
            'tokens': 0,
            'api_calls': 0,
            'profile': self.profile_name,
            'stage_timings': {
                'planning': "unavailable",
                'searching': "unavailable",
                'criticizing': "unavailable",
                'synthesizing': "unavailable"
            },
            'methodology_audit': {}
        }
        self.progress_log = []
        self.data = {'question': question, 'plan': None, 'evidence': None, 'report': None}
        self.evidence_list = []
        self.followup_count = 0
        self.synthesis_count = 0
        self.start_time = None

        with self.Session() as db:
            session = ResearchSession(
                id=session_id,
                question=question,
                state=ResearchState.INITIAL.name,
                progress_log=[],
                metrics=self.metrics,
                evidence=[],
                final_report=None
            )
            db.add(session)
            db.commit()

    async def run(self):
        print(f"\n[ORCHESTRATOR] RUN STARTED (Profile: {self.profile_name}, Timeout: {settings.TIMEOUT_SECONDS}s)")
        self.start_time = time.time()

        try:
            while self.state not in [ResearchState.COMPLETED, ResearchState.FAILED, ResearchState.STOPPED]:
                elapsed = time.time() - self.start_time
                if elapsed > settings.TIMEOUT_SECONDS:
                    print(f'[ORCHESTRATOR] TIMEOUT REACHED ({settings.TIMEOUT_SECONDS}s) FOR SESSION {self.session_id}')
                    self.progress_log.append(f"Global timeout reached ({settings.TIMEOUT_SECONDS}s). Proceeding to synthesis with gathered evidence.")
                    self.state = ResearchState.SYNTHESIZING

                if self.iterations >= self.profile["max_iterations"]:
                    print(f'[ORCHESTRATOR] MAX ITERATIONS REACHED FOR {self.session_id}')
                    self.state = ResearchState.SYNTHESIZING if not self.data.get('report') else ResearchState.COMPLETED
                    if self.state == ResearchState.COMPLETED:
                        break

                print(f'[ORCHESTRATOR] STEP {self.iterations} - CURRENT STATE: {self.state}')
                await self._step()
                self.iterations += 1
                self._save_progress()

        except Exception as e:
            print(f"[ORCHESTRATOR] RUN ERROR: {e}")
            import traceback
            traceback.print_exc()
            self.state = ResearchState.FAILED
            self.progress_log.append(f"Error: {str(e)}")
            self._save_progress()

        total_duration = time.time() - self.start_time
        self.metrics['total_duration_seconds'] = round(total_duration, 3)
        print(f'[ORCHESTRATOR] RUN FINISHED FOR SESSION {self.session_id} - FINAL STATE: {self.state} (Duration: {total_duration:.2f}s)')
        self._save_progress()

    async def _step(self):
        print(f'[ORCHESTRATOR] EXECUTING STEP: {self.state}')

        if self.state == ResearchState.INITIAL:
            self.state = ResearchState.PLANNING
            try:
                t0 = time.time()
                result = await self.planner.execute({'question': self.question})
                self.metrics['stage_timings']['planning'] = round(time.time() - t0, 3)
                self.metrics['api_calls'] += 1
                self.data['plan'] = result['plan']
                self.state = ResearchState.SEARCHING
            except Exception as e:
                print(f"[ORCHESTRATOR] PLANNING ERROR: {e}")
                self.metrics['stage_timings']['planning'] = "failed"
                self.state = ResearchState.FAILED

        elif self.state == ResearchState.SEARCHING:
            try:
                t0 = time.time()
                serp_provider = SerpApiProvider()
                scholar_provider = SemanticScholarProvider()

                queries = [self.question]
                if self.data['plan'] and 'subquestions' in self.data['plan']:
                    subquestions = self.data['plan']['subquestions']
                    queries = []
                    for sq in subquestions:
                        if isinstance(sq, dict) and 'question' in sq:
                            queries.append(sq['question'])
                        elif isinstance(sq, str):
                            queries.append(sq)
                        else:
                            queries.append(str(sq))

                queries = queries[:self.profile["max_queries"]]

                serp_tasks = [serp_provider.search(q) for q in queries]
                scholar_tasks = [scholar_provider.search(q) for q in queries]

                all_search_tasks = serp_tasks + scholar_tasks
                search_results_nested = await asyncio.gather(*all_search_tasks, return_exceptions=True)

                raw_results = []
                for res_list in search_results_nested:
                    if isinstance(res_list, list):
                        raw_results.extend(res_list)

                unique_results = []
                seen_links = set()
                for res in raw_results:
                    link = res.get('link')
                    if link and link not in seen_links:
                        unique_results.append(res)
                        seen_links.add(link)

                unique_results = unique_results[:self.profile["max_sources"]]
                search_date = datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")

                self.data['evidence'] = unique_results
                self.evidence_list = []
                for idx, res in enumerate(unique_results, 1):
                    self.evidence_list.append({
                        'evidence_id': str(uuid.uuid4()),
                        'source_index': idx,
                        'source_title': res.get('title'),
                        'claim': res.get('snippet'),
                        'url': res.get('link'),
                        'source_type': res.get('source_type', 'web/news'),
                        'publication_date': res.get('publication_date', 'Unknown'),
                        'full_text_reviewed': res.get('full_text_reviewed', False),
                        'retrieval_date': search_date
                    })

                self.metrics['methodology_audit'] = {
                    'search_queries': queries,
                    'search_date': search_date,
                    'total_retrieved': len(raw_results),
                    'deduplicated_sources': len(unique_results),
                    'providers_used': ['SerpApi (Google)', 'Semantic Scholar API']
                }

                search_duration = time.time() - t0
                self.metrics['stage_timings']['searching'] = round(search_duration, 3)
                self.progress_log.append(f"Searched {len(queries)} queries concurrently, found {len(unique_results)} unique sources in {search_duration:.2f}s")
                self.state = ResearchState.CRITICIZING
            except Exception as e:
                print(f"[ORCHESTRATOR] SEARCHING ERROR: {e}")
                self.metrics['stage_timings']['searching'] = "failed"
                self.state = ResearchState.FAILED

        elif self.state == ResearchState.CRITICIZING:
            try:
                t0 = time.time()
                result = await self.critic.execute({'evidence': self.evidence_list})
                self.metrics['stage_timings']['criticizing'] = round(time.time() - t0, 3)
                self.metrics['api_calls'] += 1

                if result['analysis'].get('needs_more_research') and self.followup_count < 1 and self.profile_name != "quick":
                    self.followup_count += 1
                    self.state = ResearchState.FOLLOWUP
                else:
                    self.state = ResearchState.SYNTHESIZING
            except Exception as e:
                print(f"[ORCHESTRATOR] CRITIC ERROR: {e}")
                self.metrics['stage_timings']['criticizing'] = "failed"
                self.state = ResearchState.SYNTHESIZING

        elif self.state == ResearchState.FOLLOWUP:
            self.state = ResearchState.SEARCHING

        elif self.state == ResearchState.SYNTHESIZING:
            try:
                if self.synthesis_count >= 2:
                     raise Exception("Max synthesis attempts reached")
                self.synthesis_count += 1

                t0 = time.time()
                result = await self.synthesizer.execute({
                    'evidence': self.evidence_list,
                    'question': self.question,
                    'plan': self.data['plan'],
                    'profile': self.profile_name,
                    'methodology': self.metrics.get('methodology_audit', {})
                })
                synth_duration = time.time() - t0
                self.metrics['stage_timings']['synthesizing'] = round(synth_duration, 3)
                self.metrics['api_calls'] += len(self.profile["sections"])
                self.data['report'] = result['report']
                self.progress_log.append(f"Generated reproducible comprehensive report in {synth_duration:.2f}s ({result.get('completed_sections', 0)} sections)")
                self.state = ResearchState.COMPLETED
            except Exception as e:
                print(f"[ORCHESTRATOR] SYNTHESIZE ERROR: {e}")
                self.metrics['stage_timings']['synthesizing'] = "failed"
                self.state = ResearchState.FAILED

    def _save_progress(self):
        with self.Session() as db:
            session = db.query(ResearchSession).filter(ResearchSession.id == self.session_id).first()
            if session:
                session.state = self.state.name
                new_logs = session.progress_log or []
                session.progress_log = self.progress_log
                session.metrics = self.metrics
                session.evidence = self.evidence_list
                session.final_report = self.data.get('report')
                from sqlalchemy.orm.attributes import flag_modified
                flag_modified(session, 'progress_log')
                flag_modified(session, 'metrics')
                flag_modified(session, 'evidence')
                db.commit()
