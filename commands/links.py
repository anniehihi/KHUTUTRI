from telegram import Update, InputFile
from telegram.ext import ContextTypes
from datetime import datetime, date, time
import re
import io

from db import cursor, db
from config import SHIFTS


# 📥 /post
async def post_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """User gửi link trong ca"""
    if not update.message:
        return
    user_id = update.message.from_user.id
    now = datetime.now()

    # kiểm tra đã setx chưa
    cursor.execute("SELECT x_username FROM user_profiles WHERE telegram_id=%s", (user_id,))
    row = cursor.fetchone()
    if not row or not row[0]:
        await update.message.reply_text("⚠️ Bạn chưa khai báo username X. Hãy dùng lệnh /setx trước.")
        return
    x_username = row[0]

    today_str = date.today().strftime("%Y-%m-%d")

    # kiểm tra block
    cursor.execute("SELECT COUNT(*) FROM blacklist WHERE reported_username=%s AND ban_date=%s", (x_username, today_str))
    if cursor.fetchone()[0] > 0:
        await update.message.reply_text("⛔ Bạn bị block hôm nay.")
        return

    # lấy link
    if not context.args:
        await update.message.reply_text("⚠️ Dùng: /post <link>")
        return
    text = context.args[0]

    # xác định ca hiện tại
    current_shift = None
    for start, end in SHIFTS:
        if start <= now.time() < end:
            current_shift = (start, end)
            break
    if not current_shift:
        await update.message.reply_text("⏰ Chỉ gửi link trong ca quy định.")
        return

    shift_label = f"{today_str}_{current_shift[0].strftime('%H:%M')}-{current_shift[1].strftime('%H:%M')}"

    # kiểm tra số lượng link
    cursor.execute("SELECT COUNT(*) FROM links WHERE shift_id=%s", (shift_label,))
    if cursor.fetchone()[0] >= 30:
        await update.message.reply_text("⚠️ Đã đủ 30 link trong ca.")
        return

    # kiểm tra mỗi user 1 link/ca
    cursor.execute("SELECT COUNT(*) FROM links WHERE user_id=%s AND shift_id=%s", (user_id, shift_label))
    if cursor.fetchone()[0] >= 1:
        await update.message.reply_text("⚠️ Bạn chỉ được gửi 1 link/ca.")
        return

    # kiểm tra 2 link/ngày
    cursor.execute("SELECT COUNT(*) FROM links WHERE user_id=%s AND DATE(created_at)=%s", (user_id, today_str))
    if cursor.fetchone()[0] >= 2:
        await update.message.reply_text("⚠️ Bạn đã đạt 2 link/ngày.")
        return

    # chuẩn hoá & lưu link
    if re.match(r'https?://\S+', text):
        clean_link = text.split("?")[0].split("#")[0]
        cursor.execute("INSERT INTO links (user_id, username, link, shift_id) VALUES (%s,%s,%s,%s)",
                       (user_id, x_username, clean_link, shift_label))
        db.commit()
        await update.message.reply_text(f"✅ Đã lưu link: {clean_link}")
    else:
        await update.message.reply_text("❌ Link không hợp lệ.")


# 📄 /shift
async def shift_links(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Xem link trong ca hôm nay"""
    today_str = date.today().strftime("%Y-%m-%d")
    ca_map = {"1": "09:00-10:00", "2": "14:00-15:00", "3": "19:00-20:00"}

    if not context.args:
        await update.message.reply_text("⚠️ Dùng: /shift 1|2|3")
        return

    ca = context.args[0]
    if ca not in ca_map:
        await update.message.reply_text("❌ Ca không hợp lệ.")
        return

    shift_label = f"{today_str}_{ca_map[ca]}"
    cursor.execute("SELECT username, link FROM links WHERE shift_id=%s ORDER BY id ASC", (shift_label,))
    results = cursor.fetchall()

    if results:
        msg, file_content = f"📌 Link ca {ca} ({ca_map[ca]}):\n\n", ""
        for i, (user, link) in enumerate(results, 1):
            msg += f"{i}. {link} (👤 {user})\n"
            file_content += f"{link}\n"

        await update.message.reply_text(msg)

        file_buffer = io.StringIO(file_content)
        file_buffer.seek(0)
        await update.message.reply_document(InputFile(file_buffer, filename=f"links_{shift_label}.txt"))
    else:
        await update.message.reply_text(f"⚠️ Chưa có link trong ca {ca}.")


# 📋 /list
async def list_links(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Xem 30 link mới nhất"""
    cursor.execute("SELECT link, created_at FROM links ORDER BY id DESC LIMIT 30")
    results = cursor.fetchall()

    if results:
        msg = "📌 30 link gần nhất:\n\n"
        for i, (link, created) in enumerate(results, 1):
            msg += f"{i}. {link} ({created})\n"
    else:
        msg = "⚠️ Chưa có link nào."

    await update.message.reply_text(msg)
