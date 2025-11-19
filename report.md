# Design Decisions and Trade-offs

## Architecture Overview

This assessment implements four core tasks building on Azure-hosted GPT-4o, each demonstrating different aspects of AI system design: streaming chat, retrieval-augmented generation, tool-calling agents, and self-healing code generation.

## Task 3.1: Conversational Core

**Design Decisions:**
- **Streaming**: Implemented token-level streaming for real-time user feedback, improving perceived latency
- **Message Persistence**: Chose SQLite over in-memory storage for durability and easy inspection
- **Cost Calculation**: Used OpenAI's pricing model with configurable rates for flexibility

**Trade-offs:**
- SQLite adds minimal overhead but provides persistence benefits
- Token estimation fallback when usage not provided (may be inaccurate)
- Synchronous streaming keeps implementation simple but could be async for better concurrency

## Task 3.2: Retrieval-Augmented QA

**Design Decisions:**
- **Vector Store**: Selected ChromaDB for simplicity, persistence, and good performance
- **Chunking Strategy**: 1000-character chunks with 200-character overlap balances context and granularity
- **Embedding Model**: Used OpenAI's text-embedding-3-small for consistency with chat model
- **Retrieval Target**: Optimized for ≤300ms median retrieval (excluding LLM latency)

**Trade-offs:**
- ChromaDB chosen over FAISS (simpler) and pgvector (requires PostgreSQL setup)
- Fixed chunk size may not be optimal for all document types
- Batch embedding processing balances API calls vs. memory usage
- Citation format uses simple [1], [2] markers for readability

## Task 3.3: Autonomous Planning Agent

**Design Decisions:**
- **Tool Architecture**: Modular tool classes enable easy extension and testing
- **Function Calling**: Leveraged OpenAI's native function calling for structured tool use
- **Reasoning Logs**: Visible scratch-pad reasoning aids debugging and transparency
- **Iteration Limit**: Max 10 iterations prevents infinite loops while allowing complex planning

**Trade-offs:**
- Mock tools used for assessment; real APIs would require authentication/rate limiting
- JSON schema parsing assumes well-formed responses (could add validation)
- Single-agent design; multi-agent could improve complex scenarios
- Budget constraint enforcement relies on LLM understanding (could add explicit validation)

## Task 3.4: Self-Healing Code Assistant

**Design Decisions:**
- **Code Extraction**: Regex-based extraction handles markdown code blocks and plain code
- **Test Execution**: Supports pytest (Python) and cargo test (Rust) with extensible framework
- **Error Feedback**: Full error messages fed back to LLM for context-aware fixes
- **Attempt Limit**: 3 attempts balance success rate vs. API costs

**Trade-offs:**
- Language detection relies on code block markers or defaults to Python
- Test execution timeout (30-60s) prevents hanging but may cut long-running tests
- File-based code storage enables inspection but requires cleanup
- Error parsing assumes standard compiler/test output formats

## Stretch Goal: Evaluation Dashboard

**Design Decisions:**
- **Streamlit**: Chosen for rapid prototyping and built-in visualization
- **Metrics Storage**: JSON files for simplicity; could use time-series DB for production
- **Docker Compose**: Orchestrates ChromaDB and dashboard services

**Trade-offs:**
- JSON storage doesn't scale but sufficient for assessment
- Streamlit's simplicity vs. more powerful frameworks (Dash, Plotly Dash)
- Single-container dashboard; microservices architecture would improve scalability

## Overall Trade-offs

**Simplicity vs. Production-Ready:**
- Chose simpler implementations (SQLite, ChromaDB, JSON logs) for assessment clarity
- Production would benefit from PostgreSQL, Redis caching, proper logging frameworks

**API Costs vs. Performance:**
- Batch processing reduces API calls but increases memory usage
- Caching not implemented but would reduce costs significantly

**Error Handling:**
- Basic error handling implemented; production needs comprehensive retry logic, circuit breakers

**Testing:**
- Unit tests provided but integration tests would improve confidence
- Mock tools enable testing without external dependencies

## Future Improvements

1. **Caching**: Implement Redis for embedding and LLM response caching
2. **Monitoring**: Add Prometheus metrics and structured logging
3. **Scalability**: Horizontal scaling with message queues (RabbitMQ, Kafka)
4. **Security**: Input validation, rate limiting, API key rotation
5. **Evaluation**: Automated evaluation pipelines with continuous benchmarking

