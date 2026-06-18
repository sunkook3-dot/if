from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def search_chunks(question, chunks, top_k=5):
    if not question.strip() or not chunks:
        return []

    texts = [chunk["text"] for chunk in chunks]
    vectorizer = TfidfVectorizer(
        analyzer="char_wb",
        ngram_range=(2, 5),
        max_features=50000,
    )

    matrix = vectorizer.fit_transform(texts)
    question_vector = vectorizer.transform([question])
    scores = cosine_similarity(question_vector, matrix).flatten()

    ranked_indexes = scores.argsort()[::-1][:top_k]
    results = []

    for index in ranked_indexes:
        score = float(scores[index])
        if score <= 0:
            continue
        result = dict(chunks[index])
        result["score"] = score
        results.append(result)

    return results
