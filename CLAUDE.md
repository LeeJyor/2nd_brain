# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

---

## 📋 프로젝트 구조

```
my-project/
├── ghostdeck_v2/           ← 🎯 메인 프로젝트 (현재 활발히 개발 중)
│   ├── CLAUDE.md           ← 상세 개발 규칙
│   ├── README.md
│   ├── requirements.txt
│   ├── app.py              (FastAPI 서버)
│   ├── file_parser.py      (PDF/DOCX 파싱)
│   ├── claude_api.py       (AI 백엔드: Anthropic/Ollama)
│   ├── pptx_builder.py     (슬라이드 생성)
│   ├── color_theme.py      (컬러 팔레트 관리)
│   ├── config.py           (설정)
│   ├── static/index.html   (프론트엔드)
│   └── output/             (생성 파일)
│
├── rfp_ghostdeck/          ← 레거시 CLI/웹앱 (유지보수 모드)
│   ├── README.md
│   ├── requirements.txt
│   ├── rfp_ghostdeck.py    (CLI 진입점)
│   └── app.py              (웹 UI)
│
├── skills/
│   └── stock-report/       ← 주식 분석 보고서 생성 스킬
│       ├── SKILL.md        (스킬 명세)
│       ├── scripts/
│       │   ├── fetch_stock_data.py
│       │   └── generate_report.py
│       └── assets/
│           └── report_template.html
│
├── requirements-stock.txt  (stock-report 스킬 의존성)
└── CLAUDE.md               (이 파일)
```

---

## 🎯 각 프로젝트 개요

### 1. GhostDeck v2 (메인)
**목적**: RFP 파일 → AI 분석 → 제안서 목차 → PPTX 고스트덱 자동 생성

**특징**:
- 🌐 웹 UI (Vanilla JS, 외부 라이브러리 없음)
- ☁️ Cloud 모드 (Anthropic API) 또는 🔒 Local 모드 (Ollama) 선택 실행
- 컬러 팔레트 6종 + 커스텀 지원
- SSE 기반 실시간 진행률 표시
- 목차 UI 편집 (드래그, 추가/삭제, 인라인 제목 수정)

**기술 스택**:
- Backend: FastAPI
- Frontend: Vanilla JS (단일 index.html)
- AI: Anthropic Claude API or Ollama (gemma3)
- PPTX: python-pptx

**개발 시 주의**:
- 자세한 규칙은 `ghostdeck_v2/CLAUDE.md` 참조
- AI 백엔드 분기는 `claude_api.py`에만 구현
- 모든 함수는 타입 힌트 필수
- API 키는 반드시 환경변수 사용

---

### 2. RFP GhostDeck (레거시)
**상태**: 유지보수 모드 (활발한 개발 종료)

**특징**:
- CLI 기반 목차 대화형 편집
- 웹 UI도 제공

**참고**: 새로운 기능은 `ghostdeck_v2/`에서 개발하세요.

---

### 3. Stock Report Skill
**목적**: 한국 주식 종목 → 실시간 시장 데이터 + 뉴스 → HTML/MD 분석 보고서 생성

**특징**:
- KRX 시장 데이터 (yfinance + pykrx)
- Brave Search MCP로 최신 뉴스 수집
- 6개월 주가 차트, 핵심 지표 카드, SWOT 분석
- HTML 우선, 실패 시 Markdown 대체

**개발**: `skills/stock-report/` 디렉토리에서 독립적으로 작업

---

## 🛠️ 개발 환경 설정

### 1. Python 3.10+ 필수

### 2. 프로젝트별 의존성 설치

#### GhostDeck v2 (메인)
```powershell
cd D:\my-project\ghostdeck_v2
pip install -r requirements.txt
```

#### RFP GhostDeck (레거시)
```powershell
cd D:\my-project\rfp_ghostdeck
pip install -r requirements.txt
```

#### Stock Report Skill
```powershell
# 프로젝트 루트에서
pip install -r requirements-stock.txt
```

---

## 🚀 실행 명령어

### GhostDeck v2 (메인)

#### Cloud 모드 (Anthropic API)
```powershell
cd D:\my-project\ghostdeck_v2
$env:AI_BACKEND = "anthropic"
$env:ANTHROPIC_API_KEY = "sk-ant-..."
uvicorn app:app --reload --port 8000
```
➜ http://localhost:8000

#### Local 모드 (Ollama)
```powershell
# 터미널 1: Ollama 서버 시작 (먼저 실행!)
ollama serve

# 터미널 2: 앱 실행
cd D:\my-project\ghostdeck_v2
$env:AI_BACKEND = "ollama"
uvicorn app:app --reload --port 8000
```
➜ http://localhost:8000

