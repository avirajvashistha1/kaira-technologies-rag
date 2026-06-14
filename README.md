# Kaira Technologies RAG

A full-stack retrieval-augmented generation application with:

- React + Vite frontend styled with Tailwind CSS
- FastAPI Python backend
- Postgres source documents table
- OpenAI embeddings and LLM chat completion
- ChromaDB vector store for similarity search

## What this project includes

- `backend/`: Python backend service that:
  - loads `source_documents` from Postgres on first run (when the vector store is empty)
  - computes embeddings via OpenAI
  - stores embeddings in ChromaDB
  - exposes `/api/chat` for chatbot queries, plus endpoints to browse and add data
- `frontend/`: React + Tailwind UI with four tabs:
  - **Chat** — query input, message history, and referenced source documents
  - **Postgres Data** — paginated browser of the `source_documents` table
  - **Vector Store** — paginated browser of the ChromaDB collection
  - **Add Data** — add new knowledge by pasting text or fetching/scraping a URL,
    which is stored in Postgres and embedded into ChromaDB immediately
- `.env.example`: config template for secrets and models
- `.gitignore`: ignores `.env`, node_modules, Python caches, and Chroma store

## Quick start

### 1. Set up the Postgres database

If you already have a local Postgres installation (e.g. at `C:\postgressDB`), start it first:

```bash
"C:\postgressDB\pgsql\bin\pg_ctl.exe" -D "C:\postgressDB\data" -l "C:\postgressDB\logfile.txt" start
```

Then create a database and the `source_documents` table, and add some content:

```sql
CREATE TABLE source_documents (
  id SERIAL PRIMARY KEY,
  title TEXT NOT NULL,
  content TEXT NOT NULL,
  source TEXT,
  created_at TIMESTAMP DEFAULT now()
);

INSERT INTO source_documents (title, content, source) VALUES
('Sample Article', 'This document contains example content for the RAG system.', 'manual');
```

You can run SQL against an existing installation with `psql`, e.g.:

```bash
"C:\postgressDB\pgsql\bin\psql.exe" -U postgres -h localhost -d kaira-tech-db
```

### 2. Configure environment variables

Copy the environment example:

```bash
copy .env.example .env
```

Edit `.env` and set at minimum:

- `OPENAI_API_KEY` — your OpenAI API key
- `POSTGRES_URL` — connection string for the database from step 1, e.g.
  `postgresql://postgres:postgres@localhost:5432/kaira-tech-db`

The other values (`EMBEDDING_MODEL`, `CHAT_MODEL`, `CHROMA_PERSIST_DIR`, `CHROMA_COLLECTION_NAME`, `TOP_K`,
`SYSTEM_PROMPT_TEMPLATE`) have sensible defaults and can be left as-is.

### 3. Install and run the backend

From the project root:

```bash
# create and activate a virtual environment (recommended)
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate    # macOS/Linux

# install dependencies
python -m pip install -r backend/requirements.txt

# start the API server
python -m uvicorn backend.app.main:app --reload
```

The backend runs at `http://localhost:8000`. On first run (when the local ChromaDB store is empty), it loads
all documents from Postgres, computes embeddings via OpenAI, and stores them in `CHROMA_PERSIST_DIR`. On later
runs it skips this step and reuses the existing vector store — use `/api/reload` or the **Add Data** tab to
update it.

> **Note:** the initial embedding run calls the OpenAI embeddings API once per batch of documents. For large
> tables this can take a while and will consume OpenAI quota — make sure your API key has sufficient credits.

Check it's healthy:

```bash
curl http://localhost:8000/api/health
```

### 4. Install and run the frontend

In a separate terminal:

```bash
cd frontend
npm install
npm run dev
```

### 5. Open the app

Open the browser at the Vite address shown in the terminal (default `http://localhost:4173`). The frontend
proxies `/api` requests to the backend at `http://localhost:8000`, so both servers must be running.

The UI has four tabs:

- **Chat** — ask a question and see the assistant's answer along with the source documents used
- **Postgres Data** — browse the `source_documents` table page by page
- **Vector Store** — browse the embedded documents stored in ChromaDB page by page
- **Add Data** — add new knowledge by pasting text or fetching/scraping a URL; the new document
  is saved to Postgres and embedded into ChromaDB immediately, so it's searchable right away

### Reloading documents

If you add or change rows in `source_documents`, refresh the vector store without restarting the server:

```bash
curl -X POST http://localhost:8000/api/reload
```

## How it works

- On first backend startup (empty vector store), the app loads rows from the `source_documents`
  Postgres table, calls OpenAI embeddings for each document, and inserts them into ChromaDB.
- When the frontend sends a chat query, the backend computes an embedding for the query and
  performs a similarity search against ChromaDB.
- The top results are bundled into a system prompt and sent to OpenAI chat completion.
- The assistant response, along with the matched source documents, appears in the Chat tab.
- The **Add Data** tab posts to `/api/documents`: the backend stores the new title/content/source
  in Postgres, computes an OpenAI embedding for the content, and adds it to the ChromaDB
  collection — so it's immediately available for future chat queries.

## Architecture diagrams

### System flow diagram

```mermaid
flowchart TD
  User["User in browser"] -->|Query| Frontend["React + Vite frontend"]
  Frontend -->|POST /api/chat| Backend["FastAPI backend"]
  Backend -->|Similarity search| Chroma["ChromaDB vector store"]
  Backend -->|Load documents| Postgres["Postgres source_documents"]
  Backend -->|Embeddings / chat| OpenAI["OpenAI API"]
  Chroma -->|Context results| Backend
  OpenAI -->|Chat response| Backend
  Backend -->|JSON response| Frontend
  Frontend -->|Display answer| User
```

### Python backend file-level diagram

```mermaid
flowchart TD
  main["backend/app/main.py"]
  config["backend/app/config.py"]
  db["backend/app/db.py"]
  embeddings["backend/app/embeddings.py"]
  vector_store["backend/app/vector_store.py"]

  main --> config
  main --> db
  main --> vector_store
  vector_store --> config
  vector_store --> embeddings
  db --> config
  embeddings --> config
```

## API endpoints

- `POST /api/chat` — send a chat query
- `POST /api/reload` — reload documents and rebuild embeddings from Postgres
- `GET /api/health` — check backend health
- `GET /api/documents?limit=&offset=` — paginated browser of the `source_documents` table (Postgres)
- `GET /api/vectors?limit=&offset=` — paginated browser of the ChromaDB collection
- `POST /api/documents` — add a new document: provide `title`, optional `source`, and either
  `content` (pasted text) or `url` (fetched and scraped); the document is inserted into Postgres
  and immediately embedded into ChromaDB

## Notes

- Do not commit your `.env` file. It is ignored by `.gitignore`.
- If you want to change models, update `EMBEDDING_MODEL` and `CHAT_MODEL` in `.env`.
- Use `POSTGRES_URL` to point to a working Postgres database with your manual data.
- The OpenAI embeddings API limits each request to 300,000 tokens, so the initial vector store
  build sends documents in batches (`EMBEDDING_BATCH_SIZE` in `vector_store.py`).
- Building embeddings for a large `source_documents` table consumes OpenAI quota — make sure
  your API key/account has sufficient credits before the first run. If the run is interrupted
  partway through, restarting the backend will keep the documents already embedded and will not
  rebuild from scratch (it only rebuilds when the vector store is completely empty).
- To force a full rebuild of the vector store, call `POST /api/reload` or delete the
  `CHROMA_PERSIST_DIR` directory and restart the backend.
