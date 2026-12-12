# 🏗️ System Architecture

## Overview

```
┌─────────────────────────────────────────────────────────────┐
│                        YOUR BROWSER                         │
│                                                             │
│  http://localhost:5173/staff   (Staff Portal)              │
│  http://localhost:5173/student (Student Portal)            │
└────────────────────────┬────────────────────────────────────┘
                         │
                         │ HTTP Requests
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                    FRONTEND (Vite/React)                    │
│                      Port: 5173                             │
│                                                             │
│  • Staff Dashboard                                          │
│  • Student Dashboard                                        │
│  • File Upload UI                                           │
│  • Question Display                                         │
│  • Analytics Charts                                         │
└────────────────────────┬────────────────────────────────────┘
                         │
                         │ API Calls (REST)
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                    BACKEND (FastAPI)                        │
│                      Port: 8010                             │
│                                                             │
│  Routers:                                                   │
│  ├── /auth          (Login, Register)                      │
│  ├── /staff         (Staff APIs)                           │
│  └── /student       (Student APIs)                         │
│                                                             │
│  Services:                                                  │
│  ├── auth_service.py                                        │
│  ├── qp_service.py          ← Calls Blooms Agent          │
│  ├── recommendation_service.py                              │
│  ├── risk_service.py                                        │
│  └── roadmap_service.py                                     │
└────────┬──────────────────────┬─────────────────────────────┘
         │                      │
         │                      │ Calls
         ▼                      ▼
┌──────────────────┐   ┌──────────────────────────────────────┐
│    MongoDB       │   │    Blooms Assessment Agent           │
│   Port: 27017    │   │    (Local Python Module)             │
│                  │   │                                      │
│  Collections:    │   │  • Generates questions               │
│  • students      │   │  • Uses Ollama LLM                   │
│  • subjects      │   │  • Bloom's taxonomy mapping          │
│  • precat_*      │   │  • CO-based distribution             │
│  • cat_marks     │   └──────────────────────────────────────┘
│  • risk_*        │
│  • roadmaps      │
└──────────────────┘
         │
         │ Uses
         ▼
┌──────────────────────────────────────────────────────────────┐
│                    External Services                         │
│                                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │   Ollama     │  │  YouTube API │  │   MongoDB    │     │
│  │ Port: 11434  │  │              │  │ Port: 27017  │     │
│  │              │  │              │  │              │     │
│  │ • LLM Model  │  │ • Video Recs │  │ • Database   │     │
│  │ • llama3.2   │  │ • Search     │  │ • Storage    │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└──────────────────────────────────────────────────────────────┘
```

## Data Flow

### 1. Student Upload Flow
```
Staff Browser → Frontend → Backend → MongoDB
                                   ↓
                            Parse CSV/Excel
                            Create student records
```

### 2. Question Generation Flow
```
Staff Request → Backend → Blooms Agent → Ollama LLM
                   ↓                         ↓
              MongoDB ←─── Generated Questions
```

### 3. Student Assessment Flow
```
Student Browser → Frontend → Backend → MongoDB
                                ↓
                         Fetch questions
                         Submit answers
                         Calculate scores
                         Generate recommendations
                                ↓
                         YouTube API (video search)
```

## Port Mapping

| Service | Port | URL | Purpose |
|---------|------|-----|---------|
| Frontend | 5173 | http://localhost:5173 | User interface |
| Backend | 8010 | http://localhost:8010 | API server |
| MongoDB | 27017 | mongodb://localhost:27017 | Database |
| Ollama | 11434 | http://localhost:11434 | LLM service |

## Key Components

### Frontend (bright-spark-route-main copy/)
- **Technology**: React + Vite
- **Features**:
  - Staff portal for management
  - Student portal for assessments
  - File upload interface
  - Analytics dashboards

### Backend (app/)
- **Technology**: FastAPI + Python
- **Features**:
  - RESTful API
  - JWT authentication
  - File processing (CSV/Excel)
  - Question generation
  - Risk analysis
  - Recommendation engine

### Blooms Agent (blooms_assessment_agent/)
- **Technology**: Python + Strands + Ollama
- **Features**:
  - AI-powered question generation
  - Bloom's taxonomy mapping
  - CO-based distribution
  - Configurable via YAML

### Database (MongoDB)
- **Collections**:
  - `students` - Student records
  - `subjects` - Subject metadata
  - `precat_sessions` - Pre-CAT test sessions
  - `precat_questions` - Generated questions
  - `cat_marks` - CAT exam marks
  - `risk_analyses` - Risk assessments
  - `recommendations` - Study recommendations
  - `semester_roadmaps` - Learning roadmaps

## Authentication Flow

```
1. User enters credentials
   ↓
2. Frontend sends to /auth/login
   ↓
3. Backend validates against MongoDB
   ↓
4. Backend generates JWT token
   ↓
5. Frontend stores token
   ↓
6. All subsequent requests include token in header:
   Authorization: Bearer <token>
```

## File Upload Flow

```
1. Staff selects CSV/Excel file
   ↓
2. Frontend sends multipart/form-data
   ↓
3. Backend receives file
   ↓
4. Parse with pandas
   ↓
5. Validate each row
   ↓
6. Insert into MongoDB
   ↓
7. Return success/error report
```

## Question Generation Flow

```
1. Staff requests question generation
   ↓
2. Backend receives request with:
   - Subject ID
   - Student ID
   - Cycle (CAT1/CAT2)
   - Question count
   - CO targets
   ↓
3. Backend calls Blooms Agent with subject metadata
   ↓
4. Blooms Agent:
   - Builds config from metadata
   - Calls Ollama LLM
   - Generates questions per unit
   - Maps to Bloom levels
   - Distributes across COs
   ↓
5. Backend converts to MCQ format
   ↓
6. Store in precat_questions collection
   ↓
7. Return session ID to frontend
```

## Technology Stack

### Frontend
- React 18
- Vite
- React Router
- Axios
- Tailwind CSS (or similar)

### Backend
- FastAPI
- Python 3.11+
- PyMongo
- Pandas
- JWT
- Pydantic

### AI/ML
- Ollama (LLM runtime)
- Strands (Agent framework)
- llama3.2:3b model

### Database
- MongoDB 7.0+

### External APIs
- YouTube Data API v3

## Environment Variables

```bash
# Backend
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL_ID=llama3.2:3b
YOUTUBE_API_KEY=<your-key>
ACADEMIC_MONGO_URI=mongodb://localhost:27017
ACADEMIC_DB_NAME=academic_platform
ACADEMIC_JWT_SECRET=some-super-secret
ACADEMIC_JWT_EXPIRE_MINUTES=180
ACADEMIC_STAFF_INIT_KEY=SET_LOCALLY
```

## Startup Sequence

1. **MongoDB** - Must be running first
2. **Ollama** - Should be running for AI features
3. **Backend** - Starts on port 8010
4. **Frontend** - Starts on port 5173

Use `./start-all.sh` to start everything in the correct order.
