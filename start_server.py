#!/usr/bin/env python3
"""
Startup script for the Agentic Exam System
Handles proper Python path setup and starts the FastAPI server
"""
import sys
import os
from pathlib import Path

# Add the agentic-exam directory to Python path
project_root = Path(__file__).parent
agentic_exam_dir = project_root / "agentic-exam"
sys.path.insert(0, str(agentic_exam_dir))

def main():
    """Start the FastAPI development server"""
    import subprocess
    
    print("🚀 Starting Agentic Exam System")
    print(f"📁 Project root: {project_root}")
    print(f"🐍 Python path includes: {agentic_exam_dir}")
    print("🌐 Server will be available at: http://localhost:8000")
    print("📚 API docs will be available at: http://localhost:8000/docs")
    print("=" * 50)
    
    # Use the correct Python executable with uvicorn
    python_executable = str(project_root / "venv" / "bin" / "python")
    
    # Set environment variables
    env = os.environ.copy()
    env["PYTHONPATH"] = str(agentic_exam_dir)
    
    # Run uvicorn with the correct Python
    cmd = [
        python_executable,
        "-m", "uvicorn",
        "backend.api.main:app",
        "--host", "127.0.0.1",
        "--port", "8000",
        "--reload",
        "--log-level", "info"
    ]
    
    subprocess.run(cmd, cwd=agentic_exam_dir, env=env)

if __name__ == "__main__":
    main()
