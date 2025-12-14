# ⚡ Quick Start - Get Running in 5 Minutes

The fastest way to get your AI Legal Assistant running.

---

## 🎯 Prerequisites Check

```bash
# Check you have everything (run these commands):
python --version    # Need 3.11+
node --version      # Need 18+
docker --version    # Optional but recommended
```

---

## 🚀 Method 1: Docker (Easiest - Recommended)

### Step 1: Get API Keys

1. **Get Anthropic API Key** (required):
   - Go to: https://console.anthropic.com/
   - Sign up / Login
   - Go to Settings → API Keys
   - Create new key
   - Copy it (starts with `sk-ant-`)

2. **Get OpenAI API Key** (required):
   - Go to: https://platform.openai.com/
   - Sign up / Login
   - Go to API Keys
   - Create new key
   - Copy it (starts with `sk-`)

### Step 2: Configure Environment

```bash
# Navigate to your project
cd "C:\Users\zohag\Documents\AI Legal Assistant"

# Copy environment file
copy backend\.env.example backend\.env

# Open and edit backend/.env in Notepad
notepad backend\.env
```

**In the .env file, add your keys:**
```bash
ANTHROPIC_API_KEY=sk-ant-YOUR-KEY-HERE
OPENAI_API_KEY=sk-YOUR-KEY-HERE
SECRET_KEY=some-random-secret-key-change-this
```

Save and close.

### Step 3: Run Everything

```bash
# Start all services
docker-compose up -d

# Wait 30-60 seconds for everything to start

# Check status
docker-compose ps
```

### Step 4: Access Application

Open your browser:
- **Frontend**: http://localhost:3000
- **API Docs**: http://localhost:8000/api/docs
- **Celery Monitor**: http://localhost:5555

**Done! 🎉** Skip to the "First Time Use" section below.

---

## 🔧 Method 2: Manual Setup (More Control)

### Step 1: Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Setup environment
copy .env.example .env
notepad .env
# Add your API keys (see above)

# Create data directories
mkdir data
mkdir data\uploads
mkdir data\chromadb
```

### Step 2: Start PostgreSQL and Redis

**Option A: Use Docker**
```bash
# PostgreSQL
docker run -d --name legal-postgres ^
  -e POSTGRES_PASSWORD=postgres ^
  -e POSTGRES_DB=legal_assistant ^
  -p 5432:5432 ^
  postgres:15-alpine

# Redis
docker run -d --name legal-redis ^
  -p 6379:6379 ^
  redis:7-alpine
```

**Option B: Install Locally**
- Download PostgreSQL: https://www.postgresql.org/download/
- Download Redis: https://redis.io/download/
- Create database: `createdb legal_assistant`

### Step 3: Run Backend

**Terminal 1 - API Server:**
```bash
cd backend
venv\Scripts\activate
uvicorn app.main:app --reload
```

**Terminal 2 - Celery Worker:**
```bash
cd backend
venv\Scripts\activate
celery -A app.workers.celery_app worker --loglevel=info --pool=solo
```

### Step 4: Frontend Setup

**Terminal 3:**
```bash
cd frontend

# Install dependencies
npm install

# Setup environment
copy .env.local.example .env.local
# Edit and set: NEXT_PUBLIC_API_URL=http://localhost:8000

