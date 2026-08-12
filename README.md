# Atelier — AI-Powered Creative Workspace

> Turn a thought into something brilliant. Atelier is a full-stack AI creative workspace for generating presentations, web pages, documents, social posts, and graphics — all from a single prompt.

---

## ✦ Features

- **AI Content Generation** — Create presentations, documents, web pages, social posts, and graphics using OpenAI, Anthropic, or Replicate
- **Image Studio** — Generate custom visuals directly inside the workspace
- **Multi-format Export** — Export to PDF, PPTX, and more
- **Light & Dark Mode** — Mauve glossy dark / light lavender themes with full 3D animations
- **Account Switching** — Multi-account support with per-account avatar colours
- **Responsive Design** — Full desktop, tablet, and mobile support with animated drawer navigation
- **Library** — Filter and manage all your projects by type
- **Animated Landing Page** — Particle network, morphing blobs, 3D floating shapes, character-split headings, magnetic buttons, tilt cards, and cursor glow

---

## 🛠 Tech Stack

### Frontend
| Technology | Purpose |
|---|---|
| React 19 | UI framework |
| Vite 8 | Build tool & dev server |
| Pure CSS | Styling, animations, 3D effects |
| Playfair Display + DM Sans + DM Mono | Typography |

### Backend
| Technology | Purpose |
|---|---|
| FastAPI | REST API framework |
| SQLAlchemy + SQLite | Database ORM (SQLite for local dev) |
| Alembic | Database migrations |
| OpenAI / Anthropic | LLM content generation |
| Replicate | Image generation |
| python-pptx / fpdf2 | PPTX & PDF export |
| Celery + Redis | Background task queue |
| Uvicorn | ASGI server |

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- Node.js 18+

### 1. Clone the repo

```bash
git clone https://github.com/SrinjoyeeMondal/Atelier.git
cd Atelier
```

### 2. Backend setup

```bash
cd backend

# Create and activate a virtual environment (optional but recommended)
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file and add your API keys
cp .env.example .env
# Edit .env with your OPENAI_API_KEY, ANTHROPIC_API_KEY, etc.

# Start the backend
python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

Backend runs at **http://localhost:8000**  
API docs at **http://localhost:8000/docs**

### 3. Frontend setup

```bash
cd frontend

# Install dependencies
npm install

# Start the dev server
npm run dev
```

Frontend runs at **http://localhost:5173**

---

## ⚙️ Environment Variables

Create `backend/.env` from `backend/.env.example`:

```env
# AI Providers
OPENAI_API_KEY=your_openai_key
ANTHROPIC_API_KEY=your_anthropic_key
REPLICATE_API_TOKEN=your_replicate_token

# Database (SQLite for local dev — no setup needed)
DATABASE_URL=sqlite:///./atelier.db

# App
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_ORIGINS=http://localhost:5173
```

> AI generation endpoints require valid API keys. The app runs without them but generation will fail gracefully.

---

## 📁 Project Structure

```
Atelier/
├── frontend/
│   ├── src/
│   │   ├── main.jsx        # All React components
│   │   ├── styles.css      # All styles & animations
│   │   └── api.js          # API client
│   ├── index.html
│   └── package.json
│
└── backend/
    ├── main.py             # FastAPI app entry point
    ├── config.py           # Settings & env vars
    ├── api/                # Route handlers
    ├── agents/             # AI agent implementations
    ├── services/           # Export, image, model services
    ├── db/                 # Database models & session
    └── requirements.txt
```

---

## 🎨 Design System

| Token | Light | Dark |
|---|---|---|
| Page background | Lavender `#f0ebff` | Deep mauve `#1a1225` |
| Surface | White `#ffffff` | Mauve `#231833` |
| Accent | Indigo `#1a3fa8` | Violet `#8b5cf6` |
| Text | Navy `#1e1040` | Pearl `#ede8f5` |

---

## 📄 License

MIT © 2026 Atelier
