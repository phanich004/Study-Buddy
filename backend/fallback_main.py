from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import os
import shutil
import uuid
from datetime import datetime
from pathlib import Path
import PyPDF2
import docx
from PIL import Image
import pytesseract
import re
import random

app = FastAPI(title="Study Buddy API (Fallback Mode)", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create uploads directory
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

class FileProcessor:
    @staticmethod
    def extract_text(file_path: str, filename: str) -> str:
        """Extract text from various file formats"""
        file_extension = Path(filename).suffix.lower()
        
        try:
            if file_extension == '.pdf':
                return FileProcessor._extract_from_pdf(file_path)
            elif file_extension == '.docx':
                return FileProcessor._extract_from_docx(file_path)
            elif file_extension in ['.png', '.jpg', '.jpeg']:
                return FileProcessor._extract_from_image(file_path)
            elif file_extension in ['.txt', '.md']:
                return FileProcessor._extract_from_text(file_path)
            else:
                raise ValueError(f"Unsupported file format: {file_extension}")
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Error processing file: {str(e)}")
    
    @staticmethod
    def _extract_from_pdf(file_path: str) -> str:
        with open(file_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
        return text.strip()
    
    @staticmethod
    def _extract_from_docx(file_path: str) -> str:
        doc = docx.Document(file_path)
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        return text.strip()
    
    @staticmethod
    def _extract_from_image(file_path: str) -> str:
        image = Image.open(file_path)
        text = pytesseract.image_to_string(image)
        return text.strip()
    
    @staticmethod
    def _extract_from_text(file_path: str) -> str:
        with open(file_path, 'r', encoding='utf-8') as file:
            return file.read().strip()

class FallbackAIService:
    @staticmethod
    def explain_text(text: str) -> str:
        """Generate simple explanation using text analysis"""
        try:
            # Basic text analysis
            words = text.split()
            sentences = text.split('.')
            word_count = len(words)
            sentence_count = len([s for s in sentences if s.strip()])
            
            # Find key terms (longer words that appear multiple times)
            word_freq = {}
            for word in words:
                clean_word = re.sub(r'[^\w]', '', word.lower())
                if len(clean_word) > 4:  # Focus on longer words
                    word_freq[clean_word] = word_freq.get(clean_word, 0) + 1
            
            # Get most frequent meaningful words
            key_terms = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:5]
            key_words = [term[0].title() for term, freq in key_terms if freq > 1]
            
            # Generate explanation
            explanation = f"""📚 **Study Buddy Analysis** (Fallback Mode)

**Document Overview:**
- **Length:** {word_count} words across {sentence_count} sentences
- **Key Topics:** {', '.join(key_words[:3]) if key_words else 'General content'}

**Main Content Analysis:**
This document appears to focus on {key_words[0].lower() if key_words else 'various topics'}. The text contains information that covers several important concepts and ideas.

**Key Areas to Study:**
"""
            
            # Add key terms as study points
            for i, word in enumerate(key_words[:3], 1):
                explanation += f"\n{i}. **{word}** - This appears to be a central concept in your material"
            
            # Add study tips
            explanation += f"""

**Study Tips:**
- Focus on the main concepts highlighted above
- Review the key terms and their relationships  
- Consider creating flashcards for important vocabulary
- Break down complex ideas into smaller parts

**Note:** This is a simplified analysis. For AI-powered insights, please add credits to your OpenAI account and use the full AI mode."""

            return explanation
            
        except Exception as e:
            return f"Error analyzing text: {str(e)}"
    
    @staticmethod
    def generate_questions(text: str, count: int = 5) -> list:
        """Generate simple questions using text analysis"""
        try:
            # Basic text processing
            sentences = [s.strip() for s in text.split('.') if len(s.strip()) > 10]
            words = text.split()
            
            # Find key terms
            word_freq = {}
            for word in words:
                clean_word = re.sub(r'[^\w]', '', word.lower())
                if len(clean_word) > 3:
                    word_freq[clean_word] = word_freq.get(clean_word, 0) + 1
            
            key_terms = [term for term, freq in sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:10] if freq > 1]
            
            questions = []
            question_types = ["multiple_choice", "short_answer", "true_false"]
            
            # Generate different types of questions
            for i in range(min(count, 5)):
                q_type = question_types[i % len(question_types)]
                
                if q_type == "multiple_choice" and key_terms:
                    term = key_terms[i % len(key_terms)].title()
                    questions.append({
                        "id": str(uuid.uuid4()),
                        "question_text": f"What is the significance of '{term}' in this material?",
                        "question_type": "multiple_choice",
                        "difficulty": "medium"
                    })
                elif q_type == "short_answer" and sentences:
                    sentence = sentences[i % len(sentences)][:100] + "..."
                    questions.append({
                        "id": str(uuid.uuid4()),
                        "question_text": f"Explain the concept mentioned in: '{sentence}'",
                        "question_type": "short_answer", 
                        "difficulty": "medium"
                    })
                elif q_type == "true_false":
                    questions.append({
                        "id": str(uuid.uuid4()),
                        "question_text": f"True or False: This document contains information about {key_terms[0] if key_terms else 'important concepts'}?",
                        "question_type": "true_false",
                        "difficulty": "easy"
                    })
            
            # Add a note about fallback mode
            if not questions:
                questions.append({
                    "id": str(uuid.uuid4()),
                    "question_text": "What are the main topics covered in this study material?",
                    "question_type": "short_answer",
                    "difficulty": "medium"
                })
            
            return questions
            
        except Exception as e:
            return [{
                "id": str(uuid.uuid4()),
                "question_text": f"Error generating questions: {str(e)}",
                "question_type": "short_answer",
                "difficulty": "medium"
            }]

