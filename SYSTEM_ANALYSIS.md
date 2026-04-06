# 🧠 My Second Brain 시스템 분석

## 📊 전체 아키텍처

```
Discord ──→ bot.py ──→ Google Drive Vault ──→ weekly_review.py ──→ Insights
  (메시지)    (자동분류)    (markdown 저장)      (조직화)           (리포트)
                                    ↓
                              dashboard.html
                             (시각화 & 열람)
```

---

## 🤖 1. bot.py (Discord 봇)

### 목적
- Discord 채팅을 자동으로 캡처
- AI로 태그 분류 (13개 태그)
- 유형별로 다른 파일에 저장

### 실행 방법
```powershell
python D:\my-project\bot.py
```

### 입력 & 출력

| 입력 | 처리 | 출력 |
|------|------|------|
| 이미지 메시지 | `handle_image_message()` | about-me.md (외모 관련) |
| URL 링크 | `handle_url_message()` | bookmarks.md |
| "#운동" + "1시간" | `handle_exercise_message()` | cycles-exercise.md |
| 여러 줄 텍스트 | `handle_multiline_message()` | ↓ |
| 단순 텍스트 | `handle_text_message()` | inbox.md (AI 태그로) |

### 상세 프로세스

```
1️⃣ on_message() 트리거
   ↓
2️⃣ 메시지 유형 판단
   ├─ 이미지 있음?        → handle_image_message()
   ├─ 여러 줄?           → parse_lines() → handle_multiline_message()
   ├─ URL 포함?          → handle_url_message()
   ├─ 운동 키워드?        → handle_exercise_message()
   └─ 기타 텍스트        → handle_text_message()
   ↓
3️⃣ AI 태그 분류 (Claude API)
   classify_tags() 호출 → 13개 태그 중 선택
   ↓
4️⃣ 파일에 저장
   Tag 기반 라우팅:
   - #외모/#패션 → about-me.md
   - #건강 → journal.md
   - #운동/#필라테스/#테니스 → cycles-exercise.md
   - #북마크 → bookmarks.md
   - #업무/#돈 → work.md
   - 기타 → inbox.md (분류 안 됨)
   ↓
5️⃣ Discord 반응 표시
   ✅ (성공) 또는 ❌ (실패)
```

### 핵심 기능

**다중 줄 처리:**
```
입력:
오늘 장 종료시 시황 정리
https://example.com
필라테스 1시간

처리: parse_lines() → 각 줄을 독립 항목으로 분해
출력: 3개 항목 각각 저장
```

**자동 채널 처리:**
- VAULT_CHANNEL_ID 채널에서는 @mention 없이도 자동 처리
- 다른 채널에서는 bot 멘션 필요

### 의존성
```
discord.py (2.3.0+)      - Discord API
anthropic (0.20.0+)      - Claude API (태그 분류)
beautifulsoup4 (4.12.0+) - 메타데이터 추출
requests (2.31.0+)       - HTTP 요청
aiohttp (3.9.0+)         - 비동기 HTTP
python-dotenv (1.0.0+)   - 환경변수 로드
```

---

## 📅 2. weekly_review.py (주간 정리)

### 목적
- **Inbox 정리**: inbox.md의 미분류 항목을 알맞은 파일로 이동
- **운동 리포트**: 주간 운동 통계 생성

### 실행 방법

| 방식 | 명령어 | 설명 |
|------|--------|------|
| **지금 실행** | `python weekly_review.py --run-now` | 즉시 실행 (schedule 라이브러리 불필요) |
| **자동 스케줄** | `python weekly_review.py --schedule` | 매주 일요일 23:00 자동 실행 (schedule 필요) |
| **기본값** | `python weekly_review.py` | 스케줄 모드 (현재는 schedule 라이브러리 에러) |

### 입력 & 출력

| 단계 | 입력 | 출력 |
|------|------|------|
| 분류 | inbox.md (미분류) | about-me.md, journal.md, cycles-exercise.md, bookmarks.md, work.md |
| 리포트 | cycles-exercise.md (운동 기록) | insights.md (주간 운동 통계) |

### 상세 프로세스

