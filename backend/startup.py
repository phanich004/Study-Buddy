#!/usr/bin/env python3
"""
Study Buddy Backend Startup Script
"""

import os
import sys
from pathlib import Path

# Add backend to path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from database import create_tables, engine
import uvicorn

def setup_database():
    """Initialize the database"""
    print("Setting up database...")
    create_tables()
    print("Database setup complete!")

def main():
    """Main startup function"""
    print("Starting Study Buddy Backend...")
    
    # Setup database
    setup_database()
    
    # Create uploads directory
    uploads_dir = Path("uploads")
    uploads_dir.mkdir(exist_ok=True)
    
    # Start the server
    print("Starting FastAPI server...")
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

if __name__ == "__main__":
    main() 