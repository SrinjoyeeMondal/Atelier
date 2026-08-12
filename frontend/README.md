# Atelier Studio

The React frontend for the Atelier FastAPI service. It follows the existing API workflow:

1. Create an outline from a prompt.
2. Review and refine the outline.
3. Generate content and edit its individual blocks.
4. Generate supporting images and export the final project.

## Run locally

```bash
cd frontend
cp .env.example .env
npm install
npm run dev
```

Set `VITE_API_URL` in `.env` to the address of the FastAPI backend (by default `http://localhost:8000`). Ensure that address is included in the backend's `ALLOWED_ORIGINS` setting.

## Production build

```bash
npm run build
```

The deployable static files are written to `dist/`.

## Backend routes used

- `POST /api/generate/prompt`
- `PUT /api/outline/{project_id}`
- `POST /api/content/{project_id}/generate`
- `GET /api/content/{project_id}/status`
- `GET /api/content/{project_id}`
- `PATCH /api/blocks/{project_id}/blocks/{block_id}`
- `POST /api/images/generate`
- `POST /api/export/{project_id}/{pdf|pptx}`
