from io import BytesIO

from docx import Document
from pypdf import PdfReader


def load_uploaded_file(uploaded_file):
    extension = uploaded_file.name.rsplit(".", 1)[-1].lower()
    content = uploaded_file.getvalue()

    if extension == "pdf":
        text = extract_pdf_text(content)
    elif extension == "docx":
        text = extract_docx_text(content)
    elif extension in {"txt", "md"}:
        text = extract_plain_text(content)
    else:
        raise ValueError("지원하지 않는 파일 형식입니다.")

    return {
        "name": uploaded_file.name,
        "type": extension,
        "text": normalize_text(text),
    }


def extract_pdf_text(content):
    reader = PdfReader(BytesIO(content))
    pages = []
    for page in reader.pages:
        pages.append(page.extract_text() or "")
    return "\n".join(pages)


def extract_docx_text(content):
    document = Document(BytesIO(content))
    paragraphs = [paragraph.text for paragraph in document.paragraphs]
    return "\n".join(paragraphs)


def extract_plain_text(content):
    for encoding in ("utf-8", "cp949", "euc-kr"):
        try:
            return content.decode(encoding)
        except UnicodeDecodeError:
            continue
    return content.decode("utf-8", errors="ignore")


def normalize_text(text):
    lines = [line.strip() for line in text.splitlines()]
    return "\n".join(line for line in lines if line)
