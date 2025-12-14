# ⚖️ AI Legal Assistant

A production-ready, multi-agent AI system for automated legal document analysis. Upload contracts, NDAs, and legal documents to get instant risk assessments, clause extraction, compliance checks, and intelligent summaries.

![Python](https://img.shields.io/badge/python-3.11+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-green.svg)
![Next.js](https://img.shields.io/badge/Next.js-14+-black.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

---

## ✨ Features

### 🤖 **Multi-Agent AI System**
- **Document Reader Agent**: Analyzes structure and extracts metadata
- **Clause Extraction Agent**: Identifies and categorizes legal clauses
- **Risk Scoring Agent**: Assesses risks with severity ratings
- **Summarization Agent**: Generates executive summaries
- **Comparison Agent**: Compares document versions
- **Compliance Checker**: Verifies regulatory compliance (GDPR, CCPA, SOC2)
- **Report Generator**: Creates professional PDF reports

### 📄 **Document Processing**
- Supports PDF, DOCX, DOC, TXT, and images (OCR)
- Extracts text with fallback strategies
- Handles scanned documents with Tesseract OCR
- Processes documents up to 50MB

### 🔍 **Advanced Analysis**
- **Clause Extraction**: Automatically categorizes 14+ clause types
- **Risk Assessment**: 0-10 scoring with severity levels (Critical/High/Medium/Low)
- **Compliance Checking**: Validates against legal frameworks
- **Smart Summaries**: Plain-language overviews for non-lawyers
- **Financial Analysis**: Extracts payment terms, amounts, deadlines

### 💬 **RAG-Powered Chat**
- Ask questions about your documents
- Get answers with source citations
- Semantic search with vector embeddings
- Context-aware responses using Claude/GPT-4

### 📊 **Comparison Engine**
- Compare document versions side-by-side
- Identify additions, deletions, and modifications
- Calculate risk delta between versions
- Get actionable recommendations

### 📈 **Beautiful Dashboard**
- Clean, modern UI built with Next.js and TailwindCSS
- Risk visualization with traffic-light indicators
- Interactive clause viewer
- Real-time processing status
- Mobile-responsive design

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Next.js Frontend                          │
│                  (React + TailwindCSS)                       │
└────────────────────┬────────────────────────────────────────┘
                     │ REST API
┌────────────────────▼────────────────────────────────────────┐
│                FastAPI Backend                               │
│  ┌──────────────────────────────────────────────────────┐  │
│  │         Agent Orchestrator (CrewAI)                   │  │
│  │  ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐      │  │
│  │  │Doc   │ │Clause│ │Risk  │ │Summ- │ │Comp- │      │  │
│  │  │Reader│ │Extract│ │Scorer│ │arizer│ │liance│      │  │
│  │  └──────┘ └──────┘ └──────┘ └──────┘ └──────┘      │  │
│  └──────────────────────────────────────────────────────┘  │
└────────────────────┬────────────────────────────────────────┘
                     │
         ┌───────────┼───────────┐
         ↓           ↓           ↓
   ┌──────────┐ ┌─────────┐ ┌──────────┐
   │PostgreSQL│ │ChromaDB │ │ Redis    │
   │(Metadata)│ │(Vectors)│ │(Cache)   │
   └──────────┘ └─────────┘ └──────────┘
```

**Tech Stack:**
- **Backend**: Python 3.11, FastAPI, CrewAI, LangChain
- **Frontend**: Next.js 14, React 18, TypeScript, TailwindCSS
- **AI/ML**: Claude 3.5 Sonnet (primary), GPT-4 (fallback)
- **Embeddings**: OpenAI text-embedding-3-large
- **Vector DB**: ChromaDB (dev), Pinecone (prod)
- **Database**: PostgreSQL 15
- **Cache**: Redis 7
- **Task Queue**: Celery
- **Deployment**: Docker, AWS ECS, Vercel

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Redis 7+
- Docker (optional)

### 1. Clone Repository

```bash
git clone https://github.com/yourusername/ai-legal-assistant.git
cd ai-legal-assistant
```

### 2. Setup Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create environment file
cp .env.example .env

# Edit .env and add your API keys
# ANTHROPIC_API_KEY=your-key
# OPENAI_API_KEY=your-key
# DATABASE_URL=postgresql+asyncpg://...

# Run migrations
alembic upgrade head
```

### 3. Setup Frontend

```bash
cd frontend

# Install dependencies
npm install

# Create environment file
cp .env.local.example .env.local

# Edit .env.local
# NEXT_PUBLIC_API_URL=http://localhost:8000
```

### 4. Run with Docker (Recommended)

```bash
# From project root
docker-compose up -d

# Access:
# - Frontend: http://localhost:3000
# - API Docs: http://localhost:8000/api/docs
```

### 5. Or Run Manually

**Terminal 1 - Backend:**
```bash
cd backend
uvicorn app.main:app --reload
```

**Terminal 2 - Celery Worker:**
```bash
cd backend
celery -A app.workers.celery_app worker --loglevel=info
```

**Terminal 3 - Frontend:**
```bash
cd frontend
npm run dev
```

Visit http://localhost:3000 🎉

---

## 📖 Documentation

- **[Setup Guide](SETUP_GUIDE.md)** - Detailed installation instructions
- **[API Documentation](http://localhost:8000/api/docs)** - Interactive API docs (when running)
- **[Architecture](docs/architecture.md)** - System architecture deep dive
- **[Deployment Guide](docs/deployment.md)** - Production deployment

---

## 🎯 Usage Example

### Upload and Analyze a Document

```bash
# 1. Get access token
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "password"}'

# 2. Upload document
curl -X POST http://localhost:8000/api/v1/documents/upload \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@contract.pdf" \
  -F "extract_clauses=true" \
  -F "risk_analysis=true"

# Returns:
{
  "document_id": "123e4567-e89b-12d3-a456-426614174000",
  "status": "processing",
  "job_id": "job_uuid"
}

# 3. Check processing status
curl http://localhost:8000/api/v1/jobs/job_uuid \
  -H "Authorization: Bearer YOUR_TOKEN"

# 4. Get analysis results
curl http://localhost:8000/api/v1/documents/123e4567-e89b-12d3-a456-426614174000/analysis \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Chat with Document

```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "document_id": "123e4567-e89b-12d3-a456-426614174000",
    "message": "What are the payment terms?"
  }'

# Returns:
{
  "response": "According to Section 4.2, payment of $50,000 is due monthly...",
  "sources": [
    {
      "clause_id": "clause_005",
      "location": "Section 4.2, Page 5",
      "relevance_score": 0.95
    }
  ]
}
```

---

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest

# With coverage
pytest --cov=app --cov-report=html

# Frontend tests
cd frontend
npm test

# E2E tests
npm run test:e2e
```

---

## 📊 Example Output

### Risk Assessment

```json
{
  "overall_risk_score": 6.5,
  "risk_level": "medium",
  "risks": [
    {
      "risk_id": "risk_001",
      "severity": "high",
      "category": "financial_liability",
      "title": "Unlimited Liability Clause",
      "description": "Clause 7.3 imposes unlimited liability...",
      "recommendations": [
        {
          "priority": "high",
          "suggestion": "Add liability cap of $500,000"
        }
      ]
    }
  ]
}
```

### Clause Extraction

```json
{
  "clauses": [
    {
      "clause_id": "clause_001",
      "category": "payment_terms",
      "title": "Monthly Payment Obligations",
      "text": "The Client shall pay the Vendor $50,000...",
      "location": {
        "section": "4.2",
        "page": 5
      },
      "importance": "high",
      "key_terms": {
        "amount": "$50,000",
        "frequency": "monthly"
      }
    }
  ]
}
```

---

## 🌟 Key Features Explained

### 1. Multi-Agent Architecture

Each agent is specialized for a specific task:
- **Autonomous**: Agents work independently
- **Collaborative**: Share information through orchestrator
- **Fault-tolerant**: Failure of one agent doesn't break the pipeline
- **Scalable**: Easy to add new agents

### 2. RAG (Retrieval Augmented Generation)

Documents are chunked, embedded, and stored in a vector database:
- **Semantic Search**: Find relevant content, not just keywords
- **Source Citations**: Every answer includes references
- **Context Window**: Only relevant chunks sent to LLM
- **Cost Efficient**: Reduces token usage by 70%

### 3. Risk Scoring Algorithm

```
Risk Score = (Impact × Probability) + Severity Modifiers

Impact (0-5):
- Business-ending risk: 5
- Major financial loss: 4
- Significant impact: 3
- Manageable: 2
- Minor: 1

Modifiers:
- No cap specified: +2
- Ambiguous language: +1
- Unusual for industry: +1
```

---

## 🔐 Security

- **JWT Authentication**: Secure token-based auth
- **Password Hashing**: bcrypt with salt
- **Rate Limiting**: 100 req/min per user
- **Input Validation**: Pydantic schemas
- **SQL Injection Protection**: SQLAlchemy ORM
- **CORS Configuration**: Whitelist origins
- **File Validation**: Type and size checks
- **PII Redaction**: Automatic in logs

---

## 🚢 Deployment

### Docker Compose (Development)

```bash
docker-compose up -d
```

### AWS ECS (Production)

See [docs/deployment.md](docs/deployment.md) for full AWS deployment guide.

### Render + Vercel (Simplified)

1. Push to GitHub
2. Connect Render to repo (backend)
3. Connect Vercel to repo (frontend)
4. Set environment variables
5. Deploy! 🚀

---

## 🤝 Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) first.

### Development Workflow

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Code Style

- **Backend**: Black, isort, flake8, mypy
- **Frontend**: ESLint, Prettier
- **Commits**: Conventional Commits

---

## 📝 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file.

---

## 🙏 Acknowledgments

- **Anthropic** - Claude 3.5 Sonnet API
- **OpenAI** - GPT-4 and embeddings
- **CrewAI** - Multi-agent framework
- **FastAPI** - Modern Python web framework
- **Next.js** - React framework

---

## 📬 Contact & Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/ai-legal-assistant/issues)
- **Email**: support@legalassistant.ai
- **Documentation**: [docs.legalassistant.ai](https://docs.legalassistant.ai)

---

## 🗺️ Roadmap

- [x] Document upload and parsing
- [x] Multi-agent analysis system
- [x] Risk assessment
- [x] RAG-powered chat
- [x] Document comparison
- [x] Compliance checking
- [ ] Fine-tuned clause classification model
- [ ] Multi-document knowledge graph
- [ ] Contract drafting assistant
- [ ] Real-time collaboration
- [ ] Voice interface
- [ ] Mobile app

---

## ⭐ Star History

If you find this project useful, please consider giving it a star! ⭐

---

**Built with ❤️ by the AI Legal Assistant Team**
