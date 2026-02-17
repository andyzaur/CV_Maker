# CV Maker & Job Application Tracker — Design Document

**Date:** 2026-02-17
**Author:** Andrei Gherghisan
**Status:** Approved

---

## Overview

A personal, local-only web application to manage engineering job applications. The tool tracks application status and communications, stores per-job customized CV variants, and integrates Claude to suggest CV tailoring and estimate fit percentage from a job description. All data lives on the local machine.

---

## Tech Stack

| Layer | Choice | Reason |
|-------|--------|--------|
| Backend | Python + FastAPI | Familiar, easy subprocess calls for LaTeX |
| Templating | Jinja2 | Server-rendered HTML, no build step |
| Dynamic UI | HTMX | Dynamic updates without a JS framework |
| Styling | Tailwind CSS (CDN) | Clean UI, zero build toolchain |
| Database | SQLite + SQLAlchemy | Single-file, zero setup, easy backup |
| LaTeX compile | `tectonic` / `pdflatex` via subprocess | Already installed locally |
| AI | Claude API (`claude-sonnet-4-6`) | CV tailoring suggestions + match % |

---

## Data Model

### `Application`
| Field | Type | Notes |
|-------|------|-------|
| id | int PK | |
| company | str | |
| role | str | |
| job_url | str | Link to the original posting |
| job_description | text | Full pasted job description text |
| status | enum | `draft`, `applied`, `replied`, `interviewing`, `offer`, `rejected`, `ghosted` |
| applied_date | date | |
| last_activity_date | date | Auto-updated when a communication is added |
| match_pct | int | 0–100, Claude-estimated fit from job description vs CV |
| match_reasoning | text | Claude's explanation of the match % |
| cv_variant_id | FK → CVVariant | Which CV was used |
| cover_letter_id | FK → CoverLetter | Which cover letter was used |
| notes | text | Free-form notes |

### `CVVariant`
| Field | Type | Notes |
|-------|------|-------|
| id | int PK | |
| name | str | e.g. "DevOps focus", "Data/Automation" |
| base_template | enum | `one_page`, `two_page` |
| summary | text | Overridden summary text |
| included_project_ids | JSON list | Subset of project IDs from the pool |
| experience_overrides | JSON | `{experience_id: [bullet1, bullet2, ...]}` |
| skills_overrides | JSON | `{category: [skill1, skill2, ...]}` |
| tex_path | str | Path to generated `.tex` file |
| pdf_path | str | Path to compiled `.pdf` |
| created_at | datetime | |

### `Project` (base pool, seeded from CV)
| Field | Type | Notes |
|-------|------|-------|
| id | int PK | |
| name | str | |
| description | text | |
| tech | str | Comma-separated tech tags |
| github_url | str | |
| is_highlight | bool | Whether it goes in "Project Highlights" vs "Other Projects" |

### `Experience`
| Field | Type | Notes |
|-------|------|-------|
| id | int PK | |
| role | str | |
| company | str | |
| start_date | str | e.g. "Apr 2025" |
| end_date | str | e.g. "Present" |
| location | str | |
| default_bullets | JSON list | Default bullet points from base CV |
| sort_order | int | Display order |

### `Communication`
| Field | Type | Notes |
|-------|------|-------|
| id | int PK | |
| application_id | FK | |
| date | date | |
| subject | str | Label/subject of the email |
| file_path | str | Path to attached file (.eml, .pdf, .txt, etc.) |
| notes | text | |

### `CoverLetter`
| Field | Type | Notes |
|-------|------|-------|
| id | int PK | |
| name | str | |
| content | text | Plain text / markdown |
| application_id | FK | NULL if standalone template |
| created_at | datetime | |

---

## Pages & Routes

### Dashboard `/`
- Summary cards: total applications, active pipeline count, ghosted count (> N days no reply), interviews scheduled
- Recent activity feed
- Quick-add application button

### Applications List `/applications`
- Card or table view: company, role, status badge, applied date, days since last contact, match %
- Color-coded: green (active), amber (no reply > 7 days), red (ghosted > 14 days)
- Filter by status; sort by date or match %
- Job posting URL shown as clickable link

