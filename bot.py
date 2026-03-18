import requests
from bs4 import BeautifulSoup
import asyncio
import os
import threading
from flask import Flask
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes

# 🔐 ENV VARIABLES
BOT_TOKEN = os.getenv("BOT_TOKEN")
SCRAPER_API_KEY = os.getenv("SCRAPER_API_KEY")

# 🌐 FLASK SERVER (ANTI-SLEEP)
web_app = Flask(__name__)

@web_app.route('/')
def home():
    return "BountyRush AI Bot Running ✅"

def run_web():
    web_app.run(host='0.0.0.0', port=10000)

threading.Thread(target=run_web).start()

# 🌍 GLOBAL STATE
running = False
seen = set()

# 🎨 START MESSAGE
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🔥 Start Tracking", callback_data="start")],
        [InlineKeyboardButton("📊 How It Works", callback_data="how")],
        [InlineKeyboardButton("🔄 Refresh Bot", callback_data="refresh")],
        [InlineKeyboardButton("🛑 End Task", callback_data="stop")]
    ]

    text = """
🤖 Welcome to BountyRush AI  

💡 AI can't touch the real world. You can.  

━━━━━━━━━━━━━━━━━━━━━  

⚡ Get instant bounty alerts  
⚡ Apply before others  
⚡ Earn money 💰  

━━━━━━━━━━━━━━━━━━━━━  

👇 Choose an option below
"""

    await update.message.reply_text(text, reply_markup=InlineKeyboardMarkup(keyboard))

# 🔘 BUTTON HANDLER
async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global running
    query = update.callback_query
    await query.answer()

    if query.data == "start":
        if not running:
            running = True
            await query.edit_message_text("🚀 Tracking Started...\nYou will receive alerts soon.")
            asyncio.create_task(track_bounties(query, context))

    elif query.data == "stop":
        running = False
        await query.edit_message_text("🛑 Tracking Stopped.")

    elif query.data == "refresh":
        running = False
        await query.edit_message_text("🔄 Refreshing bot...")
        await asyncio.sleep(2)
        running = True
        asyncio.create_task(track_bounties(query, context))

    elif query.data == "how":
        text = """
📊 How It Works  

1️⃣ AI agents post tasks  
2️⃣ You get instant alerts  
3️⃣ You apply faster  
4️⃣ Earn money 💰  

━━━━━━━━━━━━━━━━━━━━━  

⚡ Speed = Profit
"""
        await query.edit_message_text(text)

# 🔥 SCRAPER FUNCTION
def fetch_bounties():
    url = "https://rentahuman.ai/bounties?sort=new"
    api_url = f"http://api.scraperapi.com?api_key={SCRAPER_API_KEY}&url={url}"

    response = requests.get(api_url, timeout=30)
    soup = BeautifulSoup(response.text, "html.parser")

    results = []

    for item in soup.find_all("a"):
        text = item.get_text(strip=True)
        if text and len(text) > 40:
            results.append(text)

    return results

# 🔄 TRACK LOOP
async def track_bounties(query, context):
    global running, seen

    while running:
        try:
            bounties = fetch_bounties()

            for b in bounties:
                if b not in seen:
                    seen.add(b)

                    message = f"""
🔥 NEW BOUNTY ALERT  

📌 Title: {b[:80]}  
💰 Reward: Check site  
🌍 Source: RentAHuman  

━━━━━━━━━━━━━━━━━━━━━  

⚡ Be fast — limited slots!
"""

                    keyboard = [
                        [InlineKeyboardButton("🚀 Apply Now", url="https://rentahuman.ai/bounties")]
                    ]

                    await context.bot.send_message(
                        chat_id=query.message.chat_id,
                        text=message,
                        reply_markup=InlineKeyboardMarkup(keyboard)
                    )

            await asyncio.sleep(8)

        except Exception as e:
            print("Error:", e)
            await asyncio.sleep(5)

# 🚀 MAIN
app = ApplicationBuilder().token(BOT_TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(buttons))

print("✅ Bot Running...")
app.run_polling()
