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
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = FastAPI(title="Study Buddy API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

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

class OpenAIService:
    @staticmethod
    def explain_text(text: str) -> str:
        """Generate explanation using OpenAI"""
        try:
            print(f"Calling OpenAI API for explanation...")
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful tutor. Explain the given text in a clear, educational way that helps students understand the key concepts and main points."},
                    {"role": "user", "content": f"Please explain this text: {text[:3000]}"}  # Limit input length
                ]
            )
            print(f"OpenAI API call successful")
            return response.choices[0].message.content
        except Exception as e:
            print(f"OpenAI API error: {str(e)}")
            # Check if it's an API key issue
            if "API key" in str(e) or "authentication" in str(e).lower():
                raise HTTPException(status_code=500, detail="OpenAI API key issue. Please check configuration.")
            raise HTTPException(status_code=500, detail=f"OpenAI API error: {str(e)}")
    
    @staticmethod
    def generate_questions(text: str, count: int = 5) -> list:
        """Generate study questions using OpenAI"""
        try:
            print(f"Calling OpenAI API for questions...")
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful tutor. Generate study questions based on the given text. Include a mix of multiple choice, short answer, and true/false questions."},
                    {"role": "user", "content": f"Generate {count} study questions based on this text: {text[:3000]}"}
                ]
            )
            
            print(f"OpenAI API call successful for questions")
            # Parse the response and format as list
            questions_text = response.choices[0].message.content
            questions = []
            
            # Split by question numbers or newlines
            for i, line in enumerate(questions_text.split('\n')):
                if line.strip() and (line.startswith(str(i+1)) or line.startswith('Q') or line.startswith('-')):
                    questions.append({
                        "id": str(uuid.uuid4()),
                        "question_text": line.strip(),
                        "question_type": "mixed",
                        "difficulty": "medium"
                    })
            
            # If parsing fails, create simple questions
            if not questions:
                questions = [{
                    "id": str(uuid.uuid4()),
                    "question_text": questions_text,
                    "question_type": "short_answer",
                    "difficulty": "medium"
                }]
            
            return questions[:count]
            
        except Exception as e:
            print(f"OpenAI API error in questions: {str(e)}")
            # Check if it's an API key issue
            if "API key" in str(e) or "authentication" in str(e).lower():
                raise HTTPException(status_code=500, detail="OpenAI API key issue. Please check configuration.")
            raise HTTPException(status_code=500, detail=f"OpenAI API error: {str(e)}")

# In-memory storage for demo
notes_storage = {}

@app.get("/")
async def root():
    return {"message": "Study Buddy API is running!", "status": "ready"}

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
        
        print(f"Generating explanation for text: {text[:100]}...")  # Debug log
        explanation = OpenAIService.explain_text(text)
        print("Explanation generated successfully")  # Debug log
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
        
        print(f"Generating {count} questions for text: {text[:100]}...")  # Debug log
        questions = OpenAIService.generate_questions(text, count)
        print("Questions generated successfully")  # Debug log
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
    print("🚀 Starting Study Buddy with OpenAI integration...")
    uvicorn.run(app, host="0.0.0.0", port=8000) 