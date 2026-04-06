# 🧠 My Second Brain

Discord 메시지를 자동으로 캡처하고 Google Drive Vault에 저장 및 정리하는 개인 지식 관리 시스템입니다.

## 📊 주요 기능

### 🤖 Discord Bot (`bot.py`)
- **자동 캡처**: Discord 메시지를 실시간으로 수집
- **AI 태그 분류**: Claude API를 사용한 자동 태그 분류 (13개 태그)
- **다중 항목 처리**: 여러 줄 입력을 개별 항목으로 분해
- **지능형 라우팅**: 항목 유형별로 다른 파일에 저장
  - 이미지 → `about-me.md`
  - URL → `bookmarks.md`
  - 운동 → `cycles-exercise.md`
  - 미분류 → `inbox.md`

### 📅 주간 정리 (`weekly_review.py`)
- **자동 정리**: Inbox 항목을 적절한 파일로 이동
- **중복 방지**: URL/날짜 기반 중복 체크
- **운동 리포트**: 주간 운동 통계 생성
- **Windows 스케줄러**: 매주 일요일 23:00 자동 실행

### 🎨 대시보드 (`dashboard.html`)
- **실시간 동기화**: Google Drive Vault와 자동 동기화
- **인터랙티브 UI**:
  - 🔄 주기 관리: 초과/임박/양호 자동 정렬, 날짜 인라인 수정
  - 💪 운동 현황: 4주 미니 차트, 스트릭 표시, 이달 누적
  - 📥 Inbox: 태그별 필터링, "분류하기" 버튼
  - 📋 Todo/📝 Journal/🔖 Bookmarks: 클릭으로 상세 정보 모달
- **자동 새로고침**: 5분 주기 자동 업데이트, 실시간 표시
- **File System Access API**: 로컬 파일 읽기/쓰기

## 🚀 빠른 시작

### 1. 설정
```powershell
# 의존성 설치
pip install -r requirements.txt

# 환경 변수 설정
Copy-Item .env.example .env
# .env 파일 편집: DISCORD_TOKEN, ANTHROPIC_API_KEY 입력
```

### 2. Discord 봇 실행
```powershell
python bot.py
```

### 3. 대시보드 열기
```
브라우저: G:\내 드라이브\my-second-brain\dashboard.html
"📁 폴더 선택" → my-second-brain 폴더 선택
```

### 4. 주간 정리 (선택사항)
```powershell
# 수동 실행
python weekly_review.py --run-now

# 자동 실행 설정 (Windows 작업 스케줄러)
.\setup_scheduler.ps1
```

## 📋 파일 구조

```
my-project/
├── bot.py                    # Discord 봇 (메시지 캡처 + 분류)
├── weekly_review.py          # 주간 정리 스크립트
├── setup_scheduler.ps1       # Windows 작업 스케줄러 설정
├── requirements.txt          # Python 의존성
├── SYSTEM_ANALYSIS.md        # 시스템 분석 문서
├── SCHEDULER_SETUP.md        # 스케줄러 설정 가이드
└── .env.example              # 환경 변수 예시

Google Drive (G:\내 드라이브\my-second-brain)
├── dashboard/
│   ├── dashboard.html        # 웹 대시보드
│   ├── inbox.md              # 미분류 항목
│   ├── todo.md               # 할일 (Now/Next/Done)
│   ├── bookmarks.md          # 북마크
│   └── work.md               # 업무
├── personal/
│   ├── journal.md            # 일일 기록
│   ├── about-me.md           # 나에 관한 정보
│   ├── cycles.md             # 주기 관리
│   ├── cycles-exercise.md    # 운동 기록
│   └── insights.md           # 주간 운동 리포트
└── logs/
    └── weekly_*.log          # 정리 스크립트 로그
```

## 🔧 기술 스택

| 요소 | 기술 |
|------|------|
| **봇** | discord.py 2.3.0+ |
| **AI** | Anthropic Claude API |
| **스크래핑** | BeautifulSoup 4.12.0+ |
| **웹** | Vanilla HTML/CSS/JS (File System Access API) |
| **스토리지** | Google Drive (Markdown 파일) |
| **자동화** | Windows 작업 스케줄러 |

