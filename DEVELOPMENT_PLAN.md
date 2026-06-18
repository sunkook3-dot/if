# 사내문서 RAG 챗봇 개발 계획

작성일: 2026-06-18

## 1. 목표

Streamlit으로 로컬에서 먼저 실행 가능한 사내문서 RAG 챗봇을 만든다.

초기 버전의 핵심 목표는 다음과 같다.

- 사용자가 문서를 업로드할 수 있다.
- 사용자가 질문을 입력할 수 있다.
- API 키가 없어도 업로드한 문서에서 관련 검색 결과를 볼 수 있다.
- Gemini API 키가 있으면 검색 결과를 바탕으로 AI 답변까지 생성할 수 있다.
- 로컬 PC에서 `streamlit run app.py`로 동작을 확인한다.
- 이후 GitHub에 업로드하고 Streamlit Community Cloud에서 운영할 수 있게 준비한다.

## 2. 초보자용 개념 정리

RAG는 "검색해서 찾은 문서를 참고해 답변을 만드는 방식"이다.

이 프로젝트에서는 아래 순서로 동작한다.

1. 사용자가 PDF, DOCX, TXT, Markdown 문서를 업로드한다.
2. 앱이 문서에서 텍스트를 읽어 온다.
3. 긴 문서를 작은 조각으로 나눈다.
4. 사용자가 질문을 입력한다.
5. 질문과 관련 있는 문서 조각을 검색한다.
6. API 키가 없으면 검색 결과만 보여준다.
7. Gemini API 키가 있으면 검색 결과를 참고해서 AI 답변을 만든다.

처음부터 복잡한 벡터 데이터베이스를 붙이지 않고, API 키 없이도 동작하는 TF-IDF 검색부터 구현한다. 나중에 필요하면 FAISS, Chroma 같은 벡터 검색으로 확장한다.

## 3. 1차 구현 범위

### 포함할 기능

- Streamlit 웹 화면
- 문서 업로드
- 질문 입력
- 업로드한 문서 목록 표시
- PDF, DOCX, TXT, MD 텍스트 추출
- 문서 조각 나누기
- 질문과 관련 있는 문서 조각 검색
- 검색 결과 표시
- API 키 존재 여부 감지
- Gemini API 키가 있을 때만 AI 답변 생성
- 로컬 실행 안내
- GitHub 및 Streamlit Cloud 배포 준비 파일

### 1차 버전에서 제외할 기능

- 로그인
- 사용자별 권한 관리
- 사내 SSO 연동
- 관리자 페이지
- 문서 영구 저장소
- 대용량 문서용 벡터 데이터베이스
- 사용량 통계
- 고급 보안 정책

이 기능들은 운영 단계에서 필요성이 확인되면 추가한다.

## 4. 추천 기술 구성

### 기본 앱

- Python
- Streamlit

### 문서 처리

- PDF: `pypdf`
- DOCX: `python-docx`
- TXT, MD: Python 기본 텍스트 처리

### API 키 없는 검색

- `scikit-learn`
- `TfidfVectorizer`
- 질문과 문서 조각의 유사도를 계산해서 관련 문서 조각을 찾는다.
- 이 방식은 Gemini API 키가 없어도 작동한다.

### Gemini API 키 있는 답변 생성

- Gemini API를 선택 기능으로 사용한다.
- AI 답변 모델은 `gemini-2.5-flash`를 사용한다.
- 화면에서는 모델을 선택하지 않고 코드에 저장된 모델을 그대로 사용한다.
- API 키가 없으면 AI 답변 생성은 건너뛰고 검색 결과만 보여준다.
- API 키는 코드에 직접 쓰지 않고 `.streamlit/secrets.toml`, Streamlit Cloud secrets 또는 환경 변수로 관리한다.
- 로컬에서는 사이드바에서 입력한 API 키를 `.streamlit/secrets.toml` 파일에 저장할 수 있다.

## 5. 화면 구성 계획

### 사이드바

- 문서 업로드 영역
- 업로드 가능한 파일 형식 안내
- 업로드된 문서 개수 표시
- 검색 결과 개수 선택
- API 키 상태 표시
- 현재 사용 모델 표시
- Gemini API 키 파일 저장

### 메인 화면

- 제목: 사내문서 RAG 챗봇
- 질문 입력창
- 답변 표시 영역
- 검색 근거 표시 영역

### 검색 근거 표시 방식

각 검색 결과에는 아래 정보를 보여준다.

- 문서명
- 관련도 점수
- 문서 조각 미리보기

API 키가 없어도 이 검색 근거 영역은 반드시 보여준다.

## 6. 예상 파일 구조

```text
rag-chatbot/
  app.py
  requirements.txt
  README.md
  DEVELOPMENT_PLAN.md
  .gitignore
  .streamlit/
    secrets.toml.example
  src/
    document_loader.py
    text_splitter.py
    retriever.py
    answer_generator.py
```

### 파일 역할

- `app.py`: Streamlit 화면과 전체 흐름
- `src/document_loader.py`: 업로드한 문서에서 텍스트 추출
- `src/text_splitter.py`: 긴 문서를 검색 가능한 작은 조각으로 분리
- `src/retriever.py`: 질문과 관련 있는 문서 조각 검색
- `src/answer_generator.py`: Gemini API 키가 있을 때 AI 답변 생성
- `requirements.txt`: 설치해야 할 Python 패키지 목록
- `README.md`: 로컬 실행 방법과 배포 방법
- `.streamlit/secrets.toml.example`: API 키 설정 예시
- `.gitignore`: API 키와 불필요한 파일이 GitHub에 올라가지 않도록 제외

