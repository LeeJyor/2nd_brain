#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Weekly Review & Inbox Classification
매주 일요일 23:00 자동 실행하여 inbox를 분류하고 운동 리포트를 생성합니다.
"""

import os
import re
import sys
import logging
import argparse
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Tuple, Dict

# schedule 라이브러리 제거 (Windows 작업 스케줄러 사용 권장)

# ========== 설정 ==========
VAULT_PATH = Path(r"G:\내 드라이브\my-second-brain")
LOGS_PATH = VAULT_PATH / "logs"
LOGS_PATH.mkdir(exist_ok=True)

# 파일 경로
INBOX_PATH = VAULT_PATH / "dashboard" / "inbox.md"
ABOUT_ME_PATH = VAULT_PATH / "personal" / "about-me.md"
JOURNAL_PATH = VAULT_PATH / "personal" / "journal.md"
EXERCISE_PATH = VAULT_PATH / "personal" / "cycles-exercise.md"
BOOKMARKS_PATH = VAULT_PATH / "dashboard" / "bookmarks.md"
WORK_PATH = VAULT_PATH / "dashboard" / "work.md"
INSIGHTS_PATH = VAULT_PATH / "personal" / "insights.md"

# ========== 로깅 설정 ==========
def setup_logging():
    """로깅 설정"""
    timestamp = datetime.now().strftime("%Y-%m-%d")
    log_file = LOGS_PATH / f"weekly_{timestamp}.log"

    logger = logging.getLogger(__name__)
    logger.setLevel(logging.DEBUG)

    # 파일 핸들러
    fh = logging.FileHandler(log_file, encoding='utf-8')
    fh.setLevel(logging.DEBUG)

    # 콘솔 핸들러
    ch = logging.StreamHandler(sys.stdout)
    ch.setLevel(logging.INFO)

    # 포매터
    formatter = logging.Formatter('[%(asctime)s] [%(levelname)s] %(message)s')
    fh.setFormatter(formatter)
    ch.setFormatter(formatter)

    logger.addHandler(fh)
    logger.addHandler(ch)

    return logger


logger = setup_logging()


# ========== 파일 I/O 함수 ==========

def read_file(file_path: Path) -> str:
    """파일 읽기"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        logger.warning(f"파일 없음: {file_path}")
        return ""
    except Exception as e:
        logger.error(f"파일 읽기 실패 ({file_path}): {e}")
        return ""


def write_file(file_path: Path, content: str):
    """파일 쓰기 (덮어쓰기)"""
    try:
        file_path.parent.mkdir(parents=True, exist_ok=True)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        logger.debug(f"파일 저장: {file_path}")
    except Exception as e:
        logger.error(f"파일 쓰기 실패 ({file_path}): {e}")


def append_file(file_path: Path, content: str):
    """파일 끝에 추가"""
    try:
        with open(file_path, 'a', encoding='utf-8') as f:
            f.write(content + "\n\n")
        logger.debug(f"파일 append: {file_path}")
    except Exception as e:
        logger.error(f"파일 append 실패 ({file_path}): {e}")


def prepend_file(file_path: Path, content: str):
    """파일 시작에 삽입 (# 제목 다음)"""
    try:
        text = read_file(file_path)
        # # 제목 다음 줄 찾기
        lines = text.split('\n')
        insert_pos = 0
        for i, line in enumerate(lines):
            if line.startswith('# '):
                insert_pos = i + 1
                break

        new_lines = lines[:insert_pos] + [''] + content.split('\n') + [''] + lines[insert_pos:]
        new_content = '\n'.join(new_lines)
        write_file(file_path, new_content)
        logger.debug(f"파일 prepend: {file_path}")
    except Exception as e:
        logger.error(f"파일 prepend 실패 ({file_path}): {e}")


# ========== Inbox 분류 ==========

def parse_inbox_entries() -> List[Tuple[str, List[str], str, str]]:
    """
    inbox.md의 모든 항목 파싱
    반환: [(날짜시간, [태그들], 원문 헤더, 내용)]
    """
    text = read_file(INBOX_PATH)
    entries = []

    # ## YYYY-MM-DD HH:MM #태그 #태그 형식으로 분리
    pattern = r'## (\d{4}-\d{2}-\d{2} \d{2}:\d{2})((?:\s+#\w+)*)\n([\s\S]*?)(?=## |\Z)'
    matches = re.finditer(pattern, text)

    for match in matches:
        datetime_str = match.group(1)
        tags_str = match.group(2).strip()
        content = match.group(3).strip()

        # 태그 추출
        tags = re.findall(r'#(\w+)', tags_str)

        header = f"## {datetime_str}" + (f" {tags_str}" if tags_str else "")

        entries.append((datetime_str, tags, header, content))

    logger.info(f"inbox 항목 파싱 완료: {len(entries)}개")
    return entries


