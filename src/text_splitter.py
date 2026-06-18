def split_documents(documents, chunk_size=800, overlap=150):
    chunks = []

    for document in documents:
        text = document["text"]
        for index, chunk_text in enumerate(split_text(text, chunk_size, overlap), start=1):
            chunks.append(
                {
                    "document_name": document["name"],
                    "document_type": document["type"],
                    "chunk_index": index,
                    "text": chunk_text,
                }
            )

    return chunks


def split_text(text, chunk_size=800, overlap=150):
    if chunk_size <= overlap:
        raise ValueError("chunk_size는 overlap보다 커야 합니다.")

    text = text.strip()
    if not text:
        return []

    chunks = []
    start = 0

    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end == len(text):
            break
        start = end - overlap

    return chunks
