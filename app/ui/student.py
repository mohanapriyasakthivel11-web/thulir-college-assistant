# app/ui/student.py
# Student chat page. Sends questions to the FastAPI backend and shows answers with sources.

import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="Thulir College Assistant", page_icon="🎓")
st.title("Thulir College Assistant")
st.caption("Answers come only from uploaded college documents. Each answer lists its sources.")

try:
    docs = requests.get(f"{API_URL}/documents", timeout=10).json()
except requests.RequestException:
    st.error("Cannot reach the backend. Start it with: uvicorn app.api.main:app --reload")
    st.stop()

names = [d["filename"] for d in docs]
choice = st.selectbox("Search in", ["All documents"] + names)

if "history" not in st.session_state:
    st.session_state.history = []

question = st.text_input("Ask a question")

if st.button("Ask") and question.strip():
    payload = {"question": question, "top_k": 3}
    if choice != "All documents":
        payload["filename"] = choice

    resp = requests.post(f"{API_URL}/questions/ask", json=payload, timeout=60)
    if resp.status_code == 200:
        st.session_state.history.insert(0, resp.json())
    else:
        st.error(f"Backend error {resp.status_code}: {resp.text}")

for item in st.session_state.history:
    st.markdown(f"**Q:** {item['question']}")
    if item["found"]:
        st.success(item["answer"])
    else:
        st.warning(item["answer"])

    with st.expander("Sources"):
        for source in item["sources"]:
            st.write(f"{source['filename']}, page {source['page_number']}")
            st.caption(source["text"][:300] + "...")