```
1️⃣ classify_inbox() - Inbox 분류
   ├─ inbox.md 읽기
   ├─ 각 엔트리 파싱 (## 2026-04-06 HH:MM #태그 형식)
   │
   ├─ #외모/#패션 → about-me.md의 적절한 섹션에 추가
   ├─ #건강 → journal.md에 추가
   ├─ #운동/#필라테스/#테니스 → cycles-exercise.md 테이블에 추가
   │   (중복 방지: 날짜 기반 확인)
   │
   ├─ #북마크 → bookmarks.md에 추가
   │   (중복 방지: URL 기반 확인)
   │
   ├─ #업무/#돈 → work.md에 추가
   │
   └─ (이동 완료 후 inbox에서 삭제)
   ↓
2️⃣ generate_exercise_report() - 운동 리포트
   ├─ cycles-exercise.md 읽기
   ├─ 이번 주 데이터만 필터링
   │   (월요일 ~ 일요일)
   │
   ├─ 3개월 데이터 분석:
   │   - 이번 주: 필라테스/테니스 횟수
   │   - 지난 주: 비교 (전주 대비 증감)
   │   - 이번 달: 누적 횟수
   │
   ├─ 리포트 생성:
   │   ```
   │   ## 2026년 4월 2주차 운동 리포트 (04/07 ~ 04/13)
   │   필라테스: 2회 (목표 2회 — ✓ 달성)
   │   테니스: 1회 (목표 1회 — ✓ 달성)
   │   합계: 3회 | 전주 대비: +1 | 이달 누적: 8회
   │   ```
   │
   └─ insights.md 상단에 prepend (최신순)
   ↓
3️⃣ 로그 저장
   logs/weekly_{YYYY-MM-DD}.log
```

### 핵심 기능

**중복 방지:**
```python
# URL 기반 중복 체크 (북마크)
if url in existing_bookmarks:
    skip()

# 날짜 기반 중복 체크 (운동)
if date in existing_dates:
    skip()
```

**태그 라우팅:**
```
inbox.md 예시:
## 2026-04-06 14:23 #외모
더샘 컨실러 펜슬 구매

↓ classify_inbox()로 처리 ↓

about-me.md:
## #외모
- 더샘 컨실러 펜슬 구매
```

### 의존성
```
schedule (1.2.0+) - 자동 스케줄 (선택사항, --run-now는 불필요)
pathlib            - 파일 경로 (표준)
logging            - 로깅 (표준)
datetime           - 날짜 처리 (표준)
re                 - 정규표현식 (표준)
```

---

## 🎨 3. dashboard.html (시각화)

### 목적
- Vault 데이터를 웹으로 시각화
- 한눈에 핵심 지표 확인
- 상세 정보 클릭해서 확인

### 실행 방법
```
1️⃣ 브라우저에서 열기
   G:\내 드라이브\my-second-brain\dashboard.html

2️⃣ "📁 폴더 선택" 클릭
   Google Drive의 my-second-brain 폴더 선택

3️⃣ 데이터 자동 로드 & 표시
```

### 입력 & 출력

| 섹션 | 입력 파일 | 표시 내용 |
|------|----------|----------|
| **📝 오늘 알아낸 것** | journal.md | 오늘 기록만 (시간, 태그, 내용) |
| **🔄 주기 관리** | cycles.md | 다음 예정, 남은 일, 상태, 메모 |
| **💪 운동 현황** | cycles-exercise.md | 이번 주 필라테스/테니스 진행도 |
| **👤 나에 관한 지식** | about-me.md | 외모, 패션, 건강 등 섹션별 정보 |
| **📋 할 일** | todo.md | Now/Next/Done 분류 |
| **🔖 최근 북마크** | bookmarks.md | 최근 3개 (URL, 요약, 태그) |
| **📥 이번 주 Inbox** | inbox.md | 수집 개수, 태그 분포 |

### 상세 프로세스

```
1️⃣ File System Access API 권한 요청
   "📁 폴더 선택" → showDirectoryPicker()
   ↓ (IndexedDB에 저장)

2️⃣ parseAll() - 모든 파일 파싱
   ├─ parseJournal()      → 오늘 데이터
   ├─ parseCycles()       → 주기 관리
   ├─ parseExercise()     → 이번 주 운동
   ├─ parseAboutMe()      → 섹션별 정보
   ├─ parseTodo()         → 할일 분류
   ├─ parseBookmarks()    → 최근 3개
   └─ parseInbox()        → 주간 통계
   ↓

3️⃣ 렌더링 (각 섹션별)
   ├─ renderJournal()     → HTML 생성
   ├─ renderCycles()      → 상태 배지 적용
   ├─ renderExercise()    → 진행도 바 표시
   ├─ renderAboutMe()     → 카테고리별 정렬
   ├─ renderTodo()        → Now/Next/Done 분류
   ├─ renderBookmarks()   → 최근순 정렬
   └─ renderInbox()       → 통계 차트
   ↓

4️⃣ 지표 업데이트
   updateMetricsAsync()
   ├─ 진행 중 할일 개수
   ├─ 북마크 수
   ├─ 이번 주 기록
   ├─ 주기 임박 건수
   └─ 이번 주 운동 횟수
   ↓

5️⃣ 사용자 상호작용
   클릭 → openModal() → 상세 정보 표시
   - 모달 외부 클릭 → 닫힘
   - X 버튼 클릭 → 닫힘
```

