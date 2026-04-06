# Windows 작업 스케줄러 자동 설정 스크립트
# 관리자 권한으로 PowerShell에서 실행:
# Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process
# .\setup_scheduler.ps1

# 관리자 권한 확인
$currentUser = [Security.Principal.WindowsIdentity]::GetCurrent()
$principal = New-Object Security.Principal.WindowsPrincipal($currentUser)
if (-not $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Write-Host "❌ 관리자 권한이 필요합니다!" -ForegroundColor Red
    Write-Host "PowerShell을 관리자로 실행 후 다시 시도하세요." -ForegroundColor Yellow
    exit 1
}

Write-Host "✅ 관리자 권한 확인됨" -ForegroundColor Green
Write-Host ""

# 설정값
$taskName = "Weekly Review"
$taskDescription = "My Second Brain 주간 정리 (매주 일요일 23:00)"
$scriptPath = "D:\my-project\weekly_review.py"
$pythonExe = "python.exe"
$workingDir = "D:\my-project"
$dayOfWeek = "Sunday"
$time = "23:00:00"

Write-Host "📋 작업 스케줄러 설정" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan
Write-Host "작업명: $taskName"
Write-Host "설명: $taskDescription"
Write-Host "프로그램: $pythonExe"
Write-Host "인수: $scriptPath --run-now"
Write-Host "시작 위치: $workingDir"
Write-Host "실행 시간: 매주 $dayOfWeek $time"
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan
Write-Host ""

# 기존 작업 확인
$existingTask = Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue
if ($existingTask) {
    Write-Host "⚠️  기존 작업 '$taskName'이 존재합니다." -ForegroundColor Yellow
    $response = Read-Host "기존 작업을 삭제하고 다시 만들까요? (y/n)"
    if ($response -eq 'y' -or $response -eq 'Y') {
        Write-Host "🗑️  기존 작업 삭제 중..."
        Unregister-ScheduledTask -TaskName $taskName -Confirm:$false
        Write-Host "✅ 기존 작업 삭제됨"
    } else {
        Write-Host "❌ 작업 설정을 취소했습니다."
        exit 0
    }
}

# 트리거 생성 (매주 일요일 23:00)
Write-Host "⏰ 트리거 설정 중..."
$trigger = New-ScheduledTaskTrigger `
    -Weekly `
    -DaysOfWeek $dayOfWeek `
    -At $time

Write-Host "✅ 트리거 설정 완료"

# 작업 동작 설정
Write-Host "🔧 작업 동작 설정 중..."
$action = New-ScheduledTaskAction `
    -Execute $pythonExe `
    -Argument "$scriptPath --run-now" `
    -WorkingDirectory $workingDir

Write-Host "✅ 작업 동작 설정 완료"

# 작업 등록
Write-Host "📝 작업 등록 중..."
Register-ScheduledTask `
    -TaskName $taskName `
    -Description $taskDescription `
    -Trigger $trigger `
    -Action $action `
    -RunLevel Highest | Out-Null

Write-Host "✅ 작업 등록 완료"
Write-Host ""

# 확인
$newTask = Get-ScheduledTask -TaskName $taskName
if ($newTask) {
    Write-Host "✅ 작업 스케줄러 설정 성공!" -ForegroundColor Green
    Write-Host ""
    Write-Host "📌 작업 정보:" -ForegroundColor Green
    Write-Host "   이름: $($newTask.TaskName)"
    Write-Host "   상태: $($newTask.State)"
    Write-Host "   경로: $($newTask.TaskPath)"
    Write-Host ""
    Write-Host "⏰ 다음 실행 예정:" -ForegroundColor Green
    $triggers = $newTask | Get-ScheduledTaskTrigger
    if ($triggers) {
        foreach ($t in $triggers) {
            Write-Host "   매주 $($t.DaysOfWeek) $($t.StartBoundary -split ' ')[1]"
        }
    }
    Write-Host ""
    Write-Host "💡 작업 확인 방법:" -ForegroundColor Cyan
    Write-Host "   1. Windows 검색 → '작업 스케줄러' 열기"
    Write-Host "   2. 작업 스케줄러 라이브러리 → '$taskName' 찾기"
    Write-Host "   3. 마우스 우클릭 → '실행'으로 수동 테스트 가능"
} else {
    Write-Host "❌ 작업 등록 실패!" -ForegroundColor Red
    exit 1
}