# In-memory storage for demo
notes_storage = {}

@app.get("/")
async def root():
    return {"message": "Study Buddy API is running in Fallback Mode!", "status": "ready", "mode": "fallback"}

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """Upload and process a file"""
    try:
        # Generate unique filename
        file_id = str(uuid.uuid4())
        file_path = UPLOAD_DIR / f"{file_id}_{file.filename}"
        
        # Save file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Extract text
        extracted_text = FileProcessor.extract_text(str(file_path), file.filename)
        
        # Store note
        note = {
            "id": file_id,
            "filename": file.filename,
            "file_path": str(file_path),
            "extracted_text": extracted_text,
            "created_at": datetime.now().isoformat()
        }
        notes_storage[file_id] = note
        
        return {
            "id": file_id,
            "filename": file.filename,
            "extracted_text": extracted_text[:500] + "..." if len(extracted_text) > 500 else extracted_text,
            "message": "File uploaded and processed successfully"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/explain")
async def explain_text(request: dict):
    """Generate explanation for text"""
    try:
        print(f"Explain request received: {request}")  # Debug log
        
        # Handle both direct text and note_id requests
        text = request.get("text", "")
        note_id = request.get("note_id", "")
        
        if not text and note_id:
            # Get text from stored note
            if note_id in notes_storage:
                text = notes_storage[note_id]["extracted_text"]
                print(f"Retrieved text from note {note_id}: {len(text)} characters")
            else:
                print(f"Error: Note {note_id} not found")
                raise HTTPException(status_code=404, detail="Note not found")
        
        if not text:
            print("Error: No text provided in request")
            raise HTTPException(status_code=400, detail="No text provided")
        
        print(f"Generating fallback explanation for text: {len(text)} characters")
        explanation = FallbackAIService.explain_text(text)
        print("Fallback explanation generated successfully")
        return {"explanation": explanation}
    except HTTPException:
        raise
    except Exception as e:
        print(f"Unexpected error in explain_text: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to generate explanation: {str(e)}")

@app.post("/generate-questions")
async def generate_questions(request: dict):
    """Generate study questions"""
    try:
        print(f"Questions request received: {request}")  # Debug log
        
        # Handle both direct text and note_id requests
        text = request.get("text", "")
        note_id = request.get("note_id", "")
        count = request.get("count", 5)
        
        if not text and note_id:
            # Get text from stored note
            if note_id in notes_storage:
                text = notes_storage[note_id]["extracted_text"]
                print(f"Retrieved text from note {note_id}: {len(text)} characters")
            else:
                print(f"Error: Note {note_id} not found")
                raise HTTPException(status_code=404, detail="Note not found")
        
        if not text:
            print("Error: No text provided in request")
            raise HTTPException(status_code=400, detail="No text provided")
        
        print(f"Generating {count} fallback questions for text: {len(text)} characters")
        questions = FallbackAIService.generate_questions(text, count)
        print("Fallback questions generated successfully")
        return {"questions": questions}
    except HTTPException:
        raise
    except Exception as e:
        print(f"Unexpected error in generate_questions: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to generate questions: {str(e)}")

@app.get("/notes")
async def get_notes():
    """Get all notes"""
    return {"notes": list(notes_storage.values())}

@app.get("/notes/{note_id}")
async def get_note(note_id: str):
    """Get specific note"""
    if note_id not in notes_storage:
        raise HTTPException(status_code=404, detail="Note not found")
    return notes_storage[note_id]

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting Study Buddy in Fallback Mode (No OpenAI API required)...")
    uvicorn.run(app, host="0.0.0.0", port=8000) 