### 클릭 기능

| 항목 | 표시 내용 |
|------|----------|
| **Journal 항목** | 시간, 태그, 전체 내용 |
| **Cycle 항목** | 이름, 다음 날짜, 남은 일, 메모 |
| **Todo 항목** | 상태 (Now/Next/Done), 내용 |
| **About-me 카드** | 태그, 모든 항목 |
| **Bookmark** | URL, 요약, 태그들 |

### 의존성
```
File System Access API (브라우저)
IndexedDB (브라우저)
Vanilla JavaScript (외부 라이브러리 X)
```

---

## 🔄 전체 워크플로우

```
┌─────────────────────────────────────────────────────────┐
│                    Day-to-Day Flow                       │
└─────────────────────────────────────────────────────────┘

Discord 메시지 입력
         ↓
    bot.py 실행 (항상 대기)
         ↓
    메시지 유형 판단
         ↓
    AI 태그 분류 (Claude API)
         ↓
    Google Drive Vault에 저장
         ├─ about-me.md (외모)
         ├─ journal.md (건강)
         ├─ cycles-exercise.md (운동)
         ├─ bookmarks.md (URL)
         ├─ work.md (업무)
         └─ inbox.md (미분류)
         ↓
    Dashboard에서 실시간 확인 가능


┌─────────────────────────────────────────────────────────┐
│                Weekly Review Flow                       │
└─────────────────────────────────────────────────────────┘

매주 일요일 (또는 수동 실행)
         ↓
  python weekly_review.py --run-now
         ↓
  [1/2] inbox.md 분류
         ↓
    각 항목을 적절한 파일로 이동
    ├─ #외모 → about-me.md
    ├─ #건강 → journal.md
    ├─ #운동 → cycles-exercise.md
    ├─ #북마크 → bookmarks.md
    └─ #업무 → work.md
         ↓
  [2/2] 운동 리포트 생성
         ↓
    주간 통계 계산
    (필라테스, 테니스 횟수, 달성 여부)
         ↓
    insights.md 상단에 추가
         ↓
  Dashboard 새로고침 → 최신 리포트 표시
```

---

## 📋 파일 구조

```
Google Drive (G:\내 드라이브\my-second-brain)
├── dashboard/
│   ├── inbox.md           ← bot.py가 쓰기 (분류 안 된 항목)
│   ├── todo.md            ← 사용자 관리 (Now/Next/Done)
│   ├── bookmarks.md       ← bot.py 또는 weekly_review.py가 쓰기
│   └── work.md            ← weekly_review.py가 쓰기
│
├── personal/
│   ├── journal.md         ← bot.py 또는 weekly_review.py가 쓰기
│   ├── cycles.md          ← 사용자 관리 (다음 날짜)
│   ├── cycles-exercise.md ← bot.py 또는 weekly_review.py가 쓰기
│   ├── about-me.md        ← bot.py 또는 weekly_review.py가 쓰기
│   └── insights.md        ← weekly_review.py가 쓰기 (운동 리포트)
│
├── dashboard.html         ← 브라우저에서 열기
└── logs/
    └── weekly_*.log       ← weekly_review.py 로그
```

---

## 🚀 시작하기

### 1️⃣ 봇 실행 (항상)
```powershell
python D:\my-project\bot.py
```
→ Discord에서 메시지 보내기 시작

### 2️⃣ 대시보드 열기
```
브라우저 → G:\내 드라이브\my-second-brain\dashboard.html
"📁 폴더 선택" → my-second-brain 폴더 선택
```

### 3️⃣ 주간 정리 (필요할 때)
```powershell
python D:\my-project\weekly_review.py --run-now
```

### 4️⃣ 대시보드 새로고침
```
버튼 → "🔄 새로고침" 클릭
```

---

## 🎯 핵심 정리

| 요소 | 목적 | 입력 | 출력 | 주기 |
|------|------|------|------|------|
| **bot.py** | 자동 캡처 & 분류 | Discord 메시지 | Vault 파일 | 실시간 |
| **weekly_review.py** | 정리 & 리포트 | inbox.md | 분류된 파일 + 리포트 | 주 1회 |
| **dashboard.html** | 시각화 & 열람 | Vault 파일 | 웹 UI | 수동 |
