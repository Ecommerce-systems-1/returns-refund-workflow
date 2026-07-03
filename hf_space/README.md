---
title: Returns & Refund Workflow
emoji: ↩️
colorFrom: yellow
colorTo: gray
sdk: docker
app_port: 7860
pinned: false
---

# Returns & Refund Workflow

Return requests move through REQUESTED → LABEL_ISSUED → IN_TRANSIT → RECEIVED → INSPECTED → REFUNDED with an audit event log.

The landing page is an interactive API console — click any endpoint to call the live API.

## API

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| POST | `/api/returns` | Create a return request |
| GET | `/api/returns/{id}` | Return detail + events |
| POST | `/api/returns/{id}/advance` | Advance to next state |

## Stack

Python 3.11 · FastAPI · SQLite · Pydantic v2 · Next.js 14 (static export) · Tailwind CSS · Docker
