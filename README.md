# 사내문서 RAG 챗봇

Streamlit으로 만든 로컬 실행용 사내문서 RAG 챗봇입니다.

API 키가 없어도 업로드한 문서를 검색해서 관련 문서 조각을 보여줍니다. API 키가 있으면 검색 결과를 바탕으로 AI 답변까지 생성합니다.

## 1. 로컬 실행 방법

PowerShell에서 프로젝트 폴더로 이동합니다.

```powershell
cd C:\Users\902_10\Desktop\codex
```

가상환경을 만듭니다.

```powershell
python -m venv .venv
```

가상환경을 실행합니다.

```powershell
.\.venv\Scripts\Activate.ps1
```

필요한 패키지를 설치합니다.

```powershell
pip install -r requirements.txt
```

Streamlit 앱을 실행합니다.

```powershell
streamlit run app.py
```

브라우저가 열리면 왼쪽 사이드바에서 문서를 업로드하고 질문을 입력합니다.

## 2. API 키 없이 사용하는 방법

별도 설정 없이 실행하면 검색 결과만 표시됩니다.

이 상태에서도 가능한 기능은 다음과 같습니다.

- 문서 업로드
- 질문 입력
- 관련 문서 조각 검색
- 검색 근거 확인

## 3. Gemini API 키 설정 방법

AI 답변까지 사용하려면 `.streamlit/secrets.toml` 파일을 만듭니다.

```toml
GEMINI_API_KEY = "실제_Gemini_API_키"
```

또는 앱 왼쪽 사이드바의 `Gemini API 키` 입력칸에 키를 입력하고 `키 저장` 버튼을 누르면 `.streamlit/secrets.toml` 파일에 저장됩니다.

주의: `.streamlit/secrets.toml` 파일은 GitHub에 올리면 안 됩니다. 이 프로젝트의 `.gitignore`에 이미 제외 처리되어 있습니다.

AI 답변 모델은 코드에 고정된 `gemini-2.5-flash`를 사용합니다. 화면에서 모델을 선택하는 기능은 없습니다.

## 4. 지원 파일 형식

- PDF
- DOCX
- TXT
- MD

## 5. GitHub 업로드 전 확인

아래 파일은 GitHub에 올리지 않습니다.

- `.streamlit/secrets.toml`
- `.env`
- 실제 사내문서 파일

GitHub에는 코드와 예시 설정 파일만 올립니다.

## 6. Streamlit Community Cloud 배포

1. 이 프로젝트를 GitHub 저장소에 업로드합니다.
2. Streamlit Community Cloud에서 새 앱을 만듭니다.
3. GitHub 저장소를 연결합니다.
4. Main file path를 `app.py`로 설정합니다.
5. AI 답변을 사용할 경우 Streamlit Cloud의 Secrets 메뉴에 아래 값을 입력합니다.

```toml
GEMINI_API_KEY = "실제_Gemini_API_키"
```

API 키를 입력하지 않아도 문서 검색 기능은 동작합니다.
