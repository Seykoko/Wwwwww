# Universal AI Video Agent

Topic-driven video production agent, built in stages.

## Current capabilities
- FastAPI backend and browser dashboard
- Create and track video jobs
- Generate a structured story and scene storyboard through an OpenAI-compatible chat-completions API
- Validates and normalizes storyboard scene durations

## Not yet implemented
Real image generation, video generation/animation, voice, sound effects, subtitles, MP4 assembly, persistent database and production deployment. The app does not claim to export a video until those services are connected and tested.

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with an OpenAI-compatible provider URL, API key and model.
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000 and API docs at http://127.0.0.1:8000/docs.

## API
- `GET /api/health`
- `POST /api/jobs`
- `POST /api/jobs/{job_id}/plan`
- `GET /api/jobs`
- `GET /api/jobs/{job_id}`

## Security
Never commit API keys. Store them in the server environment or an untracked local `.env` file.

GitHub stores source code; it is not itself a GPU video-generation runtime. Full MP4 production needs real image/video/audio providers and a running backend.