def has_url(text: str) -> str:
    """텍스트에서 URL 추출 (있으면 반환, 없으면 '')"""
    match = re.search(r'https?://[^\s]+', text)
    return match.group(0) if match else ""


def classify_inbox():
    """inbox.md 항목을 태그에 따라 분류"""
    entries = parse_inbox_entries()
    unclassified = []
    classified_count = 0

    for datetime_str, tags, header, content in entries:
        routed = False

        # 태그별 라우팅
        if any(tag in ['외모', '패션'] for tag in tags):
            # about-me.md
            append_file(ABOUT_ME_PATH, f"> ({datetime_str})\n> {content}")
            routed = True
            classified_count += 1

        elif '건강' in tags:
            # journal.md
            date = datetime_str.split()[0]
            append_file(JOURNAL_PATH, f"## {date}\n- **{datetime_str.split()[1]}** #건강\n  {content}")
            routed = True
            classified_count += 1

        elif any(tag in ['운동', '필라테스', '테니스'] for tag in tags):
            # cycles-exercise.md (중복 제외)
            # 날짜만 추출
            date = datetime_str.split()[0]
            existing = read_file(EXERCISE_PATH)
            if date not in existing:  # 같은 날짜가 없으면 추가
                # 종목 결정
                if '필라테스' in tags:
                    exercise_type = '#필라테스'
                elif '테니스' in tags:
                    exercise_type = '#테니스'
                else:
                    exercise_type = '운동'

                # 시간 파싱 시도
                time_match = re.search(r'(\d+)(?:시간|분)', content)
                duration = time_match.group(0) if time_match else ""

                append_file(EXERCISE_PATH, f"| {date} | {exercise_type} | {duration} | {content} |")
                routed = True
                classified_count += 1

        elif '북마크' in tags:
            # bookmarks.md (URL 중복 제외)
            url = has_url(content)
            if url:
                existing = read_file(BOOKMARKS_PATH)
                if url not in existing:  # 같은 URL이 없으면 추가
                    append_file(BOOKMARKS_PATH, f"### {content}\n- **URL**: {url}\n- **요약**: \n- **태그**: #북마크")
                    routed = True
                    classified_count += 1

        elif '업무' in tags:
            # work.md
            append_file(WORK_PATH, f"**{datetime_str}** (inbox에서 이동)\n{content}\n---")
            routed = True
            classified_count += 1

        if not routed:
            # 분류 못한 항목은 유지
            unclassified.append((datetime_str, tags, header, content))

    # inbox.md 업데이트 (분류 못한 항목만 남기기)
    if unclassified:
        new_content = "# Inbox (인박스)\n\n"
        for _, _, header, content in unclassified:
            new_content += f"{header}\n{content}\n\n"
        write_file(INBOX_PATH, new_content)
        logger.info(f"inbox 업데이트: {len(unclassified)}개 항목 유지, {classified_count}개 분류")
    else:
        write_file(INBOX_PATH, "# Inbox (인박스)\n\n")
        logger.info(f"inbox 비움: 모든 {classified_count}개 항목 분류 완료")


# ========== 운동 리포트 ==========

def get_week_dates(date: datetime = None) -> Tuple[str, str]:
    """주어진 날짜의 이번 주 월요일과 일요일 반환"""
    if date is None:
        date = datetime.now()

    monday = date - timedelta(days=date.weekday())
    sunday = monday + timedelta(days=6)

    return monday.strftime("%Y-%m-%d"), sunday.strftime("%Y-%m-%d")


def parse_exercise_table(text: str, start_date: str, end_date: str) -> Dict[str, int]:
    """운동 기록 테이블에서 기간별 집계"""
    counts = {'필라테스': 0, '테니스': 0, '기타': 0}

    lines = text.split('\n')
    for line in lines:
        if line.startswith('|') and not any(header in line for header in ['날짜', '종목', '시간']):
            cols = [col.strip() for col in line.split('|')[1:-1]]
            if len(cols) >= 2:
                # 날짜 추출 (형식: YYYY-MM-DD 또는 YYYY-MM-DD (요일))
                date_str = cols[0].split('(')[0].strip()

                # 기간 확인
                if start_date <= date_str <= end_date:
                    # 종목 판별
                    exercise_type = cols[1].strip()
                    if '필라테스' in exercise_type:
                        counts['필라테스'] += 1
                    elif '테니스' in exercise_type:
                        counts['테니스'] += 1
                    else:
                        counts['기타'] += 1

    return counts


