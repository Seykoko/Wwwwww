# Universal AI Video Agent

Topic-driven video production agent, built in stages.

## Implemented
- FastAPI backend and browser dashboard
- Create, list and retrieve video jobs
- Story and storyboard generation through a public community Hugging Face Space
- Storyboard JSON validation and scene-duration normalization
- No Hugging Face token or paid inference API is required for the default story-planning path

## Free community AI provider
The default text provider is:
- Space: https://huggingface.co/spaces/specimba/nexus-os-lab
- Model selection: Qwen2.5-0.5B-Instruct
- Access: public community Space through Gradio Client

Community Spaces are not owned or guaranteed by this project. They can sleep, queue, change APIs, become unavailable, or exhaust shared GPU quotas. The story-planning provider was tested through the Space's exposed generation tool, but the GitHub-hosted backend deployment has not yet been tested.

Optional environment overrides:
```env
COMMUNITY_TEXT_SPACE=specimba/nexus-os-lab
COMMUNITY_TEXT_MODEL=qwen2.5-0.5b
```

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000 and API docs at http://127.0.0.1:8000/docs.

## API
- `GET /api/health`
- `POST /api/jobs`
- `POST /api/jobs/{job_id}/plan`
- `GET /api/jobs`
- `GET /api/jobs/{job_id}`

## Not yet implemented
Real image generation, video generation/animation, voice, sound effects, subtitles, MP4 assembly, persistent database and production deployment. The app does not claim to export a video until those services are connected and tested.

## Important
- No paid API, paid GPU, or automatic billing is enabled.
- Community Space availability and quota are not guaranteed.
- GitHub stores source code; it does not itself run the AI backend or render MP4 files.

## Deploy online for free (Render)
1. Sign in to Render and connect the GitHub account that owns this repository.
2. Open the Render Blueprint deploy page: https://render.com/deploy?repo=https://github.com/Seykoko/Wwwwww
3. Review the service and confirm the **Free** plan. Do not select a paid plan or add a payment method.
4. Wait for the first deploy, then open the generated `onrender.com` URL. Test `/api/health` and the dashboard.

The free Render service sleeps after 15 minutes without traffic and can take about a minute to wake. Its filesystem is ephemeral, and this app currently keeps jobs in memory; job records can be lost on restart. This deployment is a working online dashboard/API prototype, not yet a complete image-to-video/audio-to-MP4 production pipeline.
