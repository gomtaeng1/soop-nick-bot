import os
import time
import discord
import requests
from discord.ext import tasks
from dotenv import load_dotenv  # .env 파일을 읽기 위한 라이브러리

# 1. .env 파일의 내용을 환경 변수로 불러옵니다.
load_dotenv()

# --- 설정 (환경 변수 사용) ---
# os.getenv는 .env 파일에 작성한 이름을 그대로 가져옵니다.
TOKEN = os.getenv('DISCORD_TOKEN')
MY_DISCORD_ID = os.getenv('MY_ID')
TARGET_ID = "chyhyhy5"
SAVE_FILE = "last_nick.txt"

# ID 값이 문자열로 들어오므로 숫자로 변환해줍니다.
if MY_DISCORD_ID:
    MY_DISCORD_ID = int(MY_DISCORD_ID)

intents = discord.Intents.default()
client = discord.Client(intents=intents)

def load_last_nick():
    if os.path.exists(SAVE_FILE):
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            return f.read().strip()
    return None

def save_last_nick(nick):
    with open(SAVE_FILE, "w", encoding="utf-8") as f:
        f.write(nick)

def get_soop_nickname(bj_id):
    """SOOP API를 통해 안전하게 닉네임을 가져옵니다."""
    url = f"https://chapi.sooplive.co.kr/api/{bj_id}/station"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Referer": f"https://ch.sooplive.co.kr/{bj_id}"
    }
    try:
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code == 200:
            data = response.json()
            return data.get("station", {}).get("user_nick")
    except:
        pass
    return None

@client.event
async def on_ready():
    current_nick = get_soop_nickname(TARGET_ID)
    
    print("="*40)
    print(f'✅ [{client.user}] 계정 로그인 성공!')
    print(f'🎯 감시 대상 ID : {TARGET_ID}')
    print(f'📝 현재 닉네임 : {current_nick if current_nick else "가져오기 실패 (API 확인 필요)"}')
    print("="*40)
    
    if not check_nickname.is_running():
        check_nickname.start()

@tasks.loop(minutes=3)
async def check_nickname():
    try:
        current_nick = get_soop_nickname(TARGET_ID)
        prev_nick = load_last_nick()
        
        print(f"[{time.strftime('%H:%M:%S')}] 닉네임 확인 중... (현재: {current_nick})")
        
        if not current_nick:
            return 

        if prev_nick is None:
            save_last_nick(current_nick)
            user = await client.fetch_user(MY_DISCORD_ID)
            await user.send(f"🚀 **닉네임 감시 시작**\n현재 닉네임: `{current_nick}`")
        
        elif current_nick != prev_nick:
            user = await client.fetch_user(MY_DISCORD_ID)
            await user.send(f"🔄 **닉네임 변경 감지!**\n`{prev_nick}` → **{current_nick}**")
            save_last_nick(current_nick)
            print(f"[{time.strftime('%H:%M:%S')}] 🚨 변경 감지됨: {prev_nick} -> {current_nick}")
        
    except Exception as e:
        print(f"⚠️ 루프 에러 발생: {e}")

# 봇 실행
if __name__ == "__main__":
    if not TOKEN:
        print("❌ 에러: .env 파일에서 DISCORD_TOKEN을 찾을 수 없습니다!")
    elif not MY_DISCORD_ID:
        print("❌ 에러: .env 파일에서 MY_ID를 찾을 수 없습니다!")
    else:
        client.run(TOKEN)