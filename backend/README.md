# Lambda - AI Content Generation Backend

A complete FastAPI backend for an AI-powered content generation platform, supporting presentations, documents, webpages, social media content, and graphics.

## Architecture Overview

This backend follows the architecture breakdown from the Gamma product analysis:

### Key Patterns Implemented

1. **Entry Flow (4 Ways to Start)**
   - Generate from prompt (main flow)
   - Paste in text (skip research step)
   - Create from template (Phase 3)
   - Import file/URL (Phase 3)

2. **Content-Type Router**
   - 5 specialist agents, each with its own schema
   - Separate configuration forms per content type
   - Independent prompt templates

3. **Editable Outline Stage** ⭐ MOST IMPORTANT
   - LLM generates outline first (cheap)
   - User can edit before expensive full generation
   - Prevents regeneration waste

4. **Customization Panel**
   - Verbosity settings
   - Theme selection
   - Image style & model picker
   - All params bundled with outline

5. **Multi-Provider Image Generation**
   - Abstraction layer for multiple providers
   - Auto-select routing policy
   - Cost gating via model registry

6. **Content/Style Separation**
   - PATCH single block for independent editing
   - Style changes never trigger AI regeneration
   - Content and style as separate JSON objects

## Project Structure

```
backend/
├── agents/                 # Specialist content generation agents
│   ├── base_agent.py      # Base agent with LLM integration
│   ├── presentation_agent.py
│   ├── document_agent.py
│   ├── webpage_agent.py
│   ├── social_agent.py
│   ├── graphic_agent.py
│   └── router.py          # Routes requests to specialist agents
│
├── api/                   # FastAPI endpoints
│   ├── generate.py        # POST prompt → outline (SSE stream support)
│   ├── outline.py         # GET/PUT outline (editable stage)
│   ├── content.py         # POST outline → full content (background task)
│   ├── blocks.py          # PATCH single block (content/style editing)
│   ├── images.py          # POST generate image (multi-provider)
│   └── export.py          # PDF/PPTX export
│
├── services/              # Business logic layer
│   ├── image_generation.py    # Multi-provider abstraction
│   ├── model_registry.py      # Config-driven model management
│   ├── template_renderer.py   # Block → HTML rendering
│   ├── overflow_checker.py    # Content validation
│   └── export_service.py      # PDF/PPTX generation
│
├── models/                # Pydantic schemas
│   ├── outline.py         # Outline schemas (5 types)
│   ├── block.py          # Block with content/style separation
│   ├── project.py        # Project with status tracking
│   └── image.py          # Image models & style registry
│
├── db/                    # Database layer
│   ├── database.py        # SQLAlchemy setup
│   └── models.py          # ORM models (Project, User, etc)
│
├── alembic/               # Database migrations
│   └── versions/
│
├── config.py              # Configuration management
├── main.py               # FastAPI application
└── requirements.txt
```

## Setup Instructions

### 1. Install Dependencies

```powershell
cd backend
pip install -r requirements.txt
```

### 2. Configure Environment

Copy `.env.example` to `.env` and fill in your API keys:

```powershell
copy .env.example .env
```

Required API keys:
- `OPENAI_API_KEY` or `ANTHROPIC_API_KEY` (for LLM)
- `REPLICATE_API_TOKEN` (for Flux/Ideogram models)
- `STABILITY_API_KEY` (optional, for Stability AI)

### 3. Setup Database

```powershell
# Create PostgreSQL database
# Update DATABASE_URL in .env

# Run migrations
alembic upgrade head
```

### 4. Create Required Directories

```powershell
New-Item -ItemType Directory -Force -Path uploads, exports
```

### 5. Run the Server

```powershell
# Development mode
python main.py

# Or with uvicorn
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

API documentation: `http://localhost:8000/docs`

## API Flow Example

### Complete Generation Flow

1. **Generate Outline** (cheap, fast)
```bash
POST /api/generate/prompt
{
  "prompt": "The future of AI in education",
  "contentType": "presentation",
  "config": {
    "slideCount": 10,
    "style": "Modern",
    "format": "16:9"
  }
}
```

