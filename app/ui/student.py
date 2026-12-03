# app/ui/student.py
# Student page: page-cited answers and summaries, styled with the purple design.

import html

import requests
import streamlit as st   
import os

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")


st.set_page_config(page_title="Thulir College Assistant", page_icon="🎓", layout="centered")

st.markdown(
    """
    <style>
    .hero {
        background: #4B3F72; color: #FFFFFF; padding: 1.6rem 1.8rem;
        border-radius: 16px; margin-bottom: 1.2rem;
    }
    .hero h1 { color: #FFFFFF; margin: 0 0 0.3rem 0; font-size: 2rem; }
    .hero p { margin: 0; color: rgba(255, 255, 255, 0.9); }
    .card {
        background: #FFFFFF; color: #1E1B2E; border: 1px solid #CAC4D0;
        border-radius: 14px; padding: 1.1rem 1.3rem; margin-bottom: 1rem;
        box-shadow: 0 2px 8px rgba(30, 27, 46, 0.06);
    }
    .question { font-weight: 700; color: #1E1B2E; margin-bottom: 0.4rem; }
    .answer-text { color: #1E1B2E; line-height: 1.6; }
    .source-chip {
        display: inline-block; background: #E8DEFF; color: #1F1244;
        border-radius: 999px; padding: 0.2rem 0.7rem;
        margin: 0.2rem 0.3rem 0 0; font-size: 0.85rem;
    }
    .found-label {
        display: inline-block; background: #C5FFCA; color: #00210A;
        border-radius: 999px; padding: 0.15rem 0.6rem;
        font-size: 0.8rem; font-weight: 700; margin-bottom: 0.4rem;
    }
    .not-found {
        background: #FFEDE3; color: #2F1500; border: 1px solid #F2C9A8;
        border-radius: 14px; padding: 0.8rem 1rem; margin-bottom: 1rem;
    }
    </style>
    <div class="hero">
        <h1>Thulir College Assistant</h1>
        <p>Answers come only from uploaded college documents. Every answer shows its sources.</p>
    </div>
    """,
    unsafe_allow_html=True,
)


def get_documents():
    try:
        return requests.get(f"{API_URL}/documents", timeout=10).json()
    except requests.RequestException:
        return None


docs = get_documents()

with st.sidebar:
    st.markdown("### Search settings")
    if docs is None:
        st.error("Backend is offline. Start it with `uvicorn app.api.main:app --reload`.")
        st.stop()
    names = [d["filename"] for d in docs]
    choice = st.selectbox("Search in", ["All documents"] + names)
    st.caption(f"{len(names)} document(s) available")

if not names:
    st.info("No documents yet. Ask the admin to upload a PDF.")
    st.stop()

if "history" not in st.session_state:
    st.session_state.history = []

with st.form("ask_form", clear_on_submit=True):
    question = st.text_input("Your question", placeholder="e.g. What is the attendance note?")
    submitted = st.form_submit_button("Ask", type="primary")

if submitted and question.strip():
    payload = {"question": question, "top_k": 3}
    if choice != "All documents":
        payload["filename"] = choice
    with st.spinner("Searching your documents..."):
        resp = requests.post(f"{API_URL}/questions/ask", json=payload, timeout=60)
    if resp.status_code == 200:
        st.session_state.history.insert(0, resp.json())
    else:
        st.error(f"The backend returned an error ({resp.status_code}). Check its terminal window.")

for item in st.session_state.history:
    q = html.escape(item["question"])
    if item["found"]:
        st.markdown(
            f'<div class="card"><div class="question">{q}</div>'
            '<span class="found-label">✓ Found in documents</span>'
            f'<div class="answer-text">{html.escape(item["answer"])}</div></div>',
            unsafe_allow_html=True,
        )
        chips = "".join(
            f'<span class="source-chip">[{c["source_number"]}] {html.escape(c["filename"])}, p. {c["page_number"]}</span>'
            for c in item["citations"]
        )
        st.markdown(
            f'<div class="card"><b>Sources</b><br>{chips}</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f'<div class="not-found"><b>{q}</b><br>{html.escape(item["answer"])}<br>'
            "<small>Try rephrasing, or ask the admin to add a document on this topic.</small></div>",
            unsafe_allow_html=True,
        )

st.divider()
st.markdown("### Summarise pages")
st.caption("Pick a document and a range of up to 40 pages.")

col1, col2, col3 = st.columns([2, 1, 1])
doc_for_summary = col1.selectbox("Document", names, key="sum_doc")
start = col2.number_input("From page", min_value=1, value=1, step=1)
end = col3.number_input("To page", min_value=1, value=5, step=1)
mode = st.radio("Style", ["short", "detailed"], horizontal=True)

if st.button("Create summary"):
    with st.spinner("Writing summary..."):
        resp = requests.post(
            f"{API_URL}/summaries",
            json={"filename": doc_for_summary, "start_page": int(start), "end_page": int(end), "mode": mode},
            timeout=120,
        )
    if resp.status_code == 200:
        data = resp.json()
        if data["found"]:
            st.markdown(data["summary"])
            st.caption(f"Based on pages: {', '.join(str(p) for p in data['pages_used'])}")
        else:
            st.warning(data["summary"])
    else:
        st.error(f"Could not create the summary ({resp.status_code}): {resp.text}")