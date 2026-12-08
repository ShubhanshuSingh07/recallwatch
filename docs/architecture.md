# SafeBite & RecallWatch — Architecture

## 1. Project Goal

Build a food and consumer-product safety assistant that can:

- ingest FDA food recall data
- validate and clean recall records
- store reliable datasets locally
- search recall records using deterministic queries
- search FDA safety documents
- answer user questions using verified evidence
- provide citations for claims
- detect data pipeline failures

The system will be local-first and reproducible.

---

## 2. Target Questions

### Structured Questions

1. How many milk products fell under Class I recall last week?
2. What was the total number of Class I recalls last year?
3. Which product had the highest number of Class I and Class II recalls last month?

### Unstructured Questions

1. What products triggered allergic reactions?
2. What symptoms were mentioned under mushroom allergens?
3. Which product was associated with blisters, and what was the exact reason for the recall?

---

## 3. High-Level Architecture

```text
                    ┌──────────────────────┐
                    │      FDA Sources     │
                    │                      │
                    │  openFDA API         │
                    │  FDA PDFs/notices    │
                    └──────────┬───────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │   Ingestion Layer    │
                    │                      │
                    │ HTTPX + PDF parser   │
                    └──────────┬───────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │ Cleaning & Validation│
                    │                      │
                    │ Pydantic             │
                    │ Date normalization   │
                    │ Quarantine           │
                    └──────────┬───────────┘
                               │
                     ┌─────────┴─────────┐
                     ▼                   ▼
              ┌─────────────┐     ┌─────────────┐
              │   SQLite    │     │   Parquet   │
              │             │     │             │
              │ Recalls     │     │ Versioned   │
              │ Documents   │     │ snapshots   │
              └──────┬──────┘     └─────────────┘
                     │
                     ▼
              ┌─────────────────────┐
              │   Python Tools      │
              │                     │
              │ Search recalls      │
              │ Get recall by ID    │
              │ Search safety docs  │
              └──────────┬──────────┘
                         │
                         ▼
                  ┌──────────────┐
                  │ Research     │
                  │ Agent        │
                  │              │
                  │ Plan         │
                  │ Act          │
                  │ Observe      │
                  └──────┬───────┘
                         │
                         ▼
                  ┌──────────────┐
                  │ Verification │
                  │ Guardrails   │
                  └──────┬───────┘
                         │
                         ▼
                  ┌──────────────┐
                  │ FastAPI / CLI│
                  └──────────────┘
```

---

## 4. Responsibilities

### Deterministic Python / SQL

Python and SQL will handle:

- API requests
- retries and timeouts
- JSON parsing
- date normalization
- Pydantic validation
- data-quality checks
- counting recalls
- filtering by dates
- grouping products
- database operations
- document chunking
- document retrieval
- citation verification
- caching
- evaluation metrics

### AI / LLM

The AI layer will handle:

- understanding natural-language questions
- deciding which available tool is appropriate
- interpreting retrieved information
- producing a natural-language response
- summarizing verified evidence

The LLM should not be responsible for deterministic counting, filtering, or database calculations.

---

## 5. Data Flow

### Recall Data

```text
openFDA API
    ↓
Raw JSON
    ↓
Normalize
    ↓
Pydantic validation
    ↓
Valid records ──────→ SQLite
    │
    └───────────────→ Parquet

Invalid records
    ↓
Quarantine JSONL
```

### FDA Documents

```text
FDA PDF / safety notice
    ↓
Text extraction
    ↓
Document chunks
    ↓
Search index
    ↓
Relevant evidence
    ↓
AI agent
```

---

## 6. Main Technologies

- Python
- HTTPX
- Pydantic
- SQLite
- Parquet
- PyArrow
- pypdf
- pytest
- FastAPI
- Docker

---

## 7. Reliability Principles

1. Preserve raw source data.
2. Validate data before storing it as trusted data.
3. Quarantine malformed records instead of silently dropping them.
4. Use deterministic tools for deterministic operations.
5. Require citations for evidence-based answers.
6. Verify citations before returning answers.
7. Test the system with known questions.
8. Detect and diagnose upstream data failures.

---

## 8. Initial Project Structure

```text
recallwatch/
├── src/
│   └── recallwatch/
│       ├── ingest/
│       ├── storage/
│       ├── agent/
│       ├── evals/
│       └── api/
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── quarantine/
│
├── tests/
│
├── docs/
│   └── architecture.md
│
└── pyproject.toml
```