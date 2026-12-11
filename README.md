# DocuMind AI

PDF Q&A with page-level citations. FastAPI + FAISS + SQLite + Streamlit.

## Run
    python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
    pip install -r requirements.txt

    # LLM option A (free, local): install Ollama, then
    ollama pull llama3.2
    # LLM option B: export LLM_PROVIDER=anthropic ANTHROPIC_API_KEY=...

    uvicorn backend.main:app --reload          # terminal 1
    streamlit run frontend/app.py              # terminal 2