## 📖 상세 가이드

- **[SYSTEM_ANALYSIS.md](./SYSTEM_ANALYSIS.md)** - 전체 아키텍처 분석
- **[SCHEDULER_SETUP.md](./SCHEDULER_SETUP.md)** - 자동 실행 설정
- **[CLAUDE.md](./CLAUDE.md)** - 개발 규칙 및 구조

## 🎯 주요 기능 설명

### 다중 줄 입력 처리
Discord에 여러 줄 입력:
```
오늘 장 종료시 시황 정리
https://example.com
필라테스 1시간
더샘 컨실러 펜슬
```
→ 4개 항목 자동 분해 및 분류

### 자동 태그 분류
13개 태그 중 자동 선택:
```
#외모, #패션, #건강, #운동, #필라테스, #테니스,
#북마크, #업무, #돈, #미분류, ...
```

### 실시간 대시보드
- 자동 새로고침 (5분 주기)
- 클릭 가능한 모든 요소
- 인라인 편집 (주기 관리)
- 태그 필터링 (Inbox)

### 주간 자동 정리
```
📥 Inbox 항목 → 🎯 적절한 파일로 이동
                ├─ about-me.md (#외모/#패션)
                ├─ journal.md (#건강)
                ├─ cycles-exercise.md (#운동)
                ├─ bookmarks.md (#북마크)
                └─ work.md (#업무/#돈)

📊 운동 리포트 생성 → insights.md에 저장
```

## 🤖 사용 예시

### 1. 대시보드에서 주기 업데이트
```
"🔄 주기 관리" → 항목 클릭 → "다음 예정일 업데이트" 입력 → "💾 저장"
→ cycles.md 자동 수정
```

### 2. Inbox 항목 필터링
```
Inbox 섹션 → [#외모 3] 버튼 클릭 → 외모 관련 3개 항목만 표시
→ "✅ 분류하기" → 주간 정리 명령어 복사
```

### 3. 운동 현황 확인
```
💪 운동 현황 카드
├─ 🔥 3주 연속 목표 달성 중
├─ 이번 주: 필라테스 2회 + 테니스 1회
├─ 이달 누적: 15회
└─ 최근 4주 미니 차트
```

## 📝 환경 변수

```env
# Discord Bot Token (https://discord.com/developers/applications)
DISCORD_TOKEN=your_token_here

# Anthropic API Key (https://console.anthropic.com)
ANTHROPIC_API_KEY=sk-ant-...

# Google Drive Vault 경로
VAULT_PATH=G:\내 드라이브\my-second-brain

# 자동 처리 Discord 채널 ID (우클릭 → ID 복사)
VAULT_CHANNEL_ID=1234567890
```

## 🔐 보안 주의

- `.env` 파일은 Git에 커밋하지 마세요 (.gitignore 등록됨)
- API 키는 절대 공유하지 마세요
- Discord 채널 ID/토큰 노출 시 즉시 재생성

## 📞 트러블슈팅

### "접근이 거부되었습니다" (작업 스케줄러)
→ PowerShell을 관리자로 실행 후 `setup_scheduler.ps1` 실행

### "schedule 라이브러리 설치 불가" (PyPI 접근 불가)
→ `--run-now` 플래그로 수동 실행 또는 Windows 작업 스케줄러 사용

### Dashboard 권한 만료
→ "📁 폴더 선택" 버튼 다시 클릭하여 권한 복원

## 📈 향후 개선 사항

- [ ] SQLite 로컬 캐시 (오프라인 지원)
- [ ] 웹훅 기반 푸시 알림
- [ ] 마크다운 동기화 (Obsidian ↔ Google Drive)
- [ ] 더 많은 AI 백엔드 지원 (OpenAI, Ollama 등)
- [ ] 모바일 앱

## 📄 라이선스

MIT License - 자유롭게 사용 및 수정 가능

## 🙋 피드백

이슈나 개선 사항은 GitHub Issues에서 제기해주세요!

---

**마지막 업데이트**: 2026-04-06
**상태**: 🚀 프로덕션 준비 완료
