# Dashboard Testing Guide

## 📊 Stretch Goal: Evaluation Dashboard

This guide shows how to test the Streamlit dashboard that displays:
- ⏱️ Latency and cost metrics over time
- 📈 Retrieval accuracy curves
- ✅ Agent success/failure breakdown

---

## Method 1: Quick Local Test (RECOMMENDED)

### Step 1: Generate Sample Metrics
```bash
./venv/bin/python generate_sample_metrics.py
```

This creates sample data in `logs/` directory with:
- 20 chat interactions
- 30 RAG queries
- 15 agent plans
- 12 code assistant tasks

### Step 2: Run Dashboard
```bash
./venv/bin/streamlit run dashboard.py
```

The dashboard will open at: **http://localhost:8501**

### Step 3: Explore the Dashboard

Navigate through the pages:
1. **📈 Overview** - System-wide metrics and activity timeline
2. **💬 Chat Metrics** - Latency, cost, and token usage over time
3. **🔍 RAG Performance** - Retrieval times and accuracy curves
4. **🤖 Agent Performance** - Success/failure breakdown with pie charts
5. **💻 Code Assistant** - Self-healing attempts and success rates

---

## Method 2: Test with Docker Compose

### Step 1: Set up Environment Variables
```bash
# Copy the example env file
cp .env.example .env

# Edit .env with your API keys
nano .env
```

Add your keys:
```
OPENAI_BASE_URL=https://openrouter.ai/api/v1
OPENAI_API_KEY=your_actual_key_here
MODEL_NAME=openai/gpt-4o
```

### Step 2: Build and Run with Docker Compose
```bash
# Build the containers
docker-compose build

# Start all services (ChromaDB, Dashboard, App)
docker-compose up
```

The dashboard will be available at: **http://localhost:8501**

### Step 3: Stop the Services
```bash
# Stop all containers
docker-compose down

# Stop and remove volumes (clean slate)
docker-compose down -v
```

---

## Method 3: Generate Real Metrics (Optional)

Instead of sample data, generate real metrics by running the actual components:

### Chat Metrics
```bash
./venv/bin/python chat.py
# Type a few messages to generate metrics
```

### RAG Metrics
```bash
./venv/bin/python rag_qa.py
# Ask several questions to generate metrics
```

### Agent Metrics
```bash
./venv/bin/python planning_agent.py
# Request a few trip plans
```

### Code Assistant Metrics
```bash
./venv/bin/python code_assistant.py
# Submit coding tasks
```

The dashboard auto-refreshes or click the "🔄 Refresh" button to see new data!

---

## What You'll See

### Overview Page
- Total interactions across all components
- Total cost
- Agent success rate
- Average RAG retrieval time
- Activity timeline

### Chat Metrics Page
- **Latency graph**: Response time over interactions
- **Cost graph**: API costs accumulating over time
- **Token distribution**: Stacked bar chart of prompt vs completion tokens
- Summary statistics table

### RAG Performance Page
- **Retrieval time graph**: With 300ms target threshold line
- **Distribution histogram**: Frequency of retrieval times
- **Accuracy curve**: Retrieval accuracy trending over time
- Performance vs target metrics

### Agent Performance Page
- **Success pie chart**: Visual breakdown of success vs failure
- **Timeline bar chart**: Success/failure by task
- Tool usage statistics
- Average iterations per task

### Code Assistant Page
- **Success rate by attempt**: Shows self-healing effectiveness
- **Scatter plot**: Attempts needed vs success
- First-try success rate
- Language breakdown (if available)

---

## Troubleshooting

### Dashboard won't start
```bash
# Check if port 8501 is in use
lsof -ti:8501 | xargs kill -9

# Restart dashboard
./venv/bin/streamlit run dashboard.py
```

### No data showing
```bash
# Generate sample metrics
./venv/bin/python generate_sample_metrics.py

# Refresh the dashboard
# Click "🔄 Refresh" button in the dashboard
```

### Docker issues
```bash
# Check logs
docker-compose logs dashboard

# Rebuild from scratch
docker-compose down -v
docker-compose build --no-cache
docker-compose up
```

---

## Dashboard Features Checklist

✅ **Latency metrics over time** - Chat Metrics page, line graph  
✅ **Cost metrics over time** - Chat Metrics page, line graph with cumulative view  
✅ **Retrieval accuracy curves** - RAG Performance page, accuracy trending  
✅ **Agent success/failure breakdown** - Agent Performance page, pie chart + timeline  
✅ **Responsive charts** - All charts are interactive with Plotly  
✅ **Multi-page navigation** - Sidebar with 5 pages  
✅ **Real-time refresh** - Refresh button to reload metrics  
✅ **Summary statistics** - Key metrics displayed prominently  

---

## Quick Demo Commands

```bash
# 1. Generate sample data
./venv/bin/python generate_sample_metrics.py

# 2. Start dashboard
./venv/bin/streamlit run dashboard.py

# 3. Open browser to http://localhost:8501

# 4. Navigate through all 5 pages

# 5. Done! Take screenshots for your report
```

---

## For Assessment Submission

Include in your report:
1. Screenshots of each dashboard page
2. Mention Docker Compose is configured (even if not deployed)
3. Highlight the metrics being tracked:
   - Latency trends
   - Cost accumulation
   - RAG accuracy
   - Agent success rates

The dashboard demonstrates production-ready monitoring and observability! 🎉

