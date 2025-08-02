#!/bin/bash

echo "🚀 Setting up Study Buddy environment..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Python 3.9+ is installed
print_status "Checking Python version..."
python_version=$(python3 --version 2>&1 | grep -oE "[0-9]+\.[0-9]+")
if [[ $(echo "$python_version >= 3.9" | bc -l) -eq 1 ]]; then
    print_success "Python $python_version found"
else
    print_error "Python 3.9+ is required. Please install Python 3.9 or later."
    exit 1
fi

# Check if Node.js is installed
print_status "Checking Node.js version..."
if command -v node &> /dev/null; then
    node_version=$(node --version)
    print_success "Node.js $node_version found"
else
    print_error "Node.js is required. Please install Node.js from https://nodejs.org/"
    exit 1
fi

# Create virtual environment for backend
print_status "Setting up Python virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    print_success "Virtual environment created"
else
    print_warning "Virtual environment already exists"
fi

# Activate virtual environment
source venv/bin/activate
print_success "Virtual environment activated"

# Install backend dependencies
print_status "Installing backend dependencies..."
cd backend
pip install --upgrade pip
pip install -r requirements.txt
if [ $? -eq 0 ]; then
    print_success "Backend dependencies installed"
else
    print_error "Failed to install backend dependencies"
    exit 1
fi
cd ..

# Install ML dependencies
print_status "Installing ML dependencies..."
cd ml
pip install -r requirements.txt
if [ $? -eq 0 ]; then
    print_success "ML dependencies installed"
else
    print_error "Failed to install ML dependencies"
    exit 1
fi
cd ..

# Setup frontend
print_status "Installing frontend dependencies..."
cd frontend
npm install
if [ $? -eq 0 ]; then
    print_success "Frontend dependencies installed"
else
    print_error "Failed to install frontend dependencies"
    exit 1
fi
cd ..

# Create necessary directories
print_status "Creating directory structure..."
mkdir -p data/training
mkdir -p data/uploads
mkdir -p ml/models
mkdir -p backend/uploads
mkdir -p logs

print_success "Directory structure created"

# Check for optional dependencies
print_status "Checking optional dependencies..."

# Check for Tesseract (for OCR)
if command -v tesseract &> /dev/null; then
    print_success "Tesseract OCR found"
else
    print_warning "Tesseract OCR not found. Install it for image text extraction:"
    echo "  - Ubuntu/Debian: sudo apt-get install tesseract-ocr"
    echo "  - macOS: brew install tesseract"
    echo "  - Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki"
fi

# Check for CUDA (for GPU acceleration)
if command -v nvidia-smi &> /dev/null; then
    print_success "NVIDIA GPU detected"
    nvidia-smi --query-gpu=name --format=csv,noheader
else
    print_warning "No NVIDIA GPU detected. Training will use CPU (slower)."
fi

# Create configuration files
print_status "Creating configuration files..."

# Create .env file for backend
cat > backend/.env << EOL
# Database Configuration
DATABASE_URL=sqlite:///./study_buddy.db

# Model Configuration
MODEL_NAME=microsoft/DialoGPT-medium
MODEL_PATH=../ml/models/study_buddy_model

# Server Configuration
HOST=0.0.0.0
PORT=8000

# File Upload Configuration
MAX_FILE_SIZE_MB=10
UPLOAD_DIR=uploads

# Development
DEBUG=true
EOL

# Create .env file for frontend
cat > frontend/.env << EOL
# API Configuration
REACT_APP_API_URL=http://localhost:8000

# Development
GENERATE_SOURCEMAP=false
EOL

print_success "Configuration files created"

# Create startup scripts
print_status "Creating startup scripts..."

# Backend startup script
cat > start_backend.sh << 'EOL'
#!/bin/bash
echo "🚀 Starting Study Buddy Backend..."
source venv/bin/activate
cd backend
python startup.py
EOL

# Frontend startup script
cat > start_frontend.sh << 'EOL'
#!/bin/bash
echo "🚀 Starting Study Buddy Frontend..."
cd frontend
npm start
EOL

# Training script
cat > train_model.sh << 'EOL'
#!/bin/bash
echo "🚀 Starting Model Training..."
source venv/bin/activate
cd ml
python train_model.py --epochs 3 --batch_size 4 --use_lora
EOL

# Make scripts executable
chmod +x start_backend.sh
chmod +x start_frontend.sh
chmod +x train_model.sh

print_success "Startup scripts created"

# Initialize database
print_status "Initializing database..."
source venv/bin/activate
cd backend
python -c "
from database import create_tables
create_tables()
print('Database initialized successfully')
"
cd ..

print_success "Database initialized"

# Create sample training data
print_status "Creating sample training data..."
cd ml
python data_preparation.py --output_dir ../data/training
cd ..

print_success "Sample training data created"

# Final instructions
echo ""
echo "🎉 Setup completed successfully!"
echo ""
echo "📋 Next Steps:"
echo "=============="
echo ""
echo "1. 🏃 Start the backend server:"
echo "   ./start_backend.sh"
echo ""
echo "2. 🌐 Start the frontend (in a new terminal):"
echo "   ./start_frontend.sh"
echo ""
echo "3. 🧠 Train your custom model (optional):"
echo "   ./train_model.sh"
echo ""
echo "4. 📖 Open your browser and go to:"
echo "   http://localhost:3000"
echo ""
echo "📚 Documentation:"
echo "================"
echo "- Backend API: http://localhost:8000/docs"
echo "- Project README: ./README.md"
echo ""
echo "🔧 Troubleshooting:"
echo "=================="
echo "- Backend logs: backend/logs/"
echo "- Frontend build: cd frontend && npm run build"
echo "- Reset database: rm backend/study_buddy.db && ./start_backend.sh"
echo ""
print_success "Ready to build your Study Buddy! 🎓"
EOL 