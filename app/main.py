from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pathlib import Path
from app.models import CreateJobRequest, VideoJob, JobStatus

app = FastAPI(title="Universal AI Video Agent", version="0.1.0")
JOBS: dict[str, VideoJob] = {}
WEB_FILE = Path(__file__).resolve().parent.parent / "web" / "index.html"

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "universal-ai-video-agent", "version": "0.1.0"}

@app.post("/api/jobs", response_model=VideoJob, status_code=202)
def create_job(request: CreateJobRequest):
    job = VideoJob(**request.model_dump())
    # Planning is deliberately explicit: without an LLM/media provider this
    # endpoint records the request but never fabricates a storyboard or MP4.
    job.status = JobStatus.awaiting_providers
    job.message = "Saved. Configure a story/LLM provider and image/video providers to run production."
    JOBS[job.id] = job
    return job

@app.get("/api/jobs")
def list_jobs():
    return list(JOBS.values())

@app.get("/api/jobs/{job_id}", response_model=VideoJob)
def get_job(job_id: str):
    job = JOBS.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job

@app.get("/", response_class=HTMLResponse)
def home():
    if not WEB_FILE.exists():
        return "<h1>Universal AI Video Agent</h1><p>Web UI not found.</p>"
    return WEB_FILE.read_text(encoding="utf-8")
