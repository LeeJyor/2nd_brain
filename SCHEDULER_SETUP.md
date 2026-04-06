# Windows 작업 스케줄러 설정 가이드

매주 일요일 23:00에 자동으로 주간 정리를 실행하도록 설정합니다.

---

## 🚀 빠른 설정 (추천)

### 방법 1: PowerShell 스크립트 자동 설정 (가장 쉬움)

```powershell
# 1. PowerShell을 관리자로 실행
# (Windows 검색 → PowerShell → 관리자 권한으로 실행)

# 2. 실행 정책 임시 변경
Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process

# 3. 스크립트 실행
D:\my-project\setup_scheduler.ps1
```

✅ 자동으로 작업이 설정됩니다!

---

## 📋 수동 설정 (커스터마이징 필요 시)

### 방법 2: 작업 스케줄러 GUI에서 직접 설정

#### 1️⃣ 작업 스케줄러 열기
```
Windows 검색 → '작업 스케줄러' 검색 → 열기
```

#### 2️⃣ 작업 만들기
```
오른쪽 패널 → "기본 작업 만들기"
```

#### 3️⃣ 일반 탭
| 항목 | 값 |
|------|------|
| **이름** | Weekly Review |
| **설명** | My Second Brain 주간 정리 (매주 일요일 23:00) |
| **보안 옵션** | ✅ 사용자가 로그인되어 있지 않아도 실행 |

#### 4️⃣ 트리거 탭 → 새로 만들기
| 항목 | 값 |
|------|------|
| **시작** | 일정에 따라 |
| **반복 간격** | 주간 |
| **요일** | 일요일 |
| **시간** | 23:00 |
| **반복 주기** | 매주 |
| **활성화** | ✅ 활성 |

#### 5️⃣ 작업 탭 → 새로 만들기
| 항목 | 값 |
|------|------|
| **프로그램/스크립트** | python.exe |
| **인수(옵션)** | D:\my-project\weekly_review.py --run-now |
| **시작 위치(옵션)** | D:\my-project |

#### 6️⃣ 조건 탭
| 항목 | 권장값 |
|------|--------|
| **컴퓨터가 유휴 상태일 때 실행** | 해제 |
| **전원 모드** | 원하는 대로 설정 |

#### 7️⃣ 설정 탭
| 항목 | 권장값 |
|------|--------|
| **작업이 이미 실행 중일 경우 규칙** | 새 인스턴스 시작하지 않음 |
| **시간 초과 후 중지** | 1시간 |

#### 8️⃣ 확인 후 저장
```
마침 클릭 → 작업이 생성됨
```

---

## ✅ 설정 확인

### 1. 작업 스케줄러에서 확인
```
작업 스케줄러 → 작업 스케줄러 라이브러리 → "Weekly Review" 찾기
```

### 2. 다음 실행 시간 확인
```
작업을 선택 → "속성" 탭 → "다음 실행 시간" 확인
```

### 3. 수동 테스트 (선택사항)
```
"Weekly Review" 마우스 우클릭 → "실행"
→ inbox.md가 정리되고 insights.md에 리포트가 추가되어야 함
```

---

## 🔧 트러블슈팅

### ❌ "접근이 거부되었습니다" 에러

**원인**: 관리자 권한 부족

**해결**:
```powershell
# PowerShell을 관리자로 실행 후
Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process
```

### ❌ python.exe를 찾을 수 없음

**원인**: Python이 PATH에 등록되지 않음

**해결**:
```powershell
# Python 경로 확인
where python

# 없으면 전체 경로 사용 (예)
C:\Users\{username}\AppData\Local\Programs\Python\Python312\python.exe
```

### ❌ 작업이 실행되지 않음

**확인**:
1. 작업 스케줄러에서 "상태"가 "활성화"인지 확인
2. 트리거의 날짜/시간이 맞는지 확인
3. 컴퓨터가 예약 시간에 켜져 있는지 확인

**해결**:
```powershell
# 작업 실행 시간 변경 (예: 23:10)
Get-ScheduledTask -TaskName "Weekly Review" | Set-ScheduledTask -Trigger (
    New-ScheduledTaskTrigger -Weekly -DaysOfWeek Sunday -At "23:10"
)
```

### ❌ 작업 로그 확인

**위치**: `G:\내 드라이브\my-second-brain\logs\weekly_*.log`

```powershell
# 최신 로그 확인
Get-Content "G:\내 드라이브\my-second-brain\logs\weekly_*.log" -Tail 20
```

---

## 📝 사용 예시

### 수동 실행 (즉시)
```powershell
python D:\my-project\weekly_review.py --run-now
```

### 자동 실행 확인
```powershell
# 다음 예약 실행 시간 확인
Get-ScheduledTask -TaskName "Weekly Review" | Select-Object State, TaskName, @{
    Name="NextRunTime";
    Expression={$_.Triggers.StartBoundary}
}
```

### 작업 비활성화 (임시)
```powershell
Disable-ScheduledTask -TaskName "Weekly Review"
```

### 작업 재활성화
```powershell
Enable-ScheduledTask -TaskName "Weekly Review"
```

### 작업 삭제
```powershell
Unregister-ScheduledTask -TaskName "Weekly Review" -Confirm:$false
```

---

## 🎯 자동화 완성!

이제:
- ✅ 매주 일요일 23:00에 자동 실행
- ✅ inbox.md 자동 정리
- ✅ 운동 리포트 자동 생성
- ✅ 로그 자동 저장
- ✅ 수동 실행도 언제든 가능 (`--run-now` 플래그)

**다음 실행**: 다음 주 일요일 23:00 🎉
