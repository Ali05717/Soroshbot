import os
import asyncio
import random
import logging
import sqlite3
import re

from spluspy.bot import Bot

logging.basicConfig(level=logging.INFO)

TOKEN = os.getenv("BOT_TOKEN")

if not TOKEN:
raise ValueError("BOT_TOKEN تنظیم نشده است.")

bot = Bot(TOKEN)

پایگاه داده اخطارها

db = sqlite3.connect("ali_data.db", check_same_thread=False)

db.execute("""
CREATE TABLE IF NOT EXISTS warnings (
user_id TEXT PRIMARY KEY,
count INTEGER DEFAULT 0
)
""")
db.commit()

دستورات و سرگرمی‌ها

CHALLENGES = [
"جرئت: یک خاطره خنده‌دار تعریف کن!",
"حقیقت: آخرین باری که خندیدی کی بود؟",
"جرئت: یک شعر کوتاه بخوان!",
"حقیقت: بزرگ‌ترین آرزوت چیه؟",
"جرئت: سه نفر از دوستانت را توصیف کن!"
]

STORIES = [
"روزی پسری تصمیم گرفت به آرزوهایش برسد. هر روز یک قدم برداشت و بالاخره موفق شد.",
"روزی یک پرنده کوچک فهمید که برای پرواز کردن باید به بال‌های خودش اعتماد کند.",
"در یک روستای کوچک، پسری بود که با مهربانی همه را خوشحال می‌کرد."
]

INSULTS = [
"به جای فحش دادن، یه چایی بخور آروم شو 😂",
"این همه عصبانیت برای من؟ دلت برام تنگ شده؟ 😂",
"آروم‌تر قهرمان، هنوز اول بازیه!",
"فحش‌هات تموم شد یا قسمت دوم هم داری؟ 😂"
]

CHATS = [
"جانم؟ بگو ببینم چه خبره؟ ❤️",
"من گوشم با توئه، ادامه بده!",
"چه خبر از زندگی؟ 😁",
"اومدی گروه رو شلوغ کنی؟ 😂",
"بگو ببینم امروز چه نقشه‌ای داری؟"
]

LINK_PATTERN = re.compile(
r"(https?://|www.|t.me/|telegram.me/|@\w+)",
re.IGNORECASE
)

def get_text(event):
for obj in (event, getattr(event, "message", None)):
if obj is None:
continue

    for field in ("text", "raw_text", "message"):
        value = getattr(obj, field, None)
        if isinstance(value, str):
            return value

return ""

def get_chat_id(event):
chat_id = getattr(event, "chat_id", None)

if chat_id is None:
    message = getattr(event, "message", None)
    chat_id = getattr(message, "chat_id", None)

return chat_id

def get_user_id(event):
sender = getattr(event, "sender", None)
user_id = getattr(sender, "id", None)

if user_id is None:
    user_id = getattr(event, "sender_id", None)

return user_id

async def answer(client, event, text):
chat_id = get_chat_id(event)

if chat_id is not None:
    await client.sendMessage(chat_id, text)

def add_warning(user_id):
db.execute(
"INSERT INTO warnings (user_id, count) VALUES (?, 1) "
"ON CONFLICT(user_id) DO UPDATE SET count=count+1",
(str(user_id),)
)
db.commit()

result = db.execute(
    "SELECT count FROM warnings WHERE user_id=?",
    (str(user_id),)
).fetchone()

return result[0]

def reset_warnings(user_id):
db.execute(
"DELETE FROM warnings WHERE user_id=?",
(str(user_id),)
)
db.commit()

@bot.on_message()
async def ali_handler(client, event):

text = get_text(event).strip()
lower = text.lower()

if not text:
    return

user_id = get_user_id(event)

# ضد لینک
if LINK_PATTERN.search(text) and user_id is not None:

    # حذف پیام لینک؛ نیازمند دسترسی مدیریتی ربات است.
    message_id = getattr(event, "message_id", None)

    if message_id is None:
        message = getattr(event, "message", None)
        message_id = getattr(message, "id", None)

    if message_id is not None:
        try:
            await client.deleteMessages(
                get_chat_id(event),
                [message_id]
            )
        except Exception:
            logging.exception("Could not delete link message")

    count = add_warning(user_id)

    if count == 1:
        await answer(client, event, "⚠️ اخطار اول! ارسال لینک ممنوعه.")

    elif count == 2:
        await answer(client, event, "⚠️ اخطار دوم! دیگه لینک نفرست.")

    else:
        await answer(
            client,
            event,
            "⛔ سه بار لینک فرستادی! باید توسط ادمین حذف بشی."
        )

    return

# صدا زدن ربات
if "علی" in text or "لاشی" in lower:
    await answer(client, event, "جانم عزیزم؟ ❤️ چی شده؟")
    return

# چالش
if "چالش" in lower:
    await answer(client, event, random.choice(CHALLENGES))
    return

# داستان
if "داستان" in lower:
    await answer(client, event, random.choice(STORIES))
    return

# کال
if "کال فعال" in lower:
    await answer(
        client,
        event,
        "📢 درخواست فعال‌سازی کال ثبت شد. "
        "فعال‌کردن تماس صوتی باید توسط ادمین انجام شود."
    )
    return

# فحش و کل‌کل
if any(word in lower for word in [
    "احمق", "بی شعور", "خفه شو", "عوضی", "کثافت"
]):
    await answer(client, event, random.choice(INSULTS))
    return

# سلام
if "سلام" in lower:
    await answer(client, event, "سلام به روی ماهت! ❤️")
    return

# تشکر
if any(word in lower for word in ["مرسی", "ممنون", "دمت گرم"]):
    await answer(client, event, "قربون محبتت! ❤️")
    return

# احوالپرسی
if "خوبی" in lower:
    await answer(client, event, "من خوبم، تو چطوری؟ 😊")
    return

# خداحافظی
if any(word in lower for word in ["خداحافظ", "فعلا", "بای"]):
    await answer(client, event, "فعلاً! مراقب خودت باش ❤️")
    return

# چت عمومی
if len(text) > 2:
    await answer(client, event, random.choice(CHATS))

async def main():
logging.info("Ali Bot is starting...")
await bot.start(305)

if name == "main":
asyncio.run(main(305)
