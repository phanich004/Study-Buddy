from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class NoteResponse(BaseModel):
    id: str
    filename: str
    extracted_text: str
    created_at: datetime
    message: Optional[str] = None
    
    class Config:
        from_attributes = True

class QuestionResponse(BaseModel):
    id: str
    question_text: str
    correct_answer: str
    difficulty: str
    question_type: str
    
    class Config:
        from_attributes = True

class ExplanationRequest(BaseModel):
    note_id: str
    focus_area: Optional[str] = None
    num_questions: Optional[int] = 5
    difficulty: Optional[str] = "medium"

class ExplanationResponse(BaseModel):
    note_id: str
    explanation: str
    focus_area: Optional[str] = None

class QuestionGenerationRequest(BaseModel):
    note_id: str
    num_questions: int = 5
    difficulty: str = "medium"  # easy, medium, hard
    question_types: Optional[List[str]] = ["multiple_choice", "short_answer"] 