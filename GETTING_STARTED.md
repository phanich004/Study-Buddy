# Getting Started with Study Buddy

Welcome to Study Buddy! This guide will walk you through setting up and running your own AI-powered note assistant with a custom-trained LLM.

## 🚀 Quick Setup

### Option 1: Automated Setup (Recommended)

Run the automated setup script:

```bash
./setup_environment.sh
```

This script will:
- Check system requirements
- Install all dependencies
- Set up the database
- Create configuration files
- Generate sample training data

### Option 2: Manual Setup

If you prefer to set up manually, follow these steps:

#### Prerequisites

- Python 3.9 or higher
- Node.js 16 or higher
- Git

#### Backend Setup

1. Create a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install backend dependencies:
```bash
cd backend
pip install -r requirements.txt
```

3. Initialize the database:
```bash
python -c "from database import create_tables; create_tables()"
```

#### Frontend Setup

1. Install frontend dependencies:
```bash
cd frontend
npm install
```

#### ML Setup

1. Install ML dependencies:
```bash
cd ml
pip install -r requirements.txt
```

2. Create sample training data:
```bash
python data_preparation.py --output_dir ../data/training
```

## 🏃 Running the Application

### Start Backend Server

```bash
# Option 1: Using the startup script
./start_backend.sh

# Option 2: Manual start
source venv/bin/activate
cd backend
python startup.py
```

The backend will be available at `http://localhost:8000`

### Start Frontend

In a new terminal:

```bash
# Option 1: Using the startup script
./start_frontend.sh

# Option 2: Manual start
cd frontend
npm start
```

The frontend will be available at `http://localhost:3000`

## 🧠 Training Your Own Model

### Using Sample Data

To train with the provided sample data:

```bash
./train_model.sh
```

### Using Your Own Data

1. **Prepare your training data:**

   Create text files or PDFs in a directory, then run:
   ```bash
   cd ml
   python data_preparation.py --text_dir /path/to/your/texts --pdf_dir /path/to/your/pdfs
   ```

2. **Start training:**
   ```bash
   python train_model.py --data_dir ../data/training --epochs 5 --batch_size 2
   ```

### Training Options

- `--epochs`: Number of training epochs (default: 3)
- `--batch_size`: Batch size (default: 4, reduce if out of memory)
- `--learning_rate`: Learning rate (default: 5e-5)
- `--use_lora`: Use LoRA fine-tuning (recommended, default: True)
- `--use_wandb`: Enable Weights & Biases logging

## 📖 Using Study Buddy

### 1. Upload Notes

- Drag and drop files onto the upload area
- Supported formats: PDF, DOCX, DOC, PNG, JPG, TXT, MD
- Maximum file size: 10MB

### 2. Get AI Explanations

- Click on any uploaded note
- Use the "Generate Explanation" button
- Optionally specify a focus area (e.g., "main concepts", "formulas")

### 3. Generate Study Questions

- In the note view, use the "Generate Questions" section
- Choose number of questions (1-10)
- Select difficulty level (easy, medium, hard)
- Questions will be saved and can be reviewed anytime

## 🔧 Configuration

### Backend Configuration

Edit `backend/.env`:

```bash
# Database
DATABASE_URL=sqlite:///./study_buddy.db

# Model settings
MODEL_NAME=microsoft/DialoGPT-medium
MODEL_PATH=../ml/models/study_buddy_model

# Server
HOST=0.0.0.0
PORT=8000

# File uploads
MAX_FILE_SIZE_MB=10
UPLOAD_DIR=uploads
```

### Frontend Configuration

Edit `frontend/.env`:

```bash
# API endpoint
REACT_APP_API_URL=http://localhost:8000
```

## 📊 Model Training Tips

### For Better Results

1. **More Training Data:** Add more educational content to improve model performance
2. **Domain-Specific Data:** Include content from your specific field of study
3. **Quality over Quantity:** Clean, well-structured content works better
4. **Balanced Dataset:** Include both explanation and question-generation examples

### Hardware Recommendations

- **CPU Only:** Works but slow training (~1-2 hours for small dataset)
- **GPU (8GB+):** Recommended for faster training (~15-30 minutes)
- **RAM:** 16GB+ recommended for larger models

### Advanced Training

For advanced users, you can:

1. **Use Different Base Models:**
   ```bash
   python train_model.py --model_name "EleutherAI/gpt-j-6B"
   ```

2. **Adjust LoRA Parameters:**
   Edit the `LoraConfig` in `train_model.py`

3. **Use Weights & Biases:**
   ```bash
   pip install wandb
   wandb login
   python train_model.py --use_wandb
   ```

## 🐛 Troubleshooting

### Common Issues

1. **"Module not found" errors:**
   ```bash
   source venv/bin/activate
   pip install -r backend/requirements.txt
   pip install -r ml/requirements.txt
   ```

2. **Database errors:**
   ```bash
   rm backend/study_buddy.db
   cd backend
   python -c "from database import create_tables; create_tables()"
   ```

3. **Frontend won't start:**
   ```bash
   cd frontend
   rm -rf node_modules package-lock.json
   npm install
   ```

4. **Out of memory during training:**
   - Reduce batch size: `--batch_size 1`
   - Use CPU only: Remove CUDA/GPU components
   - Use smaller model: `--model_name "distilgpt2"`

5. **OCR not working for images:**
   - Install Tesseract OCR:
     - Ubuntu: `sudo apt-get install tesseract-ocr`
     - macOS: `brew install tesseract`
     - Windows: Download from GitHub

### Performance Tips

1. **Faster File Processing:**
   - Use text files instead of PDFs when possible
   - Keep files under 5MB for faster processing

2. **Better AI Responses:**
   - Train on domain-specific content
   - Use clear, well-structured input text
   - Specify focus areas for explanations

3. **Resource Management:**
   - Close other applications during training
   - Monitor GPU/CPU usage
   - Use smaller batch sizes if memory issues occur

## 📚 API Documentation

Once the backend is running, visit:
- API Documentation: `http://localhost:8000/docs`
- Interactive API: `http://localhost:8000/redoc`

## 🤝 Support

If you encounter issues:

1. Check the console logs in your browser (F12)
2. Check backend logs in `backend/logs/`
3. Ensure all dependencies are installed
4. Try restarting both frontend and backend

## 🚀 Next Steps

After getting Study Buddy running:

1. **Customize the UI:** Modify the React components in `frontend/src/`
2. **Add New Features:** Extend the API in `backend/main.py`
3. **Improve the Model:** Add more training data and retrain
4. **Deploy:** Use Docker or cloud services for production deployment

Happy studying! 🎓 