import os
import tomllib
from pathlib import Path

import streamlit as st

from src.answer_generator import GEMINI_MODEL, generate_answer, get_api_key
from src.document_loader import load_uploaded_file
from src.retriever import search_chunks
from src.text_splitter import split_documents


SECRETS_PATH = Path(".streamlit") / "secrets.toml"


st.set_page_config(page_title="사내문서 RAG 챗봇", page_icon="📄", layout="wide")


def initialize_state():
    if "documents" not in st.session_state:
        st.session_state.documents = []
    if "chunks" not in st.session_state:
        st.session_state.chunks = []
    if "messages" not in st.session_state:
        st.session_state.messages = []


def read_secret(name):
    value = read_local_secret(name)
    if value:
        return value

    try:
        value = st.secrets.get(name)
    except Exception:
        value = None
    return value or os.getenv(name)


def read_local_secret(name):
    if not SECRETS_PATH.exists():
        return None

    try:
        with SECRETS_PATH.open("rb") as file:
            secrets = tomllib.load(file)
    except Exception:
        return None

    return secrets.get(name)


def save_gemini_api_key(api_key):
    SECRETS_PATH.parent.mkdir(parents=True, exist_ok=True)

    lines = []
    if SECRETS_PATH.exists():
        lines = SECRETS_PATH.read_text(encoding="utf-8").splitlines()

    escaped_key = api_key.replace("\\", "\\\\").replace('"', '\\"')
    new_line = f'GEMINI_API_KEY = "{escaped_key}"'
    updated_lines = []
    replaced = False

    for line in lines:
        if line.strip().startswith("GEMINI_API_KEY"):
            updated_lines.append(new_line)
            replaced = True
        else:
            updated_lines.append(line)

    if not replaced:
        if updated_lines and updated_lines[-1].strip():
            updated_lines.append("")
        updated_lines.append(new_line)

    SECRETS_PATH.write_text("\n".join(updated_lines) + "\n", encoding="utf-8")


def handle_uploads(uploaded_files):
    documents = []
    errors = []

    for uploaded_file in uploaded_files:
        try:
            document = load_uploaded_file(uploaded_file)
            if document["text"].strip():
                documents.append(document)
            else:
                errors.append(f"{uploaded_file.name}: 읽을 수 있는 텍스트가 없습니다.")
        except Exception as exc:
            errors.append(f"{uploaded_file.name}: {exc}")

    st.session_state.documents = documents
    st.session_state.chunks = split_documents(documents)
    return errors


initialize_state()

api_key = get_api_key(read_secret)

with st.sidebar:
    st.header("문서")
    st.caption("PDF, DOCX, TXT, MD 파일을 업로드할 수 있습니다.")
    st.caption(f"사용 모델: `{GEMINI_MODEL}`")

    uploaded_files = st.file_uploader(
        "문서 업로드",
        type=["pdf", "docx", "txt", "md"],
        accept_multiple_files=True,
    )

    top_k = st.slider("검색 결과 개수", min_value=1, max_value=10, value=5)

    if uploaded_files:
        upload_errors = handle_uploads(uploaded_files)
        st.metric("업로드 문서", len(st.session_state.documents))
        st.metric("검색 조각", len(st.session_state.chunks))
        for error in upload_errors:
            st.warning(error)
    else:
        st.session_state.documents = []
        st.session_state.chunks = []
        st.metric("업로드 문서", 0)
        st.metric("검색 조각", 0)

    if api_key:
        st.success("Gemini API 키 감지됨: AI 답변 사용 가능")
    else:
        st.info("Gemini API 키 없음: 검색 결과만 표시")

    st.divider()
    st.subheader("Gemini API 키")
    gemini_key_input = st.text_input(
        "API 키",
        type="password",
        placeholder="Gemini API 키를 입력하세요",
    )
    if st.button("키 저장", use_container_width=True):
        if gemini_key_input.strip():
            save_gemini_api_key(gemini_key_input.strip())
            st.success(".streamlit/secrets.toml 파일에 저장했습니다.")
            st.rerun()
        else:
            st.warning("저장할 API 키를 입력해 주세요.")

    if st.session_state.documents:
        st.divider()
        st.subheader("업로드된 문서")
        for document in st.session_state.documents:
            st.write(f"- {document['name']}")

st.title("사내문서 RAG 챗봇")
st.caption("문서를 업로드한 뒤 질문을 입력하면 관련 문서 조각을 검색합니다.")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

question = st.chat_input("문서에 대해 질문해 주세요.")

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    if not st.session_state.chunks:
        answer = "먼저 왼쪽 사이드바에서 문서를 업로드해 주세요."
        st.session_state.messages.append({"role": "assistant", "content": answer})
        with st.chat_message("assistant"):
            st.warning(answer)
    else:
        results = search_chunks(question, st.session_state.chunks, top_k=top_k)

        if api_key and results:
            answer = generate_answer(question, results, api_key)
        elif results:
            answer = "Gemini API 키가 없어 AI 답변은 생성하지 않았습니다. 아래 검색 결과를 확인해 주세요."
        else:
            answer = "관련 문서를 찾지 못했습니다. 질문을 다르게 입력하거나 다른 문서를 업로드해 주세요."

        st.session_state.messages.append({"role": "assistant", "content": answer})

        with st.chat_message("assistant"):
            st.markdown(answer)

        st.subheader("검색 근거")
        if results:
            for index, result in enumerate(results, start=1):
                with st.expander(
                    f"{index}. {result['document_name']} / 조각 {result['chunk_index']} / 관련도 {result['score']:.3f}",
                    expanded=index == 1,
                ):
                    st.write(result["text"])
        else:
            st.info("표시할 검색 결과가 없습니다.")
