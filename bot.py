#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Discord Bot for My Second Brain
자동으로 메시지를 분류하여 Obsidian vault에 저장
"""

import sys
import os
import re
import asyncio
import aiohttp
import base64
from pathlib import Path
from datetime import datetime
from typing import Optional, Tuple, List
from urllib.parse import urlparse

# Windows 인코딩 설정
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

import discord
from discord.ext import commands
from anthropic import Anthropic
from bs4 import BeautifulSoup
import requests
from dotenv import load_dotenv

# === 설정 로딩 ===
load_dotenv()
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
VAULT_PATH = os.getenv("VAULT_PATH", ".")
VAULT_CHANNEL_ID = int(os.getenv("VAULT_CHANNEL_ID", 0)) if os.getenv("VAULT_CHANNEL_ID") else None

# 경로 설정
VAULT_PATH = Path(VAULT_PATH)
INBOX_PATH = VAULT_PATH / "dashboard" / "inbox.md"
BOOKMARKS_PATH = VAULT_PATH / "dashboard" / "bookmarks.md"
EXERCISE_PATH = VAULT_PATH / "personal" / "cycles-exercise.md"
IMAGES_PATH = VAULT_PATH / "images"

# 태그 목록
AVAILABLE_TAGS = [
    "외모", "건강", "학습", "업무", "시스템",
    "패션", "뇌OS", "아이디어", "관계", "돈",
    "운동", "필라테스", "테니스"
]

# === Discord 클라이언트 설정 ===
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

# Anthropic 클라이언트
client = Anthropic(api_key=ANTHROPIC_API_KEY)


# === 유틸리티 함수 ===

def format_datetime(dt: datetime) -> str:
    """datetime을 'YYYY-MM-DD HH:MM' 형식으로 반환"""
    return dt.strftime("%Y-%m-%d %H:%M")


def extract_hashtag_prefix(text: str) -> Optional[str]:
    """메시지 앞의 #태그 추출 (있으면 반환, 없으면 None)"""
    match = re.match(r'^#(\w+)', text.strip())
    if match:
        tag_name = match.group(1)
        # 유효한 태그인지 확인
        if tag_name in AVAILABLE_TAGS:
            return tag_name
    return None


def extract_url_from_message(text: str) -> Optional[str]:
    """메시지에서 URL 추출"""
    url_pattern = r'https?://[^\s]+'
    match = re.search(url_pattern, text)
    return match.group(0) if match else None


def is_url_in_message(text: str) -> bool:
    """메시지에 URL이 포함되어 있는지 확인"""
    return bool(extract_url_from_message(text))


def is_exercise_keyword(text: str) -> bool:
    """메시지에 운동 관련 키워드가 포함되어 있는지 확인"""
    keywords = ["필라테스", "테니스", "운동", "필라", "테니"]
    return any(keyword in text for keyword in keywords)


def detect_exercise_type(text: str) -> str:
    """메시지에서 운동 종목 판별"""
    text_lower = text.lower()
    if "필라테스" in text or "필라" in text:
        return "필라테스"
    elif "테니스" in text or "테니" in text:
        return "테니스"
    else:
        return "기타운동"


def parse_duration(text: str) -> str:
    """메시지에서 운동 시간 파싱 (예: '1시간', '60분')"""
    # 숫자 + 시간/분 패턴
    match = re.search(r'(\d+\.?\d*)\s*(시간|분|시|min|h)', text)
    if match:
        amount = match.group(1)
        unit = match.group(2)

        if '시간' in unit or unit in ['시', 'h']:
            return f"{int(float(amount))}시간"
        elif '분' in unit or unit == 'min':
            return f"{int(float(amount))}분"

    return ""  # 시간 정보 없으면 빈칸


def get_weekday_korean(dt: datetime) -> str:
    """datetime을 '(요일)' 형식으로 반환"""
    weekdays = ["월", "화", "수", "목", "금", "토", "일"]
    return weekdays[dt.weekday()]


def append_to_file(file_path: Path, content: str) -> bool:
    """파일 끝에 내용 추가"""
    try:
        with open(file_path, 'a', encoding='utf-8') as f:
            f.write(content + "\n\n")
        return True
    except Exception as e:
        print(f"파일 저장 실패 ({file_path}): {e}")
        return False


async def fetch_url_content(url: str) -> Tuple[Optional[str], Optional[str]]:
    """URL에서 페이지 제목과 본문 추출 (title, body text)"""
    try:
        response = requests.get(url, timeout=5, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'
        })
        response.encoding = 'utf-8'
        soup = BeautifulSoup(response.text, 'html.parser')

        # 제목 추출
        title = None
        if soup.title:
            title = soup.title.string
        elif soup.find('meta', attrs={'property': 'og:title'}):
            title = soup.find('meta', attrs={'property': 'og:title'}).get('content')

        # 본문 텍스트 추출 (script, style 제거)
        for script in soup(["script", "style"]):
            script.decompose()
        body_text = soup.get_text(separator=' ', strip=True)[:500]  # 처음 500자

        return title, body_text
    except Exception as e:
        print(f"URL 스크래핑 실패 ({url}): {e}")
        return None, None