def generate_exercise_report():
    """운동 주간 리포트 생성"""
    today = datetime.now()
    this_week_start, this_week_end = get_week_dates(today)

    # 지난주
    last_week_date = today - timedelta(days=7)
    last_week_start, last_week_end = get_week_dates(last_week_date)

    # 이달 1일
    month_start = today.replace(day=1).strftime("%Y-%m-%d")

    # 운동 기록 읽기
    exercise_text = read_file(EXERCISE_PATH)

    # 집계
    this_week = parse_exercise_table(exercise_text, this_week_start, this_week_end)
    last_week = parse_exercise_table(exercise_text, last_week_start, last_week_end)
    this_month = parse_exercise_table(exercise_text, month_start, today.strftime("%Y-%m-%d"))

    # 달성 여부
    pilates_achieved = '✓' if this_week['필라테스'] >= 2 else '✗'
    tennis_achieved = '✓' if this_week['테니스'] >= 1 else '✗'

    # 전주 대비
    this_total = this_week['필라테스'] + this_week['테니스']
    last_total = last_week['필라테스'] + last_week['테니스']
    delta = this_total - last_total
    delta_str = f"+{delta}" if delta >= 0 else f"{delta}"

    # 리포트 생성
    week_number = (today.day - 1) // 7 + 1
    date_range = f"{this_week_start.split('-')[1]}/{this_week_start.split('-')[2]} ~ {this_week_end.split('-')[1]}/{this_week_end.split('-')[2]}"

    report = f"""## {today.year}년 {today.month}월 {week_number}주차 운동 리포트 ({date_range})
필라테스: {this_week['필라테스']}회 (목표 2회 — {pilates_achieved})
테니스:   {this_week['테니스']}회 (목표 1회 — {tennis_achieved})
합계: {this_total}회 | 전주 대비: {delta_str} | 이달 누적: {this_month['필라테스'] + this_month['테니스']}회

---
"""

    # insights.md 상단에 삽입
    prepend_file(INSIGHTS_PATH, report)
    logger.info(f"운동 리포트 생성: 필라테스 {this_week['필라테스']}회, 테니스 {this_week['테니스']}회")


# ========== 메인 실행 함수 ==========

def run_weekly_review():
    """주간 리뷰 실행"""
    logger.info("=" * 50)
    logger.info("주간 리뷰 시작")
    logger.info("=" * 50)

    try:
        # ① Inbox 분류
        logger.info("[1/2] Inbox 분류 시작...")
        classify_inbox()
        logger.info("[1/2] Inbox 분류 완료")

        # ② 운동 리포트
        logger.info("[2/2] 운동 리포트 생성 시작...")
        generate_exercise_report()
        logger.info("[2/2] 운동 리포트 생성 완료")

        logger.info("=" * 50)
        logger.info("주간 리뷰 완료 [OK]")
        logger.info("=" * 50)

    except Exception as e:
        logger.error(f"주간 리뷰 실패: {e}")
        raise


def schedule_job():
    """Windows 작업 스케줄러 안내"""
    logger.info("=" * 70)
    logger.info("Windows 작업 스케줄러로 자동 실행 설정하세요.")
    logger.info("=" * 70)
    logger.info("")
    logger.info("📋 설정 방법:")
    logger.info("")
    logger.info("1. 작업 스케줄러 열기")
    logger.info("   검색: '작업 스케줄러' 또는 '작업 예약'")
    logger.info("")
    logger.info("2. 기본 작업 만들기")
    logger.info("   - 이름: 'Weekly Review'")
    logger.info("   - 설명: 'My Second Brain 주간 정리'")
    logger.info("")
    logger.info("3. 트리거 설정")
    logger.info("   - 일정: 주간")
    logger.info("   - 요일: 일요일")
    logger.info("   - 시간: 23:00")
    logger.info("")
    logger.info("4. 작업 설정")
    logger.info("   - 프로그램: python.exe")
    logger.info("   - 인수: D:\\my-project\\weekly_review.py --run-now")
    logger.info("   - 시작 위치: D:\\my-project")
    logger.info("")
    logger.info("또는 PowerShell 스크립트로 자동 설정: python scheduler_setup.py")
    logger.info("=" * 70)
    sys.exit(0)


# ========== CLI 인터페이스 ==========

def main():
    parser = argparse.ArgumentParser(description='주간 리뷰 & Inbox 분류')
    parser.add_argument('--run-now', action='store_true', help='지금 바로 실행')
    parser.add_argument('--schedule', action='store_true', help='매주 일요일 23:00에 자동 실행')

    args = parser.parse_args()

    if args.run_now:
        logger.info("수동 실행 모드")
        run_weekly_review()
    elif args.schedule:
        logger.info("스케줄 모드 시작")
        schedule_job()
    else:
        # 기본값: 스케줄 모드
        schedule_job()


if __name__ == '__main__':
    main()
