# AutoResearch Copilot 🔬

An AI-powered research assistant that answers complex questions using **RAG (Retrieval Augmented Generation)** and a **multi-agent system**. Built with FastAPI, LlamaIndex, LangChain, LangGraph, and Streamlit.

## 🌟 Features

- **Multi-Agent System**: 5 specialized AI agents working together
  - 🧠 **Planner**: Analyzes queries and creates research strategy
  - 🔍 **Retriever**: Fetches relevant documents from vector store
  - 💡 **Reasoner**: Synthesizes information from multiple sources
  - ✅ **Critic**: Verifies claims and detects hallucinations
  - 📝 **Final Answer**: Formats responses with citations

- **RAG Pipeline**: Document indexing and retrieval with LlamaIndex
- **Citation Support**: Every answer includes source citations
- **Confidence Scoring**: Hallucination detection and verification
- **Follow-up Questions**: Intelligent question generation
- **Beautiful UI**: Interactive Streamlit interface

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| **Backend** | FastAPI (async Python) |
| **RAG Framework** | LlamaIndex |
| **Agents** | LangChain + LangGraph |
| **LLM** | OpenAI GPT-4 |
| **Embeddings** | OpenAI text-embedding-3-small |
| **Vector Store** | FAISS |
| **Frontend** | Streamlit |
| **Deployment** | Docker + Docker Compose |

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- OpenAI API key
- (Optional) HuggingFace API key
- (Optional) LangSmith API key for observability

### 1. Clone and Setup

```bash
cd autoresearch-copilot

# Copy environment template
copy .env.example .env

# Edit .env and add your OpenAI API key
notepad .env
```

### 2. Option A: Run with Docker (Recommended)

```bash
# Build and start services
docker-compose up --build

# Access the application
# Frontend: http://localhost:8501
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### 3. Option B: Run Locally

```bash
# Backend
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
python -m app.main

# Frontend (new terminal)
cd frontend
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## 📖 Usage

### 1. Upload Documents
- Click "Upload Documents" in the sidebar
- Select PDF files (research papers, documentation, etc.)
- Click "Index Documents" to add them to the knowledge base

### 2. Ask Questions
- Type your research question in the chat input
- The system will:
  1. Plan the research approach
  2. Retrieve relevant documents
  3. Synthesize information
  4. Verify claims
  5. Format the answer with citations

### 3. Explore Features
- **View Citations**: Click to see source documents
- **Confidence Score**: Check how confident the AI is
- **Follow-up Questions**: Click suggested questions
- **Agent Trace**: See how each agent processed the query

## 📁 Project Structure

```
autoresearch-copilot/
├── backend/
│   ├── app/
│   │   ├── agents/          # Multi-agent system (LangGraph)
│   │   ├── api/             # FastAPI routes and models
│   │   ├── rag/             # RAG pipeline (LlamaIndex)
│   │   ├── config.py        # Configuration
│   │   └── main.py          # FastAPI app
│   ├── data/                # Documents and vector store
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── streamlit_app.py     # Streamlit UI
│   ├── requirements.txt
│   └── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
```

## 🔧 Configuration

Edit `.env` file to customize:

```env
# Required
OPENAI_API_KEY=sk-...

# Optional
PRIMARY_LLM=gpt-4-turbo-preview
EMBEDDING_MODEL=text-embedding-3-small
VECTOR_STORE_TYPE=faiss
```

## 🎯 API Endpoints

### Research Query
```bash
POST /api/v1/query
{
  "query": "Compare transformer vs RNN architectures",
  "top_k": 5,
  "confidence_threshold": 0.7
}
```

### Upload Documents
```bash
POST /api/v1/documents/upload
Content-Type: multipart/form-data
```

### Health Check
```bash
GET /api/v1/health
```

### API Documentation
Visit `http://localhost:8000/docs` for interactive API docs

## 🧪 Testing

```bash
# Run backend
cd backend
python -m app.main

# Test health endpoint
curl http://localhost:8000/api/v1/health

# Upload a sample PDF
# Use the Streamlit UI or API docs at http://localhost:8000/docs

# Ask a question
curl -X POST http://localhost:8000/api/v1/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What is machine learning?"}'
```

## 🌐 Deployment

### Docker (Production)

