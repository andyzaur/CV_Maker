import enum
from datetime import datetime, date, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Boolean,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    JSON,
)
from sqlalchemy.orm import relationship

from app.database import Base


class ApplicationStatus(str, enum.Enum):
    DRAFT = "draft"
    APPLIED = "applied"
    REPLIED = "replied"
    INTERVIEWING = "interviewing"
    OFFER = "offer"
    REJECTED = "rejected"
    GHOSTED = "ghosted"


class Application(Base):
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True)
    company = Column(String, nullable=False)
    role = Column(String, nullable=False)
    job_url = Column(String)
    job_description = Column(Text)
    status = Column(Enum(ApplicationStatus), default=ApplicationStatus.DRAFT)
    applied_date = Column(Date)
    last_activity_date = Column(Date)
    match_pct = Column(Integer)
    match_reasoning = Column(Text)
    cv_variant_id = Column(Integer, ForeignKey("cv_variants.id"), nullable=True)
    cover_letter_id = Column(Integer, ForeignKey("cover_letters.id"), nullable=True)
    notes = Column(Text)

    communications = relationship(
        "Communication", back_populates="application", cascade="all, delete-orphan"
    )
    cv_variant = relationship("CVVariant", foreign_keys=[cv_variant_id])
    cover_letter = relationship("CoverLetter", foreign_keys=[cover_letter_id])


class CVVariant(Base):
    __tablename__ = "cv_variants"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    base_template = Column(String, default="one_page")
    summary = Column(Text)
    included_project_ids = Column(JSON)
    experience_overrides = Column(JSON)
    skills_overrides = Column(JSON)
    tex_path = Column(String)
    pdf_path = Column(String)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    description = Column(Text)
    tech = Column(String)
    github_url = Column(String)
    is_highlight = Column(Boolean, default=False)
    sort_order = Column(Integer, default=0)


class Experience(Base):
    __tablename__ = "experiences"

    id = Column(Integer, primary_key=True)
    role = Column(String, nullable=False)
    company = Column(String, nullable=False)
    company_url = Column(String)
    start_date = Column(String)
    end_date = Column(String)
    location = Column(String)
    default_bullets = Column(JSON)
    section = Column(String, default="experience")
    sort_order = Column(Integer, default=0)


class Communication(Base):
    __tablename__ = "communications"

    id = Column(Integer, primary_key=True)
    application_id = Column(Integer, ForeignKey("applications.id"), nullable=False)
    date = Column(Date)
    subject = Column(String)
    file_path = Column(String)
    notes = Column(Text)

    application = relationship("Application", back_populates="communications")


class CoverLetter(Base):
    __tablename__ = "cover_letters"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    content = Column(Text)
    application_id = Column(Integer, ForeignKey("applications.id", use_alter=True), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class Settings(Base):
    __tablename__ = "settings"

    id = Column(Integer, primary_key=True)
    key = Column(String, unique=True, nullable=False)
    value = Column(String)
