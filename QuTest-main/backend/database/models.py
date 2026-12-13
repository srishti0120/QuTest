"""
database/models.py
SQLAlchemy ORM models.
"""

from __future__ import annotations
from sqlalchemy import Column, Integer, String, ForeignKey, Text, Float, Boolean
from sqlalchemy.orm import relationship
from .db import Base


class User(Base):
    __tablename__ = "users"

    id            = Column(Integer, primary_key=True, index=True)
    username      = Column(String(80), unique=True, nullable=False, index=True)
    password_hash = Column(String(128), nullable=False)

    submissions   = relationship("Submission", back_populates="user")


class Exam(Base):
    __tablename__ = "exams"

    id        = Column(Integer, primary_key=True, index=True)
    title     = Column(String(200), nullable=False)
    duration  = Column(Integer, default=60)          # minutes

    questions   = relationship("Question",   back_populates="exam")
    submissions = relationship("Submission", back_populates="exam")


class Question(Base):
    __tablename__ = "questions"

    id                 = Column(Integer, primary_key=True, index=True)
    exam_id            = Column(Integer, ForeignKey("exams.id"), nullable=False)
    encrypted_question = Column(Text, nullable=False)   # JSON-encoded encrypt() payload

    exam = relationship("Exam", back_populates="questions")


class Submission(Base):
    __tablename__ = "submissions"

    id                = Column(Integer, primary_key=True, index=True)
    user_id           = Column(Integer, ForeignKey("users.id"),  nullable=False)
    exam_id           = Column(Integer, ForeignKey("exams.id"),  nullable=False)
    encrypted_answers = Column(Text,    nullable=False)
    qber              = Column(Float,   default=0.0)
    compromised       = Column(Boolean, default=False)

    user = relationship("User", back_populates="submissions")
    exam = relationship("Exam", back_populates="submissions")