async def classify_tags(text: str, max_tags: int = 2) -> List[str]:
    """Claude API로 텍스트의 태그 분류"""
    try:
        tags_str = ", ".join(AVAILABLE_TAGS)

        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=100,
            messages=[
                {
                    "role": "user",
                    "content": f"""다음 텍스트에 가장 관련된 태그 {max_tags}개를 선택하세요.

사용 가능한 태그: {tags_str}

텍스트: "{text}"

응답 형식: #태그1 #태그2"""
                }
            ]
        )

        # 응답에서 태그 추출
        response_text = response.content[0].text
        tags = re.findall(r'#(\w+)', response_text)

        # 유효한 태그만 필터링
        valid_tags = [tag for tag in tags if tag in AVAILABLE_TAGS]
        return valid_tags[:max_tags] if valid_tags else ["미분류"]

    except Exception as e:
        print(f"태그 분류 실패: {e}")
        return ["미분류"]


async def summarize_and_tag_url(url: str, title: Optional[str], body: Optional[str]) -> Tuple[str, List[str]]:
    """URL의 내용을 요약하고 태그 분류"""
    try:
        # 요약할 텍스트 구성
        content_to_summarize = f"제목: {title}\n내용: {body}" if title and body else f"내용: {body}"

        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=150,
            messages=[
                {
                    "role": "user",
                    "content": f"""다음 웹페이지 내용을 3줄로 요약하고, 가장 관련된 태그 2개를 선택하세요.

{content_to_summarize}

응답 형식:
[요약]
3줄 요약...

[태그]
#태그1 #태그2"""
                }
            ]
        )

        response_text = response.content[0].text

        # 요약 추출
        summary_match = re.search(r'\[요약\](.*?)\[태그\]', response_text, re.DOTALL)
        summary = summary_match.group(1).strip() if summary_match else "요약 불가"

        # 태그 추출
        tags = re.findall(r'#(\w+)', response_text)
        valid_tags = [tag for tag in tags if tag in AVAILABLE_TAGS]

        return summary, valid_tags[:2] if valid_tags else ["미분류"]

    except Exception as e:
        print(f"URL 요약/태그 실패: {e}")
        return "요약 불가", ["미분류"]


async def analyze_image_with_claude(image_path: Path) -> Tuple[str, List[str]]:
    """Claude Vision API로 이미지 분석"""
    try:
        # 이미지를 base64로 인코딩
        with open(image_path, 'rb') as f:
            image_data = base64.standard_b64encode(f.read()).decode('utf-8')

        # 파일 확장자로 media type 결정
        ext = image_path.suffix.lower()
        media_type_map = {
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.png': 'image/png',
            '.gif': 'image/gif',
            '.webp': 'image/webp'
        }
        media_type = media_type_map.get(ext, 'image/jpeg')

        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=200,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": media_type,
                                "data": image_data
                            }
                        },
                        {
                            "type": "text",
                            "text": f"""이 이미지를 간단히 설명하고(2-3줄), 가장 관련된 태그 2개를 선택하세요.
사용 가능한 태그: {', '.join(AVAILABLE_TAGS)}

응답 형식:
[설명]
설명 텍스트...

[태그]
#태그1 #태그2"""
                        }
                    ]
                }
            ]
        )

        response_text = response.content[0].text

        # 설명 추출
        desc_match = re.search(r'\[설명\](.*?)\[태그\]', response_text, re.DOTALL)
        description = desc_match.group(1).strip() if desc_match else "이미지 설명 불가"

        # 태그 추출
        tags = re.findall(r'#(\w+)', response_text)
        valid_tags = [tag for tag in tags if tag in AVAILABLE_TAGS]

        return description, valid_tags[:2] if valid_tags else ["미분류"]

    except Exception as e:
        print(f"이미지 분석 실패 ({image_path}): {e}")
        return "이미지 분석 불가", ["미분류"]


