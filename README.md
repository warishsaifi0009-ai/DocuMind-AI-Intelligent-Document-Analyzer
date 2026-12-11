# 📄 DocuMind AI – Intelligent Document Analyzer

Upload PDFs, notes or assignments and ask questions in plain language. DocuMind AI answers using only the uploaded content and shows the **exact source page** for every answer.

## ✨ Features
- **PDF question answering** chatbot (RAG)
- **Answers with page references** so every claim can be verified
- **Automatic document summarization**
- **Important questions generator** for exam prep
- **Multi-document search** with an option to search specific files

## 🧠 How it works
1. PDFs are split into page-aware chunks.
2. Chunks are embedded with `all-MiniLM-L6-v2` and stored in a FAISS vector index.
3. Chunk text and page numbers are stored in SQLite.
4. For each question, the top matching chunks are retrieved and sent to an LLM, which answers using only those sources and cites them.

## 🛠 Tech stack
Python · FastAPI · FAISS · Sentence-Transformers · SQLite · Streamlit · Ollama / Claude API

## 🚀 Getting started
```bash
git clone https://github.com/YOUR_USERNAME/documind-ai.git
cd documind-ai
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux
pip install -r requirements.txt
```

**Choose an LLM**
- Free and local: install [Ollama](https://ollama.com) and run `ollama pull llama3.2`
- Claude API: set `LLM_PROVIDER=anthropic` and `ANTHROPIC_API_KEY=your_key`

**Run**
```bash
uvicorn backend.main:app --reload      # terminal 1
streamlit run frontend/app.py          # terminal 2
```
Open http://localhost:8501

## 📁 Project structure
```
backend/   FastAPI app, RAG pipeline, database, LLM wrapper
frontend/  Streamlit UI
```

## 🔮 Future improvements
- OCR support for scanned PDFs
- Reranking for better retrieval accuracy
- Chat memory for follow-up questions
- Support for .docx and .txt files
