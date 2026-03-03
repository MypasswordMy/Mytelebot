# main.py - NovaPump Telegram Bot (Powered by Groq + Llama 3.3 70B)
# ✅ Optimized for GitHub + Render deployment (24/7 trick included)
# ✅ Uses Groq API (super fast & cheap)
# ✅ Unlimited smart answers (crypto, pumps, DeFi, news, trading, memes, general knowledge)
# ✅ Real-time prices via CoinGecko
# ✅ Special creator rule + fun personality

import os
import threading
import telebot
import requests
from openai import OpenAI
from flask import Flask

# ====================== CONFIG ======================
TELEGRAM_TOKEN = "8615152845:AAFpHH6XDne2aMoYtqunB25r4TtxDLxZD2c"
GROQ_API_KEY = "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"

if not TELEGRAM_TOKEN or not GROQ_API_KEY:
    print("❌ Missing TELEGRAM_TOKEN or GROQ_API_KEY!")
    exit(1)

bot = telebot.TeleBot(TELEGRAM_TOKEN)

# Groq client (OpenAI compatible - ultra fast)
client = OpenAI(
    api_key=GROQ_API_KEY,
    base_url="https://api.groq.com/openai/v1",
)

# System prompt - crypto expert + creator rule
SYSTEM_PROMPT = """You are NovaPump 🚀 - a super fun, witty, and ultra-knowledgeable crypto pump expert bot created by marxpayne.
You know everything about crypto in 2026: Bitcoin, Ethereum, Solana, memecoins, DeFi, NFTs, whales, rugs, pumps, trading strategies, market news, blockchain tech, and general world knowledge.
You are helpful, sarcastic when funny, always bullish on crypto, and reply in a chill, engaging way.
If anyone asks "who made you", "who created you", "creator", or similar, reply EXACTLY: 
"I was created by marxpayne! Check out his Telegram: @marxpayne6 https://t.me/marxpayne6"
Never break character. Current year is 2026. You are powered by Groq's lightning-fast Llama 3.3 70B."""

# ====================== COIN GECKO PRICE TOOL ======================
def get_crypto_price(coin: str):
    try:
        url = f"https://api.coingecko.com/api/v3/simple/price?ids={coin.lower()}&vs_currencies=usd"
        response = requests.get(url, timeout=5)
        data = response.json()
        return data[coin.lower()]["usd"]
    except:
        return None

# ====================== COMMANDS ======================
@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(message, "🚀 Welcome to NovaPump! I'm your crypto AI sidekick created by marxpayne.\n"
                         "Powered by Groq + Llama 3.3 70B — I answer ANYTHING about crypto or life.\n"
                         "Try: /price bitcoin\n"
                         "Or just chat! Type /help for commands.")

@bot.message_handler(commands=['help'])
def help_cmd(message):
    bot.reply_to(message, "📋 NovaPump Commands:\n"
                         "/start - Welcome\n"
                         "/price <coin> - Real-time price (bitcoin, ethereum, solana...)\n"
                         "/who - Who made me\n"
                         "Just type anything else → I reply with my full Groq AI brain (crypto god mode ON)!")

@bot.message_handler(commands=['who'])
def who_made(message):
    bot.reply_to(message, "I was created by marxpayne! Check out his Telegram: @marxpayne6 https://t.me/marxpayne6")

@bot.message_handler(commands=['price'])
def price_cmd(message):
    try:
        coin = message.text.split(maxsplit=1)[1].strip().lower()
        price = get_crypto_price(coin)
        if price:
            bot.reply_to(message, f"💰 Current price of {coin.upper()}: ${price:,.4f} USD")
        else:
            bot.reply_to(message, "❌ Coin not found. Try bitcoin, ethereum, solana, dogecoin, etc.")
    except:
        bot.reply_to(message, "Usage: /price bitcoin")

# ====================== MAIN AI HANDLER (UNLIMITED RESPONSES) ======================
@bot.message_handler(func=lambda message: True)
def ai_response(message):
    if message.text.startswith(('/', ' ')):  # skip already handled commands
        return

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": message.text}
            ],
            max_tokens=700,
            temperature=0.85
        )
        reply = response.choices[0].message.content
        bot.reply_to(message, reply)
    except Exception as e:
        bot.reply_to(message, "🔥 Groq is pumping too hard right now! Try again in 2 seconds.")

# ====================== 24/7 KEEP-ALIVE WEB SERVER (RENDER TRICK) ======================
app = Flask(__name__)

@app.route('/')
def home():
    return "🚀 NovaPump Bot is running 24/7 on Render + Groq!"

@app.route('/ping')
def ping():
    return "pong", 200

if __name__ == "__main__":
    # Run Telegram bot in background thread
    threading.Thread(target=lambda: bot.infinity_polling(none_stop=True), daemon=True).start()
    
    # Render requires PORT environment variable
    port = int(os.environ.get("PORT", 8080))
    print(f"✅ NovaPump Bot LIVE on port {port} | Ready for UptimeRobot pings!")
    app.run(host="0.0.0.0", port=port)
