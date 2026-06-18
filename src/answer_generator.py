GEMINI_MODEL = "gemini-2.5-flash"


def get_api_key(read_secret):
    return read_secret("GEMINI_API_KEY")


def generate_answer(question, search_results, api_key):
    try:
        from google import genai
    except ImportError:
        return "Google Gen AI 패키지가 설치되어 있지 않아 검색 결과만 표시합니다."

    context = build_context(search_results)
    prompt = (
        "아래 사내문서 검색 결과만 근거로 한국어로 답변하세요.\n"
        "문서에 없는 내용은 추측하지 말고 모른다고 답하세요.\n\n"
        f"질문:\n{question}\n\n"
        f"검색 결과:\n{context}"
    )

    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt,
        )
        return response.text
    except Exception as exc:
        return f"AI 답변 생성 중 오류가 발생했습니다. 검색 결과만 확인해 주세요.\n\n오류: {exc}"


def build_context(search_results):
    blocks = []
    for result in search_results:
        blocks.append(
            "[문서: {document_name}, 조각: {chunk_index}, 관련도: {score:.3f}]\n{text}".format(
                **result
            )
        )
    return "\n\n".join(blocks)
