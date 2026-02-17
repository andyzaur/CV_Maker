"""Seed the database with base CV data (projects, experiences, settings, CV variants)."""

from dotenv import load_dotenv

load_dotenv()

from app.database import Base, engine, SessionLocal
import app.models  # noqa: F401
from app.models import Project, Experience, Settings, CVVariant


DEFAULT_SUMMARY = (
    "Systems Engineering student at Politehnica University of Bucharest with a strong "
    "foundation in automation, embedded systems, and data analytics. Hands-on across "
    "digital design (Verilog/Vivado), Embedded C/C++, and Python tooling for automation. "
    "Focused on turning ambiguous requirements into reproducible analyses and lightweight "
    "tools that improve performance."
)

DEFAULT_SKILLS = {
    "Programming": ["C", "C++", "Embedded C", "Python", "JavaScript", "Verilog"],
    "Data/Tools": ["MATLAB", "Simulink", "Xilinx Vivado", "CODESYS", "Selenium", "Git"],
    "Soft Skills": ["Systems thinking", "Problem solving", "Analytical rigour", "Clear communication", "Collaboration"],
    "Languages": ["Romanian (Native)", "English (Fluent)", "German (C1 L/S/W, B2 R)", "French (Beginner)"],
}

PROJECTS = [
    {"name": "RISC-V Pipeline Processor", "description": "Implemented a 5-stage pipeline CPU (IF, ID, EX, MEM, WB) with hazard detection and forwarding; designed ALU and control path.", "tech": "Verilog, Vivado", "github_url": "https://github.com/andyzaur/RISC-V-Pipeline-Processor", "is_highlight": True, "sort_order": 1},
    {"name": "UART Serial Communication", "description": "Designed UART TX/RX modules between two FPGA boards with FSM-based control, baud-rate generation, framing and error handling.", "tech": "Verilog, Vivado", "github_url": None, "is_highlight": True, "sort_order": 2},
    {"name": "Jeopardy Game — Unreal Engine 5", "description": "Playable Jeopardy-style game using UE5 Blueprints and OOP abstractions: question banks, scoring, timers.", "tech": "OOP", "github_url": "https://github.com/andyzaur/Jeopardy-Game-C-", "is_highlight": False, "sort_order": 3},
    {"name": "Flow Manager — C++", "description": "Productivity application with class hierarchies, polymorphism, templates and exception safety.", "tech": "Advanced OOP", "github_url": "https://github.com/andyzaur/OOP-2023-Project", "is_highlight": False, "sort_order": 4},
    {"name": "Solar Panel Sun-Tracking", "description": "Prototype tracker using LDR sensors and servo motors to follow peak light.", "tech": "Arduino, C++", "github_url": "https://github.com/andyzaur/Solar-panel-with-automatic-sunlight-tracking", "is_highlight": False, "sort_order": 5},
    {"name": "Fashion MNIST Data Analysis", "description": "End-to-end ML pipeline with preprocessing, PCA, SVM tuning (~89% accuracy).", "tech": "Python", "github_url": "https://github.com/andyzaur/Fashion-MNIST-Data-Analysis", "is_highlight": False, "sort_order": 6},
]

EXPERIENCES = [
    {"role": "Data Analyst — Digital Sales", "company": "Kanal D Romania", "company_url": None, "start_date": "Apr 2025", "end_date": "Present", "location": "Bucharest", "default_bullets": ["Analyse and optimise digital ad campaigns using Python-based tooling for pacing, delivery and revenue.", "Build internal automation tools (Python) for reporting, QA and data collection, reducing manual effort.", "Collaborate with Sales to forecast, monitor inventory utilisation, and deliver actionable insights."], "section": "experience", "sort_order": 1},
    {"role": "DevOps Engineer Apprenticeship", "company": "Metaminds", "company_url": None, "start_date": "Jun 2025", "end_date": "Sep 2025", "location": "Bucharest", "default_bullets": ["Contributed to a cloud-native platform for medical institutions with appointment booking and AI-assisted matching.", "Authored Docker multi-stage images and Kubernetes deployment manifests (dev/staging); supported rollouts and basic runbooks.", "Worked with interns across backend/frontend/data to deliver iterative releases using sprints and code reviews."], "section": "experience", "sort_order": 2},
    {"role": "IT Technician", "company": "Crucial Systems & Services", "company_url": None, "start_date": "Aug 2024", "end_date": "Sep 2024", "location": "Râmnicu Sărat & Mangalia", "default_bullets": ["Supported an EU-funded education modernisation project by deploying and configuring smart classroom equipment.", "Installed learning software and provided on-site technical support and staff training."], "section": "extracurricular", "sort_order": 3},
    {"role": "Hackathon participant", "company": "ZebraHack", "company_url": None, "start_date": "Jan 2023", "end_date": None, "location": None, "default_bullets": ["Built a 4-page website in 6 hours with a 4-person team (HTML, CSS, JavaScript); practiced rapid prototyping."], "section": "extracurricular", "sort_order": 4},
]

SETTINGS = [
    {"key": "ghosting_threshold_days", "value": "14"},
    {"key": "latex_compiler", "value": "tectonic"},
]


def seed(session):
    """Insert seed data into the given session. Skips if already seeded."""
    if session.query(Project).count() > 0:
        print("Database already seeded — skipping.")
        return

    projects = []
    for p in PROJECTS:
        proj = Project(**p)
        session.add(proj)
        projects.append(proj)
    session.flush()

    all_project_ids = [p.id for p in projects]

    for e in EXPERIENCES:
        session.add(Experience(**e))

    for s in SETTINGS:
        session.add(Settings(**s))

    base_one_page = CVVariant(name="Base (1-page)", base_template="one_page", summary=DEFAULT_SUMMARY, included_project_ids=all_project_ids, skills_overrides=DEFAULT_SKILLS)
    base_two_page = CVVariant(name="Base (2-page)", base_template="two_page", summary=DEFAULT_SUMMARY, included_project_ids=all_project_ids, skills_overrides=DEFAULT_SKILLS)
    session.add(base_one_page)
    session.add(base_two_page)

    session.commit()
    print(f"Seeded: {len(PROJECTS)} projects, {len(EXPERIENCES)} experiences, {len(SETTINGS)} settings, 2 CV variants.")


def main():
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()
    try:
        seed(session)
    finally:
        session.close()


if __name__ == "__main__":
    main()