async def save_image(url: str) -> Optional[Path]:
    """Discord 이미지 URL에서 이미지 다운로드 및 저장"""
    try:
        # 디렉토리 생성
        IMAGES_PATH.mkdir(parents=True, exist_ok=True)

        # 파일명: YYYY-MM-DD-HHMM.ext
        now = datetime.now()
        timestamp = now.strftime("%Y-%m-%d-%H%M")

        # 확장자 결정
        ext = '.jpg'
        if '.png' in url:
            ext = '.png'
        elif '.gif' in url:
            ext = '.gif'
        elif '.webp' in url:
            ext = '.webp'

        file_name = f"{timestamp}{ext}"
        file_path = IMAGES_PATH / file_name

        # 이미지 다운로드
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as resp:
                if resp.status == 200:
                    with open(file_path, 'wb') as f:
                        f.write(await resp.read())
                    return file_path

        return None
    except Exception as e:
        print(f"이미지 저장 실패: {e}")
        return None


# === 다중 줄 파싱 ===

def parse_lines(content: str) -> List[str]:
    """
    메시지를 줄 단위로 파싱
    - 빈 줄 제거
    - 날짜 헤더 제거
    - [이름] [시간] 형식 → 내용만 추출
    """
    lines = content.split('\n')
    parsed = []

    for line in lines:
        line = line.strip()

        # 빈 줄 건너뜀
        if not line:
            continue

        # 날짜 헤더 건너뜀 (예: 2026년 4월 4일 토요일)
        if re.match(r'^\d{4}년\s*\d+월\s*\d+일', line):
            continue

        # 채팅 로그 형식: [이름] [오전/오후 HH:MM] 내용
        chat_match = re.match(r'^\[.+?\]\s*\[(?:오전|오후)?\s*\d+:\d+\]\s*(.+)$', line)
        if chat_match:
            parsed.append(chat_match.group(1).strip())
        else:
            # 그 외 형식은 그대로 추가
            parsed.append(line)

    return parsed


# === 메시지 처리 함수 ===

async def handle_text_message_line(content: str) -> str:
    """일반 텍스트 한 줄 처리 → inbox.md"""
    # 태그 우선 확인
    prefix_tag = extract_hashtag_prefix(content)

    # 태그 결정
    if prefix_tag:
        tags = [prefix_tag]
        # 메시지에서 #태그 부분 제거
        content_clean = re.sub(r'^#\w+\s*', '', content).strip()
    else:
        tags = await classify_tags(content, max_tags=2)
        content_clean = content

    # 파일에 추가할 텍스트
    now = datetime.now()
    timestamp = format_datetime(now)
    tags_str = " ".join(f"#{tag}" for tag in tags)

    entry = f"## {timestamp} {tags_str}\n{content_clean}"

    # 파일에 추가
    if append_to_file(INBOX_PATH, entry):
        return f"✅ {content_clean[:20]}... ({tags_str})"
    else:
        return f"❌ 저장 실패"


async def handle_text_message(message: discord.Message, content: str) -> str:
    """일반 텍스트 메시지 처리 (호환성 유지)"""
    return await handle_text_message_line(content)


async def handle_url_message(message: discord.Message, content: str) -> str:
    """URL 메시지 처리 → bookmarks.md"""
    url = extract_url_from_message(content)
    if not url:
        return "❌ URL을 찾을 수 없습니다"

    # URL 콘텐츠 가져오기
    title, body = await fetch_url_content(url)

    # 요약 및 태그 생성
    summary, tags = await summarize_and_tag_url(url, title, body)

    # 파일에 추가할 텍스트
    title_text = title or "제목 없음"
    tags_str = " ".join(f"#{tag}" for tag in tags)

    entry = f"### {title_text}\n- **URL**: {url}\n- **요약**: {summary}\n- **태그**: {tags_str}"

    # 파일에 추가
    if append_to_file(BOOKMARKS_PATH, entry):
        return f"🔖 Bookmarks에 저장됨\n**제목**: {title_text}"
    else:
        return "❌ Bookmarks 저장 실패"


async def handle_image_message(message: discord.Message) -> str:
    """이미지 메시지 처리 → images/ + inbox.md"""
    if not message.attachments:
        return "❌ 이미지를 찾을 수 없습니다"

    results = []

    for attachment in message.attachments:
        # 이미지만 처리
        if not attachment.content_type or 'image' not in attachment.content_type:
            continue

        # 이미지 저장
        image_path = await save_image(attachment.url)
        if not image_path:
            results.append(f"❌ {attachment.filename} 저장 실패")
            continue

        # 이미지 분석
        description, tags = await analyze_image_with_claude(image_path)

        # 파일에 추가할 텍스트
        now = datetime.now()
        timestamp = format_datetime(now)
        tags_str = " ".join(f"#{tag}" for tag in tags)
        rel_path = image_path.relative_to(VAULT_PATH)

        entry = f"## {timestamp} {tags_str}\n📷 {rel_path}\n{description}"

        # inbox.md에 추가
        if append_to_file(INBOX_PATH, entry):
            results.append(f"🖼️ {image_path.name} 저장됨")
        else:
            results.append(f"❌ {image_path.name} Inbox 저장 실패")

    return "\n".join(results) if results else "❌ 처리된 이미지가 없습니다"


