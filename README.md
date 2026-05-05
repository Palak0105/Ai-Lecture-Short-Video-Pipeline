# AI Lecture to Short-Video Pipeline

Production-ready local project that turns a long lecture video into **3–5 short clips** (vertical + horizontal), with **LLM-generated titles/descriptions/hashtags**, and a **clean dashboard UI**.

## What you get

- **Flask backend** (modular services)
  - Upload video
  - Async pipeline job runner with step-by-step status
  - Transcription (mock mode by default for lightweight local runs)
  - Clip detection + metadata generation via **Groq**
  - FFmpeg clip cutting + vertical/horizontal formatting
  - Optional burned-in subtitles
- **React + Tailwind + Framer Motion frontend**
  - Upload page (drag & drop + progress)
  - Processing page (animated stepper)
  - Results page (clip cards with preview + downloads)

---

## Prerequisites

- **Python 3.10+**
- **Node 18+**
- **FFmpeg** installed and on PATH
  - macOS: `brew install ffmpeg`

---

## Quickstart (Backend)

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# edit .env with your keys

python -m flask --app app run --port 5000 --debug
```

Backend will run at `http://localhost:5000`.

### Environment variables

See `backend/.env.example`.

---

## Quickstart (Frontend)

```bash
cd frontend
npm install
npm run dev
```

Frontend will run at `http://localhost:5173`.

---

## API (summary)

- `POST /api/jobs` (multipart form: `video`)
  - returns: `{ ok, job_id, status }`
- `GET /api/jobs/<job_id>`
  - returns job status, progress, and results when done
- `GET /api/assets/<job_id>/<filename>`
  - serves generated clips/thumbnails/subtitles

### Example: create job

```bash
curl -F "video=@/path/to/lecture.mp4" http://localhost:5000/api/jobs
```

Example response:

```json
{
  "ok": true,
  "job_id": "3a8b0d0c9a8e4b9d8e0b8b4c0d1e2f3a",
  "status": {
    "job_id": "3a8b0d0c9a8e4b9d8e0b8b4c0d1e2f3a",
    "state": "queued",
    "step": "upload",
    "progress": 0.0,
    "message": null,
    "error": null,
    "result": null,
    "created_at": 1730000000.0,
    "updated_at": 1730000000.0
  }
}
```

---

## Notes

- Default transcription uses **mock mode** so the app runs without heavy ML dependencies.
- Groq calls require `GROQ_API_KEY`. If missing, backend falls back to a safe heuristic clip selection so the pipeline still runs.
- CI includes a guardrail at `.github/workflows/no-openai-check.yml` that fails push/PR checks if any `openai` reference is added.

