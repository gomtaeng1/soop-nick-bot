import time
import discord
from discord.ext import tasks
import requests
import os

SOOP_ID = "chyhyhy5"
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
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
            prev_nick = current

def get_nickname():
    url = f"https://chapi.sooplive.co.kr/api/{SOOP_ID}/station"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    
    try:
        resp = requests.get(url, headers=headers, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            return data.get("station", {}).get("user_nick")
    except Exception as e:
        print(f"❌ 에러 발생: {e}")
    
    return None

client.run(DISCORD_TOKEN)