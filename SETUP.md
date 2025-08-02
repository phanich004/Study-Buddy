# 🚀 Quick Setup Guide

This guide will get you up and running with Study Buddy in under 5 minutes!

## 📋 Prerequisites

- Python 3.10 or higher
- Google Gemini API key ([Get one free here](https://makersuite.google.com/app/apikey))

## ⚡ 1-Minute Setup

```bash
# 1. Clone the repository
git clone https://github.com/yourusername/study-buddy.git
cd study-buddy

# 2. Setup Python environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r backend/requirements.txt

# 4. Add your API key
echo "GEMINI_API_KEY=your_actual_api_key_here" > .env

# 5. Start the application
# Terminal 1:
cd backend && python gemini_main.py

# Terminal 2 (new terminal):  
python web_server.py
```

## 🌐 Access Your App

Open: **http://localhost:3000**

## 🎯 Test It

1. Upload the included `test_sample.txt` file
2. Click "Generate Explanation" 
3. Click "Generate Questions"
4. See AI magic happen! ✨

## ❓ Need Help?

- Check the main [README.md](README.md) for detailed instructions
- Common issues are covered in the Troubleshooting section
- Still stuck? Open an [issue](https://github.com/yourusername/study-buddy/issues)

## 🎉 You're All Set!

Your Study Buddy is ready to help you study smarter! Upload your notes and start learning with AI assistance. 