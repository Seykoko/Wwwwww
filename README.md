# Universal AI Video Agent

An extensible, topic-driven video production agent. Intended workflow:
1. Turn a topic into a story and narration script.
2. Break the script into scenes and prompts.
3. Generate scene images with a configured image provider.
4. Generate/animate clips with a configured video provider.
5. Add narration, subtitles and sound effects.
6. Assemble and validate an MP4.

## Current status
This repository starts with a runnable FastAPI backend and a simple web interface for creating and tracking jobs. It does **not** pretend to generate media when no provider is configured. Image/video generation requires real provider adapters and valid API credentials.

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000. API docs: http://127.0.0.1:8000/docs

## Configuration
Copy `.env.example` to `.env`. Provider integrations are opt-in. Never commit API keys.

## Roadmap
- [x] Job API and status tracking
- [x] Topic-to-storyboard planning interface
- [ ] Real LLM provider for script/storyboard generation
- [ ] Image generation provider
- [ ] Video generation provider
- [ ] Voice, subtitle and sound-effect pipeline
- [ ] MP4 assembly and quality checks
- [ ] Persistent database, queue and deployment

GitHub stores source code; it does not itself run GPU video generation. A deployed backend and external media-generation services are required for automatic MP4 production.