**참고**: Ollama 모델 초기화 (일회)
```powershell
ollama pull gemma3:12b  # RAM 12GB 이상 권장
# 또는
ollama pull gemma3:4b   # RAM 8GB인 경우 (품질 낮음)
```

### RFP GhostDeck (레거시)

#### CLI 모드
```powershell
cd D:\my-project\rfp_ghostdeck
$env:ANTHROPIC_API_KEY = "sk-ant-..."
python rfp_ghostdeck.py --input "filename.pdf"
```

#### 웹 UI 모드
```powershell
cd D:\my-project\rfp_ghostdeck
$env:ANTHROPIC_API_KEY = "sk-ant-..."
uvicorn app:app --reload --port 8000
```

---

## 📝 주요 파일과 역할

### GhostDeck v2 파일 역할

| 파일 | 역할 |
|------|------|
| `app.py` | FastAPI 엔드포인트 관리 |
| `file_parser.py` | PDF/DOCX → 텍스트 추출 |
| `claude_api.py` | AI 호출 (Anthropic/Ollama 분기) |
| `pptx_builder.py` | 슬라이드 생성 |
| `color_theme.py` | 컬러 팔레트 → PPTX 테마 변환 |
| `config.py` | 환경변수 및 설정값 |
| `static/index.html` | 전체 프론트엔드 (단일 파일) |

### API 엔드포인트 (GhostDeck v2)

| 메서드 | 경로 | 설명 |
|--------|------|------|
| GET | `/` | index.html 서빙 |
| GET | `/health` | 헬스 체크 |
| GET | `/config` | AI 백엔드/모델 정보 |
| POST | `/analyze` | RFP 파일 분석 (SSE) |
| POST | `/outline` | 목차 생성 (SSE) |
| POST | `/generate` | PPTX 생성 (SSE) |
| GET | `/download/{filename}` | PPTX 다운로드 |

---

## 🔗 크로스 프로젝트 가이드

### GhostDeck v2 개발 시
- 상세 규칙은 `ghostdeck_v2/CLAUDE.md` 참조
- 고정 함수 시그니처 변경 금지
- SSE 응답 형식 통일
- JSON 파싱 재시도 로직 준수

### RFP GhostDeck 개발 시
- 레거시 모드 (유지보수만)
- 새로운 기능은 `ghostdeck_v2/`에 추가

### Stock Report Skill 개발 시
- `skills/stock-report/SKILL.md` 참조
- 스크립트 기반 워크플로우 준수
- 보고서 하단에 면책 문구 반드시 포함

---

## 💾 환경변수 정리

| 변수 | 기본값 | 설명 |
|------|--------|------|
| `AI_BACKEND` | - | `"anthropic"` 또는 `"ollama"` |
| `ANTHROPIC_API_KEY` | - | Claude API 키 |
| `OLLAMA_MODEL` | `gemma3:12b` | Ollama 모델 이름 |
| `OLLAMA_HOST` | `http://localhost:11434` | Ollama 서버 주소 |

---

## 📂 출력 파일

### GhostDeck v2
```
ghostdeck_v2/output/{날짜}_{사업명}_ghostdeck.pptx
```

### RFP GhostDeck
```
rfp_ghostdeck/output/
  ├── rfp_analysis.json
  ├── outline.json
  ├── {사업명}_ghostdeck.pptx
  └── api_error.log (오류 시)
```

### Stock Report
```
stock-reports/{회사명}_{YYYY-MM-DD}.html (또는 .md)
```

---

## ⚡ 빠른 시작

```powershell
# 1. GhostDeck v2 시작 (추천)
cd D:\my-project\ghostdeck_v2
pip install -r requirements.txt
$env:AI_BACKEND = "anthropic"
$env:ANTHROPIC_API_KEY = "sk-ant-..."
uvicorn app:app --reload --port 8000
# 브라우저: http://localhost:8000

# 2. 또는 로컬 모드 (Ollama)
ollama serve  # 터미널 1
# 터미널 2:
$env:AI_BACKEND = "ollama"
uvicorn app:app --reload --port 8000
```

---

## 📖 추가 리소스

- `ghostdeck_v2/CLAUDE.md` — GhostDeck v2 상세 개발 규칙
- `ghostdeck_v2/README.md` — 기능 및 사용 설명서
- `rfp_ghostdeck/README.md` — RFP GhostDeck 레거시 문서
- `skills/stock-report/SKILL.md` — 주식 분석 스킬 명세
