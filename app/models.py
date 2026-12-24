from datetime import datetime, timezone
from enum import Enum
from pydantic import BaseModel, Field
from uuid import uuid4

class JobStatus(str, Enum):
    queued = "queued"
    planning = "planning"
    awaiting_providers = "awaiting_providers"
    completed = "completed"
    failed = "failed"

class CreateJobRequest(BaseModel):
    topic: str = Field(min_length=3, max_length=500)
    duration_seconds: int = Field(default=60, ge=5, le=3600)
    language: str = Field(default="en", min_length=2, max_length=12)
    style: str = Field(default="animated", max_length=100)
    aspect_ratio: str = Field(default="16:9", pattern=r"^(16:9|9:16|1:1|4:3)$")

class VideoJob(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    topic: str
    duration_seconds: int
    language: str
    style: str
    aspect_ratio: str
    status: JobStatus = JobStatus.queued
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    storyboard: list[dict] = Field(default_factory=list)
    message: str = "Job accepted. Media providers are not configured yet."
