from fastapi import APIRouter, HTTPException, Response
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import uuid
import asyncio
import io
from ..orchestration.orchestrator import ResearchOrchestrator
from ..models.session import ResearchSession
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

router = APIRouter()

# Simple in-memory store for active orchestrators
active_orchestrators = {}
engine = create_engine("sqlite:///research_sessions.db")
SessionLocal = sessionmaker(bind=engine)

class StartResearchRequest(BaseModel):
    question: str
    profile: str = "standard"

@router.post("/research/start")
async def start_research(request: StartResearchRequest):
    print(f"\n[RESEARCH API] START REQUEST RECEIVED: {request.question} (Profile: {request.profile})")

    session_id = str(uuid.uuid4())
    print(f"[RESEARCH API] GENERATED SESSION ID: {session_id}")

    orchestrator = ResearchOrchestrator(session_id, request.question, profile=request.profile)
    print(f"[RESEARCH API] ORCHESTRATOR STARTING FOR SESSION: {session_id}")

    # Run in the background
    active_orchestrators[session_id] = orchestrator
    asyncio.create_task(orchestrator.run())
    print(f"[RESEARCH API] BACKGROUND TASK STARTED")

    return {"session_id": session_id, "status": "started", "profile": request.profile}

@router.get("/research/{session_id}/status")
async def get_status(session_id: str):
    return {"session_id": session_id, "status": active_orchestrators[session_id].state.name if session_id in active_orchestrators else "unknown"}

@router.get("/research/{session_id}/details")
async def get_details(session_id: str):
    with SessionLocal() as db:
        session = db.query(ResearchSession).filter(ResearchSession.id == session_id).first()
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        return {
            "session_id": session.id,
            "question": session.question,
            "state": session.state,
            "progress_log": session.progress_log,
            "metrics": session.metrics,
            "final_report": session.final_report
        }

@router.get("/research/{session_id}/evidence")
async def get_evidence(session_id: str):
    with SessionLocal() as db:
        session = db.query(ResearchSession).filter(ResearchSession.id == session_id).first()
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        return {"session_id": session.id, "evidence": session.evidence}

@router.get("/research/{session_id}/report.md")
async def download_markdown(session_id: str):
    with SessionLocal() as db:
        session = db.query(ResearchSession).filter(ResearchSession.id == session_id).first()
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        if not session.final_report:
            raise HTTPException(status_code=400, detail="Research report not ready or incomplete")

        return Response(
            content=session.final_report,
            media_type="text/markdown",
            headers={"Content-Disposition": f'attachment; filename="research_report_{session_id}.md"'}
        )

@router.get("/research/{session_id}/report.pdf")
async def download_pdf(session_id: str):
    with SessionLocal() as db:
        session = db.query(ResearchSession).filter(ResearchSession.id == session_id).first()
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        if not session.final_report:
            raise HTTPException(status_code=400, detail="Research report not ready or incomplete")

        try:
            buffer = io.BytesIO()
            doc = SimpleDocTemplate(
                buffer,
                pagesize=letter,
                rightMargin=54,
                leftMargin=54,
                topMargin=54,
                bottomMargin=54
            )

            styles = getSampleStyleSheet()
            title_style = ParagraphStyle(
                'ReportTitle',
                parent=styles['Heading1'],
                fontSize=18,
                leading=22,
                textColor=colors.HexColor('#1a202c'),
                spaceAfter=10
            )
            h2_style = ParagraphStyle(
                'ReportH2',
                parent=styles['Heading2'],
                fontSize=13,
                leading=16,
                textColor=colors.HexColor('#2b6cb0'),
                spaceBefore=12,
                spaceAfter=6
            )
            body_style = ParagraphStyle(
                'ReportBody',
                parent=styles['Normal'],
                fontSize=10,
                leading=14,
                textColor=colors.HexColor('#2d3748'),
                spaceAfter=6
            )

            story = []
            story.append(Paragraph("Autonomous Research Report", title_style))
            story.append(Paragraph(f"<b>Query:</b> {session.question}", body_style))
            story.append(Spacer(1, 8))
            story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#cbd5e0'), spaceAfter=12))

            lines = session.final_report.split('\n')
            for line in lines:
                line_stripped = line.strip()
                if not line_stripped:
                    story.append(Spacer(1, 4))
                    continue
                if line_stripped.startswith('# '):
                    continue
                elif line_stripped.startswith('## '):
                    story.append(Paragraph(line_stripped[3:].strip(), h2_style))
                elif line_stripped.startswith('### '):
                    story.append(Paragraph(line_stripped[4:].strip(), h2_style))
                elif line_stripped.startswith('- ') or line_stripped.startswith('* '):
                    bullet_text = line_stripped[2:].strip().replace('*', '')
                    story.append(Paragraph(f"• {bullet_text}", body_style))
                else:
                    story.append(Paragraph(line_stripped, body_style))

            doc.build(story)
            buffer.seek(0)

            return StreamingResponse(
                buffer,
                media_type="application/pdf",
                headers={"Content-Disposition": f'attachment; filename="research_report_{session_id}.pdf"'}
            )
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"PDF generation failed: {str(e)}")
