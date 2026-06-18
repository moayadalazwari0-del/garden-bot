import discord
from discord.ext import tasks
import requests
from bs4 import BeautifulSoup
import os

TOKEN = os.getenv("DISCORD_TOKEN")
USER_ID = os.getenv("USER_ID")

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
client = discord.Client(intents=intents)

last_available_fruits = []

def get_actual_roblox_stock():
    url = "https://gag.gg" 
    headers = {'User-Agent': 'Mozilla/5.0'}
    try:
        response = requests.get(url, headers=headers, timeout=15)
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            page_text = soup.get_text(separator="\n")
            lines = [line.strip() for line in page_text.split("\n") if line.strip()]
            current_available = []
            
            for i in range(len(lines)):
                if "In stock now" in lines[i]:
                    for j in range(max(0, i-4), i):
                        potential_name = lines[j]
                        if potential_name not in ["UNCOMMON", "RARE", "EPIC", "LEGENDARY", "MYTHIC", "SUPER"]:
                            if "seed" in potential_name.lower() or potential_name not in current_available:
                                if potential_name not in current_available and len(potential_name) < 30:
                                    current_available.append(potential_name)
                                    break
            return current_available
    except Exception as e:
        print(f"Error: {e}")
    return []

@tasks.loop(minutes=5)
async def check_stock_loop():
    global last_available_fruits
    try:
        user = await client.fetch_user(int(USER_ID))
        if not user: return
        available_now = get_actual_roblox_stock()
        if available_now:
            if set(available_now) != set(last_available_fruits):
                last_available_fruits = available_now
                fruits_str = "\n• ".join(available_now)
                msg = f"🛒 **تحديث ستوك Grow Garden 2 الحين!** 🛒\n\nالأشياء المتوفرة حالياً (In Stock Now):\n• {fruits_str}\n\nالحق واخل الماب قبل تخلص!"
                await user.send(msg)
    except Exception as e:
        print(f"Error: {e}")

@client.event
async def on_ready():
    print(f'Bot is ready!')
    check_stock_loop.start()

client.run(TOKEN)