## 7. 단계별 개발 계획

### 1단계: 프로젝트 뼈대 만들기

- 기본 파일과 폴더 생성
- 필요한 패키지 목록 정리
- Streamlit 빈 화면 실행 확인

완료 기준:

- `streamlit run app.py` 명령으로 앱 화면이 열린다.

### 2단계: 문서 업로드 기능

- `st.file_uploader`로 파일 업로드 UI 추가
- 여러 파일 업로드 지원
- PDF, DOCX, TXT, MD 우선 지원
- 업로드된 파일명 표시

완료 기준:

- 사용자가 문서를 올리면 화면에 파일 목록이 보인다.

### 3단계: 텍스트 추출 기능

- 파일 형식별 텍스트 추출 함수 작성
- 읽을 수 없는 파일은 친절한 오류 메시지 표시
- 추출된 텍스트 길이와 문서 상태 확인

완료 기준:

- 업로드한 문서의 텍스트를 앱 내부에서 사용할 수 있다.

### 4단계: 문서 조각 나누기

- 긴 문서를 검색하기 좋은 크기로 나눈다.
- 기본값은 약 800자 단위, 150자 겹침으로 시작한다.
- 각 조각에 문서명과 조각 번호를 붙인다.

완료 기준:

- 업로드한 문서가 여러 개의 검색 가능한 조각으로 변환된다.

### 5단계: API 키 없는 검색 기능

- TF-IDF 검색 구현
- 질문 입력 시 관련 문서 조각 상위 N개 검색
- 검색 결과를 화면에 표시

완료 기준:

- API 키가 없어도 질문을 입력하면 관련 문서 조각이 나온다.

### 6단계: 선택형 AI 답변 기능

- Gemini API 키가 있으면 검색 결과를 바탕으로 AI 답변 생성
- API 키가 없으면 "검색 결과만 표시 중" 상태로 동작
- 답변 아래에 검색 근거를 함께 표시

완료 기준:

- API 키가 없어도 앱이 멈추지 않는다.
- Gemini API 키가 있으면 자연어 답변이 생성된다.

### 7단계: 로컬 실행 문서화

- Python 설치 확인 방법 작성
- 가상환경 생성 방법 작성
- 패키지 설치 방법 작성
- Streamlit 실행 방법 작성

완료 기준:

- README만 보고 로컬에서 실행할 수 있다.

### 8단계: GitHub 업로드 준비

- `.gitignore` 작성
- API 키가 GitHub에 올라가지 않도록 안내
- 샘플 secrets 파일만 제공

완료 기준:

- 민감정보 없이 GitHub에 업로드할 수 있다.

### 9단계: Streamlit Community Cloud 배포 준비

- GitHub 저장소 연결 방법 정리
- 진입 파일을 `app.py`로 지정
- `requirements.txt` 기반 설치 확인
- 운영용 API 키는 Streamlit Cloud secrets에 입력하도록 안내

완료 기준:

- GitHub 저장소 기준으로 Streamlit Cloud에서 앱을 실행할 수 있다.

## 8. API 키 없는 동작 원칙

이 프로젝트에서 가장 중요한 원칙은 "API 키가 없어도 검색은 된다"이다.

| 상태 | 동작 |
| --- | --- |
| API 키 없음 | 문서 업로드, 질문 입력, 검색 결과 표시 |
| Gemini API 키 있음 | 검색 결과 표시 + AI 답변 생성 |
| 문서 없음 | 문서를 먼저 업로드하라는 안내 |
| 질문 없음 | 질문 입력 대기 |
| 검색 결과 없음 | 관련 문서를 찾지 못했다는 안내 |

## 9. 보안 주의사항

사내문서를 다루므로 아래 내용을 지킨다.

- API 키를 코드에 직접 적지 않는다.
- API 키를 GitHub에 올리지 않는다.
- `.streamlit/secrets.toml`은 `.gitignore`에 넣는다.
- Streamlit Cloud에서는 secrets 메뉴에 API 키를 등록한다.
- 실제 사내문서를 공개 GitHub 저장소에 올리지 않는다.
- 초기 버전은 업로드 문서를 메모리에서만 처리하고 저장하지 않는다.

## 10. 개발 전 확인할 질문

개발 전에 아래 내용을 정하면 좋다.

- 우선 지원할 문서 형식은 PDF, DOCX, TXT, MD면 충분한가?
- 한 번에 업로드할 문서 크기는 어느 정도인가?
- 사내문서를 외부 LLM API로 전송해도 되는가?
- 운영 시 로그인이나 접근 제한이 필요한가?
- Streamlit Community Cloud를 사용할지, 사내 서버에 배포할지 확정됐는가?

초기 개발은 위 질문이 모두 확정되지 않아도 진행할 수 있다. 다만 실제 운영 전에는 보안과 문서 반출 정책을 반드시 확인해야 한다.

## 11. 향후 확장 계획

초기 버전이 안정적으로 동작하면 아래 기능을 추가할 수 있다.

- FAISS 또는 Chroma 기반 벡터 검색
- 문서별 필터 검색
- PDF 페이지 번호 표시
- 답변 출처 번호 표시
- 업로드 문서 저장
- 관리자용 문서 관리 화면
- 사용자 인증
- 사내망 배포
- 답변 품질 평가 기능

## 12. 참고 공식 문서

- Streamlit `st.file_uploader`: https://docs.streamlit.io/develop/api-reference/widgets/st.file_uploader
- Streamlit `st.chat_input`: https://docs.streamlit.io/develop/api-reference/chat/st.chat_input
- Streamlit Community Cloud 배포: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app