```bash
# Build and run
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Cloud Deployment

The application can be deployed to:
- **AWS**: ECS/Fargate + RDS
- **GCP**: Cloud Run + Cloud Storage
- **Azure**: Container Instances + Blob Storage

Environment variables can be managed through cloud providers' secret management services.

## 📊 Architecture

```
┌─────────────┐
│  Streamlit  │  Frontend Layer
│     UI      │
└──────┬──────┘
       │ REST API
┌──────▼──────┐
│   FastAPI   │  API Layer
│   Gateway   │
└──────┬──────┘
       │
┌──────▼──────┐
│  LangGraph  │  Orchestration Layer
│   Workflow  │
└──────┬──────┘
       │
┌──────▼──────────────────────┐
│  Planner → Retriever →      │  Agent Layer
│  Reasoner → Critic →        │
│  Final Answer               │
└──────┬──────────────────────┘
       │
┌──────▼──────────────────────┐
│  RAG (LlamaIndex) +         │  Service Layer
│  LLM (OpenAI)               │
└──────┬──────────────────────┘
       │
┌──────▼──────┐
│ FAISS Vector│  Data Layer
│    Store    │
└─────────────┘
```

## 🤝 Contributing

This is a resume/portfolio project, but suggestions are welcome!

## 📝 License

MIT License - feel free to use for learning and portfolio purposes

## 🙏 Acknowledgments

Built using:
- [FastAPI](https://fastapi.tiangolo.com/)
- [LlamaIndex](https://www.llamaindex.ai/)
- [LangChain](https://www.langchain.com/)
- [LangGraph](https://langchain-ai.github.io/langgraph/)
- [Streamlit](https://streamlit.io/)
- [OpenAI](https://openai.com/)

## 📧 Contact

Built by [Your Name] as a portfolio project demonstrating:
- ✅ Production FastAPI architecture
- ✅ Advanced RAG implementation
- ✅ Multi-agent AI systems
- ✅ Modern AI tooling
- ✅ Full-stack development
- ✅ Docker containerization

---

⭐ **Star this repo if you find it helpful!**


🐧 Running on WSL - Complete Guide
Step 1: Access Your Project in WSL
Open WSL terminal (Ubuntu) and navigate to your project:

bash
# The Windows Downloads folder is accessible at /mnt/c/Users/...
cd /mnt/c/Users/Aman\ Verma/Downloads/autoresearch-copilot
Step 2: Set Up Python Environment
bash
# Update package list
sudo apt update
# Install Python and pip if not already installed
sudo apt install python3.10 python3.10-venv python3-pip -y
# Create virtual environment
cd backend
python3 -m venv venv
# Activate virtual environment
source venv/bin/activate
Step 3: Install Dependencies
bash
# Install backend dependencies
pip install --upgrade pip
pip install -r requirements.txt
# This will work perfectly on Linux - no DLL issues!
Step 4: Set Up Environment Variables
Your .env file is already in the parent directory, so it should work as-is. Verify:

bash
# Check if .env exists
ls -la ../.env
# If needed, you can edit it
nano ../.env
Step 5: Run the Backend
bash
# Start the FastAPI backend
python -m app.main
You should see:

==================================================
Starting AutoResearch Copilot API...
Primary LLM: gpt-4-turbo-preview
Embedding Model: text-embedding-3-small
Vector Store: faiss
==================================================
INFO:     Uvicorn running on http://0.0.0.0:8000
Step 6: Run the Frontend (New WSL Terminal)
Open a new WSL terminal:

bash
cd /mnt/c/Users/Aman\ Verma/Downloads/autoresearch-copilot/frontend
# Install frontend dependencies
pip install -r requirements.txt
# Run Streamlit
streamlit run streamlit_app.py
Step 7: Access from Windows Browser
WSL automatically forwards ports, so you can access from Windows:

Backend API: http://localhost:8000
API Docs: http://localhost:8000/docs
Streamlit Frontend: http://localhost:8501
🚀 Quick Start Commands (Copy & Paste)
Terminal 1 - Backend:

bash
cd /mnt/c/Users/Aman\ Verma/Downloads/autoresearch-copilot/backend
source venv/bin/activate
python -m app.main
Terminal 2 - Frontend:

bash
cd /mnt/c/Users/Aman\ Verma/Downloads/autoresearch-copilot/frontend
streamlit run streamlit_app.py
