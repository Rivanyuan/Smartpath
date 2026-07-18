from sqlalchemy import Column, Integer, String, Text, Boolean, ForeignKey, Float, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from backend.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, default="student", nullable=False)  # "student" or "teacher"
    created_at = Column(DateTime, default=datetime.utcnow)

    progress = relationship("UserProgress", back_populates="user")
    understandings = relationship("StudentUnderstanding", back_populates="user")
    quiz_attempts = relationship("QuizAttempt", back_populates="user")

class Material(Base):
    __tablename__ = "materials"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(String, nullable=True)
    order = Column(Integer, unique=True, nullable=False)

    sub_chapters = relationship("SubChapter", back_populates="material", cascade="all, delete-orphan")
    progress = relationship("UserProgress", back_populates="material", cascade="all, delete-orphan")
    quiz_attempts = relationship("QuizAttempt", back_populates="material", cascade="all, delete-orphan")

class SubChapter(Base):
    __tablename__ = "sub_chapters"

    id = Column(Integer, primary_key=True, index=True)
    material_id = Column(Integer, ForeignKey("materials.id"), nullable=False)
    title = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    order = Column(Integer, nullable=False)

    material = relationship("Material", back_populates="sub_chapters")
    questions = relationship("Question", back_populates="sub_chapter", cascade="all, delete-orphan")
    understandings = relationship("StudentUnderstanding", back_populates="sub_chapter", cascade="all, delete-orphan")

class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    sub_chapter_id = Column(Integer, ForeignKey("sub_chapters.id"), nullable=False)
    question_text = Column(Text, nullable=False)
    option_a = Column(String, nullable=False)
    option_b = Column(String, nullable=False)
    option_c = Column(String, nullable=False)
    option_d = Column(String, nullable=False)
    correct_option = Column(String(1), nullable=False)  # "A", "B", "C", "D"
    difficulty = Column(Integer, nullable=False)       # 1 = Easy, 2 = Medium, 3 = Hard
    weight = Column(Float, nullable=False)             # e.g., Easy = 1.0, Medium = 2.0, Hard = 3.0

    sub_chapter = relationship("SubChapter", back_populates="questions")

class UserProgress(Base):
    __tablename__ = "user_progress"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    material_id = Column(Integer, ForeignKey("materials.id"), nullable=False)
    status = Column(String, default="locked")  # "locked", "unlocked", "completed"
    score = Column(Float, nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="progress")
    material = relationship("Material", back_populates="progress")

class StudentUnderstanding(Base):
    __tablename__ = "student_understandings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    sub_chapter_id = Column(Integer, ForeignKey("sub_chapters.id"), nullable=False)
    status = Column(String, default="understood")  # "understood", "not_understood"
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="understandings")
    sub_chapter = relationship("SubChapter", back_populates="understandings")

class QuizAttempt(Base):
    __tablename__ = "quiz_attempts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    material_id = Column(Integer, ForeignKey("materials.id"), nullable=False)
    score = Column(Float, nullable=False)
    is_passed = Column(Boolean, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="quiz_attempts")
    material = relationship("Material", back_populates="quiz_attempts")
    answers = relationship("QuizAnswer", back_populates="attempt", cascade="all, delete-orphan")

class QuizAnswer(Base):
    __tablename__ = "quiz_answers"

    id = Column(Integer, primary_key=True, index=True)
    attempt_id = Column(Integer, ForeignKey("quiz_attempts.id"), nullable=False)
    sub_chapter_id = Column(Integer, ForeignKey("sub_chapters.id"), nullable=False)
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False)
    selected_option = Column(String(1), nullable=False)
    is_correct = Column(Boolean, nullable=False)

    attempt = relationship("QuizAttempt", back_populates="answers")
    question = relationship("Question")
    sub_chapter = relationship("SubChapter")
