# AI Video Localization Platform — Skeleton

Full frontend + backend + DB + auth + billing skeleton, with the six AI/ML
processing steps stubbed out. See [`.claude/plans/quizzical-toasting-sphinx.md`](.claude/plans/quizzical-toasting-sphinx.md)
for the build plan and the specific deviations from the original spec
(Razorpay instead of Stripe, no hosted customer portal, etc).

## What's real vs. stubbed

**Real from day one:** auth (Supabase), database (Postgres/SQLite), object
storage (Cloudflare R2), billing (Razorpay), the Celery job pipeline's control
flow (sequencing, retries, idempotency, the parallel enhance/extract-audio
step), rate limiting, the free-trial duration cap.

**Stubbed** (isolated in `backend/app/services/`, one file each, matching the
exact input/output signature the real tool will need):

| File | Stands in for |
|---|---|
| `transcription.py` | faster-whisper / Whisper API |
| `translation.py` | Claude API |
| `dubbing.py` | ElevenLabs |
| `upscaling.py` | Real-ESRGAN |
| `lipsync.py` | Wav2Lip / LatentSync |
| `audio_separation.py` | Demucs |
| `gpu_orchestration.py` | RunPod serverless |
| `downloader.py` | yt-dlp (URL download + duration probing) |
| `muxer.py` | FFmpeg (audio mix, final mux, preview transcode) |

Swapping a stub for the real thing should only ever mean editing that one
file's function body — the signature, the DB writes around it, and the
pipeline sequencing all already exist.

## Running it locally

### Backend

```bash
cd backend
python -m venv venv
venv/Scripts/pip install -r requirements.txt   # venv/bin/pip on macOS/Linux
venv/Scripts/python -m alembic upgrade head     # creates + seeds a local dev.db (SQLite)
venv/Scripts/python -m uvicorn app.main:app --reload --port 8000
```

Visit `http://localhost:8000/docs` for the live OpenAPI docs, or
`http://localhost:8000/api/plans` to confirm the DB + seed data.

Run the test suite (no external accounts needed — Celery runs in eager mode
against an isolated SQLite file):

```bash
venv/Scripts/python -m pytest tests/ -v
```

For real async processing you also need a worker:

```bash
venv/Scripts/python -m celery -A app.celery_app.celery_app worker --loglevel=info --pool=solo
```

(`--pool=solo` is a Windows requirement; use the default prefork pool with
concurrency > 1 elsewhere — the `enhancing`/`extracting_audio` parallel group
needs more than one worker slot to make progress instead of deadlocking on
itself.)

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Visit `http://localhost:3000`. Copy `.env.example` to `.env.local` first —
until you fill in real Supabase values, auth-gated pages will just redirect
to `/login`, but the landing page, pricing (live from the backend), and the
signup/login forms all render fine.

## What you need to create before this is fully live

Three free/test-mode accounts unlock the parts that can't be exercised with
placeholder config:

1. **Supabase project** (Auth + Postgres). Project Settings → API for the
   URL/anon key (frontend `.env.local`) and JWT secret (backend `.env`).
   Point `DATABASE_URL` at its Postgres connection string when you're ready
   to move off local SQLite — no code changes needed either way.
2. **Cloudflare R2 bucket + API token.** Dashboard → R2 → Manage API Tokens.
   Needed for real file upload/download; without it, `/api/uploads/presign`
   and anything touching `services/storage.py` will error.
3. **Razorpay test-mode account.** Dashboard → Settings → API Keys for the
   key id/secret, Settings → Webhooks for the webhook secret (point it at
   `POST /api/billing/webhook`), and Subscriptions → Plans to create one
   Razorpay plan per row in the `plans` table, then set
   `RAZORPAY_PLAN_ID_STARTER/GROWTH/AGENCY` accordingly.

Every one of these is a config value in `backend/.env` / `frontend/.env.local`
— see the `.env.example` files in each folder for the full list.

## Known gaps worth knowing about

- **Razorpay has no Stripe-Checkout/Portal equivalent.** Checkout opens via
  Razorpay's client-side modal instead of a redirect, and `/account` has an
  in-app cancel button (`POST /api/billing/cancel`) instead of a hosted
  portal — see plan deviations #2-3.
- **`sharp` (a transitive Next.js dependency for image optimization) has a
  known high-severity libvips CVE** that's only fully fixed by upgrading to
  Next.js 16. The app doesn't use `next/image` anywhere, so it's a dormant
  dependency, not an active exploit path — worth revisiting when you're ready
  for the Next 16 migration.
- **Estimated time remaining on the job status page is a placeholder
  cadence** (stub steps run in milliseconds) — replace `estimateRemaining()`
  in `frontend/app/jobs/[id]/page.tsx` once real processing times exist.
