# Universal AI Video Agent

Topic-driven video production agent, built in stages.

## Current capabilities
- FastAPI backend and browser dashboard
- Create and track video jobs
- Generate a structured story and scene storyboard through Hugging Face Inference Providers (OpenAI-compatible chat completions)
- Validate and normalize storyboard scene durations

## Connect Hugging Face
1. Sign in to Hugging Face and open https://huggingface.co/settings/tokens.
2. Create a **fine-grained** access token with **Make calls to Inference Providers** permission.
3. Set the token as the server environment variable `HF_TOKEN`. Do not put it in browser JavaScript, Git commits, or public repository files.
4. Keep `LLM_BASE_URL=https://router.huggingface.co/v1`.
5. Default model: `deepseek-ai/DeepSeek-V3.2:cheapest`. You can change `LLM_MODEL` to another model currently served by an Inference Provider.

Hugging Face Inference Providers are pay-as-you-go. A Free account does not mean unlimited free inference; check current pricing/credits in your Hugging Face account before making requests.

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Paste your HF token into the local .env file (never commit it).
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

GitHub stores source code; it is not itself a GPU video-generation runtime. Full MP4 production needs real image/video/audio providers and a running backend.
