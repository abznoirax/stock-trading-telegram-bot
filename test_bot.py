import telebot
import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
bot = telebot.TeleBot(BOT_TOKEN)

@bot.message_handler(commands=['start'])
def send_welecome(message):
    bot.reply_to(message, "hello, welcome!")

print("start...")
bot.polling(non_stop=True)
