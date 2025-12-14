# 🚀 AI Legal Assistant - Setup & Run Guide

Complete guide to get the application running locally or in production.

---

## 📋 Table of Contents

1. [Prerequisites](#prerequisites)
2. [Quick Start (Development)](#quick-start-development)
3. [Detailed Setup](#detailed-setup)
4. [Running the Application](#running-the-application)
5. [Testing](#testing)
6. [Production Deployment](#production-deployment)
7. [Troubleshooting](#troubleshooting)

---

## 🔧 Prerequisites

### Required Software

```bash
# 1. Python 3.11+
python --version  # Should show 3.11 or higher

# 2. Node.js 18+
node --version    # Should show 18 or higher
npm --version

# 3. PostgreSQL 15+
psql --version

# 4. Redis 7+
redis-server --version

# 5. Docker & Docker Compose (optional but recommended)
docker --version
docker-compose --version
```

### Required API Keys

You'll need accounts and API keys for:

1. **Anthropic (Claude)** - https://console.anthropic.com/
   - Get API key from settings
   - Or use OpenAI instead

2. **OpenAI (GPT-4 + Embeddings)** - https://platform.openai.com/
   - Get API key from API keys page
   - Need access to GPT-4 and embeddings

3. **Pinecone (Optional, for production)** - https://www.pinecone.io/
   - For cloud vector database
   - Free tier available

---

## ⚡ Quick Start (Development)

### Option 1: Docker Compose (Easiest)

```bash
# 1. Clone repository
cd "C:\Users\zohag\Documents\AI Legal Assistant"

# 2. Create environment file
cp backend/.env.example backend/.env

# 3. Edit .env and add your API keys
# Open backend/.env in notepad and add:
#   ANTHROPIC_API_KEY=your-key-here
#   OPENAI_API_KEY=your-key-here

# 4. Start all services
docker-compose up -d

# 5. Wait for services to be healthy (30-60 seconds)
docker-compose ps

# 6. Access the application
# - Frontend: http://localhost:3000
# - API Docs: http://localhost:8000/api/docs
# - Flower (Celery): http://localhost:5555
```

That's it! The application should be running.

### Option 2: Manual Setup (More Control)

Follow the detailed setup below.

---

## 📚 Detailed Setup

### Step 1: Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create Python virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install Tesseract OCR (for image processing)
# On Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki
# On Mac: brew install tesseract
# On Linux: sudo apt-get install tesseract-ocr

# Create data directories
mkdir -p data/uploads data/chromadb

# Copy environment file
cp .env.example .env

# Edit .env file with your settings
notepad .env  # On Windows
# or
nano .env     # On Mac/Linux
```

### Step 2: Configure Environment Variables

Open `backend/.env` and configure:

```bash
# REQUIRED: Add your API keys
ANTHROPIC_API_KEY=sk-ant-your-actual-key-here
OPENAI_API_KEY=sk-your-actual-key-here

# REQUIRED: Set a secure secret key
SECRET_KEY=generate-a-secure-random-string-here

# Database (if using local PostgreSQL)
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/legal_assistant

# Redis (if using local Redis)
REDIS_URL=redis://localhost:6379/0

# Storage (local for development)
STORAGE_TYPE=local
STORAGE_PATH=./data/uploads

# Vector Store (ChromaDB for local dev)
VECTOR_STORE_TYPE=chromadb
CHROMADB_PATH=./data/chromadb
```

### Step 3: Database Setup

```bash
# Option A: Use Docker for PostgreSQL and Redis
docker run -d \
  --name legal-postgres \
  -e POSTGRES_PASSWORD=password \
  -e POSTGRES_DB=legal_assistant \
  -p 5432:5432 \
  postgres:15-alpine

docker run -d \
  --name legal-redis \
  -p 6379:6379 \
  redis:7-alpine

# Option B: Install locally
# Windows: Download PostgreSQL installer
# Mac: brew install postgresql redis
# Linux: sudo apt-get install postgresql redis-server

# Create database
createdb legal_assistant

# Run migrations
cd backend
alembic upgrade head
```

### Step 4: Frontend Setup

```bash
# Open new terminal
cd frontend

# Install dependencies
npm install

# Create environment file
cp .env.local.example .env.local

# Edit environment file
notepad .env.local  # On Windows

# Add:
NEXT_PUBLIC_API_URL=http://localhost:8000
```

---

## 🎯 Running the Application

### Development Mode

**Terminal 1: Backend API**
```bash
cd backend
venv\Scripts\activate  # Windows
# or: source venv/bin/activate  # Mac/Linux

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2: Celery Worker**
```bash
cd backend
venv\Scripts\activate

celery -A app.workers.celery_app worker --loglevel=info --pool=solo
# Note: On Windows, use --pool=solo
# On Mac/Linux, you can omit this flag
```

**Terminal 3: Frontend**
```bash
cd frontend
npm run dev
```

Now access:
- **Frontend**: http://localhost:3000
- **API Documentation**: http://localhost:8000/api/docs
- **API Redoc**: http://localhost:8000/api/redoc

### Production Mode

```bash
# Backend
cd backend
gunicorn app.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --log-level info

# Frontend
cd frontend
npm run build
npm start
```

---

## 🧪 Testing

### Run Backend Tests

```bash
cd backend

# Install test dependencies
pip install -r requirements-dev.txt

# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_api/test_documents.py

# Run with verbose output
pytest -v
```

### Run Frontend Tests

```bash
cd frontend

# Run unit tests
npm test

# Run E2E tests
npm run test:e2e

# Run with coverage
npm test -- --coverage
```

---

## 🔍 Verify Installation

### Check Backend Health

```bash
# Test API health endpoint
curl http://localhost:8000/health

# Should return:
# {
#   "status": "healthy",
#   "version": "1.0.0",
#   "service": "ai-legal-assistant"
# }
```

### Check Database Connection

```bash
# From backend directory
python -c "
from app.db.session import engine
import asyncio

async def test():
    async with engine.connect() as conn:
        print('Database connected!')

asyncio.run(test())
"
```

### Check Redis Connection

```bash
redis-cli ping
# Should return: PONG
```

### Test Document Upload

```bash
# Upload a test PDF
curl -X POST http://localhost:8000/api/v1/documents/upload \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@test_contract.pdf" \
  -F "extract_clauses=true" \
  -F "risk_analysis=true"
```

---

## 🐳 Docker Deployment

### Build Images

```bash
# Build backend
cd backend
docker build -t legal-assistant-backend:latest .

# Build frontend
cd frontend
docker build -t legal-assistant-frontend:latest .
```

### Run with Docker Compose

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop all services
docker-compose down

# Rebuild and restart
docker-compose up -d --build
```

---

## 🌐 Production Deployment

### Deploy to Render

1. **Push code to GitHub**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin YOUR_GITHUB_REPO
   git push -u origin main
   ```

2. **Create Render account**: https://render.com

3. **Create PostgreSQL database**:
   - New → PostgreSQL
   - Name: `legal-assistant-db`
   - Copy the Internal Database URL

4. **Create Redis instance**:
   - New → Redis
   - Name: `legal-assistant-redis`
   - Copy the Internal Redis URL

5. **Create Web Service (Backend)**:
   - New → Web Service
   - Connect GitHub repo
   - Name: `legal-assistant-backend`
   - Root Directory: `backend`
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn app.main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000`
   - Add environment variables from `.env`

6. **Create Background Worker (Celery)**:
   - New → Background Worker
   - Connect same repo
   - Name: `legal-assistant-worker`
   - Root Directory: `backend`
   - Start Command: `celery -A app.workers.celery_app worker --loglevel=info`

7. **Deploy Frontend to Vercel**:
   ```bash
   cd frontend
   npm install -g vercel
   vercel login
   vercel --prod
   ```

### Deploy to AWS

See the detailed AWS deployment section in the main documentation.

---

## 🔧 Troubleshooting

### Common Issues

#### 1. "Module not found" errors

```bash
# Backend
cd backend
pip install -r requirements.txt

# Frontend
cd frontend
npm install
```

#### 2. Database connection errors

```bash
# Check PostgreSQL is running
# Windows: Check Services
# Mac: brew services list
# Linux: sudo systemctl status postgresql

# Test connection
psql -U postgres -h localhost -d legal_assistant
```

#### 3. Redis connection errors

```bash
# Check Redis is running
redis-cli ping

# If not running:
# Mac: brew services start redis
# Linux: sudo systemctl start redis
# Windows: Check Services or use Docker
```

#### 4. API key errors

```bash
# Verify API keys are set
cd backend
python -c "from app.core.config import settings; print(f'Anthropic: {settings.ANTHROPIC_API_KEY[:10]}...')"
```

#### 5. Port already in use

```bash
# Find process using port 8000
# Windows:
netstat -ano | findstr :8000

# Mac/Linux:
lsof -i :8000

# Kill the process
# Windows: taskkill /PID <PID> /F
# Mac/Linux: kill -9 <PID>
```

#### 6. Tesseract not found (OCR errors)

```bash
# Windows: Install from https://github.com/UB-Mannheim/tesseract/wiki
# Then set path in .env:
TESSERACT_PATH=C:\Program Files\Tesseract-OCR\tesseract.exe

# Mac:
brew install tesseract

# Linux:
sudo apt-get install tesseract-ocr
```

#### 7. Celery worker not processing tasks

```bash
# Check Celery is running
celery -A app.workers.celery_app inspect active

# Check Redis connection
redis-cli
> KEYS *

# Restart worker with verbose logging
celery -A app.workers.celery_app worker --loglevel=debug
```

---

## 📖 Additional Resources

- **API Documentation**: http://localhost:8000/api/docs (when running)
- **Main README**: See [README.md](README.md)
- **Architecture**: See [docs/architecture.md](docs/architecture.md)
- **Contributing**: See [CONTRIBUTING.md](CONTRIBUTING.md)

---

## 🎓 First-Time User Guide

### Step-by-Step Usage

1. **Start the application** (see above)

2. **Register an account**:
   - Go to http://localhost:3000/register
   - Fill in your details
   - Verify email (if configured)

3. **Login**:
   - Go to http://localhost:3000/login
   - Enter credentials
   - You'll be redirected to dashboard

4. **Upload a document**:
   - Click "Upload Document"
   - Drag and drop a PDF or DOCX contract
   - Click "Upload & Analyze"
   - Wait 30-60 seconds for processing

5. **View analysis**:
   - Click on the processed document
   - Explore tabs:
     - Summary: Executive overview
     - Clauses: Extracted legal clauses
     - Risks: Risk assessment with scores
     - Compliance: Regulatory compliance check
     - Chat: Ask questions about the document

6. **Compare versions** (optional):
   - Upload another version of the same contract
   - Go to "Compare" tab
   - Select both versions
   - View side-by-side differences

7. **Generate report**:
   - Click "Generate Report"
   - Select format (PDF/HTML/DOCX)
   - Choose sections to include
   - Download when ready

---

## 🎉 Success!

If you've made it here and everything is working, congratulations! You now have a fully functional AI Legal Assistant.

**Next Steps**:
- Explore the API documentation
- Try uploading different types of legal documents
- Customize the agent prompts for your use case
- Set up production deployment

**Need Help?**
- Open an issue on GitHub
- Check the troubleshooting section
- Review the API documentation

**Happy Analyzing! 🚀**
