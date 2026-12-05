"""SQLAlchemy ORM models — the persistent tables behind user accounts."""
from datetime import datetime

from sqlalchemy import Column, Date, DateTime, Float, ForeignKey, Integer, String, Text, Boolean, UniqueConstraint
from sqlalchemy.orm import relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    target_role = Column(String(120), nullable=True)
    target_location = Column(String(120), nullable=True)
    reset_token = Column(String(64), nullable=True, index=True)
    reset_token_expires = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    resumes = relationship("ResumeProfile", back_populates="owner", cascade="all, delete-orphan")
    roadmaps = relationship("SavedRoadmap", back_populates="owner", cascade="all, delete-orphan")
    applications = relationship("ApplicationLog", back_populates="owner", cascade="all, delete-orphan")
    interview_preps = relationship("InterviewPrep", back_populates="owner", cascade="all, delete-orphan")


class ResumeProfile(Base):
    __tablename__ = "resume_profiles"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    filename = Column(String(255), nullable=False)
    raw_text = Column(Text, nullable=False)
    extracted_skills = Column(Text, nullable=True)  # comma-separated
    uploaded_at = Column(DateTime, default=datetime.utcnow)

    owner = relationship("User", back_populates="resumes")


class SavedRoadmap(Base):
    __tablename__ = "saved_roadmaps"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    target_role = Column(String(120), nullable=False)
    content_json = Column(Text, nullable=False)
    source = Column(String(20), default="template")  # "template" | "openai"
    created_at = Column(DateTime, default=datetime.utcnow)

    owner = relationship("User", back_populates="roadmaps")


class ApplicationLog(Base):
    __tablename__ = "application_log"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    job_title = Column(String(200), nullable=False)
    company = Column(String(200), nullable=False)
    location = Column(String(200), nullable=True)
    match_score = Column(Float, nullable=False)
    status = Column(String(30), default="queued")  # queued | drafted | applied | skipped | interviewing | rejected | offered
    cover_letter = Column(Text, nullable=True)
    apply_url = Column(String(500), nullable=True)
    applied_date = Column(DateTime, nullable=True)
    interview_date = Column(DateTime, nullable=True)
    salary_offered = Column(String(100), nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    owner = relationship("User", back_populates="applications")


class JobPosting(Base):
    """A real job posting seen on a live job board, recorded so hiring trends are built from
    real data that keeps growing, even after the board removes the listing."""

    __tablename__ = "job_postings"
    __table_args__ = (UniqueConstraint("source_name", "external_id", name="uq_job_posting_source_ext"),)

    id = Column(Integer, primary_key=True, index=True)
    source_name = Column(String(40), nullable=False, index=True)  # Remotive | RemoteOK | Arbeitnow | Jobicy | Adzuna
    external_id = Column(String(160), nullable=False)
    title = Column(String(300), nullable=False)
    company = Column(String(200), nullable=True)
    location = Column(String(200), nullable=True)
    remote = Column(Boolean, default=False)
    apply_url = Column(String(600), nullable=True)
    search_text = Column(Text, nullable=True)  # lowercase title + tags + start of description, for role matching
    posted_on = Column(Date, nullable=True)  # the date the board says it was posted
    listed_on = Column(Date, nullable=False, index=True)  # posted_on, or the day we first saw it
    first_seen = Column(DateTime, default=datetime.utcnow)


class InterviewPrep(Base):
    __tablename__ = "interview_preps"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    job_title = Column(String(200), nullable=False)
    company = Column(String(200), nullable=False)
    interview_date = Column(DateTime, nullable=True)
    interview_type = Column(String(50))  # "phone" | "video" | "onsite" | "panel"
    notes = Column(Text, nullable=True)
    prep_status = Column(String(30), default="not_started")  # not_started | in_progress | completed
    created_at = Column(DateTime, default=datetime.utcnow)

    owner = relationship("User", back_populates="interview_preps")
