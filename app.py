import requests
import streamlit as st

API = "http://localhost:8000"
st.set_page_config(page_title="DocuMind AI", page_icon="📄", layout="wide")
st.title("📄 DocuMind AI")

docs = requests.get(f"{API}/documents").json()

with st.sidebar:
    st.header("Documents")
    up = st.file_uploader("Upload PDF", type="pdf")
    if up and st.button("Index document"):
        with st.spinner("Indexing..."):
            r = requests.post(f"{API}/upload", files={"file": (up.name, up.getvalue())})
        st.success(f"Indexed {r.json()['pages']} pages") if r.ok else st.error(r.text)
        st.rerun()
    names = {d["name"]: d["id"] for d in docs}
    chosen = st.multiselect("Search in (empty = all)", list(names))
    for d in docs:
        if st.button(f"🗑 {d['name']}", key=f"del{d['id']}"):
            requests.delete(f"{API}/documents/{d['id']}")
            st.rerun()

tab_chat, tab_sum, tab_q = st.tabs(["Chat", "Summary", "Important questions"])

with tab_chat:
    if "history" not in st.session_state:
        st.session_state.history = []
    for m in st.session_state.history:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])
            for s in m.get("sources", []):
                with st.expander(f"📌 {s['doc']} - page {s['page']}"):
                    st.write(s["text"])
    if q := st.chat_input("Ask about your documents"):
        st.session_state.history.append({"role": "user", "content": q})
        with st.spinner("Thinking..."):
            r = requests.post(f"{API}/ask", json={
                "question": q, "doc_ids": [names[n] for n in chosen] or None}).json()
        st.session_state.history.append(
            {"role": "assistant", "content": r["answer"], "sources": r["sources"]})
        st.rerun()

def single_doc_tab(tab, label, endpoint, key):
    with tab:
        pick = st.selectbox("Document", list(names), key=f"pick_{endpoint}") if names else None
        if pick and st.button(label, key=f"btn_{endpoint}"):
            with st.spinner("Working..."):
                st.markdown(requests.post(f"{API}/{endpoint}/{names[pick]}").json()[key])

single_doc_tab(tab_sum, "Summarize", "summarize", "summary")
single_doc_tab(tab_q, "Generate questions", "questions", "questions")
