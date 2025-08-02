# 📚 Study Buddy - AI-Powered Learning Assistant

> Transform your study materials into interactive learning experiences with Google Gemini AI

A powerful web application that helps students by explaining their uploaded notes and generating intelligent study questions using Google's advanced Gemini AI.

## ✨ Features

- 📄 **Multi-format Upload**: PDF, DOCX, PNG, JPG, TXT, MD files
- 🧠 **AI Explanations**: Detailed, structured explanations powered by Google Gemini
- ❓ **Smart Questions**: Auto-generated study questions with multiple types:
  - Multiple choice with answer options
  - True/false questions  
  - Short answer questions
  - Mixed difficulty levels
- ⚡ **Fast Processing**: Instant text extraction and AI analysis
- 🔧 **Simple Setup**: Easy local development environment

## 🎯 Live Demo

![Study Buddy Demo](https://img.shields.io/badge/Status-Working-brightgreen)

1. Upload your study materials
2. Get AI-powered explanations
3. Generate practice questions
4. Enhance your learning experience

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- Google Gemini API key ([Get one here](https://makersuite.google.com/app/apikey))

### 1. Clone & Setup

```bash
git clone https://github.com/yourusername/study-buddy.git
cd study-buddy

# Create Python virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r backend/requirements.txt
```

### 2. Configure API Key

```bash
# Create .env file
echo "GEMINI_API_KEY=your_actual_api_key_here" > .env
```

### 3. Run the Application

```bash
# Terminal 1: Start Backend (Port 8000)
source venv/bin/activate
cd backend
python gemini_main.py

# Terminal 2: Start Frontend (Port 3000)
python web_server.py
```

### 4. Open Your Browser

Visit: **http://localhost:3000**

## 🏗️ Architecture

```
study-buddy/
├── backend/
│   ├── gemini_main.py      # Main FastAPI app with Gemini AI
│   ├── fallback_main.py    # Fallback without AI (offline mode)
│   └── requirements.txt    # Python dependencies
├── demo.html               # Frontend interface
├── web_server.py          # Frontend server
├── test_sample.txt        # Sample file for testing
└── .env                   # API keys (create this)
```

## 🛠️ Tech Stack

### Backend
- **FastAPI** - Modern, fast web framework
- **Google Gemini AI** - Advanced language model
- **File Processing**: PyPDF2, python-docx, Pillow, pytesseract (OCR)
- **Text Extraction**: Multi-format support

### Frontend  
- **HTML/CSS/JavaScript** - Simple, fast interface
- **Python HTTP Server** - Lightweight serving
- **Responsive Design** - Works on all devices

## 📋 Supported File Formats

| Format | Extension | Processing Method |
|--------|-----------|-------------------|
| PDF    | `.pdf`    | PyPDF2 text extraction |
| Word   | `.docx`   | python-docx parser |
| Images | `.png`, `.jpg`, `.jpeg` | OCR with pytesseract |
| Text   | `.txt`, `.md` | Direct reading |

## 🧠 AI Capabilities

### Explanations
- **Structured Analysis**: Key concepts, definitions, study tips
- **Educational Focus**: Tailored for student learning
- **Context Aware**: Understands academic content

### Question Generation
- **Multiple Types**: Various question formats
- **Difficulty Levels**: Easy, medium, hard
- **Content-Specific**: Based on your actual materials
- **JSON Structured**: Consistent, parseable format

## 🔧 Development

### Project Structure
```bash
backend/
├── gemini_main.py          # Main app with Gemini
├── fallback_main.py        # Offline fallback mode  
├── openai_main.py          # OpenAI version (deprecated)
└── simple_main.py          # Basic version (no AI)
```

### Environment Variables
```bash
# .env file
GEMINI_API_KEY=your_gemini_api_key_here
```

### Running in Development
```bash
# Backend with auto-reload
cd backend
uvicorn gemini_main:app --reload --port 8000

# Frontend server
python web_server.py
```

## 🐛 Troubleshooting

### Common Issues

**Port Already in Use**
```bash
# Kill processes on ports
lsof -ti:3000 | xargs kill -9
lsof -ti:8000 | xargs kill -9
```

**API Key Issues**
- Ensure `.env` file exists in project root
- Verify API key is valid
- Check Gemini API quotas

**File Upload Errors**
- Supported formats: PDF, DOCX, PNG, JPG, TXT, MD
- Maximum file size: Check browser limits
- OCR requires pytesseract installation

### Browser Cache Issues
- Force refresh: `Cmd/Ctrl + Shift + R`
- Check title shows: `✅ Study Buddy - AI Note Assistant (v1.2-FIXED)`

## 📦 Dependencies

### Backend Requirements
```
fastapi==0.104.1
uvicorn==0.24.0
python-multipart==0.0.6
PyPDF2==3.0.1
python-docx==1.1.0
Pillow==10.1.0
pytesseract==0.3.10
google-generativeai==0.8.5
python-dotenv==1.0.0
```

### System Requirements
- **Tesseract OCR**: For image text extraction
  - macOS: `brew install tesseract`
  - Ubuntu: `apt-get install tesseract-ocr`
  - Windows: Download from GitHub releases

## 🚀 Deployment

### Local Production
```bash
# Run with gunicorn
pip install gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker backend.gemini_main:app
```

### Docker (Optional)
```dockerfile
# Dockerfile example
FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "backend/gemini_main.py"]
```

## 🤝 Contributing

1. Fork the repository
2. Create feature branch: `git checkout -b feature-name`
3. Commit changes: `git commit -am 'Add feature'`
4. Push to branch: `git push origin feature-name`
5. Submit Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Google Gemini AI** - Powerful language model
- **FastAPI** - Excellent web framework
- **Open Source Community** - Various libraries used

## 📞 Support

- 🐛 **Issues**: [GitHub Issues](https://github.com/yourusername/study-buddy/issues)
- 💬 **Discussions**: [GitHub Discussions](https://github.com/yourusername/study-buddy/discussions)
- 📧 **Email**: your.email@example.com

---

**⭐ Star this repo if you find it helpful!**

Made with ❤️ for students who want to study smarter, not harder. 