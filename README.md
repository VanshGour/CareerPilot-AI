# CareerPilot AI 🚀

[![CareerPilot AI CI/CD](https://github.com/VanshGour/CareerPilot-AI/actions/workflows/ci-cd.yml/badge.svg)](https://github.com/VanshGour/CareerPilot-AI/actions/workflows/ci-cd.yml)
[![Live Demo](https://img.shields.io/badge/🚀_Live_Demo-Vercel-000000?style=for-the-badge&logo=vercel&logoColor=white)](https://vansh-pilot.vercel.app)
[![Swagger Docs](https://img.shields.io/badge/⚡_API_Docs-Swagger_UI-85EA2D?style=for-the-badge&logo=swagger&logoColor=black)](https://careerpilot-backend.onrender.com/docs)
[![Deploy to Render](https://img.shields.io/badge/Deploy_Backend_to-Render-46E3B7?style=for-the-badge&logo=render&logoColor=black)](https://render.com/deploy?repo=https://github.com/VanshGour/CareerPilot-AI)

**An AI-powered Job Application Copilot that guides job seekers through every stage of their career journey.**

> **⚡ Instant 1-Click Demo:** Open the **[Live App](https://vansh-pilot.vercel.app)** and click **`1-Click Demo Resume`** on the Dashboard to load a pre-built Software Engineer PDF and test ATS compliance, bullet rewriting, skill-gap roadmaps, and mock interviews immediately—no signup or file upload required.

CareerPilot AI is a full-stack platform featuring resume analysis, description rewriting, ATS compatibility audits, skill gap roadmapping, job application tracking, and interactive AI mock interviews.

---

## 📸 Application Previews

| Professional Job Application Suite | Interactive Kanban Application Pipeline |
| :---: | :---: |
| ![CareerPilot Suite](docs/screenshots/careerpilot_dashboard.png) | ![CareerPilot Pipeline](docs/screenshots/careerpilot_pipeline.png) |

---

## ✨ Complete Feature Matrix (All 8 Milestones)

| # | Feature / Milestone | Description | Status |
|---|---------------------|-------------|:------:|
| **01** | **AI Resume Coach** | Rewrite passive bullet points into high-impact descriptions using the Google XYZ formula and quantifiable metrics. | 🟢 **Complete** |
| **02** | **ATS Compatibility Checker** | Comprehensive audit: ATS score (0-100), layout formatting checks, section header detection, and missing job requirements. | 🟢 **Complete** |
| **03** | **User Authentication** | Secure signup, login, JWT token auth, bcrypt password hashing, and user sessions. | 🟢 **Complete** |
| **04** | **Database Integration** | SQLite & PostgreSQL ORM (SQLAlchemy) to persist user profiles, resumes, analyses, and applications. | 🟢 **Complete** |
| **05** | **Job Application Tracker** | Kanban-style pipeline tracker (Wishlist ➔ Applied ➔ Screening ➔ Interview ➔ Offer ➔ Rejected) with notes & interview dates. | 🟢 **Complete** |
| **06** | **AI Mock Interview** | Personalized interview questions generator + interactive real-time answer evaluation and STAR critique. | 🟢 **Complete** |
| **07** | **Skill Gap Analyzer** | Detailed skill match breakdown with critical missing skills and a personalized 4-week learning curriculum. | 🟢 **Complete** |
| **08** | **Live Deployment** | Production-ready with Dockerfile, Procfile, locked `requirements.txt`, Vercel config, and full deployment guide. | 🟢 **Complete** |

---

## 🛠️ Tech Stack

- **Frontend**: React 19, Vite, Axios, jsPDF, Modern CSS3
- **Backend**: Python 3.11, FastAPI, SQLAlchemy ORM, PyMuPDF, PyJWT, Bcrypt
- **AI Engine**: Groq Cloud API (`openai/gpt-oss-20b`)
- **Database**: SQLite (local) / PostgreSQL (production)
- **CI/CD & Deployment**: GitHub Actions (CI/CD + GHCR) · Render Blueprint (Backend) · Vercel (Frontend) · Docker

---

## 📁 Project Structure

```text
AI-Job-Copilot/
├── backend/
│   ├── main.py                  # FastAPI server with all 8 module endpoints
│   ├── database.py              # SQLAlchemy engine & session setup
│   ├── models.py                # Database ORM models (User, Resume, JobApp, etc.)
│   ├── schemas.py               # Pydantic request & response schemas
│   ├── auth.py                  # Password hashing & JWT verification
│   ├── requirements.txt         # Locked Python dependencies
│   ├── Dockerfile               # Production container image
│   ├── Procfile                 # Process file for Render/Railway
│   └── test_api_auth.py         # Automated API test suite
├── frontend/
│   ├── src/
│   │   ├── App.jsx              # Unified React dashboard with all 8 modules
│   │   ├── App.css              # Custom responsive styles & animations
│   │   └── main.jsx
│   ├── vercel.json              # Vercel deployment rewrite rules
│   ├── package.json
│   └── index.html
├── .github/workflows/
│   └── ci-cd.yml                # GitHub Actions CI/CD (tests, build, GHCR, deploy)
├── DEPLOYMENT.md                # Step-by-step live deployment instructions
├── render.yaml                  # 1-click Render Blueprint (FastAPI + PostgreSQL)
├── .gitignore
└── README.md
```

---

## ⚙️ Local Development Setup

### 1. Clone & Enter Repository

```bash
git clone https://github.com/VanshGour/CareerPilot-AI.git
cd CareerPilot-AI
```

### 2. Backend Setup

```bash
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1   # On Windows (or source venv/bin/activate on Linux/Mac)
pip install -r requirements.txt
```

Create a `.env` file inside `backend/`:
```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-20b
JWT_SECRET_KEY=a_random_32_character_secret_string
DATABASE_URL=sqlite:///./careerpilot.db
```

Start the backend:
```bash
python -m uvicorn main:app --reload
```
- API runs at: `http://127.0.0.1:8000`
- Interactive Swagger docs at: `http://127.0.0.1:8000/docs`

### 3. Frontend Setup

In a new terminal:
```bash
cd frontend
npm install
npm run dev
```
- Frontend runs at: `http://localhost:5173`

### 4. Health Check Verification

Verify backend service connectivity:
```bash
curl http://127.0.0.1:8000/health
# Returns: {"status":"running","project":"AI Job Application Copilot"}
```

---

## 🚀 Live Cloud Deployment

- **Live Frontend:** [vansh-pilot.vercel.app](https://vansh-pilot.vercel.app)
- Read **[DEPLOYMENT.md](DEPLOYMENT.md)** for instructions on GitHub Actions CI/CD, 1-click **Render Blueprint** (`render.yaml`) backend deployment, and **Vercel** frontend setup.

---

## 👨‍💻 Author

**Vansh Gour** — [GitHub](https://github.com/VanshGour) · [LinkedIn](https://linkedin.com/in/vansh-gour-3632b0292) · [LeetCode](https://leetcode.com/u/Vansh_Gour/)
