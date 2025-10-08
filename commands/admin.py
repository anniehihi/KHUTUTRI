import re
from telegram import Update
from telegram.ext import ContextTypes
from db import cursor, db
from config import ADMIN_IDS
from datetime import date


# 👮 /deletelink <link>
async def delete_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Admin xoá link bất kỳ theo URL"""
    user_id = update.effective_user.id
    if user_id not in ADMIN_IDS:
        await update.message.reply_text("⛔ Chỉ admin mới có thể xoá link.")
        return

    if not context.args:
        await update.message.reply_text("⚠️ Dùng: /deletelink <link>")
        return

    link = context.args[0].split("?")[0].split("#")[0]  # chuẩn hoá link

    if not re.match(r'https?://\S+', link):
        await update.message.reply_text("❌ Link không hợp lệ.")
        return

    # kiểm tra tồn tại
    cursor.execute("SELECT id, username FROM links WHERE link=%s ORDER BY id DESC LIMIT 1", (link,))
    row = cursor.fetchone()
    if not row:
        await update.message.reply_text("⚠️ Không tìm thấy link này trong cơ sở dữ liệu.")
        return

    link_id, uname = row
    cursor.execute("DELETE FROM links WHERE id=%s", (link_id,))
    db.commit()

    await update.message.reply_text(f"🗑️ Đã xoá link của @{uname}\n🔗 {link}")

# 👮 /ban <username x>
async def ban_user(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Admin ban username X bất kỳ"""
    user_id = update.effective_user.id
    if user_id not in ADMIN_IDS:
        await update.message.reply_text("⛔ Chỉ admin mới có thể ban user.")
        return

    if not context.args:
        await update.message.reply_text("⚠️ Dùng: /banuser <username_X>")
        return

    x_username = context.args[0].lstrip("@").strip()
    ban_date = date.today().strftime("%Y-%m-%d")

    # kiểm tra đã ban chưa
    cursor.execute("SELECT COUNT(*) FROM blacklist WHERE reported_username=%s AND ban_date=%s", (x_username, ban_date))
    if cursor.fetchone()[0] > 0:
        await update.message.reply_text(f"⚠️ @{x_username} đã bị ban hôm nay.")
        return

    cursor.execute("INSERT INTO blacklist (reported_username, ban_date, reason) VALUES (%s, %s, %s)",
                   (x_username, ban_date, "Admin ban"))
    db.commit()

    await update.message.reply_text(f"🚫 Đã ban @{x_username} từ hôm nay.")