### Application Detail `/applications/{id}`
- Header: company, role, job URL link, match % badge with reasoning tooltip
- Status timeline stepper (applied → replied → interview → outcome)
- CV used: name + "Preview PDF" / "Download" links
- Cover letter used: name + preview
- Communications log: files listed in date order, upload button
- Notes textarea (auto-saved)
- Action buttons: "Edit CV for this job", "Edit cover letter", "Analyze with Claude"

### CV Builder `/cv-builder` and `/cv-variants/{id}`
- Select base template (1-page / 2-page)
- Edit summary text (textarea)
- Projects panel: checklist of all projects, drag-to-reorder included ones
- Experience accordion: each role shows default bullets, editable bullet list for this variant (add/remove/reorder)
- Skills editor: per-category tag inputs
- "Generate PDF" button → shows tectonic compile log, then PDF preview/download
- "Analyze with Claude" button → paste job description, Claude returns:
  - Suggested summary rewrite
  - Recommended projects to include
  - Bullet point suggestions per experience
  - Match percentage + reasoning

### Cover Letter Builder `/cover-letters/{id}`
- Textarea for cover letter content
- "Draft with Claude" button: sends job description + CV variant → Claude drafts cover letter
- Save button

### Settings `/settings`
- Ghosting threshold in days (default: 14)
- LaTeX compiler command (default: `tectonic`)
- Claude API key (stored in local `.env` file, never in DB)
- Generated files directory path

---

## CV Generation — End-to-End Flow

1. User configures a `CVVariant` in the CV Builder UI
2. User clicks "Generate PDF"
3. Backend `latex_service.py`:
   a. Queries the `CVVariant` + joined `Project`, `Experience` data
   b. Renders `cv_templates/cv_one_page.tex.j2` or `cv_two_page.tex.j2` (Jinja2 templates wrapping existing `.tex` structure)
   c. Writes output to `data/generated/{company}_{role}_v{n}.tex`
   d. Calls `subprocess.run(["tectonic", tex_path])` with timeout
   e. Returns PDF path or error log
4. HTMX swaps in a PDF preview panel or error message

---

## Claude Integration — Analysis Flow

1. User opens an application, pastes job description (stored to `job_description` field)
2. User clicks "Analyze with Claude"
3. Backend `claude_service.py`:
   a. Builds a structured prompt with:
      - The full job description
      - The user's base CV content (projects, experiences, skills, summary)
      - Current CV variant config
   b. Calls `claude-sonnet-4-6` API
   c. Parses response for: match %, reasoning, summary suggestion, project recommendations, bullet suggestions
4. Updates `Application.match_pct` and `Application.match_reasoning` in DB
5. HTMX swaps in suggestions panel inline — user can accept/edit each suggestion individually

---

## Project Structure

```
cv_maker/
├── app/
│   ├── main.py
│   ├── models.py
│   ├── database.py
│   ├── routes/
│   │   ├── applications.py
│   │   ├── cv_builder.py
│   │   ├── cover_letters.py
│   │   └── settings.py
│   ├── services/
│   │   ├── latex_service.py
│   │   └── claude_service.py
│   ├── templates/
│   │   ├── base.html
│   │   ├── dashboard.html
│   │   ├── applications/
│   │   ├── cv_builder/
│   │   └── cover_letters/
│   ├── static/
│   └── cv_templates/
│       ├── cv_one_page.tex.j2
│       └── cv_two_page.tex.j2
├── data/
│   ├── cv_maker.db
│   ├── uploads/
│   └── generated/
├── .env                  # CLAUDE_API_KEY (not committed)
└── requirements.txt
```

---

## Seed Data

On first run, the app seeds the database from the existing CVs:
- 6 projects from `CV_2pag_original.tex` (RISC-V, UART, Jeopardy, Flow Manager, Solar Tracker, Fashion MNIST)
- 2 experience entries (Kanal D, Metaminds) + 2 extracurricular entries
- Skills grouped by category
- 1 base CV variant for each template (1-page, 2-page)

---

## Non-Goals (out of scope for v1)

- Multi-user support
- Cloud hosting / sync
- Automatic email fetching (manual file attachment only)
- Calendar integration
- Mobile app
