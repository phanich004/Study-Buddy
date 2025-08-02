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
import google.generativeai as genai
from dotenv import load_dotenv
import json

# Load environment variables
load_dotenv()

app = FastAPI(title="Study Buddy API with Gemini", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Gemini
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel('gemini-1.5-flash')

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

class GeminiService:
    @staticmethod
    def explain_text(text: str) -> str:
        """Generate explanation using Gemini"""
        try:
            print(f"Calling Gemini API for explanation...")
            
            prompt = f"""You are a helpful tutor. Please provide a clear, educational explanation of the following text that helps students understand the key concepts and main points.

Text to explain:
{text[:4000]}  

Please provide:
1. A summary of the main concepts
2. Key points students should understand  
3. Important terms and their definitions
4. Study tips for this material

Format your response in a clear, structured way that's easy for students to follow."""

            response = model.generate_content(prompt)
            print(f"Gemini API call successful")
            return response.text
            
        except Exception as e:
            print(f"Gemini API error: {str(e)}")
            if "API" in str(e) or "key" in str(e).lower():
                raise HTTPException(status_code=500, detail="Gemini API key issue. Please check configuration.")
            raise HTTPException(status_code=500, detail=f"Gemini API error: {str(e)}")
    
    @staticmethod
    def generate_questions(text: str, count: int = 5) -> list:
        """Generate study questions using Gemini"""
        try:
            print(f"Calling Gemini API for questions...")
            
            prompt = f"""You are a helpful tutor creating study questions. Based on the following text, generate exactly {count} study questions.

Text:
{text[:4000]}

Please create a mix of question types:
- Multiple choice questions
- Short answer questions  
- True/false questions

For each question, provide it in this exact JSON format:
{{
    "id": "unique_id",
    "question_text": "The actual question",
    "question_type": "multiple_choice" or "short_answer" or "true_false",
    "difficulty": "easy" or "medium" or "hard"
}}

Return only a valid JSON array of {count} questions, no other text."""

            response = model.generate_content(prompt)
            print(f"Gemini API call successful for questions")
            
            try:
                # Try to parse JSON response
                questions_text = response.text.strip()
                print(f"Raw Gemini response: {questions_text[:500]}...")  # Debug log
                
                if questions_text.startswith('```json'):
                    questions_text = questions_text.replace('```json', '').replace('```', '').strip()
                elif questions_text.startswith('```'):
                    questions_text = questions_text.replace('```', '').strip()
                
                questions = json.loads(questions_text)
                print(f"Parsed JSON questions: {questions}")  # Debug log
                
                # Ensure it's a list
                if not isinstance(questions, list):
                    print(f"Questions is not a list, type: {type(questions)}")
                    raise json.JSONDecodeError("Response is not a list", "", 0)
                
                # Add unique IDs if missing and ensure proper structure
                valid_questions = []
                for i, q in enumerate(questions):
                    if isinstance(q, dict):
                        if 'id' not in q:
                            q['id'] = str(uuid.uuid4())
                        if 'question_text' not in q:
                            q['question_text'] = f"Question {i+1}"
                        if 'question_type' not in q:
                            q['question_type'] = "short_answer"
                        if 'difficulty' not in q:
                            q['difficulty'] = "medium"
                        valid_questions.append(q)
                
                return valid_questions[:count]
                
            except (json.JSONDecodeError, TypeError) as e:
                print(f"JSON parsing failed: {e}")
                # Fallback: Create questions from the response text
                questions = []
                lines = response.text.split('\n')
                question_count = 0
                
                for line in lines:
                    if question_count >= count:
                        break
                    if line.strip() and ('?' in line or 'what' in line.lower() or 'how' in line.lower() or 'why' in line.lower()):
                        questions.append({
                            "id": str(uuid.uuid4()),
                            "question_text": line.strip(),
                            "question_type": "short_answer",
                            "difficulty": "medium"
                        })
                        question_count += 1
                
                # If still no questions, create default ones
                while len(questions) < count:
                    questions.append({
                        "id": str(uuid.uuid4()),
                        "question_text": f"What are the key concepts from this study material? (Question {len(questions)+1})",
                        "question_type": "short_answer",
                        "difficulty": "medium"
                    })
                
                return questions[:count]
            
        except Exception as e:
            print(f"Gemini API error in questions: {str(e)}")
            if "API" in str(e) or "key" in str(e).lower():
                raise HTTPException(status_code=500, detail="Gemini API key issue. Please check configuration.")
            raise HTTPException(status_code=500, detail=f"Gemini API error: {str(e)}")

# In-memory storage for demo
notes_storage = {}

@app.get("/")
async def root():
    return {"message": "Study Buddy API is running with Gemini!", "status": "ready", "ai": "gemini"}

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
        
        print(f"Generating Gemini explanation for text: {text[:100]}...")  # Debug log
        explanation = GeminiService.explain_text(text)
        print("Gemini explanation generated successfully")  # Debug log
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
        
        print(f"Generating {count} Gemini questions for text: {text[:100]}...")  # Debug log
        questions = GeminiService.generate_questions(text, count)
        print("Gemini questions generated successfully")  # Debug log
        print(f"Questions type: {type(questions)}, Questions: {questions}")  # Debug log
        
        # Ensure questions is always an array
        if not isinstance(questions, list):
            questions = []
        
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
    print("🚀 Starting Study Buddy with Google Gemini integration...")
    uvicorn.run(app, host="0.0.0.0", port=8000) 