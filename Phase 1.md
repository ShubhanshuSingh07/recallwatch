Eventual System:

User -> "Are there any recent class 1 ice-cream reacall?" -> AI Agent -> Understands the question and chooses the python tool -> SQLite database -> exact recall records ->AI summarizes the results -> verification -> cited answer



User
  │
  ▼
AI Agent
  │
  ▼
Document Search
  │
  ▼
FDA PDF
  │
  ▼
Relevant page/chunk
  │
  ▼
AI summarizes
  │
  ▼
Citation: document + page


Separation of structured questions from document questions


                         ┌─────────────────────┐
                         │       User          │
                         └──────────┬──────────┘
                                    │
                                    ▼
                         ┌─────────────────────┐
                         │    RecallWatch      │
                         │       Agent         │
                         └──────────┬──────────┘
                                    │
                       ┌────────────┴────────────┐
                       │                         │
                       ▼                         ▼
              ┌────────────────┐       ┌────────────────┐
              │ SQL Tools       │       │ Document/RAG   │
              │                │       │ Search         │
              └───────┬────────┘       └───────┬────────┘
                      │                         │
                      ▼                         ▼
              ┌────────────────┐       ┌────────────────┐
              │    SQLite      │       │ FDA PDFs       │
              │    recalls     │       │ + chunks       │
              └────────────────┘       └────────────────┘
                      ▲                         ▲
                      │                         │
              ┌───────┴─────────────────────────┴───────┐
              │              Data Pipeline               │
              │                                          │
              │ openFDA API → validation → cleaning     │
              └──────────────────────────────────────────┘


Later we add: 
                ┌──────────────────┐
                │   Verification   │
                │   & Evaluation   │
                └────────┬─────────┘
                         │
                ┌────────▼─────────┐
                │     FastAPI      │
                └────────┬─────────┘
                         │
                ┌────────▼─────────┐
                │      Docker      │
                └──────────────────┘



Don't let the LLM do things Python can do reliably -> agent should call python functions -> avoid hallucination


Recall -> a product is removed from the market because there may be a safety issue
Class 1 -> high 2-> moderate 3-> low
Recall record -> row describing one recall

Safety Document -> documents containing info

Structured Data -> SQLite/SQL -> exact questions 
Unstructured Data -> PDF text/RAG -> document questions


#RecallWatch - Target Questions:

**Structured Questions:**
**How many milk products fell under class 1 recall last week?**

**What were the total number of class 1 recalls last year?**

**Which Product has has the highest number of class 1 and class 2 recalls last month?**

**Unstructured Questions:**

**What products triggered allergic reactions?**

**what symptoms were mentioned under mushroom allergens?**

**Which product was associated with blisters, and what was the exact reason for the recall?**



API : A website designed for programs instead of humans

results = requests.get(url, timeout= 30)

data = results.json()


we should not directly store json into sql  -> validation is needed to make sure all data structures are correctly stored


              FDA API
                 │
                 ▼
           Raw JSON data
                 │
                 ▼
        ┌─────────────────┐
        │ Pydantic Model  │
        │                 │
        │ Validate        │
        │ Normalize       │
        │ Type-check      │
        └────────┬────────┘
                 │
        ┌────────┴────────┐
        │                 │
        ▼                 ▼
    Valid record       Invalid record
        │                 │
        ▼                 ▼
     SQLite /          Quarantine
     Parquet             JSONL


Pydantic -> Form with rules-> we can define fields and their types for every entry in the dataset


We preserve the raw data not throwing it away -> so that we dont loose information and can investigate upstream data problems later-> clean data is structured