async def handle_exercise_message(message: discord.Message, content: str) -> str:
    """운동 기록 메시지 처리 → cycles-exercise.md"""
    # 운동 종목 판별
    exercise_type = detect_exercise_type(content)

    # 시간 파싱
    duration = parse_duration(content)

    # 메모 (전체 메시지 내용)
    memo = content

    # 날짜 및 요일
    now = datetime.now()
    date_str = now.strftime("%Y-%m-%d")
    weekday = get_weekday_korean(now)

    # 태그 결정
    if exercise_type == "필라테스":
        tags_str = "#필라테스"
    elif exercise_type == "테니스":
        tags_str = "#테니스"
    else:
        tags_str = "#운동"

    # 테이블 행 추가
    row = f"| {date_str} ({weekday}) | {tags_str} | {duration} | {memo} |"

    # 파일에 추가
    if append_to_file(EXERCISE_PATH, row):
        return f"💪 운동 기록 저장됨: {exercise_type} {duration}"
    else:
        return "❌ 운동 기록 저장 실패"


async def handle_multiline_message(message: discord.Message, lines: List[str]) -> str:
    """여러 줄 메시지 처리 → 각 줄별 분류"""
    results = []
    count = 0

    for line in lines:
        if not line.strip():
            continue

        try:
            # 각 줄을 메시지 유형별로 처리
            if is_url_in_message(line):
                r = await handle_url_message(message, line)
            elif is_exercise_keyword(line):
                r = await handle_exercise_message(message, line)
            else:
                r = await handle_text_message_line(line)

            results.append(r)
            count += 1
        except Exception as e:
            results.append(f"⚠️ 오류: {str(e)[:30]}")

    if not results:
        return "❌ 처리할 항목이 없습니다"

    summary = f"📋 {count}개 항목 처리 완료\n" + "\n".join(results)
    return summary


# === Discord 이벤트 핸들러 ===

@bot.event
async def on_ready():
    """봇 준비 완료"""
    print(f"✅ 봇이 로그인했습니다: {bot.user}")
    print(f"📁 Vault 경로: {VAULT_PATH}")


@bot.event
async def on_message(message: discord.Message):
    """메시지 처리"""
    # 봇 자신의 메시지 무시
    if message.author == bot.user:
        return

    # 특정 채널이거나 봇이 언급되거나 !로 시작하면 처리
    is_vault_channel = VAULT_CHANNEL_ID and message.channel.id == VAULT_CHANNEL_ID
    is_mentioned = bot.user in message.mentions or message.content.startswith("!")

    if not (is_vault_channel or is_mentioned):
        return

    # 메시지 내용 정리
    content = message.content.replace(f"<@{bot.user.id}>", "").replace(f"<@!{bot.user.id}>", "").strip()

    if not content:
        return

    # 반응 추가 (처리 중)
    try:
        await message.add_reaction("⏳")
    except:
        pass

    # 메시지 분기 처리
    try:
        # ① 이미지 첨부 있음 → 이미지 처리
        if message.attachments and any('image' in (a.content_type or '') for a in message.attachments):
            response = await handle_image_message(message)

        # ② 여러 줄 포함 → 다중 줄 처리
        elif '\n' in content:
            lines = parse_lines(content)
            response = await handle_multiline_message(message, lines)

        # ③ URL 포함 → URL 처리
        elif is_url_in_message(content):
            response = await handle_url_message(message, content)

        # ④ 운동 키워드 포함 → 운동 기록
        elif is_exercise_keyword(content):
            response = await handle_exercise_message(message, content)

        # ⑤ 일반 텍스트 → 텍스트 처리
        else:
            response = await handle_text_message(message, content)

        # 응답 전송
        await message.reply(response, mention_author=False)

        # 반응 변경 (완료)
        try:
            await message.remove_reaction("⏳", bot.user)
            await message.add_reaction("✅")
        except:
            pass

    except Exception as e:
        print(f"메시지 처리 오류: {e}")
        try:
            await message.reply(f"❌ 처리 중 오류 발생: {str(e)[:50]}", mention_author=False)
        except:
            pass


# === 메인 ===

def main():
    """봇 실행"""
    if not DISCORD_TOKEN:
        print("❌ DISCORD_TOKEN이 설정되지 않았습니다")
        return

    if not ANTHROPIC_API_KEY:
        print("❌ ANTHROPIC_API_KEY가 설정되지 않았습니다")
        return

    print("🤖 Discord Bot 시작 중...")
    bot.run(DISCORD_TOKEN)


if __name__ == "__main__":
    main()
