import os
import requests
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes, MessageHandler, filters

BOT_TOKEN = os.getenv("BOT_TOKEN")
TRC20_WALLET = "TDZGH4nbZrzgdn5pSqAHqhqWAsHrzSojU3"
BEP20_WALLET = "0x15b6e1A24f57c64075Ebaa135e4A0aAd2229e5ec"
PROFIT = 20
ADMIN_ID = 123456789

def get_live_rate():
    try:
        url = "https://api.coingecko.com/api/v3/simple/price?ids=tether&vs_currencies=ngn"
        data = requests.get(url, timeout=10).json()
        live = float(data['tether']['ngn'])
        buy_rate = live - PROFIT
        sell_rate = live + PROFIT
        return live, buy_rate, sell_rate
    except:
        return 1500, 1480, 1520

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    live, buy, sell = get_live_rate()
    text = f"""Welcome to USDT Swift Exchange 💱

Fast & Secure | 24/7

Today's Rate:
Buy (We sell to you): N{sell:,.0f} / USDT
Sell (We buy from you): N{buy:,.0f} / USDT

Choose below 👇"""
    keyboard = [
        [InlineKeyboardButton("🟢 BUY USDT", callback_data="buy")],
        [InlineKeyboardButton("🔴 SELL USDT", callback_data="sell")],
        [InlineKeyboardButton("💹 CHECK RATE", callback_data="rate")],
        [InlineKeyboardButton("🧑‍💼 SUPPORT", callback_data="support")],
    ]
    await update.message.reply_text(text, reply_markup=InlineKeyboardMarkup(keyboard))

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    live, buy, sell = get_live_rate()
    if query.data == "buy":
        await query.message.reply_text(f"How much USDT you want to BUY?\nRate: N{sell:,.0f} / USDT\n\nJust type amount, e.g: 50")
        context.user_data['action'] = 'buy'
    elif query.data == "sell":
        await query.message.reply_text(f"How much USDT you want to SELL?\nRate: N{buy:,.0f} / USDT\n\nJust type amount, e.g: 50")
        context.user_data['action'] = 'sell'
    elif query.data == "rate":
        await query.message.reply_text(f"Live: N{live:,.0f}\nBuy: N{sell:,.0f}\nSell: N{buy:,.0f}")
    elif query.data == "support":
        await query.message.reply_text("Admin will attend to you shortly. Please describe your issue.")

async def handle_amount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        amount = float(update.message.text)
    except:
        await update.message.reply_text("Please type number only, e.g: 50")
        return
    live, buy, sell = get_live_rate()
    action = context.user_data.get('action', 'sell')
    if action == 'sell':
        total = amount * buy
        await update.message.reply_text(f"SELL ORDER ✅\n\nAmount: {amount} USDT\nRate: N{buy:,.0f}\nYou will receive: N{total:,.0f}\n\nSend {amount} USDT to:\nTRC20: {TRC20_WALLET}\nBEP20: {BEP20_WALLET}\n\nAfter sending, send screenshot here. Admin will confirm and pay you in 5-10 mins.")
    else:
        total = amount * sell
        await update.message.reply_text(f"BUY ORDER ✅\n\nAmount: {amount} USDT\nRate: N{sell:,.0f}\nYou will pay: N{total:,.0f}\n\nPlease send your USDT wallet address (TRC20 or BEP20) and your bank details for confirmation.")
    await context.bot.send_message(chat_id=ADMIN_ID, text=f"New {action} order: {amount} USDT from @{update.message.from_user.username}")

if __name__ == "__main__":
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_amount))
    print("Bot running...")
    app.run_polling()