2. **Edit Outline** (user can modify)
```bash
PUT /api/outline/{project_id}
{
  "title": "AI in Education: A New Era",
  "slides": [...],
  "customization": {
    "verbosity": "Detailed",
    "theme": "Indigo",
    "artStyle": "Illustration"
  }
}
```

3. **Generate Full Content** (expensive, background)
```bash
POST /api/content/{project_id}/generate
# Returns immediately, generation happens in background
```

4. **Poll Status**
```bash
GET /api/content/{project_id}/status
```

5. **Edit Individual Blocks** (no AI call)
```bash
PATCH /api/blocks/{project_id}/blocks/{block_id}
{
  "style": {
    "backgroundColor": "#F5F3FF",
    "contentAlignment": "center"
  }
}
```

6. **Generate Images**
```bash
POST /api/images/generate
{
  "prompt": "Modern classroom with AI technology",
  "style": "photo",
  "model": "flux-2-fast"
}
```

7. **Export**
```bash
POST /api/export/{project_id}/pptx
# Returns download URL
```

## Key Features

### 1. Specialist Agents
Each content type has a dedicated agent with custom prompts and schemas:
- **Presentation**: Slide-based with bullet points
- **Document**: Section-based with paragraphs
- **Webpage**: Hero + sections with CTAs
- **Social**: Card-based with platform sizing
- **Graphic**: Element-based design specs

### 2. Multi-Provider Image Generation
Unified `generate_image()` interface supporting:
- Replicate (Flux, Ideogram)
- OpenAI (DALL-E)
- Stability AI

Add new providers by updating `model_registry` config.

### 3. Background Generation
Content generation runs as background task using FastAPI's `BackgroundTasks`.
Frontend polls `/status` endpoint for progress.

### 4. Export Support
- **PDF**: ReportLab rendering
- **PPTX**: python-pptx with theme support
- **HTML**: For webpages

## Database Schema

### Projects Table
```sql
CREATE TABLE projects (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36),
    prompt TEXT NOT NULL,
    content_type VARCHAR(50) NOT NULL,
    status VARCHAR(20) DEFAULT 'draft',
    config JSON,
    outline JSON,        -- Editable outline stage
    blocks JSON,         -- Generated content blocks
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);
```

## Build Priority (MVP Phases)

### Phase 1 - Core Loop ✅
- [x] Router with 2-3 content types
- [x] Prompt → editable outline stage
- [x] Generate call → basic canvas

### Phase 2 - Parity Features ✅
- [x] Verbosity + theme controls
- [x] Image style picker
- [x] Per-block style toolbar
- [x] Multi-provider image generation

### Phase 3 - Polish (Future)
- [ ] Template gallery
- [ ] Import file/URL
- [ ] Multi-format export improvements
- [ ] Graphics 3-step wizard
- [ ] Overflow detection engine

## Development Tips

### Adding a New Content Type

1. Create specialist agent in `agents/`:
```python
class MyContentAgent(BaseAgent):
    def get_system_prompt(self) -> str:
        return "Your specialist prompt..."
    
    def get_outline_schema(self) -> Dict:
        return {...}
```

2. Register in `agents/router.py`:
```python
self._agents["my-content"] = MyContentAgent()
```

3. Add config in `api/generate.py`:
```python
"my-content": {
    "param1": {...},
    "param2": {...}
}
```

### Adding a New Image Provider

1. Add to `services/image_generation.py`:
```python
async def _generate_my_provider(prompt: str, model: str) -> str:
    # Your provider integration
    return image_url
```

2. Update `models/image.py`:
```python
IMAGE_MODELS["my-model"] = {
    "cost": 2,
    "tier": "everyone",
    "provider": "my-provider"
}
```

## Testing

```powershell
# Run with test database
$env:DATABASE_URL="postgresql://test:test@localhost/gamma_test"
python -m pytest tests/
```

## Production Deployment

1. Set `DEBUG=False` in production
2. Use production database (not SQLite)
3. Setup Redis for Celery background tasks
4. Configure file storage (S3, CloudFlare R2)
5. Add rate limiting
6. Enable HTTPS
7. Setup monitoring (Sentry, DataDog)

## Credits & Attribution

Architecture based on analysis of [Gamma.app](https://gamma.app) - an AI-powered presentation and document creation tool.

This is an educational implementation demonstrating the core patterns and architecture.
