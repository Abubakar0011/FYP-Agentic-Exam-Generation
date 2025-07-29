import os
from pathlib import Path


def create_agentic_exam_layout():
    base_dir = "agentic-exam"
    
    file_structure = [
        # Base folders
        f"{base_dir}/agents/__init__.py",
        f"{base_dir}/agents/planning.py",
        f"{base_dir}/agents/question_gen.py",
        
        f"{base_dir}/core/state.py",
        f"{base_dir}/core/workflow.py",
        f"{base_dir}/core/config.py",
        
        f"{base_dir}/data/chromadb/.gitkeep",
        f"{base_dir}/data/questions/.gitkeep",
        
        f"{base_dir}/frontend/streamlit/app.py",
        f"{base_dir}/frontend/react/src/App.jsx",
        
        f"{base_dir}/tests/conftest.py",
        f"{base_dir}/tests/test_state.py",
        
        # Root files
        f"{base_dir}/Dockerfile",
        f"{base_dir}/docker-compose.yml",
        f"{base_dir}/requirements.txt",
        f"{base_dir}/.env.sample",
        f"{base_dir}/.gitignore"
    ]
    
    for file_path in file_structure:
        path = Path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            if path.name == ".gitkeep":
                path.touch()
            else:
                path.write_text("")  # Create empty file

    print(f"✅ Project structure created at: {os.path.abspath(base_dir)}")


if __name__ == "__main__":
    create_agentic_exam_layout()
