# CV Maker

A local-first web app for managing job applications, building tailored CVs, and generating professional PDFs with LaTeX. Uses the Claude API to analyze job descriptions and draft cover letters.

![Dashboard](screenshots/dashboard.png)

## What it does

- **Track applications** through a pipeline: draft, applied, replied, interviewing, offer, rejected — with automatic ghosting detection when companies go silent
- **Build multiple CV variants** with different project/experience/skill combinations for different roles
- **Generate PDFs** from LaTeX templates (one-page and two-page)
- **Analyze job fit** by pasting a job description and getting a match percentage, suggested projects to highlight, and tailored bullet points
- **Draft cover letters** based on your CV and the job description

## Screenshots

| Applications | CV Editor |
|---|---|
| ![Applications list](screenshots/applications.png) | ![CV editor](screenshots/cv-editor.png) |

| Application Detail |
|---|
| ![Application detail with status pipeline and job analysis](screenshots/application-detail.png) |

## Setup

### Prerequisites

- Python 3.10+
- A LaTeX compiler: [tectonic](https://tectonic-typesetting.github.io/) (recommended), `pdflatex`, or `xelatex`
- An [Anthropic API key](https://console.anthropic.com/) (for the AI features — the app works without it, you just won't get job analysis or cover letter drafting)

### Install

```bash
git clone https://github.com/andyzaur/CV_Maker.git
cd CV_Maker

python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

### Configure

```bash
cp .env.example .env
```

Edit `.env` and fill in your values:

```
ANTHROPIC_API_KEY=sk-ant-your-key-here
DATABASE_URL=sqlite:///./data/cv_maker.db
TECTONIC_PATH=/opt/homebrew/bin/tectonic
```

The `TECTONIC_PATH` should point to wherever your LaTeX compiler is installed. Run `which tectonic` (or `which pdflatex`) to find it.

### Run

```bash
# Optional: seed the database with example data
python seed.py

# Start the server
uvicorn app.main:app --reload
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000).

## How it works

The app is server-rendered with FastAPI and Jinja2 templates. Pages update dynamically using HTMX — no JavaScript framework needed. Styling is handled by Tailwind CSS via CDN.

All data is stored locally in a SQLite database (`data/cv_maker.db`). Generated PDFs and uploaded files live in the `data/` directory. Nothing is sent anywhere except Claude API calls when you explicitly trigger an analysis or cover letter draft.

### Project structure

```
app/
├── main.py              # App entry point + dashboard
├── models.py            # Database models
├── database.py          # SQLite connection
├── routes/
│   ├── applications.py  # Application CRUD, status updates, job analysis
│   ├── cv_builder.py    # CV variant editor, PDF generation
│   ├── cover_letters.py # Cover letter management + drafting
│   └── settings.py      # App configuration
├── services/
│   ├── claude_service.py  # Claude API integration
│   └── latex_service.py   # LaTeX rendering + PDF compilation
├── templates/           # HTML templates (Jinja2 + HTMX)
├── cv_templates/        # LaTeX templates (.tex.j2)
└── static/              # CSS, favicon
```

## Running tests

```bash
python -m pytest tests/ -v
```

## Tech stack

- **Backend:** FastAPI, SQLAlchemy, SQLite
- **Frontend:** Jinja2, HTMX, Tailwind CSS
- **PDF generation:** LaTeX (tectonic/pdflatex/xelatex)
- **AI integration:** Anthropic Claude API

## License

MIT
