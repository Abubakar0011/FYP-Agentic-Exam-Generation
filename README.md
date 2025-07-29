# 🎓 Agentic Exam System

**Complete AI-Powered Exam Generation and Management System**

## 📋 Project Overview

A comprehensive exam management system that uses AI agents to automatically generate university-standard exams with teacher oversight and student management capabilities.

### ✨ Key Features
- **AI-Powered Exam Generation** - Automated question creation using LangGraph agents
- **Multi-Subject Support** - CS, AI, Data Science, Software Engineering, Cyber Security, Mathematics
- **Teacher Portal** - Question management, exam creation, scheduling, results
- **Student Portal** - Exam taking, timer system, results viewing
- **Human-in-Loop** - Teacher review and approval workflow
- **Professional Output** - PDF and JSON exam formats

## 🏗️ Architecture

```
📁 agentic-exam/
├── 📁 backend/              # AI agents and workflow system
│   ├── 📁 core/            # Core workflow and state management
│   ├── 📁 agents/          # AI agents (planning, generation, etc.)
│   ├── 📁 data/            # Question banks and data management
│   └── 📄 enhanced_workflow.py
├── 📁 nextjs-frontend/      # Teacher and Student web portals
├── 📁 database/            # Database setup and migrations
├── 📁 docs/               # Project documentation
├── 📁 archive/            # Old files and demos
├── 📄 main.py             # Main entry point
└── 📄 PROJECT_10_DAY_PLAN.md
```

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL
- ChromaDB

### Installation
```bash
# Clone the repository
git clone [repository-url]
cd agentic-exam

# Install Python dependencies
pip install -r requirements.txt

# Install frontend dependencies
cd nextjs-frontend
npm install
cd ..

# Run the system
python main.py --test          # Test the system
python main.py --generate-exam # Generate sample exam
```

## 🔄 System Workflow

### Teacher Workflow
1. **Login** → Authentication and access control
2. **Subject Management** → Create/select subjects
3. **Question Bank** → Add questions manually or via file upload
4. **Exam Generation** → AI-powered exam creation with preview
5. **Review & Approve** → Human-in-loop quality control
6. **Schedule & Publish** → Set exam timing and release to students
7. **Results Management** → View, review, and release results

### Student Workflow
1. **Login** → Student authentication
2. **Available Exams** → View scheduled exams (time-gated)
3. **Take Exam** → Timed exam interface with auto-save
4. **Submit** → Automatic submission and processing
5. **Results** → View grades and feedback (when released)

### AI Workflow
1. **Planning Agent** → Creates exam specification
2. **Question Generation** → AI-generated questions
3. **Retrieval Agent** → Finds similar questions from database
4. **Balancer Agent** → Optimizes question selection
5. **Composition Agent** → Creates professional exam format

## 📊 Current Status

### ✅ Completed (70%)
- AI agents and workflow system
- Multi-subject question banks
- Professional exam composition
- Quality control and filtering
- Basic CLI interface

### 🔄 In Progress (30%)
- Database integration (PostgreSQL + ChromaDB)
- FastAPI backend
- Teacher and Student portals
- Authentication system
- Real-time exam interface

## 📅 Development Timeline

**10-Day Complete Project Plan** - See `docs/PROJECT_10_DAY_PLAN.md`

- **Days 1-2**: Database and Authentication
- **Days 3-4**: Question Management and Exam Generation
- **Days 5-6**: Frontend Development
- **Days 7-8**: Scheduling and Results Management
- **Days 9-10**: Testing, Deployment, Documentation

## 🛠️ Technology Stack

### Backend
- **Python 3.11** - Core language
- **FastAPI** - Web framework
- **LangGraph** - AI workflow orchestration
- **ChromaDB** - Vector database for questions
- **PostgreSQL** - Relational database
- **OpenAI/Groq** - LLM providers

### Frontend
- **Next.js 14** - React framework
- **TypeScript** - Type safety
- **Tailwind CSS** - Styling
- **React Query** - State management

### AI/ML
- **LangChain** - LLM framework
- **Sentence Transformers** - Text embeddings
- **ReportLab** - PDF generation

## 📖 Documentation

- **[10-Day Project Plan](docs/PROJECT_10_DAY_PLAN.md)** - Complete development roadmap
- **[System Architecture](docs/SUBJECT_BANKS_IMPLEMENTATION_COMPLETE.md)** - Technical overview
- **[API Documentation](docs/)** - Backend API reference (coming soon)
- **[User Guides](docs/)** - Teacher and Student manuals (coming soon)

## 🧪 Testing

```bash
# Run system tests
python main.py --test

# Generate sample exam
python main.py --generate-exam

# Test question banks
python -m backend.test_subject_banks
```

## 🚀 Deployment

```bash
# Setup database
python main.py --setup-db

# Start backend API
python main.py --start-api

# Start frontend (in another terminal)
cd nextjs-frontend
npm run dev
```

## 📞 Support

For questions, issues, or contributions:
- Check the documentation in `docs/`
- Review the project plan in `PROJECT_10_DAY_PLAN.md`
- Test the system with `python main.py --test`

---

**Status**: 🔄 Active Development  
**Timeline**: 10 Days to Completion  
**Confidence**: 90% ✅
