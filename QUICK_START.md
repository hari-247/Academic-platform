# 🚀 Quick Start Guide

## Prerequisites

Make sure you have these installed:
- Python 3.11+
- Node.js 18+
- MongoDB
- Ollama (for AI features)

## Starting the Application

### Option 1: Start Everything at Once (Recommended)

```bash
./start-all.sh
```

This will start both backend and frontend together.

### Option 2: Start Services Separately

**Terminal 1 - Backend:**
```bash
./start-backend.sh
```

**Terminal 2 - Frontend:**
```bash
./start-frontend.sh
```

## Access the Application

Once started, open your browser to:

- **Staff Portal**: http://localhost:5173/staff
- **Student Portal**: http://localhost:5173/student
- **API Documentation**: http://localhost:8010/docs

## Default Login Credentials

### Staff Account
- Username: `staff_demo`
- Password: `SET_LOCALLY`

### Student Accounts
- Username: `student01` to `student10`
- Password: `SET_LOCALLY`

## Stopping the Application

Press `Ctrl+C` in the terminal where the services are running.

## Troubleshooting

### Backend won't start?

```bash
# Check if MongoDB is running
brew services list | grep mongodb

# Start MongoDB if needed
brew services start mongodb-community

# Check if port 8010 is in use
lsof -i :8010
```

### Frontend won't start?

```bash
# Install dependencies
cd "bright-spark-route-main copy"
npm install

# Check if port 5173 is in use
lsof -i :5173
```

### Port already in use?

```bash
# Kill process on port 8010 (backend)
lsof -i :8010 | grep LISTEN | awk '{print $2}' | xargs kill -9

# Kill process on port 5173 (frontend)
lsof -i :5173 | grep LISTEN | awk '{print $2}' | xargs kill -9
```

## Environment Variables

The backend uses these environment variables (already configured in `.env`):

```bash
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL_ID=llama3.2:3b
YOUTUBE_API_KEY=<your-key>
ACADEMIC_MONGO_URI=mongodb://localhost:27017
ACADEMIC_DB_NAME=academic_platform
ACADEMIC_JWT_SECRET=some-super-secret
ACADEMIC_JWT_EXPIRE_MINUTES=180
ACADEMIC_STAFF_INIT_KEY=SET_LOCALLY
```

## Key Features

1. **Student Management**: Upload students via CSV
2. **Question Generation**: Generate Pre-CAT questions using Blooms Agent
3. **Assessment**: Students take Pre-CAT tests
4. **Risk Analysis**: Analyze student performance
5. **Recommendations**: Get AI-powered study recommendations with YouTube videos

## API Endpoints

### Authentication
- `POST /auth/login` - Login (staff/student)
- `POST /auth/staff/register` - Register staff

### Staff Endpoints
- `POST /staff/students/bulk-upload` - Upload students (CSV/Excel)
- `POST /staff/precat/generate` - Generate Pre-CAT questions
- `POST /staff/cat-marks/bulk-upload` - Upload CAT marks
- `GET /staff/analytics/class-risk` - View class analytics

### Student Endpoints
- `GET /student/precat/{session_id}` - Get Pre-CAT paper
- `POST /student/precat/{session_id}/submit` - Submit answers
- `GET /student/me` - Get student profile

## Next Steps

1. Start the application using `./start-all.sh`
2. Login as staff at http://localhost:5173/staff
3. Upload students using the sample CSV: `sample_data/students_ma3151.csv`
4. Generate Pre-CAT questions for students
5. Login as a student and take the test

## Need Help?

- Check `README.md` for detailed API documentation
- Check `TROUBLESHOOTING.md` for common issues
- Run `./diagnose.sh` for system diagnostics
