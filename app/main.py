from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pathlib import Path
from dotenv import load_dotenv
from app.models import CreateJobRequest, VideoJob, JobStatus
from app.storyboard import create_storyboard

load_dotenv()
app = FastAPI(title="Universal AI Video Agent", version="0.3.0")
JOBS: dict[str, VideoJob] = {}
WEB_FILE = Path(__file__).resolve().parent.parent / "web" / "index.html"

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "universal-ai-video-agent", "version": "0.3.0"}

@app.post("/api/jobs", response_model=VideoJob, status_code=202)
def create_job(request: CreateJobRequest):
    job = VideoJob(**request.model_dump())
    job.status = JobStatus.awaiting_providers
    job.message = "Job saved. Generate a story and storyboard using the free community AI provider."
    JOBS[job.id] = job
    return job

@app.post("/api/jobs/{job_id}/plan", response_model=VideoJob)
def plan_job(job_id: str):
    job = JOBS.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    job.status = JobStatus.planning
    job.message = "Generating story and storyboard..."
    try:
        result = create_storyboard(job.topic, job.duration_seconds, job.language, job.style, job.aspect_ratio)
        job.storyboard = result["scenes"]
        job.message = f"Storyboard ready: {result.get('title', job.topic)}. Image/video/audio providers are not connected yet."
        job.status = JobStatus.awaiting_providers
        return job
    except Exception as exc:
        job.status = JobStatus.failed
        job.message = str(exc)
        raise HTTPException(status_code=503, detail=job.message)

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
