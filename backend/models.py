from sqlalchemy import Column, String, Text, DateTime, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class Note(Base):
    __tablename__ = "notes"
    
    id = Column(String, primary_key=True, index=True)
    filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    extracted_text = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationship to questions
    questions = relationship("Question", back_populates="note", cascade="all, delete-orphan")

class Question(Base):
    __tablename__ = "questions"
    
    id = Column(String, primary_key=True, index=True)
    note_id = Column(String, ForeignKey("notes.id"), nullable=False)
    question_text = Column(Text, nullable=False)
    correct_answer = Column(Text, nullable=False)
    difficulty = Column(String, default="medium")  # easy, medium, hard
    question_type = Column(String, default="multiple_choice")  # multiple_choice, short_answer, essay
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationship to note
    note = relationship("Note", back_populates="questions") 