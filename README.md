# AI-Powered Data Analytics Assistant

A local AI-powered analytics assistant that enables users to query structured datasets using natural language. The project combines traditional Data Engineering, Generative AI and Machine Learning to deliver intelligent analytical capabilities.

## Project Objectives

- Query large Parquet datasets using natural language.
- Generate DuckDB SQL using locally hosted Large Language Models.
- Validate structured LLM responses.
- Automate data analysis and insight generation.
- Implement machine learning-based anomaly detection.
- Build a conversational analytics interface.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend development |
| DuckDB | Analytical query execution |
| Apache Parquet | Columnar data storage |
| Pandas | Data processing |
| Ollama | Local LLM inference |
| Qwen2.5-Coder | Natural language to SQL generation |
| Pydantic | Structured output validation |
| SQLGlot | Planned SQL validation |
| Streamlit | Planned interactive interface |
| Scikit-learn | Planned anomaly detection |
| FAISS | Planned vector search |
| LangChain | Planned RAG integration |
| MLflow | Planned model management |
| Apache Airflow | Planned pipeline orchestration |

## Architecture

Natural Language Question → LLM → Generated SQL → SQL Validation → DuckDB → Parquet Data → Analytical Results

## Development Environment

- Apple MacBook Pro M1 Pro
- 16 GB unified memory
- Approximately 20 GB of Parquet data
- Three logical data tables
- Local LLM inference using Ollama

## Project Progress

### Phase 1 — Data Engineering Foundation

- [x] Python virtual environment
- [x] DuckDB integration
- [x] Parquet table registration
- [x] Automated schema extraction
- [x] JSON metadata generation
- [x] Local LLM setup

### Phase 2 — Generative AI

- [x] Prompt engineering
- [x] Business rules and table relationships
- [x] Natural language to SQL generation
- [x] Pydantic structured output
- [x] LLM response evaluation
- [x] Token usage and inference time monitoring

### Phase 3 — SQL Execution and Analytics

- [ ] SQL validation
- [ ] Restricted query execution
- [ ] SQL error correction
- [ ] AI-generated analytical summaries

### Phase 4 — Application Development

- [ ] Streamlit chatbot
- [ ] Interactive visualizations
- [ ] Query history

### Phase 5 — Machine Learning

- [ ] Feature engineering
- [ ] Isolation Forest anomaly detection
- [ ] Model evaluation and persistence

### Phase 6 — RAG and Vector Databases

- [ ] Text embeddings
- [ ] Vector database integration
- [ ] Business knowledge retrieval
- [ ] LangChain integration

### Phase 7 — Production Engineering

- [ ] MLflow integration
- [ ] Airflow orchestration
- [ ] Logging and monitoring
- [ ] Docker deployment

## Installation

Create a virtual environment:

```bash
python3 -m venv ai_assistant
source ai_assistant/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Download the local LLM:

```bash
ollama pull qwen2.5-coder:3b
```

Start Ollama if it is not already running:

```bash
ollama serve
```

Configure your local Parquet directory and generate the required schema and business-rule metadata before running the application.

```bash
python main.py
```

## Data Privacy

Original datasets, confidential metadata, credentials and trained model artifacts are excluded from version control. The application is designed to support local data processing and local LLM inference.

## Project Status

Active development — a hands-on learning project focused on AI/ML integration with modern Data Engineering workflows.