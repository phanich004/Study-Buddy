from fastapi import FastAPI, File, UploadFile, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import os
import shutil
from pathlib import Path
from typing import List, Optional
import uuid
from datetime import datetime
import PyPDF2
import docx
from PIL import Image
import pytesseract

from database import get_db, SessionLocal, create_tables
from models import Note, Question
from schemas import NoteResponse, QuestionResponse, ExplanationRequest

app = FastAPI(title="Study Buddy API", description="AI-powered note assistant API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create upload directory
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

# Create database tables on startup
@app.on_event("startup")
async def startup_event():
    create_tables()

@app.get("/")
async def root():
    return {"message": "Study Buddy API is running!", "status": "ready"}

async def extract_text_from_file(file_path: Path) -> str:
    """Extract text from various file formats"""
    file_extension = file_path.suffix.lower()
    
    try:
        if file_extension == '.pdf':
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
            return text.strip()
            
        elif file_extension in ['.docx', '.doc']:
            doc = docx.Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text.strip()
            
        elif file_extension in ['.png', '.jpg', '.jpeg']:
            try:
                image = Image.open(file_path)
                text = pytesseract.image_to_string(image)
                return text.strip()
            except:
                return "OCR processing failed. Please install Tesseract OCR."
                
        elif file_extension in ['.txt', '.md']:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read().strip()
        else:
            return f"Unsupported file format: {file_extension}"
            
    except Exception as e:
        return f"Error extracting text: {str(e)}"

@app.post("/upload", response_model=NoteResponse)
async def upload_file(
    file: UploadFile = File(...),
    db: SessionLocal = Depends(get_db)
):
    """Upload and process a note file"""
    try:
        # Validate file type
        allowed_extensions = {'.pdf', '.docx', '.doc', '.png', '.jpg', '.jpeg', '.txt', '.md'}
        file_extension = Path(file.filename).suffix.lower()
        
        if file_extension not in allowed_extensions:
            raise HTTPException(
                status_code=400, 
                detail=f"Unsupported file type: {file_extension}"
            )
        
        # Generate unique filename
        file_id = str(uuid.uuid4())
        file_path = UPLOAD_DIR / f"{file_id}{file_extension}"
        
        # Save uploaded file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Extract text from file
        extracted_text = await extract_text_from_file(file_path)
        
        if not extracted_text.strip():
            raise HTTPException(status_code=400, detail="No text could be extracted from the file")
        
        # Save to database
        note = Note(
            id=file_id,
            filename=file.filename,
            file_path=str(file_path),
            extracted_text=extracted_text,
            created_at=datetime.utcnow()
        )
        
        db.add(note)
        db.commit()
        db.refresh(note)
        
        return NoteResponse(
            id=note.id,
            filename=note.filename,
            extracted_text=note.extracted_text,
            created_at=note.created_at,
            message="File uploaded and processed successfully"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")

@app.post("/explain", response_model=dict)
async def explain_notes(
    request: ExplanationRequest,
    db: SessionLocal = Depends(get_db)
):
    """Generate explanation for uploaded notes (simplified version)"""
    try:
        # Get note from database
        note = db.query(Note).filter(Note.id == request.note_id).first()
        if not note:
            raise HTTPException(status_code=404, detail="Note not found")
        
        # Simple explanation (placeholder for now)
        text = note.extracted_text
        if len(text) > 500:
            text = text[:500] + "..."
            
        explanation = f"""Here's a simplified explanation of your notes:

The main content discusses: {text}

Key points to remember:
• This content contains important educational information
• You can review the material to better understand the concepts
• Consider the context and main ideas presented

Note: This is a basic explanation. Train your custom AI model for better, personalized explanations!
"""
        
        return {
            "note_id": request.note_id,
            "explanation": explanation,
            "focus_area": request.focus_area
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating explanation: {str(e)}")

@app.post("/generate-questions", response_model=List[QuestionResponse])
async def generate_questions(
    request: ExplanationRequest,
    db: SessionLocal = Depends(get_db)
):
    """Generate study questions from uploaded notes (simplified version)"""
    try:
        # Get note from database
        note = db.query(Note).filter(Note.id == request.note_id).first()
        if not note:
            raise HTTPException(status_code=404, detail="Note not found")
        
        # Generate simple questions based on content
        text = note.extracted_text
        filename = note.filename
        
        sample_questions = [
            {
                "id": str(uuid.uuid4()),
                "question_text": f"What are the main topics covered in {filename}?",
                "correct_answer": "Review the uploaded content to identify the key concepts and main ideas.",
                "difficulty": request.difficulty or "medium",
                "question_type": "short_answer"
            },
            {
                "id": str(uuid.uuid4()),
                "question_text": f"Summarize the key points from your {filename} notes.",
                "correct_answer": "Create a summary highlighting the most important information from the content.",
                "difficulty": request.difficulty or "medium", 
                "question_type": "short_answer"
            },
            {
                "id": str(uuid.uuid4()),
                "question_text": f"True or False: The uploaded notes contain educational content.",
                "correct_answer": "True - The notes contain educational material for study purposes.",
                "difficulty": "easy",
                "question_type": "true_false"
            }
        ]
        
        # Save questions to database and return
        saved_questions = []
        num_questions = min(request.num_questions or 3, len(sample_questions))
        
        for i in range(num_questions):
            q_data = sample_questions[i]
            question = Question(
                id=q_data["id"],
                note_id=request.note_id,
                question_text=q_data["question_text"],
                correct_answer=q_data["correct_answer"],
                difficulty=q_data["difficulty"],
                question_type=q_data["question_type"],
                created_at=datetime.utcnow()
            )
            db.add(question)
            saved_questions.append(question)
        
        db.commit()
        
        return [
            QuestionResponse(
                id=q.id,
                question_text=q.question_text,
                correct_answer=q.correct_answer,
                difficulty=q.difficulty,
                question_type=q.question_type
            )
            for q in saved_questions
        ]
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating questions: {str(e)}")

@app.get("/notes", response_model=List[NoteResponse])
async def get_notes(db: SessionLocal = Depends(get_db)):
    """Get all uploaded notes"""
    notes = db.query(Note).order_by(Note.created_at.desc()).all()
    return [
        NoteResponse(
            id=note.id,
            filename=note.filename,
            extracted_text=note.extracted_text[:500] + "..." if len(note.extracted_text) > 500 else note.extracted_text,
            created_at=note.created_at
        )
        for note in notes
    ]

@app.get("/notes/{note_id}", response_model=NoteResponse)
async def get_note(note_id: str, db: SessionLocal = Depends(get_db)):
    """Get a specific note by ID"""
    note = db.query(Note).filter(Note.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    
    return NoteResponse(
        id=note.id,
        filename=note.filename,
        extracted_text=note.extracted_text,
        created_at=note.created_at
    )

@app.get("/notes/{note_id}/questions", response_model=List[QuestionResponse])
async def get_note_questions(note_id: str, db: SessionLocal = Depends(get_db)):
    """Get all questions for a specific note"""
    questions = db.query(Question).filter(Question.note_id == note_id).all()
    return [
        QuestionResponse(
            id=q.id,
            question_text=q.question_text,
            correct_answer=q.correct_answer,
            difficulty=q.difficulty,
            question_type=q.question_type
        )
        for q in questions
    ]

@app.delete("/notes/{note_id}")
async def delete_note(note_id: str, db: SessionLocal = Depends(get_db)):
    """Delete a note and its associated questions"""
    note = db.query(Note).filter(Note.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    
    # Delete associated questions
    db.query(Question).filter(Question.note_id == note_id).delete()
    
    # Delete the note
    db.delete(note)
    
    # Delete the file
    if os.path.exists(note.file_path):
        os.remove(note.file_path)
    
    db.commit()
    return {"message": "Note deleted successfully"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 