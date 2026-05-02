import time
import discord
from discord.ext import tasks
import requests

SOOP_ID = "chyhyhy5"
# 보안을 위해 토큰은 별도 관리하는 것이 좋습니다!
DISCORD_TOKEN = "MTQ5OTk0MzI3MDIxNjYzNDQwOA.GGWspz.qGLvSS-8gwf390jLmBvGmZ9aNFhY7uYKoCenfg"
YOUR_USER_ID = 278707137738309632

intents = discord.Intents.default()
client = discord.Client(intents=intents)
prev_nick = None

@client.event
async def on_ready():
    print(f'✅ 봇 로그인 성공: {client.user}')
    check_nickname.start()

@tasks.loop(minutes=3)
async def check_nickname():
    global prev_nick
    current = get_nickname()
    
    print(f"[{time.strftime('%H:%M:%S')}] 감지 시도: {current}")

    if current:
        if prev_nick is None:
            prev_nick = current
            user = await client.fetch_user(YOUR_USER_ID)
            await user.send(f"✅ 감시 시작! 현재 닉네임: **{current}**")
        
        elif current != prev_nick:
            user = await client.fetch_user(YOUR_USER_ID)
            await user.send(f"🔄 **닉네임 변경 감지!**\n`{prev_nick}` → **{current}**")
            # 핵심: 변경된 닉네임을 다시 저장해야 다음 비교가 가능합니다.
            prev_nick = current

def get_nickname():
    # SOOP 방송국 정보를 가져오는 실제 API 주소 활용
    url = f"https://chapi.sooplive.co.kr/api/{SOOP_ID}/station"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    
    try:
        resp = requests.get(url, headers=headers, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            # API 구조에 맞춰 닉네임 추출 (station_name 혹은 user_nick)
            return data.get("station", {}).get("user_nick")
    except Exception as e:
        print(f"❌ 에러 발생: {e}")
    
    return None

client.run(DISCORD_TOKEN)