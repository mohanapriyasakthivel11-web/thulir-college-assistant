# app/ui/admin.py
# Admin page: upload documents, see the library, and review unanswered questions.

import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="Thulir Admin", page_icon="🛠️")
st.title("Admin")

st.header("Upload a document")
uploaded = st.file_uploader("PDF file", type=["pdf"])
source_url = st.text_input("Source URL (where the PDF came from)")

if st.button("Upload") and uploaded is not None:
    resp = requests.post(
        f"{API_URL}/documents/upload",
        files={"file": (uploaded.name, uploaded.getvalue(), "application/pdf")},
        params={"source_url": source_url or None},
        timeout=120,
    )
    if resp.status_code == 200:
        st.success(f"Saved {resp.json()['chunks_saved']} chunks from {uploaded.name}")
    else:
        st.error(f"Upload failed ({resp.status_code}): {resp.text}")

st.header("Document library")
docs = requests.get(f"{API_URL}/documents", timeout=10).json()
st.dataframe(docs)

st.header("Question summary")
summary = requests.get(f"{API_URL}/analytics", timeout=10).json()
col1, col2 = st.columns(2)
col1.metric("Questions asked", summary["total"])
col2.metric("Answered from documents", f"{summary['found_rate']:.0%}")

st.header("Unanswered questions")
st.caption("Add documents that cover these topics.")
st.dataframe(summary["top_unanswered"])
st.header("Notice tracker")
st.caption("Checks one local test page. Real notice pages need a permission-checked source.")

status = requests.get(f"{API_URL}/notices/status", timeout=10).json()
st.write(f"Tracked page: {status['url']}")
if status["last_check"]:
    st.write(f"Last check: {status['last_check']['checked_at']}")
else:
    st.write("Last check: never run")

if st.button("Run check now"):
    result = requests.post(f"{API_URL}/notices/check", timeout=30).json()
    if result.get("first_check"):
        st.info("First check saved. Edit the page and run again to see a change.")
    elif result.get("changed"):
        st.warning("The page has changed since the last check.")
    else:
        st.success("No change since the last check.")