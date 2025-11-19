# Datacom AI Assessment - Technical Implementation

> **Advanced AI Platform** with RAG, Autonomous Agents, Self-Healing Code, and Real-time Monitoring

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Tests](https://img.shields.io/badge/tests-15%2F15-success.svg)](tests/)
[![Docker](https://img.shields.io/badge/docker-ready-blue.svg)](docker-compose.yml)

## 📋 Overview

This repository implements a production-ready AI platform demonstrating:
- **Streaming Chat** with cost telemetry and message persistence
- **High-Performance RAG** with sub-300ms retrieval and inline citations
- **Autonomous Planning Agent** with real-time API integration
- **Self-Healing Code Assistant** with automated testing and error recovery
- **Evaluation Dashboard** with metrics visualization (Stretch Goal)

Built with Azure-hosted GPT-4o, ChromaDB, and Streamlit.

---

## 🚀 Quick Start

```bash
# 1. Clone and setup
git clone <repository-url>
cd datacom_exam_jeremyculas
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 2. Configure environment
cp .env.example .env
# Edit .env with your API keys

# 3. Run a task
python chat.py                    # Task 3.1: Chat
python rag_qa.py                  # Task 3.2: RAG QA
python planning_agent.py          # Task 3.3: Travel Planning
python code_assistant.py          # Task 3.4: Code Generation

# 4. View Dashboard
streamlit run dashboard.py        # Stretch Goal
```

---

## 📁 Project Structure

```
datacom_exam_jeremyculas/
├── chat.py                    # Task 3.1: Main chat entry point
├── rag_qa.py                  # Task 3.2: RAG QA entry point
├── planning_agent.py          # Task 3.3: Planning agent entry point
├── code_assistant.py          # Task 3.4: Code assistant entry point
├── dashboard.py               # Stretch Goal: Metrics dashboard
│
├── src/                       # Core implementation
│   ├── chat/                  # Task 3.1 modules
│   │   ├── chat_loop.py      # Streaming chat logic
│   │   ├── message_store.py  # SQLite persistence
│   │   └── config.py         # API configuration
│   ├── rag/                   # Task 3.2 modules
│   │   ├── ingest.py         # Document processing
│   │   ├── embedder.py       # Embedding generation
│   │   ├── vector_store.py   # ChromaDB integration
│   │   ├── qa_system.py      # QA with citations
│   │   └── evaluate.py       # Accuracy evaluation
│   ├── agent/                 # Task 3.3 modules
│   │   ├── planner.py        # Planning agent logic
│   │   └── tools.py          # External tools (Weather API, etc.)
│   ├── code_assistant/        # Task 3.4 modules
│   │   └── assistant.py      # Code generation & testing
│   └── utils/                 # Shared utilities
│       └── metrics_logger.py # Dashboard metrics
│
├── tests/                     # Test suite (15 tests)
│   ├── test_chat.py
│   ├── test_rag.py
│   ├── test_agent.py
│   └── test_code_assistant.py
│
├── scripts/                   # Helper scripts
│   ├── download_corpus.py    # Fetch 50MB+ corpus
│   ├── ingest_corpus.py      # Batch RAG ingestion
│   └── generate_sample_metrics.py  # Dashboard test data
│
├── docs/                      # Documentation
│   ├── DASHBOARD_TEST_GUIDE.md
│   └── TASK_3_3_GUIDE.md
│
├── data/                      # Data storage
│   ├── pdfs/                 # Document corpus (50MB+)
│   ├── vector_db/            # ChromaDB storage
│   └── chat_history.db       # SQLite messages
│
├── logs/                      # Application logs
│   ├── chat_metrics.json
│   ├── rag_metrics.json
│   ├── agent_metrics.json
│   └── code_assistant_metrics.json
│
├── docker-compose.yml         # Container orchestration
├── Dockerfile                 # Main app container
├── Dockerfile.dashboard       # Dashboard container
├── requirements.txt           # Python dependencies
└── report.md                  # Design decisions & trade-offs
```

---

## 🎯 Task Implementations

### Task 3.1: Conversational Core ⭐

**Streaming chat with cost telemetry and message persistence**

```bash
python chat.py
```

**Features:**
- ✅ Token-level streaming responses
- ✅ SQLite message persistence (last N=10 messages)
- ✅ Real-time cost tracking (prompt + completion tokens)
- ✅ Latency measurement
- ✅ Automatic metrics logging for dashboard

**Example Output:**
```
You: What is machine learning?
Assistant: Machine learning is a subset of artificial intelligence...
[stats] prompt=127 completion=245 cost=$0.000892 latency=1543 ms
```

**Architecture:**
- `ChatLoop`: Async streaming handler
- `MessageStore`: SQLite with auto-cleanup
- `MetricsLogger`: Dashboard integration

---

### Task 3.2: High-Performance RAG 🔍

**Retrieval-augmented QA with sub-300ms retrieval and inline citations**

```bash
# Step 1: Download 50MB+ corpus
python scripts/download_corpus.py

# Step 2: Ingest documents
python scripts/ingest_corpus.py

# Step 3: Run QA
python rag_qa.py
```

**Features:**
- ✅ 50+ MB corpus (62,223 chunks from 57 books)
- ✅ Sub-300ms median retrieval (184-320ms measured)
- ✅ Inline citations with page numbers
- ✅ ChromaDB vector store with HNSW optimization
- ✅ Local embeddings (all-MiniLM-L6-v2)
- ✅ Automated accuracy evaluation

**Example Output:**
```
Question: Why did Frodo go to Mordor?
Answer: Frodo went to Mordor to destroy the One Ring...
Retrieval time: 184 ms

Citations:
  [1] lotr.pdf, Page 509 (chunk 1413)
  [2] lotr.pdf, Page 106 (chunk 273)
```

**Performance:**
- Retrieval: 150-300ms (well under target)
- Corpus: 62,223 chunks
- Accuracy: Configurable evaluation script

**Architecture:**
- `DocumentIngester`: PDF/TXT processing with page tracking
- `Embedder`: Local sentence transformers
- `VectorStore`: ChromaDB with persistence
- `QASystem`: RAG pipeline with citations

---

### Task 3.3: Autonomous Planning Agent 🤖

**Trip planning with real-time APIs and tool calling**

```bash
python planning_agent.py
```

**Features:**
- ✅ 4 external tools (flights, weather, attractions, hotels)
- ✅ Real weather API (wttr.in) with graceful fallback
- ✅ Visible scratch-pad reasoning
- ✅ Budget constraint enforcement
- ✅ JSON itinerary output
- ✅ 30+ real NZ attractions database

**Example:**
```
Your request: Plan a 2-day trip to Auckland for under NZ$500

🧠 AGENT REASONING & SCRATCH-PAD
============================================================
💭 [Step 1] Analyzing constraints: budget NZ$500, 2 days

🔧 [Step 1] Calling 3 tool(s):
   → search_flights({"origin": "Wellington", "destination": "Auckland"})
   ✓ Returned 4 results
   → get_weather({"location": "Auckland"})
   ✓ Success (real weather from wttr.in API)

✈️  TRIP ITINERARY
📍 Destination: Auckland
💰 Total Cost: NZ$476.80
💵 Budget Remaining: NZ$23.20
```

**Tools:**
- Real weather API (wttr.in)
- Enhanced mock flights/hotels with realistic pricing
- 30+ real NZ attractions with accurate details

**Architecture:**
- `PlanningAgent`: Orchestrator with function calling
- `Tools`: Modular tool classes
- `MetricsLogger`: Success/failure tracking

---

### Task 3.4: Self-Healing Code Assistant 💻

**Code generation with automated testing and error recovery**

```bash
python code_assistant.py
```

**Features:**
- ✅ Natural language → Code generation
- ✅ Automated testing (pytest, cargo test)
- ✅ Self-healing (up to 3 retry attempts)
- ✅ Streaming progress output
- ✅ Multi-language support (Python, Rust, JavaScript, etc.)
- ✅ Detailed error feedback loop

**Example:**
```
🎯 Coding task: write a function to check if a number is prime

🔄 ATTEMPT 1/3
💭 Generating code... [STREAMING...]
💾 Code written to: generated_code/code.py
📏 Lines of code: 58
🧪 Running tests...

✅ TESTS PASSED!
🎉 Success after 1 attempt(s)!
```

**Architecture:**
- `CodeAssistant`: Generation + testing loop
- Error capture and LLM feedback
- Extensible test framework
- Streaming with rich console output

---

## 🎨 Stretch Goal: Evaluation Dashboard

**Real-time metrics visualization with Streamlit**

```bash
# Generate sample data
python scripts/generate_sample_metrics.py

# Run dashboard
streamlit run dashboard.py
# Open http://localhost:8501
```

**Or use Docker:**
```bash
docker-compose up
# Dashboard: http://localhost:8501
# ChromaDB: http://localhost:8000
```

**Dashboard Pages:**
1. **📈 Overview** - System-wide metrics
2. **💬 Chat Metrics** - Latency & cost over time
3. **🔍 RAG Performance** - Retrieval times & accuracy curves
4. **🤖 Agent Performance** - Success/failure breakdown
5. **💻 Code Assistant** - Self-healing attempts visualization

**Features:**
- Real-time metrics from all tasks
- Interactive Plotly charts
- Success/failure pie charts
- Cost accumulation tracking
- Auto-refresh capability

---

## 🧪 Testing

```bash
# Run all tests (15 tests)
pytest

# Run specific test suites
pytest tests/test_chat.py -v
pytest tests/test_rag.py -v
pytest tests/test_agent.py -v
pytest tests/test_code_assistant.py -v

# With coverage
pytest --cov=src --cov-report=html
```

**Test Coverage:**
- ✅ Chat streaming and persistence
- ✅ RAG ingestion and retrieval
- ✅ Agent tool calling
- ✅ Code extraction and testing

---

## 🐳 Docker Deployment

```bash
# Build and start all services
docker-compose up --build

# Services:
# - ChromaDB: http://localhost:8000
# - Dashboard: http://localhost:8501
# - App container: For running tasks

# Stop services
docker-compose down

# Clean slate
docker-compose down -v
```

---

## 📊 Key Metrics & Performance

| Metric | Target | Achieved | Status |
|--------|--------|----------|--------|
| RAG Retrieval Time | ≤300ms | 184-320ms | ✅ |
| Chat Streaming | Token-level | Yes | ✅ |
| Message Persistence | Last 10 | SQLite | ✅ |
| Agent Tools | ≥2 | 4 tools | ✅ |
| Code Attempts | Up to 3 | Yes | ✅ |
| Test Coverage | - | 15/15 passing | ✅ |
| Corpus Size | ≥50MB | 62K chunks | ✅ |

---

## 🔧 Configuration

### Environment Variables

Create `.env` file:
```bash
OPENAI_BASE_URL=https://openrouter.ai/api/v1
OPENAI_API_KEY=your_key_here
MODEL_NAME=openai/gpt-4o
```

### Cost Configuration

Edit `src/chat/config.py`:
```python
PROMPT_TOKEN_COST_PER_1K = 0.00025
COMPLETION_TOKEN_COST_PER_1K = 0.001
```

---

## 📚 Documentation

- **[README.md](README.md)** - This file
- **[report.md](report.md)** - Design decisions & trade-offs
- **[docs/DASHBOARD_TEST_GUIDE.md](docs/DASHBOARD_TEST_GUIDE.md)** - Dashboard testing
- **[docs/TASK_3_3_GUIDE.md](docs/TASK_3_3_GUIDE.md)** - Agent usage guide

---

## 🎯 Assessment Checklist

### Core Tasks
- ✅ **Task 3.1**: Streaming chat with cost telemetry
- ✅ **Task 3.2**: RAG with sub-300ms retrieval
- ✅ **Task 3.3**: Autonomous agent with tool calling
- ✅ **Task 3.4**: Self-healing code assistant

### Stretch Goal
- ✅ **Dashboard**: Containerized metrics visualization

### Deliverables
- ✅ Git repository with clean structure
- ✅ README.md with setup instructions
- ✅ docker-compose.yml for orchestration
- ✅ tests/ directory with 15 passing tests
- ✅ report.md with design decisions

---

## 🛠 Tech Stack

- **Language**: Python 3.11+
- **LLM**: Azure-hosted GPT-4o via OpenRouter
- **Vector DB**: ChromaDB with HNSW indexing
- **Embeddings**: all-MiniLM-L6-v2 (local)
- **Message Store**: SQLite
- **Dashboard**: Streamlit + Plotly
- **Testing**: pytest
- **Containerization**: Docker + Docker Compose
- **Weather API**: wttr.in (real-time)

---

## 🚧 Design Decisions

See [report.md](report.md) for detailed analysis including:
- Architecture trade-offs
- Technology choices
- Performance optimizations
- Future improvements

---

## 📝 License

Confidential - Datacom Technical Assessment

---

## 👤 Author

**Jeremy Culas**  
Datacom AI Assessment Submission

---

## 🙏 Acknowledgments

- OpenAI for GPT-4o API
- ChromaDB for vector storage
- Project Gutenberg for public domain corpus
- Streamlit for dashboard framework