# Run development server
npm run dev
```

**Done! 🎉** Open http://localhost:3000

---

## 👤 First Time Use

### 1. Create an Account

1. Go to http://localhost:3000
2. Click "Sign Up" or go to `/register`
3. Fill in:
   - Email: your@email.com
   - Password: (at least 8 chars, with upper, lower, number, special char)
   - Full Name: Your Name
   - Organization: Your Company (optional)
4. Click "Create Account"

### 2. Login

1. Go to `/login`
2. Enter your email and password
3. You'll be redirected to the dashboard

### 3. Upload Your First Document

1. Click **"Upload Document"** button
2. Drag and drop a PDF contract or DOCX file
   - Or click to browse
   - Max size: 50MB
   - Formats: PDF, DOCX, DOC, TXT, PNG, JPG
3. Click **"Upload & Analyze"**
4. Wait 30-60 seconds while it processes

You'll see progress through these stages:
- ✓ Uploading file
- ✓ Parsing document
- ✓ Extracting text
- ✓ Analyzing structure
- ✓ Extracting clauses
- ✓ Assessing risks
- ✓ Generating summary
- ✅ Complete!

### 4. View Analysis Results

Once processing completes, you'll see:

**📋 Summary Tab:**
- Executive summary (3-5 sentences)
- Key points (bullet list)
- Parties involved
- Critical dates
- Financial summary

**📑 Clauses Tab:**
- All extracted clauses
- Categorized by type (payment, termination, liability, etc.)
- Importance ratings (High/Medium/Low)
- Filter by category
- Search clauses

**⚠️ Risks Tab:**
- Overall risk score (0-10)
- Risk level (Low/Medium/High/Critical)
- Individual risks with:
  - Severity indicator (🔴🟠🟡🟢)
  - Description
  - Impact analysis
  - Recommendations
- Risk breakdown chart

**✅ Compliance Tab:**
- Compliance score
- Framework checks (GDPR, CCPA, etc.)
- Missing required clauses
- Recommendations

**💬 Chat Tab:**
- Ask questions about the document
- Examples:
  - "What are the payment terms?"
  - "Who can terminate this agreement?"
  - "Are there any liability caps?"
  - "What are the notice requirements?"
- Get answers with source citations
- Click citations to jump to exact location

### 5. Compare Documents (Optional)

If you have multiple versions:

1. Upload second version of the same contract
2. Go to **"Compare"** tab
3. Select both documents
4. Click **"Compare"**
5. View:
   - Side-by-side comparison
   - Highlighted changes (additions/deletions/modifications)
   - Impact analysis
   - Risk delta
   - Recommendations

### 6. Generate Report

1. Click **"Generate Report"** button
2. Choose format: PDF, HTML, or DOCX
3. Select sections to include:
   - Executive Summary
   - Clause Analysis
   - Risk Assessment
   - Compliance Results
   - Recommendations
4. Add your branding (optional):
   - Company name
   - Logo
   - Colors
5. Click **"Generate"**
6. Wait 10-20 seconds
7. Click **"Download"** when ready

---

## 🧪 Test the API

### Get a Token

```bash
curl -X POST http://localhost:8000/api/v1/auth/login ^
  -H "Content-Type: application/json" ^
  -d "{\"email\":\"your@email.com\",\"password\":\"yourpassword\"}"
```

Copy the `access_token` from the response.

### Upload a Document

```bash
curl -X POST http://localhost:8000/api/v1/documents/upload ^
  -H "Authorization: Bearer YOUR_TOKEN_HERE" ^
  -F "file=@C:\path\to\contract.pdf" ^
  -F "extract_clauses=true" ^
  -F "risk_analysis=true"
```

### Check Status

```bash
curl http://localhost:8000/api/v1/jobs/JOB_ID_FROM_UPLOAD ^
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

### Get Analysis

```bash
curl http://localhost:8000/api/v1/documents/DOCUMENT_ID/analysis ^
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

---

## 🎓 Next Steps

### Learn More

- **Full Documentation**: See [README.md](README.md)
- **API Reference**: http://localhost:8000/api/docs
- **Setup Guide**: See [SETUP_GUIDE.md](SETUP_GUIDE.md)

### Customize

- **Modify Agent Prompts**: `backend/app/agents/prompts/`
- **Adjust Risk Scoring**: `backend/app/agents/risk_scorer.py`
- **Change UI Theme**: `frontend/src/styles/globals.css`
- **Add New Clause Types**: `backend/app/models/clause.py`

### Deploy to Production

- **Docker**: `docker-compose -f docker-compose.prod.yml up -d`
- **Cloud**: See deployment guide in [SETUP_GUIDE.md](SETUP_GUIDE.md)

---

## 🔍 Troubleshooting

### "Connection refused" error

```bash
# Check services are running
docker-compose ps

# Or check manually:
# PostgreSQL:
psql -U postgres -h localhost -d legal_assistant

# Redis:
redis-cli ping
```

### "Module not found" error

```bash
# Backend
cd backend
pip install -r requirements.txt

# Frontend
cd frontend
npm install
```

### "Invalid API key" error

```bash
# Check your keys are set correctly
cd backend
notepad .env

# Make sure they start with:
# ANTHROPIC_API_KEY=sk-ant-...
# OPENAI_API_KEY=sk-...
```

### Document upload fails

```bash
# Check Celery worker is running
docker-compose logs celery-worker

# Or if running manually:
celery -A app.workers.celery_app inspect active
```

### Port already in use

```bash
# Find what's using the port
# Windows:
netstat -ano | findstr :8000

# Kill it
taskkill /PID <PID_NUMBER> /F
```

---

## 📞 Get Help

- **Check logs**: `docker-compose logs -f`
- **API docs**: http://localhost:8000/api/docs
- **Open issue**: GitHub Issues
- **Full guide**: [SETUP_GUIDE.md](SETUP_GUIDE.md)

---

## ✅ Checklist

Before asking for help, verify:

- [ ] Python 3.11+ installed
- [ ] Node.js 18+ installed
- [ ] PostgreSQL running and accessible
- [ ] Redis running and accessible
- [ ] API keys added to `.env`
- [ ] All dependencies installed
- [ ] No port conflicts (8000, 3000, 5432, 6379)
- [ ] Checked logs for errors

---

**You're all set! Happy analyzing! 🚀**

Need more help? See [SETUP_GUIDE.md](SETUP_GUIDE.md) for detailed instructions.
