from telegram import Update
from telegram.ext import ContextTypes
from database import cursor
from datetime import date
from utils.crawler import crawl_replies

async def check_reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("⚠️ Dùng: /checkreply <tweet_link>")
        return

    tweet_link = context.args[0]

    # lấy danh sách user X hôm nay
    today_str = date.today().strftime("%Y-%m-%d")
    cursor.execute("SELECT DISTINCT username FROM links WHERE DATE(created_at)=%s", (today_str,))
    users = [row[0] for row in cursor.fetchall() if row[0]]

    if not users:
        await update.message.reply_text("⚠️ Hôm nay chưa có ai gửi link.")
        return

    await update.message.reply_text("⏳ Đang kiểm tra reply...")

    try:
        result = await crawl_replies(tweet_link, users)

        nice_users = ", ".join([f"@{u}" for u in result["done"]]) or "Không có"
        var_users = ", ".join([f"@{u}" for u in result["missing"]]) or "Không có"

        msg = f"""
📊 Kết quả check chéo cho link:
{tweet_link}

✅ Đã reply: 
{nice_users}

❌ Chưa reply:
{var_users}
"""
        await update.message.reply_text(msg)
    except Exception as e:
        await update.message.reply_text(f"❌ Lỗi khi check: {str(e)}")
